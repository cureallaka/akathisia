#!/usr/bin/env node
// step0_report.mjs — the step-0 analysis (registered analysis_plan in
// engine/census/step0_registration.json): repeat agreement per profile and the
// null-control retest, under the v2 semantics (signal = |effect| >= 1, NO
// confidence gate — draft v2 item 3). The pilot's per-profile records are
// reported as a HISTORICAL third data point (same template, same cells), clearly
// labelled; the registered metric is the two step-0 repeats.
//
//   node engine/census/step0_report.mjs --run engine/runs/<step0 stamp> [--out <file>]
//
// Offline, deterministic; no model call. Model-consistency measurement only.
import fs from "node:fs";
import path from "node:path";
import { WING, readJSON } from "../lib/ledger.mjs";

const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const REG = readJSON(path.join(WING, "engine", "census", "step0_registration.json"));
const PILOT_RUNS = { osler: "engine/runs/2026-10-02_census_p4a", snow: "engine/runs/2026-10-02_census_p4b", sackett: "engine/runs/2026-10-02_census_p4c" };

const argVal = (k, d) => { const i = process.argv.indexOf(k); return i >= 0 && process.argv[i + 1] ? process.argv[i + 1] : d; };
const runDir = path.isAbsolute(argVal("--run", "") || "") ? argVal("--run") : path.join(WING, argVal("--run", ""));
if (!argVal("--run")) { console.error("ERROR: --run <step0 run dir> required"); process.exit(1); }

function collect(dir) {
  const cellsRoot = path.join(dir, "cells");
  const byCell = new Map();
  if (!fs.existsSync(cellsRoot)) return byCell;
  for (const d of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, d, "claims");
    for (const f of fs.existsSync(claimsDir) ? fs.readdirSync(claimsDir).sort() : []) {
      if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
      const doc = readJSON(path.join(claimsDir, f));
      for (const c of doc.claims || []) {
        if (!c?.target_id || byCell.has(c.target_id)) continue;
        const perPhenotype = {};
        for (const ph of PHENOTYPES) {
          const cells = [];
          for (const m of Object.values(c.models || {})) {
            const x = m?.[ph];
            if (x && x.effect != null && Math.abs(x.effect) >= 1) cells.push(x.effect); // NO conf gate
          }
          const n = cells.length;
          perPhenotype[ph] = {
            n_signal_models: n,
            mean: n ? Number((cells.reduce((s, x) => s + x, 0) / n).toFixed(2)) : null,
            verdict: n < 2 ? "abstain" : cells.filter((x) => x < 0).length > cells.filter((x) => x > 0).length ? "beneficial" : cells.filter((x) => x > 0).length > cells.filter((x) => x < 0).length ? "harmful" : "split",
          };
        }
        byCell.set(c.target_id, { perPhenotype, persistence: c.persistence_term?.relation ?? null, falsifier: !!String(c.falsifier || "").trim() });
      }
    }
  }
  return byCell;
}

// step-0 runs: label by profile + repeat from the tranche
const tranche = readJSON(path.join(runDir, "tranche.json"));
const step0 = collect(runDir); // first record per cell wins — but repeats share the cell!
// repeats share cell_id, so collect per ASK instead:
const perAsk = new Map();
{
  const cellsRoot = path.join(runDir, "cells");
  if (fs.existsSync(cellsRoot)) for (const d of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, d, "claims");
    for (const f of fs.existsSync(claimsDir) ? fs.readdirSync(claimsDir).sort() : []) {
      if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
      const doc = readJSON(path.join(claimsDir, f));
      const label = doc.label || f;
      const askId = label.replace(/_(gemini2?|deepseek|cblock2?)$/, "");
      const ask = tranche.asks.find((a) => a.ask_id === askId);
      if (!ask) continue;
      const c = (doc.claims || [])[0];
      if (!c?.target_id) continue;
      perAsk.set(askId, { profile: ask.profile, repeat: ask.consultation, gene: c.target_id, cell_id: ask.cell_id, rec: c });
    }
  }
}

// group: profile -> repeat -> gene -> analysis. Consultation numbering is the
// cell's registered lifetime series (pilot 1-3 of 3; step 0 = 4-9 of 9), so the
// repeat WITHIN a profile is consultation minus the profile's base (osler 3,
// snow 5, sackett 7).
const PROFILE_BASE = { osler: 3, snow: 5, sackett: 7 };
const grouped = {};
for (const { profile, repeat: consult, gene, rec } of perAsk.values()) {
  const repeat = consult - (PROFILE_BASE[profile] ?? 0);
  if (repeat < 1 || repeat > REG.repeats) continue;
  grouped[profile] = grouped[profile] || {};
  grouped[profile][repeat] = grouped[profile][repeat] || {};
  grouped[profile][repeat][gene] = rec;
}

const verdict = (rec, ph) => {
  const cells = [];
  const modelsBySlug = {};
  for (const [slug, m] of Object.entries(rec.models || {})) modelsBySlug[String(slug).toLowerCase()] = m; // case-insensitive slugs
  for (const m of Object.values(modelsBySlug)) {
    const x = m?.[ph];
    if (x && x.effect != null && Math.abs(x.effect) >= 1) cells.push(x.effect);
  }
  const n = cells.length;
  return {
    n, mean: n ? Number((cells.reduce((s, x) => s + x, 0) / n).toFixed(2)) : null,
    verdict: n < 2 ? "abstain" : cells.filter((x) => x < 0).length > cells.filter((x) => x > 0).length ? "beneficial" : cells.filter((x) => x > 0).length > cells.filter((x) => x < 0).length ? "harmful" : "split",
  };
};

const genes = REG.cells.map((c) => c.gene);
const out = { lane: "HYPOTHESIS WING — step-0 analysis: same-profile repeat agreement + null-control retest. Model-consistency measurement, never evidence, never treatment guidance.", generated_utc: new Date().toISOString(), semantics: "signal = |effect| >= 1, NO confidence gate (draft v2 item 3)", profiles: {} };

let totalPairs = 0, agreePairs = 0;
for (const profile of REG.profiles) {
  const reps = grouped[profile] || {};
  const r1 = reps[1] || {}, r2 = reps[2] || {};
  const hist = PILOT_RUNS[profile] ? collect(path.join(WING, PILOT_RUNS[profile])) : new Map();
  const perGene = [];
  let pairs = 0, agree = 0;
  for (const g of genes) {
    const a = r1[g], b = r2[g];
    if (!a || !b) { perGene.push({ gene: g, note: "missing repeat record" }); continue; }
    const phenotypes = {};
    for (const ph of PHENOTYPES) {
      const v1 = verdict(a, ph), v2 = verdict(b, ph);
      const comparable = v1.verdict !== "abstain" && v2.verdict !== "abstain";
      const same = comparable && v1.verdict === v2.verdict;
      if (comparable) { pairs++; agree += same ? 1 : 0; }
      phenotypes[ph] = {
        repeat1: { verdict: v1.verdict, mean: v1.mean, n_signal_models: v1.n },
        repeat2: { verdict: v2.verdict, mean: v2.mean, n_signal_models: v2.n },
        agree: comparable ? same : null,
        mean_delta: v1.mean != null && v2.mean != null ? Number((v2.mean - v1.mean).toFixed(2)) : null,
        historical_pilot_run: hist.get(g) ? ((v) => ({ verdict: v.verdict, mean: v.mean }))(verdict(hist.get(g), ph)) : null,
      };
    }
    perGene.push({ gene: g, phenotypes });
  }
  totalPairs += pairs; agreePairs += agree;
  out.profiles[profile] = { repeat_pairs_compared: pairs, verdict_agreements: agree, agreement_fraction: pairs ? Number((agree / pairs).toFixed(2)) : null, per_gene: perGene };
}

// null-control retest per profile per repeat (no conf gate)
const nullRetest = {};
const majority = (rec, ph) => verdict(rec, ph).verdict;
for (const profile of REG.profiles) {
  nullRetest[profile] = {};
  for (const rep of [1, 2]) {
    const recs = (grouped[profile] || {})[rep] || {};
    const ctl = {};
    // CTL-4: HTR1B + HTR1D agonism, NULL, combine=every
    const nullRow = (g) => {
      const rec = recs[g];
      if (!rec) return "ABSTAIN (record missing)";
      const counts = { beneficial: 0, harmful: 0 };
      for (const ph of PHENOTYPES) { const v = majority(rec, ph); if (v === "beneficial") counts.beneficial++; else if (v === "harmful") counts.harmful++; }
      return counts.beneficial <= 1 && counts.harmful <= 1 ? "PASS" : "FAIL";
    };
    const r1 = nullRow("HTR1B"), r2 = nullRow("HTR1D");
    ctl["CTL-4-zolmitriptan-null"] = { HTR1B: r1, HTR1D: r2, verdict: r1.startsWith("ABSTAIN") || r2.startsWith("ABSTAIN") ? "ABSTAIN (incomplete)" : r1 === "PASS" && r2 === "PASS" ? "PASS" : "FAIL" };
    const c5 = nullRow("ALDH5A1");
    ctl["CTL-5-valproate-null"] = { ALDH5A1: c5, verdict: c5 };
    // CTL-1 (STRONG_POS on HTR2A) for context
    const h = recs.HTR2A;
    if (h) {
      const counts = { beneficial: 0, harmful: 0 };
      for (const ph of PHENOTYPES) { const v = majority(h, ph); if (v === "beneficial") counts.beneficial++; else if (v === "harmful") counts.harmful++; }
      ctl["CTL-1-mirtazapine-5ht2a"] = { verdict: counts.beneficial >= 3 && counts.harmful === 0 ? "PASS" : "FAIL", beneficial_phenotypes: counts.beneficial, harmful_phenotypes: counts.harmful };
    }
    nullRetest[profile]["repeat" + rep] = ctl;
  }
}
out.null_retest = nullRetest;
out.summary = {
  repeat_pairs_compared: totalPairs,
  verdict_agreements: agreePairs,
  agreement_fraction: totalPairs ? Number((agreePairs / totalPairs).toFixed(2)) : null,
  reading: "same-profile repeat agreement is the Phase-5 stability instrument (draft v2 item 2); the null controls are permanent reported deviations — the retest shows whether they persist per profile per repeat, never a gate",
};

const text = JSON.stringify(out, null, 1);
const outPath = argVal("--out");
if (outPath) {
  const p = path.isAbsolute(outPath) ? outPath : path.join(WING, outPath);
  fs.writeFileSync(p, text + "\n");
  console.log("wrote", path.relative(WING, p));
}
console.log("== step-0 analysis");
for (const profile of REG.profiles) {
  const s = out.profiles[profile];
  console.log(`${profile}: ${s.verdict_agreements}/${s.repeat_pairs_compared} phenotype-verdict agreements (${(s.agreement_fraction * 100).toFixed(0)}%)`);
}
for (const profile of REG.profiles) {
  for (const rep of [1, 2]) {
    const c = out.null_retest[profile]["repeat" + rep];
    console.log(`${profile} repeat${rep}: CTL-4 ${c["CTL-4-zolmitriptan-null"].verdict} | CTL-5 ${c["CTL-5-valproate-null"].verdict}${c["CTL-1-mirtazapine-5ht2a"] ? " | CTL-1 " + c["CTL-1-mirtazapine-5ht2a"].verdict : ""}`);
  }
}