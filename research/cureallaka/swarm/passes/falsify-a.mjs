// falsify-a.mjs -- Pass C (Falsify) on one Pass-A record from the curriculum round (r3).
//
// The Skeptic attacks the mechanisms an earlier generative pass drafted in answer to a
// curriculum seed's open question. Per-mechanism verdicts plus challenge edges in the same
// seven-key schema the pathway Pass C uses, so the outputs interoperate with the graph tools.
// The origin claim the seed's challenge attacked is NOT included: the seed schema (seeds-v1)
// carries only the question and its provenance, and the sheet design keeps the attacked claim
// out (swarm/HANDOFF-2026-10-14.md P6). Tier: "expensive" per r3's amendment 1.
//
// Brief: swarm/curriculum/preregistration-passc-r3.json (registered before any call).
// Amendment 1: the tier is "expensive" (openai/gpt-6-astra), not "mid" — the registered v1
// pilot on anthropic/claude-opus-5.5 hit the provider-side content filter on 166/166 calls
// (finish_reason content_filter, empty content, no usage reported), the same rejection the
// flagged Opus session hit and the September fable-5-1 anomaly documented. gpt-6-astra
// completed 1,223/1,223 Pass C calls on this corpus in September with zero filter hits.
//
// Version note (r4, 2026-10-16, repo constraint 6): the recorded r3 review hardening is applied
// (criterion b's one failure: an extra `id` key on 9 of 896 challenges) — the instructions now
// state that every challenge object carries exactly the seven schema keys and no others, and
// every mechanism_verdicts entry exactly id, verdict, reason. r3's registration pins its prompt
// rules as text (not this module's bytes), so the historical registration is unaffected.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chat, parseJsonLoose } from "../router.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");

export const SKEPTIC_CONTRACT = fs.readFileSync(
  path.join(ROOT, "agents", "roles", "skeptic.md"), "utf8"
);

export const RUN_SETTINGS = { tier: "expensive", temperature: 0.3, seed: 20261015, usageInclude: true };

export const VERDICTS = ["SURVIVES", "WEAKENED", "FALSIFIED", "INSUFFICIENT"];
export const POLARITIES = ["CONTRADICTS", "NULL_RESULT", "MIXED", "INSUFFICIENT"];
export const SEVERITIES = ["critical", "major", "minor"];
export const CHALLENGE_KEYS = [
  "attack_surface", "claim_targeted", "polarity", "argument", "evidence_id", "severity", "experiment_needed",
];

const INSTRUCTIONS =
  "You are running as Pass C (Falsify) in an automated swarm. The mechanisms below were drafted " +
  "by an earlier generative pass in answer to the open question given last; they carry no grounding " +
  "pass yet, so attack the mechanistic claims directly. You are given the claims as written — not " +
  "the reasons the generating pass found them attractive — and every stated field is fair game: " +
  "a 'kills' condition that would not actually kill its mechanism is itself an attack surface.\n\n" +
  "Work through the attack surfaces in order (from your contract):\n" +
  "1. Negative and null trials\n" +
  "2. The drug that should and doesn't\n" +
  "3. Selectivity confound\n" +
  "4. Anatomical/expression impossibility\n" +
  "5. Model-system mismatch\n" +
  "6. Direction and dose\n" +
  "7. Temporal incompatibility\n\n" +
  "Give a verdict for EVERY mechanism listed, using its id. Then give challenge edges for the " +
  "attacks that land. Respond with one JSON object:\n" +
  "{\n" +
  '  "verdict": "SURVIVES | WEAKENED | FALSIFIED | INSUFFICIENT",\n' +
  '  "mechanism_verdicts": [\n' +
  "    {\n" +
  '      "id": "M1",\n' +
  '      "verdict": "SURVIVES | WEAKENED | FALSIFIED | INSUFFICIENT",\n' +
  '      "reason": "<one line: what the verdict turns on>"\n' +
  "    }\n" +
  "  ],\n" +
  '  "challenges": [\n' +
  "    {\n" +
  '      "attack_surface": "<which of the 7>",\n' +
  '      "claim_targeted": "<the specific claim, naming the mechanism id>",\n' +
  '      "polarity": "CONTRADICTS | NULL_RESULT | MIXED | INSUFFICIENT",\n' +
  '      "argument": "<the falsification argument>",\n' +
  '      "evidence_id": "<PMID/DOI if you can cite one, else null>",\n' +
  '      "severity": "critical | major | minor",\n' +
  '      "experiment_needed": "<the test that would settle it, if any>"\n' +
  "    }\n" +
  "  ],\n" +
  '  "summary": "<one paragraph: what survives and what does not>"\n' +
  "}\n\n" +
  "Schema is exact: every challenge object carries exactly these seven keys - attack_surface, " +
  "claim_targeted, polarity, argument, evidence_id, severity, experiment_needed - and no others " +
  "(no id, no extra keys of any kind). Every mechanism_verdicts entry carries exactly id, " +
  "verdict, reason.\n\n" +
  "Remember: 'No one has studied this' is INSUFFICIENT, not CONTRADICTS. Do NOT kill on absent " +
  "evidence alone. There is no SUPPORTS polarity: if you find supporting evidence, note it in the " +
  "summary and move on.";

export function buildMessages(record) {
  const seed = record.seed ?? {};
  return [
    {
      role: "system",
      content: SKEPTIC_CONTRACT + "\n\n" + INSTRUCTIONS,
    },
    {
      role: "user",
      content:
        "OPEN QUESTION (the Skeptic's experiment_needed that produced these mechanisms, verbatim):\n" +
        seed.experiment_needed + "\n\n" +
        `ORIGIN (context only, not a thesis to defend): raised while reviewing the pathway "${seed.slug}"; ` +
        `that review's verdict was ${seed.verdict}, and this challenge's severity was ${seed.severity}.` +
        (seed.evidence_id ? ` The challenge carried evidence_id ${seed.evidence_id}.` : "") + "\n\n" +
        "MECHANISMS TO ATTACK:\n" +
        JSON.stringify((record.response?.mechanisms ?? []).map((m) => ({
          id: m.id, statement: m.statement, level: m.level, components: m.components,
          explains: m.explains, fails_to_explain: m.fails_to_explain, kills: m.kills,
          experiment_prediction: m.experiment_prediction, incompatible_with: m.incompatible_with,
        })), null, 2),
    },
  ];
}

// One call for one A record. Returns the attempt's outcome; the runner decides on the one retry.
export async function attackRecord(record) {
  const messages = buildMessages(record);
  const res = await chat({ messages, ...RUN_SETTINGS });
  const content = res.message?.content ?? "";
  const parsed = parseJsonLoose(content);
  return {
    model: res.model,
    served_model: res.servedModel,
    served_provider: res.servedProvider,
    finish_reason: res.finishReason ?? null,
    usage: res.usage ?? null,
    router_cost_estimate_usd: res.cost,
    content,
    parsed,
  };
}
