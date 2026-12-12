// Temporary diagnostic: (1) identify correct provider model ids, (2) test whether the
// cheap tier can actually emit Pass B output at all. Delete after use.
import { parseJsonLoose } from "./router.mjs";

const KEY = process.env.OPENROUTER_API_KEY;
const URL = "https://openrouter.ai/api/v1/chat/completions";

console.log("=== 1. provider model ids available ===");
const models = await (await fetch("https://openrouter.ai/api/v1/models")).json();
for (const pat of [/^z-ai\//, /^deepseek\//, /^openai\/gpt-6/, /^qwen\/?3?.*flash/, /glm/]) {
  const hits = models.data.filter(m => pat.test(m.id)).map(m => m.id);
  if (hits.length) console.log(`  ${pat}:`, hits.slice(0, 12).join(", "));
}

console.log("\n=== 2. Pass B probe against cheap model at high max_tokens ===");
const SYS = "You are running as Pass B (Ground) in an automated swarm.\n" +
  "Respond with a JSON array of grounding assessments. Each entry:\n" +
  '{"evidence_index":<int>,"claim":"<claim>","source_class":"PRIMARY_PEER_REVIEWED",' +
  '"tier_ceiling":"T1","sponsor_conflict":false,"independent_sources":1,' +
  '"chain_of_custody":"<trace>","verdict":"GROUNDED","confound_note":""}';
const USER = "PATHWAY: test\ntest\n\nEVIDENCE ENTRIES:\n" + JSON.stringify([
  { claim: "5-HT2A blockade reduces akathisia", citations: [{ pmid: "12345678" }] },
  { claim: "D2 partial agonism lowers EPS burden", citations: [{ doi: "10.1000/xyz" }] },
], null, 2);

async function probe(model, maxTokens, label) {
  const t0 = Date.now();
  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + KEY, "Content-Type": "application/json" },
    body: JSON.stringify({
      model, max_tokens: maxTokens, temperature: 0.1,
      messages: [{ role: "system", content: SYS }, { role: "user", content: USER }],
    }),
  });
  const ms = Date.now() - t0;
  const j = await res.json().catch(() => null);
  if (!res.ok) { console.log(`  ${label} [${model}] HTTP ${res.status}: ${JSON.stringify(j).slice(0, 200)}`); return; }
  const msg = j.choices?.[0]?.message;
  const fin = j.choices?.[0]?.finish_reason;
  const content = msg?.content;
  const reasoning = msg?.reasoning;
  const parsed = parseJsonLoose(content);
  console.log(`  ${label} [${model}] ${(ms / 1000).toFixed(1)}s`);
  console.log(`     finish=${fin} usage=${JSON.stringify(j.usage)}`);
  console.log(`     reasoning_chars=${reasoning ? String(reasoning).length : 0} content_chars=${content ? String(content).length : 0}`);
  console.log(`     content_head=${JSON.stringify(String(content).slice(0, 160))}`);
  console.log(`     PARSED_OK=${Array.isArray(parsed) ? "ARRAY(" + parsed.length + ")" : JSON.stringify(parsed)}`);
}

for (const [model, mt, label] of [
  ["z-ai/glm-5.3-flash", 4096, "cheap@4096 (current)"],
  ["z-ai/glm-5.3-flash", 16000, "cheap@16000"],
  ["deepseek/deepseek-v4.1-flash", 4096, "fallback@4096"],
]) {
  try { await probe(model, mt, label); }
  catch (e) { console.log(`  ${label} [${model}] THREW: ${e.message}`); }
}
