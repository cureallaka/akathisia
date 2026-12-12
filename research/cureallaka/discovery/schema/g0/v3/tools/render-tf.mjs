// render-tf.mjs -- writes the generated block of G0/v3/REPORT.md between <!-- METRICS:BEGIN --> and
// <!-- METRICS:END --> from G0/v3/metrics.json (discovery/schema/HANDOFF-2026-10-04.md T5 s2). Prose
// outside the markers is hand-written; every number inside is generated. Pattern: g0/tools/render-v2.mjs.
// --check exits 1 when the block is stale.
//
// usage: node render-tf.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { V3, TF_STATES } from "./v2lib.mjs";

export function renderBlock(m) {
  const pct = (x) => (x == null ? "n/a" : (Math.round(x * 1000) / 10).toFixed(1) + "%");
  const yn = (b) => (b ? "pass" : "FAIL");
  const kv = (o) => Object.entries(o ?? {}).sort().map(([k, v]) => `${k} ${v}`).join(", ") || "none";
  const k3 = (x) => (x == null ? "n/a" : x.toFixed(3));
  const states = (o) => [...TF_STATES, "MISSING"].map((s) => o?.[s] ?? 0);
  const L = [];
  L.push(`**Verdict: ${m.verdict}**${m.failing_metrics.length ? " (failing: " + m.failing_metrics.join(", ") + ")" : ""} · registration ${m.registration} · tools commit ${m.producing_commit} · first-pass items ${m.items_first}/${m.items_first_expected}, repeat ${m.items_repeat}/${m.items_repeat_expected}`);
  L.push("");
  L.push("| Id | Metric | Value | Result |");
  L.push("|---|---|---|---|");
  L.push(`| TF1 | Sensitivity: TF_CLEARED among scored POS | ${m.TF1.k}/${m.TF1.n} = ${pct(m.TF1.value)} (all ${m.TF1.all_items.n}: ${m.TF1.all_items.k}/${m.TF1.all_items.n}) | ${yn(m.TF1.pass)} (≥ ${pct(m.TF1.threshold)}) |`);
  L.push(`| TF2 | Specificity: not TF_CLEARED among scored NEG | ${m.TF2.k}/${m.TF2.n} = ${pct(m.TF2.value)} (all ${m.TF2.all_items.n}: ${m.TF2.all_items.k}/${m.TF2.all_items.n}) | ${yn(m.TF2.pass)} (≥ ${pct(m.TF2.threshold)}) |`);
  L.push(`| TF3 | Catch per corruption type (scored) | ${Object.entries(m.TF3.by_type).sort().map(([t, v]) => `${t} ${v.k}/${v.n}`).join("; ")} | reported; below two thirds: ${m.TF3.below.length ? m.TF3.below.join(", ") : "none"} |`);
  L.push(`| TF4 | Repeat κ on the verdict, ${m.TF4.items} POS+NEG items | J1 ${k3(m.TF4.j1.kappa)} (n ${m.TF4.j1.n}); J2 ${k3(m.TF4.j2.kappa)} (n ${m.TF4.j2.n}; abstained on ${m.TF4.j2_abstained_items} items) | J1 ${yn(m.TF4.pass)} (≥ ${m.TF4.threshold_j1}); J2 reported |`);
  L.push(`| TF5 | Abstentions (filtered), first pass / repeat | ${["j1", "j2", "arbiter"].map((s) => `${s} ${m.TF5.abstentions.first[s]} / ${m.TF5.abstentions.repeat[s]}`).join("; ")} | reported |`);
  L.push(`| TF6 | v3 panel spend | $${m.TF6.spend_usd} of $${m.TF6.cap_usd} | ${yn(m.TF6.pass)} |`);
  L.push(`| TF7 | KNOWN items not TF_CLEARED | ${m.TF7.not_cleared}/${m.TF7.n} | reported |`);
  L.push(`| TF8 | Staged edges TF_CLEARED: all / wing 7 / persistence | ${m.TF8.all.states.TF_CLEARED ?? 0}/${m.TF8.all.edges} / ${m.TF8.wing7.states.TF_CLEARED ?? 0}/${m.TF8.wing7.edges} / ${m.TF8.persistence.states.TF_CLEARED ?? 0}/${m.TF8.persistence.edges} | reported |`);
  L.push("");
  L.push(`| Final state | ${[...TF_STATES, "MISSING"].join(" | ")} |`);
  L.push(`|---|${[...TF_STATES, "MISSING"].map(() => "---").join("|")}|`);
  for (const [k, label] of [["POS", "POS (24)"], ["NEG", "NEG (24)"], ["KNOWN", "KNOWN (7)"], ["STAGED_ALL", "All staged edges"]])
    L.push(`| ${label} | ${states(m.states_by_set[k]).join(" | ")} |`);
  for (const [k, label] of [["wing7", "Wing 7"], ["persistence", "Persistence"]])
    L.push(`| ${label} (${m.TF8[k].edges}) | ${states(m.TF8[k].states).join(" | ")} |`);
  for (const [ct, g] of Object.entries(m.TF8.by_claim_type).sort())
    L.push(`| ${ct} (${g.edges}) | ${states(g.states).join(" | ")} |`);
  L.push("");
  L.push(`Staged edges TF_CLEARED with claim_type FINDING: ${m.TF8.cleared_finding}. Persistence = ${m.TF8.persistence.rule}: clinical_form ${m.TF8.persistence.clinical_form_ppw.edges}, oe_form ${m.TF8.persistence.oe_form_ppw.edges}, oe_stage ${m.TF8.persistence.oe_stage_persistence.edges} edges (union ${m.TF8.persistence.edges}).`);
  L.push("");
  L.push(`TF3 states by type: ${Object.entries(m.TF3.by_type).sort().map(([t, v]) => `${t}: ${kv(v.states)}`).join("; ")}. Unscored (amendment 2): ${m.unscored.join(", ")}.`);
  L.push("");
  L.push(`TF5 final states of first-pass items where a seat abstained: ${["j1", "j2", "arbiter"].map((s) => `${s}: ${kv(m.TF5.states_when_abstained[s])}`).join("; ")}. Staged edges with J2 filtered: ${m.TF5.staged_j2_filtered}, of which not TF_CLEARED: ${m.TF5.staged_j2_filtered_not_cleared}. Other seat failures (first / repeat): transport ${["j1", "j2", "arbiter"].map((s) => `${s} ${m.TF5.transport_failed.first[s]}/${m.TF5.transport_failed.repeat[s]}`).join(", ")}; unparseable ${["j1", "j2", "arbiter"].map((s) => `${s} ${m.TF5.unparseable.first[s]}/${m.TF5.unparseable.repeat[s]}`).join(", ")}; invalid quote ${["j1", "j2", "arbiter"].map((s) => `${s} ${m.TF5.quote_invalid.first[s]}/${m.TF5.quote_invalid.repeat[s]}`).join(", ")}. Arbiter calls (first pass): ${m.arbiter_calls_first}.`);
  L.push("");
  L.push(`TF6 spend by seat: ${Object.entries(m.TF6.by_seat).sort().map(([s, v]) => `${s} $${v.cost_usd} (${v.requests} calls)`).join("; ") || "none"}. TF_REJECTED staged edges by problem: ${kv(m.tf_rejected_problems_staged)}.`);
  L.push("");
  L.push(`TF7 KNOWN items: ${m.TF7.items.map((x) => `${x.item_id} ${x.tf_state ?? "MISSING"}${x.tf_problem ? " " + x.tf_problem : ""} [${x.review_codes.join(", ")}]`).join("; ")}.`);
  return `<!-- METRICS:BEGIN -->\n${L.join("\n")}\n<!-- METRICS:END -->`;
}

function main() {
  const m = JSON.parse(fs.readFileSync(path.join(V3, "metrics.json"), "utf8"));
  const block = renderBlock(m);
  const f = path.join(V3, "REPORT.md");
  const cur = fs.existsSync(f) ? fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n") : "";
  const re = /<!-- METRICS:BEGIN -->[\s\S]*?<!-- METRICS:END -->/;
  const next = re.test(cur) ? cur.replace(re, () => block) : `${cur}${cur ? "\n" : ""}${block}\n`;
  if (process.argv.includes("--check")) { if (next !== cur) { console.error("REPORT.md generated block is stale"); process.exit(1); } console.log("fresh"); }
  else { fs.writeFileSync(f, next); console.log("wrote g0/v3/REPORT.md generated block"); }
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("render-tf.mjs")) main();
