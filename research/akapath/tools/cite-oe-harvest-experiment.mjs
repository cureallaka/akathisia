#!/usr/bin/env node
// cite-oe-harvest-experiment - Phase 1 of overnight run #2. Re-scores the SAME
// 10 known-answer controls from run #1, OFFLINE, from the saved artifacts in
// runs/cite-oe-artifacts/control-<articleId>/ (citations.json + answer.md +
// article.json). No OE asks are spent.
//
//   old recall : true PMID present in the citations.json artifact PMIDs
//                (the only source run #1 harvested) -> measured 3/10.
//   new recall : true PMID present in old set OR in prose-harvested candidates
//                (PubMed hrefs, bare PMIDs, DOIs, author-year mentions).
//   gate-passing recall : the subset that would pass cite-oe's gate 1
//                (existence + classify >= 0.5 + crossref validated-or-prose).
//
// Writes runs/cite-oe-harvest-experiment.json with per-control detail and the
// adopt/keep decision that gates the night. Zero OE traffic.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, writeJSON, nowISO } from './lib/core.mjs';
import { fetchSummaries, classify } from './lib/pubmed.mjs';
import { harvestProseCandidates, candidatesFromCitations, harvestStats, flushHarvestCache } from './lib/oe-harvest.mjs';

const CONTROL_SRC = path.join(DIRS.runs, 'cite-recall-control-results.json');
const CONTROL_QUEUE = path.join(DIRS.runs, 'cite-oe-control-queue.json');
const ART_DIR = path.join(DIRS.runs, 'cite-oe-artifacts');
const OUT_PATH = path.join(DIRS.runs, 'cite-oe-harvest-experiment.json');

// Gate 1 - same rule cite-oe.mjs applies to citation-array candidates. Prose
// candidates with no DOI carry crossref_status "not_applicable_prose": their
// identity anchor is PubMed existence + the title/context check in the harvester.
function gate1Pass(candidate, summary) {
  if (!summary) return false;
  if (!(candidate.crossref_status === 'validated' || candidate.crossref_status === 'not_applicable_prose')) return false;
  const verdict = classify({ pmid: candidate.pmid, title: candidate.title || '' }, summary);
  return verdict.state === 'verified';
}

function dedupeControls() {
  const src = JSON.parse(fs.readFileSync(CONTROL_SRC, 'utf8'));
  const queue = JSON.parse(fs.readFileSync(CONTROL_QUEUE, 'utf8'));
  const qByPmid = new Map(queue.targets.map((t) => [t.truePmid, t]));
  const seen = new Set();
  const out = [];
  for (const d of src.detail || []) {
    if (!d.truePmid || !d.claim) continue;
    if (seen.has(String(d.truePmid))) continue;
    seen.add(String(d.truePmid));
    const qt = qByPmid.get(String(d.truePmid));
    out.push({
      truePmid: String(d.truePmid),
      slug: d.slug,
      claim: d.claim,
      question: qt?.question || `What is the evidence that ${String(d.claim).replace(/\.$/, '')}?`,
      trueTitle: d.trueTitle || '',
    });
  }
  return out;
}

function annotationText(articleJsonPath) {
  try {
    const a = JSON.parse(fs.readFileSync(articleJsonPath, 'utf8'));
    const ann = a.output?.structured_article?.annotations ?? {};
    const grade = ann.evidence_grade?.grade ?? {};
    const parts = [
      grade.rationale, grade.long_rationale, grade.starting_point,
      ...(grade.upgrades_triggered || []).map((u) => `${u.label} ${u.reason}`),
      ...(grade.downgrades_triggered || []).map((u) => `${u.label} ${u.reason}`),
    ];
    return parts.filter(Boolean).join('\n');
  } catch { return ''; }
}

async function main() {
  const controls = dedupeControls();
  const summariesCache = JSON.parse(fs.readFileSync(path.join(DIRS.runs, 'cite-oe-cache.json'), 'utf8')).summaries ?? {};
  const cacheWrite = () => {
    try {
      fs.writeFileSync(path.join(DIRS.runs, 'cite-oe-cache.json'), JSON.stringify({ summaries: summariesCache }));
    } catch {}
  };

  const detail = [];
  // The complement control's recorded anchor is the Correction notice; the main
  // paper is 26814963 (Phase 3 adjudicates the record itself).
  const CORRECTED = { '34912127': '26814963' };
  for (const c of controls) {
    // The saved control artifacts are prefixed control-<articleId>; find the dir
    // whose control queue article matches this truePmid.
    const q = JSON.parse(fs.readFileSync(CONTROL_QUEUE, 'utf8'));
    const qt = q.targets.find((t) => t.truePmid === c.truePmid);
    // Run #1 saved the flat control-<articleId>.json citations file; the
    // preserved full artifact dirs (answer.md/article.json included) live under
    // the bare article id.
    const dir = qt?.article_id
      ? [path.join(ART_DIR, `control-${qt.article_id}`), path.join(ART_DIR, String(qt.article_id))].find((p) => fs.existsSync(p))
      : null;
    if (!dir || !fs.existsSync(dir)) {
      detail.push({ ...c, error: 'saved control artifact dir not found' });
      continue;
    }
    const citations = JSON.parse(fs.readFileSync(path.join(dir, 'citations.json'), 'utf8'));
    const answer = fs.existsSync(path.join(dir, 'answer.md')) ? fs.readFileSync(path.join(dir, 'answer.md'), 'utf8') : '';
    const annotations = annotationText(path.join(dir, 'article.json'));
    const prose = `${answer}\n${annotations}`;

    const oldCandidates = candidatesFromCitations(citations);
    const proseCandidates = await harvestProseCandidates({ proseText: prose, claimText: c.question, summariesCache: async (ids) => {
      const need = ids.filter((id) => summariesCache[id] === undefined);
      if (need.length) {
        const got = await fetchSummaries(need);
        // Only cache what actually came back: a 429'd batch leaves ids absent
        // so a later run retries them (a failed call is not "not found").
        for (const [id, s] of got) summariesCache[id] = s;
        cacheWrite();
      }
      return new Map(ids.map((id) => [id, summariesCache[id] ?? null]));
    } });
    // Merge, array-first (same precedence the run mode uses).
    const rank = (s) => (s === 'citation_array' ? 0 : s === 'pubmed_href' ? 1 : s === 'doi' ? 2 : 3);
    const byPmid = new Map();
    for (const cand of [...oldCandidates, ...proseCandidates]) {
      const prev = byPmid.get(cand.pmid);
      if (!prev || rank(cand.source) < rank(prev.source)) byPmid.set(cand.pmid, cand);
    }
    const newCandidates = [...byPmid.values()];

    // Gate 1 for every candidate (batched summaries via the same cache).
    const allPmids = newCandidates.map((x) => x.pmid);
    const need = allPmids.filter((id) => summariesCache[id] === undefined);
    if (need.length) {
      const got = await fetchSummaries(need);
      for (const [id, s] of got) summariesCache[id] = s;
      cacheWrite();
    }
    const gatePassers = newCandidates.filter((x) => gate1Pass(x, summariesCache[x.pmid]));

    const oldHit = oldCandidates.some((x) => x.pmid === c.truePmid);
    const newHit = newCandidates.some((x) => x.pmid === c.truePmid);
    const gateHit = gatePassers.some((x) => x.pmid === c.truePmid);
    const hitSource = newCandidates.find((x) => x.pmid === c.truePmid)?.source ?? null;
    const alt = CORRECTED[c.truePmid];
    const altHit = alt ? newCandidates.some((x) => x.pmid === alt) : null;
    detail.push({
      ...c,
      artifact_dir: path.relative(DIRS.runs, dir),
      old_citations: oldCandidates.length,
      new_candidates: newCandidates.length,
      gate_passers: gatePassers.length,
      harvest: harvestStats(newCandidates),
      old_hit: oldHit,
      new_hit: newHit,
      gate_hit: gateHit,
      hit_source: hitSource,
      corrected_anchor: alt ?? null,
      corrected_anchor_hit: altHit,
      prose_candidates_sample: proseCandidates.filter((x) => !oldCandidates.some((o) => o.pmid === x.pmid)).slice(0, 12).map((x) => ({ pmid: x.pmid, source: x.source, detail: x.detail, title: (x.title || summariesCache[x.pmid]?.title || '').slice(0, 110) })),
    });
    console.log(`${c.truePmid} ${c.slug.padEnd(50)} old=${oldHit ? 1 : 0} new=${newHit ? 1 : 0} gate=${gateHit ? 1 : 0} (${hitSource ?? '-'}; ${oldCandidates.length}->${newCandidates.length} candidates, ${gatePassers.length} gate-pass)`);
  }
  flushHarvestCache();

  const done = detail.filter((d) => !d.error);
  const oldHits = done.filter((d) => d.old_hit).length;
  const newHits = done.filter((d) => d.new_hit).length;
  const gateHits = done.filter((d) => d.gate_hit).length;
  // The complement control's recorded anchor (34912127) is the Author
  // Correction; report the corrected reading as a secondary metric.
  const correctedHits = done.filter((d) => d.new_hit || d.corrected_anchor_hit).length;
  const correctedNote = 'complement control: hit also checked against corrected main-paper anchor 26814963 (see Phase 3 adjudication)';

  // THE DECISION RULE (fixed in advance, applies itself):
  // adopt prose harvesting iff gate-passing recall strictly improves.
  const adopt = gateHits > oldHits;

  const out = {
    tool: 'cite-oe-harvest-experiment',
    generated_at: nowISO(),
    design: 'Same 10 deduped known-answer controls as cite-oe-control (question from claim text only), scored OFFLINE from saved artifacts. Old = citations.json PMIDs only (run #1 behaviour). New = old + prose/annotation harvesting (hrefs, PMIDs, DOIs, author-year mentions resolved via PubMed esearch). Gate = cite-oe gate 1 unchanged.',
    controls: done.length,
    old_recall: { hits: oldHits, n: done.length },
    new_recall: { hits: newHits, n: done.length },
    new_gate_recall: { hits: gateHits, n: done.length },
    corrected_anchor_note: correctedNote,
    corrected_anchor_hits: correctedHits,
    decision: adopt ? 'ADOPT prose harvesting for Phase 2 (--harvest prose)' : 'KEEP citations-only harvesting',
    adopt,
    detail,
  };
  writeJSON(OUT_PATH, out);
  console.log(`\n=== HARVEST EXPERIMENT (offline, ${done.length} controls, 0 asks) ===`);
  console.log(`  old recall (citations.json only) : ${oldHits}/${done.length}`);
  console.log(`  new recall (prose-harvested)     : ${newHits}/${done.length}`);
  console.log(`  new gate-1-passing recall        : ${gateHits}/${done.length}`);
  console.log(`  decision: ${out.decision}`);
  console.log(`wrote ${OUT_PATH}`);
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
