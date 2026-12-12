// Keeps the Snow batch going without a chat session attached: refreshes the viewer data every --every minutes
// while a batch runs, and restarts batch.mjs after it stops (60+ min cooldown after an OE pool refusal,
// 5 min after any other ask error). Gives up after 4 consecutive runs that ask nothing, or 30 restarts.
// usage: node supervise.mjs [--job batch|pass2] [--wait-pid <pid of an already-running job>] [--every 15]
// Run detached, e.g. cmd /c "node tools\supervise.mjs --wait-pid 1234 >> supervise.log 2>&1"
import fs from "node:fs";
import path from "node:path";
import { spawn, spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { graphComplete } from "./parse.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const EVERY = +arg("every", 15) * 60000, MIN = 60000;
// --job batch (first pass, default) or pass2 (second pass: audit + literature turns)
const JOB = arg("job", "batch");
const BATCH_ARGS = [JOB === "batch" ? "tools/batch.mjs" : `tools/${JOB}.mjs`, "--concurrency", "8", "--gap", "30"]; // batch | pass2 | pass3
const JOB_LOG = `${JOB}.log`;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = (...a) => console.log(new Date().toISOString().slice(0, 19).replace("T", " "), ...a);
const read = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), "utf8"));
const alive = pid => { try { process.kill(pid, 0); return true; } catch { return false; } };

function run(args, logName) {
  const fd = fs.openSync(path.join(ROOT, logName), "a");
  const child = spawn(process.execPath, args, { cwd: ROOT, stdio: ["ignore", fd, fd], windowsHide: true });
  const done = new Promise(r => child.on("exit", code => { fs.closeSync(fd); r(code); }));
  return { child, done };
}

async function refresh() {
  fs.appendFileSync(path.join(ROOT, "refresh.log"), `--- refresh ${new Date().toISOString()}\n`);
  for (const t of ["tools/reparse.mjs", "tools/apply-patches.mjs", "tools/resolve-cites.mjs", "tools/build-data.mjs"]) {
    const code = await run([t], "refresh.log").done;
    if (code) { log(`refresh: ${t} exited ${code}`); return; }
  }
  const tail = fs.readFileSync(path.join(ROOT, "refresh.log"), "utf8").trim().split("\n").pop();
  log("refresh:", tail);
}

// items with neither a finished status nor a complete graph, and not yet asked 3 times
// (second pass: whatever tools/pass2.mjs --status counts as not finished)
function remaining() {
  if (JOB !== "batch") {
    const r = spawnSync(process.execPath, [`tools/${JOB}.mjs`, "--status"], { cwd: ROOT, encoding: "utf8" });
    const n = +(JSON.parse(r.stdout.trim().split("\n").pop() || "{}").remaining ?? 1);
    return Array.from({ length: n }, (_, i) => i);
  }
  const state = read("state.json");
  return read("items.json").filter(it => {
    const s = state[it.id] || {};
    return s.status !== "done" && !graphComplete(path.join(ROOT, "graphs"), it.id) && (s.attempts || 0) < 3;
  }).map(it => it.id);
}

// the job log section written by the most recent run (sections start with a "--- " marker line)
function lastRun() {
  const text = fs.readFileSync(path.join(ROOT, JOB_LOG), "utf8");
  const sec = text.slice(text.lastIndexOf("\n--- ") + 1);
  const asked = (sec.match(/ asked /g) || []).length;
  // batch.log: "ASK FAILED on <id>: ..."; pass2/pass3 logs add the turn: "ASK FAILED on <id> t4: ..."
  const fail = [...sec.matchAll(/ASK FAILED on \S+(?: t\d)?: (.*?) -- halting/g)].pop()?.[1] || null;
  return { asked, fail };
}

let waitPid = arg("wait-pid") ? +arg("wait-pid") : null, current = null;
let restarts = 0, idleRuns = 0, lastRefresh = 0;
log(`supervisor up; waiting on ${waitPid ? "pid " + waitPid : "nothing"}; refresh every ${EVERY / MIN} min`);

for (;;) {
  const running = current ? current.child.exitCode === null : waitPid && alive(waitPid);
  if (running) {
    if (Date.now() - lastRefresh >= EVERY) { await refresh(); lastRefresh = Date.now(); }
    await sleep(MIN);
    continue;
  }
  await refresh(); lastRefresh = Date.now();
  const left = remaining();
  if (!left.length) { log("every item has a graph or has used its 3 asks; supervisor done"); break; }
  const { asked, fail } = lastRun();
  idleRuns = asked ? 0 : idleRuns + 1;
  if (idleRuns >= 4 || restarts >= 30) { log(`giving up: ${idleRuns} idle runs, ${restarts} restarts; ${left.length} items left`); break; }
  const pool = fail && /429|rate|limit|quota|too many|exceed|pool|hour/i.test(fail);
  const wait = fail ? (pool ? 60 * (1 + idleRuns) : 5) : 2;
  log(`batch stopped after ${asked} asks${fail ? ` (${fail.slice(0, 160)})` : ""}; ${left.length} left; restarting in ${wait} min`);
  await sleep(wait * MIN);
  restarts++;
  fs.appendFileSync(path.join(ROOT, JOB_LOG), `--- supervisor restart ${restarts} ${new Date().toISOString().slice(11, 19)}\n`);
  current = run(BATCH_ARGS, JOB_LOG); waitPid = null;
  log(`restart ${restarts}: batch pid ${current.child.pid}`);
}
process.exit(0);
