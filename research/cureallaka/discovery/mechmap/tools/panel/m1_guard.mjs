// M1 guard for node (discovery/mechmap/HANDOFF-2026-10-27 T3; modelled on b2_guard.mjs, which is not edited): import this
// module FIRST, so its body runs before any other module body. panel-m1.mjs does. Its body does two things, in this order.
// 1. Registration (§4.1, §0 rule 11). When the main script is panel-m1.mjs, whatever its arguments, or any argument is
//    --run, the process stops with exit 5 and one `M1_GUARD refused: <reason>` line on stderr, before any key, registry
//    file or request is read, unless registry/REGISTRATION-M1.json (T6) is committed at HEAD (git cat-file -e HEAD:<path>),
//    its working copy equals HEAD's (git diff --quiet HEAD -- <path>), and `py -B discovery/mechmap/tools/register.py
//    verify M1` exits 0. The git checks come first, so register.py, which opens the record and re-hashes every file it
//    lists, runs only once the record is committed. The dry run is gated too: it loads the seat files and the prompt (T7).
// 2. As b2_guard.mjs: node:fs is patched so that, for the rest of the process, any read, open, stat or listing of a
//    closed path throws, and the read-only inputs can be read but never written. Read-only: the gate's registered inputs
//    registry/gate-v2.json, seats-v1.json, seats-v2.json and prompts/statement-check-v5.txt. Closed, from the brief's
//    never-open list (§0 rule 7): every other prompt and gate-v2* file, registry/vb-*, controls-v1, c-facts-*,
//    c-anchors-v1, cutoffs-v1, heldout-rule-v1, newdrugs-*, nulls-v1, thresholds-v1, affinity-v1.jsonl and seeds-v1.json,
//    runs/P0/ (lib.mjs's default RUNS; nothing of M1 may touch it), runs/P5N/, runs/P5O/, runs/P6/, runs/*/vb.json,
//    engine/val1/, work/cache/, the root data/ folder, the loop's runs\p6, Downloads and any account-*.json under a live*
//    folder of a work/ folder. Changed from b2_guard.mjs: part 1 is new; gate-v2.json is read-only, not closed (panel-m1
//    hashes it as a registered input, P4); bridge-v1.json is not an M1 input and readout-review-v2.txt is closed with the
//    other prompts. A two-path call (rename, copy, link, cp, symlink) is checked on both paths, the destination as a write.
//    `noNetwork()` makes globalThis.fetch throw.
// V-A (R5): if T6 names panel-m1.mjs for V-A, it adds V-A's prompt to READ_ONLY here, and nothing else.
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { syncBuiltinESMExports } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const MM = path.resolve(HERE, "..", "..");
const ROOT = path.resolve(MM, "..", "..");
const REG = path.join(MM, "registry"), RUNS = path.join(MM, "runs");
const norm = (p) => path.resolve(String(p instanceof URL ? fileURLToPath(p) : p)).toLowerCase();
export const STAGE = "M1";
export const RECORD = `discovery/mechmap/registry/REGISTRATION-${STAGE}.json`; // relative to the root, as git and register.py name it
export const EXIT_REFUSED = 5;

// ---------------- 1. Registration
const run = (cmd, args) => spawnSync(cmd, args, { cwd: ROOT, encoding: "utf8", windowsHide: true, stdio: ["ignore", "pipe", "pipe"] });

// null when the record is committed at HEAD, unchanged in the working copy and verified; else the reason (paths only).
export function registrationRefusal() {
  const inHead = run("git", ["cat-file", "-e", `HEAD:${RECORD}`]);
  if (inHead.error || inHead.status !== 0) return `${RECORD} is not committed at HEAD: T6 registers before any request`;
  const same = run("git", ["diff", "--quiet", "HEAD", "--", RECORD]);
  if (same.error || same.status !== 0) return `${RECORD} differs from HEAD in the working copy (R9: the record is never edited)`;
  const v = run("py", ["-B", "discovery/mechmap/tools/register.py", "verify", STAGE]);
  if (v.error || v.status !== 0) {
    const tail = `${v.stdout ?? ""}${v.stderr ?? ""}`.trim().split(/\r?\n/).slice(-20).join("\n");
    if (tail) fs.writeSync(2, tail + "\n");
    return `register.py verify ${STAGE} ${v.error ? `could not run (${v.error.code ?? v.error.message})` : `exited ${v.status}`}`;
  }
  return null;
}

const argv = process.argv.slice(2);
const mainIsDriver = Boolean(process.argv[1]) && norm(process.argv[1]) === norm(path.join(HERE, "panel-m1.mjs"));
if (mainIsDriver || argv.includes("--run")) {
  const why = registrationRefusal();
  if (why) {
    fs.writeSync(2, `M1_GUARD refused: ${why}\n`);
    process.exit(EXIT_REFUSED);
  }
  fs.writeSync(2, `M1_GUARD: ${RECORD} committed at HEAD and register.py verify ${STAGE} OK\n`);
}

// ---------------- 2. Evaluation-layer closures (as b2_guard.mjs)
const REG_CLOSED = [/^vb-/, /^controls-v1\.json$/, /^c-facts-/, /^c-anchors-v1/, /^cutoffs-v1\.json$/, /^heldout-rule-v1\.json$/,
  /^newdrugs-/, /^nulls-v1\.json$/, /^thresholds-v1\.json$/, /^gate-v2/, /^affinity-v1\.jsonl$/, /^seeds-v1\.json$/];
const DIRS_CLOSED = [path.join(REG, "prompts"), path.join(RUNS, "P5N"), path.join(RUNS, "P5O"), path.join(RUNS, "P6"), path.join(RUNS, "P0"),
  path.join(MM, "engine", "val1"), path.join(MM, "work", "cache"), path.join(ROOT, "data"),
  "<work>\\runs\\p6"].map(norm);
const READ_ONLY = new Set([path.join(REG, "gate-v2.json"), path.join(REG, "seats-v1.json"), path.join(REG, "seats-v2.json"),
  path.join(REG, "prompts", "statement-check-v5.txt")].map(norm));

export function closedWhy(p, write = false) {
  const n = norm(p);
  if (READ_ONLY.has(n)) return write ? `read-only input ${path.basename(n)}` : null;
  const parts = n.split(path.sep);
  if (parts.includes("downloads")) return "Downloads";
  for (const d of DIRS_CLOSED) if (n === d || n.startsWith(d + path.sep)) return `closed folder ${path.basename(d)}`;
  if (path.dirname(n) === norm(REG) && REG_CLOSED.some((rx) => rx.test(path.basename(n)))) return `registry/${path.basename(n)}`;
  if (path.basename(n) === "vb.json" && path.dirname(path.dirname(n)) === norm(RUNS)) return "runs/*/vb.json";
  const w = parts.indexOf("work");
  if (/^account-.*\.json$/.test(path.basename(n)) && w >= 0 && parts.slice(w + 1, -1).some((s) => s.startsWith("live"))) return "work/**/live*/account-*.json";
  return null;
}

const refuse = (p, write) => { const why = closedWhy(p, write); if (why) throw new Error(`M1_GUARD evaluation layer: ${why}`); };
const isPath = (p) => typeof p === "string" || p instanceof URL || Buffer.isBuffer(p);
const WRITES = /[wa+]/;
const wrap = (obj, name, isWrite) => {
  const f = obj[name];
  if (typeof f !== "function") return;
  obj[name] = function (p, ...rest) { if (isPath(p)) refuse(p, isWrite(rest)); return f.call(this, p, ...rest); };
};
// Two paths: the first is read (or written, for rename), the second is always a write.
const wrap2 = (obj, name, firstWrites) => {
  const f = obj[name];
  if (typeof f !== "function") return;
  obj[name] = function (a, b, ...rest) { if (isPath(a)) refuse(a, firstWrites); if (isPath(b)) refuse(b, true); return f.call(this, a, b, ...rest); };
};
const never = () => false, always = () => true;
const flagWrites = (rest) => { const fl = rest[0]; return typeof fl === "string" ? WRITES.test(fl) : typeof fl === "number" ? (fl & 3) !== 0 : false; };
for (const n of ["readFileSync", "readFile", "existsSync", "statSync", "stat", "lstatSync", "readdirSync", "readdir", "opendirSync", "createReadStream", "accessSync"]) wrap(fs, n, never);
for (const n of ["writeFileSync", "writeFile", "appendFileSync", "appendFile", "createWriteStream", "unlinkSync", "rmSync", "truncateSync", "mkdirSync",
  "rmdirSync", "chmodSync", "utimesSync", "lutimesSync"]) wrap(fs, n, always);
wrap(fs, "openSync", flagWrites);
wrap(fs, "open", flagWrites);
for (const n of ["renameSync", "rename"]) wrap2(fs, n, true);
for (const n of ["copyFileSync", "copyFile", "cpSync", "cp", "linkSync", "link"]) wrap2(fs, n, false);
for (const n of ["symlinkSync", "symlink"]) { const f = fs[n]; fs[n] = function (target, p, ...rest) { if (isPath(p)) refuse(p, true); return f.call(this, target, p, ...rest); }; }
for (const n of ["readFile", "readdir", "stat", "open", "opendir", "access"]) wrap(fs.promises, n, n === "open" ? flagWrites : never);
for (const n of ["writeFile", "appendFile", "unlink", "rm", "truncate", "mkdir", "rmdir", "chmod", "utimes"]) wrap(fs.promises, n, always);
wrap2(fs.promises, "rename", true);
for (const n of ["copyFile", "cp", "link"]) wrap2(fs.promises, n, false);
{ const f = fs.promises.symlink; fs.promises.symlink = function (target, p, ...rest) { if (isPath(p)) refuse(p, true); return f.call(this, target, p, ...rest); }; }
syncBuiltinESMExports(); // named imports of node:fs and node:fs/promises get the patched functions too

export function noNetwork() {
  globalThis.fetch = () => { throw new Error("M1_GUARD network"); };
}
