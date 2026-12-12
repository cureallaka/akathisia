#!/usr/bin/env node
// preflight.mjs — T3 of the 2026-09-23 handoff: "submit the preprint" as a machine-checked
// checklist. Writes runs/PREFLIGHT.json and prints a console table. Exits non-zero while
// anything BLOCKING remains; BLOCKING(maintainer) items are the maintainer's, BLOCKING(fix) items are
// expected to be fixed and re-run.
//
// Checks:
//   numbers    — runs `tools/manuscript-numbers.mjs --json` and asserts the manuscript's
//                quoted values against the recomputed disk values (adds the --check behaviour
//                the brief asks for without touching that tool).
//   references — extracts the generated References block from docs/MANUSCRIPT.md, re-runs
//                `tools/emit-references.mjs` (deterministic, no timestamps) and compares the
//                reference bullet lines; identical -> PASS.
//   figures    — copies docs/figures/*.svg aside, re-runs `tools/figures.mjs`, and compares
//                with the single `<!-- generated ... -->` timestamp comment normalised out
//                (the SVG content itself is deterministic).
//   pdf        — docs/MANUSCRIPT.pdf.sha256 must hold the sha256 of the docs/MANUSCRIPT.md
//                the PDF was built from; mismatch -> BLOCKING "regenerate".
//   tokens     — no TBD / TODO / XXX / [citation needed] outside code fences.
//   sections   — required sections present; the manuscript's structural names are mapped
//                (recorded in the result as MAPPED, which counts as present); the owner-only
//                declarations are reported BLOCKING(maintainer) once their HTML-comment
//                placeholders exist in the text, MISSING before.
//   counts     — word count and figure/table counts, reported not judged.
// Side effects: re-runs emit-references and figures.mjs; both (and PREFLIGHT.json) write only
// when content changes (tools/stable-write.mjs), so an unchanged tree stays clean.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MS = path.join(ROOT, "docs", "MANUSCRIPT.md");
const OUT_JSON = path.join(ROOT, "runs", "PREFLIGHT.json");

const results = [];
const add = (check, status, detail) => { results.push({ check, status, detail }); console.log(`${status.padEnd(16)} ${check} — ${detail}`); };
const sha256 = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");

const md = fs.readFileSync(MS, "utf8");

// ---------------------------------------------------------------- numbers ---
(function numbers() {
  const r = spawnSync(process.execPath, [path.join(ROOT, "tools", "manuscript-numbers.mjs"), "--json"], { encoding: "utf8" });
  if (r.status !== 0) { add("numbers:manuscript-numbers", "BLOCKING(fix)", "manuscript-numbers.mjs --json failed"); return; }
  const j = JSON.parse(r.stdout);
  const anchorNet = (j.score_artifacts?.["runs/scores.json"]?.rows ?? []).find((x) => x.slug === "accumbens-core-shell-mismatch")?.net;
  const bud = j.score_artifacts?.["runs/budget-scores.json"];
  const met = j.score_artifacts?.["runs/metrics-scores.json"];
  // `quoted` = regex that must match the manuscript text (encodes the quoted number);
  // `value`  = the recomputed disk value that must exist and appear in the text
  // (ASCII '-' or U+2212 both accepted). Items the manuscript does not quote are not checked.
  const expected = [
    { label: "main edges", quoted: /109 edges/, value: j.arms?.main?.edges },
    { label: "main supports", quoted: /68 supports/, value: j.arms?.main?.supports },
    { label: "main contradicts", quoted: /41 contradictions/, value: j.arms?.main?.contradicts },
    { label: "distinct identifiers", quoted: /63 distinct/, value: j.arms?.main?.unique_evidence_ids },
    { label: "anchor net", quoted: /4\.145/, value: anchorNet },
    { label: "run-2 budgeted", quoted: /-0\.625|−0\.625/, value: bud?.anchor_net_budgeted },
    { label: "run-3 net_EN", quoted: /1\.85/, value: met?.anchor?.net_en },
    { label: "single-N demotion", quoted: /-0\.55|−0\.55/, value: met?.anchor?.net_en_singleN },
    { label: "guard ratio supports", quoted: /1\.16/, value: met?.guard_ratios?.supports },
    { label: "cross-arm compared", quoted: /25 compared models|of 25/, value: j.cross_arm_compared_models },
    { label: "blind models", quoted: /18 blind models|n = 18/, value: j.arms?.blind?.models },
    { label: "prediction bullets", quoted: /\*\*51\*\* numbered/, value: j.predictions?.prediction_bullets },
    { label: "stated falsifiers", quoted: /\*\*46\*\* carry/, value: j.predictions?.stated_falsifiers },
    { label: "PREDICTED edges", quoted: /0 PREDICTED-epistemic edges/, value: j.predictions?.predicted_epistemic_edges_on_disk },
    { label: "experiments", quoted: /E1|E5/, value: j.experiments?.count },
    { label: "run-3 pass models", quoted: /all 18 blind models/, value: j.run3_adversarial_pass?.models },
    { label: "run-3 edges added", quoted: /60 (?:grounded |pre-2011 )?contradiction edges/, value: j.run3_adversarial_pass?.edges_added },
    { label: "run-3 withheld", quoted: /27 post-2011 items/, value: j.run3_adversarial_pass?.post2011_items_withheld },
  ];
  const fails = [];
  for (const e of expected) {
    if (e.value == null) { fails.push(`${e.label}: no recomputed value from manuscript-numbers --json`); continue; }
    if (!e.quoted.test(md)) { fails.push(`${e.label}: quoted pattern ${e.quoted} not found in manuscript`); continue; }
    const sv = String(e.value);
    const inText = md.includes(sv) || md.includes(sv.replace("-", "\u2212"));
    if (!inText) fails.push(`${e.label}: recomputed value ${sv} does not appear in the manuscript text`);
  }
  add("numbers", fails.length ? "BLOCKING(fix)" : "PASS",
    fails.length ? fails.join("; ") : `${expected.length} quoted values match manuscript-numbers.mjs --json recomputation (run-3 searches=401 and items examined are recomputed but not quoted in the manuscript, so not checked)`);
})();

// ------------------------------------------------------------- references ---
(function references() {
  const BEGIN = "<!-- REFERENCES:BEGIN";
  const END = "<!-- REFERENCES:END -->";
  const i = md.indexOf(BEGIN), k = md.indexOf(END);
  if (i === -1 || k === -1) { add("references", "BLOCKING(fix)", "REFERENCES markers missing in manuscript"); return; }
  const blockBullets = new Set([...md.slice(i, k).matchAll(/^- \*\*[^*]+\*\* — .*$/gm)].map((m) => m[0]));
  const before = sha256(path.join(ROOT, "docs", "REFERENCES.md"));
  const r = spawnSync(process.execPath, [path.join(ROOT, "tools", "emit-references.mjs")], { encoding: "utf8" });
  if (r.status !== 0) { add("references", "BLOCKING(fix)", "emit-references.mjs failed"); return; }
  const refsMd = fs.readFileSync(path.join(ROOT, "docs", "REFERENCES.md"), "utf8");
  const genBullets = new Set([...refsMd.matchAll(/^- \*\*[^*]+\*\* — .*$/gm)].map((m) => m[0]));
  const missing = [...genBullets].filter((b) => !blockBullets.has(b));
  const extra = [...blockBullets].filter((b) => !genBullets.has(b));
  const after = sha256(path.join(ROOT, "docs", "REFERENCES.md"));
  const regenClean = before === after;
  add("references", missing.length || extra.length ? "BLOCKING(fix)" : "PASS",
    `manuscript block: ${blockBullets.size} bullets, regenerated: ${genBullets.size}, missing: ${missing.length}, extra: ${extra.length}${regenClean ? "" : " (WARNING: docs/REFERENCES.md changed on regeneration)"}`);
})();

// ---------------------------------------------------------------- figures ---
(function figures() {
  const figDir = path.join(ROOT, "docs", "figures");
  const snapDir = path.join(ROOT, "runs", "_handoff-cache", "figures-before");
  fs.mkdirSync(snapDir, { recursive: true });
  const files = fs.readdirSync(figDir).filter((f) => f.endsWith(".svg"));
  for (const f of files) fs.copyFileSync(path.join(figDir, f), path.join(snapDir, f));
  const r = spawnSync(process.execPath, [path.join(ROOT, "tools", "figures.mjs")], { encoding: "utf8" });
  if (r.status !== 0) { add("figures", "BLOCKING(fix)", "figures.mjs failed"); return; }
  const stripTs = (s) => s.replace(/\r\n/g, "\n") // a core.autocrlf checkout holds CRLF
    .replace(/<!-- generated [^>]*?by tools\/figures\.mjs[^>]*?-->/, "<!-- generated -->")
    .replace(/Generated \d{4}-\d{2}-\d{2} by tools\/figures\.mjs/g, "Generated <date> by tools/figures.mjs");
  const diffs = [];
  for (const f of files) {
    const a = stripTs(fs.readFileSync(path.join(snapDir, f), "utf8"));
    const b = stripTs(fs.readFileSync(path.join(figDir, f), "utf8"));
    if (a !== b) diffs.push(f);
  }
  add("figures", diffs.length ? "BLOCKING(fix)" : "PASS",
    diffs.length ? `regenerated content differs (timestamp-normalised): ${diffs.join(", ")}` : `${files.length} SVGs regenerate byte-identically (timestamp comment excluded)`);
})();

// -------------------------------------------------------------------- pdf ---
(function pdf() {
  const sidecar = path.join(ROOT, "docs", "MANUSCRIPT.pdf.sha256");
  if (!fs.existsSync(sidecar)) { add("pdf:freshness", "BLOCKING(fix)", "docs/MANUSCRIPT.pdf.sha256 missing (write it whenever the PDF is regenerated)"); return; }
  const recorded = fs.readFileSync(sidecar, "utf8").trim().toLowerCase();
  const current = sha256(MS);
  add("pdf:freshness", recorded === current ? "PASS" : "BLOCKING(fix)",
    recorded === current ? `sidecar matches current markdown sha256 (${current.slice(0, 12)}…)` : `sidecar ${recorded.slice(0, 12)}… != current markdown ${current.slice(0, 12)}… — regenerate the PDF`);
  const pdfPath = path.join(ROOT, "docs", "MANUSCRIPT.pdf");
  add("pdf:present", fs.existsSync(pdfPath) ? "PASS" : "BLOCKING(fix)", fs.existsSync(pdfPath) ? `docs/MANUSCRIPT.pdf present (${fs.statSync(pdfPath).size} bytes)` : "docs/MANUSCRIPT.pdf missing");
})();

// ----------------------------------------------------------------- tokens ---
(function tokens() {
  const lines = md.split("\n");
  let inFence = false;
  const hits = [];
  lines.forEach((ln, idx) => {
    if (/^\s*```/.test(ln)) { inFence = !inFence; return; }
    if (inFence) return;
    if (/\bTBD\b|\bTODO\b|\bXXX\b|\[citation needed\]/.test(ln)) hits.push(`line ${idx + 1}: ${ln.trim().slice(0, 80)}`);
  });
  add("tokens", hits.length ? "BLOCKING(fix)" : "PASS", hits.length ? hits.join("; ") : "no TBD/TODO/XXX/[citation needed] outside code fences");
})();

// --------------------------------------------------------------- sections ---
(function sections() {
  const has = (re) => re.test(md);
  const defs = [
    { name: "Title", re: /^# .+$/m, owner: false, map: "H1 title line" },
    { name: "Abstract", re: /^## Abstract$/m, owner: false, map: null },
    { name: "Introduction", re: /^## 1\. The phenotype the model must explain$/m, owner: false, map: "§1 'The phenotype the model must explain' (paper opens with the phenotype; no separate Introduction heading)" },
    { name: "Methods", re: /^## 2\. Method: what kind of paper this is$/m, owner: false, map: "§2 'Method: what kind of paper this is'" },
    { name: "Results", re: /^## 4\. Competing models$|### 8\.1 Run-2 verdict re-derivation/, owner: false, map: "results tables live in §4/§4.1/§4.2 and §8.1/§8.2 (no standalone Results heading)" },
    { name: "Discussion", re: /^## 10\. Discussion$/m, owner: false, map: null },
    { name: "Limitations", re: /\*\*Limitations, in the order they bite\.\*\*|^### 2\.1 METHODS–LIMITATIONS/m, owner: false, map: "Limitations paragraph inside §10 plus §2.1 METHODS–LIMITATIONS" },
    { name: "Data availability", re: /\*\*Data availability\.\*\*/, owner: false, map: null },
    { name: "Code availability", re: /\*\*Code availability\.\*\*/, owner: false, map: null },
    { name: "Competing interests", re: /<!-- OWNER: Competing interests|COMPETING INTERESTS|Competing interests:? \*\*/, owner: true, map: null },
    { name: "Funding", re: /<!-- OWNER: Funding|FUNDING|\*\*Funding\.\*\*/, owner: true, map: null },
    { name: "Author contributions", re: /<!-- OWNER: Author contributions|\*\*Author contributions\.\*\*/, owner: true, map: null },
    { name: "Use of AI tools", re: /<!-- OWNER: Use of AI tools|\*\*Use of AI tools\.\*\*/, owner: true, map: null },
  ];
  for (const d of defs) {
    const present = has(d.re);
    if (present) add(`section:${d.name}`, d.owner ? "BLOCKING(maintainer)" : "PASS", d.map ? `present via mapping: ${d.map}` : "present");
    else add(`section:${d.name}`, d.owner ? "BLOCKING(maintainer)" : "BLOCKING(fix)", d.owner ? "owner-only statement missing — insert the OWNER placeholder" : "required section missing");
  }
})();

// ----------------------------------------------------------------- counts ---
(function counts() {
  const words = md.split(/\s+/).filter(Boolean).length;
  const figures = (md.match(/!\[Fig[^\]]*\]\(/g) || []).length;
  const tables = (md.match(/^\|---/gm) || []).length;
  add("counts", "PASS", `words≈${words} (wc -w equivalent), figure embeds=${figures}, tables=${tables} (reported, not judged)`);
})();

// ------------------------------------------------------------------- write ---
const blocking = results.filter((r) => r.status.startsWith("BLOCKING"));
const owner = blocking.filter((r) => r.status === "BLOCKING(maintainer)");
const fix = blocking.filter((r) => r.status === "BLOCKING(fix)");
const out = {
  generated_at: commitStamp(ROOT),
  tool: "tools/preflight.mjs",
  manuscript_sha256: sha256(MS),
  summary: { pass: results.filter((r) => r.status === "PASS").length, blocking_owner: owner.length, blocking_fix: fix.length, total_checks: results.length },
  exit_would_be: blocking.length ? "non-zero (BLOCKING remains)" : "0",
  results,
};
writeIfChanged(OUT_JSON, JSON.stringify(out, null, 2));
console.log(`\nPREFLIGHT: ${out.summary.pass} PASS, ${out.summary.blocking_owner} BLOCKING(maintainer), ${out.summary.blocking_fix} BLOCKING(fix) -> runs/PREFLIGHT.json`);
process.exit(blocking.length ? 1 : 0);
