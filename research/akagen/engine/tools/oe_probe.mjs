// oe_probe.mjs — one-shot connectivity probe for the openevidence-mcp relay.
// NOT a pipeline stage: initialize -> oe_health -> one oe_ask test question.
// HYPOTHESIS WING: whatever comes back is a relay test, not evidence.
//
//   node engine/tools/oe_probe.mjs [--profile osler|snow|sackett] [--timeout 300]
//
// Spends exactly one OpenEvidence ask from the maintainer's question budget.
import { OeClient } from "../lib/oe-client.mjs";
import { OE_SERVER } from "../lib/ledger.mjs";

const args = process.argv.slice(2);
const flag = (name, dflt) => {
  const i = args.indexOf(`--${name}`);
  return i >= 0 ? args[i + 1] : dflt;
};
const profile = flag("profile", "osler");
const timeoutSec = parseInt(flag("timeout", "300"), 10);

if (!["snow", "sackett", "osler"].includes(profile)) {
  console.error(`bad profile ${profile} (snow|sackett|osler)`);
  process.exit(2);
}

const QUESTION =
  "What is the mechanism of action of metoclopramide? Answer in one sentence.";

const client = new OeClient({
  serverPath: OE_SERVER,
  onEvent: (o) => {
    if (o.kind === "server-stderr" && o.line) {
      console.error(`[server] ${String(o.line).slice(0, 200)}`);
    }
  },
});

try {
  const info = await client.initialize();
  console.log("== initialize ==");
  console.log(JSON.stringify(info, null, 2));

  console.log("\n== oe_health ==");
  const health = await client.health();
  console.log(JSON.stringify(health, null, 2));

  if (!health?.healthy || health?.extension_connected === false) {
    console.error("relay unhealthy — skipping the ask (no budget spent)");
    process.exit(3);
  }

  console.log(`\n== oe_ask (1 ask, profile=${profile}) ==`);
  console.log(`question: ${QUESTION}`);
  const t0 = Date.now();
  const res = await client.call("oe_ask", {
    question: QUESTION,
    wait_for_completion: true,
    timeout_sec: timeoutSec,
    crossref_validate: true,
    disable_caching: true,
    personalization_enabled: false,
    model_profile_name: profile,
  }, (timeoutSec + 60) * 1000);

  const secs = ((Date.now() - t0) / 1000).toFixed(1);
  const text =
    res?.answer ?? res?.content?.answer ??
    (typeof res?.content === "string" ? res.content : null) ??
    res?.answer_markdown ?? null;
  console.log(`latency: ${secs}s, article_id: ${res?.article_id ?? "?"}, status: ${res?.status ?? "?"}`);
  if (text) {
    console.log(`--- answer (first 1200 chars) ---\n${String(text).slice(0, 1200)}`);
  } else {
    console.log("--- raw result (first 2500 chars) ---");
    console.log(JSON.stringify(res, null, 2).slice(0, 2500));
  }
} finally {
  await client.stop();
}
