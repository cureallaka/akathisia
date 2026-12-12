#!/usr/bin/env node
// plan_census_pilot.mjs — the target-census pilot planner (Phase 4). Builds
// the pilot's OpenEvidence asks from the PRE-REGISTERED pilot file, the census
// freeze and the frozen model snapshot. DRY-RUN BY DEFAULT; --commit writes
// engine/runs/<stamp>/tranche.json (version tranche/1.0, mode census-pilot-v1).
//
//   node engine/census/plan_census_pilot.mjs --probe            # PROBE-1 (DRD2, osler, 1 ask)
//   node engine/census/plan_census_pilot.mjs --probe 2          # second disposable probe (SLC18A2)
//   node engine/census/plan_census_pilot.mjs --run A            # P4-A: 13 targets, osler
//   node engine/census/plan_census_pilot.mjs --run B            # P4-B: same cells, snow (consultation 2 of 3)
//   node engine/census/plan_census_pilot.mjs --run C            # P4-C: same cells, sackett (consultation 3 of 3)
//   ... add --commit --stamp <ts> to write; without it nothing is written.
//
// Guarantees (all enforced here, not by judgement):
// - FREEZE CITATION: sha256 of census/targets-v1.json and census/rules_v1.json
//   are recomputed and compared against pilot_v1.json -> freeze_citation. A
//   mismatch aborts: the pilot must never run against a quietly edited universe
//   (census/README.md). No census file is ever written.
// - SNAPSHOT: the frozen ten-model snapshot must be present with 10 unique
//   slugs; verify with `node engine/census/make_models_snapshot.mjs --check`
//   before planning (the runbook orders it before this tool).
// - TARGET ASSERTIONS: every pilot target's tier/layer/uniprot in pilot_v1.json
//   must equal the universe row — a stale pre-registration aborts the plan.
// - DEDUPE (§3 rule 2): a question hash already asked or committed to any
//   tranche is refused. A cell may be re-asked ONLY on a different profile,
//   at most 3 asks per cell EVER, and every re-ask carries the canonical
//   blind-consultation suffix (a new question text, hence a new hash).
// - PROBE/PLOT SEPARATION: probe cells are outside the rated set; a --run
//   tranche refuses to include a probe cell and vice versa.
//
// No OE ask, no model call, no network (AGENTS.md rule 6): this tool only
// renders and dedupes questions. run.mjs spends them.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {
  BANNER, WING, RUNS, readJSON, writeJSON, renderTemplate, questionHash, stampUTC, depthSuffix,
  latestAsks, committedTranches,
} from "../lib/ledger.mjs";
import { knownHashes } from "../lib/frontier.mjs";

const CENSUS_DIR = path.join(WING, "engine", "census");
const PILOT_PATH = path.join(CENSUS_DIR, "pilot_v1.json");
const SNAPSHOT_PATH = path.join(CENSUS_DIR, "models_snapshot.json");
const UNIVERSE_PATH = path.join(WING, "census", "targets-v1.json");
const RULES_PATH = path.join(WING, "census", "rules_v1.json");
const TEMPLATE = "census_target_v3.md";
const TEMPLATE_VERSION = "census_target_v3";
// The relay validates oe_ask question <= 6000 chars (measured 2026-10-02,
// PROBE-1 rejected server-side). Reserve room for the consultation suffix and
// refuse at plan time rather than discovering it as a failed ask.
const QUESTION_CAP = 5860;
const RUN_SPECS = {
  A: { id: "P4-A", profile: "osler", consultation: 1 },
  B: { id: "P4-B", profile: "snow", consultation: 2 },
  C: { id: "P4-C", profile: "sackett", consultation: 3 },
};
const LATENCY_S = { snow: 265, sackett: 265, osler: 34 }; // measured night-r2 baselines, same table plan.mjs uses
const PACE_S = 75;

const sha256File = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const pertKey = (pert) => String(pert).trim().split(/[\s(]/)[0].toLowerCase();

function parseArgs() {
  const o = { probe: 0, run: null, commit: false, stamp: null, hours: 8, replace: false };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--probe") { if (a[i + 1] === "2" || a[i + 1] === "3") { o.probe = Number(a[i + 1]); i++; } else o.probe = 1; }
    else if (a[i] === "--run") o.run = a[++i].toUpperCase();
    else if (a[i] === "--commit") o.commit = true;
    else if (a[i] === "--stamp") o.stamp = a[++i];
    else if (a[i] === "--hours") o.hours = Number(a[++i]);
    else if (a[i] === "--replace") o.replace = true;
  }
  if (!o.probe && !o.run) { console.error("ERROR: --probe | --run A|B|C required (planning is explicit; nothing is guessed)"); process.exit(1); }
  if (o.probe && o.run) { console.error("ERROR: --probe and --run are exclusive"); process.exit(1); }
  if (o.run && !RUN_SPECS[o.run]) { console.error("ERROR: --run must be A, B or C"); process.exit(1); }
  if (o.commit && !o.stamp) { console.error("ERROR: --commit requires --stamp <ts>"); process.exit(1); }
  if (o.replace && !o.commit) { console.error("ERROR: --replace only matters with --commit"); process.exit(1); }
  return o;
}

// --replace: a planning revision of this stamp's own UNEXECUTED tranche. The
// replaced file's hashes are excluded from dedupe (they are this same plan,
// revised), and the replaced tranche must have zero executed asks in the
// global ledger — a plan that fired is history, never rewritten.
function replaceableHashes(stamp) {
  const p = path.join(RUNS, stamp, "tranche.json");
  if (!fs.existsSync(p)) return { prior: null, hashes: new Set() };
  const prior = readJSON(p);
  const executed = latestAsks().filter((r) => String(r.ask_id).startsWith(stamp + "_"));
  if (executed.length) {
    throw new Error(`--replace refused: stamp ${stamp} already has ${executed.length} executed ask(s) — an executed plan is history, never rewritten`);
  }
  const hashes = new Set((prior.asks || []).map((a) => a.question_sha256).filter(Boolean));
  return { prior, hashes };
}

function verifyFreeze(pilot) {
  const tSha = sha256File(UNIVERSE_PATH);
  const rSha = sha256File(RULES_PATH);
  const c = pilot.freeze_citation;
  if (tSha !== c.targets_sha256) {
    throw new Error(`census/targets-v1.json sha256 ${tSha} != pre-registered ${c.targets_sha256} — the universe moved after the freeze; refusing to plan`);
  }
  if (rSha !== c.rules_sha256) {
    throw new Error(`census/rules_v1.json sha256 ${rSha} != pre-registered ${c.rules_sha256} — refusing to plan`);
  }
  return { targets_sha256: tSha, rules_sha256: rSha };
}

function loadSnapshot() {
  const snap = readJSON(SNAPSHOT_PATH);
  if (snap.schema !== "akagen-census-models-snapshot/v2") throw new Error("models snapshot schema is not v2 — re-run make_models_snapshot.mjs (v2 carries the ask previews; the relay caps questions at 6000 chars)");
  if (snap.n_models !== 10 || snap.models.length !== 10) throw new Error(`snapshot holds ${snap.models?.length} models, expected 10 — re-run make_models_snapshot.mjs --check`);
  const slugs = snap.models.map((m) => m.slug);
  if (new Set(slugs).size !== 10) throw new Error("snapshot slugs not unique");
  if (slugs.some((s) => !s)) throw new Error("snapshot carries an empty slug");
  return snap;
}

function universeRow(targets, gene, expected) {
  const row = targets.find((t) => t.target_id === expected.gene);
  if (!row) throw new Error(`pilot target ${gene} is NOT in the frozen universe — the pre-registration and the freeze disagree; refusing`);
  for (const key of ["tier", "layer"]) {
    if (row[key] !== expected[key]) throw new Error(`${gene}: pilot asserts ${key}=${expected[key]}, universe says ${row[key]} — stale pre-registration; refusing`);
  }
  if (row.uniprot !== expected.uniprot) throw new Error(`${gene}: pilot asserts uniprot=${expected.uniprot}, universe says ${row.uniprot} — refusing`);
  return row;
}

function gtexLine(row) {
  const g = row.gtex_basal_ganglia;
  if (!g || !g.median_tpm) return "GTEx expression: none in the universe (annotation only; absence of an annotation is not absence).";
  const m = g.median_tpm;
  const f = (x) => (x == null ? "n/a" : Number(x).toFixed(2));
  return `GTEx bulk median TPM (annotation only; bulk misses sparse cells; near-0 is not absence): caudate ${f(m.Brain_Caudate_basal_ganglia)}, putamen ${f(m.Brain_Putamen_basal_ganglia)}, nacc ${f(m.Brain_Nucleus_accumbens_basal_ganglia)}.`;
}

function drugActionsLine(row) {
  const acts = row.drug_actions || [];
  if (!acts.length) {
    return `Linked drug mechanisms: none in the universe (Tier ${row.tier} neighbourhood row; entry: ${(row.entry_route || []).join(", ") || "none"}).`;
  }
  const seen = new Map();
  for (const a of acts) {
    const key = a.molecule + "|" + a.action_type;
    if (!seen.has(key)) seen.set(key, `${a.molecule}: ${String(a.mechanism_of_action || a.action_type).toLowerCase()}`);
  }
  const parts = [...seen.values()];
  const head = parts.slice(0, 3);
  const tail = parts.length > head.length ? ` (+ ${parts.length - head.length} more)` : "";
  return `Linked drug mechanisms (ChEMBL records, labels only): ${head.join("; ")}${tail}.`;
}

function modelsBlock(snap) {
  return snap.models
    .map((m) => `- ${m.slug} | ${m.one_line_preview} | persists: ${m.persistence.predicts_outlasting_drug}`)
    .join("\n");
}

function phenotypesBlock(pilot) {
  const p = pilot.phenotypes;
  return `- acute: ${p.acute}\n- tardive: ${p.tardive}\n- withdrawal: ${p.withdrawal}\n- chronic_persistent: ${p.chronic_persistent}`;
}

// Execution history per cell: the GLOBAL LEDGER only (latestAsks). A committed
// tranche ask that never executed is a PLANNING registration, not an ask — it
// participates in hash dedupe (knownHashes) but must not trigger the
// cross-profile/cap re-ask rules, or a re-planned tranche could never supersede
// its own unexecuted predecessor (measured 2026-10-02: the first P4-A commit
// blocked its own re-plan). The doctor's cap check also counts execution only.
function priorAsksByCell() {
  const byCell = new Map();
  for (const r of latestAsks()) {
    if (!r?.cell_id) continue;
    if (!byCell.has(r.cell_id)) byCell.set(r.cell_id, []);
    byCell.get(r.cell_id).push(r);
  }
  return byCell;
}

function buildVars(row, entry, snap, pilot) {
  return {
    gene: row.gene_symbol || row.target_id,
    protein: row.protein || "",
    uniprot: row.uniprot,
    tier: String(row.tier),
    layer: row.layer,
    entry_route: (row.entry_route || []).join(", "),
    perturbation: entry.perturbation,
    gtex_line: gtexLine(row),
    drug_actions_line: drugActionsLine(row),
    models_block: modelsBlock(snap),
    phenotypes_block: phenotypesBlock(pilot),
  };
}

function main() {
  const opts = parseArgs();
  const pilot = readJSON(PILOT_PATH);
  const freeze = verifyFreeze(pilot);
  const snap = loadSnapshot();
  const universe = readJSON(UNIVERSE_PATH);
  const priorByCell = priorAsksByCell();
  const hashes = knownHashes();
  if (opts.replace) {
    const { prior, hashes: replaced } = replaceableHashes(opts.stamp);
    if (prior) {
      for (const h of replaced) hashes.delete(h);
      console.log(`--replace: excluding ${replaced.size} hash(es) from this stamp's own unexecuted predecessor (${prior.asks?.length ?? 0} ask(s))`);
    }
  }
  const stamp = opts.stamp || stampUTC();

  const entries = [];
  let spec = null;
  if (opts.probe) {
    const probe = pilot.probes[opts.probe - 1];
    if (!probe) throw new Error(`no probe #${opts.probe} in the pre-registration`);
    const row = universeRow(universe.targets, probe.gene, probe);
    entries.push({ entry: { ...probe, role: "probe", why_in_pilot: probe.purpose }, row });
    spec = { id: `PROBE-${opts.probe}`, profile: "osler", consultation: 1, kind: "first" };
  } else {
    spec = RUN_SPECS[opts.run];
    if (opts.run !== "A") {
      // template-stability condition from the pre-registration: B/C may only be
      // planned on the SAME template version that P4-A ran (the acceptance
      // clock restarts on any template change — enforced by the tranche hash
      // recorded in every committed run; a missing A tranche blocks B/C).
      const committed = committedTranches().filter((t) => t.tranche.mode === "census-pilot-v1");
      const hasA = committed.some((t) => t.tranche.census_pilot?.run_id === "P4-A");
      if (!hasA) throw new Error("P4-A must be committed before B/C can be planned (pre-registration runs[].commit_condition)");
    }
    const probeGenes = new Set(pilot.probes.map((p) => p.gene));
    for (const t of pilot.targets) {
      if (probeGenes.has(t.gene)) throw new Error(`probe gene ${t.gene} leaked into the rated set — probes must stay disposable`);
      const row = universeRow(universe.targets, t.gene, t);
      entries.push({ entry: t, row });
    }
  }

  const asks = [];
  const refusals = [];
  let n = 0;
  for (const { entry, row } of entries) {
    const cellId = `T:${row.target_id}@${pertKey(entry.perturbation)}`;
    const priors = priorByCell.get(cellId) || [];
    const priorProfiles = new Set(priors.map((p) => p.profile));
    let kind = "first", consultation = null, of = null, profile = spec.profile;
    if (priors.length) {
      if (priorProfiles.has(profile)) {
        refusals.push({ cell_id: cellId, why: `already asked on profile ${profile} (§3 rule 2: a re-ask requires a different profile)` });
        continue;
      }
      if (priors.length >= 3) {
        refusals.push({ cell_id: cellId, why: "cell already has 3 asks (§3 rule 2: <=3 asks per cell, ever)" });
        continue;
      }
      kind = "depth";
      consultation = priors.length + 1;
      of = 3;
    }
    if (spec.consultation && kind === "first" && spec.consultation !== 1) {
      refusals.push({ cell_id: cellId, why: `run ${spec.id} expects consultation ${spec.consultation} but this cell has no prior asks — the run sequence is out of order` });
      continue;
    }
    if (spec.consultation && kind === "depth" && consultation !== spec.consultation) {
      refusals.push({ cell_id: cellId, why: `cell is due consultation ${consultation}, run ${spec.id} plans ${spec.consultation} — run B/C must plan the next consecutive consultation` });
      continue;
    }
    const vars = buildVars(row, entry, snap, pilot);
    let question = renderTemplate(TEMPLATE, vars);
    // The cap applies to the BASE render; the consultation suffix (131 chars
    // measured) is added after, with its own exact server-cap assertion. A
    // suffix-inclusive check here would double-count the margin and refuse
    // renders the relay accepts (measured 2026-10-02: CHRM1 base 5830).
    if (question.length > QUESTION_CAP) {
      refusals.push({ cell_id: cellId, why: `rendered question ${question.length} chars exceeds the base guard ${QUESTION_CAP} (relay cap 6000 minus suffix margin) — shrink the template, never at ask time` });
      continue;
    }
    if (kind === "depth") question += depthSuffix(consultation, of);
    if (question.length > 6000) {
      refusals.push({ cell_id: cellId, why: `suffix-inclusive question ${question.length} exceeds the relay's hard 6000-char cap` });
      continue;
    }
    const hash = questionHash(TEMPLATE_VERSION, cellId, question);
    if (hashes.has(hash)) { refusals.push({ cell_id: cellId, why: "question hash already asked or committed (§3 rule 2)" }); continue; }
    hashes.add(hash);
    n++;
    asks.push({
      ask_id: `${stamp}_${String(n).padStart(2, "0")}`,
      cell_id: cellId, phase: "T", template: TEMPLATE, template_version: TEMPLATE_VERSION,
      question_sha256: hash, profile, question_chars: question.length,
      kind, question, vars,
      consultation: consultation, of: of,
      census_role: entry.role,
      why_now: `census pilot ${spec.id}: ${entry.role} cell ${row.target_id}@${pertKey(entry.perturbation)}, consultation ${consultation ?? 1} of 3 on ${profile}, template ${TEMPLATE_VERSION}${entry.control_id ? " (control status is NEVER in the question)" : ""}`,
    });
  }

  const estSeconds = asks.reduce((s, a) => s + (LATENCY_S[a.profile] || 300) + PACE_S, 0);
  const estHours = Math.round((estSeconds / 3600) * 10) / 10;

  console.log("== census pilot planner " + spec.id + " — " + BANNER.slice(0, 48) + "…");
  console.log(`freeze verified: targets ${freeze.targets_sha256.slice(0, 12)}… rules ${freeze.rules_sha256.slice(0, 12)}… | snapshot: ${snap.n_models} models | pilot: ${pilot.targets.length} rated targets`);
  console.log(`proposed ${asks.length} ask(s), refused ${refusals.length}`);
  const byProfile = asks.reduce((m, a) => ((m[a.profile] = (m[a.profile] || 0) + 1), m), {});
  console.log(`profiles: ${JSON.stringify(byProfile)} | wall-clock estimate ~${estHours} h (budget ${opts.hours} h)`);
  for (const a of asks) {
    console.log(`\n[${a.ask_id}] ${a.cell_id}  profile=${a.profile}  chars=${a.question_chars}${a.kind !== "first" ? "  kind=" + a.kind + ` (${a.consultation} of ${a.of})` : ""}`);
    console.log(`  hash=${a.question_sha256.slice(0, 16)}…`);
    console.log(`  why_now: ${a.why_now}`);
  }
  for (const r of refusals) console.log(`REFUSED ${r.cell_id}: ${r.why}`);

  if (!opts.commit) { console.log("\n(dry run — nothing written; pass --commit --stamp <ts>)"); return; }
  if (estHours > opts.hours) {
    console.error(`FATAL: estimate ${estHours} h exceeds the ${opts.hours} h budget — shrink or raise --hours deliberately (never silently)`);
    process.exit(1);
  }
  const runDir = path.join(RUNS, stamp);
  fs.mkdirSync(runDir, { recursive: true });
  const tranche = {
    version: "tranche/1.0", lane: BANNER, mode: "census-pilot-v1",
    created_at_utc: new Date().toISOString(), stamp, cap: asks.length,
    hours_budget: opts.hours, wall_clock_estimate_s: estSeconds, wall_clock_estimate_hours: estHours,
    census_pilot: {
      run_id: spec.id, profile: spec.profile, template: TEMPLATE, template_version: TEMPLATE_VERSION,
      pilot_file: "engine/census/pilot_v1.json", pilot_sha256: sha256File(PILOT_PATH),
      snapshot_file: "engine/census/models_snapshot.json", snapshot_sha256: sha256File(SNAPSHOT_PATH),
      universe: "census/targets-v1.json", targets_sha256: freeze.targets_sha256,
      rules: "census/rules_v1.json", rules_sha256: freeze.rules_sha256,
    },
    refusals, asks,
  };
  writeJSON(path.join(runDir, "tranche.json"), tranche);
  console.log(`\nCOMMITTED: ${path.join(runDir, "tranche.json")} (${asks.length} asks)`);
}

try { main(); } catch (e) { console.error("FATAL: " + (e && (e.message || e.stack) || String(e))); process.exit(1); }
