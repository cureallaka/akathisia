// Pass C run-directory resolution, shared by falsify-select, falsify-search,
// apply-falsification and report. One run = one directory runs/<run-id>/
// holding selection.json, verdicts.json, search-log.jsonl and a gitignored
// cache/. The run id doubles as the provenance TAG written into records.
//
//   --run <id>      default falsify-2026-09-23 (the first Pass C run)
//   --print-paths   print the resolved run paths as JSON and exit before any
//                   write (used by the doctor test)
import fs from 'node:fs';
import path from 'node:path';
import { DIRS } from './core.mjs';

export const DEFAULT_RUN = 'falsify-2026-09-23';
const RUN_ID = /^falsify-\d{4}-\d{2}-\d{2}[a-z0-9-]*$/;

export function runIdFromArgv(argv = process.argv) {
  const i = argv.indexOf('--run');
  if (i === -1) return DEFAULT_RUN;
  const id = argv[i + 1];
  if (!id || id.startsWith('--') || !RUN_ID.test(id)) {
    throw new Error(`--run needs an id matching ${RUN_ID} (got ${id ?? 'nothing'})`);
  }
  return id;
}

export function resolveFalsifyRun(runId = DEFAULT_RUN) {
  if (!RUN_ID.test(runId)) throw new Error(`bad run id: ${runId}`);
  const BASE = path.join(DIRS.runs, runId);
  return {
    run: runId,
    TAG: runId,
    REL: `runs/${runId}`,
    BASE,
    CACHE: path.join(BASE, 'cache'),
    SELECTION: path.join(BASE, 'selection.json'),
    VERDICTS: path.join(BASE, 'verdicts.json'),
    SEARCH_LOG: path.join(BASE, 'search-log.jsonl'),
  };
}

// Paths relative to the repo root with forward slashes, for printing and tests.
export function relPaths(r) {
  const rel = (p) => path.relative(DIRS.root, p).split(path.sep).join('/');
  return { run: r.run, TAG: r.TAG, BASE: rel(r.BASE), SELECTION: rel(r.SELECTION), VERDICTS: rel(r.VERDICTS) };
}

export function maybePrintPaths(r, argv = process.argv) {
  if (!argv.includes('--print-paths')) return;
  console.log(JSON.stringify(relPaths(r)));
  process.exit(0);
}

// Every runs/falsify-*/ directory that holds a selection.json or a
// verdicts.json, oldest first (run ids embed their date, so a name sort is a
// date sort).
export function listFalsifyRuns() {
  return fs.readdirSync(DIRS.runs, { withFileTypes: true })
    .filter((d) => d.isDirectory() && RUN_ID.test(d.name))
    .map((d) => resolveFalsifyRun(d.name))
    .filter((r) => fs.existsSync(r.SELECTION) || fs.existsSync(r.VERDICTS))
    .sort((a, b) => a.run.localeCompare(b.run));
}
