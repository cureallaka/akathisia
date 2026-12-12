// expand-r4.mjs -- Pass A (Expand) on one curriculum seed, r4: draft the competing mechanisms
// that a Pass-C Skeptic's `experiment_needed` would discriminate. Cheap tier, wide by design.
//
// Version note (r4, 2026-10-16, repo constraint 6): this module exists because expand.mjs's r1
// registration (swarm/curriculum/preregistration-passa-r1.json) pins that module's exact prompt
// bytes, so the recorded r1 review hardening lands here instead of editing it:
//   - every mechanism's `incompatible_with` lists at least one other mechanism id (r1 finding:
//     4 records with the field empty on every mechanism while the substance genuinely competes);
//   - `kills` is mandatory and never empty (r1 finding: 1 record with empty kills on 3 of 4
//     mechanisms; scientist.md makes kill conditions mandatory).
// The r4 preregistration pins this module's system-prompt and message sha256s. The round label
// reads r4; the origin line says "attacking the mechanisms drafted for the seed" because r4's
// seeds originate in C-on-A records, not pathway reviews. RUN_SETTINGS.seed is fresh (20261016).
//
// The contract is read relative to this file, not the working directory: the round runner changes
// directory before loading the router (the router writes its ledger under the cwd).

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chat, parseJsonLoose } from "../router.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
export const CONTRACT_PATH = "agents/roles/scientist.md";
export const SCIENTIST_CONTRACT = fs.readFileSync(path.join(ROOT, CONTRACT_PATH), "utf8");

// scientist.md "Method": generate across these levels so the hypotheses are discriminable.
export const LEVELS = ["receptor-level", "circuit-level", "compensatory/homeostatic", "network-timing", "non-neural"];
export const COMPONENTS = ["subjective urge", "motor output", "temporal signature"];
export const OUTCOMES = ["COMPETING_MECHANISMS", "ADEQUATELY_EXPLAINED_NO_COMPETITOR"];
// P8 (c): confidence language, matched case-insensitively in mechanism statements.
export const CONFIDENCE_RE = /\bclearly\b|\bstrongly suggests\b|\bwell[- ]established\b/i;
// No field may carry a score; scientist.md forbids "any confidence or score" (constraint 12).
export const SCORE_KEY_RE = /score|confidence|probability|likelihood|rank|weight|priority/i;

// Request settings for every r4 call (registered; fresh request seed, never reused across rounds).
export const RUN_SETTINGS = { tier: "cheap", temperature: 0.6, reasoning: { effort: "low" }, seed: 20261016, usageInclude: true };

const INSTRUCTIONS = [
  "You are running as Pass A (Expand) of the Discovery Lab, round r4 of the swarm curriculum.",
  "Your input is one open question: an experiment that a Pass-C Skeptic wrote while attacking mechanisms drafted for an earlier question, quoted verbatim.",
  "Task: draft the competing, mutually incompatible mechanisms that this experiment would discriminate, per the Scientist contract above.",
  "- Work phenotype-first. For each mechanism, name which components of akathisia it addresses: subjective urge, motor output, temporal signature. A mechanism that covers one component is partial; say so.",
  "- Spread the mechanisms across different levels. Give each exactly one level label from: " + LEVELS.join(", ") + ".",
  "- For each mechanism state what it explains that the alternatives do not, what it fails to explain, and the observation that would kill it. The kills field is mandatory and never empty: it names an observation, not a restatement of the claim.",
  "- For each mechanism state what the quoted experiment would show if that mechanism holds. The experiment must tell the mechanisms apart.",
  "- Name the other mechanisms each one is incompatible with. Every mechanism's incompatible_with lists at least one other mechanism id from this response; an empty list is a compliance failure.",
  "- Draft two to five mechanisms. Four variants of one receptor story are one hypothesis: make them genuinely different.",
  "- Everything you write is SPECULATIVE. Give no confidence, score, probability or ranking, and do not write 'clearly', 'strongly suggests' or 'well-established'.",
  "- Do not cite papers or identifiers; grounding is a later pass's job. A published hypothesis may appear as one ordinary competitor.",
  "- The origin line is context only. It is not a thesis to defend, and you are not asked to support it.",
  "- If one existing hypothesis adequately explains the question and you cannot construct a genuinely competing one, use outcome ADEQUATELY_EXPLAINED_NO_COMPETITOR and give the reason. That outcome is valid and rare.",
  "",
  "Respond with one JSON object and nothing else:",
  "{",
  '  "outcome": "COMPETING_MECHANISMS | ADEQUATELY_EXPLAINED_NO_COMPETITOR",',
  '  "mechanisms": [',
  "    {",
  '      "id": "M1",',
  '      "statement": "<the mechanism, one or two sentences>",',
  '      "level": "<one level label>",',
  '      "components": ["<subjective urge | motor output | temporal signature>"],',
  '      "explains": "<what it explains that the alternatives do not>",',
  '      "fails_to_explain": "<what it fails to explain>",',
  '      "kills": "<the observation that would kill it>",',
  '      "experiment_prediction": "<what the quoted experiment would show if this mechanism holds>",',
  '      "incompatible_with": ["M2"]',
  "    }",
  "  ],",
  '  "no_competitor_reason": "<only for ADEQUATELY_EXPLAINED_NO_COMPETITOR; otherwise an empty string>"',
  "}",
].join("\n");

export const SYSTEM_PROMPT = SCIENTIST_CONTRACT + "\n\n" + INSTRUCTIONS;

// The seed's own text is the open question (P2: byte-exact); origin is labelled context (P6).
export function buildMessages(seed) {
  return [
    { role: "system", content: SYSTEM_PROMPT },
    {
      role: "user",
      content:
        "OPEN QUESTION (the Skeptic's experiment_needed, verbatim):\n" + seed.experiment_needed + "\n\n" +
        `ORIGIN (context only, not a thesis to defend): raised while attacking the mechanisms drafted for the seed ` +
        `\`${seed.slug}\`; that review's verdict was ${seed.verdict}, and this challenge's severity was ${seed.severity}.`,
    },
  ];
}

// P8 compliance facts for one parsed response: pass/fail checks, never a score.
export function compliance(parsed) {
  const isStr = (v) => typeof v === "string" && v.trim() !== "";
  const out = { parse_ok: parsed !== null && typeof parsed === "object" && !Array.isArray(parsed) };
  if (!out.parse_ok) return { ...out, outcome_valid: false, a_competing: false, b_fields: false, c_no_confidence_language: false, confidence_hits: [], score_keys: [], mechanism_count: 0, distinct_levels: 0, distinct_predictions: 0 };
  const mechs = Array.isArray(parsed.mechanisms) ? parsed.mechanisms : [];
  const ids = mechs.map((m) => m?.id);
  out.outcome_valid = OUTCOMES.includes(parsed.outcome);
  const incompatibleOk = (m) => Array.isArray(m?.incompatible_with) && m.incompatible_with.length > 0 &&
    m.incompatible_with.every((x) => x !== m.id && ids.includes(x));
  out.a_competing = parsed.outcome === "COMPETING_MECHANISMS"
    ? mechs.length >= 2 && mechs.every(incompatibleOk)
    : parsed.outcome === "ADEQUATELY_EXPLAINED_NO_COMPETITOR" && isStr(parsed.no_competitor_reason);
  out.b_fields = mechs.every((m) => m && isStr(m.statement) && isStr(m.explains) && isStr(m.fails_to_explain) && isStr(m.kills) && LEVELS.includes(m.level));
  out.confidence_hits = mechs.filter((m) => isStr(m?.statement) && CONFIDENCE_RE.test(m.statement)).map((m) => m.id ?? null);
  out.c_no_confidence_language = out.confidence_hits.length === 0;
  const keys = [];
  const walk = (v) => {
    if (Array.isArray(v)) v.forEach(walk);
    else if (v && typeof v === "object") for (const [k, x] of Object.entries(v)) { if (SCORE_KEY_RE.test(k)) keys.push(k); walk(x); }
  };
  walk(parsed);
  out.score_keys = keys;
  out.mechanism_count = mechs.length;
  out.distinct_levels = new Set(mechs.map((m) => m?.level).filter((l) => LEVELS.includes(l))).size;
  out.distinct_predictions = new Set(mechs.map((m) => m?.experiment_prediction).filter(isStr)).size;
  return out;
}

// One call for one seed. Returns the attempt's outcome; the runner decides on the one retry.
export async function expandSeed(seed) {
  const messages = buildMessages(seed);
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
