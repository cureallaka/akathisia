#!/usr/bin/env node
// T3 (2026-09-23): apply a human's downloaded adjudication decisions.
//
//   node tools/apply-adjudication.mjs <decisions.json>            dry-run
//   node tools/apply-adjudication.mjs <decisions.json> --apply    write
//
// The ONLY thing that ever promotes or rejects a backfilled citation is a
// decisions file produced by a human from runs/adjudication-kit-2026-09-23/
// kit.html, or (maintainer decision, 2026-09-24) an owner-directed model review
// whose file declares annotator 'model:<id>'. No agent may run this with
// --apply except on behalf of such a file. The record carries the file's
// provenance as declared: 'human:<initials>' or 'model:<id>', never relabelled.
//
// backfill items (id = <slug>#<entry_index>, akagrid's exact format):
//   SUPPORTS              -> verification.state = 'verified' + adjudication fields
//   ON_TOPIC_NOT_SUPPORTING | OFF_TOPIC -> verification.state = 'rejected'
//                           + adjudication fields
//   UNSURE                -> unchanged (reported)
// pubtype items (id = pubtype-<pmid>, one per paper): choice = one of
//   design_classes -> on every citation of that paper the 2026-09-21 pubtype
//   audit flagged unresolved: citation.design_class = choice,
//   design_class_source = the file's provenance, and the claiming evidence entry's
//   tier is re-capped by the pubtype-audit correction rule (imported, never
//   reimplemented).
// Prints: strict + lenient human precision on the answered backfill items
// (Wilson 95% CI, shared implementation), Cohen's kappa between the human and
// the 2026-09-21 model verdicts (both sides folded through the kit's rubric),
// and the pathways whose scores would change. Dry-run writes nothing.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, ENUMS, loadPathways, writeJSON, argFlag } from './lib/core.mjs';
import { validatePathway } from './lib/validate.mjs';
import { proposeCorrection } from './pubtype-audit.mjs';
import { wilson } from './backfill-precision.mjs';

export const BACKFILL_CHOICES = ['SUPPORTS', 'ON_TOPIC_NOT_SUPPORTING', 'OFF_TOPIC', 'UNSURE'];
const DESIGN_CLASSES = ENUMS.design_classes;

// Fold a model verdict (supports/tests/contradicts/on_topic/unrelated) and a
// human choice into ONE label space, using the kit's documented rubric, so
// kappa compares like with like.
function foldHuman(choice) {
  return { SUPPORTS: 'supports', ON_TOPIC_NOT_SUPPORTING: 'on_topic', OFF_TOPIC: 'off_topic', UNSURE: null }[choice] || null;
}
function foldModel(v) {
  if (v === 'supports') return 'supports';
  if (v === 'tests' || v === 'on_topic') return 'on_topic';
  if (v === 'contradicts' || v === 'unrelated') return 'off_topic';
  return null;
}

export function cohensKappa(pairs) {
  const folded = pairs.map(([h, m]) => [foldHuman(h), foldModel(m)]).filter(([h, m]) => h && m);
  const n = folded.length;
  if (!n) return null;
  const labels = [...new Set(folded.flat())];
  const obs = folded.filter(([h, m]) => h === m).length / n;
  const sum = labels.reduce((acc, l) =>
    acc + (folded.filter(([, m]) => m === l).length / n) * (folded.filter(([h]) => h === l).length / n), 0);
  return sum === 1 ? 1 : (obs - sum) / (1 - sum);
}

// Ids outside the kit's 40-item sample (e.g. the 2026-09-24 threshold-curve
// extension) use the same <slug>#<entry_index> format: resolve that entry's
// backfilled citation (the one carrying a numeric cosine) directly.
function sampleFromId(id, bySlug) {
  const m = /^(.+)#(\d+)$/.exec(String(id));
  if (!m) return null;
  const item = bySlug.get(m[1]);
  const entry = item && (item.data.evidence || [])[Number(m[2])];
  const cite = entry && (entry.citations || []).find((c) => typeof c.verification?.cosine === 'number');
  return cite ? { id, slug: m[1], entry_index: Number(m[2]), pmid: String(cite.pmid) } : null;
}

// Core routine, exported for the doctor self-test. `items` is loadPathways()
// output ({file, data}) - the doctor passes clones with temp file paths.
export function runApply(decisions, items, { apply }) {
  const annotator = decisions.annotator || 'human:??';
  // 'human:<initials>' from the kit or 'model:<id>' from an owner-directed model
  // review; a bare value is a human's initials (the kit's historical form).
  const provenance = /^(human|model):/.test(annotator) ? annotator : `human:${annotator}`;
  const bySlug = new Map(items.map((x) => [x.data.slug, x]));
  const sampleById = new Map((decisions._sampleById || []).map((x) => [x.id, x]));

  let applied = 0, skipped = 0, unknownId = 0, badChoice = 0;
  const plan = [];
  const scoreImpact = new Set();

  for (const d of decisions.items || []) {
    const { id, kind, choice } = d;
    if (kind === 'backfill') {
      if (!BACKFILL_CHOICES.includes(choice)) { badChoice++; plan.push({ err: `${id}: bad backfill choice "${choice}"` }); continue; }
      if (choice === 'UNSURE') { skipped++; plan.push({ line: `= ${id}: UNSURE -> unchanged` }); continue; }
      const s = sampleById.get(id) || sampleFromId(id, bySlug);
      if (!s) { unknownId++; plan.push({ err: `${id}: not in the sample index` }); continue; }
      const item = bySlug.get(s.slug);
      if (!item) { unknownId++; plan.push({ err: `${id}: record ${s.slug} missing` }); continue; }
      const entry = (item.data.evidence || [])[s.entry_index];
      const cite = entry && (entry.citations || []).find((c) => String(c.pmid) === String(s.pmid));
      if (!cite) { unknownId++; plan.push({ err: `${id}: citation pmid ${s.pmid} not found in ${s.slug} evidence[${s.entry_index}]` }); continue; }
      const before = cite.verification?.state;
      plan.push({ kind: 'backfill', id, item, cite, entry, choice, from: before, to: choice === 'SUPPORTS' ? 'verified' : 'rejected' });
      if ((choice === 'SUPPORTS' && before !== 'verified') || (choice !== 'SUPPORTS' && before !== 'rejected')) scoreImpact.add(s.slug);
      applied++;
    } else if (kind === 'pubtype') {
      if (!DESIGN_CLASSES.includes(choice)) { badChoice++; plan.push({ err: `${id}: "${choice}" is not a design_class` }); continue; }
      const pmid = String(id).replace(/^pubtype-/, '');
      // One kit item per paper. Write the choice to exactly the citations the
      // pubtype audit flagged: the same paper can also be cited by entries that
      // were not flagged, and their tiers must not be re-capped by this answer.
      // Without an audit index (the doctor's fixture), every citation of the paper.
      const targets = (decisions._pubtypeTargets || []).filter((t) => t.pmid === pmid);
      const hits = [];
      if (targets.length) {
        for (const t of targets) {
          const item = bySlug.get(t.slug);
          const entry = item && (item.data.evidence || [])[t.evidence_index];
          const cite = entry && (entry.citations || []).find((c) => String(c.pmid) === pmid);
          if (cite) hits.push({ item, cite, entry, ei: t.evidence_index });
        }
      } else {
        for (const x of items) {
          for (const [ei, e] of (x.data.evidence || []).entries()) {
            for (const c of e.citations || []) {
              if (String(c.pmid) === pmid) hits.push({ item: x, cite: c, entry: e, ei });
            }
          }
        }
      }
      if (!hits.length) { unknownId++; plan.push({ err: `${id}: citation not found` }); continue; }
      for (const hit of hits) {
        plan.push({ kind: 'pubtype', id, ...hit, choice });
        if (hit.cite.design_class !== choice) scoreImpact.add(hit.item.data.slug);
      }
      applied++;
    } else { badChoice++; plan.push({ err: `unknown kind "${kind}"` }); }
  }

  let stats = { applied, skipped, unknownId, badChoice, scoreImpact: [...scoreImpact].sort(), strict: null, lenient: null, kappa: null, kappaN: 0 };
  const answered = (decisions.items || []).filter((d) => d.kind === 'backfill' && BACKFILL_CHOICES.includes(d.choice));
  if (answered.length) {
    stats.strict = wilson(answered.filter((d) => d.choice === 'SUPPORTS').length, answered.length);
    stats.lenient = wilson(answered.filter((d) => d.choice === 'SUPPORTS' || d.choice === 'ON_TOPIC_NOT_SUPPORTING').length, answered.length);
    const mv = new Map((decisions._modelVerdicts || []).map((v) => [v.id, v.verdict]));
    stats.kappa = cohensKappa(answered.map((d) => [d.choice, mv.get(d.id)]));
    stats.kappaN = answered.filter((d) => foldHuman(d.choice) && foldModel(mv.get(d.id))).length;
  }

  if (!apply) return { plan, stats, touched: 0 };

  const adjudication = { adjudicated_by: provenance, adjudicated_at: new Date().toISOString().slice(0, 10) };
  const dirtyRecords = new Set();
  for (const p of plan) {
    if (p.err || p.line) continue;
    if (p.kind === 'backfill') {
      p.cite.verification = { ...p.cite.verification, state: p.to, ...adjudication, adjudication: p.choice };
      dirtyRecords.add(p.item);
    } else {
      p.cite.design_class = p.choice;
      p.cite.design_class_source = provenance;
      const capped = p.entry?.tier ? proposeCorrection(p.entry.tier, p.choice) : null;
      if (capped) p.entry.tier = capped; // only ever weakens; scorer recomputes after
      dirtyRecords.add(p.item);
    }
  }
  let touched = 0;
  for (const item of dirtyRecords) {
    const errs = validatePathway(item.data);
    if (errs.length) { plan.push({ err: `${item.data.slug}: validation failed after edit - NOT written: ${errs[0]}` }); continue; }
    writeJSON(item.file, item.data);
    touched++;
  }
  return { plan, stats, touched };
}

async function main() {
  const decisionsPath = process.argv[2];
  const APPLY = !!argFlag('apply', false);
  if (!decisionsPath) { console.error('usage: node tools/apply-adjudication.mjs <decisions.json> [--apply]'); process.exit(1); }
  const decisions = JSON.parse(fs.readFileSync(path.resolve(decisionsPath), 'utf8'));
  const sample = JSON.parse(fs.readFileSync(path.join(DIRS.runs, 'backfill-precision-sample.json'), 'utf8'));
  const modelVerdicts = JSON.parse(fs.readFileSync(path.join(DIRS.runs, 'backfill-precision-verdicts.json'), 'utf8'));
  decisions._sampleById = sample.items.map((x) => ({ id: x.id, slug: x.slug, entry_index: x.entry_index, pmid: x.pmid }));
  decisions._modelVerdicts = modelVerdicts.verdicts || [];
  const pubtypeAudit = JSON.parse(fs.readFileSync(path.join(DIRS.runs, 'pubtype-audit-2026-09-21.json'), 'utf8'));
  decisions._pubtypeTargets = pubtypeAudit.rows.filter((r) => r.design_class === 'unresolved')
    .map((r) => ({ pmid: String(r.pmid), slug: r.slug, evidence_index: r.evidence_index }));

  const { plan, stats, touched } = runApply(decisions, loadPathways(), { apply: APPLY });
  const who = String(decisions.annotator || '').startsWith('model:') ? 'model' : 'human';

  console.log(`apply-adjudication ${APPLY ? '--apply' : '(dry-run)'} - annotator ${decisions.annotator || 'human:??'}, file ${path.basename(decisionsPath)}`);
  console.log(`  parsed: ${stats.applied} appliable, ${stats.skipped} UNSURE (left unchanged), ${stats.unknownId} unresolvable, ${stats.badChoice} bad`);
  if (stats.strict) {
    console.log(`  ${who} precision on the ${stats.strict.n} answered backfill items:`);
    console.log(`    strict  (SUPPORTS): ${(stats.strict.p * 100).toFixed(1)}% (${stats.strict.k}/${stats.strict.n}), Wilson 95% CI [${(stats.strict.lo * 100).toFixed(1)}%, ${(stats.strict.hi * 100).toFixed(1)}%]`);
    console.log(`    lenient (+ON_TOPIC_NOT_SUPPORTING): ${(stats.lenient.p * 100).toFixed(1)}% (${stats.lenient.k}/${stats.lenient.n}), Wilson 95% CI [${(stats.lenient.lo * 100).toFixed(1)}%, ${(stats.lenient.hi * 100).toFixed(1)}%]`);
    if (stats.kappa !== null) console.log(`  Cohen's kappa, ${who} vs 2026-09-21 model verdicts (n=${stats.kappaN}, both folded through the kit rubric): ${stats.kappa.toFixed(3)} - measures how much that same-family model adjudication was worth`);
  }
  console.log(`  pathways whose scores would change: ${stats.scoreImpact.join(', ') || '(none)'}`);
  for (const p of plan.slice(0, 60)) {
    if (p.err) { console.log(`  ! ${p.err}`); continue; }
    if (p.line) { console.log(`  ${p.line}`); continue; }
    if (p.kind === 'backfill') console.log(`  ${p.id}: ${p.from || 'backfilled'} -> ${p.to} (${p.choice})`);
    else console.log(`  ${p.id} (${p.item.data.slug} evidence[${p.ei}]): design_class ${p.cite.design_class || 'none'} -> ${p.choice}${p.entry?.tier ? `; tier ${p.entry.tier} re-cap -> ${proposeCorrection(p.entry.tier, p.choice) || p.entry.tier}` : ''}`);
  }
  if (plan.length > 60) console.log(`  ... and ${plan.length - 60} more`);
  if (!APPLY) { console.log('dry run only - rerun with --apply to write'); return; }
  console.log(`\nwrote ${touched} record(s). Now run: npm run score && npm run report && npm run brainmap`);
}

if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('apply-adjudication.mjs')) {
  main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
}
