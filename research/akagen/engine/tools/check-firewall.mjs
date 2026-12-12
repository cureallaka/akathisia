#!/usr/bin/env node
// check-firewall.mjs — T4 of the 2026-09-21 improvement package: verify the
// one-way firewall (AGENTS.md rule 2) still holds, in code. Scans every script
// under pipeline/ and engine/ (*.mjs, *.js, *.py) for two classes of finding:
//
//   1. WRITE ESCAPE — a write operation (fs.writeFile*/appendFile/copyFile/
//      rename/unlink/rm/mkdir/open with a write flag, createWriteStream; Python
//      open('w'/'a'/'x'/'+'), pathlib .write_text/.write_bytes/.mkdir, shutil.*,
//      os.rename/remove/unlink/makedirs) whose line references a path that
//      resolves OUTSIDE this repository: an absolute path literal rooted
//      elsewhere, a ".." traversal fragment, or a sibling-repo name
//      (cureallaka / akapath / akagrid / akasynth / aka).
//   2. PATIENT-TEXT PATH — any read or write whose line references a patient
//      text path (cureallaka/data/raw/ or cureallaka/data/processed/, or the
//      generic data/raw|data/processed fragments). COMMON_RULES #5: patient
//      text never moves; prompts carry labels and counts only (rule 3's
//      rendered-question scan lives in check.mjs; this is the path-level net).
//
// Reads of the sibling repos' NON-patient files are allowed (rule 2: akagen
// reads from cureallaka/akapath/akagrid) — e.g. make_seeds.mjs's read of
// ../akapath/census.json is legitimate and reported only as an observation.
//
// Exit 0 = no violation; exit 1 = at least one violation. Observations never
// fail the check. Documented limits (stated here, honestly): this is a static,
// line-level tripwire. A path assembled dynamically across lines or entirely
// from variables leaves no literal on the write line and is not flagged; the
// definitive guarantee is that the operator runs scripts, not agents
// (AGENTS.md rule 6), and this tool is the cheap standing net run before every
// tranche alongside check.mjs's byte-exact privacy scan.
//
//   node engine/tools/check-firewall.mjs
//
// Offline and deterministic: reads source files, writes nothing, no network.
import fs from "node:fs";
import path from "node:path";
import { WING } from "../lib/ledger.mjs";

const SCANNED_DIRS = ["pipeline", "engine", "census"];
const EXTS = new Set([".mjs", ".js", ".py"]);
const SKIP_DIRS = new Set(["node_modules", "__pycache__", ".git"]);

const WRITE_RE = /(?:fs\.(?:writeFile|appendFile|createWriteStream|copyFile|rename|unlink|rm|rmdir|truncate|chmod|mkdir|open)(?:Sync)?\(|(?:write_text|write_bytes)\(|\.mkdir\(|shutil\.(?:copy|copytree|move|rmtree)|os\.(?:rename|replace|remove|unlink|makedirs|rmdir)|\bopen\([^)]*['"][wax]\+?['"])/;
const READ_RE = /(?:fs\.(?:readFile|createReadStream|open)(?:Sync)?\(|\bopen\(|read_text\(|read_bytes\()/;
// paths that leave this repo: an absolute path literal NOT containing "akagen",
// or a sibling-repo name in a literal. A bare ".." fragment alone is NOT escape
// evidence (path.resolve(HERE, "..") resolves INTO the akagen root); traversal
// counts only when a sibling-repo token is on the same line.
const ESCAPE_RE = /(?:[A-Za-z]:[\\/](?![^"']*\bakagen\b)|\b(?:cureallaka|akapath|akagrid|akasynth)\b|(?<![A-Za-z])\baka\b(?![a-z]))/;
const SIBLING_RE = /\b(?:cureallaka|akapath|akagrid|akasynth)\b|(?<![A-Za-z])\baka\b(?![a-z])/;
const TRAVERSAL_RE = /(?:^|[^A-Za-z])\.\.(?:[\\/]|$)/;
const PATIENT_RE = /data[/\\](?:raw|processed)\b|cureallaka[/\\]data\b/;

// Waived findings: printed every run, never silent. Each carries a dated reason
// and is re-examinable; adding a waiver requires a justification a reviewer can
// check. Currently one: the RETIRED pilot renderer's atlas read.
const WAIVERS = new Map([
  ["pipeline/build_map.py:340", {
    reason: "RETIRED renderer (README pipeline block: 'RETIRED renderer kept for reference'); the hardcoded atlas path is the pilot's sanctioned one-way aggregate read (DESIGN §4: aggregate counts only); the file is not invoked by the engine pipeline and was not run in this package. Kept verbatim as reference rather than edited (conservative option, COMMON_RULES #9). Re-flagged here every run so the waiver stays visible; only the maintainer can retire it.",
    date: "2026-09-22",
  }],
]);
const SELF = "engine/tools/check-firewall.mjs"; // self-excluded from scanning: its own regex literals describe the patterns and would self-flag

const findings = [];   // {severity: VIOLATION|OBSERVATION, file, line, kind, text}
let scannedFiles = 0, scannedLines = 0, writeCalls = 0, readCalls = 0;

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.isDirectory()) { if (!SKIP_DIRS.has(e.name)) walk(path.join(dir, e.name), out); continue; }
    if (!EXTS.has(path.extname(e.name))) continue;
    out.push(path.join(dir, e.name));
  }
  return out;
}

for (const base of SCANNED_DIRS) {
  const files = walk(path.join(WING, base));
  for (const file of files.sort()) {
    const rel = path.relative(WING, file).replace(/\\/g, "/");
    if (rel === SELF) continue; // self-excluded (see SELF above)
    scannedFiles++;
    const lines = fs.readFileSync(file, "utf8").split("\n");
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i];
      scannedLines++;
      const isWrite = WRITE_RE.test(line);
      const isRead = READ_RE.test(line);
      if (isWrite) writeCalls++;
      else if (isRead) readCalls++;
      // literals on the same line (string + template) carry the path evidence
      const lits = [...line.matchAll(/"([^"]*)"|'([^']*)'|`([^`]*)`/g)].map((m) => m[1] ?? m[2] ?? m[3] ?? "");
      const evidence = lits.join(" ");
      const text = line.trim().slice(0, 160);
      if (PATIENT_RE.test(line)) {
        findings.push({ severity: "VIOLATION", file: rel, line: i + 1, kind: isWrite ? "patient-text-path in WRITE" : "patient-text-path in READ", text });
        continue;
      }
      if (isWrite && ESCAPE_RE.test(evidence)) {
        findings.push({ severity: "VIOLATION", file: rel, line: i + 1, kind: "write may escape akagen", text });
      }
      if (isWrite && TRAVERSAL_RE.test(evidence) && SIBLING_RE.test(evidence)) {
        findings.push({ severity: "VIOLATION", file: rel, line: i + 1, kind: "write traverses out toward a sibling repo", text });
      }
      // cross-repo path construction on a non-call line (e.g. a const feeding a
      // read elsewhere): allowed by rule 2 for non-patient files, but it is the
      // one place the firewall is held by convention — surface it every run.
      if (!isWrite && !isRead && /path\.(?:resolve|join)\(/.test(line) && ESCAPE_RE.test(evidence)) {
        findings.push({ severity: "OBSERVATION", file: rel, line: i + 1, kind: "cross-repo path literal (read context assumed; allowed by rule 2)", text });
      }
      if (isRead && ESCAPE_RE.test(evidence) && !PATIENT_RE.test(line)) {
        findings.push({ severity: "OBSERVATION", file: rel, line: i + 1, kind: "read outside akagen (allowed by rule 2; must stay non-patient)", text });
      }
    }
  }
}

const violations = findings.filter((f) => f.severity === "VIOLATION" && !WAIVERS.has(f.file + ":" + f.line));
const waived = findings.filter((f) => f.severity === "VIOLATION" && WAIVERS.has(f.file + ":" + f.line));
const observations = findings.filter((f) => f.severity === "OBSERVATION");

console.log("== akagen firewall check — one-way firewall (AGENTS.md rule 2) + patient-text egress (COMMON_RULES #5) ==");
console.log(`scanned ${scannedFiles} scripts / ${scannedLines} lines under ${SCANNED_DIRS.map((d) => d + "/").join(", ")}; ${writeCalls} write-call line(s), ${readCalls} read-call line(s)`);
for (const f of observations) console.log(`OBS ${f.file}:${f.line} — ${f.kind}: ${f.text}`);
for (const f of waived) console.log(`WAIVED VIOLATION ${f.file}:${f.line} — ${f.kind}: ${f.text}\n    waiver: ${WAIVERS.get(f.file + ":" + f.line).reason}`);
for (const f of violations) console.log(`VIOLATION ${f.file}:${f.line} — ${f.kind}: ${f.text}`);
console.log(violations.length
  ? `\n${violations.length} unwaived violation(s), ${waived.length} waived, ${observations.length} observation(s) — EXIT 1`
  : `\n0 unwaived violations, ${waived.length} waived (printed above), ${observations.length} observation(s) — EXIT 0`);
process.exit(violations.length ? 1 : 0);
