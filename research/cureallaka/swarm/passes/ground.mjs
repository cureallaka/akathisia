// ground.mjs -- Pass B: resolve identifiers, classify sources, set tier ceilings.
// Cheap tier, high volume. Most of the work is deterministic (resolve.mjs lookups),
// with the model only needed to classify source type and check claim-source alignment.

import fs from "node:fs";
import path from "node:path";
import { chat, parseJsonLoose } from "../router.mjs";

// cureallaka's own copy (byte-identical to aka@2f5865c agents/roles/grounder.md; aka is
// frozen), so the Lab no longer reads a sibling repo's working tree (DISCOVERY_LAB.md §8).
const GROUNDER_CONTRACT = fs.readFileSync(
  path.resolve(process.cwd(), "agents", "roles", "grounder.md"), "utf8"
);

export async function groundPathway(pathway, resolverCache) {
  const citations = (pathway.evidence || []).filter(e =>
    e.citations?.some(c => c.pmid || c.doi || c.nct)
  );

  if (citations.length === 0) {
    return {
      slug: pathway.slug,
      pass: "B",
      edges: [],
      summary: "No resolvable identifiers in any evidence entry.",
      ungrounded_count: (pathway.evidence || []).length,
    };
  }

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
      content: "PATHWAY: " + pathway.slug + "\n" +
        "ONE_LINE: " + pathway.one_line + "\n\n" +
        "EVIDENCE ENTRIES:\n" +
        JSON.stringify(pathway.evidence, null, 2)
    }
  ];

  const res = await chat({ messages, tier: "cheap", temperature: 0.1 });
  const content = res.message?.content;
  const assessments = parseJsonLoose(content);

  return {
    slug: pathway.slug,
    pass: "B",
    tier: res.tier,
    model: res.model,
    cost: res.cost,
    edges: Array.isArray(assessments) ? assessments : [],
    raw: content,
    timestamp: new Date().toISOString(),
  };
}
