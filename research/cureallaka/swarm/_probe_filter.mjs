// Temporary diagnostic: does the skeptic contract alone trip fable-5-1's
// content filter? System = contract, user = trivial. Delete after use.
import fs from "node:fs";
import path from "node:path";

const KEY = process.env.OPENROUTER_API_KEY;
const URL = "https://openrouter.ai/api/v1/chat/completions";
const MODEL = process.env.TIER_MID || "anthropic/claude-fable-5-1";
const contract = fs.readFileSync(
  path.resolve(process.cwd(), "..", "aka", "agents", "roles", "skeptic.md"), "utf8"
);

async function probe(label, sys, usr) {
  const res = await fetch(URL, {
    method: "POST",
    headers: { Authorization: "Bearer " + KEY, "Content-Type": "application/json" },
    body: JSON.stringify({
      model: MODEL, max_tokens: 200, temperature: 0,
      messages: [{ role: "system", content: sys }, { role: "user", content: usr }],
    }),
  });
  const j = await res.json().catch(() => null);
  if (!res.ok) { console.log(`${label}: HTTP ${res.status}: ${JSON.stringify(j).slice(0, 200)}`); return; }
  const c = j.choices?.[0];
  console.log(`${label}: finish=${c?.finish_reason} content_chars=${(c?.message?.content || "").length} usage_cost=${j.usage?.cost ?? "n/a"}`);
  if (c?.message?.content) console.log(`   head=${JSON.stringify(String(c.message.content).slice(0, 120))}`);
}

await probe("contract+trivial", contract, "Reply with exactly: {\"ok\":true}");
await probe("trivial-only    ", "You are a helpful assistant.", "Reply with exactly: {\"ok\":true}");
await probe("contract-head   ", contract.slice(0, 2000), "Reply with exactly: {\"ok\":true}");
