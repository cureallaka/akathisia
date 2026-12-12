#!/usr/bin/env node
// Pass C selection: the falsification target list for one run.
//
//   node tools/falsify-select.mjs                    (rule top-composite -> runs/falsify-2026-09-23/selection.json)
//   node tools/falsify-select.mjs --run <id> --rule top-composite|persistent-priority
//   node tools/falsify-select.mjs [--run <id>] --print-paths   (print resolved paths, write nothing)
//
// Rules:
//   top-composite (default; handoff 2026-09-23 §6 T2): the 50 non-merged
//     records with the highest scores.composite under the CURRENT scorer,
//     tie-break slug ascending.
//   persistent-priority (handoff 2026-09-25 T1): every non-merged record with
//     phenotype_ratings.withdrawal.effect >= 2 AND chronic.effect >= 2, minus
//     every slug with status "done" in another run's verdicts.json, sorted by
//     scores.composite desc then slug asc.
// Each item carries its composite and the git sha of pathways/ at selection
// time, so a later re-run can prove the target list was not moved.
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, readJSON, writeJSON, argFlag } from './lib/core.mjs';
import { runIdFromArgv, resolveFalsifyRun, maybePrintPaths, listFalsifyRuns } from './lib/falsify-run.mjs';

const RUN = resolveFalsifyRun(runIdFromArgv(process.argv));
maybePrintPaths(RUN);
const OUT_DIR = RUN.BASE;
const OUT = RUN.SELECTION;

const RULES = {
  'top-composite': 'the 50 non-merged records with the highest scores.composite under the current scorer, tie-break slug ascending',
  'persistent-priority': 'every non-merged record with phenotype_ratings.withdrawal.effect >= 2 and phenotype_ratings.chronic.effect >= 2, excluding every slug with status "done" in any other run\'s runs/falsify-*/verdicts.json, sorted by scores.composite desc then slug asc',
};
const rule = argFlag('rule', 'top-composite');
if (!RULES[rule]) { console.error(`fatal: --rule must be one of ${Object.keys(RULES).join(', ')}`); process.exit(1); }

const bySlug = (a, b) =>
  ((b.data.scores?.composite ?? 0) - (a.data.scores?.composite ?? 0)) ||
  String(a.data.slug).localeCompare(String(b.data.slug));
const items = loadPathways().filter(({ data }) => data.status !== 'merged');

let sorted, selected, excludedRuns = [];
if (rule === 'top-composite') {
  sorted = items.sort(bySlug);
  const N = 50;
  selected = sorted.slice(0, N);
  if (selected.length < N) { console.error(`fatal: only ${selected.length} non-merged records`); process.exit(1); }
} else {
  const done = new Set();
  for (const r of listFalsifyRuns().filter((r) => r.run !== RUN.run && fs.existsSync(r.VERDICTS))) {
    const slugs = (readJSON(r.VERDICTS).items || []).filter((it) => it.status === 'done').map((it) => it.slug);
    slugs.forEach((s) => done.add(s));
    excludedRuns.push({ run: r.run, verdicts: r.VERDICTS && path.relative(DIRS.root, r.VERDICTS).split(path.sep).join('/'), done_slugs: slugs.length });
  }
  const eligible = items.filter(({ data }) =>
    data.phenotype_ratings?.withdrawal?.effect >= 2 && data.phenotype_ratings?.chronic?.effect >= 2);
  sorted = eligible.filter(({ data }) => !done.has(data.slug)).sort(bySlug);
  selected = sorted;
  if (!selected.length) { console.error('fatal: persistent-priority selection is empty'); process.exit(1); }
}
const N = selected.length;

const git = (cmd) => execSync(cmd, { cwd: DIRS.root, encoding: 'utf8' }).trim();
const head = git('git rev-parse HEAD');
const tree = git('git rev-parse HEAD:pathways');

const doc = {
  generated_at: git('git log -1 --format=%cI'),
  generated_at_note: 'HEAD commit date at selection time (not the wall clock), so a rerun at the same HEAD is byte-identical',
  generated_by: 'tools/falsify-select.mjs',
  run: RUN.run,
  rule_id: rule,
  rule: RULES[rule],
  excluded_runs: excludedRuns,
  scorer_version: selected[0].data.scores?.scorer ?? null,
  selection: { file: `${RUN.REL}/selection.json`, head_sha: head, pathways_sha: tree },
  composite_range: { first: selected[0].data.scores?.composite, last: selected[N - 1].data.scores?.composite },
  next_outside_cut: { rank: N + 1, composite: sorted[N]?.data.scores?.composite ?? null, slug: sorted[N]?.data.slug ?? null },
  items: selected.map((x, i) => ({
    rank: i + 1,
    slug: x.data.slug,
    composite: x.data.scores?.composite ?? null,
    status: x.data.status,
    file: path.relative(DIRS.root, x.file),
  })),
};

fs.mkdirSync(OUT_DIR, { recursive: true });
writeJSON(OUT, doc);
console.log(`wrote ${path.relative(DIRS.root, OUT)}: ${doc.items.length} records (rule ${rule}), composite ${doc.composite_range.first} -> ${doc.composite_range.last}`);
console.log(`first: ${doc.items[0].slug} (${doc.items[0].composite}); last: ${doc.items[N - 1].slug} (${doc.items[N - 1].composite})`);
if (excludedRuns.length) console.log(`excluded (done in other runs): ${excludedRuns.map((r) => `${r.run} ${r.done_slugs}`).join(', ')}`);
console.log(`pathways sha at selection: ${tree}`);
console.log(`next outside the cut: #${doc.next_outside_cut.rank} ${doc.next_outside_cut.slug} (${doc.next_outside_cut.composite})`);
