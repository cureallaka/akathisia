#!/usr/bin/env node
// gen1_inventory.mjs — census generation 1 inventory (T1 of runs/HANDOFF-2026-10-03.md).
//
// Implements D1–D4 as pinned in the brief §6:
//   D1 rows = tranche cell_id (never gene alone);
//   D2 repeat assignment (sweep r1/r2; re-ask runs resolve via the ledger's
//      same-cell failed sweep ask, asked earlier; ambiguous → UNASSIGNED);
//   D3 format validity per record (one record; target_id = tranche gene; all 10
//      snapshot slugs, case-insensitive; every model×phenotype effect numeric in
//      -5..+5, a null tolerated only when that model's why records an abstention;
//      conf 0..1; persistence_term.relation present; falsifier non-empty; the
//      producing ask is profile osler / template census_target_v3);
//   D4 selection: earliest asked_at among format-valid records; later valid
//      ones listed as superseded_valid; none valid → MISSING.
//
// Records are read from cells/<cell>/claims/*.json (one per cell, staged).
// Effect values are read only to apply D3 and are NEVER emitted; why strings
// are read only for the abstention test and NEVER emitted. Output carries ids,
// paths, enums, hashes and counts only (brief §0 rule 10, §8).
//
// Offline, deterministic, no network, no model call. Not a score: bookkeeping.

import fs from "node:fs";
import path from "node:path";

const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const BANNER =
  "HYPOTHESIS WING — census generation 1 inventory (T1). Coverage and provenance bookkeeping over banked sweep records; model-consistency accounting, never evidence, never treatment guidance. Emits ids, paths, enums and counts only.";

function parseArgs() {
  const o = { ledger: "engine/ledger/asks.jsonl", out: "engine/census/gen1/inventory.json", runs: null };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--ledger") o.ledger = a[++i];
    else if (a[i] === "--out") o.out = a[++i];
    else if (a[i] === "--runs") o.runs = a[++i].split(",").map((s) => s.trim()).filter(Boolean);
  }
  return o;
}

function readJSON(p) {
  return JSON.parse(fs.readFileSync(p, "utf8"));
}

// ---- ledger ---------------------------------------------------------------
function loadLedgerLastState(ledgerPath) {
  const lines = fs.readFileSync(ledgerPath, "utf8").split(/\r?\n/).filter((l) => l.trim());
  const last = new Map(); // ask_id -> current (last) line
  for (const l of lines) {
    const o = JSON.parse(l);
    last.set(o.ask_id, o);
  }
  return last;
}

// ---- tranches / rows ------------------------------------------------------
function trancheAsks(runDir) {
  const t = readJSON(path.join(runDir, "tranche.json"));
  return Array.isArray(t) ? t : t.asks || [];
}

function cellParts(cellId) {
  const body = cellId.startsWith("T:") ? cellId.slice(2) : cellId;
  const at = body.indexOf("@");
  return { gene: at >= 0 ? body.slice(0, at) : body, perturbation: at >= 0 ? body.slice(at + 1) : null };
}

// ---- run classification ---------------------------------------------------
function runKind(name) {
  if (/_sweep_r1$/.test(name)) return { kind: "sweep", repeat: 1 };
  if (/_sweep_r2$/.test(name)) return { kind: "sweep", repeat: 2 };
  if (/_census_reask_/.test(name)) return { kind: "reask", repeat: null };
  return { kind: "other", repeat: null };
}

// claims file name -> producing ask_id (strips extractor or _recover suffix)
function askIdFromClaimsFileName(f) {
  const base = f.replace(/\.json$/, "");
  if (base.endsWith("_recover")) return base.slice(0, -"_recover".length);
  const cut = base.lastIndexOf("_");
  return cut >= 0 ? base.slice(0, cut) : base;
}

// ---- D3 format gate -------------------------------------------------------
function d3Validate(record, row, askState, slugSetLower) {
  const errors = [];
  const toleratedNulls = [];
  if (!record) return { errors: ["no_record"], toleratedNulls };
  if (record.target_id !== row.gene) errors.push("target_id_mismatch:" + String(record.target_id));
  const models = record.models && typeof record.models === "object" ? record.models : {};
  const present = new Set(Object.keys(models).map((s) => s.toLowerCase()));
  const missing = [...slugSetLower].filter((s) => !present.has(s));
  if (missing.length) errors.push("missing_slugs:" + missing.join("|"));
  for (const [slugRaw, m] of Object.entries(models)) {
    const slug = String(slugRaw).toLowerCase();
    const why = m && typeof m.why === "string" ? m.why : "";
    const abstains = /abstain/i.test(why);
    for (const ph of PHENOTYPES) {
      const cell = m ? m[ph] : undefined;
      const eff = cell ? cell.effect : undefined;
      if (eff === null || eff === undefined) {
        if (!abstains) errors.push("effect_null_without_abstention:" + slug + ":" + ph);
        else toleratedNulls.push(slug + ":" + ph);
      } else if (typeof eff !== "number" || !Number.isFinite(eff) || eff < -5 || eff > 5) {
        errors.push("effect_invalid:" + slug + ":" + ph);
      }
      const conf = cell ? cell.conf : undefined;
      if (typeof conf !== "number" || !Number.isFinite(conf) || conf < 0 || conf > 1) {
        errors.push("conf_invalid:" + slug + ":" + ph);
      }
    }
  }
  const rel = record.persistence_term && record.persistence_term.relation;
  if (!rel) errors.push("persistence_relation_missing");
  if (!record.falsifier || !String(record.falsifier).trim()) errors.push("falsifier_empty");
  if (askState) {
    if (askState.profile !== "osler") errors.push("ask_profile:" + askState.profile);
    if (askState.template_version !== "census_target_v3") errors.push("ask_template:" + askState.template_version);
  } else {
    errors.push("ask_not_in_ledger");
  }
  return { errors, toleratedNulls };
}

// ---- main -----------------------------------------------------------------
const args = parseArgs();

let runDirs = args.runs;
if (!runDirs) {
  const all = fs.readdirSync("engine/runs").filter((d) => {
    const k = runKind(d);
    return (k.kind === "sweep" || k.kind === "reask") && !d.startsWith("_census_gen1_selftest"); // self-test fixture never leaks into a real run
  });
  runDirs = ["engine/runs/2026-10-02_census_sweep_r1", "engine/runs/2026-10-02_census_sweep_r2", ...all.map((d) => "engine/runs/" + d).filter((d) => /_census_reask_/.test(d))];
}
runDirs = [...new Set(runDirs)];

const lastState = loadLedgerLastState(args.ledger);

// census (phase T) distinct ask_ids per cell — lifetime count (D10 CAP_EXCEEDED input)
const censusAskIdsByCell = new Map();
for (const o of lastState.values()) {
  if (o.phase !== "T") continue;
  if (!censusAskIdsByCell.has(o.cell_id)) censusAskIdsByCell.set(o.cell_id, new Set());
  censusAskIdsByCell.get(o.cell_id).add(o.ask_id);
}

// rows from the repeat-1 tranche; cross-check the repeat-2 tranche cell_id set
const r1Dir = runDirs.find((d) => runKind(d).kind === "sweep" && runKind(d).repeat === 1);
const r2Dir = runDirs.find((d) => runKind(d).kind === "sweep" && runKind(d).repeat === 2);
if (!r1Dir || !r2Dir) {
  console.error("ERROR: both sweep runs must be present");
  process.exit(1);
}
const r1Asks = trancheAsks(r1Dir);
const r2Asks = trancheAsks(r2Dir);
const r1Cells = new Set(r1Asks.map((a) => a.cell_id));
const r2Cells = new Set(r2Asks.map((a) => a.cell_id));
const notes = [];
let cellSetDiff = 0;
for (const c of r1Cells) if (!r2Cells.has(c)) cellSetDiff++;
for (const c of r2Cells) if (!r1Cells.has(c)) cellSetDiff++;
if (cellSetDiff !== 0) notes.push("tranche_cell_id_set_diff_r1_vs_r2=" + cellSetDiff);

// sweep ask_id per (cell, repeat) — for MISSING entries with no candidates
const sweepAskByCellRepeat = new Map(); // `${cellId}|${repeat}` -> ask_id
for (const [runDir, rep] of [[r1Dir, 1], [r2Dir, 2]]) {
  for (const a of trancheAsks(runDir)) sweepAskByCellRepeat.set(a.cell_id + "|" + rep, a.ask_id);
}

// re-ask runs and their D2 assignment
const reaskRuns = runDirs.filter((d) => runKind(d).kind === "reask").sort();
const reaskAssignment = new Map(); // runName -> { repeat, unassigned_reason }
const unassignedReasks = [];
for (const runDir of reaskRuns) {
  const runName = path.basename(runDir);
  const asks = trancheAsks(runDir);
  const perAsk = [];
  for (const a of asks) {
    const st = lastState.get(a.ask_id);
    const askedAt = st ? st.asked_at : null;
    const failedSweep = [];
    if (askedAt) {
      for (const o of lastState.values()) {
        if (o.phase !== "T" || o.cell_id !== a.cell_id || o.status !== "failed") continue;
        const owner = runDirs.find((d) => o.ask_id.startsWith(path.basename(d) + "_"));
        if (!owner) continue;
        const k = runKind(owner);
        if (k.kind !== "sweep") continue;
        if (o.asked_at < askedAt) failedSweep.push({ ask_id: o.ask_id, repeat: k.repeat });
      }
    }
    const repeats = [...new Set(failedSweep.map((f) => f.repeat))];
    let repeat = null;
    let reason = null;
    if (!askedAt) reason = "ask_not_in_ledger";
    else if (repeats.length === 1) repeat = repeats[0];
    else if (repeats.length === 0) reason = "no_failed_sweep_ask_before_reask";
    else reason = "ambiguous_repeats:" + repeats.join("|");
    perAsk.push({ ask_id: a.ask_id, cell_id: a.cell_id, repeat, reason });
    if (repeat === null) {
      unassignedReasks.push({ run: runName, ask_id: a.ask_id, cell_id: a.cell_id, reason });
    }
  }
  const reps = [...new Set(perAsk.map((p) => p.repeat).filter((r) => r !== null))];
  if (reps.length === 1) reaskAssignment.set(runName, { repeat: reps[0], perAsk });
  else {
    reaskAssignment.set(runName, { repeat: null, perAsk });
    if (reps.length > 1) notes.push("reask_run_mixed_repeats:" + runName);
  }
}

// candidates per (cell, repeat) from cell-dir claims files
const dirToCell = new Map(); // dir name -> cell_id, from the tranches
for (const c of r1Cells) dirToCell.set(c.replace(/[:@]/g, "_"), c);
const candidatesByCellRepeat = new Map(); // key -> [candidate]
function addCandidate(cellId, repeat, runName, cellDirRel) {
  const key = cellId + "|" + repeat;
  if (!candidatesByCellRepeat.has(key)) candidatesByCellRepeat.set(key, []);
  candidatesByCellRepeat.get(key).push({ cell_id: cellId, repeat, run: runName, cell_dir: cellDirRel });
}
const unexpectedCellDirs = [];
for (const runDir of runDirs) {
  const runName = path.basename(runDir);
  const k = runKind(runDir);
  const cellsRoot = path.join(runDir, "cells");
  if (!fs.existsSync(cellsRoot)) continue;
  for (const cell of fs.readdirSync(cellsRoot).sort()) {
    const claimsDir = path.join(cellsRoot, cell, "claims");
    if (!fs.existsSync(claimsDir)) continue;
    const cellId = dirToCell.get(cell);
    if (!cellId) {
      unexpectedCellDirs.push(runName + "/" + cell);
      continue;
    }
    const repeats = [];
    if (k.kind === "sweep") repeats.push(k.repeat);
    else if (k.kind === "reask") {
      const asg = reaskAssignment.get(runName);
      if (asg && asg.repeat !== null) repeats.push(asg.repeat);
      else continue; // unassigned: excluded (D2)
    }
    const cellDirRel = (runDir.replace(/\\/g, "/") + "/cells/" + cell).replace(/^\.\//, "");
    for (const rep of repeats) addCandidate(cellId, rep, runName, cellDirRel);
  }
}
if (unexpectedCellDirs.length) notes.push("unexpected_cell_dirs:" + unexpectedCellDirs.join(","));

// model slugs (D3)
const snap = readJSON("engine/census/models_snapshot.json");
const slugList = (snap.models || []).map((m) => m.slug).filter(Boolean);
const slugSetLower = new Set(slugList.map((s) => s.toLowerCase()));
if (slugList.length !== 10) notes.push("models_snapshot_slugs=" + slugList.length);

// build per-row inventory
const rows = [];
for (const a of r1Asks.slice().sort((x, y) => (x.cell_id < y.cell_id ? -1 : 1))) {
  const cellId = a.cell_id;
  const { gene, perturbation } = cellParts(cellId);
  const row = {
    cell_id: cellId,
    gene,
    perturbation,
    census_role: a.census_role,
    direction_source: a.direction_source,
    repeat1: null,
    repeat2: null,
    lifetime_census_asks: (censusAskIdsByCell.get(cellId) || new Set()).size,
  };
  row.cap_exceeded = row.lifetime_census_asks > 3;

  for (const rep of [1, 2]) {
    const cands = (candidatesByCellRepeat.get(cellId + "|" + rep) || []).slice();
    const examined = [];
    for (const c of cands) {
      const claimsDir = path.join(c.cell_dir, "claims");
      const files = fs.readdirSync(claimsDir).filter((f) => f.endsWith(".json") && !f.endsWith(".raw.json")).sort();
      // last extraction wins per ask (mirrors check_record_format.mjs)
      const byAsk = new Map();
      for (const f of files) {
        const askId = askIdFromClaimsFileName(f);
        byAsk.set(askId, f);
      }
      for (const [askId, f] of [...byAsk.entries()].sort((x, y) => (x[0] < y[0] ? -1 : 1))) {
        const claimsFile = c.cell_dir + "/claims/" + f;
        let doc = null;
        let nClaims = null;
        let record = null;
        let readError = null;
        try {
          doc = readJSON(path.join(claimsDir, f));
          nClaims = Array.isArray(doc.claims) ? doc.claims.length : null;
          if (nClaims === 1) record = doc.claims[0];
        } catch (e) {
          readError = "claims_unparseable";
        }
        const st = lastState.get(askId) || null;
        const { errors, toleratedNulls } = record
          ? d3Validate(record, { gene }, st, slugSetLower)
          : { errors: [readError || (nClaims === 0 ? "claims_empty" : "claims_count_" + nClaims)], toleratedNulls: [] };
        examined.push({
          run: c.run,
          ask_id: askId,
          asked_at: st ? st.asked_at : null,
          claims_file: claimsFile,
          errors,
          tolerated_null_effects: toleratedNulls,
          valid: record ? errors.length === 0 : false,
        });
      }
    }
    // MISSING with no candidate at all: name the failed sweep ask from the ledger
    if (examined.length === 0) {
      const sweepAskId = sweepAskByCellRepeat.get(cellId + "|" + rep) || null;
      const st = sweepAskId ? lastState.get(sweepAskId) : null;
      examined.push({
        run: sweepAskId ? String(sweepAskId).replace(/_\d+$/, "") : null,
        ask_id: sweepAskId,
        asked_at: st ? st.asked_at : null,
        claims_file: null,
        errors: ["no_claims_file", st && st.status ? "ask_status:" + st.status : "ask_status:unknown"],
        tolerated_null_effects: [],
        valid: false,
      });
    }
    const valid = examined.filter((e) => e.valid);
    valid.sort((x, y) => {
      const ax = x.asked_at || "9999";
      const ay = y.asked_at || "9999";
      if (ax !== ay) return ax < ay ? -1 : 1;
      if (x.run !== y.run) return x.run < y.run ? -1 : 1;
      return x.ask_id < y.ask_id ? -1 : 1;
    });
    if (valid.length >= 2) notes.push("asked_at_tie_checked:" + cellId + "|r" + rep);
    const used = valid[0] || null;
    const invalid = examined.filter((e) => !e.valid);
    const superseded = valid.slice(1).map((e) => ({ run: e.run, ask_id: e.ask_id, asked_at: e.asked_at, claims_file: e.claims_file }));
    const entry = {
      status: used ? "USED" : "MISSING",
      run: used ? used.run : (examined[0] ? examined[0].run : null),
      ask_id: used ? used.ask_id : (examined[0] ? examined[0].ask_id : null),
      asked_at: used ? used.asked_at : (examined[0] ? examined[0].asked_at : null),
      claims_file: used ? used.claims_file : (examined[0] ? examined[0].claims_file : null),
      format_errors: invalid.map((e) => ({ run: e.run, ask_id: e.ask_id, claims_file: e.claims_file, errors: e.errors })),
      superseded_valid: superseded,
    };
    if (used && used.tolerated_null_effects.length) entry.null_effects_tolerated = used.tolerated_null_effects;
    row["repeat" + rep] = entry;
  }
  rows.push(row);
}

// totals
const totals = { rows: rows.length, repeat1: { used: 0, missing: 0 }, repeat2: { used: 0, missing: 0 }, both_repeats_used: 0 };
for (const r of rows) {
  if (r.repeat1.status === "USED") totals.repeat1.used++;
  else totals.repeat1.missing++;
  if (r.repeat2.status === "USED") totals.repeat2.used++;
  else totals.repeat2.missing++;
  if (r.repeat1.status === "USED" && r.repeat2.status === "USED") totals.both_repeats_used++;
}

const out = {
  banner: BANNER,
  artifact: "engine/census/gen1/inventory.json",
  generated_by: "engine/census/gen1_inventory.mjs",
  definitions: "D1-D4 as pinned in runs/HANDOFF-2026-10-03.md §6; REGISTRATION.json lands in T2 before any score exists",
  inputs: {
    ledger: args.ledger,
    runs: runDirs.sort(),
    models_snapshot: "engine/census/models_snapshot.json",
  },
  notes,
  unassigned_reasks: unassignedReasks,
  totals,
  rows,
};

fs.mkdirSync(path.dirname(args.out), { recursive: true });
fs.writeFileSync(args.out, JSON.stringify(out, null, 2) + "\n");
console.log(
  "inventory written:", args.out,
  "| rows:", totals.rows,
  "| r1 used/missing:", totals.repeat1.used + "/" + totals.repeat1.missing,
  "| r2 used/missing:", totals.repeat2.used + "/" + totals.repeat2.missing,
  "| both:", totals.both_repeats_used,
  "| unassigned_reasks:", unassignedReasks.length,
  "| notes:", notes.length ? notes.join("; ") : "none"
);
const missing1 = rows.filter((r) => r.repeat1.status === "MISSING").map((r) => r.cell_id);
const missing2 = rows.filter((r) => r.repeat2.status === "MISSING").map((r) => r.cell_id);
console.log("r1_missing:", missing1.join(",") || "none");
console.log("r2_missing:", missing2.join(",") || "none");
console.log("cap_exceeded_rows:", rows.filter((r) => r.cap_exceeded).map((r) => r.cell_id + ":" + r.lifetime_census_asks).join(",") || "none");
const sup = rows.flatMap((r) => [r.repeat1, r.repeat2].map((e, i) => (e.superseded_valid.length ? r.cell_id + "|r" + (i + 1) + ":" + e.superseded_valid.map((s) => s.run).join("+") : null)).filter(Boolean));
console.log("superseded_valid:", sup.join(";") || "none");