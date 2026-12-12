#!/usr/bin/env node
// Citation repair: the orchestrator's answer to the reference-quality bottleneck.
// Generators have no web access, so every PMID starts as recall - and when recall
// is wrong, the citation fails verification and the claim it supported decays.
// This tool is the one place in the pipeline with real PubMed access, so failed
// citations get exactly two deterministic outcomes:
//
//   repaired    - a PubMed search on the claimed title finds a paper whose title
//                 closely matches (containment >= 0.65, stricter than verify's
//                 0.5 existence check): the PMID was a recall error, and the real
//                 paper is substituted. Audited in review_notes.
//   retracted   - no close match exists: the citation converts to declared
//                 inference (pmid:null) carrying the original claimed title in
//                 its source_note. A fabricated reference becomes an honest one.
//
// No model calls. E-utilities is free and throttled to 3 req/s.
import path from 'node:path';
import { DIRS, loadPathways, writeJSON } from './lib/core.mjs';
import { fetchSummaries, searchPMIDs, classify, titleSimilarity } from './lib/pubmed.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const APPLY = process.argv.includes('--apply');
const REPAIR_SIM = 0.65;

const STOP = new Set(['a', 'an', 'the', 'of', 'in', 'on', 'for', 'and', 'or', 'to', 'with', 'by', 'from', 'at', 'as', 'is', 'are', 'study', 'trial', 'patients', 'treatment', 'effects', 'effect', 'clinical']);
const queryFrom = (s) => String(s || '')
  .toLowerCase()
  .replace(/[^a-z0-9\s]/g, ' ')
  .split(/\s+/)
  .filter((w) => w.length > 2 && !STOP.has(w))
  .slice(0, 9)
  .join(' ');

async function main() {
  const items = loadPathways();
  const tally = { repaired: 0, retracted: 0, invalidRetracted: 0, rechecked_verified: 0, unchanged: 0 };

  // Recheck unchecked PMIDs in the same pass - PubMed may simply have been
  // unreachable when verify last ran.
  const unchecked = new Set();
  for (const { data } of items) {
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (c.pmid && c.verification?.state === 'unchecked') unchecked.add(String(c.pmid));
      }
    }
  }
  const rechecked = unchecked.size ? await fetchSummaries([...unchecked]) : new Map();
  for (const pmid of unchecked) if (!rechecked.has(pmid)) rechecked.set(pmid, null);

  // Collect failed citations needing repair-or-retract.
  const failed = [];
  for (const { file, data } of items) {
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (!c.pmid) continue;
        if (!/^[0-9]{6,9}$/.test(String(c.pmid))) {
          // An identifier that cannot be a PMID (e.g. a truncated 5-digit id
          // from the akagrid dense-retrieval backfill) is not evidence of a
          // paper. It is not repaired by title search: that would paste a
          // different paper's PMID over a broken one. It goes straight to
          // retraction, keeping the claimed title and retrieval provenance in
          // source_note for human adjudication.
          failed.push({ file, data, entry: e, cit: c, invalid: true });
          continue;
        }
        const st = c.verification?.state;
        if (st === 'not_found' || st === 'title_mismatch') failed.push({ file, data, entry: e, cit: c });
      }
    }
  }
  console.log(`\nakapath cite-repair: ${items.length} pathways, ${failed.length} failed citation(s), ${unchecked.size} unchecked`);

  const searches = new Map();
  for (const f of failed) {
    if (f.invalid) continue;   // no search: a title match must not invent an identity for a broken id
    const q = queryFrom(f.cit.title || f.entry.claim);
    if (!q) continue;
    searches.set(f, await searchPMIDs(q, 8));
  }
  const candidateIds = new Set();
  for (const ids of searches.values()) for (const id of ids) candidateIds.add(id);
  const summaries = candidateIds.size ? await fetchSummaries([...candidateIds]) : new Map();

  let touchedFiles = 0;
  const dirtyFiles = new Set();

  for (const f of failed) {
    const c = f.cit;
    const claimedTitle = c.title || f.entry.claim || '';
    let best = null;
    for (const id of searches.get(f) || []) {
      const s = summaries.get(id);
      if (!s) continue;
      const sim = titleSimilarity(claimedTitle, s.title);
      if (!best || sim > best.sim) best = { id, sim, s };
    }

    if (best && best.sim >= REPAIR_SIM) {
      f.data.review_notes = [...new Set([...(f.data.review_notes || []),
        `[cite-repair] PMID ${c.pmid} -> ${best.id} (similarity ${best.sim.toFixed(2)}); claimed: "${(c.title || '').slice(0, 90)}"`])];
      c.pmid = best.id;
      c.verification = classify(c, best.s);
      tally.repaired++;
    } else {
      const why = f.invalid
        ? 'invalid identifier - not a 6-9 digit PMID (truncated dense-retrieval output; claimed title kept here for human adjudication)'
        : `no PubMed match${best ? `, best similarity ${best.sim.toFixed(2)}` : ''}`;
      c.source_note = `${c.source_note ? c.source_note + ' ' : ''}[pmid ${c.pmid} retracted: ${why}]`;
      c.verification = { state: 'no_pmid', checked_at: new Date().toISOString(), actual_title: null, title_similarity: null };
      c.pmid = null;
      delete c.retracted_pmid; // schema forbids unknown citation properties
      tally.retracted++;
      if (f.invalid) tally.invalidRetracted++;
    }
    dirtyFiles.add(f.file);
  }

  // Unchecked reclassification rides the same pass.
  for (const { file, data } of items) {
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (c.pmid && c.verification?.state === 'unchecked') {
          c.verification = classify(c, rechecked.get(String(c.pmid)));
          if (c.verification.state === 'verified') tally.rechecked_verified++; else tally.unchanged++;
          dirtyFiles.add(file);
        }
      }
    }
  }

  for (const file of dirtyFiles) {
    const hit = items.find((it) => it.file === file);
    if (!hit) continue;
    applyScores(hit.data);
    touchedFiles++;
    if (APPLY) writeJSON(file, hit.data);
  }

  // Legacy cleanup: strip retracted_pmid keys an earlier version of this tool
  // wrote (schema rejects unknown citation properties).
  if (APPLY) {
    for (const { file, data } of items) {
      let clean = false;
      for (const e of data.evidence || []) {
        for (const c of e.citations || []) {
          if ('retracted_pmid' in c) { delete c.retracted_pmid; clean = true; }
        }
      }
      if (clean) writeJSON(file, data);
    }
  }

  console.log(`\n  repaired to real paper   ${tally.repaired}`);
  console.log(`  retracted to inference   ${tally.retracted}${tally.invalidRetracted ? `   (of which ${tally.invalidRetracted} invalid identifiers retracted without a repair search)` : ''}`);
  console.log(`  unchecked -> verified    ${tally.rechecked_verified}`);
  console.log(`  rechecked, still bad     ${tally.unchanged}`);
  console.log(`  files touched            ${touchedFiles}${APPLY ? '' : ' [dry]'}`);
  if (APPLY) saveCensus(buildCensus());
  console.log(APPLY ? 'next: npm run verify && npm run brainmap && npm run report' : 'dry run only - rerun with --apply');
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
