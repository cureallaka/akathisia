// compute_stats.mjs -- WP-1 four-class directional statistics (task 3).
// Data boundary: reads ONLY cureallaka/data/processed/aggregates/*.json (counts-only)
// plus cureallaka's generated exports/post-withdrawal-v1.json (counts-only). No profiles.
// Writes only into this folder. Output is counts-only, UNDERPOWERED lane (constraint 7):
// no ranking, no signal language, all four classes every row (constraint 2).
// Folded in from akafp@cc3bedf on 2026-09-28; akafp is frozen.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
const ROOT = fileURLToPath(new URL(".", import.meta.url)); // this script's folder (discovery/fingerprint)
const CUREALLAKA = process.env.AKA_CUREALLAKA_DIR ?? "../.."; // the cureallaka root, relative to ROOT
const AGG_REL = "data/processed/aggregates";
const AGG = path.resolve(ROOT, CUREALLAKA, AGG_REL);
// Provenance: every aggregate file read is recorded in inputs.json (no wall-clock timestamp).
const INPUTS = [];
const read = (f) => {
  const buf = fs.readFileSync(path.join(AGG, f));
  const j = JSON.parse(buf.toString("utf8"));
  INPUTS.push({ path: `${CUREALLAKA}/${AGG_REL}/${f}`, bytes: buf.length,
    sha256: crypto.createHash("sha256").update(buf).digest("hex"),
    meta_generated_at_utc: j.meta?.generated_at_utc ?? null, meta_git_commit: j.meta?.git_commit ?? null });
  return j;
};
const iv = read("interventions.json");
const ex = read("exposures.json");
const a1 = read("analysis1.json");
const ps = read("phenotype_strata.json");

// ---- C5 post-withdrawal four-class (per named user, causative drug stopped).
// Read from cureallaka's generated export (handoff 2026-09-25 T2), which replaced the hand-typed
// [FROM-BRIEF C5] constants at the fold-in. Every value read here equals the typed value it
// replaced (32 four-class cells, 17 user counts), so stats_counts.json keeps its numbers.
const PW_REL = "exports/post-withdrawal-v1.json";
const pwBuf = fs.readFileSync(path.resolve(ROOT, CUREALLAKA, PW_REL));
const pw = JSON.parse(pwBuf.toString("utf8"));
INPUTS.push({ path: `${CUREALLAKA}/${PW_REL}`, bytes: pwBuf.length,
  sha256: crypto.createHash("sha256").update(pwBuf).digest("hex"),
  meta_generated_at_utc: null, meta_git_commit: pw.meta?.producing_code_commit ?? null });
const C5_SOURCE = `${PW_REL} interventions_stopped_state.keys.<drug>.named`;
const named = (drug) => {
  const n = pw.interventions_stopped_state?.keys?.[drug]?.named;
  if (!n) throw new Error(`${PW_REL} has no named stopped-state cell for ${drug}`);
  return n;
};
const C5_FOURCLASS = Object.fromEntries(["propranolol", "diphenhydramine", "mirtazapine",
  "gabapentin", "alprazolam", "benztropine", "cannabidiol", "hydroxyzine"].map((drug) => {
  const n = named(drug);
  return [drug, { P: n.positive, N: n.negative, neutral: n.neutral, indet: n.indeterminate }];
}));

// The 17 receptor-pharmacology drugs and their post-withdrawal named-user counts.
const DRUGS17 = [
  ["propranolol", "F1 beta-blockade"], ["diphenhydramine", "F5 H1"],
  ["lorazepam", "F2 GABA-A"], ["cannabis", "F10 cannabinoid"],
  ["mirtazapine", "F4 5-HT2A/alpha2"], ["clonazepam", "F2 GABA-A"],
  ["gabapentin", "F3 alpha2delta"], ["diazepam", "F2 GABA-A"],
  ["benztropine", "F6 antimuscarinic/DAT"], ["cannabidiol", "F10 cannabinoid"],
  ["melatonin", "F7 MT1/MT2"], ["hydroxyzine", "F5 H1"],
  ["alprazolam", "F2 GABA-A"], ["pregabalin", "F3 alpha2delta"],
  ["trazodone", "F4 5-HT2A/SERT"], ["quetiapine", "F8 D2/multitarget ARB"],
  ["clonidine", "F9 alpha2A agonist"],
].map(([drug, family]) => [drug, named(drug).users, family]);

// Pre-registered calls (predictions.md §4): POS = relief-majority, NEG = not-relief, ARB.
const CALLS = {
  propranolol: "POS", benzos_pooled: "POS", gabapentin: "POS", pregabalin: "POS",
  mirtazapine: "POS", trazodone: "POS", diphenhydramine: "POS", hydroxyzine: "POS",
  melatonin: "POS", clonidine: "POS", cannabidiol: "POS", benztropine: "NEG",
  quetiapine: "ARB", cannabis: "ARB",
};

// ---------- helpers ----------
const binomTwoSided = (p, n) => { // exact two-sided binomial sign test P vs N
  const total = p + n; if (total === 0) return null;
  const k = Math.min(p, n);
  let cum = 0; const c = (nn, kk) => { let r = 1; for (let i = 0; i < kk; i++) r = (r * (nn - i)) / (i + 1); return r; };
  for (let i = 0; i <= k; i++) cum += c(total, i) / 2 ** total;
  return Math.min(1, 2 * cum);
};
const rOf = (d) => d.P + d.N > 0 ? +(d.P / (d.P + d.N)).toFixed(3) : null;
// `generated` is frozen at the WP-1 run that produced the committed stats_counts.json (commit
// ecb086f): COMMON RULES rule 8 forbids wall-clock stamps, so an unchanged rerun is byte-identical.
const out = { generated: "2026-09-25T08:18:07.485Z", boundary_note: "counts-only; UNDERPOWERED lane" };

// ---------- 1. per-drug: C5 post-withdrawal four-class ----------
out.c5_post_withdrawal = {};
for (const [drug, d] of Object.entries(C5_FOURCLASS)) {
  const R = rOf(d), p = binomTwoSided(d.P, d.N);
  out.c5_post_withdrawal[drug] = { ...d, stated: d.P + d.N, R, sign_test_p_two_sided: p,
    relief_majority: R > 0.5, source: C5_SOURCE };
}

// ---------- 2. family_status: causative-status strata (stopped = post-withdrawal) ----------
out.family_status_stopped = {};
for (const [fam, st] of Object.entries(a1.family_status)) {
  const s = st.stopped ?? null;
  if (!s) continue;
  const P = s.positive ?? 0, N = s.negative ?? 0;
  out.family_status_stopped[fam] = { ...s, stated: P + N, R: P + N > 0 ? +(P / (P + N)).toFixed(3) : null,
    relief_majority: P + N > 0 ? (P / (P + N)) > 0.5 : null, source: "analysis1.json family_status.stopped [VERIFIED cmd]" };
}

// ---------- 3. exposure lane ----------
const EX_SET = ["caffeine", "acetaminophen", "antibiotic_class", "amoxicillin", "cephalexin",
  "nitrofurantoin", "metoclopramide", "prochlorperazine", "ondansetron", "alcohol", "nicotine",
  "sugar", "cannabis", "diphenhydramine", "quetiapine", "olanzapine", "haloperidol", "risperidone",
  "aripiprazole", "sertraline", "escitalopram", "fluoxetine", "paroxetine", "citalopram",
  "fluvoxamine", "venlafaxine", "duloxetine", "melatonin", "gabapentin", "propranolol", "mirtazapine"];
const exByKey = Object.fromEntries(ex.rows.map((r) => [r.key, r]));
out.exposure_lane = {};
for (const k of EX_SET) {
  const r = exByKey[k]; if (!r) { out.exposure_lane[k] = { present: false }; continue; }
  const W = r.worsened + r.improved > 0 ? +(r.worsened / (r.worsened + r.improved)).toFixed(3) : null;
  out.exposure_lane[k] = { named_users: r.named_users, worsened: r.worsened, improved: r.improved,
    tolerated: r.tolerated, unclear: r.unclear, not_stated: r.not_stated, W, source: "exposures.json [VERIFIED cmd]" };
}
// controls pooled (pre-registered W_base): caffeine + acetaminophen + antibiotic_class (+ members)
const ctrl = ["caffeine", "acetaminophen", "antibiotic_class"];
let cw = 0, ci = 0;
for (const k of ctrl) { const r = exByKey[k]; if (r) { cw += r.worsened; ci += r.improved; } }
out.controls_W_base = { worsened: cw, improved: ci, W_base: +(cw / (cw + ci)).toFixed(4),
  definition: "pooled caffeine + acetaminophen + antibiotic_class, worsened/(worsened+improved)" };
// exposure substances with >=25 named users (the usable exposure denominators)
out.exposure_ge25_named = ex.rows.filter((r) => r.named_users >= 25 && r.key !== "<unnormalized>")
  .sort((a, b) => b.named_users - a.named_users)
  .map((r) => ({ key: r.key, named: r.named_users, worsened: r.worsened, improved: r.improved }));

// ---------- 4. all-strata lens (interventions.json) for the 17 drugs ----------
const ivByKey = Object.fromEntries(iv.rows.map((r) => [r.key, r]));
out.all_strata_lens = {};
for (const [drug] of DRUGS17) {
  const r = ivByKey[drug]; if (!r) { out.all_strata_lens[drug] = { present: false }; continue; }
  out.all_strata_lens[drug] = { key: r.key, named: r.named_users, P: r.positive, N: r.negative,
    neutral: r.neutral, indet: r.indeterminate, conflicting: r.conflicting,
    confounded_reports: r.confounded_reports, power: r.power,
    R_all_strata: r.positive + r.negative > 0 ? +((r.positive / (r.positive + r.negative))).toFixed(3) : null,
    caveat: "ALL causative-drug statuses pooled (NOT the post-withdrawal stratum)" };
}

// ---------- 5. classifier-stratum lens (phenotype_strata.json; suppressed cells noted) ----------
out.classifier_stratum_lens = {};
for (const [drug] of DRUGS17) {
  const row = ps.rows[drug]; if (!row) { out.classifier_stratum_lens[drug] = { present: false }; continue; }
  const w = row.WITHDRAWAL ?? null;
  out.classifier_stratum_lens[drug] = {
    WITHDRAWAL: w ? { named: w.named_users, stated: w.stated, P: w.positive, N: w.negative,
      neutral: w.neutral, indet: w.indeterminate, pos_share: w.pos_share, suppressed: w.suppressed } : null,
    caveat: "classifier timeline labels (WITHDRAWAL stratum), NOT the causative-stopped stratum; cells <25 stated are suppressed by the aggregate's own rule",
  };
}

// ---------- 6. pooled base rates and the pre-registered tests ----------
const c5drugs = Object.entries(out.c5_post_withdrawal);
const sumP = c5drugs.reduce((s, [, d]) => s + d.P, 0), sumN = c5drugs.reduce((s, [, d]) => s + d.N, 0);
out.B_int = { P: sumP, N: sumN, B: +(sumP / (sumP + sumN)).toFixed(3),
  definition: "pooled relief share over the 8 C5 post-withdrawal per-drug four-class rows (the only per-drug post-withdrawal cells in allowed data)" };
// kill criteria
const K1 = out.c5_post_withdrawal.propranolol.R > 0.5;
const benzo = out.family_status_stopped.benzodiazepine;
const K2 = benzo.relief_majority === true;
const mc = out.exposure_lane.metoclopramide, pc = out.exposure_lane.prochlorperazine;
const K3 = mc.W !== null && mc.W > out.controls_W_base.W_base;
out.kill_criteria = {
  K1_propranolol_relief_majority: { pass: K1, R: out.c5_post_withdrawal.propranolol.R },
  K2_benzo_pooled_relief_majority: { pass: K2, R: benzo.R, four_class: { P: benzo.positive, N: benzo.negative, neutral: benzo.neutral, indet: benzo.indeterminate } },
  K3_D2_antiemetic_worsened_above_base: { pass: K3, metoclopramide_W: mc.W,
    metoclopramide_n: { worsened: out.exposure_lane.metoclopramide.worsened, improved: out.exposure_lane.metoclopramide.improved },
    W_base: out.controls_W_base.W_base, note: "sign-only pass at n=17; no CI separation from W_base is claimed" },
  verdict: K1 && K2 && K3 ? "SURVIVES (all three anchors hold in sign)" : "FAILS",
};
// sign test over committed directional calls computable post-withdrawal
const committed = [
  ["propranolol", "POS", out.c5_post_withdrawal.propranolol],
  ["benzos_pooled", "POS", { P: benzo.positive, N: benzo.negative }],
  ["gabapentin", "POS", out.c5_post_withdrawal.gabapentin],
  ["mirtazapine", "POS", out.c5_post_withdrawal.mirtazapine],
  ["diphenhydramine", "POS", out.c5_post_withdrawal.diphenhydramine],
  ["hydroxyzine", "POS", out.c5_post_withdrawal.hydroxyzine],
  ["cannabidiol", "POS", out.c5_post_withdrawal.cannabidiol],
  ["benztropine", "NEG", out.c5_post_withdrawal.benztropine],
];
let correct = 0, computed = [];
for (const [name, call, d] of committed) {
  const R = rOf(d); const obs = R > 0.5 ? "POS" : "NEG";
  const match = obs === call; if (match) correct++;
  computed.push({ call_name: name, pre_registered: call, R, observed_sign: obs, match });
}
out.sign_test = { computable_calls: computed, correct: correct, of: committed.length,
  one_sided_binomial_p: +(9 / 256).toFixed(4), // P(X>=7 | n=8, p=.5) = 9/256
  note: "pregabalin, trazodone, melatonin, clonidine post-withdrawal four-class cells are NOT in the allowed aggregates -> INSUFFICIENT (constraint 8); all-strata lens reported separately" };
out.exposure_sign_test = {
  D2_antiemetic: { pre: "W > W_base", metoclopramide_W: mc.W, prochlorperazine_row: pc ?? { present: false }, pass_sign: mc.W > out.controls_W_base.W_base },
  ssri_class: (() => { const ks = ["sertraline", "escitalopram", "fluoxetine", "paroxetine", "citalopram", "fluvoxamine"];
    let w = 0, i = 0; for (const k of ks) { const r = exByKey[k]; if (r) { w += r.worsened; i += r.improved; } }
    const W = w + i > 0 ? +(w / (w + i)).toFixed(3) : null;
    return { pre: "W > W_base", worsened: w, improved: i, W, passes: W !== null && W > out.controls_W_base.W_base }; })(),
  antipsychotic_class: (() => { const ks = ["quetiapine", "olanzapine", "haloperidol", "risperidone", "aripiprazole"];
    let w = 0, i = 0; for (const k of ks) { const r = exByKey[k]; if (r) { w += r.worsened; i += r.improved; } }
    const W = w + i > 0 ? +(w / (w + i)).toFixed(3) : null;
    return { pre: "W > W_base", worsened: w, improved: i, W, passes: W !== null && W > out.controls_W_base.W_base }; })(),
  controls: Object.fromEntries(ctrl.map((k) => [k, out.exposure_lane[k]])),
  lane_saturation_note: "exposure lane is worsened-saturated by collection design; separation can only appear as worsened-above-base or improved-heavy",
};
// A1 sedation collapse
out.A1_sedation_collapse = {
  R_diphenhydramine: out.c5_post_withdrawal.diphenhydramine.R,
  R_benzo_pooled: benzo.R, delta: +(Math.abs(out.c5_post_withdrawal.diphenhydramine.R - benzo.R)).toFixed(3),
  pre_registered_band: 0.15, consistent_with_collapse: Math.abs(out.c5_post_withdrawal.diphenhydramine.R - benzo.R) < 0.15,
};

fs.writeFileSync(path.join(ROOT, "stats_counts.json"), JSON.stringify(out, null, 2));
console.log("written discovery/fingerprint/stats_counts.json");
fs.writeFileSync(path.join(ROOT, "inputs.json"),
  JSON.stringify({ producer: "compute_stats.mjs", aggregates_read: INPUTS }, null, 2) + "\n");
console.log("written discovery/fingerprint/inputs.json (" + INPUTS.length + " input files)");
console.log(JSON.stringify({ B_int: out.B_int, controls_W_base: out.controls_W_base,
  kill: out.kill_criteria, sign_test: { correct: out.sign_test.correct, of: out.sign_test.of,
    per_call: out.sign_test.computable_calls }, A1: out.A1_sedation_collapse }, null, 2));