#!/usr/bin/env node
// T2 apply tool (2026-09-23): turn Pass C verdicts into corpus state.
//
//   node tools/apply-falsification.mjs           dry-run: prints every planned write
//   node tools/apply-falsification.mjs --apply   performs them
//
// Trust model: verdicts come from a model judgement (same family as the
// generator), so this tool enforces the deterministic part itself:
//   - every REFUTED/WEAKENED finding's `quote` must be a whitespace-normalised
//     substring of the cached abstract for its PMID (cached under
//     runs/<run>/cache/abstracts/), and the PMID must be in that
//     cache. A refused finding is reported and NOT written.
//   - the appended evidence tier is the LOWER of the skeptic's proposed tier
//     and the paper's design-class ceiling (tools/pubtype-audit.mjs mapping).
// What it writes, and nothing else:
//   REFUTED / WEAKENED:
//     - one evidence entry per finding: {tier, claim, phenotypes,
//       direction: 'refutes', citations: [{pmid, title, year, source_note
//       (embeds the verbatim quote + tag), verification: {state: 'unchecked'}}]}
//     - status -> 'contested', review_notes line, provenance.enriched_by
//       gains the run tag (--run <id>, default falsify-2026-09-23)
//   SURVIVED_SEARCHED / INSUFFICIENT:
//     - a review_notes line only
//   Never touches: phenotype_ratings, mechanism, interventions, existing
//   evidence entries, or anything under `scores` (AGENTS.md's one rule).
//   Idempotent: re-running skips findings already tagged with this pass.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, ENUMS, loadPathways, writeJSON, argFlag } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';
import { designClassFor } from './pubtype-audit.mjs';
import { runIdFromArgv, resolveFalsifyRun, maybePrintPaths } from './lib/falsify-run.mjs';

const RUN = resolveFalsifyRun(runIdFromArgv(process.argv));
maybePrintPaths(RUN);
const BASE = RUN.BASE;
const VERDICTS = RUN.VERDICTS;
const ABS_CACHE = path.join(BASE, 'cache', 'abstracts');
const TAG = RUN.TAG;
const APPLY = !!argFlag('apply', false);

const TIER_W = ENUMS.evidence_tier_weights;
const normaliseWs = (s) => String(s || '').replace(/\s+/g, ' ').trim();
const alreadyTagged = (rec) => (rec.evidence || []).some((e) => (e.citations || []).some((c) => String(c.source_note || '').includes(`[${TAG}]`)));
const recHasNote = (rec, line) => (rec.review_notes || []).some((n) => n === line);

// Highest rung at or below the ceiling that adds no new claim about population,
// species or preparation relative to the proposal (same shape as the
// pubtype-audit correction rule, applied to the CONTRA side).
function cappedTier(proposed, ceiling) {
  if (!proposed || ceiling === 'unresolved' || TIER_W[proposed] === undefined) return proposed || 'mechanistic_inference';
  const ceilingW = TIER_W[ceiling] ?? 0;
  if (TIER_W[proposed] <= ceilingW) return proposed;
  const claimsAkathisia = (t) => /akathisia/.test(t);
  const claimsAnimal = (t) => /^animal_/.test(t);
  const claimsInVitro = (t) => t === 'in_vitro';
  const allowed = Object.keys(TIER_W).filter((t) => {
    if ((TIER_W[t] ?? 0) > ceilingW) return false;
    if (claimsAkathisia(t) && !claimsAkathisia(proposed)) return false;
    if (claimsAnimal(t) && !claimsAnimal(proposed)) return false;
    if (claimsInVitro(t) && !claimsInVitro(proposed) && !claimsAnimal(proposed)) return false;
    return true;
  });
  let best = 'mechanistic_inference';
  for (const t of allowed) if ((TIER_W[t] ?? 0) > (TIER_W[best] ?? 0)) best = t;
  return best;
}

const verdicts = JSON.parse(fs.readFileSync(VERDICTS, 'utf8'));
const done = verdicts.items.filter((x) => x.status === 'done');
if (!done.length) { console.log('no done verdict items to apply'); process.exit(0); }

const bySlug = new Map(loadPathways().map((x) => [x.data.slug, x]));

let refusals = 0, already = 0;
const plans = [];

for (const it of done) {
  const item = bySlug.get(it.slug);
  if (!item) { console.log(`  ! ${it.slug}: record not found on disk`); continue; }
  const rec = item.data;
  const isKill = it.verdict === 'REFUTED' || it.verdict === 'WEAKENED';
  const plan = { item: it, pathway: item, entries: [], noteLine: null };

  if (isKill) {
    for (const fnd of it.findings || []) {
      const absPath = path.join(ABS_CACHE, `${fnd.pmid}.json`);
      if (!fs.existsSync(absPath)) {
        refusals++;
        console.log(`  ! ${it.slug} #${it.rank}: finding pmid ${fnd.pmid} not in abstract cache - REFUSED`);
        continue;
      }
      const abs = JSON.parse(fs.readFileSync(absPath, 'utf8'));
      if (!normaliseWs(abs.abstract || '').includes(normaliseWs(fnd.quote))) {
        refusals++;
        console.log(`  ! ${it.slug} #${it.rank}: quote not verbatim in cached abstract for PMID ${fnd.pmid} - REFUSED`);
        continue;
      }
      if ((rec.evidence || []).some((e) => (e.citations || []).some((c) => String(c.pmid) === String(fnd.pmid) && String(c.source_note || '').includes(`[${TAG}]`)))) {
        already++;
        continue;
      }
      const dc = designClassFor(abs.publication_types || []);
      plan.entries.push({
        tier: cappedTier(fnd.proposed_tier, dc.design_class),
        design_class: dc.design_class,
        claim: fnd.claim,
        phenotypes: fnd.phenotypes || [],
        bears_on: fnd.bears_on || 'core',
        pmid: String(fnd.pmid),
        title: abs.title,
        year: abs.year,
        quote: fnd.quote,
      });
    }
    if (!plan.entries.length && (it.findings || []).length && !alreadyTagged(rec)) {
      console.log(`  ! ${it.slug} #${it.rank}: ${it.verdict} with every finding refused - the contract requires a grounded identifier; nothing written`);
      continue;
    }
  }

  const screened = (it.queries || []).reduce((a, q) => a + ((q.screened_pmids || []).length), 0);
  plan.noteLine = isKill
    ? `[${TAG}] ${it.verdict}: ${(it.findings || []).length} contradicting finding(s) appended as direction=refutes evidence; ${it.queries.length} queries, ${screened} abstracts screened; see ${RUN.REL}/verdicts.json`
    : `[${TAG}] ${it.verdict}: ${it.queries.length} queries, ${screened} abstracts screened; see ${RUN.REL}/verdicts.json`;

  if (!plan.entries.length && recHasNote(rec, plan.noteLine)) { already++; continue; }

  plans.push(plan);
  for (const e of plan.entries) {
    console.log(`  #${it.rank} ${it.slug} ${it.verdict}: +evidence[${e.tier}] (design_class ${e.design_class}, bears_on ${e.bears_on}) pmid ${e.pmid}`);
    console.log(`      claim: ${e.claim}`);
    console.log(`      quote: "${e.quote.slice(0, 110)}${e.quote.length > 110 ? '...' : ''}"`);
  }
  if (!plan.entries.length) console.log(`  #${it.rank} ${it.slug} ${it.verdict}: review_notes line only`);
}

console.log(`\napply-falsification ${APPLY ? '--apply' : '(dry-run)'}: ${done.length} done item(s), ${plans.length} record(s) with planned writes, ${refusals} refused finding(s), ${already} already-applied item(s)`);
if (refusals) console.log(`  ! refusals are findings that failed the deterministic quote check and were NOT counted`);

if (!APPLY) { console.log('dry run only - rerun with --apply to write'); process.exit(0); }

let touched = 0;
for (const plan of plans) {
  const rec = plan.pathway.data;
  const isKill = plan.item.verdict === 'REFUTED' || plan.item.verdict === 'WEAKENED';
  let dirty = false;

  for (const e of plan.entries) {
    rec.evidence = rec.evidence || [];
    rec.evidence.push({
      tier: e.tier,
      claim: e.claim,
      phenotypes: e.phenotypes,
      direction: 'refutes',
      citations: [{
        pmid: e.pmid,
        title: e.title,
        year: e.year,
        source_note: `[${TAG}] Pass C, skeptic contract v1 (bears_on: ${e.bears_on}) - quote: "${e.quote}"`,
        verification: { state: 'unchecked' },
      }],
    });
    dirty = true;
  }

  if (isKill && plan.entries.length) {
    if (rec.status !== 'contested') { rec.status = 'contested'; dirty = true; }
    rec.provenance = rec.provenance || {};
    rec.provenance.enriched_by = rec.provenance.enriched_by || [];
    if (!rec.provenance.enriched_by.includes(TAG)) { rec.provenance.enriched_by.push(TAG); dirty = true; }
  }

  rec.review_notes = rec.review_notes || [];
  if (!recHasNote(rec, plan.noteLine)) { rec.review_notes.push(plan.noteLine); dirty = true; }

  if (!dirty) continue;

  const errs = validatePathway(rec);
  if (errs.length) {
    console.log(`  ! ${rec.slug}: VALIDATION FAILED after edit - record NOT written: ${errs[0]}`);
    continue;
  }
  writeJSON(plan.pathway.file, rec);
  touched++;
  console.log(`  wrote ${rec.slug}`);
}

console.log(`\nwrote ${touched} record(s). Next: npm run verify && npm run score && npm run report && npm run brainmap`);
