#!/usr/bin/env node
// triage_tests.mjs — handoff T6 (2026-09-23): classify each claim's source-stated
// falsification test (`test` field, 697 of 697 claims carry one) into
//
//   corpus-answerable      the observation exists in cureallaka's own aggregates:
//                          dechallenge/rechallenge, onset/offset timing, dose or
//                          discontinuation state, phenotype co-report patterns,
//                          within-user self-report sequences — the kind of thing
//                          cureallaka's aggregates could answer without literature
//   literature-answerable  needs a trial/RCT/meta-analysis/occupancy/PET/imaging
//                          or registry result — answerable by literature search,
//                          not by this programme's corpus
//   experiment-only        needs a lab/experiment nobody here can run (lesion,
//                          optogenetics, receptor knockdown, microdialysis, …)
//   unclassified           no rule matched
//
// Rules are stated keyword regexes, applied to the test text, FIRST MATCH WINS
// in the order experiment-only -> corpus-answerable -> literature-answerable
// (experiment markers are the most specific, corpus markers the most concrete;
// literature is the fallback for anything with a study-type token). The four
// counts and the corpus-answerable list are written to
// runs/TEST-TRIAGE-2026-09-23.json; counts surfaced via status.mjs.
//
// Reuses the engine's own claim pooling (poolMechanismClaims over the same run
// dirs citation_pass.mjs used). Offline, deterministic, $0. HYPOTHESIS WING:
// triage of MODEL-STATED tests, not evidence; the corpus-answerable list is
// OE-answer prose (labels + enum values), never patient text (AGENTS.md rule 3).
//
//   node engine/tools/triage_tests.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { poolMechanismClaims } from "../lib/families.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");

const RUN_DIRS = (() => {
  const dir = path.join(WING, "engine", "runs");
  const out = [];
  for (const d of fs.readdirSync(dir).sort()) {
    if (d.startsWith("_")) continue;
    if (fs.existsSync(path.join(dir, d, "claims"))) out.push("engine/runs/" + d);
  }
  return out;
})();

// ---- stated keyword rules (FIRST MATCH WINS in this order) -----------------
// v2 (2026-09-24, after a word-census of the 542 unclassified v1 rows): the
// largest coherent class is the drug-challenge/response test ("if X antagonists
// failed to relieve…", 358 rows carry "would weaken/ed…"). Its observation —
// which drugs users report helping/worsening which symptom — is what
// cureallaka's intervention-direction/self-report aggregates answer
// (DESIGN §1: the atlas's dechallenge/rechallenge ledger and intervention
// directions), so a drug-class token routes to corpus-answerable AFTER the
// instrumentation check (an occupancy/PET/connectivity observation is not in
// anyone's self-report). Bare "withdrawal"/"reinstatement" is corpus timing
// state; "connectivity"/"target engagement" are instrumented measures.
const EXPERIMENT_ONLY_BODY =
  "knock[- ]?out|knock[- ]?down|optogenet|chemogenet|lesion|microdialysis|electrophysiolog|in vitro|in vivo|rodent|mice|mouse|\\brat\\b|primates|cell culture|post[- ]?mortem|immunostain|occupancy|imaging|interoception-locked|transcranial|tDCS|laser|assay|serum|plasma|blood level|genotyp|haplotype|polymorphism|biops|salivary|biomarker|profiling|cortisol|cytokine|interleukin|inflammatory marker|connectivity|coupling|target engagement|reactivity to (?:emotional|threat)|microneurography|skin[- ]conductance|pupillometr|(?:PET|SPECT|fMRI|EEG|EMG|TMS|CSF|DREADD)(?![a-z])";
const CORPUS_ANSWERABLE_BODY =
  "dechallenge|rechallenge|onset|offset|when (?:it|the|they) (?:start|stop|began)|first (?:week|days|dose)|withdrew|withdrawal timeline|discontinu|dose (?:reduction|reduce|cut|lower)|taper|stopped (?:the|their|taking)|after stop|self[- ]report|patient[- ]report|users (?:who|report|describe)|time (?:course|line|stamp)|time[- ]stamp|time of day|phase relationship|circadian driver|remission|resolve[sd]? (?:within|after)|hours|days|weeks|withdrawal|reinstatement|pharmacokinetic|(?:β|beta)[- ]?(?:adrenergic|blockade)|α2 agonists?|antagonist|partial agonist|agonist|modulator|potentiation|antipsychotic|antidepressant|ssri|snri|benzodiazepine|beta[- ]?blocker|propranolol|mirtazapine|trazodone|amantadine|bupropion|buspirone|clonidine|guanfacine|lamotrigine|ceftriaxone|gabapentinoid|gabaergic|gaba-a agonist|dopaminerg[a-z]*|serotonerg[a-z]*|noradrenerg[a-z]*|glutamaterg[a-z]*|dopamine (?:tone|levels?|availability|signaling|transmission)|\\bdopamine\\b|track(?:ed|s)? (?:tightly|strictly|with)|co-?var(?:y|ies|ied)|show(?:s|ed)? no (?:greater|difference|relationship|association)|show(?:s|ed)? (?:a |no )?(?:relationship|association) (?:with|between)|correlat\\w*";
// guards: (?<![a-z]) instead of \b so greek-letter alternatives (β-, α2) match.
// No trailing guard: stems (chemogenet, microdialysis) must match their
// inflections; acronym collision risk ("pet" inside "petrol") is handled by the
// acronym branch's own (?![a-z]).
const EXPERIMENT_ONLY_RE = new RegExp("(?<![a-z])(?:" + EXPERIMENT_ONLY_BODY + ")", "i");
const CORPUS_ANSWERABLE_RE = new RegExp("(?<![a-z])(?:" + CORPUS_ANSWERABLE_BODY + ")", "i");
const LITERATURE_ANSWERABLE_RE =
  /\b(trial|RCT|randomi[sz]ed|meta[- ]?analysis|systematic review|cohort|case[- ]?control|epidemiolog|prevalence|incidence|registry|guideline|literature|review (of|article)|double[- ]?blind|placebo)\b/i;

export function classifyTest(text) {
  const t = String(text || "");
  if (!t.trim()) return "unclassified";
  if (EXPERIMENT_ONLY_RE.test(t)) return "experiment-only";
  if (CORPUS_ANSWERABLE_RE.test(t)) return "corpus-answerable";
  if (LITERATURE_ANSWERABLE_RE.test(t)) return "literature-answerable";
  return "unclassified";
}

function main() {
  const pool = poolMechanismClaims(RUN_DIRS);
  const rows = [];
  for (const c of pool) {
    const cls = classifyTest(c.test);
    rows.push({
      family_hint: null, // joined below via the registry resolution used by citation_pass
      ask_id: c.ask_id, cell_id: c.cell_id, phase: c.phase, profile: c.profile,
      label: c.label, run: c.run, claim_index: c.ci,
      classification: cls,
      test_text: c.test ? String(c.test).slice(0, 300) : null,
    });
  }
  const counts = rows.reduce((m, r) => ((m[r.classification] = (m[r.classification] || 0) + 1), m), {});
  const corpus = rows.filter((r) => r.classification === "corpus-answerable");
  const doc = {
    lane: "HYPOTHESIS WING — triage of model-stated falsification tests (field `test`, verbatim from OE answers); keyword-rule classification, first match wins (rules in the tool header). Not evidence; the corpus-answerable list is OE-answer prose (labels/enum values), never patient text (AGENTS.md 3).",
    inputs: { claim_pool: "poolMechanismClaims over " + JSON.stringify(RUN_DIRS), claims: rows.length },
    keyword_rules: {
      order: "experiment-only -> corpus-answerable -> literature-answerable -> unclassified",
      experiment_only: EXPERIMENT_ONLY_RE.source,
      corpus_answerable: CORPUS_ANSWERABLE_RE.source,
      literature_answerable: LITERATURE_ANSWERABLE_RE.source,
    },
    counts,
    corpus_answerable: corpus,
  };
  const outPath = path.join(WING, "runs", "TEST-TRIAGE-2026-09-23.json");
  fs.writeFileSync(outPath, JSON.stringify(doc, null, 1) + "\n");
  console.log(JSON.stringify(counts));
  console.log("wrote", path.relative(WING, outPath));
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
