// G0 v3 copy (discovery/schema/HANDOFF-2026-10-04.md T1 s1) of cureallaka@39073ee
// discovery/schema/g0/tools/v2lib.mjs (last changed dc84170). Adapted: the v2 run constants
// (registration, cap, seeds) are replaced by v3's; V2 and WORK_V2 stay as read-only inputs (staged
// edges, the F7 abstracts); the triple-check section at the end is new (brief §6 P1, P4, P5).
// The v2 sanitize/prompt/label helpers are kept unchanged and are not used by v3.
//
// v2lib.mjs -- shared constants and helpers for the G0 v2 fix pass (g0/REVIEW-2026-10-04.md,
// fixes 1-5). Everything v1 is untouched: v2 reads v1's grounding and caches, writes only under
// G0/v2/ (tracked) and work/g0/v2/ (gitignored text).
import fs from "node:fs";
import path from "node:path";
import { G0, V3, ROOT, WORK, FORMS, SCOPES, SPECIES_LABELS, DESIGN_LABELS, JUDGE_VERDICTS, fillTemplate, readJSONL, sha256 } from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";

export const V2 = path.join(G0, "v2");          // read-only input: v2/staged/
export const WORK_V2 = path.join(WORK, "v2");   // read-only input: v2 panel items (F7 abstracts)
export { V3 };
export const WORK_V3 = path.join(WORK, "v3");
export const REGISTRATION_V3 = "schema-g0-v3";
// v3 panel spend has its own ledger (V3/runs/panel/ledger.json, F5 prices); box A2 caps it at $25.
export const CAPS_V3 = { spendUsd: 25 };
export const SHUFFLE_SEEDS_V3 = { first: 20261005, repeat: 20261006 };
export const REPEAT_LEAD_FRACTION = 0.1;
const CAPS_V2 = { spendUsd: 20 }; // v2's value, kept only for the unused THRESHOLDS_V2 below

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

// ======================== G0 v3 triple check (brief §6 P1, P2, P4, P5, P6) ========================
export const TF_VERDICTS = ["FAITHFUL", "NOT_FAITHFUL", "CANNOT_DETERMINE"];
export const TF_PROBLEMS = ["NONE", "WRONG_DIRECTION", "WRONG_ENTITY", "RELATION_TOO_STRONG", "POLARITY_WRONG",
  "PERTURBATION_LOST", "SPECIES_WRONG", "FORM_WRONG", "NOT_IN_ABSTRACT", "OTHER"];
export const TF_STATES = ["TF_CLEARED", "TF_REJECTED", "TF_INSUFFICIENT", "TF_NO_ABSTRACT"];
export const STAGED_V2 = path.join(V2, "staged");                             // F2 (read-only)
export const ABSTRACTS_V2 = path.join(WORK_V2, "panel", "items-first.jsonl"); // F7 (read-only, gitignored)
export const JUDGE_PROMPT = path.join(V3, "panel-tf-judge-v1.txt");           // Appendix A
export const ARBITER_PROMPT = path.join(V3, "panel-tf-arbiter-v1.txt");       // Appendix A + B
export const CALIBRATION = path.join(V3, "calibration-tf-v1.jsonl");          // P3
export const CALIBRATION_SHA256 = "8ba862cdb2f0b971ba4653f3a22243a6ec25a544f712db68d1337f9ce8bb5f0e"; // P3 reuse (LF-normalised)
// P3 amendment 2: judged like every other item, left out of TF1-TF3.
export const UNSCORED = ["X-dd887b0c00", "X-36d46b0618"];
// P6 thresholds. TF3 names a corruption type whose catch rate is below two thirds; TF4 gates J1
// only; J2's kappa is reported, with a note when J2 abstained on more than 10 of the 48 items.
export const THRESHOLDS_TF = { TF1: 0.8, TF2: 0.9, TF3_min_fraction: 2 / 3, TF4_kappa_j1: 0.7, TF4_j2_abstain_note: 10, TF6_spend_usd: CAPS_V3.spendUsd };

// P2: item id = "X-" + first 10 hex of sha256("v3:" + edge_id, or the corruption key edge_id:TYPE).
export const tfItemId = (key) => "X-" + sha256("v3:" + key).slice(0, 10);

// F7: the first row per PMID (every row of a PMID carries the same title and abstract; T1 checked).
export function loadAbstracts(file = ABSTRACTS_V2) {
  const text = new Map();
  for (const r of readJSONL(file)) if (!text.has(String(r.pmid))) text.set(String(r.pmid), { title: r.title ?? "", abstract: r.abstract ?? "" });
  return text;
}
export const hasAbstract = (t) => !!(t && String(t.abstract ?? "").trim());

// P1: a label is the staged node's label, else its first names_seen, else the graph node's title.
const GRAPH_DIRS = { phenotype: "phenotypes", predisposition: "predispositions", circuit: "circuits", celltype: "celltypes",
  receptor: "receptors", pathway: "pathways", mechanism: "mechanisms", compound: "compounds", combination: "combinations",
  hypothesis: "hypotheses", experiment: "experiments", observation: "observations", readout: "readouts" };
export function graphTitle(id, root = ROOT) {
  const m = /^([a-z]+)\/(.+)$/.exec(String(id ?? ""));
  if (!m || !GRAPH_DIRS[m[1]]) return null;
  const f = path.join(root, "graph", GRAPH_DIRS[m[1]], `${m[2]}.md`);
  if (!fs.existsSync(f)) return null;
  const fm = /^---\r?\n([\s\S]*?)\r?\n---/.exec(fs.readFileSync(f, "utf8"));
  const t = fm && /^title:\s*(.+?)\s*$/m.exec(fm[1]);
  return t ? t[1].replace(/^["']|["']$/g, "") : null;
}
export function makeLabeler(nodes, titleOf = graphTitle) {
  const N = new Map(nodes.map((n) => [n.id, n]));
  return (id) => {
    const n = N.get(id);
    const l = (n && (n.label || (n.names_seen ?? [])[0])) || titleOf(id);
    if (!l) throw new Error(`P1: no label for node ${id}`);
    return l;
  };
}
// Amendment 2: clinical_form DISAGREE (the v2 judges disagreed) is not a form; it is shown as UNCLASSIFIABLE.
export const renderForm = (f) => (f === "DISAGREE" ? "UNCLASSIFIABLE" : f);
export function renderSlots(edge, label) {
  return {
    EDGE: `${label(edge.from_id)} —${edge.relation}→ ${label(edge.to_id)}`,
    POLARITY: edge.polarity, PERTURBATION: edge.perturbation,
    SPECIES: edge.labels?.species, FORM: renderForm(edge.labels?.clinical_form),
  };
}
// P3 corruption {field: [was, now]} applied to a copy of a staged edge.
export function applyCorruption(edge, corrupted) {
  const e = { ...edge };
  for (const [k, [, now]] of Object.entries(corrupted ?? {})) e[k] = now;
  return e;
}

// P4 prompts: the judge prompt is Appendix A, the arbiter prompt Appendix A + B. A filtered J2 is
// shown to the arbiter as ABSTAINED; an invalid quote is shown empty (its verdict is already CANNOT_DETERMINE).
export const buildTFJudgePrompt = (tpl, item) => fillTemplate(tpl, { TITLE: item.title, ABSTRACT: item.abstract, ...item.slots });
export const judgeJsonTF = (j) => JSON.stringify({ verdict: j.verdict, problem: j.problem ?? null, quote: j.quote_invalid ? "" : (j.quote ?? "") });
export const buildTFArbiterPrompt = (tpl, item, j1, j2) => fillTemplate(tpl, {
  TITLE: item.title, ABSTRACT: item.abstract, ...item.slots,
  J1_JSON: judgeJsonTF(j1), J2_JSON_OR_ABSTAINED: j2.filtered ? "ABSTAINED" : judgeJsonTF(j2),
});
export const unfilledSlots = (prompt) => String(prompt).match(/\{\{[A-Z0-9_]+\}\}/g) ?? [];

// P4 quote validation: a verdict counts only if its quote is empty or appears verbatim
// (whitespace-collapsed, case-sensitive) in the title or in the abstract.
export const collapseWs = (s) => String(s ?? "").replace(/\s+/g, " ").trim();
export function quoteValid(quote, title, abstract) {
  if (quote == null) return true;              // no quote given = empty
  if (typeof quote !== "string") return false; // not a sentence
  const q = collapseWs(quote);
  return !q || collapseWs(title).includes(q) || collapseWs(abstract).includes(q);
}
// One seat's parsed answer -> {verdict, problem, quote, quote_invalid, unparseable}. A verdict outside
// the enum is a parse failure (the caller retries once); a problem outside the enum is kept as null.
// An invalid quote makes the seat CANNOT_DETERMINE (problem null).
export function sanitizeTF(parsed, title, abstract) {
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed) || !TF_VERDICTS.includes(String(parsed.verdict ?? "")))
    return { verdict: "CANNOT_DETERMINE", problem: null, quote: "", quote_invalid: false, unparseable: true };
  const out = {
    verdict: parsed.verdict, problem: TF_PROBLEMS.includes(parsed.problem) ? parsed.problem : null,
    quote: typeof parsed.quote === "string" ? parsed.quote : "", quote_invalid: false, unparseable: false,
  };
  if (!quoteValid(parsed.quote, title, abstract)) Object.assign(out, { verdict: "CANNOT_DETERMINE", problem: null, quote_invalid: true });
  return out;
}

// P5 combination rule. j1/j2/arb are sanitized seat answers (an abstention is CANNOT_DETERMINE).
const isF = (j) => j?.verdict === "FAITHFUL";
const isNF = (j) => j?.verdict === "NOT_FAITHFUL";
export const needsArbiter = (j1, j2) => !((isF(j1) && isF(j2)) || (isNF(j1) && isNF(j2)));
export function combineTF(j1, j2, arb, loadBearing) {
  if (isF(j1) && isF(j2)) return { tf_state: "TF_CLEARED", tf_problem: null, arbiter_called: false };
  if (isNF(j1) && isNF(j2)) return { tf_state: "TF_REJECTED", tf_problem: j1.problem ?? null, arbiter_called: false };
  if (!arb) throw new Error("P5: this item needs the arbiter");
  if (isF(arb)) return { tf_state: loadBearing ? "TF_INSUFFICIENT" : "TF_CLEARED", tf_problem: null, arbiter_called: true };
  if (isNF(arb)) return { tf_state: "TF_REJECTED", tf_problem: arb.problem ?? null, arbiter_called: true };
  return { tf_state: "TF_INSUFFICIENT", tf_problem: null, arbiter_called: true };
}
