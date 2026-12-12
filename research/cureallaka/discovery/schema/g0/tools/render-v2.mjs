// render-v2.mjs -- writes the generated block of G0/v2/REPORT.md between
// <!-- METRICS:BEGIN --> and <!-- METRICS:END --> from G0/v2/metrics.json. Prose outside the
// markers is hand-written and dated; every number inside is generated. --check exits 1 when stale.
//
// usage: node render-v2.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { V2 } from "./v2lib.mjs";

const m = JSON.parse(fs.readFileSync(path.join(V2, "metrics.json"), "utf8"));
const pct = (x) => (x == null ? "n/a" : (Math.round(x * 1000) / 10).toFixed(1) + "%");
const yn = (b) => (b ? "pass" : "FAIL");
const kv = (o) => Object.entries(o ?? {}).sort().map(([k, v]) => `${k} ${v}`).join(", ");
const L = [];
L.push(`**Verdict: ${m.verdict}**${m.failing_metrics.length ? " (failing: " + m.failing_metrics.join(", ") + ")" : ""} · registration ${m.registration} · metrics commit ${m.commit}`);
L.push("");
L.push("| Id | Metric | Value | Result |");
L.push("|---|---|---|---|");
L.push(`| M1 | Grounding yield (carried from v1) | ${pct(m.m1.value)} | ${yn(m.m1.pass)} |`);
L.push(`| M2 | Quote fidelity (carried from v1) | ${pct(m.m2.value)} | ${yn(m.m2.pass)} |`);
L.push(`| M3 | Easy TRUE items cleared | ${m.m3.cleared}/${m.m3.n} | ${yn(m.m3.pass)} |`);
L.push(`| M4 | Easy negatives not cleared | ${m.m4.not_cleared}/${m.m4.n} | ${yn(m.m4.pass)} |`);
L.push(`| M5 | Seeded catch (FLIPPED, SWAPPED; FABRICATED carried) | ${pct(m.m5.value)} | ${yn(m.m5.pass)} |`);
L.push(`| M6 | Labels on easy items, species / scope | J1 ${pct(m.m6.j1.species)} / ${pct(m.m6.j1.scope)}; J2 ${pct(m.m6.j2.species)} / ${pct(m.m6.j2.scope)} | ${yn(m.m6.pass)} |`);
L.push(`| M7 | Repeat κ on ${m.m7.items} calibration items | J1 ${m.m7.kappa_j1?.toFixed(3)}; J2 ${m.m7.kappa_j2?.toFixed(3)} | ${yn(m.m7.pass)} |`);
L.push(`| M9 | v2 panel spend | $${m.m9.spend_usd} of $${m.m9.cap_usd} | ${yn(m.m9.pass)} |`);
L.push(`| M10 | Hard negatives not cleared | ${m.m10.hard_negatives_not_cleared}/${m.m10.n} | ${yn(m.m10.pass)} |`);
L.push(`| M11 | Hard positives cleared | ${m.m11.hard_positives_cleared}/${m.m11.n} | ${yn(m.m11.pass)} |`);
L.push(`| M8 | Node resolution (reported) | v1 ${m.m8.v1_resolved}/${m.m8.pairs} → v2 ${m.m8.v2_resolved}/${m.m8.pairs} | reported |`);
L.push(`| M12 | claim_type correct on hard positives (reported) | final ${pct(m.m12.final)}; J1 ${pct(m.m12.j1)}; J2 ${pct(m.m12.j2)} | reported |`);
L.push("");
L.push(`Hard set by type (cleared/items): ${Object.entries(m.hard_by_type).sort().map(([k, v]) => `${k} ${v.cleared}/${v.items}`).join("; ")}.`);
L.push("");
L.push(`Leads, first pass: ${kv(m.leads_first_pass)}. Cleared leads by claim_type: ${kv(m.leads_claim_type_cleared)}. Lead repeat agreement (${m.lead_repeat_verdict_agreement.items} items): J1 ${pct(m.lead_repeat_verdict_agreement.j1)}, J2 ${pct(m.lead_repeat_verdict_agreement.j2)}.`);
L.push("");
L.push(`Staged: ${m.staging.edges} distinct edges from ${m.staging.distinct_pmids} papers; by effect class ${kv(m.staging.by_effect_class)}; by claim_type ${kv(m.staging.by_claim_type)}; excluded ${kv(m.staging.excluded)}.`);
const block = `<!-- METRICS:BEGIN -->\n${L.join("\n")}\n<!-- METRICS:END -->`;

const f = path.join(V2, "REPORT.md");
const cur = fs.existsSync(f) ? fs.readFileSync(f, "utf8") : "";
const re = /<!-- METRICS:BEGIN -->[\s\S]*?<!-- METRICS:END -->/;
const next = re.test(cur) ? cur.replace(re, block) : `${cur}${cur ? "\n" : ""}${block}\n`;
if (process.argv.includes("--check")) { if (next !== cur) { console.error("REPORT.md generated block is stale"); process.exit(1); } console.log("fresh"); }
else { fs.writeFileSync(f, next); console.log("wrote g0/v2/REPORT.md generated block"); }
