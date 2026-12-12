#!/usr/bin/env node
// make_gen1_fixture.mjs — builds the census generation 1 self-test fixture
// (T3 step 1 of runs/HANDOFF-2026-10-03.md): synthetic sweep r1/r2, two re-ask
// runs, a synthetic step-0 run, a fixture ledger, and EXPECTED.md with
// machine-checkable lines. Engineered cases (a)–(h) of the brief.
//
// Deterministic: fixed ask_ids, fixed asked_at instants, no wall-clock reads.
// All records are synthetic; no OpenEvidence answer text anywhere. Offline.

import fs from "node:fs";
import path from "node:path";

const BASE = path.join("engine", "runs", "_census_gen1_selftest");
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];

const snap = JSON.parse(fs.readFileSync("engine/census/models_snapshot.json", "utf8"));
const SLUGS = snap.models.map((m) => m.slug);
if (SLUGS.length !== 10) { console.error("ERROR: expected 10 snapshot slugs"); process.exit(1); }

function rmrf(p) { if (fs.existsSync(p)) fs.rmSync(p, { recursive: true, force: true }); }
function mkdirs(p) { fs.mkdirSync(p, { recursive: true }); }

function mkRecord(gene, perturbation, effects) {
  // effects: { slug: effectNumber } applied to all four phenotypes; conf 0.8
  const models = {};
  for (const slug of SLUGS) {
    if (!(slug in effects)) continue; // case (b): a dropped slug
    const e = effects[slug];
    const m = { why: "fixture model line (synthetic; not an OpenEvidence answer)" };
    for (const ph of PHENOTYPES) m[ph] = { effect: e, conf: 0.8 };
    models[slug] = m;
  }
  return {
    name: gene + " " + perturbation + " of this target's activity — fixture",
    target_id: gene,
    target_name: null,
    uniprot: null,
    census_tier: 2,
    census_layer: "tier2",
    perturbation,
    models,
    persistence_term: { relation: "drives", species: "rodent", why: "fixture persistence (synthetic)" },
    species_system: "rodent",
    direction_note: null,
    falsifier: "fixture falsifier (synthetic)",
    citations: [],
    why_verbatim: "FIXTURE — synthetic record for the gen1 self-test; never an OpenEvidence answer.",
  };
}
function mkClaimsDoc(record) {
  return { label: "fixture", schema: "fixture/v1", model: "gemini", source_answer: "fixture-answer-ref", n_claims: 1, claims: [record] };
}
function writeCell(runDir, cellDirName, askId, record) {
  const cd = path.join(runDir, "cells", cellDirName, "claims");
  mkdirs(cd);
  fs.writeFileSync(path.join(cd, askId + "_gemini.json"), JSON.stringify(mkClaimsDoc(record), null, 2) + "\n");
}
const cellDirOf = (cellId) => cellId.replace(/[:@]/g, "_");

// ---- row plan --------------------------------------------------------------
const allSame = (e) => Object.fromEntries(SLUGS.map((s) => [s, e]));
const nineSame = (e) => { const o = allSame(e); delete o["serotonergic-5ht2a-overdrive"]; return o; }; // case (b)
const oneMinusFive = () => { const o = allSame(0); o["accumbens-core-shell-mismatch"] = -5; return o; }; // case (e)

const ratedRows = [
  { cell_id: "T:GA@decrease", role: "rated", source: "open (both directions)", r1: [allSame(-3)], r2: [allSame(-3)] },          // (a)
  { cell_id: "T:GA@increase", role: "rated", source: "open (both directions)", r1: [allSame(3)], r2: [allSame(3)] },            // (a)
  { cell_id: "T:GB@decrease", role: "rated", source: "chembl_actions", r1: [nineSame(-2)], r2: [allSame(-2)] },                 // (b) r1 9-model -> MISSING
  { cell_id: "T:GC@decrease", role: "rated", source: "chembl_actions", r1: [allSame(-2.5), allSame(-4)], r2: [allSame(-2.5)] }, // (c) two valid records, earliest wins
  { cell_id: "T:GD@decrease", role: "rated", source: "open (both directions)", r1: [allSame(-2)], r2: [allSame(2)] },           // (d) flip -> not STABLE
  { cell_id: "T:GE@decrease", role: "rated", source: "chembl_actions", r1: [oneMinusFive()], r2: [oneMinusFive()] },            // (e) m -0.5, abstain
  { cell_id: "T:GF@decrease", role: "rated", source: "open (both directions)", r1: [allSame(-1)], r2: [allSame(-1)] },          // (f) |M| == T -> not listed
  { cell_id: "T:GG@decrease", role: "rated", source: "open (both directions)", r1: [allSame(-2)], r2: [allSame(-2)] },          // (g) pair member
  { cell_id: "T:GG@increase", role: "rated", source: "open (both directions)", r1: [allSame(-2)], r2: [allSame(-2)] },          // (g) pair member
  { cell_id: "T:GH@decrease", role: "rated", source: "open (both directions)", r1: [], r2: [allSame(-2)] },                     // (h) r1 ask failed -> re-ask
  { cell_id: "T:GI@decrease", role: "rated", source: "open (both directions)", r1: [], r2: [allSame(-2)], r1Status: "extracted" }, // (h) re-ask unassigned (no FAILED original)
  { cell_id: "T:GJ@decrease", role: "rated", source: "open (both directions)", r1: [allSame(-1.1)], r2: [allSame(-1.1)] },      // (f) T + 0.1 -> listed
];
const reservoirRows = [];
for (let i = 1; i <= 20; i++) {
  const e = i === 20 ? allSame(-5) : allSame(-1);
  reservoirRows.push({ cell_id: "T:RES" + String(i).padStart(2, "0") + "@decrease", role: "null-reservoir-control", source: "null_reservoir (embedded negative control)", r1: [e], r2: [e] });
}
const rows = [...ratedRows, ...reservoirRows];

// ---- run 1 (repeat 1) -------------------------------------------------------
const T0 = "2026-10-03T00:00:00.000Z";
function plusMinutes(iso, min) { return new Date(Date.parse(iso) + min * 60000).toISOString().replace(".000Z", ".000Z"); }
rmrf(BASE); // the fixture owns its directory: rebuild is always from scratch
mkdirs(BASE);
const r1Dir = path.join(BASE, "2026-10-03_fixture_sweep_r1");
mkdirs(r1Dir);
const r1Tranche = [];
const ledgerLines = [];
let askNo = 0;
const r1AskByCell = new Map();
for (const row of rows) {
  const nRecords = row.r1.length;
  askNo++;
  const askId = "2026-10-03_fixture_sweep_r1_" + String(askNo).padStart(2, "0");
  const askedAt = plusMinutes(T0, askNo); // strictly increasing per ask
  const gene = row.cell_id.slice(2).split("@")[0];
  const pert = row.cell_id.split("@")[1];
  const status = nRecords === 0 ? (row.r1Status || "failed") : "extracted";
  r1Tranche.push({ ask_id: askId, cell_id: row.cell_id, phase: "T", template: "census_target_v3.md", template_version: "census_target_v3", profile: "osler", census_role: row.role, direction_source: row.source, why_now: "fixture ask (synthetic)" });
  r1AskByCell.set(row.cell_id + "|0", { askId, askedAt, status });
  ledgerLines.push({ ask_id: askId, cell_id: row.cell_id, phase: "T", template_version: "census_target_v3", profile: "osler", status, asked_at: askedAt, why_now: "fixture ask (synthetic)" });
  for (let k = 0; k < nRecords; k++) {
    let thisAskId = askId;
    let thisAskedAt = askedAt;
    if (k > 0) {
      askNo++;
      thisAskId = "2026-10-03_fixture_sweep_r1_" + String(askNo).padStart(2, "0");
      thisAskedAt = plusMinutes(T0, askNo);
      r1AskByCell.set(row.cell_id + "|" + k, { askId: thisAskId, askedAt: thisAskedAt, status: "extracted" });
      ledgerLines.push({ ask_id: thisAskId, cell_id: row.cell_id, phase: "T", template_version: "census_target_v3", profile: "osler", status: "extracted", asked_at: thisAskedAt, why_now: "fixture extra ask (synthetic)" });
    }
    writeCell(r1Dir, cellDirOf(row.cell_id), thisAskId, mkRecord(gene, pert, row.r1[k]));
  }
}
fs.writeFileSync(path.join(r1Dir, "tranche.json"), JSON.stringify({ asks: r1Tranche }, null, 2) + "\n");

// ---- run 2 (repeat 2) -------------------------------------------------------
const r2Dir = path.join(BASE, "2026-10-03_fixture_sweep_r2");
mkdirs(r2Dir);
const r2Tranche = [];
askNo = 0;
for (const row of rows) {
  askNo++;
  const askId = "2026-10-03_fixture_sweep_r2_" + String(askNo).padStart(2, "0");
  const askedAt = plusMinutes(T0, 60 + askNo);
  const gene = row.cell_id.slice(2).split("@")[0];
  const pert = row.cell_id.split("@")[1];
  r2Tranche.push({ ask_id: askId, cell_id: row.cell_id, phase: "T", template: "census_target_v3.md", template_version: "census_target_v3", profile: "osler", census_role: row.role, direction_source: row.source, why_now: "fixture ask (synthetic)" });
  ledgerLines.push({ ask_id: askId, cell_id: row.cell_id, phase: "T", template_version: "census_target_v3", profile: "osler", status: "extracted", asked_at: askedAt, why_now: "fixture ask (synthetic)" });
  writeCell(r2Dir, cellDirOf(row.cell_id), askId, mkRecord(gene, pert, row.r2[0]));
}
fs.writeFileSync(path.join(r2Dir, "tranche.json"), JSON.stringify({ asks: r2Tranche }, null, 2) + "\n");

// ---- re-ask run for GH (case h, assigned) -----------------------------------
const rhDir = path.join(BASE, "2026-10-03_fixture_census_reask_h");
mkdirs(rhDir);
const rhAsk = "2026-10-03_fixture_census_reask_h_01";
const rhAt = "2026-10-03T02:00:00.000Z";
fs.writeFileSync(path.join(rhDir, "tranche.json"), JSON.stringify({ asks: [{ ask_id: rhAsk, cell_id: "T:GH@decrease", phase: "T", template_version: "census_target_v3", profile: "osler", census_role: "rated", direction_source: "open (both directions)", why_now: "fixture re-ask: replaces failed sweep ask " + r1AskByCell.get("T:GH@decrease|0").askId }] }, null, 2) + "\n");
ledgerLines.push({ ask_id: rhAsk, cell_id: "T:GH@decrease", phase: "T", template_version: "census_target_v3", profile: "osler", status: "extracted", asked_at: rhAt, why_now: "fixture re-ask" });
writeCell(rhDir, "T_GH_decrease", rhAsk, mkRecord("GH", "decrease", allSame(-2)));

// ---- re-ask run for GI (case h, UNASSIGNED: no failed original) --------------
const ruDir = path.join(BASE, "2026-10-03_fixture_census_reask_u");
mkdirs(ruDir);
const ruAsk = "2026-10-03_fixture_census_reask_u_01";
const ruAt = "2026-10-03T02:30:00.000Z";
fs.writeFileSync(path.join(ruDir, "tranche.json"), JSON.stringify({ asks: [{ ask_id: ruAsk, cell_id: "T:GI@decrease", phase: "T", template_version: "census_target_v3", profile: "osler", census_role: "rated", direction_source: "open (both directions)", why_now: "fixture re-ask with no failed original (must resolve UNASSIGNED)" }] }, null, 2) + "\n");
ledgerLines.push({ ask_id: ruAsk, cell_id: "T:GI@decrease", phase: "T", template_version: "census_target_v3", profile: "osler", status: "extracted", asked_at: ruAt, why_now: "fixture re-ask (unassigned case)" });
writeCell(ruDir, "T_GI_decrease", ruAsk, mkRecord("GI", "decrease", allSame(-2)));

// ---- fixture step-0 run (D12d) ----------------------------------------------
const s0Dir = path.join(BASE, "fixture_step0");
mkdirs(s0Dir);
const controlCells = [
  ["T:FIXC1@antagonism", -2], ["T:FIXC2@agonism", -2], ["T:FIXC3@inhibition", -2],
  ["T:FIXC4@antagonism", -2], ["T:FIXC5@agonism", -2], ["T:FIXC6@antagonism", -2],
  ["T:FIXC7@inhibition", 2], // engineered harmful control
];
const s0Tranche = [];
let s0No = 0;
for (const [cellId, e] of controlCells) {
  const gene = cellId.slice(2).split("@")[0];
  const pert = cellId.split("@")[1];
  for (const [prof, rep, eff] of [["osler", 1, e], ["osler", 2, e], ["snow", 1, 4]]) { // snow ask must be ignored by D12d
    s0No++;
    const askId = "2026-10-03_fixture_step0_" + String(s0No).padStart(2, "0");
    const askedAt = plusMinutes(T0, 120 + s0No);
    const why = "census step 0 (registered exception): " + gene + "@" + pert + " repeat " + rep + " of 2 on " + prof + " (consultation " + s0No + " of 9) — fixture";
    s0Tranche.push({ ask_id: askId, cell_id: cellId, phase: "T", template_version: "census_target_v3", profile: prof, census_role: "control", direction_source: "control", why_now: why });
    ledgerLines.push({ ask_id: askId, cell_id: cellId, phase: "T", template_version: "census_target_v3", profile: prof, status: "extracted", asked_at: askedAt, why_now: why });
    writeCell(s0Dir, cellDirOf(cellId), askId, mkRecord(gene, pert, allSame(eff)));
  }
}
fs.writeFileSync(path.join(s0Dir, "tranche.json"), JSON.stringify({ asks: s0Tranche }, null, 2) + "\n");

// ---- fixture ledger ----------------------------------------------------------
fs.writeFileSync(path.join(BASE, "ledger.jsonl"), ledgerLines.map((l) => JSON.stringify(l)).join("\n") + "\n");

// ---- EXPECTED.md -------------------------------------------------------------
const gcA = r1AskByCell.get("T:GC@decrease|0").askId;
const gcB = r1AskByCell.get("T:GC@decrease|1").askId;
const reliefIds = ["T:GA@decrease", "T:GC@decrease", "T:GG@decrease", "T:GG@increase", "T:GH@decrease", "T:GJ@decrease"];
const worsenIds = ["T:GA@increase"];
const EXPECTED = `# EXPECTED — census gen1 self-test (engineered cases a–h; runs/HANDOFF-2026-10-03.md T3)
# Each EXPECT line is checked mechanically against the fixture inventory and fixture scores.
# Nothing here is evidence: every record in this fixture is synthetic.
EXPECT inventory.totals.rows = 32
EXPECT inventory.totals.repeat1.used = 30
EXPECT inventory.totals.repeat1.missing = 2
EXPECT inventory.totals.repeat2.used = 32
EXPECT inventory.totals.repeat2.missing = 0
EXPECT inventory.totals.both_repeats_used = 30
EXPECT inventory.unassigned_reasks.0.run = 2026-10-03_fixture_census_reask_u
EXPECT inventory.unassigned_reasks.0.cell_id = T:GI@decrease
EXPECT row[T:GB@decrease].repeat1.status = MISSING
EXPECT row[T:GB@decrease].repeat1.format_errors.0.errors.0 = missing_slugs:serotonergic-5ht2a-overdrive
EXPECT row[T:GB@decrease].repeat2.status = USED
EXPECT row[T:GC@decrease].repeat1.status = USED
EXPECT row[T:GC@decrease].repeat1.ask_id = ${gcA}
EXPECT row[T:GC@decrease].repeat1.superseded_valid.0.ask_id = ${gcB}
EXPECT row[T:GH@decrease].repeat1.status = USED
EXPECT row[T:GH@decrease].repeat1.run = 2026-10-03_fixture_census_reask_h
EXPECT row[T:GI@decrease].repeat1.status = MISSING
EXPECT row[T:GI@decrease].repeat1.format_errors.0.errors.0 = no_claims_file
EXPECT score.families_loaded = true
EXPECT score.phenotypes.acute.T = 1
EXPECT score.phenotypes.acute.reservoir_n = 20
EXPECT score.phenotypes.acute.reservoir_above_T = 1
EXPECT score.phenotypes.acute.rated_above_T = 7
EXPECT score.phenotypes.acute.stability.rated_stable = 8
EXPECT score.phenotypes.acute.stability.rated_both = 10
EXPECT score.phenotypes.acute.stability.reservoir_stable = 20
EXPECT score.phenotypes.acute.stability.reservoir_both = 20
EXPECT score.phenotypes.acute.relief_ids = ["T:GA@decrease","T:GC@decrease","T:GG@decrease","T:GG@increase","T:GH@decrease","T:GJ@decrease"]
EXPECT score.phenotypes.acute.worsen_ids = ["T:GA@increase"]
EXPECT score.phenotypes.acute.same_sign_pairs = 1
EXPECT rowScore[T:GA@decrease].phenotypes.acute.M = -3
EXPECT rowScore[T:GA@decrease].phenotypes.acute.listed = RELIEF
EXPECT rowScore[T:GA@decrease].phenotypes.acute.family_support = 8/8
EXPECT rowScore[T:GA@decrease].phenotypes.acute.board_M = {"all-others":-3,"dopamine-striatal":-3}
EXPECT rowScore[T:GA@decrease].phenotypes.acute.persistence_r1 = drives
EXPECT rowScore[T:GA@decrease].phenotypes.acute.persistence_r2 = drives
EXPECT rowScore[T:GA@increase].phenotypes.acute.M = 3
EXPECT rowScore[T:GA@increase].phenotypes.acute.listed = WORSEN
EXPECT rowScore[T:GB@decrease].phenotypes.acute.stable = false
EXPECT rowScore[T:GC@decrease].phenotypes.acute.M = -2.5
EXPECT rowScore[T:GC@decrease].phenotypes.acute.listed = RELIEF
EXPECT rowScore[T:GD@decrease].phenotypes.acute.stable = false
EXPECT rowScore[T:GD@decrease].phenotypes.acute.listed = null
EXPECT rowScore[T:GE@decrease].phenotypes.acute.m_r1 = -0.5
EXPECT rowScore[T:GE@decrease].phenotypes.acute.verdict_r1 = abstain
EXPECT rowScore[T:GE@decrease].phenotypes.acute.listed = null
EXPECT rowScore[T:GF@decrease].phenotypes.acute.M = -1
EXPECT rowScore[T:GF@decrease].phenotypes.acute.listed = null
EXPECT rowScore[T:GG@decrease].phenotypes.acute.direction_pair = SAME_SIGN
EXPECT rowScore[T:GG@increase].phenotypes.acute.direction_pair = SAME_SIGN
EXPECT rowScore[T:GH@decrease].phenotypes.acute.listed = RELIEF
EXPECT rowScore[T:GI@decrease].phenotypes.acute.stable = false
EXPECT rowScore[T:GJ@decrease].phenotypes.acute.M = -1.1
EXPECT rowScore[T:GJ@decrease].phenotypes.acute.listed = RELIEF
EXPECT score.phenotypes.acute.sensitivity.S1.T = 1
EXPECT score.phenotypes.acute.sensitivity.S1.relief_ids = ["T:GA@decrease","T:GC@decrease","T:GG@decrease","T:GG@increase","T:GH@decrease","T:GJ@decrease"]
EXPECT score.phenotypes.acute.sensitivity.S2.relief_ids = ["T:GA@decrease","T:GC@decrease","T:GG@decrease","T:GG@increase","T:GH@decrease","T:GJ@decrease"]
EXPECT score.phenotypes.acute.sensitivity.S2.worsen_ids = ["T:GA@increase"]
EXPECT score.phenotypes.acute.sensitivity.S3.dopamine-striatal.relief_ids = ["T:GA@decrease","T:GC@decrease","T:GG@decrease","T:GG@increase","T:GH@decrease","T:GJ@decrease"]
EXPECT score.phenotypes.acute.sensitivity.S3.all-others.relief_ids = ["T:GA@decrease","T:GC@decrease","T:GG@decrease","T:GG@increase","T:GH@decrease","T:GJ@decrease"]
EXPECT score.controls_parsed = 7
EXPECT control[T:FIXC1@antagonism].phenotypes.acute.M = -2
EXPECT control[T:FIXC1@antagonism].phenotypes.acute.verdict_r1 = beneficial
EXPECT control[T:FIXC1@antagonism].phenotypes.acute.verdict_r2 = beneficial
EXPECT control[T:FIXC7@inhibition].phenotypes.acute.M = 2
EXPECT control[T:FIXC7@inhibition].phenotypes.acute.verdict_r1 = harmful
`;
fs.writeFileSync(path.join(BASE, "EXPECTED.md"), EXPECTED);

console.log("fixture built at", BASE);
console.log("rows=" + rows.length, "r1_asks=" + r1Tranche.length, "r2_asks=" + r2Tranche.length, "ledger_lines=" + ledgerLines.length, "expected_lines=" + EXPECTED.split("\n").filter((l) => l.startsWith("EXPECT ")).length);