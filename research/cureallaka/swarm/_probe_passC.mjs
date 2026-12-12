// Temporary diagnostic: replicate a real Pass C (falsify) call and dump the RAW
// OpenRouter response shape (status, message keys, reasoning vs content, usage,
// error fields) to find why the sample run returned empty content. Writes nothing
// into swarm/runs. Delete after use.
import fs from "node:fs";
import path from "node:path";

const KEY = process.env.OPENROUTER_API_KEY;
const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = process.env.TIER_MID || "anthropic/claude-fable-5-1";

const dir = path.resolve(process.cwd(), "..", "akapath", "pathways");
const slug = process.argv[2];
const file = slug ? slug + ".json" : fs.readdirSync(dir).filter(f => f.endsWith(".json"))[0];
const pw = JSON.parse(fs.readFileSync(path.join(dir, file), "utf8"));

const SKEPTIC_CONTRACT = fs.readFileSync(
  path.resolve(process.cwd(), "..", "aka", "agents", "roles", "skeptic.md"), "utf8"
);

const messages = [
  {
    role: "system",
    content: SKEPTIC_CONTRACT + "\n\n" +
      "You are running as Pass C (Falsify) in an automated swarm. " +
      "Your target is the pathway below. The grounding pass has already run; " +
      "its surviving assessments are provided.\n\n" +
      "Work through the attack surfaces in order (from your contract):\n" +
      "1. Negative and null trials\n" +
      "2. The drug that should and doesn't\n" +
      "3. Selectivity confound\n" +
      "4. Anatomical/expression impossibility\n" +
      "5. Model-system mismatch\n" +
      "6. Direction and dose\n" +
      "7. Temporal incompatibility\n\n" +
      "For each attack that lands, produce a challenge edge. " +
      "Respond with a JSON object:\n" +
      "{\n" +
      '  "verdict": "SURVIVES | WEAKENED | FALSIFIED | INSUFFICIENT",\n' +
      '  "challenges": [\n' +
      "    {\n" +
      '      "attack_surface": "<which of the 7>",\n' +
      '      "claim_targeted": "<the specific claim>",\n' +
      '      "polarity": "CONTRADICTS | NULL_RESULT | MIXED | INSUFFICIENT",\n' +
      '      "argument": "<the falsification argument>",\n' +
      '      "evidence_id": "<PMID/DOI if you can cite one, else null>",\n' +
      '      "severity": "critical | major | minor",\n' +
      '      "experiment_needed": "<the test that would settle it, if any>"\n' +
      "    }\n" +
      "  ],\n" +
      '  "summary": "<one paragraph: what survives and what does not>"\n' +
      "}\n\n" +
      "Remember: 'No one has studied this' is INSUFFICIENT, not CONTRADICTS. " +
      "Do NOT kill on absent evidence alone."
  },
  {
    role: "user",
    content: "PATHWAY: " + pw.slug + "\n" +
      "ONE_LINE: " + pw.one_line + "\n\n" +
      "MECHANISM:\n" + JSON.stringify(pw.mechanism, null, 2) + "\n\n" +
      "COUNTER_ARGUMENT (from the pathway itself):\n" +
      (pw.mechanism?.counter_argument || "None stated.") + "\n\n" +
      "PHENOTYPE RATINGS:\n" + JSON.stringify(pw.phenotype_ratings, null, 2) + "\n\n" +
      "GROUNDING RESULTS (Pass B):\n" + "No grounded evidence survived Pass B. Attack the mechanistic claims directly."
  }
];

console.log("pathway:", file);
console.log("prompt bytes:", Buffer.byteLength(JSON.stringify(messages)));
console.log("model:", MODEL);

const t0 = Date.now();
const res = await fetch(URL, {
  method: "POST",
  headers: {
    Authorization: "Bearer " + KEY,
    "Content-Type": "application/json",
    "HTTP-Referer": "https://localhost/akathisia-swarm",
    "X-Title": "akathisia-swarm-orchestrator",
  },
  body: JSON.stringify({ model: MODEL, max_tokens: 8192, temperature: 0.3, messages }),
});
const secs = ((Date.now() - t0) / 1000).toFixed(1);
const j = await res.json().catch(() => null);

console.log("\nHTTP", res.status, "in", secs + "s");
if (!res.ok) { console.log("error body:", JSON.stringify(j).slice(0, 800)); process.exit(0); }

console.log("top-level keys:", Object.keys(j).join(","));
if (j.error) console.log("ERROR FIELD:", JSON.stringify(j.error).slice(0, 500));
const choice = j.choices?.[0];
if (!choice) { console.log("NO CHOICE. body:", JSON.stringify(j).slice(0, 800)); process.exit(0); }
const msg = choice.message;
console.log("finish_reason:", choice.finish_reason);
console.log("message keys:", Object.keys(msg || {}).join(","));
console.log("usage:", JSON.stringify(j.usage));
const content = msg?.content;
const reasoning = msg?.reasoning;
console.log("content_chars:", content ? String(content).length : 0);
console.log("reasoning_chars:", reasoning ? String(reasoning).length : 0);
console.log("content_head:", JSON.stringify(String(content ?? "").slice(0, 300)));
if (reasoning) console.log("reasoning_head:", JSON.stringify(String(reasoning).slice(0, 200)));
