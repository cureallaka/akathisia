// Temporary probe: measure real Pass B cost/behavior on one real pathway.
// Uses groundPathway but writes NOTHING into swarm/runs. Delete after use.
import fs from "node:fs";
import path from "node:path";
import { groundPathway } from "./passes/ground.mjs";
import { TIERS, getLedger } from "./router.mjs";

const dir = path.resolve(process.cwd(), "..", "akapath", "pathways");
const slug = process.argv[2];
const file = slug ? slug + ".json" : fs.readdirSync(dir).filter(f => f.endsWith(".json"))[0];
const pw = JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));

console.log("pathway file:", file);
console.log("evidence entries:", (pw.evidence || []).length);
const withIds = (pw.evidence || []).filter(e => e.citations?.some(c => c.pmid || c.doi || c.nct));
console.log("evidence entries WITH resolvable ids:", withIds.length);
console.log("raw pathway JSON bytes:", Buffer.byteLength(JSON.stringify(pw.evidence, null, 2)));

const before = JSON.parse(JSON.stringify(getLedger()));
const t0 = Date.now();
const r = await groundPathway(pw);
const secs = ((Date.now() - t0) / 1000).toFixed(1);
const after = getLedger();

console.log("\n--- RESULT ---");
console.log("elapsed:", secs + "s");
console.log("model:", r.model);
console.log("edges returned:", r.edges.length);
console.log("verdicts:", JSON.stringify(r.edges.map(e => e.verdict)));
console.log("raw content length:", (r.raw || "").length, "chars");
console.log("raw head:", JSON.stringify(String(r.raw).slice(0, 200)));

const t = after.tiers.cheap || { inputTokens: 0, outputTokens: 0, requests: 0 };
const tb = before.tiers.cheap || { inputTokens: 0, outputTokens: 0, requests: 0 };
const inTok = t.inputTokens - tb.inputTokens;
const outTok = t.outputTokens - tb.outputTokens;
console.log("\n--- TOKENS / COST (this call) ---");
console.log("input tokens :", inTok);
console.log("output tokens:", outTok);
console.log("ledger cost  : $" + ((after.totalCostUsd || 0) - (before.totalCostUsd || 0)).toFixed(6));

// Projected Pass B cost at REAL OpenRouter pricing for this model.
const P_IN = 0.09 / 1e6, P_OUT = 0.30 / 1e6;
const realPerCall = inTok * P_IN + outTok * P_OUT;
console.log("\n--- PROJECTION for 1223 pathways (Pass B only) ---");
console.log("real price in/out per M: $0.09 / $0.30");
console.log("real $/call   : $" + realPerCall.toFixed(6));
console.log("real Pass B   : $" + (realPerCall * 1223).toFixed(2));
console.log("at 5x output  : $" + ((inTok * P_IN + outTok * 5 * P_OUT) * 1223).toFixed(2));
