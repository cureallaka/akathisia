// make-prompts.mjs -- G0 v3 T1 s2 (discovery/schema/HANDOFF-2026-10-04.md): writes the two panel prompts
// verbatim from the brief's Appendix A and Appendix B code blocks, read from the brief as committed at
// 8b140e5 (git show), so no prompt byte is typed by hand.
//   V3/panel-tf-judge-v1.txt    = Appendix A
//   V3/panel-tf-arbiter-v1.txt  = Appendix A, then Appendix B
// Each file is the block's lines joined by "\n", plus a final "\n". --check: exit 1 if either file differs.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ROOT, sha256 } from "./lib.mjs";
import { JUDGE_PROMPT, ARBITER_PROMPT } from "./v2lib.mjs";

export const BRIEF_COMMIT = "8b140e5";
export const BRIEF_PATH = "discovery/schema/HANDOFF-2026-10-04.md";

// The first ``` block after the heading line that starts with `heading`.
export function blockAfter(md, heading) {
  const lines = md.replace(/\r\n/g, "\n").split("\n");
  const h = lines.findIndex((l) => l.startsWith(heading));
  if (h < 0) throw new Error(`heading not found: ${heading}`);
  const open = lines.findIndex((l, i) => i > h && l.trim() === "```");
  const close = lines.findIndex((l, i) => i > open && l.trim() === "```");
  if (open < 0 || close < 0) throw new Error(`no code block after: ${heading}`);
  return lines.slice(open + 1, close);
}

export function buildPrompts(md) {
  const a = blockAfter(md, "## Appendix A");
  const b = blockAfter(md, "## Appendix B");
  return { judge: a.join("\n") + "\n", arbiter: a.concat(b).join("\n") + "\n" };
}

function main() {
  const md = execFileSync("git", ["-C", ROOT, "show", `${BRIEF_COMMIT}:${BRIEF_PATH}`], { encoding: "utf8" });
  const { judge, arbiter } = buildPrompts(md);
  const files = [[JUDGE_PROMPT, judge], [ARBITER_PROMPT, arbiter]];
  if (process.argv.includes("--check")) {
    const bad = files.filter(([f, s]) => !fs.existsSync(f) || fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n") !== s);
    console.log(bad.length ? `check FAILED: ${bad.map(([f]) => path.basename(f)).join(", ")}` : "check OK");
    process.exit(bad.length ? 1 : 0);
  }
  for (const [f, s] of files) fs.writeFileSync(f, s);
  console.log(JSON.stringify(Object.fromEntries(files.map(([f, s]) => [path.basename(f), { lines: s.split("\n").length - 1, sha256: sha256(s) }]))));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("make-prompts.mjs")) main();
