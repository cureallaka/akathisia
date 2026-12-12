// Temporary preflight: verify each tier's model responds and returns parseable JSON.
// Delete after use. Not part of the pipeline.
import { chat, TIERS, parseJsonLoose } from "./router.mjs";

const probe = 'Reply with exactly this JSON and nothing else: {"ok":true}';

for (const tier of ["cheap", "mid", "frontier"]) {
  process.stdout.write(`\n--- tier ${tier} -> ${TIERS[tier].model}\n`);
  try {
    const r = await chat({
      tier,
      temperature: 0,
      maxTokens: 64,
      messages: [{ role: "user", content: probe }],
    });
    const parsed = parseJsonLoose(r.message?.content);
    console.log(`  OK  model=${r.model}`);
    console.log(`  raw=${JSON.stringify(String(r.message?.content).slice(0, 120))}`);
    console.log(`  parsed=${JSON.stringify(parsed)}`);
    console.log(`  finish=${r.finishReason} cost=$${r.cost.toFixed(6)}`);
  } catch (e) {
    console.log(`  FAILED: ${e.message}`);
    process.exitCode = 1;
  }
}
