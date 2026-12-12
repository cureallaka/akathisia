#!/usr/bin/env node
// score_census.mjs — v2 (maintainer directives, Phase 5 draft v2 items 2-4). The
// deterministic scorer for the target census. NO MODEL WRITES A SCORE (AGENTS.md):
// everything is computed from extracted matrices under the registered rules.
// It emits per-phenotype values and flags — never a composite, never a ranking.
//
//   node engine/census/score_census.mjs --run <dir> [--as <profile>#<repeat>] ...
//        [--families engine/census/model_families_DRAFT.json --families-explicit-draft]
//        [--out <file>]
//
// v2 semantics (maintainer directive 2026-10-02 — supersedes v1's rule (c)):
// - Profiles are SEPARATE INSTRUMENTS, not replicates. STABILITY = agreement
//   across repeat runs on ONE profile (unanimous verdicts across that
//   profile's repeats; requires >= 2 repeats to assess). Cross-profile
//   agreement is reported as a DIAGNOSTIC ONLY — never pooled, never voted.
// - CONFIDENCE IS NOT A GATE (v2 item 3): a signal-bearing cell is
//   |effect| >= 1. Confidence is REPORTED (mean of signal cells, per row);
//   using it as a gate would first require evidence that it predicts the
//   control results. The pilot's registered 0.30-gated results stand as
//   history; nothing here recomputes them.
// - Model families (v2 item 4, DRAFT assignment): aggregate WITHIN family
//   first (family cells = all signal cells of the family's members; family
//   verdict = majority sign), then report agreement ACROSS families as the
//   robustness lens. Two boards (dopamine-striatal / all-others) are REPORTED,
//   never voted across.
// Offline, deterministic, no network, no model call.
import fs from "node:fs";
import path from "node:path";
import { WING, readJSON } from "../lib/ledger.mjs";

const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];

function parseArgs() {
  const o = { runs: [], families: null, familiesDraft: false, out: null };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--run") o.runs.push({ dir: a[++i], as: null });
    else if (a[i] === "--as") { if (!o.runs.length) { console.error("ERROR: --as must follow --run"); process.exit(1); } o.runs[o.runs.length - 1].as = a[++i]; }
    else if (a[i] === "--families") o.families = a[++i];
    else if (a[i] === "--families-explicit-draft") o.familiesDraft = true;
    else if (a[i] === "--out") o.out = a[++i];
  }
  if (o.runs.length < 1) { console.error("ERROR: at least one --run <dir> required"); process.exit(1); }
  if (o.families && !o.familiesDraft) { console.error("ERROR: the family assignment is a DRAFT for owner review — pass --families-explicit-draft to acknowledge, or wait for the registered version"); process.exit(1); }
  o.runs = o.runs.map((r) => {
    const dir = path.isAbsolute(r.dir) ? r.dir : path.join(WING, r.dir);
    let profile = null, repeat = null;
    if (r.as) { const m = String(r.as).match(/^(.+)#(\d+)$/); if (!m) { console.error("ERROR: --as must be <profile>#<repeat>, got " + r.as); process.exit(1); } profile = m[1]; repeat = Number(m[2]); }
    return { dir, profile, repeat };
  });
  return o;
}

const verdictOf = (cells) => {
  const n = cells.length;
  if (n < 2) return "abstain";
  const neg = cells.filter((x) => x.effect < 0).length, pos = cells.filter((x) => x.effect > 0).length;
  return neg > pos ? "beneficial" : pos > neg ? "harmful" : "split";
};

function collect(runEntry) {
  const cellsRoot = path.join(runEntry.dir, "cells");
  const byGene = new Map();
  if (!fs.existsSync(cellsRoot)) return byGene;
  for (const d of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, d, "claims");
    for (const f of fs.existsSync(claimsDir) ? fs.readdirSync(claimsDir).sort() : []) {
      if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
      const doc = readJSON(path.join(claimsDir, f));
      for (const c of doc.claims || []) {
        if (!c?.target_id || byGene.has(c.target_id)) continue;
        const perPhenotype = {};
        for (const ph of PHENOTYPES) {
          const cells = [];
          for (const [slugRaw, m] of Object.entries(c.models || {})) {
            const slug = String(slugRaw).toLowerCase(); // slugs are identifiers: case-insensitive (measured 2026-10-02: an inverted-U capital-U variant)
            const x = m?.[ph];
            if (x && x.effect != null && Math.abs(x.effect) >= 1) cells.push({ slug, effect: x.effect, conf: x.conf });
          }
          const n = cells.length;
          const mean = n ? cells.reduce((s, x) => s + x.effect, 0) / n : null;
          const meanConf = n ? cells.reduce((s, x) => s + (x.conf ?? 0), 0) / n : null;
          perPhenotype[ph] = {
            mean_signal_effect: mean == null ? null : Number(mean.toFixed(2)),
            n_signal_models: n,
            mean_conf_of_signal_cells: meanConf == null ? null : Number(meanConf.toFixed(2)),
            verdict: verdictOf(cells),
          };
        }
        byGene.set(c.target_id, { record: c, perPhenotype, persistence: c.persistence_term?.relation ?? null, falsifier: typeof c.falsifier === "string" && !!c.falsifier.trim() });
      }
    }
  }
  return byGene;
}

function main() {
  const opts = parseArgs();
  const familiesDoc = opts.families ? readJSON(path.isAbsolute(opts.families) ? opts.families : path.join(WING, opts.families)) : null;
  const profileOf = (r) => r.profile || path.basename(r.dir);
  const perRun = opts.runs.map((r) => ({ ...r, profileName: profileOf(r), genes: collect(r) }));

  // group runs by profile; repeats within a profile are the stability instrument
  const byProfile = new Map();
  for (const r of perRun) {
    if (!byProfile.has(r.profileName)) byProfile.set(r.profileName, []);
    byProfile.get(r.profileName).push(r);
  }

  const genes = [...new Set(perRun.flatMap((r) => [...r.genes.keys()]))].sort();
  const out = {
    lane: "HYPOTHESIS WING — deterministic scorer v2. Model-consistency values computed from extracted matrices; never evidence, never treatment guidance, never a ranking (no composite is computed here).",
    generated_utc: new Date().toISOString(),
    semantics: {
      stability: "agreement across repeat runs on ONE profile (unanimous verdicts; requires >= 2 repeats) — profiles are separate instruments, not replicates (maintainer directive, draft v2 item 2)",
      cross_profile: "diagnostic only; never pooled, never voted",
      confidence: "reported only (mean of signal cells); NOT a gate — signal-bearing cell = |effect| >= 1 (draft v2 item 3)",
      families: familiesDoc ? "aggregate within family first (family cells = the members' signal cells; verdict = majority sign); cross-family agreement reported, boards reported, never voted across (draft v2 item 4, DRAFT assignment)" : "not loaded",
    },
    runs: perRun.map((r) => ({ dir: path.relative(WING, r.dir).replace(/\\/g, "/"), profile: r.profileName, repeat: r.repeat })),
    targets: [],
  };

  for (const g of genes) {
    const profiles = {};
    for (const [pname, runs] of byProfile) {
      const reps = runs.map((r) => ({ run: path.relative(WING, r.dir).replace(/\\/g, "/"), data: r.genes.get(g) ?? null }));
      const withData = reps.filter((x) => x.data);
      const phenotypes = {};
      for (const ph of PHENOTYPES) {
        const verdicts = withData.map((x) => x.data.perPhenotype[ph]);
        const distinct = [...new Set(verdicts.map((v) => v.verdict))];
        phenotypes[ph] = {
          per_repeat: verdicts.map((v, i) => ({ run: reps[i].run, verdict: v.verdict, mean_signal_effect: v.mean_signal_effect, n_signal_models: v.n_signal_models, mean_conf: v.mean_conf_of_signal_cells })),
          repeats_assessed: withData.length,
          within_profile_stable: withData.length >= 2 && distinct.length === 1 && distinct[0] !== "abstain",
          verdict: withData.length === 1 ? verdicts[0].verdict : withData.length >= 2 && distinct.length === 1 ? distinct[0] : "divergent",
        };
      }
      profiles[pname] = {
        repeats: reps.map((x) => ({ run: x.run, present: Boolean(x.data) })),
        phenotypes,
        persistence: withData.map((x) => ({ run: x.run, relation: x.data.persistence })),
      };
    }
    const target = { gene: g, profiles, cross_profile_diagnostic: null, families: null };
    // cross-profile DIAGNOSTIC: a plain description, never a vote
    const diag = {};
    for (const ph of PHENOTYPES) {
      const perProfile = Object.entries(profiles).map(([p, v]) => p + ":" + v.phenotypes[ph].verdict + (v.phenotypes[ph].verdict === "divergent" ? "(across repeats)" : ""));
      diag[ph] = perProfile.join(" | ");
    }
    target.cross_profile_diagnostic = { note: "diagnostic only — profiles are separate instruments; no pooling, no vote", per_phenotype: diag };

    if (familiesDoc) {
      // aggregate WITHIN family across ALL runs of ALL profiles (family-level lens)
      const fam = {};
      for (const f of familiesDoc.families) {
        const memberGenes = new Set(f.members); // families list MODEL slugs
        const famPhenotypes = {};
        for (const ph of PHENOTYPES) {
          const cells = [];
          for (const r of perRun) {
            const rec = r.genes.get(g);
            if (!rec) continue;
            for (const [slugRaw, m] of Object.entries(rec.record.models || {})) {
              if (!memberGenes.has(String(slugRaw).toLowerCase())) continue;
              const x = m?.[ph];
              if (x && x.effect != null && Math.abs(x.effect) >= 1) cells.push({ effect: x.effect });
            }
          }
          famPhenotypes[ph] = { family_cells: cells.length, verdict: verdictOf(cells), mean: cells.length ? Number((cells.reduce((s, x) => s + x.effect, 0) / cells.length).toFixed(2)) : null };
        }
        fam[f.id] = { board: f.board, members: f.members, phenotypes: famPhenotypes };
      }
      // cross-family agreement per phenotype (diagnostic lens, not a vote)
      const crossFam = {};
      for (const ph of PHENOTYPES) {
        const verdicts = Object.values(fam).filter((f) => f.phenotypes[ph].verdict !== "abstain").map((f) => ({ id: Object.keys(fam).find((k) => fam[k] === f), verdict: f.phenotypes[ph].verdict }));
        const counts = {};
        for (const v of verdicts) counts[v.verdict] = (counts[v.verdict] || 0) + 1;
        const top = Object.entries(counts).sort((a, b) => b[1] - a[1])[0];
        crossFam[ph] = { families_with_signal: verdicts.length, verdict_counts: counts, modal_family_verdict: top ? top[0] : null, agreement_fraction: top ? Number((top[1] / verdicts.length).toFixed(2)) : null };
      }
      // boards: reported only
      const boards = {};
      for (const [b, famIds] of Object.entries(familiesDoc.boards)) {
        const bPh = {};
        for (const ph of PHENOTYPES) {
          const cells = [];
          for (const fid of famIds) {
            for (const r of perRun) {
              const d = r.genes.get(g);
              if (!d) continue;
              for (const [slugRaw, m] of Object.entries(d.record.models || {})) {
                if (!fam[fid].members.includes(String(slugRaw).toLowerCase())) continue;
                const x = m?.[ph];
                if (x && x.effect != null && Math.abs(x.effect) >= 1) cells.push({ effect: x.effect });
              }
            }
          }
          bPh[ph] = { board_cells: cells.length, verdict: verdictOf(cells), mean: cells.length ? Number((cells.reduce((s, x) => s + x.effect, 0) / cells.length).toFixed(2)) : null };
        }
        boards[b] = { phenotypes: bPh };
      }
      target.families = { assignment_status: "DRAFT (model_families_DRAFT.json) — lens only, nothing gated", per_family: fam, cross_family_agreement: crossFam, boards };
    }
    out.targets.push(target);
  }

  const text = JSON.stringify(out, null, 1);
  if (opts.out) {
    const p = path.isAbsolute(opts.out) ? opts.out : path.join(WING, opts.out);
    fs.writeFileSync(p, text + "\n");
    console.log("wrote", path.relative(WING, p));
  }
  console.log("GENE | PHENOTYPE | " + [...byProfile.keys()].map((p) => p + " (repeats: " + byProfile.get(p).length + ")").join(" | ") + " | within-profile stability");
  for (const t of out.targets) {
    for (const ph of PHENOTYPES) {
      const cells = Object.entries(t.profiles).map(([p, v]) => {
        const ph1 = v.phenotypes[ph];
        const vs = ph1.per_repeat.map((x) => x.verdict[0] + (x.mean_signal_effect != null ? x.mean_signal_effect : "")).join("/");
        return p + "=" + vs;
      });
      const st = Object.entries(t.profiles).map(([p, v]) => p + (v.phenotypes[ph].within_profile_stable ? "✓" : v.phenotypes[ph].repeats_assessed >= 2 ? "✗" : "(1 run)")).join(",");
      console.log([t.gene, ph, ...cells, st].join(" | "));
    }
  }
}
try { main(); } catch (e) { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); }