// derive_targets.mjs -- T2 step 1: derive the pre-registered target set and write rules_v1.json.
// NO NETWORK. Local derivation only, from (a) the WP-1 anchors (FINDINGS.md §2) and (b) akapath's
// persistent-priority records read at the pinned sha (COMMON RULES rule 1).
//
// Recreate the pinned input from discovery/fingerprint/ (read-only on akapath; writes only inside
// scratch/, gitignored):
//   mkdir -p scratch/akapath-pin && git -C ../../../akapath archive a2bf0a41 pathways/ | tar -x -C scratch/akapath-pin
//   git -C ../../../akapath show a2bf0a41:runs/falsify-2026-09-23/verdicts.json > scratch/akapath-verdicts.json
// Then: node repurposing/derive_targets.mjs
//
// Output carries no wall-clock timestamp (COMMON RULES rule 8): an unchanged rerun is byte-identical.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(fileURLToPath(new URL(".", import.meta.url)), "..");
const AKAPATH_PIN = "a2bf0a41220ae36e4d2fb513bada9001f45e7540";
const PATHWAYS = process.env.AKA_AKAPATH_PATHWAYS ?? path.join(ROOT, "scratch/akapath-pin/pathways");
const VERDICTS = process.env.AKA_AKAPATH_VERDICTS ?? path.join(ROOT, "scratch/akapath-verdicts.json");

// ---------------------------------------------------------------------------
// (a) WP-1 anchors. Receptor labels come from FINDINGS.md §2 (the anchor-verification table);
// the label -> HGNC gene symbol step is a mechanical name crosswalk, not a new claim.
// `axis` is the WP-1 relative-to-base read in FINDINGS.md §3, verbatim in category form; null
// where §3 assigns no axis to that anchor (never guessed).
// GABA-A is written "α/β/γ" in §2 with no subunit genes; the conservative reading is the
// canonical benzodiazepine-site trio (GABRA1/GABRB2/GABRG2) -- model judgement (Claude Opus 5).
// ---------------------------------------------------------------------------
const WP1_ANCHORS = {
  ADRB1:   { findings_label: "ADRB1 (beta-blockade)", drugs: ["propranolol"], axis: "beta_blockade_at_or_slightly_above_base" },
  ADRB2:   { findings_label: "ADRB2 (beta-blockade)", drugs: ["propranolol"], axis: "beta_blockade_at_or_slightly_above_base" },
  GABRA1:  { findings_label: "GABA-A (alpha subunit)", drugs: ["alprazolam", "diazepam", "clonazepam", "lorazepam"], axis: "gabaergic_sedation_above_base" },
  GABRB2:  { findings_label: "GABA-A (beta subunit)", drugs: ["alprazolam", "diazepam", "clonazepam", "lorazepam"], axis: "gabaergic_sedation_above_base" },
  GABRG2:  { findings_label: "GABA-A (gamma subunit)", drugs: ["alprazolam", "diazepam", "clonazepam", "lorazepam"], axis: "gabaergic_sedation_above_base" },
  CACNA2D1:{ findings_label: "CACNA2D1 (alpha2delta-1)", drugs: ["gabapentin", "pregabalin"], axis: "alpha2delta_at_base" },
  CACNA2D2:{ findings_label: "CACNA2D2 (alpha2delta-2)", drugs: ["pregabalin"], axis: "alpha2delta_at_base" },
  HTR2A:   { findings_label: "5-HT2A", drugs: ["mirtazapine", "trazodone", "quetiapine", "hydroxyzine"], axis: "serotonergic_gain_below_base" },
  HTR2C:   { findings_label: "5-HT2C", drugs: ["mirtazapine"], axis: "serotonergic_gain_below_base" },
  HTR1A:   { findings_label: "5-HT1A", drugs: ["trazodone", "cannabidiol"], axis: null },
  SLC6A4:  { findings_label: "SERT", drugs: ["trazodone"], axis: null },
  ADRA2A:  { findings_label: "alpha2A", drugs: ["mirtazapine", "clonidine"], axis: null },
  ADRA2B:  { findings_label: "alpha2B", drugs: ["clonidine"], axis: null },
  ADRA2C:  { findings_label: "alpha2C", drugs: ["mirtazapine"], axis: null },
  ADRA1A:  { findings_label: "alpha1A", drugs: ["quetiapine"], axis: null },
  HRH1:    { findings_label: "H1", drugs: ["mirtazapine", "quetiapine", "diphenhydramine", "hydroxyzine", "benztropine"], axis: "h1_sedation_above_base" },
  CHRM1:   { findings_label: "M1", drugs: ["diphenhydramine", "benztropine"], axis: "antimuscarinic_at_base_opposite_to_registration" },
  CHRM3:   { findings_label: "M3", drugs: ["benztropine"], axis: "antimuscarinic_at_base_opposite_to_registration" },
  SLC6A3:  { findings_label: "DAT", drugs: ["benztropine"], axis: null },
  DRD2:    { findings_label: "D2", drugs: ["quetiapine"], axis: null },
  MTNR1A:  { findings_label: "MT1", drugs: ["melatonin"], axis: null },
  MTNR1B:  { findings_label: "MT2", drugs: ["melatonin"], axis: null },
  CNR1:    { findings_label: "CB1", drugs: ["cannabidiol"], axis: null },
  CNR2:    { findings_label: "CB2", drugs: ["cannabidiol"], axis: null },
};

// akapath `direction` -> ChEMBL `action_type` values that MATCH (brief T2 step 1).
const DIRECTION_MAP = {
  agonist: ["AGONIST", "PARTIAL AGONIST", "POSITIVE ALLOSTERIC MODULATOR"],
  partial_agonist: ["AGONIST", "PARTIAL AGONIST", "POSITIVE ALLOSTERIC MODULATOR"],
  antagonist: ["ANTAGONIST", "INVERSE AGONIST", "NEGATIVE ALLOSTERIC MODULATOR", "BLOCKER"],
  inverse_agonist: ["ANTAGONIST", "INVERSE AGONIST", "NEGATIVE ALLOSTERIC MODULATOR", "BLOCKER"],
  positive_allosteric_modulator: ["POSITIVE ALLOSTERIC MODULATOR"],
  negative_allosteric_modulator: ["NEGATIVE ALLOSTERIC MODULATOR"],
  enzyme_inhibitor: ["INHIBITOR"],
  reuptake_inhibitor: ["INHIBITOR"],
  transporter_inhibitor: ["INHIBITOR"],
  ion_channel_blocker: ["BLOCKER", "INHIBITOR"],
  ion_channel_opener: ["OPENER", "ACTIVATOR"],
};

// CNS MPO (Wager et al. 2010), six components from ChEMBL molecule_properties.
// A desirability score, NOT a measurement of brain penetration. Missing property -> null score.
const CNS_MPO = {
  label: "a physicochemical desirability score for CNS drugs, not a measurement of brain penetration",
  reference: "Wager et al. 2010 (six desirability components)",
  components: {
    cx_logp:     { one_at_or_below: 3,  zero_at_or_above: 5 },
    cx_logd:     { one_at_or_below: 2,  zero_at_or_above: 4 },
    mw_freebase: { one_at_or_below: 360, zero_at_or_above: 500 },
    psa:         { one_between: [40, 90], zero_at_or_below: 20, zero_at_or_above: 120 },
    hbd:         { one_at_or_below: 0.5, zero_at_or_above: 3.5 },
    cx_most_bpka:{ one_at_or_below: 8,  zero_at_or_above: 10 },
  },
  interpolation: "linear between the break-points",
  range: [0, 6],
  missing_property: "score is null; never imputed",
};

// SECOND REGISTRATION (COMMON RULES rule 9: a rule change gets a new id; both are reported).
// The brief's CNS MPO needs ChEMBL molecule_properties cx_logp, cx_logd and cx_most_bpka. The
// ChEMBL API on 2026-09-28 no longer returns any of them (verified: CHEMBL54 molecule_properties
// carries alogp, mw_freebase, psa, hbd, hba, rtb, qed_weighted … and no cx_* field), so the
// six-component score above is `null` for every molecule — never imputed. This four-component
// surrogate is computed from the properties the API does return, reported ALONGSIDE the null
// six-component score, and never called CNS MPO. alogp is a different descriptor from cLogP.
const CNS_MPO_4C = {
  registration_id: "akafp-T2-cns-likeness-4c-v1",
  label: "a four-component physicochemical CNS-likeness score computed from the ChEMBL properties that remain available; NOT the Wager six-component CNS MPO, and not a measurement of brain penetration",
  reason_for_second_registration: "cx_logp, cx_logd and cx_most_bpka are absent from the ChEMBL API response as of 2026-09-28, so the pre-registered six-component score is null for every molecule",
  components: {
    alogp:       { one_at_or_below: 3,  zero_at_or_above: 5, note: "alogp stands in for cLogP; a different descriptor, not equivalent" },
    mw_freebase: { one_at_or_below: 360, zero_at_or_above: 500 },
    psa:         { one_between: [40, 90], zero_at_or_below: 20, zero_at_or_above: 120 },
    hbd:         { one_at_or_below: 0.5, zero_at_or_above: 3.5 },
  },
  range: [0, 4],
  missing_property: "score is null; never imputed",
  peripheral_partner_thresholds: {
    note: "the pre-registered partner rule's 0-6 thresholds (>= 4 central, < 3 peripheral) scaled to this 0-4 range by the same fraction",
    central_at_or_above: +(4 * 4 / 6).toFixed(3),
    peripheral_below: +(3 * 4 / 6).toFixed(3),
  },
};

const SYMBOL_RE = /^[A-Z][A-Z0-9]{1,9}$/;

// ---------------------------------------------------------------------------
// (b) akapath persistent-priority records: withdrawal.effect >= 2 AND chronic.effect >= 2.
// ---------------------------------------------------------------------------
const files = fs.readdirSync(PATHWAYS).filter((f) => f.endsWith(".json")).sort();
const verdictBySlug = new Map();
for (const item of JSON.parse(fs.readFileSync(VERDICTS, "utf8")).items) verdictBySlug.set(item.slug, item.verdict);

const bySymbol = new Map();
let persistentPriority = 0, skippedSymbols = new Map();
for (const f of files) {
  const rec = JSON.parse(fs.readFileSync(path.join(PATHWAYS, f), "utf8"));
  const w = rec.phenotype_ratings?.withdrawal?.effect, c = rec.phenotype_ratings?.chronic?.effect;
  if (!(typeof w === "number" && w >= 2 && typeof c === "number" && c >= 2)) continue;
  persistentPriority++;
  for (const t of rec.targets ?? []) {
    const sym = t.symbol;
    if (typeof sym !== "string") continue;
    if (!SYMBOL_RE.test(sym)) { skippedSymbols.set(sym, (skippedSymbols.get(sym) ?? 0) + 1); continue; }
    if (!bySymbol.has(sym)) bySymbol.set(sym, { slugs: new Map(), directions: new Set(), uniprot_hints: new Set() });
    const e = bySymbol.get(sym);
    e.slugs.set(rec.slug, verdictBySlug.get(rec.slug) ?? "not_falsified");
    if (t.direction) e.directions.add(t.direction);
    if (t.uniprot) e.uniprot_hints.add(t.uniprot);
  }
}

const targets = [];
for (const [symbol, e] of [...bySymbol.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
  const isAnchor = Object.hasOwn(WP1_ANCHORS, symbol);
  const n = e.slugs.size;
  if (!(n >= 2 || (n === 1 && isAnchor))) continue;
  targets.push({ symbol, source: isAnchor ? "wp1_anchor+akapath" : "akapath",
    n_persistent_priority_records: n,
    akapath_slugs: Object.fromEntries([...e.slugs.entries()].sort()),
    proposed_directions: [...e.directions].sort(),
    akapath_uniprot_hints: [...e.uniprot_hints].sort(),
    wp1_axis: isAnchor ? WP1_ANCHORS[symbol].axis : null,
    wp1_findings_label: isAnchor ? WP1_ANCHORS[symbol].findings_label : null });
}
for (const [symbol, a] of Object.entries(WP1_ANCHORS)) {
  if (targets.some((t) => t.symbol === symbol)) continue;
  targets.push({ symbol, source: "wp1_anchor", n_persistent_priority_records: bySymbol.get(symbol)?.slugs.size ?? 0,
    akapath_slugs: {}, proposed_directions: [], akapath_uniprot_hints: [],
    wp1_axis: a.axis, wp1_findings_label: a.findings_label });
}
targets.sort((a, b) => a.symbol.localeCompare(b.symbol));

const rules = {
  schema: "akafp-repurposing-rules/v1",
  registration_id: "akafp-T2-repurposing-ledger-v1",
  pre_registered: "target set, direction map, CNS MPO formula and peripheral-partner rule are fixed by this file; it is committed before the first ledger request (COMMON RULES rule 9)",
  purpose: "Hypothesis-generation only: which existing molecules act at targets the program's persistent-priority hypotheses name, in the proposed direction. No ranking, no treatment claim.",
  inputs: {
    akapath_pin: AKAPATH_PIN,
    akapath_pathway_files_read: files.length,
    akapath_persistent_priority_rule: "phenotype_ratings.withdrawal.effect >= 2 AND phenotype_ratings.chronic.effect >= 2",
    akapath_persistent_priority_records: persistentPriority,
    akapath_pass_c_verdicts: "runs/falsify-2026-09-23/verdicts.json at the pin (50 items); slugs absent from it are recorded as not_falsified",
    wp1_anchor_source: "akafp FINDINGS.md §2 anchor-verification table; axis labels from FINDINGS.md §3",
  },
  target_selection_rule: "symbol matches /^[A-Z][A-Z0-9]{1,9}$/ AND (named by >= 2 persistent-priority records OR named by 1 such record and it is a WP-1 anchor); every WP-1 anchor is also included",
  direction_map: DIRECTION_MAP,
  direction_match_values: ["match", "opposite", "other", "unmapped"],
  // The match map above is the brief's; the brief leaves the opposite/other split to the builder,
  // so it is fixed here, before the first request: an action_type in the action class opposite to
  // every proposed direction's class is `opposite`; an action_type in neither class is `other`.
  action_classes: {
    agonist_like: ["AGONIST", "PARTIAL AGONIST", "POSITIVE ALLOSTERIC MODULATOR", "OPENER", "ACTIVATOR"],
    antagonist_like: ["ANTAGONIST", "INVERSE AGONIST", "NEGATIVE ALLOSTERIC MODULATOR", "BLOCKER", "INHIBITOR"],
  },
  cns_mpo: CNS_MPO,
  cns_likeness_4c: CNS_MPO_4C,
  peripheral_partner_rule: "for a target with >= 1 match-direction molecule of CNS MPO >= 4, list molecules at the SAME target with the opposite action, max_phase 4 and CNS MPO < 3 as peripheral_partner_candidates (the KarXT shape, mechanical)",
  corpus_join_rule: "four-class counts from cureallaka data/processed/aggregates/interventions.json only when compound_label.toLowerCase() equals an intervention key exactly; else unmapped. No fuzzy matching.",
  no_ranking: "rows are sorted by compound label within a target section; no score orders them, no row is recommended",
  budgets: { uniprot_requests_max: 150, chembl_requests_max: 760, host_gap_ms: 1000, retries_max: 4, retry_on: ["5xx", "429"] },
  counts: {
    targets_total: targets.length,
    targets_wp1_anchor_only: targets.filter((t) => t.source === "wp1_anchor").length,
    targets_wp1_anchor_and_akapath: targets.filter((t) => t.source === "wp1_anchor+akapath").length,
    targets_akapath_only: targets.filter((t) => t.source === "akapath").length,
    symbols_seen_in_persistent_priority_records: bySymbol.size,
    non_symbol_like_target_strings_skipped: [...skippedSymbols.values()].reduce((a, b) => a + b, 0),
  },
  targets,
};

fs.mkdirSync(path.join(ROOT, "repurposing"), { recursive: true });
fs.writeFileSync(path.join(ROOT, "repurposing/rules_v1.json"), JSON.stringify(rules, null, 2) + "\n");
console.log(JSON.stringify(rules.counts, null, 2));
console.log("persistent_priority_records=" + persistentPriority + " of " + files.length);
console.log("written repurposing/rules_v1.json");
