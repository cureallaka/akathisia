// falsify.mjs -- Pass C: adversarial attack on surviving claims.
// Mid tier. Low volume, high reasoning budget. The Skeptic's job is to kill edges.

import fs from "node:fs";
import path from "node:path";
import { chat, parseJsonLoose } from "../router.mjs";

// cureallaka's own copy (byte-identical to aka@2f5865c agents/roles/skeptic.md; aka is
// frozen), so the Lab no longer reads a sibling repo's working tree (DISCOVERY_LAB.md §8).
const SKEPTIC_CONTRACT = fs.readFileSync(
  path.resolve(process.cwd(), "agents", "roles", "skeptic.md"), "utf8"
);

export async function falsifyPathway(pathway, groundingResult) {
  const grounded = (groundingResult?.edges || []).filter(e => e.verdict === "GROUNDED");
  const evidenceSummary = grounded.length > 0
    ? JSON.stringify(grounded, null, 2)
    : "No grounded evidence survived Pass B. Attack the mechanistic claims directly.";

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
      content: "PATHWAY: " + pathway.slug + "\n" +
        "ONE_LINE: " + pathway.one_line + "\n\n" +
        "MECHANISM:\n" + JSON.stringify(pathway.mechanism, null, 2) + "\n\n" +
        "COUNTER_ARGUMENT (from the pathway itself):\n" +
        (pathway.mechanism?.counter_argument || "None stated.") + "\n\n" +
        "PHENOTYPE RATINGS:\n" + JSON.stringify(pathway.phenotype_ratings, null, 2) + "\n\n" +
        "GROUNDING RESULTS (Pass B):\n" + evidenceSummary
    }
  ];

  const res = await chat({ messages, tier: "mid", temperature: 0.3 });
  const content = res.message?.content;
  const result = parseJsonLoose(content);

  return {
    slug: pathway.slug,
    pass: "C",
    tier: res.tier,
    model: res.model,
    cost: res.cost,
    verdict: result?.verdict || "PARSE_ERROR",
    challenges: result?.challenges || [],
    summary: result?.summary || content?.slice(0, 500),
    raw: content,
    timestamp: new Date().toISOString(),
  };
}
