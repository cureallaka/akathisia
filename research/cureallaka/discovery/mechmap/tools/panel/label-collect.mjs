// label-collect.mjs -- registry/newdrugs-label-v1.jsonl from the label-incidence panel (registry/newdrugs-label-a1.json).
// Generated, never typed. For every new drug whose abstract-based verdict is in applies_to_verdicts: label_verdict =
// ELEVATED (label item CLEARED, class HIGHER), NOT_ELEVATED (CLEARED, class NOT_HIGHER), else UNRESOLVED with a reason;
// verdict_after_label = label_verdict when resolved, else the abstract verdict. registry/newdrugs-v1.jsonl is not changed.
//   node discovery/mechmap/tools/panel/label-collect.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { REGISTRY, ITEMS_DIR, RUNS, readJSON, readJSONL } from "./lib.mjs";

const CHECK = process.argv.includes("--check");
const amend = readJSON(path.join(REGISTRY, "newdrugs-label-a1.json"));
const nd = readJSONL(path.join(REGISTRY, "newdrugs-v1.jsonl"));
const retr = readJSON(path.join(RUNS, "label-incidence", "retrieval.json")).drugs;
const items = readJSONL(path.join(ITEMS_DIR, "label-incidence.jsonl"));
const vf = path.join(RUNS, "label-incidence", "verdicts.jsonl");
const rows = new Map((fs.existsSync(vf) ? readJSONL(vf) : []).map((r) => [r.item_id, r]));
const lines = [];
for (const d of nd.filter((x) => amend.applies_to_verdicts.includes(x.verdict)).sort((a, b) => (a.chembl < b.chembl ? -1 : 1))) {
  const r = retr[d.chembl];
  if (!r) throw new Error(`no retrieval record for ${d.chembl}`);
  const it = items.find((i) => i.group === d.chembl);
  const v = it ? rows.get(it.item_id) : null;
  if (it && !v) throw new Error(`label item ${it.item_id} has no verdict row`);
  let label_verdict = "UNRESOLVED", reason;
  if (!r.us_label) reason = "NO_US_LABEL";
  else if (!it) reason = "NO_ADVERSE_REACTIONS_SECTION";
  else if (v.final_state !== "CLEARED") reason = `NOT_CLEARED_${v.final_state}`;
  else if (v.class === "HIGHER") { label_verdict = "ELEVATED"; reason = "LABEL_HIGHER"; }
  else if (v.class === "NOT_HIGHER") { label_verdict = "NOT_ELEVATED"; reason = "LABEL_NOT_HIGHER"; }
  else reason = `LABEL_${v.class}`;
  lines.push({ chembl: d.chembl, label: d.label, new_for: d.new_for, abstract_verdict: d.verdict, us_label: !!r.us_label,
    set_id: r.set_id ?? null, effective_time: r.effective_time ?? null, label_panel_state: v?.final_state ?? null, label_class: v?.class ?? null,
    quote_sha256: v?.quote_sha256 ?? null, label_verdict, reason,
    verdict_after_label: label_verdict === "UNRESOLVED" ? d.verdict : label_verdict });
}
const sortKeys = (o) => Object.fromEntries(Object.keys(o).sort().map((k) => [k, o[k]]));
const text = lines.map((l) => JSON.stringify(sortKeys(l))).join("\n") + (lines.length ? "\n" : "");
const out = path.join(REGISTRY, "newdrugs-label-v1.jsonl");
if (CHECK) {
  const ok = fs.existsSync(out) && fs.readFileSync(out, "utf8").replace(/\r\n/g, "\n") === text;
  console.log(ok ? "check OK" : "check FAILED: newdrugs-label-v1.jsonl is stale"); process.exit(ok ? 0 : 1);
}
fs.writeFileSync(out, text);
const tally = (f) => lines.reduce((o, l) => ((o[f(l)] = (o[f(l)] ?? 0) + 1), o), {});
console.log(JSON.stringify({ drugs: lines.length, label_verdicts: tally((l) => l.label_verdict), reasons: tally((l) => l.reason), after_label: tally((l) => l.verdict_after_label) }));
