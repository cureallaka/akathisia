// panel-driver.mjs -- T5 s2: runs the panel's first pass (all items, arbiter on splits) and,
// after it completes, the repeat pass (40 calibration items), sequentially, detached-friendly.
// Holds the pid file work/g0/panel.pid (refuses a live one) and logs to work/g0/panel.log.
// panel.mjs resumes per pass (skips already-judged item_ids), so a crash + relaunch is safe.
//
// usage: node panel-driver.mjs
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { G0, PILOT, WORK } from "./lib.mjs";

const PID_FILE = path.join(WORK, "panel.pid");
const LOG_FILE = path.join(WORK, "panel.log");
const log = (line) => {
  const stamp = new Date().toISOString().replace(/\.\d+Z$/, "Z");
  fs.appendFileSync(LOG_FILE, `${stamp} ${line}\n`);
  console.error(`${stamp} ${line}`);
};
const pidAlive = (pid) => {
  try { process.kill(pid, 0); return true; } catch (e) { return e.code === "EPERM"; }
};

async function main() {
  if (fs.existsSync(PID_FILE)) {
    const old = Number(fs.readFileSync(PID_FILE, "utf8").trim());
    if (Number.isInteger(old) && old > 0 && pidAlive(old)) {
      console.error(`panel-driver: a live driver exists (pid ${old}); refusing to start`);
      process.exit(3);
    }
    log(`stale pid file (${old}) removed`);
    fs.rmSync(PID_FILE);
  }
  fs.mkdirSync(WORK, { recursive: true });
  fs.writeFileSync(PID_FILE, String(process.pid));
  log(`panel driver started, pid ${process.pid}`);

  const run = (args) => {
    log(`spawn: node panel.mjs ${args.join(" ")}`);
    const r = spawnSync("node", [path.join(G0, "tools", "panel.mjs"), ...args],
      { cwd: path.join(G0, "..", "..", ".."), stdio: "inherit" });
    log(`exit ${r.status}: ${args.join(" ")}`);
    return r.status;
  };

  try {
    const s1 = run([
      "--items", path.join(WORK, "panel", "items-first.jsonl"),
      "--pass", "first",
      "--judge", path.join(PILOT, "panel-judge-v1.txt"),
      "--arbiter", path.join(PILOT, "panel-arbiter-v1.txt"),
    ]);
    if (s1 !== 0) { log(`BLOCKED: first pass exited ${s1}`); return; }
    const s2 = run([
      "--items", path.join(WORK, "panel", "items-repeat.jsonl"),
      "--pass", "repeat",
      "--judge", path.join(PILOT, "panel-judge-v1.txt"),
    ]);
    if (s2 !== 0) { log(`BLOCKED: repeat pass exited ${s2}`); return; }
    log(`panel driver finished: first + repeat passes complete`);
  } finally {
    fs.rmSync(PID_FILE, { force: true });
    log("panel driver exited, pid file removed");
  }
}

main();