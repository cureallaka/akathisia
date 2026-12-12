// Offline test for router.mjs's optional pass-throughs (reasoning, provider, seed, usage).
//   node swarm/test-router-passthrough.mjs
// No network: fetch is replaced by a stub that records the request body. The router's ledger path
// is derived from the working directory at import time, so the test changes into a temporary
// directory first and never touches swarm/ledger.json.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const routerPath = path.join(path.dirname(fileURLToPath(import.meta.url)), "router.mjs");
const home = process.cwd();
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "router-test-"));
process.chdir(tmp);
process.env.OPENROUTER_API_KEY = "test-key-not-real";

const bodies = [];
globalThis.fetch = async (_url, init) => {
  bodies.push(init.body);
  return {
    ok: true, status: 200, headers: { get: () => null },
    json: async () => ({
      model: "stub/model-served", provider: "StubProvider",
      choices: [{ message: { role: "assistant", content: "{}" }, finish_reason: "stop" }],
      usage: { prompt_tokens: 10, completion_tokens: 5 },
    }),
  };
};

const { chat } = await import(pathToFileURL(routerPath).href);
let fails = 0;
const expect = (cond, msg) => { if (!cond) { fails++; console.log("FAIL:", msg); } };
const messages = [{ role: "user", content: "hi" }];

// 1. A legacy call: the body must be exactly what the router sent before the change.
const r1 = await chat({ messages, tier: "cheap", temperature: 0, responseFormat: { type: "json_object" } });
const legacy = JSON.stringify({ model: "z-ai/glm-5.3-flash", max_tokens: 16384, messages, temperature: 0, response_format: { type: "json_object" } });
expect(bodies[0] === legacy, "legacy body changed:\n  got  " + bodies[0] + "\n  want " + legacy);
expect(r1.servedModel === "stub/model-served" && r1.servedProvider === "StubProvider", "served model/provider not returned");

// 2. A call with every pass-through: each field must reach the body unchanged.
const provider = { only: ["openai"], allow_fallbacks: false, require_parameters: true };
await chat({ messages, tier: "mid", reasoning: { effort: "max" }, provider, seed: 20261007, usageInclude: true, maxTokens: 64000 });
const b2 = JSON.parse(bodies[1]);
expect(b2.reasoning?.effort === "max", "reasoning not passed");
expect(JSON.stringify(b2.provider) === JSON.stringify(provider), "provider not passed");
expect(b2.seed === 20261007, "seed not passed");
expect(b2.usage?.include === true, "usage.include not passed");
expect(b2.max_tokens === 64000, "maxTokens not passed");
expect(!("temperature" in b2), "temperature sent although not given");

process.chdir(home); // Windows cannot remove the current working directory
fs.rmSync(tmp, { recursive: true, force: true });
console.log(fails ? `router pass-through test FAIL (${fails})` : "router pass-through test PASS");
process.exit(fails ? 1 : 0);
