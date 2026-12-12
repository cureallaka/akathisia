// B2 guard for node (discovery/mechmap/HANDOFF-2026-10-20d ruling 4; a copy of rsi2_guard.mjs, which is not edited): import
// this module FIRST, so its body runs before any other module body. It patches node:fs so that, for the rest of the
// process, any read, open, stat or listing of an evaluation-layer path throws, and the read-only inputs can be read but
// never written. Changed from rsi2_guard.mjs, and only this: registry/seats-v2.json is opened read-only under A1 (D-081;
// seat S's config), so any write mode on it is refused; registry/seats-v1.json is read-only too (A1). Every other
// closure is kept (gate-v2 stays closed). Added, from the brief's never-open list (§0 rule 6), all closed: runs/P0/
// (lib.mjs's default RUNS; nothing of B2 may touch it), registry/affinity-v1.jsonl, registry/seeds-v1.json, the root
// data/ folder and any account-*.json under a live* folder of a work/ folder. A two-path call (rename, copy, link, cp,
// symlink) is checked on both paths, the destination as a write. `noNetwork()` makes globalThis.fetch throw.
import fs from "node:fs";
import path from "node:path";
import { syncBuiltinESMExports } from "node:module";
import { fileURLToPath } from "node:url";

const MM = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const ROOT = path.resolve(MM, "..", "..");
const REG = path.join(MM, "registry"), RUNS = path.join(MM, "runs");
const norm = (p) => path.resolve(String(p instanceof URL ? fileURLToPath(p) : p)).toLowerCase();
const REG_CLOSED = [/^vb-v1\.json$/, /^vb-v2\.json$/, /^controls-v1\.json$/, /^c-facts-/, /^cutoffs-v1\.json$/, /^heldout-rule-v1\.json$/,
  /^newdrugs-/, /^nulls-v1\.json$/, /^thresholds-v1\.json$/, /^gate-v2/, /^affinity-v1\.jsonl$/, /^seeds-v1\.json$/];
const DIRS_CLOSED = [path.join(REG, "prompts"), path.join(RUNS, "P5O"), path.join(RUNS, "P6"), path.join(RUNS, "P0"), path.join(ROOT, "data"),
  "<work>\\runs\\p6"].map(norm);
const READ_ONLY = new Set([path.join(REG, "bridge-v1.json"), path.join(REG, "prompts", "readout-review-v2.txt"),
  path.join(REG, "seats-v2.json"), path.join(REG, "seats-v1.json")].map(norm));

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

const refuse = (p, write) => { const why = closedWhy(p, write); if (why) throw new Error(`B2_GUARD evaluation layer: ${why}`); };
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
  globalThis.fetch = () => { throw new Error("B2_GUARD network"); };
}
