// oe-batch.mjs -- T1 s4 (behaves exactly as T3 says). Walks R1's run list and, for each run
// without a complete G0/runs/oe/<run>.json, asks exactly as T3 s3 says (via oe-run.mjs's
// runOne, one ask at a time). Resumable: a re-launch skips completed runs and never re-asks a
// run whose article_id is recorded but not yet fetched (it fetches instead). Holds the pid file
// work/g0/oe-batch.pid (refuses to start if a live one exists) and logs to work/g0/oe-batch.log.
//
// Replacement rule (T3 s3.7): a run that errored, came back empty (records == 0), or has
// well_formed < records / 2 gets one replacement ask `<run>x`, scheduled after all 24 first
// runs (coverage first -- R1's spirit: if the night ends early, every wing has its first run),
// within the cap of 30 total asks counted from the run files. A 429 that survives its back-offs
// stops the batch with BLOCKED_429; a 403/challenge stops all asks for good with BLOCKED_403.
//
// usage: node oe-batch.mjs [--dry]     (--dry: list planned runs, ask nothing)
import fs from "node:fs";
import path from "node:path";
import { G0, WORK, CAPS, runList } from "./lib.mjs";
import { runOne } from "./oe-run.mjs";

const PID_FILE = path.join(WORK, "oe-batch.pid");
const LOG_FILE = path.join(WORK, "oe-batch.log");
const log = (line) => {
  const stamp = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  fs.mkdirSync(path.dirname(LOG_FILE), { recursive: true });
  fs.appendFileSync(LOG_FILE, `${stamp} ${line}\n`);
  console.error(`${stamp} ${line}`);
};

const runRec = (run) => {
  const p = path.join(G0, "runs", "oe", `${run}.json`);
  try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return null; }
};
const complete = (run) => { const r = runRec(run); return !!(r && r.answer_sha256 && r.answer_chars > 0); };
const askedCount = () => { // every run file that carries an article_id = one ask
  const dir = path.join(G0, "runs", "oe");
  let n = 0;
  try { for (const f of fs.readdirSync(dir)) { const r = runRec(f.replace(/\.json$/, "")); if (r?.article_id) n++; } } catch { /* dir absent */ }
  return n;
};
const pidAlive = (pid) => {
  try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; }
};

function plannedRuns() {
  const first = runList(); // R1's order: all R1s, then R2s, then R3s (persistence first)
  const queue = first.filter((r) => !complete(r)); // resumable: completed runs are skipped
  return { first, queue };
}

function main() {
  if (fs.existsSync(PID_FILE)) {
    const old = Number(fs.readFileSync(PID_FILE, "utf8").trim());
    if (Number.isInteger(old) && old > 0 && pidAlive(old)) {
      console.error(`oe-batch: a live batch exists (pid ${old}); refusing to start`);
      process.exit(3);
    }
    log(`stale pid file (${old}) removed`);
    fs.rmSync(PID_FILE);
  }
  fs.mkdirSync(path.dirname(PID_FILE), { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  log(`batch started, pid ${process.pid}`);

  const { first, queue } = plannedRuns();
  const todo = [];
  for (const r of first) todo.push({ run: r, isRepl: false });
  log(`plan: ${first.length} first runs, ${queue.length} incomplete, ${askedCount()} ask(s) already on record`);
  if (process.argv.includes("--dry")) {
    for (const t of todo) console.log(t.run);
    fs.rmSync(PID_FILE);
    return;
  }

  const replacements = []; // { base, reason } -- scheduled after the 24 first runs
  const seenAsk = askedCount();
  if (seenAsk > CAPS.asks) {
    log(`BLOCKED_CAP: ${seenAsk} asks already recorded, above the ${CAPS.asks} cap`);
    fs.rmSync(PID_FILE);
    process.exit(4);
  }

  const failedBase = new Set();
  (async () => {
    try {
      for (const t of todo) {
        const run = t.run;
        if (askedCount() >= CAPS.asks && !complete(run)) {
          log(`BLOCKED_CAP: at the ${CAPS.asks}-ask cap with incomplete runs remaining`);
          return;
        }
        log(`run ${run} start (asks so far ${askedCount()}/${CAPS.asks})`);
        try {
          const r = await runOne(run);
          if (r.skipped) { log(`run ${run} already complete`); continue; }
          const rec = r.rec;
          let reason = null;
          if (!rec.records) reason = "empty";
          else if ((rec.well_formed ?? 0) < (rec.records ?? 0) / 2) reason = `well_formed ${rec.well_formed}/${rec.records}`;
          if (reason) {
            log(`run ${run} low quality: ${reason} -> replacement scheduled`);
            if (!failedBase.has(run) && !run.endsWith("x")) replacements.push({ base: run, reason });
            failedBase.add(run);
          } else {
            log(`run ${run} done: records=${rec.records} well_formed=${rec.well_formed} gaps=${rec.gaps}`);
          }
        } catch (e) {
          const msg = String(e?.message ?? e);
          if (/BLOCKED_403/.test(msg)) { log(`BLOCKED_403: ${msg}`); return; }
          if (/BLOCKED_429/.test(msg)) { log(`BLOCKED_429: ${msg}`); return; }
          log(`run ${run} errored: ${msg.slice(0, 300)} -> replacement scheduled`);
          if (!run.endsWith("x")) replacements.push({ base: run, reason: `error: ${msg.slice(0, 120)}` });
          failedBase.add(run);
        }
      }
      // ---- replacements (T3 s3.7), one per failed base run, after all first runs ----
      for (const { base, reason } of replacements) {
        const run = `${base}x`;
        if (complete(base)) { log(`replacement ${run} skipped: base completed meanwhile`); continue; }
        if (askedCount() >= CAPS.asks) { log(`BLOCKED_CAP: at the ${CAPS.asks}-ask cap before replacement ${run}`); return; }
        log(`replacement ${run} start (${reason})`);
        try {
          const r = await runOne(run);
          log(`replacement ${run} done: records=${r.rec.records} well_formed=${r.rec.well_formed}`);
        } catch (e) {
          const msg = String(e?.message ?? e);
          if (/BLOCKED_403/.test(msg)) { log(`BLOCKED_403: ${msg}`); return; }
          if (/BLOCKED_429/.test(msg)) { log(`BLOCKED_429: ${msg}`); return; }
          log(`replacement ${run} errored: ${msg.slice(0, 300)}`);
        }
      }
      log(`batch finished: first runs complete on entry ${first.length - queue.length}/${first.length}, ${askedCount()} asks total`);
    } finally {
      fs.rmSync(PID_FILE, { force: true });
      log(`batch exited, pid file removed`);
    }
  })().catch((e) => { log(`batch crashed: ${String(e?.stack ?? e).slice(0, 500)}`); fs.rmSync(PID_FILE, { force: true }); process.exit(1); });
}

main();