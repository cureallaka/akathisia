// RSI-2 guard for node (discovery/mechmap/HANDOFF-2026-10-13b §0 rule 8; tools/rsi2_guard.py's list): import this module
// FIRST, so its body runs before any other module body. It patches node:fs so that, for the rest of the process, any
// read, open, stat or listing of an evaluation-layer path throws, and the two read-only inputs (registry/bridge-v1.json,
// registry/prompts/readout-review-v2.txt) can be read but never written. registry/seats-v2.json and gate-v2 stay
// closed, as in tools/rsi1_guard.py (rsi-v1.json lists them in the evaluation layer). `noNetwork()` makes
// globalThis.fetch throw.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const MM = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const REG = path.join(MM, "registry"), RUNS = path.join(MM, "runs");
const norm = (p) => path.resolve(String(p instanceof URL ? fileURLToPath(p) : p)).toLowerCase();
const REG_CLOSED = [/^vb-v1\.json$/, /^vb-v2\.json$/, /^controls-v1\.json$/, /^c-facts-/, /^cutoffs-v1\.json$/, /^heldout-rule-v1\.json$/,
  /^newdrugs-/, /^nulls-v1\.json$/, /^thresholds-v1\.json$/, /^gate-v2/, /^seats-v2/];
const DIRS_CLOSED = [path.join(REG, "prompts"), path.join(RUNS, "P5O"), path.join(RUNS, "P6"), "<work>\\runs\\p6"].map(norm);
const READ_ONLY = new Set([path.join(REG, "bridge-v1.json"), path.join(REG, "prompts", "readout-review-v2.txt")].map(norm));

export function closedWhy(p, write = false) {
  const n = norm(p);
  if (READ_ONLY.has(n)) return write ? `read-only input ${path.basename(n)}` : null;
  if (n.split(path.sep).includes("downloads")) return "Downloads";
  for (const d of DIRS_CLOSED) if (n === d || n.startsWith(d + path.sep)) return `closed folder ${path.basename(d)}`;
  if (path.dirname(n) === norm(REG) && REG_CLOSED.some((rx) => rx.test(path.basename(n)))) return `registry/${path.basename(n)}`;
  if (path.basename(n) === "vb.json" && path.dirname(path.dirname(n)) === norm(RUNS)) return "runs/*/vb.json";
  return null;
}

const refuse = (p, write) => { const why = closedWhy(p, write); if (why) throw new Error(`RSI2_GUARD evaluation layer: ${why}`); };
const WRITES = /[wa+]/;
const wrap = (obj, name, isWrite) => {
  const f = obj[name];
  if (typeof f !== "function") return;
  obj[name] = function (p, ...rest) { if (typeof p === "string" || p instanceof URL || Buffer.isBuffer(p)) refuse(p, isWrite(rest)); return f.call(this, p, ...rest); };
};
const never = () => false, always = () => true;
const flagWrites = (rest) => { const fl = rest[0]; return typeof fl === "string" ? WRITES.test(fl) : typeof fl === "number" ? (fl & 3) !== 0 : false; };
for (const n of ["readFileSync", "readFile", "existsSync", "statSync", "stat", "lstatSync", "readdirSync", "readdir", "opendirSync", "createReadStream", "accessSync"]) wrap(fs, n, never);
for (const n of ["writeFileSync", "writeFile", "appendFileSync", "appendFile", "createWriteStream", "unlinkSync", "rmSync", "renameSync", "truncateSync", "mkdirSync"]) wrap(fs, n, always);
wrap(fs, "openSync", flagWrites);
wrap(fs, "open", flagWrites);
for (const n of ["readFile", "readdir", "stat", "open", "opendir", "access"]) wrap(fs.promises, n, n === "open" ? flagWrites : never);
for (const n of ["writeFile", "appendFile", "unlink", "rm", "rename", "truncate", "mkdir"]) wrap(fs.promises, n, always);

export function noNetwork() {
  globalThis.fetch = () => { throw new Error("RSI2_GUARD network"); };
}
