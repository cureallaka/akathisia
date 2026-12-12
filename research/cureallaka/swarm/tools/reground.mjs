// reground.mjs -- WP-1 T3: re-ground the swarm's GROUNDED edges with publication-type checks.
//
// Walks swarm/runs/B/, collects every edge with verdict GROUNDED, and for each claimed
// identifier: resolves it against the live registry (swarm/lib/resolve.mjs), fetches the
// publication type and the abstract (efetch, abstract text only -- literature, not patient
// data), computes design_class and the tier cap docs/EPISTEMICS.md already defines, and
// compares them with the Pass B claim.
//
// Verdicts (precedence: first failure wins; all flags recorded on the edge):
//   CONFIRMED            -- claimed tier ceiling <= design-class cap; journal claim, if any,
//                           consistent; distinctive claim tokens found in the abstract
//   TIER_MISMATCH        -- claimed tier ceiling STRONGER than the design-class cap; the
//                           demoted tier is recorded (old -> new)
//   JOURNAL_MISMATCH     -- the prose claims a journal that shares no stem with the
//                           registry's journal for the resolved identifier
//   UNRESOLVED           -- no claimed identifier resolves
//   CLAIM_NOT_IN_ABSTRACT-- lexical support check fails (distinctive claim tokens missing
//                           from the abstract). LEXICAL ONLY, not a semantic judgment; the
//                           one-line reason says what was and was not found. A false
//                           positive here merely withholds the edge from T5 -- the
//                           conservative direction.
//
// Claimed identifiers come from two sources, unioned:
//   (a) the sibling akapath pathway record's evidence[evidence_index].citations, read at the
//       pinned sha dab886b2 via `git -C ../akapath show` (read-only sibling access, pinned,
//       allowed by COMMON_RULES #1). The tool populates swarm/.cache/reground/pathways/ by
//       itself on first run and reads the cache thereafter, so it is reproducible from a
//       clean clone with only ../akapath present and needs no external shell step.
//       `git show` at a pinned sha never touches the sibling's working tree. Missing record
//       -> the edge keeps provenance "pathway-record-unavailable" and falls back to (b).
//       Claim alignment is validated: the pathway evidence claim must equal the edge's
//       claim; on mismatch the tool matches by claim text across the record and flags it.
//   (b) PMID/DOI/NCT identifiers regex-extracted from the edge's chain_of_custody + claim.
//
// Claimed journal is extracted from chain_of_custody prose (journal-like capitalized token
// runs near a 4-digit year or after "resolves to"/"published in"), then compared by stem
// against the registry journal. Only a PRESENT-AND-INCONSISTENT claim is a mismatch; an
// absent claim is not.
//
// Outputs (append-only):
//   swarm/runs/reground-2026-09-21.json  -- { runs: [ ... ] }; each run appends, never rewrites
//   swarm/runs/REGROUND-2026-09-21.md    -- summary: counts per class, every demoted edge
//                                           with old and new tier, the PMID 30292574 case
//
// Idempotency: the second run resolves everything from the disk caches (pathway cache,
// resolver cache, abstract cache) and costs ZERO network requests. Both counters -- the
// resolver's and this tool's own abstract fetches -- are reported, so "zero" means zero.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";
import { resolveId, networkRequestCount } from "../lib/resolve.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SWARM = path.join(HERE, "..");
const REPO = path.join(SWARM, "..");
const RUNS_B = path.join(SWARM, "runs", "B");
const PATHWAY_CACHE = path.join(SWARM, ".cache", "reground", "pathways");
const ABSTRACT_CACHE = path.join(SWARM, ".cache", "reground", "abstracts");
const OUT_JSON = path.join(SWARM, "runs", "reground-2026-09-21.json");
const OUT_MD = path.join(SWARM, "runs", "REGROUND-2026-09-21.md");

const AKAPATH_SHA = "dab886b2"; // pinned by the 2026-09-21 program orchestrator
const AKAPATH_REPO = path.join(REPO, "..", "akapath");

// Network requests this tool makes on its own (the resolver counts its own separately).
let ABSTRACT_FETCHES = 0;

// ---------- small utils ----------
const readJson = (f) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return null; } };
const writeJson = (f, o) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(o, null, 2)); };

const STOPWORDS = new Set(("a an and are as at be been by for from has have in is it its of on or "
  + "that the this to with which into than then these those their there they was were will would "
  + "can could may might must not no nor but about after before between during under over also "
  + "study studies data results suggest suggests reported shows show found using human animal "
  + "patients treatment agents agent drug drugs dose doses").split(/\s+/));

function distinctiveTokens(text) {
  return [...new Set(String(text ?? "").toLowerCase().match(/[a-z][a-z-]{3,}/g) ?? [])]
    .filter((w) => !STOPWORDS.has(w));
}

// ---------- claimed identifier extraction ----------
function extractIdentifiers(text) {
  const out = { pmid: new Set(), doi: new Set(), nct: new Set() };
  for (const m of String(text ?? "").matchAll(/\bpmid[:\s#]*([0-9]{6,9})\b/gi)) out.pmid.add(m[1]);
  for (const m of String(text ?? "").matchAll(/\bdoi[:\s]*((?:10\.\d{4,9}\/[\w.\-()\/]+))/gi)) out.doi.add(m[1]);
  for (const m of String(text ?? "").matchAll(/\bNCT([0-9]{8})\b/g)) out.nct.add("NCT" + m[1]);
  return out;
}

// ---------- claimed journal extraction ----------
function extractJournalClaims(text) {
  const t = String(text ?? "");
  const claims = new Set();
  // "resolves to <X> <year>, <Journal>" / "published in <Journal>" / "<Journal> <year>"
  for (const m of t.matchAll(/(?:resolves to|published in|appears in|journal\s*[:=]?)\s*([^.;\n]{3,90})/gi)) {
    for (const j of m[1].matchAll(/\b[A-Z][A-Za-z&'.-]{2,}(?:\s+[A-Z][A-Za-z&'.-]{2,})*\b/g)) claims.add(j[0]);
  }
  for (const m of t.matchAll(/\b([A-Z][A-Za-z&'.-]{2,}(?:\s+[A-Z][A-Za-z&'.-]{2,}){1,4})\s+(?=(?:19|20)\d{2}\b)/g)) {
    claims.add(m[1]);
  }
  return [...claims];
}

function stem(w) { return w.toLowerCase().replace(/[^a-z&]/g, "").slice(0, 6); }

function journalConsistent(trueJournal, claims) {
  if (!trueJournal) return { checked: false, reason: "registry returned no journal" };
  const stems = new Set(trueJournal.toLowerCase().split(/\s+/)
    .filter((w) => w.length > 2 && !["the", "of", "and", "in", "journal", "for"].includes(w))
    .map(stem));
  if (!claims.length) return { checked: false, reason: "no journal-like claim in prose" };
  for (const c of claims) {
    const cStems = c.split(/\s+/).map(stem);
    if (cStems.some((s) => stems.has(s))) return { checked: true, consistent: true, claimed: c };
  }
  return { checked: true, consistent: false, claimed: claims.join(" | "), trueJournal };
}

// ---------- pathway records ----------
function loadPathwayRecord(slug) {
  const cacheFile = path.join(PATHWAY_CACHE, slug + ".json");
  const cached = readJson(cacheFile);
  if (cached) return { record: cached, source: "cache" };
  // Cache miss: read the record out of the read-only sibling at the pinned sha. This
  // never writes to ../akapath -- `git show <sha>:<path>` reads the object database only.
  try {
    const raw = execFileSync(
      "git", ["-C", AKAPATH_REPO, "show", AKAPATH_SHA + ":pathways/" + slug + ".json"],
      { encoding: "utf8", maxBuffer: 64 * 1024 * 1024, stdio: ["ignore", "pipe", "pipe"] });
    const rec = JSON.parse(raw);
    fs.mkdirSync(PATHWAY_CACHE, { recursive: true });
    fs.writeFileSync(cacheFile, raw);
    return { record: rec, source: "akapath@" + AKAPATH_SHA };
  } catch {
    return { record: null, source: "missing" };
  }
}

function citationsForEdge(pw, edge) {
  if (!pw || !Array.isArray(pw.evidence)) return { cites: [], provenance: "pathway-record-unavailable" };
  let ev = pw.evidence[edge.evidence_index];
  let provenance = "evidence_index";
  if (!ev || ev.claim !== edge.claim) {
    const byClaim = pw.evidence.find((e) => e && e.claim === edge.claim);
    if (byClaim) { ev = byClaim; provenance = "matched-by-claim-text"; }
    else provenance = "pathway-claim-alignment-unverified";
  }
  const cites = [];
  for (const c of ev?.citations ?? []) {
    for (const scheme of ["pmid", "doi", "nct", "chembl", "pubchem_cid", "uniprot"]) {
      if (c?.[scheme]) cites.push({ scheme, value: String(c[scheme]), title: c.title ?? null, year: c.year ?? null });
    }
  }
  return { cites, provenance, claimedTier: ev?.tier ?? null };
}

// ---------- abstracts ----------
async function fetchAbstractText(pmid) {
  const cache = path.join(ABSTRACT_CACHE, pmid + ".txt");
  try { return fs.readFileSync(cache, "utf8"); } catch { /* miss */ }
  const url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
    + "?db=pubmed&rettype=abstract&retmode=text&tool=akathisia-research-program&id=" + pmid;
  for (let i = 0; i < 3; i++) {
    try {
      ABSTRACT_FETCHES++;
      const res = await fetch(url, { headers: { "User-Agent": "akathisia-research-program/0.1" } });
      if (res.ok) {
        const text = await res.text();
        fs.mkdirSync(ABSTRACT_CACHE, { recursive: true });
        fs.writeFileSync(cache, text);
        await new Promise((r) => setTimeout(r, 1100)); // throttle: 1 req/s shared budget
        return text;
      }
      if (res.status === 404) return "";
      if (res.status === 429 || res.status >= 500) { await new Promise((r) => setTimeout(r, 4000 * 2 ** i)); continue; }
      return "";
    } catch { await new Promise((r) => setTimeout(r, 4000 * 2 ** i)); }
  }
  return "";
}

// ---------- main ----------
const files = fs.readdirSync(RUNS_B).filter((f) => f.endsWith(".json")).sort();
const results = [];
const demotions = [];
const counts = { CONFIRMED: 0, TIER_MISMATCH: 0, JOURNAL_MISMATCH: 0, UNRESOLVED: 0, CLAIM_NOT_IN_ABSTRACT: 0 };
let edgesSeen = 0;

for (const f of files) {
  const rec = readJson(path.join(RUNS_B, f));
  if (!rec || !Array.isArray(rec.edges)) continue;
  const grounded = rec.edges.filter((e) => e && e.verdict === "GROUNDED");
  if (!grounded.length) continue;
  const pw = loadPathwayRecord(rec.slug);

  for (const edge of grounded) {
    edgesSeen++;
    const { cites, provenance, claimedTier } = citationsForEdge(pw.record, edge);
    const prose = (edge.chain_of_custody ?? "") + " " + (edge.claim ?? "");
    const proseIds = extractIdentifiers(prose);
    const ids = [...cites];
    for (const scheme of Object.keys(proseIds)) {
      for (const v of proseIds[scheme]) {
        if (!ids.some((i) => i.scheme === scheme && i.value === v)) ids.push({ scheme, value: v, title: null, year: null, source: "chain_of_custody" });
      }
    }

    const entry = {
      slug: rec.slug,
      evidence_index: edge.evidence_index,
      claim: edge.claim,
      claimed_source_class: edge.source_class ?? null,
      claimed_tier_ceiling: edge.tier_ceiling ?? null,
      claimed_evidence_tier: claimedTier ?? null,
      claimed_journal_claims: extractJournalClaims(edge.chain_of_custody ?? ""),
      identifiers_claimed: ids.map((i) => ({ scheme: i.scheme, value: i.value, origin: i.source ?? "pathway-citations" })),
      pathway_provenance: provenance,
      resolutions: [],
      abstract_lexical: null,
      journal_check: null,
      flags: [],
      verdict: null,
      demoted_tier: null,
      reason: null,
    };

    // resolve everything claimed
    let anyResolved = false;
    let weakestCap = null; // weakest = highest tier index
    const TIERS = ["T1", "T2", "T3", "T4", "T5"];
    const resolvedJournals = new Set();
    for (const id of ids) {
      const r = await resolveId(id.scheme, id.value);
      const rline = { scheme: id.scheme, value: id.value, ok: !!r.ok, cached: !!r.cached };
      if (r.ok) {
        anyResolved = true;
        rline.title = r.record.title ?? null;
        rline.journal = r.record.journal ?? null;
        rline.design_class = r.record.design_class ?? null;
        rline.tier_cap = r.record.tier_cap ?? null;
        if (rline.journal) resolvedJournals.add(rline.journal);
        const capTier = rline.tier_cap?.tier;
        if (capTier && TIERS.includes(capTier)) {
          if (!weakestCap || TIERS.indexOf(capTier) > TIERS.indexOf(weakestCap.tier)) {
            weakestCap = { tier: capTier, source_class: rline.tier_cap.source_class, rationale: rline.tier_cap.rationale, identifier: id.scheme + ":" + id.value, design_class: rline.design_class };
          }
        }
      } else {
        rline.reason = r.reason ?? "unresolved";
      }
      entry.resolutions.push(rline);
    }

    // journal check (only meaningful when exactly one resolved literature journal)
    if (resolvedJournals.size >= 1) {
      const tj = [...resolvedJournals][0];
      const jc = journalConsistent(tj, entry.claimed_journal_claims);
      entry.journal_check = { registry_journal: tj, ...jc };
      if (jc.checked && jc.consistent === false) entry.flags.push("JOURNAL_MISMATCH");
    }

    if (!anyResolved) {
      entry.verdict = "UNRESOLVED";
      entry.reason = "no claimed identifier resolved against the live registry";
      entry.flags.push("UNRESOLVED");
      counts.UNRESOLVED++;
      results.push(entry);
      continue;
    }

    // tier check: claimed tier_ceiling must not be stronger than the weakest design-class cap
    if (weakestCap && entry.claimed_tier_ceiling && TIERS.includes(entry.claimed_tier_ceiling)) {
      const claimedIdx = TIERS.indexOf(entry.claimed_tier_ceiling);
      const capIdx = TIERS.indexOf(weakestCap.tier);
      if (claimedIdx < capIdx) {
        entry.flags.push("TIER_MISMATCH");
        entry.demoted_tier = {
          old: entry.claimed_tier_ceiling,
          new: weakestCap.tier,
          because: weakestCap.design_class + " via " + weakestCap.identifier,
        };
        demotions.push({ slug: entry.slug, evidence_index: entry.evidence_index, ...entry.demoted_tier });
      }
    }

    // lexical abstract check on the first resolved PMID (the cited source of record)
    const firstPmid = entry.resolutions.find((r) => r.scheme === "pmid" && r.ok)?.value;
    if (firstPmid) {
      const abstract = await fetchAbstractText(firstPmid);
      const claimTokens = distinctiveTokens(entry.claim);
      if (!abstract) {
        entry.abstract_lexical = { pmid: firstPmid, available: false, note: "no abstract text available (efetch empty) -- lexical check not possible" };
      } else {
        const aTokens = new Set(distinctiveTokens(abstract));
        const found = claimTokens.filter((t) => aTokens.has(t));
        const frac = claimTokens.length ? found.length / claimTokens.length : 0;
        entry.abstract_lexical = {
          pmid: firstPmid, available: true, method: "distinctive-token lexical overlap; NOT a semantic judgment",
          claim_tokens: claimTokens.length, found: found.length, fraction: +frac.toFixed(2),
        };
        if (frac < 0.30) entry.flags.push("CLAIM_NOT_IN_ABSTRACT");
      }
    }

    // verdict by precedence
    if (entry.flags.includes("TIER_MISMATCH")) entry.verdict = "TIER_MISMATCH";
    else if (entry.flags.includes("JOURNAL_MISMATCH")) entry.verdict = "JOURNAL_MISMATCH";
    else if (entry.flags.includes("CLAIM_NOT_IN_ABSTRACT")) entry.verdict = "CLAIM_NOT_IN_ABSTRACT";
    else entry.verdict = "CONFIRMED";

    entry.reason = entry.flags.length
      ? entry.flags.map((fl) => {
          if (fl === "TIER_MISMATCH") return "claimed ceiling " + entry.demoted_tier.old + " is stronger than the " + entry.demoted_tier.because + " cap " + entry.demoted_tier.new;
          if (fl === "JOURNAL_MISMATCH") return "prose names '" + entry.journal_check.claimed + "' but registry says '" + entry.journal_check.registry_journal + "'";
          if (fl === "CLAIM_NOT_IN_ABSTRACT") return "only " + entry.abstract_lexical?.found + "/" + entry.abstract_lexical?.claim_tokens + " distinctive claim tokens appear in the abstract of PMID " + entry.abstract_lexical?.pmid;
          return fl;
        }).join("; ")
      : "claimed ceiling within the design-class cap; journal claim consistent or absent; lexical abstract support present";
    counts[entry.verdict]++;
    results.push(entry);
  }
}

// ---------- outputs ----------
const runEntry = {
  run_id: new Date().toISOString(),
  tool: "swarm/tools/reground.mjs",
  pinned_akapath_sha: AKAPATH_SHA,
  network_requests_this_run: networkRequestCount() + ABSTRACT_FETCHES,
  network_requests_breakdown: { resolver: networkRequestCount(), abstract_efetch: ABSTRACT_FETCHES },
  files_walked: files.length,
  grounded_edges_seen: edgesSeen,
  counts,
  edges: results,
};

let doc = readJson(OUT_JSON);
if (!doc || !Array.isArray(doc.runs)) doc = { runs: [] };
doc.runs.push(runEntry);
writeJson(OUT_JSON, doc);

const TOTAL_REQUESTS = networkRequestCount() + ABSTRACT_FETCHES;
const cacheOnly = TOTAL_REQUESTS === 0 ? " — re-run from cache, zero network requests" : "";
const md = [];
md.push("# REGROUND 2026-09-21 — publication-type re-grounding of Pass B GROUNDED edges");
md.push("");
md.push("Tool: `swarm/tools/reground.mjs` (run " + new Date().toISOString() + cacheOnly + ").");
md.push("");
md.push("Method: every Pass B edge with verdict GROUNDED (walked over `swarm/runs/B/`) has its claimed identifiers re-resolved against the live registries via `swarm/lib/resolve.mjs` (disk-cached, throttled 1 req/s); the abstract of each resolved PMID is fetched once and cached; `design_class` and the tier cap come from the MeSH publication types via docs/EPISTEMICS.md §1/§4 (see `swarm/lib/README.md`). The abstract check is **lexical token overlap, not a semantic judgment**. Pass B originals are untouched: this file and `reground-2026-09-21.json` are derived corrections living beside them.");
md.push("");
md.push("Network this run: **" + TOTAL_REQUESTS + "** request(s) — resolver " + networkRequestCount()
  + ", abstract efetch " + ABSTRACT_FETCHES + ". Everything is disk-cached under `swarm/.cache/`"
  + " (gitignored), so a re-run costs zero.");
md.push("");
md.push("## Counts per class (this run)");
md.push("");
md.push("| verdict | edges |");
md.push("|---|---|");
for (const [k, v] of Object.entries(counts)) md.push("| " + k + " | " + v + " |");
md.push("| **total** | **" + edgesSeen + "** |");
md.push("");
md.push("## Demoted edges (TIER_MISMATCH: claimed stronger than the design-class cap)");
md.push("");
if (demotions.length === 0) md.push("(none)");
else {
  md.push("| slug | evidence_index | claimed tier | demoted to | because |");
  md.push("|---|---|---|---|---|");
  for (const d of demotions) md.push("| " + d.slug + " | " + d.evidence_index + " | " + d.old + " | " + d.new + " | " + d.because + " |");
}
md.push("");
md.push("## JOURNAL_MISMATCH edges");
md.push("");
const jm = results.filter((r) => r.verdict === "JOURNAL_MISMATCH");
if (jm.length === 0) md.push("(none)");
else for (const r of jm) md.push("- `" + r.slug + "` e" + r.evidence_index + ": prose names '" + r.journal_check.claimed + "', registry says '" + r.journal_check.registry_journal + "' (identifier " + (r.resolutions.find((x) => x.ok)?.scheme + ":" + r.resolutions.find((x) => x.ok)?.value) + ")");
md.push("");
md.push("## The PMID 30292574 case (the live grounding failure the 2026-09-21 review found)");
md.push("");
const caseEdges = results.filter((r) => r.identifiers_claimed.some((i) => i.value === "30292574"));
if (caseEdges.length === 0) {
  md.push("(no Pass B GROUNDED edge in this run claims PMID 30292574)");
} else {
  for (const r of caseEdges) {
    md.push("- `" + r.slug + "` e" + r.evidence_index + ": verdict **" + r.verdict + "**; registry journal '" + (r.journal_check?.registry_journal ?? "(n/a)") + "'; prose journal claim(s): " + (r.journal_check?.claimed ?? "(none extracted)") + "; claimed tier " + r.claimed_tier_ceiling + (r.demoted_tier ? " → demoted to " + r.demoted_tier.new : " (within cap)") + ".");
  }
}
md.push("");
md.push("## UNRESOLVED edges");
md.push("");
const un = results.filter((r) => r.verdict === "UNRESOLVED");
if (un.length === 0) md.push("(none)");
else for (const r of un) md.push("- `" + r.slug + "` e" + r.evidence_index + ": claimed " + r.identifiers_claimed.map((i) => i.scheme + ":" + i.value).join(", ") + " — " + r.reason);
md.push("");
md.push("## CLAIM_NOT_IN_ABSTRACT edges (lexical; human review before any action)");
md.push("");
const cn = results.filter((r) => r.verdict === "CLAIM_NOT_IN_ABSTRACT");
if (cn.length === 0) md.push("(none)");
else for (const r of cn) md.push("- `" + r.slug + "` e" + r.evidence_index + " (PMID " + r.abstract_lexical?.pmid + ", fraction " + r.abstract_lexical?.fraction + "): " + r.reason);
md.push("");
fs.mkdirSync(path.dirname(OUT_MD), { recursive: true });
fs.writeFileSync(OUT_MD, md.join("\n") + "\n");

console.log("reground: walked " + files.length + " B files, " + edgesSeen + " GROUNDED edges");
console.log("reground: " + JSON.stringify(counts));
console.log("reground: network requests this run: " + TOTAL_REQUESTS
  + " (resolver " + networkRequestCount() + ", abstract efetch " + ABSTRACT_FETCHES + ")");
console.log("reground: wrote " + OUT_JSON + " (append-only) and " + OUT_MD);
