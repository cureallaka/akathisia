// Temporary diagnostic: raw Pass B call with configurable max_tokens to find
// what headroom deepseek-v4.1-flash needs on real payloads. Delete after use.
import fs from "node:fs";
import path from "node:path";

const KEY = process.env.OPENROUTER_API_KEY;
const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = process.env.TIER_CHEAP || "deepseek/deepseek-v4.1-flash";
const slug = process.argv[2];
const maxTok = Number(process.argv[3] || 4096);

const dir = path.resolve(process.cwd(), "..", "akapath", "pathways");
const pw = JSON.parse(fs.readFileSync(path.join(dir, slug + ".json"), "utf8"));
const GROUNDER_CONTRACT = fs.readFileSync(
  path.resolve(process.cwd(), "..", "aka", "agents", "roles", "grounder.md"), "utf8"
);

const messages = [
  {
    role: "system",
    content: GROUNDER_CONTRACT + "\n\n" +
      "You are running as Pass B (Ground) in an automated swarm. " +
      "For each evidence entry below, determine:\n" +
      "1. Does the citation actually support the claim stated?\n" +
      "2. What is the source_class? (PRIMARY_PEER_REVIEWED, SECONDARY_REVIEW, CASE_REPORT, REGISTRY, PREPRINT, PATENT, SPONSOR_MATERIAL, NONE)\n" +
      "3. What tier ceiling does this source_class impose?\n" +
      "4. Is there a sponsor conflict?\n" +
      "5. How many independent research groups support this?\n\n" +
      "Respond with a JSON array of grounding assessments. Each entry:\n" +
      "{\n" +
      '  "evidence_index": <int>,\n' +
      '  "claim": "<the claim being grounded>",\n' +
      '  "source_class": "<one of the 8 values>",\n' +
      '  "tier_ceiling": "<T1-T5>",\n' +
      '  "sponsor_conflict": <bool>,\n' +
      '  "independent_sources": <int>,\n' +
      '  "chain_of_custody": "<trace from claim back to measurement>",\n' +
      '  "verdict": "GROUNDED | UNGROUNDED | MISREPRESENTED",\n' +
      '  "confound_note": "<if any>"\n' +
      "}\n"
  },
  {
    role: "user",
    content: "PATHWAY: " + pw.slug + "\n" +
      "ONE_LINE: " + pw.one_line + "\n\n" +
      "EVIDENCE ENTRIES:\n" +
      JSON.stringify(pw.evidence, null, 2)
  }
];

const t0 = Date.now();
const res = await fetch(URL, {
  method: "POST",
  headers: { Authorization: "Bearer " + KEY, "Content-Type": "application/json" },
  body: JSON.stringify({ model: MODEL, max_tokens: maxTok, temperature: 0.1, messages }),
});
const secs = ((Date.now() - t0) / 1000).toFixed(1);
const j = await res.json().catch(() => null);
if (!res.ok) { console.log(`HTTP ${res.status}: ${JSON.stringify(j).slice(0, 300)}`); process.exit(0); }
const c = j.choices?.[0];
const msg = c?.message;
const content = msg?.content;
const reasoning = msg?.reasoning;
console.log(`[${MODEL} @ max_tokens=${maxTok}] ${secs}s finish=${c?.finish_reason}`);
console.log(`  usage: in=${j.usage?.prompt_tokens} out=${j.usage?.completion_tokens} (reasoning=${j.usage?.completion_tokens_details?.reasoning_tokens}) cost=$${j.usage?.cost}`);
console.log(`  content_chars=${content ? content.length : 0} reasoning_chars=${reasoning ? String(reasoning).length : 0}`);
const fenced = /```(?:json)?\s*([\s\S]*?)```/i.exec(content || "");
let ok = false, n = 0;
for (const cand of [fenced?.[1], content]) {
  if (!cand) continue;
  try { const p = JSON.parse(cand.trim()); if (Array.isArray(p)) { ok = true; n = p.length; break; } } catch {}
  const span = /[{[][\s\S]*[}\]]/.exec(cand);
  if (span) { try { const p = JSON.parse(span[0]); if (Array.isArray(p)) { ok = true; n = p.length; break; } } catch {} }
}
console.log(`  PARSED_OK=${ok} entries=${n}`);
if (content) console.log(`  content_tail=${JSON.stringify(content.slice(-120))}`);
