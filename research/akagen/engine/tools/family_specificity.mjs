#!/usr/bin/env node
// family_specificity.mjs — handoff 2026-09-25 T3: how broadly the OE ensemble
// attaches each mechanism family across explananda, persistent explananda first.
// The 2026-09-21 night found "the same ~6 families recur across every
// descriptor"; a family claimed for every explanandum explains nothing in
// particular. This is a MODEL-CONSISTENCY ledger: breadth and specificity
// describe what the ensemble said, not what is true (AGENTS.md 5).
//
// Rules (stated here, applied mechanically):
//   explananda   the 17 ids in engine/ledger/explananda.json; control ids
//                (controls.json) and insult cells (phase B) never count
//   claimed(f)   explananda of the cells in families.json f.cells whose
//                frontier.json explanandum_id is one of the 17 (phases A, R, L)
//   asked(f)     explananda with ≥ 1 pooled claim (poolMechanismClaims over the
//                triage run dirs) in any run listed in f.runs — the questions
//                the ensemble was actually asked where f could have appeared
//   breadth(f)   |claimed| / |asked| (null when asked is empty)
//   controls(f)  Phase N control ids among f.cells (controls.json)
//   specific     breadth ≤ 0.25     generic   breadth ≥ 0.75
//   intermediate otherwise (listed, never promoted)
//   consultations  families.json n_consultations, shown beside breadth: a family
//                seen in one consultation is "specific" by construction, so
//                specific singletons are counted apart (AGENTS.md 5: singletons
//                stay visible, marked alone)
// Output rows are sorted by family id, never by breadth. Deterministic, offline,
// $0, no wall-clock timestamp.
//
//   node engine/tools/family_specificity.mjs           # write the .json and the generated .md
//   node engine/tools/family_specificity.mjs --check   # exit 1 if either is stale
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { poolMechanismClaims, FAMILIES_PATH } from "../lib/families.mjs";
import { stable, PERSISTENT_EXPLANANDA } from "./operationalize_tests.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const J = (p) => JSON.parse(fs.readFileSync(path.join(WING, p), "utf8"));
const OUT_JSON = "runs/FAMILY-SPECIFICITY-2026-09-25.json";
const OUT_MD = "runs/FAMILY-SPECIFICITY-2026-09-25.md";
export const SPECIFIC_MAX = 0.25, GENERIC_MIN = 0.75;
const BANNER = "Model-consistency ledger. Breadth and specificity describe what the OpenEvidence ensemble said, not what is true. Hypothesis wing; not evidence; not treatment guidance.";

export const band = (b) => (b == null ? null : b <= SPECIFIC_MAX ? "specific" : b >= GENERIC_MIN ? "generic" : "intermediate");

export function build() {
  const explananda = J("engine/ledger/explananda.json").explananda.map((e) => e.id);
  const E = new Set(explananda);
  const controls = new Set(J("engine/ledger/controls.json").controls.map((c) => c.id));
  const frontier = new Map(J("engine/ledger/frontier.json").cells.map((c) => [c.cell_id, c]));
  const expOf = (cell) => frontier.get(cell)?.explanandum_id ?? null;
  const triage = J("runs/TEST-TRIAGE-2026-09-23.json");
  const runDirs = JSON.parse(triage.inputs.claim_pool.replace(/^poolMechanismClaims over /, ""));
  const askedByRun = new Map();
  for (const c of poolMechanismClaims(runDirs)) {
    const e = expOf(c.cell_id);
    if (!E.has(e)) continue;
    if (!askedByRun.has(c.run)) askedByRun.set(c.run, new Set());
    askedByRun.get(c.run).add(e);
  }
  const fams = JSON.parse(fs.readFileSync(FAMILIES_PATH, "utf8")).families;
  const rows = [];
  for (const f of [...fams].sort((a, b) => a.id.localeCompare(b.id))) {
    const asked = new Set(f.runs.flatMap((r) => [...(askedByRun.get(r) || [])]));
    const claimed = new Set(f.cells.map(expOf).filter((e) => E.has(e) && asked.has(e)));
    const ctl = [...new Set(f.cells.map(expOf).filter((e) => controls.has(e)))].sort();
    const breadth = asked.size ? Math.round((claimed.size / asked.size) * 1e4) / 1e4 : null;
    rows.push({
      family: f.id, consultations: f.n_consultations, asked: asked.size, claimed: claimed.size, breadth, band: band(breadth),
      explananda_claimed: [...claimed].sort(), controls: ctl,
      persistent: Object.fromEntries(PERSISTENT_EXPLANANDA.map((p) => [p, claimed.has(p)])),
    });
  }
  const unaskedClaims = fams.reduce((n, f) => n + f.cells.map(expOf).filter((e) => E.has(e) && !f.runs.some((r) => askedByRun.get(r)?.has(e))).length, 0);
  const per_persistent = {};
  for (const p of PERSISTENT_EXPLANANDA) {
    const on = rows.filter((r) => r.persistent[p]);
    per_persistent[p] = {
      claimed: on.length,
      specific: on.filter((r) => r.band === "specific").map((r) => r.family),
      specific_singletons: on.filter((r) => r.band === "specific" && r.consultations === 1).length,
      generic: on.filter((r) => r.band === "generic").map((r) => r.family),
      intermediate: on.filter((r) => r.band === "intermediate").map((r) => r.family),
    };
  }
  const doc = {
    lane: "HYPOTHESIS WING — " + BANNER,
    generated_by: "node engine/tools/family_specificity.mjs",
    inputs: ["engine/ledger/families.json", "engine/ledger/explananda.json", "engine/ledger/frontier.json", "engine/ledger/controls.json", "poolMechanismClaims over " + JSON.stringify(runDirs)],
    rules: { specific: `breadth <= ${SPECIFIC_MAX}`, generic: `breadth >= ${GENERIC_MIN}`, breadth: "claimed / asked (tool header)" },
    counts: {
      families: rows.length, explananda: explananda.length,
      specific_singletons: rows.filter((r) => r.band === "specific" && r.consultations === 1).length,
    by_band: rows.reduce((m, r) => ((m[r.band ?? "none"] = (m[r.band ?? "none"] || 0) + 1), m), {}),
      families_under_any_control: rows.filter((r) => r.controls.length).length,
      claimed_cells_outside_asked_runs: unaskedClaims,
    },
    persistent_explananda: PERSISTENT_EXPLANANDA,
    per_persistent,
    families: rows,
  };
  const json = JSON.stringify(JSON.parse(stable(doc)), null, 1) + "\n";
  return { json, md: renderMd(doc) };
}

function renderMd(doc) {
  const P = doc.persistent_explananda;
  const L = [];
  L.push("# Family specificity — 2026-09-25");
  L.push("");
  L.push(`> **HYPOTHESIS.** ${BANNER}`);
  L.push("");
  L.push("Generated by `node engine/tools/family_specificity.mjs` from `" + OUT_JSON + "`; do not hand-edit (`--check` fails when stale).");
  L.push("Breadth = explananda claimed / explananda asked; specific ≤ 0.25, generic ≥ 0.75 (rules in the tool header). Rows sorted by family id.");
  L.push("");
  L.push("## Persistent explananda");
  L.push("");
  L.push("| explanandum | families claimed | specific (seen in one consultation / all specific) | generic | intermediate |");
  L.push("|---|---|---|---|---|");
  for (const p of P) {
    const x = doc.per_persistent[p];
    L.push(`| \`${p}\` | ${x.claimed} | ${x.specific.map((f) => "`" + f + "`").join("<br>") || "—"} (${x.specific_singletons}/${x.specific.length}) | ${x.generic.length} | ${x.intermediate.length} |`);
  }
  L.push("");
  L.push("## All families");
  L.push("");
  L.push(`| family | consultations | asked | claimed | breadth | band | controls | ${P.map((p) => "`" + p + "`").join(" | ")} |`);
  L.push(`|---|---|---|---|---|---|---|${P.map(() => "---").join("|")}|`);
  for (const r of doc.families) {
    L.push(`| \`${r.family}\` | ${r.consultations} | ${r.asked} | ${r.claimed} | ${r.breadth ?? "—"} | ${r.band ?? "—"} | ${r.controls.join(", ") || "—"} | ${P.map((p) => (r.persistent[p] ? "✓" : "")).join(" | ")} |`);
  }
  L.push("");
  return L.join("\n");
}

function main() {
  const { json, md } = build();
  const files = [[OUT_JSON, json], [OUT_MD, md]];
  if (process.argv.includes("--check")) {
    const stale = files.filter(([p, s]) => !fs.existsSync(path.join(WING, p)) || fs.readFileSync(path.join(WING, p), "utf8").replace(/\r\n/g, "\n") !== s).map(([p]) => p);
    console.log(stale.length ? "STALE: " + stale.join(", ") : "up to date");
    process.exit(stale.length ? 1 : 0);
  }
  for (const [p, s] of files) fs.writeFileSync(path.join(WING, p), s);
  const d = JSON.parse(json);
  console.log(JSON.stringify(d.counts));
  for (const p of d.persistent_explananda) console.log(p, JSON.stringify({ claimed: d.per_persistent[p].claimed, specific: d.per_persistent[p].specific, generic: d.per_persistent[p].generic.length, intermediate: d.per_persistent[p].intermediate.length }));
  console.log("wrote", OUT_JSON, "and", OUT_MD);
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
