// v2lib.mjs -- shared constants and helpers for the G0 v2 fix pass (g0/REVIEW-2026-10-04.md,
// fixes 1-5). Everything v1 is untouched: v2 reads v1's grounding and caches, writes only under
// G0/v2/ (tracked) and work/g0/v2/ (gitignored text).
import path from "node:path";
import { G0, WORK, FORMS, SCOPES, SPECIES_LABELS, DESIGN_LABELS, JUDGE_VERDICTS, fillTemplate } from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";

export const V2 = path.join(G0, "v2");
export const WORK_V2 = path.join(WORK, "v2");
export const REGISTRATION_V2 = "schema-g0-v2";
// v2 panel spend has its own ledger; the cap covers v2 only. G0 total (v1 $5.53 + v2) stays
// inside box A2's $40.
// Amendment 1 (2026-10-04): raised from $15 to $20 so the items hit by empty transport
// responses can be re-judged; G0 total ($5.53 v1 + at most $20 v2) stays inside box A2's $40.
export const CAPS_V2 = { spendUsd: 20 };
export const SHUFFLE_SEEDS_V2 = { first: 20261005, repeat: 20261006 };
export const REPEAT_LEAD_FRACTION = 0.1;

export const CLAIM_TYPES = ["FINDING", "PROPOSAL", "BACKGROUND"];
export const PERTURBATIONS = ["BLOCKADE_OR_INHIBITION", "ACTIVATION_OR_AGONISM", "GENETIC_VARIANT",
  "HIGHER_LEVEL", "LOWER_LEVEL", "DRUG_GIVEN", "LESION_OR_STIMULATION", "NOT_APPLICABLE"];

// Pre-registered v2 thresholds. M1-M7 and M9 keep v1's meaning; M10/M11 are the hard set.
export const THRESHOLDS_V2 = {
  M1: 0.7, M2: 0.9, M3: 0.85, M4: 0.9, M5: 0.9,
  M6: { species: 0.9, scope: 0.85 },
  M7: { kappa: 0.8 },
  M9: { spendUsd: CAPS_V2.spendUsd },
  M10: 0.85, // hard negatives NOT cleared / hard negatives
  M11: 0.75, // hard positives CLEARED / hard positives
};

// v1 sanitize + the two new labels. An invalid quote still makes the verdict CANNOT_DETERMINE.
export function sanitizeVerdictV2(parsed, haystack) {
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed))
    return { verdict: "CANNOT_DETERMINE", quote: "", quote_invalid: false, unparseable: true };
  const v = String(parsed.verdict ?? "");
  if (!JUDGE_VERDICTS.includes(v))
    return { verdict: "CANNOT_DETERMINE", quote: "", quote_invalid: false, unparseable: true };
  const out = {
    verdict: v,
    quote: typeof parsed.quote === "string" ? parsed.quote : "",
    species: SPECIES_LABELS.includes(parsed.species) ? parsed.species : null,
    design: DESIGN_LABELS.includes(parsed.design) ? parsed.design : null,
    scope: SCOPES.includes(parsed.scope) ? parsed.scope : null,
    clinical_form: FORMS.includes(parsed.clinical_form) ? parsed.clinical_form : null,
    claim_type: CLAIM_TYPES.includes(parsed.claim_type) ? parsed.claim_type : null,
    perturbation: PERTURBATIONS.includes(parsed.perturbation) ? parsed.perturbation : null,
    reason: String(parsed.reason ?? "").slice(0, 200),
    unparseable: false,
    quote_invalid: false,
  };
  if (v !== "CANNOT_DETERMINE") {
    const q = out.quote.trim();
    if (!q || quoteInAbstract(q, haystack) === "ABSENT") { out.verdict = "CANNOT_DETERMINE"; out.quote_invalid = true; }
  }
  return out;
}

const judgeCoreV2 = (j) => ({
  verdict: j.verdict, quote: j.quote_invalid ? "" : (j.quote ?? ""),
  species: j.species, design: j.design, scope: j.scope, clinical_form: j.clinical_form,
  claim_type: j.claim_type, perturbation: j.perturbation, reason: j.reason,
});
export const entityOf = (item) => item.entity ?? "(none)";
export function buildJudgePromptV2(tpl, item) {
  return fillTemplate(tpl, { CLAIM: item.claim, ENTITY: entityOf(item), TITLE: item.title, ABSTRACT: item.abstract });
}
export function buildArbiterPromptV2(tpl, item, j1, j2) {
  return fillTemplate(tpl, {
    CLAIM: item.claim, ENTITY: entityOf(item), TITLE: item.title, ABSTRACT: item.abstract,
    J1: JSON.stringify(judgeCoreV2(j1)), J2: JSON.stringify(judgeCoreV2(j2)),
  });
}

// Label rule (v1's): the judges' value when they agree, else the arbiter's if it was called,
// else DISAGREE.
export const pickLabel = (field, j1, j2, arb, arbCalled) => {
  if (j1[field] != null && j1[field] === j2[field]) return j1[field];
  if (arbCalled && arb && arb[field] != null) return arb[field];
  return "DISAGREE";
};

// claim_type rule (pre-registered, conservative): FINDING only if every seat that labelled the
// item (J1, J2, and the arbiter when called) said FINDING; else BACKGROUND if any said
// BACKGROUND; else PROPOSAL. A seat with a null label counts as not-FINDING (PROPOSAL).
export function claimTypeFinal(j1, j2, arb, arbCalled) {
  const seats = [j1, j2].concat(arbCalled && arb ? [arb] : []);
  const labels = seats.map((s) => s?.claim_type ?? null);
  if (labels.every((l) => l === "FINDING")) return "FINDING";
  if (labels.some((l) => l === "BACKGROUND")) return "BACKGROUND";
  return "PROPOSAL";
}

// Relation/polarity convention (fix 3): FAILS_TO_TREAT is re-expressed as TREATS, so
// "fails to treat" and "treats, null result" become one edge key.
//   FAILS_TO_TREAT / SUPPORTS     -> TREATS / NULL_RESULT
//   FAILS_TO_TREAT / NULL_RESULT  -> TREATS / NULL_RESULT   (the v1 double negative)
//   FAILS_TO_TREAT / CONTRADICTS  -> TREATS / SUPPORTS
export function normaliseRelation(relation, polarity) {
  if (relation !== "FAILS_TO_TREAT") return { relation, polarity, normalised: false };
  if (polarity === "CONTRADICTS") return { relation: "TREATS", polarity: "SUPPORTS", normalised: true };
  return { relation: "TREATS", polarity: "NULL_RESULT", normalised: true };
}

export const DRUG_EFFECT_RELATIONS = new Set(["TREATS", "FAILS_TO_TREAT", "INDUCES", "CAUSES", "PREVENTS"]);
