// stable-write.mjs — churn-free output for the deterministic tools (T4 of
// runs/HANDOFF-2026-09-25.md). A generated file is written only when its content changes;
// the generated-stamp lines and line endings (core.autocrlf checkouts hold CRLF) are ignored in
// that comparison. When a stamp must change, it comes from the HEAD commit, never the wall clock,
// so an unchanged tree reruns to byte-identical files.
import fs from "node:fs";
import { execFileSync } from "node:child_process";

// Every stamp line the six tools emit (compare-blind, score-all, curate, gates, figures, preflight).
export const STAMP_PATTERNS = [
  /^\s*"generated(_at)?": "[^"]*",?$/gm,
  /^# Pass F scores \([^)]*\) — .*$/gm,
  /^# Blind-arm comparison \(deterministic; generated [^)]*\)$/gm,
  /<!-- generated [^>]*?by tools\/figures\.mjs[^>]*?-->/g,
  /^# Gate-coverage matrix \(deterministic; generated [^)]*\)$/gm,
  /^# Competing models \(deterministic; generated [^;]*; arm: [^)]*\)$/gm,
  /^# akasynth run report — .*$/gm,
  /^# Run 4 report — .*\(generated [^)]*\)$/gm,
  /Generated \d{4}-\d{2}-\d{2} by tools\/figures\.mjs/g,
];

let cached;
/** ISO-8601 committer date of HEAD (e.g. 2026-09-28T05:02:03Z); "uncommitted" outside git. */
export function commitStamp(root) {
  if (cached === undefined) {
    try { cached = execFileSync("git", ["log", "-1", "--format=%cI"], { cwd: root, encoding: "utf8" }).trim() || "uncommitted"; }
    catch { cached = "uncommitted"; }
  }
  return cached;
}

export const normaliseForCompare = (s) => {
  let t = String(s).replace(/\r\n/g, "\n");
  for (const re of STAMP_PATTERNS) t = t.replace(re, "<stamp>");
  return t;
};

/** Write `content` to `file` unless the file already holds the same content modulo stamps and
 *  line endings. Returns true when it wrote. */
export function writeIfChanged(file, content) {
  if (fs.existsSync(file) && normaliseForCompare(fs.readFileSync(file, "utf8")) === normaliseForCompare(content)) return false;
  fs.writeFileSync(file, content);
  return true;
}
