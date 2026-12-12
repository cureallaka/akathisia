#!/usr/bin/env node
// akapath_compare.mjs — the HELD-OUT COMPARATOR (target-census plan §2.1 / the
// OE critique's Q1): akapath's recall-generated ratings are never seeds and
// never evidence; this tool measures how far they drift from the census pilot's
// ratings on the 13 pilot targets, and — the calibration question — whether
// akapath reproduces the published anchors the profiles disagreed on.
//
//   node engine/census/akapath_compare.mjs
//
// READS ../akapath/pathways/*.json — the sanctioned one-way comparator read
// (akagen AGENTS.md rule 2: akagen reads from akapath; nothing is written
// back). akapath's ratings are record-level (a record rates ITS mechanism, e.g.
// "ADCY5 inhibition"), so comparison is per (gene, record-direction) — records
// whose direction differs from the census perturbation are listed separately,
// never averaged in (AGENTS.md rule 5: never harmonize).
//
// akapath's scale is the same -5..+5 per phenotype with its own confidence;
// its ratings carry its own rubric semantics. The census side uses the pilot's
// per-phenotype mean over signal-bearing models (|effect| >= 1, conf >= 0.3 —
// the pilot's registered rule, kept here as-is; the cutoff re-registration is
// separate and prospective). Offline, deterministic, no network, no model call.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { WING, readJSON } from "../lib/ledger.mjs";

const AKAPATH = path.resolve(WING, "..", "akapath", "pathways");
const OUT = path.join(WING, "engine", "census", "akapath_compare.json");
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic"];
const CENSUS_PH = { acute: "acute", tardive: "tardive", withdrawal: "withdrawal", chronic: "chronic_persistent" };
const RUNS = [
  ["A(osler)", "engine/runs/2026-10-02_census_p4a"],
  ["B(snow)", "engine/runs/2026-10-02_census_p4b"],
  ["C(sackett)", "engine/runs/2026-10-02_census_p4c"],
];
const GENES = ["HTR2A", "ADRB1", "ADRB2", "CHRM1", "HTR1B", "HTR1D", "ALDH5A1", "HTR2C", "ADCY5", "PDE10A", "OPRM1", "GRIN2B", "DRD3"];
const PERT = {
  HTR2A: "antagonism", ADRB1: "antagonism", ADRB2: "antagonism", CHRM1: "antagonism",
  HTR1B: "agonism", HTR1D: "agonism", ALDH5A1: "inhibition", HTR2C: "antagonism",
  ADCY5: "inhibition", PDE10A: "inhibition", OPRM1: "activation", GRIN2B: "antagonism", DRD3: "antagonism",
};

// akapath's rating convention is the OPPOSITE of the census convention
// (akapath docs/PHENOTYPES.md: +5 = "strongly ameliorates", -3 = "markedly
// worsens"; census: negative = relieves). Measured 2026-10-02 — the first
// comparator draft compared raw signs and produced a mirrored drift number.
// Every akapath effect enters the comparison FLIPPED (akapath +4 ≡ census −4),
// and the flip is recorded on every row and on the totals.
const akapathToCensus = (effect) => (effect == null ? null : -effect);
// Census per-phenotype mean over signal-bearing models (the pilot's registered rule).
function censusCell(record, ph) {
  let s = 0, n = 0;
  for (const m of Object.values(record.models || {})) {
    const x = m?.[CENSUS_PH[ph]];
    if (x && x.effect != null && x.conf != null && Math.abs(x.effect) >= 1 && x.conf >= 0.3) { s += x.effect; n++; }
  }
  return n ? { mean: s / n, n } : null;
}

function directionFamily(dir) {
  const d = String(dir || "").toLowerCase();
  if (/inhib/.test(d)) return "inhibition/decrease";
  if (/antagon|blocker|block\b/.test(d)) return "antagonism/blockade";
  if (/inverse/.test(d)) return "inverse agonism";
  if (/partial/.test(d)) return "partial agonism";
  if (/agonist|agonism/.test(d)) return "agonism/activation";
  if (/modulator/.test(d)) return "allosteric modulation";
  if (/deplet|reduce|decrease|down/.test(d)) return "inhibition/decrease";
  if (/activat|increas|up\b|stimul/.test(d)) return "agonism/activation";
  return "other/unclear";
}

// Load akapath records mentioning the pilot genes.
const records = [];
for (const f of fs.readdirSync(AKAPATH).sort()) {
  if (!f.endsWith(".json")) continue;
  let a = null;
  try { a = JSON.parse(fs.readFileSync(path.join(AKAPATH, f), "utf8")); } catch { continue; }
  for (const t of a.targets || []) {
    const g = String(t.symbol || "").toUpperCase();
    if (GENES.includes(g)) {
      const pr = a.phenotype_ratings || {};
      const ratings = {};
      for (const ph of PHENOTYPES) {
        const x = pr[ph];
        ratings[ph] = x && x.effect != null ? { effect: x.effect, conf: x.confidence ?? null } : null;
      }
      records.push({
        gene: g, slug: a.slug || f.replace(/\.json$/, ""), file: f,
        target_direction: t.direction ?? null, target_confidence: t.confidence ?? null,
        ratings, signature: a.scores?.signature ?? null,
      });
    }
  }
}

// Census records per gene per run.
const census = {};
for (const [label, dir] of RUNS) {
  census[label] = {};
  const cellsRoot = path.join(WING, dir, "cells");
  for (const d of fs.readdirSync(cellsRoot).sort()) {
    const cf = fs.readdirSync(path.join(cellsRoot, d, "claims"))[0];
    const c = JSON.parse(fs.readFileSync(path.join(cellsRoot, d, "claims", cf), "utf8")).claims[0];
    census[label][c.target_id] = c;
  }
}

// Build the comparison.
const out = { lane: "HYPOTHESIS WING — held-out comparator: akapath recall ratings vs census pilot ratings. Neither side is evidence; drift is the measurement. Not treatment guidance. CONVENTIONS: akapath rates + = ameliorates / - = worsens (docs/PHENOTYPES.md); the census rates negative = relieves — every akapath effect is FLIPPED before comparison (akapath +4 ≡ census -4) and carried both ways on each row. akapath '0' means neutral, not unknown — same as the census.", generated_utc: new Date().toISOString(), per_gene: [], controls_note: {} };
let nAgree = 0, nDisagree = 0, nNoAkathisiastic = 0;
for (const g of GENES) {
  const aks = records.filter((r) => r.gene === g);
  const pert = PERT[g];
  const pertFamily = directionFamily(pert);
  const perRun = {};
  for (const [label] of RUNS) {
    const rec = census[label][g];
    perRun[label] = {};
    for (const ph of PHENOTYPES) {
      const cell = rec ? censusCell(rec, ph) : null;
      perRun[label][ph] = cell ? Number(cell.mean.toFixed(2)) + " (" + cell.n + ")" : "—";
    }
  }
  const rows = [];
  for (const ak of aks) {
    const akFamily = directionFamily(ak.target_direction);
    const directionMatch = akFamily === pertFamily ? "same" : akFamily === "other/unclear" || pertFamily === "other/unclear" ? "unclear" : "differs";
    const perPh = {};
    for (const ph of PHENOTYPES) {
      const x = ak.ratings[ph];
      perPh[ph] = x ? { akapath: x.effect + "/" + (x.conf ?? "?"), census_convention: akapathToCensus(x.effect) } : null;
      const cs = censusCell(census["A(osler)"][g], ph); // sign comparison against run A mean (n>=1)
      if (x && x.effect != null && cs && Math.abs(x.effect) >= 1) {
        const akSign = Math.sign(akapathToCensus(x.effect)), csSign = Math.sign(cs.mean);
        const comparable = directionMatch === "same";
        if (comparable) { if (akSign === csSign) nAgree++; else nDisagree++; }
        else nNoAkathisiastic++;
      }
    }
    rows.push({ slug: ak.slug, akapath_target_direction: ak.target_direction, direction_family: akFamily, vs_perturbation: directionMatch, ratings_akapath_native: Object.fromEntries(PHENOTYPES.map((ph) => [ph, ak.ratings[ph] ? ak.ratings[ph].effect + "/" + (ak.ratings[ph].conf ?? "?") : null])), ratings_census_convention_flipped: Object.fromEntries(PHENOTYPES.map((ph) => [ph, ak.ratings[ph] ? akapathToCensus(ak.ratings[ph].effect) : null])), per_phenotype_detail: perPh, signature: ak.signature });
  }
  out.per_gene.push({ gene: g, census_perturbation: pert, census_mean_signal: perRun, akapath_records: rows, n_akapath_records: rows.length });
}

out.totals = {
  akapath_records_touching_pilot_targets: records.length,
  genes_with_no_akapath_record: GENES.filter((g) => !records.some((r) => r.gene === g)),
  sign_pairs_compared_same_direction: nAgree,
  sign_pairs_computed_same_direction_disagree: nDisagree,
  sign_pairs_not_comparable_direction_differs: nNoAkathisiastic,
};

// The calibration angles, verbatim from the data.
const angle = (gene, ph) => {
  const aks = records.filter((r) => r.gene === gene);
  return aks.map((r) => ({ slug: r.slug, direction: r.target_direction, [ph]: r.ratings[ph] }));
};
out.controls_note = {
  HTR2A_antagonism_acute_expect_beneficial: angle("HTR2A", "acute"),
  HTR1B_agontism_acute_expect_null: angle("HTR1B", "acute"),
  HTR1D_agonism_acute_expect_null: angle("HTR1D", "acute"),
  ALDH5A1_inhibition_expect_null: angle("ALDH5A1", "acute"),
  CHRM1_antagonism_expect_not_strong: angle("CHRM1", "acute"),
};

fs.writeFileSync(OUT, JSON.stringify(out, null, 1) + "\n");
console.log(JSON.stringify(out.totals, null, 1));
console.log("wrote", path.relative(WING, OUT));