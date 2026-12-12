// synthesize.mjs -- Final synthesis pass.
// Frontier tier, single pass. Reads all surviving pathways and produces
// a mechanistic synthesis memo + held-out predictions for akasynth testing.

import fs from "node:fs";
import path from "node:path";
import { chat, parseJsonLoose } from "../router.mjs";

export async function synthesize(survivors, runMeta) {
  const pathwaySummaries = survivors.map(s => ({
    slug: s.slug,
    one_line: s.one_line,
    system: s.system,
    phenotype_signature: s.scores?.signature,
    composite: s.scores?.composite,
    discovery_value: s.scores?.discovery_value,
    evidence_strength: s.scores?.evidence_strength,
    verdict: s.falsifyResult?.verdict,
    surviving_challenges: (s.falsifyResult?.challenges || [])
      .filter(c => c.severity === "critical" || c.severity === "major").length,
    best_evidence_tier: s.scores?.best_evidence_tier,
    interactions: (s.interactions || []).slice(0, 5).map(i => i.slug),
  }));

  const messages = [
    {
      role: "system",
      content:
        "You are the synthesis agent for the akathisia Discovery Lab. " +
        "You have received the surviving pathways from a multi-pass pipeline:\n" +
        "- Pass A (Generate): 1,223 mechanistic pathways produced by GLM 5.3 Flash\n" +
        "- Pass B (Ground): citations resolved, source classes assigned\n" +
        "- Pass C (Falsify): adversarial challenges applied\n\n" +
        "Your job is to read the full set of survivors and produce:\n" +
        "1. CONVERGENCE CLUSTERS: groups of pathways that point at the same mechanism from different angles\n" +
        "2. DISCRIMINATING EXPERIMENTS: the 5-10 experiments that would most efficiently resolve the remaining uncertainty\n" +
        "3. HELD-OUT PREDICTIONS: for each cluster, what the pre-2011 evidence would predict vs what post-2011 evidence shows\n" +
        "4. GAPS: mechanism space that is NOT covered by any surviving pathway\n" +
        "5. CONTRADICTIONS: pathways that predict incompatible outcomes for the same intervention\n\n" +
        "Respond with JSON:\n" +
        "{\n" +
        '  "clusters": [{"name": "...", "pathways": ["slug1", "slug2"], "shared_mechanism": "...", "strength": "strong|moderate|weak"}],\n' +
        '  "discriminating_experiments": [{"experiment": "...", "resolves": ["slug1 vs slug2"], "feasibility": "high|medium|low"}],\n' +
        '  "held_out_predictions": [{"cluster": "...", "pre_2011_predicts": "...", "testable_against": "..."}],\n' +
        '  "gaps": ["..."],\n' +
        '  "contradictions": [{"pathways": ["slug1", "slug2"], "conflict": "..."}],\n' +
        '  "top_5_by_discovery_value": ["slug1", "slug2", "slug3", "slug4", "slug5"],\n' +
        '  "executive_summary": "<one paragraph: what the corpus says, what it cannot say, and what to test first>"\n' +
        "}\n"
    },
    {
      role: "user",
      content: `RUN METADATA:\n${JSON.stringify(runMeta, null, 2)}\n\n` +
        `SURVIVING PATHWAYS (${pathwaySummaries.length} of 1,223):\n` +
        JSON.stringify(pathwaySummaries, null, 2)
    }
  ];

  const res = await chat({ messages, tier: "frontier", temperature: 0.2, maxTokens: 16384 });
  const content = res.message?.content;
  const result = parseJsonLoose(content);

  return {
    pass: "synthesis",
    tier: res.tier,
    model: res.model,
    cost: res.cost,
    result: result || {},
    raw: content,
    timestamp: new Date().toISOString(),
  };
}
