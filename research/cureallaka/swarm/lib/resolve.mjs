// resolve.mjs -- the grounding resolvers.
//
// Ported 2026-09-21 from aka@5e8afbe lab/resolve.mjs (verified byte-identical to
// aka@e3335ab by `git -C ../aka diff e3335ab 5e8afbe -- lab/resolve.mjs` → empty).
// Port changes, all recorded in docs/IMPROVEMENT-2026-09-21.md (WP-1 T2):
//   1. User-Agent email stripped; UA is now "akathisia-research-program/0.1" (no address).
//   2. Cache directory is repo-relative: swarm/.cache/resolver/ (gitignored).
//   3. Throttling raised to 1.1 s per host for ALL hosts (COMMON_RULES #4: the five
//      sibling work packages share this IP; conservative limit is 1 req/s/host).
//   4. E-utilities URLs carry tool=akathisia-research-program and never an email.
//   5. The openFDA/FAERS section of the original (faers_signal, faers_top_drugs) is
//      NOT ported: api.fda.gov is not on the 2026-09-21 program's allowed-resolver
//      list. Its ROR/CI arithmetic exists in the aka original if the maintainer ever
//      allows that host.
//   6. NEW: publication-type classification for PMIDs (design_class + tier cap from
//      docs/EPISTEMICS.md's existing scale) -- see classifyPubTypes / designClassTierCap.
//
// ============================ WHY THIS FILE EXISTS ============================
// DISCOVERY_LAB.md §7 item 4: "Grounding resolvers -- PubMed/ChEMBL/PubChem lookups
// the Ground pass calls. Without these, Pass B is an LLM asserting that an
// identifier resolves, which is the failure mode this whole design exists to
// prevent. Item 4 does not exist yet, is the one most likely to be skipped under
// time pressure, and is the one that must not be."
//
// This is item 4. Every identifier the model proposes is checked HERE, by
// deterministic code, against the live registry. The model never gets to assert
// that a PMID resolves -- it asks, and this file answers with the record or a
// refusal. EPISTEMICS.md §2 stops being a slogan at exactly this line.
//
// ============================ THE VERIFIED SET ============================
// Resolution is not merely reported back to the model, it is REMEMBERED. Every
// successful resolve puts `scheme:value` into VERIFIED, and write_edge (tools.mjs)
// refuses any grounding entry that is not in that set. The model cannot talk its
// way past this: a hallucinated PMID is not refused because the prose was
// unconvincing, it is refused because nothing ever put it in the map.
//
// ============================ REQUESTS ARE FREE HERE ============================
// None of these endpoints costs an LLM request. That is the whole reason this arm
// is affordable: grounding -- the highest-volume, most mechanical part of the work
// -- is moved entirely off that budget.
//
// Endpoints verified live 2026-08-26 in the aka original; re-verified for this port
// on 2026-09-21 by swarm/lib/selftest-resolve.mjs (PubMed esummary/efetch, UniProt).

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
// swarm/lib/resolve.mjs -> swarm/.cache/resolver (repo-relative, gitignored), unless the
// optional AKA_RESOLVER_CACHE names an absolute directory -- so a sibling wing can import
// the one resolver without writing into this repository.
const ENV_CACHE = process.env.AKA_RESOLVER_CACHE;
if (ENV_CACHE && !path.isAbsolute(ENV_CACHE)) {
  throw new Error(`AKA_RESOLVER_CACHE must be an absolute path, got ${JSON.stringify(ENV_CACHE)}`);
}
const CACHE_DIR = ENV_CACHE ? path.resolve(ENV_CACHE) : path.join(HERE, "..", ".cache", "resolver");
export const RESOLVER_CACHE_DIR = CACHE_DIR;
const UA = "akathisia-research-program/0.1";
const EUTILS_TOOL = "tool=akathisia-research-program";

// The identifier schemes gate0_schema.py accepts in `grounding`. Kept in sync with
// GROUNDING_KEYS there -- a scheme this file cannot resolve must not be writable.
export const RESOLVABLE = ["pmid", "doi", "nct", "chembl", "pubchem_cid", "uniprot", "arxiv"];

// `url` and `corpus_ref` are in gate0's GROUNDING_KEYS but are deliberately NOT
// resolvable here. A bare url resolves to whatever a server chose to return today,
// which is not evidence; corpus_ref points into data/raw/, which this arm does not
// carry. Both are refused at write time rather than silently accepted. This is a
// real restriction on what this arm can assert, and it is the correct one: an arm
// without the corpus must not be able to claim corpus grounding.

/** scheme:value -> record. Session-scoped, in memory. */
const VERIFIED = new Map();

export const isVerified = (scheme, value) => VERIFIED.has(scheme + ":" + value);
export const verifiedRecord = (scheme, value) => VERIFIED.get(scheme + ":" + value);
export const verifiedCount = () => VERIFIED.size;

// ---------- polite throttling ----------
// COMMON_RULES #4 caps this program at 1 request/second/host, shared with five
// concurrent sibling work packages on one IP. 1100 ms gap for every host, and a
// retrying caller pays it again per request. Requests themselves are cached to
// disk (below), so the wall-clock cost of caution is paid once per identifier.
const lastHit = new Map();
const MIN_GAP_MS = { eutils: 1100, default: 1100 };
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function throttle(host) {
  const gap = MIN_GAP_MS[host] ?? MIN_GAP_MS.default;
  const prev = lastHit.get(host) ?? 0;
  const wait = prev + gap - Date.now();
  if (wait > 0) await sleep(wait);
  lastHit.set(host, Date.now());
}

// ---------- network counter (selftest honesty: run 2 must report 0) ----------
let NETWORK_REQUESTS = 0;
export const networkRequestCount = () => NETWORK_REQUESTS;

// ---------- disk cache ----------
// Resolutions are stable facts about the outside world: PMID 6367486 is the same
// paper tomorrow. Caching them means a re-run, a restart, or a second agent asking
// the same question costs nothing and cannot be rate-limited. It also keeps the
// grounding of an edge reproducible after the fact, and COMMON_RULES #4 for the
// 2026-09-21 program requires exactly this: cache every response to a gitignored
// path so re-runs cost nothing.
function cacheKey(scheme, value) {
  const safe = String(value).replace(/[^A-Za-z0-9._-]/g, "_");
  return path.join(CACHE_DIR, scheme, safe + ".json");
}

function readCache(scheme, value) {
  try { return JSON.parse(fs.readFileSync(cacheKey(scheme, value), "utf8")); } catch { return null; }
}

function writeCache(scheme, value, rec) {
  try {
    const f = cacheKey(scheme, value);
    fs.mkdirSync(path.dirname(f), { recursive: true });
    fs.writeFileSync(f, JSON.stringify(rec, null, 2));
  } catch { /* the cache is an optimisation; never fail a resolve over it */ }
}

// ============================ RETRY ============================
// EBI (Europe PMC, ChEMBL) returned nginx 503 and 500 for several minutes on
// 2026-08-26 while every other endpoint stayed up. A discovery arm whose only
// literature search is one host stalls entirely when that host hiccups, and the
// stall looks like "the literature contains nothing", which is the most dangerous
// possible false result here. So: retry transient 5xx with exponential backoff,
// and -- more importantly -- searchLiterature carries a fallback to a different
// operator (see below).
async function getJsonRetry(url, opts = {}) {
  const tries = opts.tries ?? 3;
  let last;
  for (let i = 0; i < tries; i++) {
    last = await getJsonOnce(url, opts);
    if (last.ok) return last;
    const transient = last.status === 0 || last.status === 429 || last.status >= 500;
    if (!transient || i === tries - 1) return last;
    await sleep(Math.min(16000, 2000 * 2 ** i));
  }
  return last;
}

async function getJsonOnce(url, opts = {}) {
  const { host = "default", timeoutMs = 25000, accept = "application/json", ua = true } = opts;
  await throttle(host);
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), timeoutMs);
  try {
    // ============================ WHY THE UA IS PER-HOST ============================
    // Europe PMC returns 504 for a request carrying our descriptive User-Agent and
    // 200 for the identical URL without it. Measured in the aka original 2026-08-26:
    // 48s -> 504 with the header, 19s -> 200 without. Crossref and NCBI ask for a
    // contact UA and behave better with one, so this cannot be global in either
    // direction.
    //
    // Worth stating plainly because of how this failed: a 504 is indistinguishable
    // from "no results" to a caller that only checks `ok`. The first self-test run
    // reported "search returns no hits" for a query that has 664 of them.
    const headers = { Accept: accept };
    if (ua) headers["User-Agent"] = UA;
    const res = await fetch(url, { signal: ctl.signal, headers });
    NETWORK_REQUESTS++;
    const text = await res.text();
    if (!res.ok) return { ok: false, status: res.status, text: text.slice(0, 300) };
    if (accept.includes("json")) {
      try { return { ok: true, json: JSON.parse(text) }; }
      catch { return { ok: false, status: res.status, text: "response was not JSON: " + text.slice(0, 200) }; }
    }
    return { ok: true, text };
  } catch (e) {
    return { ok: false, status: 0, text: String(e.message ?? e) };
  } finally { clearTimeout(t); }
}

// ============================ SHAPE GUARDS ============================
// The same patterns gate0_schema.py uses. Checked BEFORE the network call, so a
// malformed id fails instantly with a message saying what the right shape is,
// instead of burning a lookup and returning an ambiguous 404.
const SHAPE = {
  pmid: /^\d{6,9}$/,
  doi: /^10\.\d{4,9}\/\S+$/,
  nct: /^NCT\d{8}$/,
  chembl: /^CHEMBL\d+$/,
  pubchem_cid: /^\d+$/,
  // The OFFICIAL UniProt accession pattern. It deliberately does NOT match
  // cureallaka's gate0_schema.py, which as of 2026-09-21 uses
  // `^[A-NR-Z0-9][A-Z0-9]{5,9}$` and rejects every O/P/Q accession -- including
  // P28223 (5-HT2A), P14416 (D2), P08908 (5-HT1A), Q13639 (5-HT4). WP-1 T4 ports
  // aka's schema-v2 gate which is expected to carry this official pattern; until
  // that lands, gate0WouldReject() below warns honestly rather than pretending the
  // id would pass a gate that upstream CI fails. See lab/README.md "Known upstream
  // issues" in the aka original and docs/IMPROVEMENT-2026-09-21.md T4.
  uniprot: /^([OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2})$/,
  arxiv: /^\d{4}\.\d{4,5}(v\d+)?$/,
};

/** True when gate0_schema.py's current pattern would reject an id this file accepts. */
export function gate0WouldReject(scheme, value) {
  if (scheme !== "uniprot") return null;
  // 2026-09-23 (T5): mirror UPDATED to the fixed grammar gate0_schema.py has used
  // since 2026-09-21 (the old ^[A-NR-Z0-9][A-Z0-9]{5,9}$ predicted the gate wrong
  // in both directions: it claimed P28223 would be rejected when the gate accepts
  // it, and would have let Z99999 through when the gate rejects it). The two
  // must stay in sync; selftest.mjs asserts the agreement on four fixtures.
  const fixed = /^[OPQ][0-9][A-Z0-9]{3}[0-9]$|^[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}$/;
  return fixed.test(String(value))
    ? null
    : "gate0_schema.py's uniprot pattern (official UniProt accession grammar) "
      + "rejects this string. Ground the edge on the pmid of the paper reporting "
      + "the measurement instead -- which is better grounding anyway, since a "
      + "UniProt accession identifies a protein and never evidences a claim about it.";
}

// ============================ SOURCE CLASS INFERENCE ============================
// EPISTEMICS.md §4 caps tier by source_class, so source_class does real work and must
// not be a free-text field the model fills in optimistically. Where the registry
// states the publication type, it is read off the record rather than asked for.
//
// The value is a HINT, not a verdict: a journal article is PRIMARY_PEER_REVIEWED only
// if it reports primary work, and no registry field says that. So the resolver
// narrows the choice and the Grounder still makes the call -- with the record in
// front of it instead of from memory.
function inferSourceClass(pubTypes) {
  const t = (pubTypes ?? []).filter(Boolean).map((s) => String(s).toLowerCase());
  const has = (...xs) => xs.some((x) => t.some((v) => v.includes(x)));
  if (has("randomized controlled trial", "clinical trial")) {
    return { hint: "PRIMARY_PEER_REVIEWED", note: "registry marks this a trial report" };
  }
  if (has("meta-analysis", "systematic review")) {
    return { hint: "SECONDARY_REVIEW", note: "meta-analysis/systematic review -- cite the primaries where possible (EPISTEMICS §4)" };
  }
  if (has("review")) {
    return { hint: "SECONDARY_REVIEW", note: "publication type is Review -- ceiling T3" };
  }
  if (has("case reports")) {
    return { hint: "PRIMARY_PEER_REVIEWED", note: "case report -- ceiling set by study design: T4, not T1" };
  }
  if (has("preprint")) {
    return { hint: "PREPRINT", note: "preprint -- ceiling T3, re-tier if it passes peer review" };
  }
  if (has("editorial", "letter", "comment")) {
    return { hint: "SECONDARY_REVIEW", note: "editorial/letter/comment -- not primary data" };
  }
  return { hint: null, note: "publication type not stated by the registry; classify from the record itself" };
}

// ============================ PUBLICATION TYPE → DESIGN CLASS (port addition) ============================
// WP-1 T2.2: map PubMed publication types (MeSH PublicationTypeList) to a
// design_class, and map design_class to the tier cap docs/EPISTEMICS.md already
// defines -- no new scale invented. The full classification table with rationale
// lives in swarm/lib/README.md.
const DESIGN_CLASSES = [
  "RCT", "META_ANALYSIS_OR_SYSTEMATIC_REVIEW", "CLINICAL_TRIAL_OTHER", "OBSERVATIONAL",
  "CASE_REPORT_OR_SERIES", "REVIEW", "EDITORIAL_COMMENT_LETTER", "ANIMAL_OR_INVITRO", "OTHER",
];

/**
 * Pure function: PubMed PublicationTypeList (+ optional title, + optional MeSH
 * check tags) -> design_class. Precedence, most-specific/conservative first:
 *   RCT > Meta-Analysis/Systematic Review > Editorial/Comment/Letter >
 *   Clinical Trial > Observational Study > Case Reports > Review >
 *   ANIMAL_OR_INVITRO (MeSH check tags only) > OTHER.
 * Rationale for each precedence decision is in swarm/lib/README.md. The rule the
 * handoff calls out explicitly: a title ending "A new hypothesis" whose pubtype
 * includes Review is REVIEW -- it is not re-classed by its title's phrasing.
 */
export function classifyPubTypes(pubTypes, title = null, meshTags = []) {
  const t = (pubTypes ?? []).filter(Boolean).map((s) => String(s).toLowerCase());
  const has = (...xs) => xs.some((x) => t.some((v) => v.includes(x)));
  const mesh = (meshTags ?? []).map(String);
  if (has("randomized controlled trial")) return "RCT";
  if (has("meta-analysis") || has("systematic review")) return "META_ANALYSIS_OR_SYSTEMATIC_REVIEW";
  if (has("editorial") || has("comment") || has("letter")) return "EDITORIAL_COMMENT_LETTER";
  if (has("clinical trial")) return "CLINICAL_TRIAL_OTHER";
  if (has("observational study")) return "OBSERVATIONAL";
  if (has("case reports")) return "CASE_REPORT_OR_SERIES";
  if (has("review")) {
    // Handoff-specified case: "...A new hypothesis." with pubtype Review stays REVIEW.
    const titleRule = title && /a\s+new\s+hypothesis[.?\s]*$/i.test(String(title).trim())
      ? "title ends 'A new hypothesis' and pubtype includes Review -- REVIEW (explicit rule, not title-derived re-classing)"
      : null;
    return "REVIEW" + (titleRule ? "|" + titleRule : "");
  }
  if (mesh.includes("Animals") || mesh.includes("In Vitro")) return "ANIMAL_OR_INVITRO";
  return "OTHER";
}

/**
 * design_class -> tier cap, reusing docs/EPISTEMICS.md's existing scales and
 * ceilings (§1 tier scale, §4 source-class ceilings). Returns
 * { tier, source_class, rationale, source_class_gap } where tier/source_class are
 * advisory caps for the Grounder; null means "not determinable from pubtypes --
 * classify from the record itself, do not default upward".
 */
export function designClassTierCap(designClass) {
  const dc = String(designClass ?? "").split("|")[0];
  switch (dc) {
    case "RCT":
      return { tier: "T1", source_class: "PRIMARY_PEER_REVIEWED",
        rationale: "EPISTEMICS §1 T1: randomised controlled trial." };
    case "META_ANALYSIS_OR_SYSTEMATIC_REVIEW":
      return { tier: "T3", source_class: "SECONDARY_REVIEW",
        rationale: "EPISTEMICS §4: SECONDARY_REVIEW caps T3, explicitly including meta-analyses of primary work (cite the primaries instead). §1 also lists 'systematic review of RCTs' among T1 designs; the weaker, gate-enforced §4 ceiling (T3) governs." };
    case "CLINICAL_TRIAL_OTHER":
      return { tier: "T2", source_class: "PRIMARY_PEER_REVIEWED",
        rationale: "EPISTEMICS §1 T2: controlled interventional design without randomisation; ceiling set by study design." };
    case "OBSERVATIONAL":
      return { tier: "T2", source_class: "PRIMARY_PEER_REVIEWED",
        rationale: "EPISTEMICS §1 T2: controlled observational study / prospective cohort. MeSH 'Observational Study' is broad -- read the record before asserting T2." };
    case "CASE_REPORT_OR_SERIES":
      return { tier: "T4", source_class: "PRIMARY_PEER_REVIEWED",
        rationale: "EPISTEMICS §1: single case report is T4, case series is T3. The un-distinguished class takes the weaker T4 cap; move to T3 only after reading the record confirms N>1." };
    case "REVIEW":
      return { tier: "T3", source_class: "SECONDARY_REVIEW",
        rationale: "EPISTEMICS §1 T3 narrative review; §4 SECONDARY_REVIEW ceiling T3." };
    case "EDITORIAL_COMMENT_LETTER":
      return { tier: "T5", source_class: null,
        rationale: "EPISTEMICS §1 T5: expert opinion. EPISTEMICS §4 has no source_class for editorials/comments/letters -- the nearest classes are wrong in both directions, so this mapping caps tier at T5 and leaves source_class to the Grounder (source_class_gap explains it).",
        source_class_gap: "EPISTEMICS §4's source_class vocabulary has no editorial/comment/letter entry; every existing class would cap this shape of source too high or mislabel it. Recorded in docs/IMPROVEMENT-2026-09-21.md as a discovered schema-vocabulary gap." };
    case "ANIMAL_OR_INVITRO":
      return { tier: "T1", source_class: "PRIMARY_PEER_REVIEWED",
        rationale: "EPISTEMICS §1 T1 includes direct experimental measurement (binding assay, knockout). Animal/in-vitro-ness belongs in the edge's model_system (ANIMAL/CELL), not in the tier of the source." };
    case "OTHER":
    default:
      return { tier: null, source_class: null,
        rationale: "Pubtypes state no design. Classify from the record itself; do not default upward." };
  }
}

// ============================ EFETCH (when esummary lacks pubtype) ============================
// esummary carries pubtype for essentially every live PMID, but the handoff requires
// the fallback: when it is absent, efetch the record XML and read PublicationTypeList
// (and the MeSH check tags, which feed ANIMAL_OR_INVITRO).
async function efetchPubmedXml(id) {
  const r = await getJsonRetry(
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=xml&id="
      + id + "&" + EUTILS_TOOL,
    { host: "eutils", accept: "application/xml" });
  if (!r.ok) return null;
  const xml = r.text ?? "";
  const types = [...xml.matchAll(/<PublicationType>([^<]+)<\/PublicationType>/g)].map((m) => m[1]);
  const mesh = [...xml.matchAll(/<MeshHeading>\s*<DescriptorName[^>]*>([^<]+)<\/DescriptorName>/g)].map((m) => m[1]);
  return { pubtypes: types, meshTags: mesh };
}

// ============================ THE RESOLVERS ============================
// Each returns { record } on success or { reason } on failure. `record` always
// carries enough for the Grounder to fill the edge honestly: a title to check the
// claim against, source_published for the recapitulation check, and the class hint.

async function resolvePmid(id) {
  const r = await getJsonRetry(
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=" + id + "&retmode=json&" + EUTILS_TOOL,
    { host: "eutils" });
  if (!r.ok) return { reason: "PubMed lookup failed (HTTP " + r.status + "): " + r.text };
  const doc = r.json && r.json.result && r.json.result[id];
  if (!doc || doc.error) return { reason: "PMID " + id + " does not exist in PubMed." };

  let pubTypes = doc.pubtype ?? [];
  let meshTags = [];
  let pubtype_source = "esummary";
  if (!pubTypes.length) {
    const x = await efetchPubmedXml(id);
    if (x) { pubTypes = x.pubtypes; meshTags = x.meshTags; pubtype_source = "efetch XML PublicationTypeList"; }
  }
  const sc = inferSourceClass(pubTypes);
  const dc = classifyPubTypes(pubTypes, doc.title, meshTags);
  const cap = designClassTierCap(dc);
  return {
    record: {
      title: doc.title,
      journal: doc.fulljournalname ?? doc.source,
      source_published: String(doc.pubdate ?? "").slice(0, 4) || null,
      authors: (doc.authors ?? []).slice(0, 4).map((a) => a.name),
      author_count: (doc.authors ?? []).length,
      publication_types: pubTypes,
      pubtype_source,
      mesh_tags: meshTags,
      doi: (doc.articleids ?? []).find((a) => a.idtype === "doi")?.value ?? null,
      source_class_hint: sc.hint,
      source_class_note: sc.note,
      design_class: dc,
      tier_cap: cap,
    },
  };
}

async function resolveDoi(id) {
  const r = await getJsonRetry("https://api.crossref.org/works/" + encodeURIComponent(id));
  if (!r.ok) {
    return { reason: r.status === 404
      ? "DOI " + id + " is not registered with Crossref."
      : "Crossref lookup failed (HTTP " + r.status + ")." };
  }
  const m = r.json && r.json.message;
  if (!m) return { reason: "DOI " + id + " returned no record." };
  const year = m.issued?.["date-parts"]?.[0]?.[0] ?? m.created?.["date-parts"]?.[0]?.[0] ?? null;
  const sc = inferSourceClass([m.type, m.subtype]);
  // A registered DOI is not a published paper. Crossref type `posted-content` is a
  // preprint and its ceiling is T3, so the distinction is read off the record rather
  // than assumed from the fact that the id resolved.
  const isPreprint = m.type === "posted-content";
  return {
    record: {
      title: Array.isArray(m.title) ? m.title[0] : m.title,
      journal: (m["container-title"] ?? [])[0] ?? null,
      publisher: m.publisher,
      source_published: year ? String(year) : null,
      type: m.type,
      is_preprint: isPreprint,
      reference_count: m["reference-count"],
      source_class_hint: isPreprint ? "PREPRINT" : sc.hint,
      source_class_note: isPreprint
        ? "Crossref type posted-content = preprint, ceiling T3"
        : sc.note,
    },
  };
}

async function resolveNct(id) {
  const r = await getJsonRetry("https://clinicaltrials.gov/api/v2/studies/" + id + "?format=json");
  // v2 answers an unknown NCT with 400, not 404 (measured in the aka original:
  // NCT00000000 -> 400). Both mean the same thing to a caller and must read that
  // way, or a hallucinated trial id comes back as "lookup failed" and invites a
  // retry instead of a rewrite.
  if (!r.ok) {
    return { reason: (r.status === 404 || r.status === 400)
      ? id + " is not a registered trial on ClinicalTrials.gov."
      : "ClinicalTrials.gov lookup failed (HTTP " + r.status + ")." };
  }
  const p = r.json && r.json.protocolSection;
  if (!p) return { reason: id + " returned no protocol section." };
  const status = p.statusModule ?? {};
  const hasResults = r.json.hasResults === true;
  const leadClass = p.sponsorCollaboratorsModule?.leadSponsor?.class ?? null;
  return {
    record: {
      title: p.identificationModule?.briefTitle,
      sponsor: p.sponsorCollaboratorsModule?.leadSponsor?.name,
      sponsor_class: leadClass,
      phase: (p.designModule?.phases ?? []).join("/") || null,
      enrollment: p.designModule?.enrollmentInfo?.count ?? null,
      overall_status: status.overallStatus,
      source_published: String(status.studyFirstSubmitDate ?? "").slice(0, 4) || null,
      conditions: p.conditionsModule?.conditions ?? [],
      has_results: hasResults,
      // EPISTEMICS.md §4: REGISTRY ceiling is T4 -- "trial registered, results
      // unpublished". A registered trial is evidence that someone intended to look,
      // not evidence of what they found.
      source_class_hint: "REGISTRY",
      source_class_note: hasResults
        ? "results ARE posted on the registry -- still REGISTRY (T4) unless you ground on the peer-reviewed report instead"
        : "no results posted: this trial has not reported. Do not describe its outcome.",
      // sponsor_conflict lowers the tier ceiling by one (EPISTEMICS §4). An industry
      // lead sponsor is the machine-checkable half of that test.
      sponsor_conflict_hint: leadClass === "INDUSTRY",
    },
  };
}

async function resolveChembl(id) {
  const r = await getJsonRetry("https://www.ebi.ac.uk/chembl/api/data/molecule/" + id + ".json", { ua: false, timeoutMs: 45000 });
  if (!r.ok) {
    // ChEMBL ids are also target ids. Try that before declaring the id dead.
    const t = await getJsonRetry("https://www.ebi.ac.uk/chembl/api/data/target/" + id + ".json", { ua: false, timeoutMs: 45000 });
    if (t.ok && t.json && t.json.target_chembl_id) {
      return { record: {
        kind: "target",
        pref_name: t.json.pref_name,
        organism: t.json.organism,
        target_type: t.json.target_type,
        uniprot: (t.json.target_components ?? []).map((c) => c.accession).filter(Boolean),
        source_class_hint: null,
        source_class_note: "ChEMBL target record: an identifier, not a source. Ground the CLAIM on the assay's own paper.",
      } };
    }
    return { reason: id + " is neither a ChEMBL molecule nor a ChEMBL target (HTTP " + r.status + ")." };
  }
  const m = r.json;
  return { record: {
    kind: "molecule",
    pref_name: m.pref_name,
    max_phase: m.max_phase,
    molecule_type: m.molecule_type,
    formula: m.molecule_properties?.full_molformula ?? null,
    // A ChEMBL id proves the molecule exists. It does not evidence any claim about
    // it -- that needs the assay's citation. Said here because this is the exact
    // place a "grounded" edge quietly becomes an ungrounded one.
    source_class_hint: null,
    source_class_note: "ChEMBL id identifies the compound; it does not ground a claim about it. Cite the assay paper for that.",
  } };
}

async function resolvePubchem(id) {
  const r = await getJsonRetry(
    "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/" + id + "/property/Title,MolecularFormula,MolecularWeight/JSON",
    { host: "eutils" });
  if (!r.ok) return { reason: "PubChem CID " + id + " does not resolve (HTTP " + r.status + ")." };
  const p = r.json?.PropertyTable?.Properties?.[0];
  if (!p) return { reason: "PubChem CID " + id + " returned no properties." };
  return { record: {
    title: p.Title, formula: p.MolecularFormula, mw: p.MolecularWeight,
    source_class_hint: null,
    source_class_note: "PubChem CID identifies the compound; it does not ground a claim about it.",
  } };
}

async function resolveUniprot(id) {
  const r = await getJsonRetry("https://rest.uniprot.org/uniprotkb/" + id + ".json");
  if (!r.ok) return { reason: "UniProt " + id + " does not resolve (HTTP " + r.status + ")." };
  const j = r.json;
  const gateWarning = gate0WouldReject("uniprot", id);
  return { record: {
    protein: j.proteinDescription?.recommendedName?.fullName?.value ?? null,
    gene: (j.genes ?? [])[0]?.geneName?.value ?? null,
    organism: j.organism?.scientificName ?? null,
    reviewed: String(j.entryType ?? "").includes("Swiss-Prot"),
    source_class_hint: null,
    source_class_note: "UniProt accession identifies the protein; it does not ground a claim about it.",
    gate0_warning: gateWarning,
  } };
}

// NOTE (port): resolveArxiv stays because arxiv is in gate0's GROUNDING_KEYS and
// EPISTEMICS §2, but export.arxiv.org was NOT exercised by WP-1 (the 2026-09-21
// program's allowed-resolver list in COMMON_RULES #4 does not name arXiv, and the
// handoff's own task list never resolves an arxiv id here). Reconcile that list
// with EPISTEMICS §2 or drop the scheme -- an owner-level call.
async function resolveArxiv(id) {
  const r = await getJsonRetry("http://export.arxiv.org/api/query?id_list=" + id, { accept: "application/atom+xml" });
  if (!r.ok) return { reason: "arXiv lookup failed (HTTP " + r.status + ")." };
  const title = /<entry>[\s\S]*?<title>([\s\S]*?)<\/title>/.exec(r.text)?.[1]?.trim();
  if (!title) return { reason: "arXiv " + id + " returned no entry." };
  return { record: {
    title: title.replace(/\s+/g, " "),
    source_published: /<published>(\d{4})/.exec(r.text)?.[1] ?? null,
    source_class_hint: "PREPRINT",
    source_class_note: "arXiv is a preprint server: ceiling T3 (EPISTEMICS §4).",
  } };
}

const RESOLVERS = {
  pmid: resolvePmid, doi: resolveDoi, nct: resolveNct,
  chembl: resolveChembl, pubchem_cid: resolvePubchem,
  uniprot: resolveUniprot, arxiv: resolveArxiv,
};

/**
 * Resolve one identifier. The ONLY way an id enters the VERIFIED set.
 *
 * Never throws. A failed resolve is a normal, expected outcome -- most of Pass A's
 * output is supposed to die in Pass B -- and its message is written as a prompt
 * telling the model what to do next, not as a stack trace to reason about.
 */
export async function resolveId(scheme, value) {
  scheme = String(scheme ?? "").toLowerCase().trim();
  value = String(value ?? "").trim();

  if (!RESOLVERS[scheme]) {
    const why = (scheme === "url" || scheme === "corpus_ref")
      ? "'" + scheme + "' is not resolvable in this arm. A bare url is not evidence, and corpus_ref points into the patient corpus, which this machine deliberately does not carry. Ground on a pmid/doi/nct instead, or leave the edge UNGROUNDED with source_class: NONE."
      : "unknown grounding scheme '" + scheme + "'. Resolvable here: " + RESOLVABLE.join(", ") + ".";
    return { ok: false, scheme, id: value, reason: why };
  }
  if (!SHAPE[scheme].test(value)) {
    return { ok: false, scheme, id: value,
      reason: "'" + value + "' is not a well-formed " + scheme + " (expected " + SHAPE[scheme] + "). Not looked up." };
  }

  const cached = readCache(scheme, value);
  if (cached) {
    if (cached.ok) VERIFIED.set(scheme + ":" + value, cached.record);
    return Object.assign({}, cached, { scheme, id: value, cached: true });
  }

  const out = await RESOLVERS[scheme](value);
  const result = out.record
    ? { ok: true, scheme, id: value, record: out.record }
    : { ok: false, scheme, id: value, reason: out.reason };

  // Only cache settled answers. A transient network failure is not evidence that a
  // PMID is fake, and caching it as one would poison every later run.
  const transient = !out.record && /HTTP 0\b|HTTP 5\d\d|HTTP 429/.test(out.reason ?? "");
  if (!transient) writeCache(scheme, value, result);

  if (result.ok) VERIFIED.set(scheme + ":" + value, result.record);
  return result;
}

// ============================ SEARCH ============================
// Europe PMC rather than PubMed for discovery: it indexes PubMed plus preprints,
// returns open-access full text where it exists, and hands back PMID, DOI and PMCID
// together -- so a hit can be grounded without a second lookup.
async function searchEuropePmc(opts) {
  const { query, limit = 10, openAccessOnly = false } = opts ?? {};
  if (!query || !String(query).trim()) return { ok: false, reason: "search_literature needs a non-empty query." };
  const q = openAccessOnly ? "(" + query + ") AND OPEN_ACCESS:y" : query;
  const url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=" + encodeURIComponent(q)
    + "&format=json&pageSize=" + Math.min(limit, 25) + "&resultType=core";
  const r = await getJsonRetry(url, { ua: false, timeoutMs: 60000 });
  if (!r.ok) return { ok: false, reason: "Europe PMC search failed (HTTP " + r.status + "): " + r.text };
  const hits = (r.json?.resultList?.result ?? []).map((x) => ({
    pmid: x.pmid ?? null,
    doi: x.doi ?? null,
    pmcid: x.pmcid ?? null,
    title: x.title,
    journal: x.journalInfo?.journal?.title ?? null,
    year: x.pubYear,
    cited_by: x.citedByCount,
    pub_types: x.pubTypeList?.pubType ?? [],
    is_open_access: x.isOpenAccess === "Y",
    in_epmc_fulltext: x.inEPMC === "Y",
    abstract: String(x.abstractText ?? "").replace(/<[^>]+>/g, "").slice(0, 700) || null,
  }));
  return { ok: true, total: r.json?.hitCount ?? 0, returned: hits.length, hits };
}

// ============================ THE FALLBACK ============================
// Europe PMC is the better search -- it carries preprints, full text and all three
// identifiers at once -- but it is one operator, and on 2026-08-26 it served nginx
// 503s for minutes at a stretch while NCBI stayed up.
//
// The danger is not the downtime. It is that a failed search and an empty search
// are the same shape to a model: both mean "nothing came back". A Skeptic that
// concludes "no contradicting literature exists" because EBI was down has produced
// the exact false-confidence output this project exists to prevent. So the two are
// made structurally distinguishable: on total failure the caller gets ok:false and
// an explicit instruction NOT to treat it as absence of evidence, and before that
// happens we try a second, independently-operated index.
async function searchPubmed(opts) {
  const { query, limit = 10 } = opts ?? {};
  const es = await getJsonRetry(
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax="
      + Math.min(limit, 25) + "&term=" + encodeURIComponent(query) + "&" + EUTILS_TOOL,
    { host: "eutils" });
  if (!es.ok) return { ok: false, reason: "PubMed esearch failed (HTTP " + es.status + ")." };
  const ids = es.json?.esearchresult?.idlist ?? [];
  if (!ids.length) return { ok: true, total: 0, returned: 0, hits: [], source: "pubmed" };

  const su = await getJsonRetry(
    "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ids.join(",") + "&" + EUTILS_TOOL,
    { host: "eutils" });
  if (!su.ok) return { ok: false, reason: "PubMed esummary failed (HTTP " + su.status + ")." };

  const hits = ids.map((id) => {
    const d = su.json?.result?.[id] ?? {};
    return {
      pmid: id,
      doi: (d.articleids ?? []).find((a) => a.idtype === "doi")?.value ?? null,
      pmcid: (d.articleids ?? []).find((a) => a.idtype === "pmcid")?.value ?? null,
      title: d.title,
      journal: d.fulljournalname ?? d.source ?? null,
      year: String(d.pubdate ?? "").slice(0, 4) || null,
      cited_by: null,
      pub_types: d.pubtype ?? [],
      is_open_access: null,
      in_epmc_fulltext: null,
      // esummary carries no abstract. Saying so explicitly matters: silence here
      // would read as "this paper has no abstract", and a Skeptic would take the
      // absence as informative rather than as a limitation of the fallback index.
      abstract: null,
      abstract_note: "PubMed fallback: no abstract in this index. resolve pmid, or re-run the search when Europe PMC recovers, before judging this paper's content.",
    };
  });
  return { ok: true, total: Number(es.json?.esearchresult?.count ?? hits.length), returned: hits.length, hits, source: "pubmed" };
}

/**
 * Literature search. Europe PMC first, PubMed second, and an explicit refusal third.
 * The third branch is load-bearing -- see the comment above searchPubmed.
 */
export async function searchLiterature(opts) {
  const primary = await searchEuropePmc(opts);
  if (primary.ok) return Object.assign(primary, { source: "europepmc" });

  const fallback = await searchPubmed(opts);
  if (fallback.ok) {
    return Object.assign(fallback, {
      degraded: "Europe PMC was unavailable (" + primary.reason + "). These results come from PubMed instead: no abstracts, no preprints, no citation counts. Treat coverage as narrower than usual and say so in any edge grounded on this search.",
    });
  }
  return {
    ok: false,
    reason: "BOTH literature indexes failed (Europe PMC: " + primary.reason + " | PubMed: " + fallback.reason + "). "
      + "This is a TOOL FAILURE, not a finding. Do NOT conclude that no literature exists, do not write an edge asserting absence of evidence, and do not record a NULL_RESULT. Retry, or finish with complete:false and say the search was unavailable.",
  };
}

/**
 * Open-access full text, when Europe PMC has it. Free, and beats reasoning from an
 * abstract -- abstracts systematically omit the negative secondary outcomes and the
 * sample sizes the Skeptic and Statistician need.
 */
export async function fetchFullText(pmcid) {
  if (!/^PMC\d+$/.test(String(pmcid))) {
    return { ok: false, reason: "'" + pmcid + "' is not a PMCID (expected PMC followed by digits)." };
  }
  const r = await getJsonRetry("https://www.ebi.ac.uk/europepmc/webservices/rest/" + pmcid + "/fullTextXML",
    { accept: "application/xml", timeoutMs: 90000, ua: false });
  if (!r.ok) {
    return { ok: false, reason: "No open-access full text for " + pmcid + " (HTTP " + r.status + "). Use the abstract, and say in the edge that the abstract is what you used." };
  }
  const text = r.text
    .replace(/<\?xml[\s\S]*?\?>/g, "")
    .replace(/<!--[\s\S]*?-->/g, "")
    .replace(/<(table-wrap|inline-formula|disp-formula)[\s\S]*?<\/\1>/g, " [figure/table omitted] ")
    .replace(/<[^>]+>/g, " ")
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&amp;/g, "&")

    .replace(/\s+/g, " ")
    .trim();
  return { ok: true, pmcid, chars: text.length, text };
}

// ============================ PHARMACOVIGILANCE (openFDA FAERS) ============================
// Ported VERBATIM from aka@8f0f42e lab/resolve.mjs (2026-09-23, T5 of
// docs/HANDOFF-2026-09-23.md): openFDA is now on the allowed-host list
// (COMMON RULES v2 #4), so the 2026-09-21 "NOT PORTED" decision no longer binds.
// The only change from the aka original: every request goes through
// getJsonRetry with { host: "openfda" } so the shared 1 request/s/host throttle
// applies and responses flow through the same retry/backoff path as every
// other resolver here (the aka original had its own fetch path). The throttle
// gap for "openfda" is the default 1100 ms; the cache is swarm/.cache/resolver.
//
// openFDA FAERS. 13,496 reports carry akathisia as a reaction (verified 2026-08-26).
//
// Disproportionality is computed HERE, in code, from four counts the API returns --
// not by the model. A reporting odds ratio is arithmetic, and a model asked to
// "estimate" one produces a plausible number, which is the worst possible output
// because it is indistinguishable from a real one.
//
// WHAT AN ROR IS NOT. Not a rate, not a risk, not a probability that the drug caused
// anything. FAERS is spontaneous-report data: no denominator of exposed patients,
// and subject to notoriety bias (a drug in the news is reported more), indication
// bias, and duplicate reporting. A high ROR means "this pair is reported together
// more often than the database background" -- a hypothesis, not a finding.
// EPISTEMICS.md §1 puts a well-powered pharmacovigilance signal at T2, and that
// ceiling assumes exactly this caveat travels with it.
async function faersCount(search) {
  const r = await getJsonRetry("https://api.fda.gov/drug/event.json?search=" + encodeURIComponent(search) + "&limit=1", { host: "openfda" });
  if (r.ok) return r.json?.meta?.results?.total ?? 0;
  if (r.status === 404) return 0;   // openFDA returns 404 for an empty result set
  return null;                       // a genuine failure -- must stay distinct from zero
}

export async function faersSignal(opts) {
  const { drug, reaction = "akathisia" } = opts ?? {};
  if (!drug) return { ok: false, reason: "faers_signal needs a drug (generic name)." };
  const d = 'patient.drug.openfda.generic_name:"' + drug + '"';
  const x = 'patient.reaction.reactionmeddrapt:"' + reaction + '"';

  const [a, drugTotal, reacTotal, grandTotal] = await Promise.all([
    faersCount(d + " AND " + x),
    faersCount(d),
    faersCount(x),
    faersCount("_exists_:patient.drug.openfda.generic_name"),
  ]);

  if ([a, drugTotal, reacTotal, grandTotal].some((v) => v === null)) {
    return { ok: false, reason: "openFDA did not answer one of the four counts, so the ROR would be wrong. Not computed. Retry rather than reporting a partial number." };
  }
  if (a === 0) {
    return { ok: true, drug, reaction, a: 0, drug_total: drugTotal, reaction_total: reacTotal,
      interpretation: "No FAERS report pairs " + drug + " with " + reaction + ". That is an absence of REPORTS, not evidence of absence of the effect -- underreporting in FAERS is severe and unquantified." };
  }

  // 2x2: a = drug & reaction, b = drug & not-reaction, c = other drugs & reaction, d = rest.
  const b = drugTotal - a;
  const c = reacTotal - a;
  const dd = grandTotal - a - b - c;
  if (b <= 0 || c <= 0 || dd <= 0) {
    return { ok: false, reason: "degenerate 2x2 (b=" + b + " c=" + c + " d=" + dd + "); ROR undefined. Report the raw counts instead." };
  }

  const ror = (a / b) / (c / dd);
  const prr = (a / drugTotal) / (c / (grandTotal - drugTotal));
  // Woolf 95% CI on log(ROR). The LOWER bound is the number that matters: a signal
  // whose interval crosses 1 is not a signal, however large the point estimate.
  const se = Math.sqrt(1 / a + 1 / b + 1 / c + 1 / dd);
  const lo = Math.exp(Math.log(ror) - 1.96 * se);
  const hi = Math.exp(Math.log(ror) + 1.96 * se);

  return {
    ok: true, drug, reaction,
    counts: { a, b, c, d: dd, drug_total: drugTotal, reaction_total: reacTotal, database_total: grandTotal },
    ror: +ror.toFixed(2),
    ror_95ci: [+lo.toFixed(2), +hi.toFixed(2)],
    prr: +prr.toFixed(2),
    // EMA / Evans convention for a signal of disproportionate reporting.
    signal_of_disproportionate_reporting: a >= 3 && lo > 1,
    criteria: "Evans: a>=3 AND lower bound of the 95% CI of ROR > 1",
    caveat: "FAERS is spontaneous-report data with NO exposure denominator. An ROR is a reporting ratio, not a risk, rate or causal estimate, and is subject to notoriety, indication and duplicate-reporting bias. Never state it as an incidence. Cap at T2 and only with this caveat attached.",
  };
}

/** Which drugs are most co-reported with a reaction. Ranking only -- see the caveat. */
export async function faersTopDrugs(opts) {
  const { reaction = "akathisia", limit = 20 } = opts ?? {};
  const url = "https://api.fda.gov/drug/event.json?search="
    + encodeURIComponent('patient.reaction.reactionmeddrapt:"' + reaction + '"')
    + "&count=patient.drug.openfda.generic_name.exact&limit=" + limit;
  const r = await getJsonRetry(url, { host: "openfda" });
  if (!r.ok) return { ok: false, reason: "openFDA count query failed (HTTP " + r.status + ")." };
  return {
    ok: true, reaction,
    drugs: (r.json?.results ?? []).map((x) => ({ drug: x.term, reports: x.count })),
    caveat: "Raw co-report counts. These track prescription volume and reporting culture at least as much as any pharmacological effect -- aripiprazole outranking a rarely-prescribed drug says almost nothing on its own. Use faers_signal for disproportionality, which at least divides by the database background.",
  };
}
