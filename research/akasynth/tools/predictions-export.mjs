#!/usr/bin/env node
// predictions-export.mjs — akasynth's predictions and experiments as program data
// (T3 of runs/HANDOFF-2026-09-25.md; schema prediction/v1, Appendix A.5 of that brief).
//   node tools/predictions-export.mjs          write registry/predictions.jsonl
//   node tools/predictions-export.mjs --check  exit 1 if the file is stale, mis-shaped, has a
//                                              duplicate id, or a statement is not verbatim
// Sources: runs/predictions.json (51 ledger predictions: 16 survivors x 3 + the anchor's 3;
// 12 conflicts X1-X12) and registry/experiments/post-withdrawal-persistence-battery.json.
// Ids are permanent: PRED-akasynth-00001..00051 ledger (survivor order, then anchor),
// 00052..00063 conflicts X1..X12, 00064 the persistence battery. Append new ids; never renumber.
//
// Named rules (classification_basis = "rule:<answerable_by rule>+PS-v1"):
//   PS-v1  phenotype_scope from the statement text, every rule that fires, in the order
//          acute, tardive, withdrawal, chronic, persistent; none fires -> ["unspecified"]
//            acute       /\bacute\b/i
//            tardive     /tardive/i
//            withdrawal  /withdraw|dechallenge|discontinu|\btaper|-off\b|\boff\b[- ]?(drug|all)/i
//            chronic     /chronic|long-term/i
//            persistent  /persist|≥ ?1[- ]year|one year post|years? post-withdrawal/i
//   AB-LIT-COHORT         /\bcohort\b|pooled|person-time|meta-analy/i -> literature
//   AB-EXPERIMENT-DEFAULT any other ledger prediction -> experiment
//   AB-CONFLICT           a conflict row (a manipulation) -> experiment
//   AB-REGISTRY           a registry/experiments record -> experiment
// No prediction is classified corpus by these rules, so corpus_query is always null.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "registry", "predictions.jsonl");
const LEDGER = "runs/predictions.json";
const BATTERY = "registry/experiments/post-withdrawal-persistence-battery.json";
const LIT = "runs/PERSISTENCE-BATTERY-LITERATURE-2026-09-25.json";
const KEYS = ["about", "answerable_by", "classification_basis", "corpus_query", "id", "not_operationalizable_reason",
  "phenotype_scope", "prior_tests", "schema", "source_ref", "source_sha", "statement", "status", "wing"];
const FORBIDDEN = new Set(["name", "user", "username", "author", "author_name", "authorname", "profile", "avatar", "display_name", "permalink", "user_hash"]);
const SCOPES = ["acute", "tardive", "withdrawal", "chronic", "persistent"];
const PS = {
  acute: /\bacute\b/i, tardive: /tardive/i,
  withdrawal: /withdraw|dechallenge|discontinu|\btaper|-off\b|\boff\b[- ]?(drug|all)/i,
  chronic: /chronic|long-term/i, persistent: /persist|≥ ?1[- ]year|one year post|years? post-withdrawal/i,
};
const phenotypeScope = (t) => { const s = SCOPES.filter((k) => PS[k].test(t)); return s.length ? s : ["unspecified"]; };
const AB_LIT = /\bcohort\b|pooled|person-time|meta-analy/i;

const read = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, p), "utf8"));
const shaOf = (p) => execFileSync("git", ["log", "-1", "--format=%h", "--", p], { cwd: ROOT, encoding: "utf8" }).trim() || "uncommitted";
export const composeLedger = (p) => `${p.statement}${p.falsifier ? ` Falsifier${p.falsifier_connector ?? ":"} ${p.falsifier}` : ""}`;
export const composeConflict = (c) => `${c.manipulation}; side A predicts: ${c.side_a.predicts}; side B predicts: ${c.side_b.predicts}`;

// Deterministic JSON with sorted keys at every level.
const sortKeys = (v) => Array.isArray(v) ? v.map(sortKeys) : v && typeof v === "object"
  ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])])) : v;

export function build() {
  const d = read(LEDGER), ledgerSha = shaOf(LEDGER);
  const rows = [];
  const base = (n, source_ref, source_sha, statement, about, ab, abRule, prior_tests = []) => ({
    schema: "prediction/v1", id: `PRED-akasynth-${String(n).padStart(5, "0")}`, wing: "akasynth",
    source_ref, source_sha, statement, about, phenotype_scope: phenotypeScope(statement),
    answerable_by: ab, classification_basis: `rule:${abRule}+PS-v1`, corpus_query: null,
    not_operationalizable_reason: null, prior_tests, status: "registered" });
  let n = 0;
  d.survivors.forEach((s, i) => s.predictions.forEach((p, j) => {
    const st = composeLedger(p), lit = AB_LIT.test(st);
    rows.push(base(++n, `${LEDGER}#survivors[${i}].predictions[${j}]`, ledgerSha, st, [s.slug],
      lit ? "literature" : "experiment", lit ? "AB-LIT-COHORT" : "AB-EXPERIMENT-DEFAULT"));
  }));
  d.anchor.predictions.forEach((p, j) => {
    const st = composeLedger(p), lit = AB_LIT.test(st);
    rows.push(base(++n, `${LEDGER}#anchor.predictions[${j}]`, ledgerSha, st, [d.anchor.slug],
      lit ? "literature" : "experiment", lit ? "AB-LIT-COHORT" : "AB-EXPERIMENT-DEFAULT"));
  });
  d.conflicts.forEach((c, k) => {
    rows.push(base(++n, `${LEDGER}#conflicts[${k}]`, ledgerSha, composeConflict(c),
      [...new Set([...c.side_a.models, ...c.side_b.models])], "experiment", "AB-CONFLICT",
      [{ kind: "literature", verdict: c.literature_verdict, ref: `runs/CONFLICT-LITERATURE-CHECK-2026-09-23.json#${c.id}` }]));
  });
  const b = read(BATTERY), lit = read(LIT);
  rows.push(base(++n, `${BATTERY}#one_line`, shaOf(BATTERY), b.one_line, b.targets, "experiment", "AB-REGISTRY",
    lit.arms.map((a, i) => ({ kind: "literature", verdict: a.verdict, ref: `${LIT}#arms[${i}]` }))));
  return rows.map((r) => JSON.stringify(sortKeys(r))).join("\n") + "\n";
}

function check(text) {
  const problems = [];
  const lines = text.trimEnd().split("\n").map((l) => JSON.parse(l));
  const d = read(LEDGER), md = fs.readFileSync(path.join(ROOT, "runs", "PREDICTIONS.md"), "utf8").replace(/\s+/g, " ");
  const ids = new Set();
  const walk = (o, p) => { if (o && typeof o === "object") for (const [k, v] of Object.entries(o)) { if (FORBIDDEN.has(k)) problems.push(`${p}: forbidden key ${k}`); walk(v, `${p}.${k}`); } };
  for (const r of lines) {
    if (JSON.stringify(Object.keys(r).sort()) !== JSON.stringify(KEYS)) problems.push(`${r.id}: key set differs from prediction/v1`);
    if (ids.has(r.id)) problems.push(`${r.id}: duplicate id`); ids.add(r.id);
    if (!/^PRED-akasynth-\d{5}$/.test(r.id) || r.schema !== "prediction/v1" || r.wing !== "akasynth" || r.status !== "registered") problems.push(`${r.id}: header fields`);
    if (!r.phenotype_scope.length || r.phenotype_scope.some((s) => ![...SCOPES, "unspecified"].includes(s))) problems.push(`${r.id}: phenotype_scope`);
    if (!["corpus", "literature", "experiment", "unclassified"].includes(r.answerable_by)) problems.push(`${r.id}: answerable_by`);
    if (!/^rule:/.test(r.classification_basis)) problems.push(`${r.id}: classification_basis`);
    walk(r, r.id);
    // verbatim: re-derive the statement from the cited source object
    const m = r.source_ref.match(/^runs\/predictions\.json#(?:survivors\[(\d+)\]\.predictions\[(\d+)\]|anchor\.predictions\[(\d+)\]|conflicts\[(\d+)\])$/);
    if (m) {
      if (m[4] !== undefined) {
        const c = d.conflicts[+m[4]];
        if (r.statement !== composeConflict(c)) problems.push(`${r.id}: conflict statement not verbatim`);
        if (!md.includes(`| ${c.manipulation} |`)) problems.push(`${r.id}: manipulation not in PREDICTIONS.md`);
      } else {
        const p = m[3] !== undefined ? d.anchor.predictions[+m[3]] : d.survivors[+m[1]].predictions[+m[2]];
        if (r.statement !== composeLedger(p)) problems.push(`${r.id}: statement not verbatim`);
        if (!md.includes(r.statement.replace(/\s+/g, " "))) problems.push(`${r.id}: statement not a substring of runs/PREDICTIONS.md`);
      }
    } else if (r.source_ref === `${BATTERY}#one_line`) {
      if (r.statement !== read(BATTERY).one_line) problems.push(`${r.id}: battery statement not verbatim`);
    } else problems.push(`${r.id}: unknown source_ref ${r.source_ref}`);
  }
  const want = d.survivors.reduce((a, s) => a + s.predictions.length, 0) + d.anchor.predictions.length + d.conflicts.length + 1;
  if (lines.length !== want) problems.push(`line count ${lines.length} != ${want}`);
  return { problems, n: lines.length };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const text = build();
  if (process.argv.includes("--check")) {
    const cur = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : "";
    const { problems, n } = check(cur || text);
    if (cur !== text) problems.push("registry/predictions.jsonl is stale (run: node tools/predictions-export.mjs)");
    if (problems.length) { console.error(problems.join("\n")); console.error(`PREDICTIONS-EXPORT: FAIL (${problems.length})`); process.exit(1); }
    console.log(`PREDICTIONS-EXPORT: OK (${n} predictions, verbatim, unique ids, prediction/v1 shape)`);
  } else {
    fs.mkdirSync(path.dirname(OUT), { recursive: true });
    fs.writeFileSync(OUT, text);
    console.log(`wrote registry/predictions.jsonl (${text.trimEnd().split("\n").length} lines)`);
  }
}
