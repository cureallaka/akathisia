#!/usr/bin/env node
// Publication-type audit of every verified citation in the corpus.
//
//   node tools/pubtype-audit.mjs [--apply] [--quiet] [--date YYYY-MM-DD]
//
// WHY THIS EXISTS
// ---------------
// `npm run verify` asks PubMed one question: does this PMID exist, and is its
// title roughly what the agent claimed? It never asks what KIND of paper it is.
// So a record can carry `tier: rct_human_adjacent` - weight 0.85, the second
// strongest rung on the scale in docs/SCORING.md - while its only verified
// citation is a hypothesis essay. The tier is then an unaudited model assertion
// that the verification pass silently blesses. That is a structural hole, not a
// one-off: nothing in the pipeline could have caught it.
//
// This tool closes the read side of it. For each citation whose
// verification.state is `verified` it resolves the paper's PublicationType list
// from E-utilities, maps that list to a DESIGN CEILING expressed in the repo's
// own evidence_tiers vocabulary (schema/enums.json - no new scale is invented
// here), and compares the ceiling with the tier the record claims.
//
// A ceiling is a falsification tool, not an endorsement. It says "the
// publication types cannot support anything above this". Most primary research
// articles are indexed only as "Journal Article", which says nothing about
// design; those come back `unresolved` and are never counted as overstatements.
//
// Zero cost: E-utilities is free and unauthenticated. Every response is cached
// under runs/pubtype-cache/ (gitignored), so a second run makes no requests.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, ENUMS, loadPathways, writeJSON, argFlag, nowISO, sleep } from './lib/core.mjs';

export const PUBTYPE_MAP_VERSION = 'pubtype-map/1.0.0';

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const TOOL_PARAM = 'akathisia-research-program'; // E-utilities courtesy id; no email is sent
const MIN_INTERVAL_MS = 1100;                    // <= 1 req/s: this IP is shared with sibling agents
const CACHE_DIR = path.join(DIRS.runs, 'pubtype-cache');

const TIER_W = ENUMS.evidence_tier_weights;
export const UNRESOLVED = 'unresolved';

// ---------------------------------------------------------------------------
// The mapping. Each PubMed publication type is either IGNORED (it carries no
// design information), or it licenses a ceiling drawn from ENUMS.evidence_tiers.
// The ceiling for a paper is the MAXIMUM over its informative types, mirroring
// how score.mjs takes the maximum tier over evidence[] rather than the mean.
// ---------------------------------------------------------------------------

// Carry no design information. "Journal Article" is PubMed's default container
// and is on nearly every record; the Research Support types describe funding.
export const IGNORED_TYPES = new Set([
  'Journal Article',
  'Research Support, N.I.H., Extramural',
  'Research Support, N.I.H., Intramural',
  'Research Support, Non-U.S. Gov\'t',
  'Research Support, U.S. Gov\'t, Non-P.H.S.',
  'Research Support, U.S. Gov\'t, P.H.S.',
  'Research Support, American Recovery and Reinvestment Act',
  'English Abstract',
  'Video-Audio Media',
  'Overall',
]);

export const TYPE_CEILING = {
  // Randomised human trial. Licenses the top of the scale; which rct_* rung a
  // record may claim is a question about the population, which pubtypes do not
  // answer, so the ceiling is the higher of the two.
  'Randomized Controlled Trial': 'rct_human_akathisia',
  'Randomized Controlled Trial, Veterinary': 'animal_adjacent',
  'Adaptive Clinical Trial': 'rct_human_akathisia',
  'Equivalence Trial': 'rct_human_akathisia',

  // Human trials that are not established as randomised.
  'Clinical Trial': 'open_label_human_akathisia',
  'Clinical Trial, Phase I': 'open_label_human_akathisia',
  'Clinical Trial, Phase II': 'open_label_human_akathisia',
  'Clinical Trial, Phase III': 'open_label_human_akathisia',
  'Clinical Trial, Phase IV': 'open_label_human_akathisia',
  'Clinical Trial Protocol': 'mechanistic_inference', // a protocol reports no results
  'Controlled Clinical Trial': 'open_label_human_akathisia',
  'Pragmatic Clinical Trial': 'open_label_human_akathisia',

  // Syntheses of human studies. Strong, but not themselves a trial in the
  // akathisia population, so they cap at the "adjacent" rung.
  'Meta-Analysis': 'rct_human_adjacent',
  'Systematic Review': 'rct_human_adjacent',
  'Practice Guideline': 'rct_human_adjacent',
  'Guideline': 'rct_human_adjacent',
  'Consensus Development Conference': 'rct_human_adjacent',
  'Consensus Development Conference, NIH': 'rct_human_adjacent',
  'Scientific Integrity Review': 'mechanistic_inference',

  // Primary human observation without randomisation.
  'Observational Study': 'case_series_human',
  'Observational Study, Veterinary': 'animal_adjacent',
  'Comparative Study': 'case_series_human',
  'Multicenter Study': 'case_series_human',
  'Twin Study': 'case_series_human',
  'Clinical Study': 'case_series_human',
  'Evaluation Study': 'case_series_human',
  'Validation Study': 'case_series_human',
  'Case Reports': 'case_report_human',

  // Argument, commentary and record-keeping. These report no new data at all,
  // so they cannot lift a pathway above reasoning alone. This is the rule the
  // 2026-09-21 review asked for: a paper whose only publication type is Review,
  // Editorial, Comment or Letter cannot support a trial-adjacent label.
  'Review': 'mechanistic_inference',
  'Editorial': 'mechanistic_inference',
  'Comment': 'mechanistic_inference',
  'Letter': 'mechanistic_inference',
  'News': 'mechanistic_inference',
  'Newspaper Article': 'mechanistic_inference',
  'Historical Article': 'mechanistic_inference',
  'Biography': 'mechanistic_inference',
  'Portrait': 'mechanistic_inference',
  'Address': 'mechanistic_inference',
  'Congress': 'mechanistic_inference',
  'Lecture': 'mechanistic_inference',
  'Introductory Journal Article': 'mechanistic_inference',
  'Personal Narrative': 'mechanistic_inference',
  'Published Erratum': 'mechanistic_inference',
  'Retraction of Publication': 'mechanistic_inference',
  'Retracted Publication': 'mechanistic_inference',
  'Expression of Concern': 'mechanistic_inference',
  'Autobiography': 'mechanistic_inference',
  'Bibliography': 'mechanistic_inference',
  'Directory': 'mechanistic_inference',
  'Interview': 'mechanistic_inference',
  'Legal Case': 'mechanistic_inference',
  'Patient Education Handout': 'mechanistic_inference',
};

// Types that affirmatively establish a human trial design. Used only for the
// `understated` verdict, so that a record claiming reasoning-grade evidence over
// a genuine randomised trial is surfaced too.
export const AFFIRMATIVE_TRIAL_TYPES = new Set([
  'Randomized Controlled Trial', 'Adaptive Clinical Trial', 'Equivalence Trial',
  'Clinical Trial', 'Clinical Trial, Phase I', 'Clinical Trial, Phase II',
  'Clinical Trial, Phase III', 'Clinical Trial, Phase IV',
  'Controlled Clinical Trial', 'Pragmatic Clinical Trial',
]);

const w = (tier) => (tier === UNRESOLVED ? null : (TIER_W[tier] ?? 0));

// The design ceiling for one paper: the maximum ceiling over its informative
// publication types, or `unresolved` when none of its types carry design
// information (the "Journal Article"-only case, which is the common one).
export function designClassFor(pubtypes) {
  const informative = (pubtypes || []).filter((t) => !IGNORED_TYPES.has(t));
  const known = informative.filter((t) => TYPE_CEILING[t] !== undefined);
  if (!known.length) return { design_class: UNRESOLVED, informative, unmapped: informative };
  let best = null;
  for (const t of known) {
    const c = TYPE_CEILING[t];
    if (best === null || TIER_W[c] > TIER_W[best]) best = c;
  }
  return {
    design_class: best,
    informative,
    unmapped: informative.filter((t) => TYPE_CEILING[t] === undefined),
  };
}

// A correction may only WEAKEN a tier, and it may never introduce a claim the
// record did not already make. Dropping `rct_human_adjacent` to the literal
// ceiling `open_label_human_akathisia` would swap a false randomisation claim
// for a false population claim - a melatonin-suppression experiment in healthy
// volunteers is not an akathisia study. So the replacement is the highest rung
// at or below the ceiling that adds no new claim about population, species or
// preparation. `mechanistic_inference` claims nothing, so a candidate always
// exists.
const claimsAkathisia = (t) => /akathisia/.test(t);
const claimsAnimal = (t) => /^animal_/.test(t);
const claimsInVitro = (t) => t === 'in_vitro';

export function proposeCorrection(claimedTier, designClass) {
  if (designClass === UNRESOLVED) return null;
  const ceilingW = TIER_W[designClass] ?? 0;
  if ((TIER_W[claimedTier] ?? 0) <= ceilingW) return null;
  const allowed = ENUMS.evidence_tiers.filter((t) => {
    if ((TIER_W[t] ?? 0) > ceilingW) return false;
    if (claimsAkathisia(t) && !claimsAkathisia(claimedTier)) return false;
    if (claimsAnimal(t) && !claimsAnimal(claimedTier)) return false;
    if (claimsInVitro(t) && !claimsInVitro(claimedTier) && !claimsAnimal(claimedTier)) return false;
    return true;
  });
  let best = 'mechanistic_inference';
  for (const t of allowed) if ((TIER_W[t] ?? 0) > (TIER_W[best] ?? 0)) best = t;
  return best;
}

export function verdictFor(claimedTier, designClass, pubtypes) {
  if (designClass === UNRESOLVED) {
    return { verdict: 'unresolved', note: 'publication types carry no design information (indexed only as Journal Article / funding annotations); the tier is neither confirmed nor contradicted' };
  }
  const claimedW = TIER_W[claimedTier] ?? 0;
  const ceilingW = TIER_W[designClass] ?? 0;
  if (claimedW > ceilingW) {
    return { verdict: 'overstated', note: `claimed ${claimedTier} (${claimedW}) exceeds what the publication types can support (${designClass}, ${ceilingW})` };
  }
  const affirmsTrial = (pubtypes || []).some((t) => AFFIRMATIVE_TRIAL_TYPES.has(t));
  if (affirmsTrial && claimedW < TIER_W.open_label_human_akathisia) {
    return { verdict: 'understated', note: `publication types establish a human trial design but the record claims only ${claimedTier} (${claimedW})` };
  }
  return { verdict: 'consistent', note: `claimed ${claimedTier} (${claimedW}) is within the ceiling the publication types support (${designClass}, ${ceilingW})` };
}

// ---------------------------------------------------------------------------
// Fetching. esummary first (it already returns a `pubtype` array), efetch XML
// as the fallback when esummary gives an empty or missing list.
// ---------------------------------------------------------------------------

let lastCall = 0;
async function throttled(url) {
  const wait = lastCall + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();
  let backoff = 2000;
  for (let attempt = 0; attempt < 4; attempt++) {
    const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
    if (res.ok) return res;
    if (res.status === 429 || res.status >= 500) {
      process.stderr.write(`  . HTTP ${res.status}, backing off ${backoff}ms\n`);
      await sleep(backoff);
      backoff *= 2;
      lastCall = Date.now();
      continue;
    }
    throw new Error(`E-utilities HTTP ${res.status}`);
  }
  throw new Error('E-utilities: exhausted retries');
}

const cachePath = (pmid, kind) => path.join(CACHE_DIR, `${pmid}.${kind}.json`);

function readCache(pmid, kind) {
  try { return JSON.parse(fs.readFileSync(cachePath(pmid, kind), 'utf8')); } catch { return null; }
}
function writeCache(pmid, kind, obj) {
  fs.mkdirSync(CACHE_DIR, { recursive: true });
  fs.writeFileSync(cachePath(pmid, kind), JSON.stringify(obj, null, 2) + '\n', 'utf8');
}

async function esummaryOne(pmid) {
  const hit = readCache(pmid, 'esummary');
  if (hit) return { ...hit, from_cache: true };
  const url = `${EUTILS}/esummary.fcgi?db=pubmed&retmode=json&id=${pmid}&tool=${TOOL_PARAM}`;
  const res = await throttled(url);
  const json = await res.json();
  const rec = json.result?.[String(pmid)] || null;
  const out = rec && !rec.error
    ? { pmid: String(pmid), pubtypes: rec.pubtype || [], journal: rec.fulljournalname || rec.source || '', year: Number((rec.pubdate || '').slice(0, 4)) || null, title: rec.title || '', fetched_at: nowISO() }
    : { pmid: String(pmid), pubtypes: [], journal: '', year: null, title: '', error: rec?.error || 'not in esummary result', fetched_at: nowISO() };
  writeCache(pmid, 'esummary', out);
  return { ...out, from_cache: false };
}

const decode = (s) => String(s)
  .replace(/<[^>]+>/g, '')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'")
  .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#([0-9]+);/g, (_, d) => String.fromCodePoint(Number(d)))
  .trim();

// Deliberately a regex scrape rather than an XML dependency: AGENTS.md's
// offline-first stance is why validate.mjs is hand-rolled too, and the shape we
// need out of efetch is three flat element lists.
export function parseEfetchXML(xml, pmid) {
  const types = [];
  const listMatch = xml.match(/<PublicationTypeList>([\s\S]*?)<\/PublicationTypeList>/);
  if (listMatch) {
    for (const m of listMatch[1].matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)) {
      const t = decode(m[1]);
      if (t) types.push(t);
    }
  }
  const journal = decode((xml.match(/<Journal>[\s\S]*?<Title>([\s\S]*?)<\/Title>/) || [])[1] || '');
  const yearRaw = (xml.match(/<PubDate>[\s\S]*?<Year>([0-9]{4})<\/Year>/) || [])[1]
    || (xml.match(/<PubMedPubDate[^>]*PubStatus="pubmed"[^>]*>[\s\S]*?<Year>([0-9]{4})<\/Year>/) || [])[1];
  const title = decode((xml.match(/<ArticleTitle[^>]*>([\s\S]*?)<\/ArticleTitle>/) || [])[1] || '');
  return { pmid: String(pmid), pubtypes: types, journal, year: Number(yearRaw) || null, title };
}

async function efetchOne(pmid) {
  const hit = readCache(pmid, 'efetch');
  if (hit) return { ...hit, from_cache: true };
  const url = `${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&id=${pmid}&tool=${TOOL_PARAM}`;
  const res = await throttled(url);
  const xml = await res.text();
  const out = { ...parseEfetchXML(xml, pmid), fetched_at: nowISO() };
  writeCache(pmid, 'efetch', out);
  return { ...out, from_cache: false };
}

export async function resolvePubtypes(pmid) {
  const sum = await esummaryOne(pmid);
  if (sum.pubtypes && sum.pubtypes.length) return { ...sum, source: sum.from_cache ? 'esummary (cached)' : 'esummary' };
  const fet = await efetchOne(pmid);
  return {
    ...fet,
    journal: fet.journal || sum.journal,
    year: fet.year || sum.year,
    title: fet.title || sum.title,
    source: fet.pubtypes.length ? (fet.from_cache ? 'efetch (cached)' : 'efetch') : 'unresolved',
  };
}

// ---------------------------------------------------------------------------
// Audit
// ---------------------------------------------------------------------------

export function collectVerifiedCitations(items) {
  const rows = [];
  for (const { file, data } of items) {
    for (const [ei, e] of (data.evidence || []).entries()) {
      for (const [ci, c] of (e.citations || []).entries()) {
        if (c.verification?.state !== 'verified') continue;
        rows.push({
          file,
          slug: data.slug,
          evidence_index: ei,
          citation_index: ci,
          pmid: c.pmid ? String(c.pmid) : null,
          claimed_title: c.title || null,
          claimed_year: c.year ?? null,
          claimed_tier: e.tier,
          claim: e.claim,
          record_scores_before: data.scores ? { ...data.scores } : null,
        });
      }
    }
  }
  return rows;
}

// The corrections sidecar is the durable record of what the audit FOUND. Once a
// tier is corrected the live corpus no longer shows the overstatement, so a
// re-run would otherwise report 0/20 and quietly erase the finding. Rendering
// reads `tier_before` from here so the audit keeps reporting the corpus as
// found, and reports the applied correction beside it.
const correctionsPath = (date) => path.join(DIRS.runs, `pubtype-corrections-${date}.json`);
function loadCorrections(date) {
  try { return JSON.parse(fs.readFileSync(correctionsPath(date), 'utf8')); } catch { return null; }
}
const corrKey = (slug, ei) => `${slug}#${ei}`;

// Dense 1-based ranking of every record by translational_readiness, descending,
// ties broken by slug so the number is reproducible.
export function rankByTranslational(items) {
  const sorted = [...items].sort((a, b) => {
    const d = (b.data.scores?.translational_readiness ?? 0) - (a.data.scores?.translational_readiness ?? 0);
    return d !== 0 ? d : String(a.data.slug).localeCompare(String(b.data.slug));
  });
  const m = new Map();
  sorted.forEach((x, i) => m.set(x.data.slug, i + 1));
  return m;
}

async function main() {
  const APPLY = !!argFlag('apply', false);
  const APPLY_CORRECTIONS = !!argFlag('apply-corrections', false);
  const QUIET = !!argFlag('quiet', false);
  const DATE = String(argFlag('date', new Date().toISOString().slice(0, 10)));

  const items = loadPathways();
  const rows = collectVerifiedCitations(items);
  const pmids = [...new Set(rows.map((r) => r.pmid).filter(Boolean))];

  console.log(`\nakapath pubtype-audit: ${items.length} records, ${rows.length} verified citation(s), ${pmids.length} distinct PMID(s)`);

  const resolved = new Map();
  let requests = 0;
  for (const pmid of pmids) {
    const before = fs.existsSync(cachePath(pmid, 'esummary'));
    const r = await resolvePubtypes(pmid);
    if (!before) requests++;
    resolved.set(pmid, r);
    if (!QUIET) console.log(`  ${pmid}  ${r.source.padEnd(18)} [${(r.pubtypes || []).join(', ') || '-'}]`);
  }
  console.log(`  network requests this run: ${requests} (cache: ${CACHE_DIR})`);

  const prior = loadCorrections(DATE);
  const priorByKey = new Map((prior?.corrections || []).map((c) => [corrKey(c.slug, c.evidence_index), c]));

  const tally = { consistent: 0, overstated: 0, understated: 0, unresolved: 0 };
  const unmappedSeen = new Set();
  const out = [];
  for (const r of rows) {
    const meta = r.pmid ? resolved.get(r.pmid) : null;
    const pubtypes = meta?.pubtypes || [];
    const dc = designClassFor(pubtypes);
    for (const u of dc.unmapped) unmappedSeen.add(u);
    // Report the tier AS FOUND, not as corrected - see loadCorrections above.
    const applied = priorByKey.get(corrKey(r.slug, r.evidence_index)) || null;
    const asFound = applied ? applied.tier_before : r.claimed_tier;
    const v = verdictFor(asFound, dc.design_class, pubtypes);
    tally[v.verdict]++;
    out.push({
      slug: r.slug,
      evidence_index: r.evidence_index,
      citation_index: r.citation_index,
      pmid: r.pmid,
      claimed_tier: asFound,
      claimed_tier_weight: TIER_W[asFound] ?? null,
      proposed_tier: proposeCorrection(asFound, dc.design_class),
      correction_applied: applied ? applied.tier_after : null,
      tier_on_disk: r.claimed_tier,
      claimed_title: r.claimed_title,
      actual_title: meta?.title || null,
      journal: meta?.journal || null,
      year: meta?.year ?? null,
      publication_types: pubtypes,
      informative_publication_types: dc.informative,
      design_class: dc.design_class,
      design_class_weight: w(dc.design_class),
      verdict: v.verdict,
      note: v.note,
      resolved_by: meta?.source || 'none',
      record_translational_readiness: r.record_scores_before?.translational_readiness ?? null,
      record_evidence_strength: r.record_scores_before?.evidence_strength ?? null,
      record_best_evidence_tier: r.record_scores_before?.best_evidence_tier ?? null,
    });
  }

  const report = {
    generated_at: nowISO(),
    generated_by: 'tools/pubtype-audit.mjs',
    mapping_version: PUBTYPE_MAP_VERSION,
    corpus: { records: items.length, verified_citations: rows.length, distinct_pmids: pmids.length },
    summary: {
      ...tally,
      overstatement_rate: rows.length ? Number((tally.overstated / rows.length).toFixed(3)) : null,
      overstatement_fraction: `${tally.overstated}/${rows.length}`,
    },
    unmapped_publication_types: [...unmappedSeen].sort(),
    mapping: { ignored: [...IGNORED_TYPES].sort(), ceilings: TYPE_CEILING },
    rows: out,
    corrections: (prior?.corrections || []).map((c) => {
      const rec = items.find((x) => x.data.slug === c.slug);
      return { ...c, scores_after: rec?.data?.scores ? { ...rec.data.scores } : null };
    }),
    corrections_source: prior ? path.basename(correctionsPath(DATE)) : null,
  };
  if (report.corrections.length) {
    const rank = rankByTranslational(items);
    for (const c of report.corrections) c.rank_after = rank.get(c.slug) ?? null;
  }

  const jsonPath = path.join(DIRS.runs, `pubtype-audit-${DATE}.json`);
  writeJSON(jsonPath, report);
  const mdPath = path.join(DIRS.runs, `PUBTYPE-AUDIT-${DATE}.md`);
  fs.writeFileSync(mdPath, renderMarkdown(report), 'utf8');

  console.log(`\n  consistent   ${tally.consistent}`);
  console.log(`  overstated   ${tally.overstated}`);
  console.log(`  understated  ${tally.understated}`);
  console.log(`  unresolved   ${tally.unresolved}`);
  console.log(`  overstatement rate: ${tally.overstated}/${rows.length}`);
  console.log(`\n  wrote ${path.relative(DIRS.root, jsonPath)}`);
  console.log(`  wrote ${path.relative(DIRS.root, mdPath)}`);

  if (APPLY) {
    // Stamp the resolved metadata onto the citations themselves. Nothing under
    // `scores` is touched here - AGENTS.md's one rule. Tier corrections are a
    // separate, deliberate edit followed by `npm run score`.
    let touched = 0;
    for (const { file, data } of items) {
      let dirty = false;
      for (const e of data.evidence || []) {
        for (const c of e.citations || []) {
          if (c.verification?.state !== 'verified' || !c.pmid) continue;
          const meta = resolved.get(String(c.pmid));
          if (!meta) continue;
          const dc = designClassFor(meta.pubtypes || []);
          c.publication_types = meta.pubtypes || [];
          c.design_class = dc.design_class;
          dirty = true;
        }
      }
      if (dirty) { writeJSON(file, data); touched++; }
    }
    console.log(`  --apply: stamped publication_types + design_class on ${touched} record(s). Run \`npm run score\` next; it will not change unless a tier changed.`);
  }

  if (APPLY_CORRECTIONS) {
    // Weakens overstated `evidence[].tier` values ONLY. `tier` is an
    // agent-authored judgement, which is exactly the kind of field a correction
    // is allowed to touch. Nothing under `scores` is written here - AGENTS.md's
    // one rule - so `npm run score` must be run afterwards for the numbers to
    // move. That is the point: the scorer, not this tool, decides the score.
    if (prior) {
      console.log(`\n  --apply-corrections: ${path.basename(correctionsPath(DATE))} already exists; refusing to re-apply. Delete it to redo.`);
    } else {
      const rankBefore = rankByTranslational(items);
      const corrections = [];
      const byFile = new Map(items.map((x) => [x.data.slug, x]));
      for (const r of out) {
        if (r.verdict !== 'overstated' || !r.proposed_tier) continue;
        const rec = byFile.get(r.slug);
        const entry = rec.data.evidence[r.evidence_index];
        if (entry.tier === r.proposed_tier) continue;
        corrections.push({
          slug: r.slug,
          evidence_index: r.evidence_index,
          pmid: r.pmid,
          tier_before: entry.tier,
          tier_after: r.proposed_tier,
          design_class: r.design_class,
          publication_types: r.publication_types,
          reason: r.note,
          scores_before: { ...rec.data.scores },
          rank_before: rankBefore.get(r.slug) ?? null,
        });
        entry.tier = r.proposed_tier;
      }
      const dirtySlugs = new Set(corrections.map((c) => c.slug));
      for (const slug of dirtySlugs) writeJSON(byFile.get(slug).file, byFile.get(slug).data);
      writeJSON(correctionsPath(DATE), {
        generated_at: nowISO(),
        generated_by: 'tools/pubtype-audit.mjs --apply-corrections',
        mapping_version: PUBTYPE_MAP_VERSION,
        rule: 'A correction only weakens a tier to the highest rung at or below the publication-type ceiling that introduces no new claim about population, species or preparation.',
        corrections,
      });
      console.log(`\n  --apply-corrections: rewrote ${corrections.length} evidence tier(s) across ${dirtySlugs.size} record(s).`);
      console.log(`  wrote ${path.relative(DIRS.root, correctionsPath(DATE))}`);
      console.log(`  NOW RUN: npm run score   (no score has changed yet - this tool never writes one)`);
    }
  }

  if (!APPLY && !APPLY_CORRECTIONS) {
    console.log(`  (read-only; --apply stamps publication_types + design_class, --apply-corrections weakens overstated tiers)`);
  }
}

function renderMarkdown(rep) {
  const L = [];
  const s = rep.summary;
  L.push(`# Publication-type audit of the verified citations — ${rep.generated_at.slice(0, 10)}`);
  L.push('');
  L.push(`Generated by \`tools/pubtype-audit.mjs\` (mapping \`${rep.mapping_version}\`) at ${rep.generated_at}.`);
  L.push(`Corpus: ${rep.corpus.records} records, **${rep.corpus.verified_citations} verified citations** across ${rep.corpus.distinct_pmids} distinct PMIDs.`);
  L.push('');
  L.push('## What this audits, and what it does not');
  L.push('');
  L.push('`npm run verify` asks PubMed whether a PMID exists and whether its title resembles');
  L.push('what the generator claimed. It never asks what kind of study the paper is. This audit');
  L.push('adds that one question, and only that one.');
  L.push('');
  L.push('For each verified citation the paper\'s MEDLINE PublicationType list is resolved from');
  L.push('E-utilities and mapped to a **design ceiling** expressed in the repo\'s own');
  L.push('`evidence_tiers` vocabulary (`schema/enums.json`). No new scale is introduced. The');
  L.push('ceiling is a falsification tool: it states the strongest tier the publication types');
  L.push('*can* support, never that the paper actually supports the claim made of it.');
  L.push('');
  L.push('Still true after this audit, and worth stating plainly: **nobody has read these');
  L.push('papers.** A `consistent` verdict means the study design is not contradicted by the');
  L.push('index. It does not mean the paper says what the record says it says.');
  L.push('');
  L.push('Most primary research is indexed only as `Journal Article`, which carries no design');
  L.push('information. Those citations are reported `unresolved` and are never counted as');
  L.push('overstatements.');
  L.push('');
  L.push('## Result');
  L.push('');
  L.push(`| verdict | n | of ${rep.corpus.verified_citations} |`);
  L.push('|---|---:|---|');
  L.push(`| consistent | ${s.consistent} | ${s.consistent}/${rep.corpus.verified_citations} |`);
  L.push(`| **overstated** | **${s.overstated}** | **${s.overstatement_fraction}** |`);
  L.push(`| understated | ${s.understated} | ${s.understated}/${rep.corpus.verified_citations} |`);
  L.push(`| unresolved | ${s.unresolved} | ${s.unresolved}/${rep.corpus.verified_citations} |`);
  L.push('');
  L.push(`**Overstatement rate: ${s.overstatement_fraction}** of the verified citations (${(s.overstatement_rate * 100).toFixed(1)}%).`);
  L.push('');
  if (rep.corrections_source) {
    L.push(`The verdict column reports the corpus **as found**. Corrections have since been`);
    L.push(`applied and are listed below; the tier now on disk is in \`runs/${rep.corrections_source}\`,`);
    L.push('so re-running this audit does not erase the finding.');
    L.push('');
  }
  L.push('## Per-citation');
  L.push('');
  L.push('| # | record | PMID | claimed tier | publication types | design ceiling | verdict |');
  L.push('|---:|---|---|---|---|---|---|');
  rep.rows.forEach((r, i) => {
    const pts = (r.publication_types || []).join('; ') || '—';
    const mark = r.verdict === 'overstated' ? `**${r.verdict}**` : r.verdict;
    L.push(`| ${i + 1} | \`${r.slug}\` | [${r.pmid}](https://pubmed.ncbi.nlm.nih.gov/${r.pmid}/) | \`${r.claimed_tier}\` (${r.claimed_tier_weight}) | ${pts} | \`${r.design_class}\`${r.design_class_weight === null ? '' : ` (${r.design_class_weight})`} | ${mark} |`);
  });
  L.push('');
  L.push('### Notes, per citation');
  L.push('');
  rep.rows.forEach((r, i) => {
    L.push(`${i + 1}. **\`${r.slug}\`** / evidence[${r.evidence_index}].citations[${r.citation_index}] — PMID ${r.pmid}`);
    L.push(`   - resolved by: ${r.resolved_by}${r.journal ? `; *${r.journal}*` : ''}${r.year ? `, ${r.year}` : ''}`);
    if (r.actual_title) L.push(`   - PubMed title: "${r.actual_title}"`);
    L.push(`   - ${r.note}`);
    if (r.proposed_tier) {
      L.push(`   - proposed correction: \`${r.claimed_tier}\` → \`${r.proposed_tier}\`` +
        (r.correction_applied ? ` — **applied** (tier on disk is now \`${r.tier_on_disk}\`)` : ' — not yet applied'));
    }
    L.push('');
  });

  if (rep.corrections && rep.corrections.length) {
    L.push('## Corrections applied');
    L.push('');
    L.push('Each correction rewrites one agent-authored `evidence[].tier` and nothing else.');
    L.push('**No score was written by this tool.** The numbers below moved because `npm run score`');
    L.push('recomputed them from the corrected judgements, which is the repository\'s one');
    L.push('inviolable rule (`AGENTS.md`: *no agent writes a score, ever*).');
    L.push('');
    L.push('Correction rule: *a correction only weakens a tier, to the highest rung at or below');
    L.push('the publication-type ceiling that introduces no new claim about population, species or');
    L.push('preparation.* This is why the two `Clinical Trial` papers below drop to');
    L.push('`case_series_human` rather than to the literal ceiling `open_label_human_akathisia` —');
    L.push('the latter would trade a false randomisation claim for a false population claim.');
    L.push('');
    L.push('| record | evidence[] | tier before → after | evidence_strength | translational_readiness | rank by translational_readiness |');
    L.push('|---|---:|---|---|---|---|');
    for (const c of rep.corrections) {
      const b = c.scores_before || {}, a = c.scores_after || {};
      L.push(`| \`${c.slug}\` | ${c.evidence_index} | \`${c.tier_before}\` → \`${c.tier_after}\` | ${b.evidence_strength} → ${a.evidence_strength} | **${b.translational_readiness} → ${a.translational_readiness}** | #${c.rank_before} → #${c.rank_after} |`);
    }
    L.push('');
    L.push('`composite` and `discovery_value` are unaffected by design: `composite` deliberately');
    L.push('does not discount for weak evidence (`docs/SCORING.md` step 4), and `discovery_value`');
    L.push('is `composite × (1 − evidence_strength)`, so it *rises* as a tier is corrected down.');
    L.push('That is the intended behaviour — a mechanism whose evidence turns out to be thinner');
    L.push('than claimed becomes more interesting to test, not less.');
    L.push('');
  }

  L.push('## The mapping');
  L.push('');
  L.push('Publication types that carry no design information are ignored outright:');
  L.push('');
  L.push(rep.mapping.ignored.map((t) => `\`${t}\``).join(', ') + '.');
  L.push('');
  L.push('Everything else licenses a ceiling. A paper\'s ceiling is the maximum over its');
  L.push('informative types, mirroring how `tools/lib/score.mjs` takes the maximum tier over');
  L.push('`evidence[]` rather than the mean.');
  L.push('');
  L.push('| publication type | ceiling |');
  L.push('|---|---|');
  for (const [t, c] of Object.entries(rep.mapping.ceilings)) L.push(`| ${t} | \`${c}\` |`);
  L.push('');
  if (rep.unmapped_publication_types.length) {
    L.push('Publication types seen in this corpus that the mapping does not cover (treated as');
    L.push('carrying no ceiling, i.e. they can never trigger an overstatement):');
    L.push('');
    L.push(rep.unmapped_publication_types.map((t) => `\`${t}\``).join(', ') + '.');
    L.push('');
  }
  L.push('## Provenance');
  L.push('');
  L.push('- Machine-readable twin: `runs/pubtype-audit-' + rep.generated_at.slice(0, 10) + '.json`.');
  L.push('- Every E-utilities response is cached under `runs/pubtype-cache/` (gitignored), so');
  L.push('  re-running this audit makes no network requests.');
  L.push('- Requests were rate-limited to one per second and carried `tool=akathisia-research-program`.');
  L.push('  No email address was sent.');
  L.push('');
  return L.join('\n') + '\n';
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('pubtype-audit.mjs')) {
  main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
}
