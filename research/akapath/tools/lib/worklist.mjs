// Pass work-list assembly, shared by tools/overnight.mjs. Lives here so it can
// be unit-tested without importing overnight.mjs (which self-executes) and so
// the aiming policy stays inspectable in one place.
//
// Aiming order on later passes:
//   1. reviewer gaps            - named missing pathways (highest new-corpus value)
//   2. contested contradictions - flagged-but-unrepaired defects. Without this
//      stage the reviewer re-finds the same defect every pass and nothing ever
//      fixes it (observed: identical HIGH findings in three consecutive reviews).
//   3. dangling interaction slugs - edges other records reference but nobody wrote
//   4. thinnest frontier slices - enrichment depth for weak coverage
import fs from 'node:fs';
import { DIRS, readJSON, loadPathways } from './core.mjs';

const SEVERITY_ORDER = { high: 0, medium: 1, low: 2 };
const MAX_FIX_CHUNKS = 12;

function statusMap() {
  const m = new Map();
  for (const { data } of loadPathways()) m.set(data.slug, data.status);
  return m;
}

// Contest-fix items from the newest review's contradiction list, still marked
// contested on disk (an earlier pass may already have repaired some). Slugs are
// deduplicated across chunks so two workers never re-rate one record at once.
export function contestFixItems(reviewPath, statuses = statusMap()) {
  let review = null;
  try {
    review = fs.existsSync(reviewPath) ? readJSON(reviewPath) : null;
  } catch { return []; }

  const contradictions = (review?.contradictions || [])
    .filter((c) => Array.isArray(c.slugs) && c.slugs.length)
    .sort((a, b) => (SEVERITY_ORDER[a.severity] ?? 3) - (SEVERITY_ORDER[b.severity] ?? 3));

  const seen = new Set();
  const chunks = [];
  let current = [];

  const flush = () => {
    if (!current.length) return;
    chunks.push(current);
    current = [];
  };

  for (const c of contradictions) {
    if (chunks.length >= MAX_FIX_CHUNKS) break;
    const fresh = c.slugs.filter((s) => !seen.has(s) && statuses.get(s) === 'contested');
    for (const s of fresh) seen.add(s);
    if (!fresh.length && !c.slugs.some((s) => statuses.get(s) === 'contested')) continue;
    // Chunk on severity boundary so workers get coherent, single-issue payloads.
    if (current.length && current[0].severity !== c.severity) flush();
    for (const s of fresh) {
      current.push(s);
      if (current.length >= 6) { current.meta = c; flush(); }
    }
    if (current.length) { current.meta = c; }
  }
  flush();

  return chunks.map((slugs, i) => {
    const meta = slugs.meta || {};
    return {
      id: `fix-contested-${(review?.run_id || 'r').slice(-8)}-${i}`,
      title: `Repair contested record(s): ${slugs.slice(0, 2).join(', ')}`,
      brief: `The corpus reviewer flagged these pathway(s) as contradictory and they remain marked "contested": ${meta.issue || 'inconsistent phenotype ratings'}. Rubric basis: ${meta.rubric_basis || 'the asymmetry table in docs/PHENOTYPES.md'}. Re-derive each phenotype rating from first principles against that basis - do not merely nudge numbers to escape the flag. If two records describe one mechanism with incompatible ratings, converge them on the defensible reading and say which reading you chose in both rationales. Emit enrich patches ONLY for slugs named below.`,
      seed_hints: slugs.map((s) => `${s} — suggested fix: ${meta.suggested_fix || 're-rate against rubric'}`),
    };
  });
}

export function buildWorkList({ pass, census, frontierPath = null, reviewPath = null, contestOnly = false }) {
  const fPath = frontierPath || path.join(DIRS.frontier, 'domains.json');
  const rPath = reviewPath || path.join(DIRS.graph, 'review.json');
  const frontier = readJSON(fPath).domains;

  if (pass === 1 && !contestOnly) return [...frontier].sort((a, b) => (a.priority || 9) - (b.priority || 9));

  const work = [];

  let review = null;
  try { review = fs.existsSync(rPath) ? readJSON(rPath) : null; } catch {}

  // 0. Contest-only mode: repair the reviewer's contradictions and nothing else
  //    - no gap sweeps, no dangling closure, no slice enrichment. Used when the
  //    corpus does not need to be bigger and the flagged defects are the work.
  if (contestOnly) return [...contestFixItems(rPath)];

  // 1. Gaps.
  if (review?.gaps?.length) {
    const byDomain = new Map();
    for (const g of review.gaps) {
      const d = g.domain && frontier.some((f) => f.id === g.domain) ? g.domain : 'review-gaps';
      if (!byDomain.has(d)) byDomain.set(d, []);
      byDomain.get(d).push(g);
    }
    for (const [domainId, gaps] of byDomain) {
      const base = frontier.find((f) => f.id === domainId);
      work.push({
        id: `gap-${domainId}`,
        title: `Reviewer-identified gaps in ${base?.title || domainId}`,
        brief: `The reviewer read the whole corpus and named these as the most valuable missing pathways. Write them. ${base?.brief || ''}`,
        seed_hints: gaps.map((g) => `${g.proposed_slug} — ${g.why || ''}`.trim()),
      });
    }
  }

  // 2. Contested contradictions.
  work.push(...contestFixItems(rPath));

  // 3. Dangling slugs.
  if (census.dangling_slugs.length) {
    const chunk = 12;
    for (let i = 0; i < census.dangling_slugs.length; i += chunk) {
      work.push({
        id: `dangling-${pass}-${i / chunk}`,
        title: 'Close dangling interaction edges',
        brief: 'These slugs are referenced by existing pathways interactions[] but were never written. Write them using EXACTLY these slugs so the edges close. Each is a mechanism another pathway already considers real enough to link to.',
        seed_hints: census.dangling_slugs.slice(i, i + chunk),
      });
    }
  }

  // 4. Thinnest slices.
  const counts = new Map(frontier.map((f) => [f.id, 0]));
  for (const { data } of loadPathways()) {
    const d = data.provenance?.domain;
    if (counts.has(d)) counts.set(d, counts.get(d) + 1);
  }
  work.push(...[...counts.entries()].sort((a, b) => a[1] - b[1]).slice(0, 8)
    .map(([id]) => frontier.find((f) => f.id === id)).filter(Boolean));

  return work;
}
