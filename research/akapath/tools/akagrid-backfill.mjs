#!/usr/bin/env node
// akagrid dense-retrieval citation candidates: export uncited claims, merge results.
//
// The akagrid literature index (17,003 PubMed abstracts, Qwen3-Embedding-0.6B;
// measured recall@10 = 0.81 on verified claims vs 0/16 for the title matcher —
// akagrid/runs/20260919T060225Z_lit-index/memo.md) replaces cite-backfill's
// SEARCH, not its judgment: attachments enter exactly like cite-backfill's,
// state "backfilled", which score.mjs never counts toward evidence_strength
// (entryTierWeight requires exactly "verified"). Promotion stays a separate,
// deliberate human read of the actual paper.
//
//   node tools/akagrid-backfill.mjs --export
//       writes runs/akagrid-backfill/claims.json ({id, text, slug, entry, tier})
//       for every evidence entry whose citations carry no pmid.
//
//   node tools/akagrid-backfill.mjs --merge <topk.json> --corpus <corpus.jsonl> [--bar 0.6] [--apply]
//       attaches the top-1 candidate (cosine >= bar) to every ABOVE-FLOOR
//       uncited entry, mirroring cite-backfill's citation convention.
//       Dry-run by default. Every outcome + the top-3 candidates are logged
//       to runs/akagrid-backfill/merge-log.jsonl for the promotion pass.
//
// The cosine bar bounds gross noise only: in the eval, found and not-found
// pairs overlap above ~0.59 (verified found-min 0.592), so the bar is a floor
// on garbage, not a relevance judgment. The judgment is the promotion pass.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, argFlag, ENUMS } from './lib/core.mjs';
import { applyScores } from './lib/score.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';

const TIER_W = ENUMS.evidence_tier_weights;
const FLOOR = TIER_W['mechanistic_inference'];
const OUT_DIR = path.join(DIRS.runs, 'akagrid-backfill');
const entryUncited = (e) => !(e.citations || []).some((c) => c.pmid);

function exportClaims() {
  const items = loadPathways();
  const claims = [];
  let aboveFloor = 0;
  for (const { file, data } of items) {
    (data.evidence || []).forEach((e, i) => {
      if (!e.claim || !entryUncited(e)) return;
      claims.push({ id: `${data.slug}#${i}`, text: e.claim, slug: data.slug, entry: i, tier: e.tier });
      if ((TIER_W[e.tier] ?? 0) > FLOOR) aboveFloor++;
    });
  }
  fs.mkdirSync(OUT_DIR, { recursive: true });
  const out = path.join(OUT_DIR, 'claims.json');
  fs.writeFileSync(out, JSON.stringify(claims, null, 1));
  console.log(`exported ${claims.length} uncited claim(s) (${aboveFloor} above the mechanistic_inference floor) -> ${out}`);
  console.log('next (in ..\\akagrid): py -m modal run jobs/lit_index/embed_index.py --search-index pubmed-2026-09-18_Qwen3-Embedding-0.6B --queries <claims.json> --k 10');
}

function merge() {
  const i = process.argv.indexOf('--merge');
  const topkPath = process.argv[i + 1];
  const ci = process.argv.indexOf('--corpus');
  const corpusPath = process.argv[ci + 1];
  if (!topkPath || !corpusPath) { console.error('usage: --merge <topk.json> --corpus <corpus.jsonl> [--bar 0.6] [--apply]'); process.exit(1); }
  const BAR = Number(argFlag('bar', 0.6));
  const APPLY = process.argv.includes('--apply');

  const topk = JSON.parse(fs.readFileSync(topkPath, 'utf8'));
  const byId = new Map(topk.results.map((r) => [r.id, r]));
  const corpus = new Map();
  for (const line of fs.readFileSync(corpusPath, 'utf8').split('\n')) {
    if (!line.trim()) continue;
    const r = JSON.parse(line);
    corpus.set(String(r.pmid), r);
  }
  console.log(`merge: ${byId.size} query result(s), corpus ${corpus.size} record(s), bar ${BAR}${APPLY ? ', APPLY' : ', dry run'}`);

  const items = loadPathways();
  const tally = { attached: 0, below_bar: 0, no_hits: 0, below_floor: 0 };
  const log = [];
  const dirty = new Map();

  for (const { file, data } of items) {
    (data.evidence || []).forEach((e, ei) => {
      if (!e.claim || !entryUncited(e)) return;
      const id = `${data.slug}#${ei}`;
      const r = byId.get(id);
      const hits = (r && r.hits) || [];
      if ((TIER_W[e.tier] ?? 0) <= FLOOR) {
        tally.below_floor++;
        log.push({ id, tier: e.tier, outcome: 'below_floor', top1: hits[0] || null });
        return;
      }
      if (!hits.length) {
        tally.no_hits++;
        log.push({ id, tier: e.tier, outcome: 'no_hits' });
        return;
      }
      const top = hits[0];
      const rec = corpus.get(String(top.pmid));
      if (!(top.score >= BAR)) {
        tally.below_bar++;
        log.push({ id, tier: e.tier, outcome: 'below_bar', score: top.score, top3: hits.slice(0, 3) });
        return;
      }
      const dup = (e.citations || []).some((c) => String(c.pmid) === String(top.pmid));
      if (!dup) {
        e.citations = [...(e.citations || []), {
          pmid: String(top.pmid),
          title: (rec && rec.title) || null,
          year: (rec && rec.year) || null,
          source_note: `[akagrid backfill] dense retrieval (Qwen3-Embedding-0.6B over 17,003 PubMed abstracts), cosine ${top.score.toFixed(2)}, rank 1; candidate for human promotion - NOT counted toward evidence_strength until promoted`,
          verification: {
            state: 'backfilled',
            checked_at: new Date().toISOString(),
            actual_title: (rec && rec.title) || null,
            title_similarity: null,
            cosine: Number(top.score.toFixed(4)),
            retrieved_by: 'akagrid-lit-index',
          },
        }];
        data.review_notes = [...new Set([...(data.review_notes || []),
          `[akagrid backfill] attached PMID ${top.pmid} to evidence[${ei}] (${e.tier}, cosine ${top.score.toFixed(2)}) - pending promotion to verified; top-3 candidates: ${hits.slice(0, 3).map((h) => h.pmid).join(', ')}`])];
        dirty.set(file, data);
      }
      tally.attached++;
      log.push({ id, tier: e.tier, outcome: 'attached', score: top.score, top3: hits.slice(0, 3) });
    });
  }

  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.appendFileSync(path.join(OUT_DIR, 'merge-log.jsonl'), log.map((l) => JSON.stringify(l)).join('\n') + (log.length ? '\n' : ''));
  console.log(`\n  attached (backfilled state)   ${tally.attached}`);
  console.log(`  candidates below bar ${BAR}    ${tally.below_bar}`);
  console.log(`  no hits returned              ${tally.no_hits}`);
  console.log(`  below-floor claims skipped    ${tally.below_floor}`);
  console.log(`  log: ${path.join(OUT_DIR, 'merge-log.jsonl')}`);

  if (APPLY) {
    let written = 0;
    for (const [file, data] of dirty) {
      applyScores(data);
      writeJSON(file, data);
      written++;
    }
    saveCensus(buildCensus());
    console.log(`  files written: ${written}`);
    console.log('  next: npm run doctor && npm run brainmap && npm run report');
  } else {
    console.log('  dry run only - rerun with --apply');
  }
}

if (process.argv.includes('--export')) exportClaims();
else if (process.argv.includes('--merge')) merge();
else {
  console.error('usage: node tools/akagrid-backfill.mjs --export | --merge <topk.json> --corpus <corpus.jsonl> [--bar 0.6] [--apply]');
  process.exit(1);
}
