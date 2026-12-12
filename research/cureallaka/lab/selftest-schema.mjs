// selftest-schema.mjs -- proves the write path honours schema_version 2.
//
// Runs against a COPY of graph/ in .lab/, so a failing assertion cannot leave debris
// in the real vault. Costs zero Ox requests: it drives tools.mjs directly with the
// arguments a model would send.
//
// The negative cases matter more than the positive ones. Both new rules exist to stop
// a specific thing from being writable, and a rule that only ever gets tested by
// well-formed input has not been tested at all.

import fs from "node:fs";
import path from "node:path";
import { makeTools } from "./tools.mjs";
import { resolveId } from "../swarm/lib/resolve.mjs";

const REPO = process.cwd();
const SANDBOX = path.join(REPO, ".lab", "schema-test");
fs.rmSync(SANDBOX, { recursive: true, force: true });
fs.mkdirSync(SANDBOX, { recursive: true });
fs.cpSync(path.join(REPO, "graph"), path.join(SANDBOX, "graph"), { recursive: true });

let pass = 0, fail = 0;
const ok = (name, cond, detail = "") => {
  if (cond) { pass++; console.log("  PASS  " + name + (detail ? "  -- " + detail : "")); }
  else { fail++; console.log("  FAIL  " + name + (detail ? "  -- " + detail : "")); }
};

const tools = makeTools({ repoRoot: REPO, graphRoot: path.join(SANDBOX, "graph"), role: "skeptic", dry: false });
const write = (a) => tools.write_edge.run(a);

// Seed the VERIFIED set the honest way.
const PMID = "10448449";
const r = await resolveId("pmid", PMID);
ok("test identifier resolves", r.ok, r.ok ? r.record.journal : r.reason);

const base = {
  from: "receptor/5ht2a", to: "phenotype/subjective-restlessness",
  relation: "CONTRIBUTES_TO", source_class: "PRIMARY_PEER_REVIEWED",
  grounding: [{ scheme: "pmid", value: PMID }],
  model_system: "HUMAN_RCT", source_published: "1999",
};

console.log("\n=== SILENT ===");
let out = write({ ...base, polarity: "SILENT", epistemic: "OBSERVED", tier: "T1",
  scope_note: "The trial's endpoint is a global severity score; it never separates the subjective items from the motor items, so it does not measure what this claim concerns.",
  body: "A source that is on-topic and resolvable but never assessed the endpoint in question." });
ok("SILENT with scope_note is accepted", out.startsWith("ok:"), out.split("\n")[0]);

out = write({ ...base, polarity: "SILENT", epistemic: "OBSERVED", tier: "T1",
  body: "SILENT with no scope_note." });
ok("SILENT WITHOUT scope_note is reverted", out.includes("REVERTED") && out.includes("scope_note"), out.split("\n").slice(0, 2).join(" | "));

out = write({ ...base, polarity: "SILENT", epistemic: "PREDICTED", tier: "T1",
  scope_note: "does not measure the endpoint",
  body: "SILENT filed as PREDICTED." });
ok("SILENT + non-OBSERVED is reverted", out.includes("REVERTED") && out.includes("OBSERVED"), out.split("\n").slice(0, 2).join(" | "));

console.log("\n=== the reasoning-step tier cap ===");
// 2026-09-23: the derivation_path cases used to reference "E-000003" and passed in
// aka because aka's E-000003 (mianserin, T1) is a T1 edge. cureallaka's E-000003 is
// a DIFFERENT edge (propranolol TREATS akathisia, T3) -- ported unchanged, the
// weakest-link rule rightly reverted the T1 write over a T3 link. The selftest now
// writes its own T1 parent edge first and derives from THAT id, so the assertions
// pin the rules, not any repo's edge-id-to-tier accident.
const parent = write({ ...base, polarity: "SUPPORTS", epistemic: "OBSERVED", tier: "T1",
  body: "Selftest fixture: a T1 OBSERVED edge for the derivation-path cases." });
const PARENT_ID = /^ok: wrote edges\/(E-\d+)\./.exec(parent)?.[1];
ok("T1 parent edge written for derivation cases", Boolean(PARENT_ID), parent.split("\n")[0]);

out = write({ ...base, polarity: "SUPPORTS", epistemic: "INFERRED", tier: "T1",
  derivation_path: [PARENT_ID],
  reasoning_step: "Assume the serotonergic component of the agent's profile drives the measured effect.",
  body: "INFERRED at T1 with no warrant for the inference itself." });
ok("INFERRED at T1 with NO reasoning_grounding is reverted",
   out.includes("REVERTED") && out.includes("capped at T5"), out.split("\n").slice(0, 2).join(" | "));

out = write({ ...base, polarity: "SUPPORTS", epistemic: "INFERRED", tier: "T5",
  derivation_path: [PARENT_ID],
  reasoning_step: "Assume the serotonergic component of the agent's profile drives the measured effect.",
  body: "INFERRED at T5 with no warrant for the inference. Correct tier for an unevidenced step." });
ok("INFERRED at T5 with no reasoning_grounding is accepted", out.startsWith("ok:"), out.split("\n")[0]);

out = write({ ...base, polarity: "SUPPORTS", epistemic: "INFERRED", tier: "T1",
  derivation_path: [PARENT_ID],
  reasoning_step: "The receptor attribution is carried by the cited source, not assumed here.",
  reasoning_grounding: [{ scheme: "pmid", value: PMID }],
  body: "INFERRED above T5 because the inference itself carries a resolved identifier." });
ok("INFERRED above T5 WITH reasoning_grounding is accepted", out.startsWith("ok:"), out.split("\n")[0]);

console.log("\n=== the lock covers reasoning_grounding too ===");
out = write({ ...base, polarity: "SUPPORTS", epistemic: "INFERRED", tier: "T1",
  derivation_path: [PARENT_ID], reasoning_step: "warranted, allegedly",
  reasoning_grounding: [{ scheme: "pmid", value: "99999999" }],
  body: "Unverified identifier offered as warrant for the inference." });
ok("unverified reasoning_grounding is REFUSED before any write",
   out.includes("REFUSED") && out.includes("reasoning_grounding"), out.split("\n").slice(0, 2).join(" | "));

console.log("\n=== the literal string \"null\" ===");
out = write({ ...base, polarity: "SUPPORTS", epistemic: "INFERRED", tier: "T5",
  derivation_path: [PARENT_ID], reasoning_step: "null",
  body: "reasoning_step sent as the four characters n-u-l-l." });
ok("reasoning_step 'null' does not satisfy the INFERRED requirement",
   out.includes("REVERTED") && out.includes("reasoning_step"), out.split("\n").slice(0, 2).join(" | "));

console.log("\n=== summary ===");
console.log("  " + pass + " passed, " + fail + " failed   (Ox requests spent: 0)");
if (!fail) fs.rmSync(SANDBOX, { recursive: true, force: true });
else console.log("  sandbox kept for inspection: " + SANDBOX);
process.exit(fail ? 1 : 0);
