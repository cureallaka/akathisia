#!/usr/bin/env node
// score_gen1.mjs — census generation 1 scorer (T3 step 2 of runs/HANDOFF-2026-10-03.md).
//
// Implements D5–D12 exactly as pinned in engine/census/gen1/REGISTRATION.json
// (copied verbatim from the brief §6). Consumes the T1 inventory; reads each
// USED repeat's claims record; emits per-phenotype floors, screening shortlists
// (RELIEF/WORSEN), flags, sensitivity analyses and headline diagnostics.
//
// HYPOTHESIS WING artifact: model-consistency values computed from extracted
// matrices; never evidence, never treatment guidance, never a ranking. The
// family/board lens is the DRAFT assignment (model_families_DRAFT.json, loaded
// read-only) — exploratory, never registered, never evidence.
//
// Deterministic and byte-stable: no wall-clock reads; ids, enums and numbers
// only (no why strings, no citation titles, no answer text). Offline.

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";

const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const BANNER =
  "HYPOTHESIS WING — census generation 1 screening shortlist scores (T3). Model-consistency values over banked sweep records; never evidence, never treatment guidance; a row here is a mechanism hypothesis to check, never a reason for any person to start, stop, or change a medication (AGENTS.md rules 1, 5).";
const DRAFT_LABEL =
  "DRAFT lens: families and boards come from model_families_DRAFT.json (read-only, never registered). Family and board values are exploratory consistency lenses, never evidence, never voted across.";

function parseArgs() {
  const o = { step0: "engine/runs/2026-10-02_census_step0" };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--inventory") o.inventory = a[++i];
    else if (a[i] === "--registration") o.registration = a[++i];
    else if (a[i] === "--out") o.out = a[++i];
    else if (a[i] === "--step0") o.step0 = a[++i];
  }
  if (!o.inventory || !o.registration || !o.out) {
    console.error("ERROR: --inventory <f> --registration <f> --out <f> required");
    process.exit(1);
  }
  return o;
}
const readJSON = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const sha256File = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");
const r10 = (x) => (x === null || x === undefined ? null : Number(Number(x).toFixed(10)));
const round2 = (x) => (x === null || x === undefined ? null : Number(Number(x).toFixed(2)));
const mean = (a) => (a.length ? a.reduce((s, x) => s + x, 0) / a.length : null);

// D5 verdict: the sign rule of v2's verdictOf (engine/census/score_census.mjs line 54)
const verdictOf = (cells) => {
  const n = cells.length;
  if (n < 2) return "abstain";
  const neg = cells.filter((x) => x.effect < 0).length, pos = cells.filter((x) => x.effect > 0).length;
  return neg > pos ? "beneficial" : pos > neg ? "harmful" : "split";
};
// D8 floor: nearest-rank 95th percentile of the ascending |M| list
const percentile95 = (absValues) => {
  if (!absValues.length) return null;
  const arr = [...absValues].sort((a, b) => a - b);
  return arr[Math.ceil(0.95 * arr.length) - 1];
};

const args = parseArgs();
const inv = readJSON(args.inventory);
const regSha = sha256File(args.registration);
const invSha = sha256File(args.inventory);

const snap = readJSON("engine/census/models_snapshot.json");
const SLUGS = snap.models.map((m) => m.slug);
const slugLower = SLUGS.map((s) => s.toLowerCase());

// DRAFT family/board lens (read-only; never registered)
const famDoc = readJSON("engine/census/model_families_DRAFT.json");
const families = famDoc.families && !Array.isArray(famDoc.families) ? famDoc.families : Object.fromEntries((famDoc.families || []).map((f) => [f.id, f]));
const boards = famDoc.boards || {};
const familyIds = Object.keys(families);
const familyMembers = {}; // fam id -> lowercase slugs
for (const fid of familyIds) {
  const f = families[fid];
  familyMembers[fid] = ((f && (f.models || f.model_slugs || f.members)) || []).map((s) => String(s).toLowerCase());
}
const boardSlugs = {}; // board -> lowercase slugs (union of member families); boards[bn] may be the family-id array itself
for (const [bn, bv] of Object.entries(boards)) {
  const famList = Array.isArray(bv) ? bv : ((bv && (bv.models || bv.family_ids)) || []);
  const slugs = [];
  for (const fid of famList) for (const s of familyMembers[fid] || []) slugs.push(s);
  boardSlugs[bn] = slugs;
}

// direction provenance (read-only): target_id|term -> {source, note}
const dirRows = readJSON("engine/census/directions_v2.json").rows || [];
const dirByKey = new Map(dirRows.map((r) => [r.target_id + "|" + r.term, r]));

const notes = [];
function loadRepeatRecord(entry) {
  if (!entry || entry.status !== "USED" || !entry.claims_file) return null;
  const doc = readJSON(entry.claims_file);
  const n = Array.isArray(doc.claims) ? doc.claims.length : -1;
  if (n !== 1) {
    notes.push("claims_count_not_1:" + entry.claims_file + ":" + n);
    return null;
  }
  return doc.claims[0];
}
function modelsOf(record) {
  const byKey = {};
  const raw = (record && record.models) || {};
  for (const [k, v] of Object.entries(raw)) {
    const lk = String(k).toLowerCase();
    if (slugLower.includes(lk)) byKey[lk] = v;
    else notes.push("unexpected_model_key:" + (record ? record.target_id : "?") + ":" + k);
  }
  return byKey;
}
function repeatStats(byKey, ph) {
  const effs = [];
  const signal = [];
  let tolerated = 0;
  for (const slug of slugLower) {
    const m = byKey[slug];
    const cell = m ? m[ph] : undefined;
    const eff = cell ? cell.effect : undefined;
    if (eff === null || eff === undefined) {
      if (m && typeof m.why === "string" && /abstain/i.test(m.why)) tolerated++;
      else notes.push("effect_missing_without_abstention:" + ph + ":" + slug);
      continue;
    }
    if (typeof eff !== "number" || !Number.isFinite(eff)) {
      notes.push("effect_not_numeric:" + ph + ":" + slug);
      continue;
    }
    effs.push(eff);
    if (Math.abs(eff) >= 1) signal.push({ effect: eff, conf: cell.conf === undefined || cell.conf === null ? 0 : cell.conf });
  }
  return {
    m: r10(mean(effs)),
    n_signal: signal.length,
    verdict: verdictOf(signal),
    conf_mean: signal.length ? r10(mean(signal.map((x) => x.conf))) : null,
    mean_signal_effect_v2: signal.length ? round2(mean(signal.map((x) => x.effect))) : null, // v2 semantics (toFixed 2)
    tolerated_nulls: tolerated,
  };
}
function boardMean(byKey, ph, slugs) {
  const effs = [];
  for (const slug of slugs) {
    const m = byKey[slug];
    const cell = m ? m[ph] : undefined;
    const eff = cell ? cell.effect : undefined;
    if (typeof eff === "number" && Number.isFinite(eff)) effs.push(eff);
  }
  return effs.length ? r10(mean(effs)) : null;
}

// ---- per-row repeat stats ----------------------------------------------------
const rowList = [...inv.rows].sort((a, b) => (a.cell_id < b.cell_id ? -1 : 1));
const rowsOut = {};
const ctx = {}; // cell_id -> { byKeys: {1,2} }
for (const row of rowList) {
  const entry = {
    gene: row.gene,
    perturbation: row.perturbation,
    census_role: row.census_role,
    direction_source: row.direction_source,
    lifetime_census_asks: row.lifetime_census_asks,
    cap_exceeded: row.cap_exceeded,
    repeat1: null,
    repeat2: null,
    phenotypes: {},
  };
  ctx[row.cell_id] = { byKeys: {} };
  for (const rep of [1, 2]) {
    const invEntry = row["repeat" + rep];
    const rec = loadRepeatRecord(invEntry);
    if (!rec) {
      entry["repeat" + rep] = {
        status: invEntry ? invEntry.status : "MISSING",
        run: invEntry ? invEntry.run : null,
        ask_id: invEntry ? invEntry.ask_id : null,
        claims_file: invEntry ? invEntry.claims_file : null,
        persistence_relation: null,
        phenotypes: null,
      };
      continue;
    }
    const byKey = modelsOf(rec);
    ctx[row.cell_id].byKeys[rep] = byKey;
    const phStats = {};
    for (const ph of PHENOTYPES) phStats[ph] = repeatStats(byKey, ph);
    entry["repeat" + rep] = {
      status: "USED",
      run: invEntry.run,
      ask_id: invEntry.ask_id,
      claims_file: invEntry.claims_file,
      persistence_relation: rec.persistence_term && rec.persistence_term.relation ? rec.persistence_term.relation : null,
      phenotypes: phStats,
    };
  }
  rowsOut[row.cell_id] = entry;
}

// ---- D6/D7/D8/D9/D10/D11/D12 per phenotype -----------------------------------
const phenotypesOut = {};
const flagEntries = {}; // ph -> {relief: [], worsen: []}
for (const ph of PHENOTYPES) {
  // D6 stability + D7 row value
  for (const e of Object.values(rowsOut)) {
    const s1 = e.repeat1 && e.repeat1.phenotypes ? e.repeat1.phenotypes[ph] : null;
    const s2 = e.repeat2 && e.repeat2.phenotypes ? e.repeat2.phenotypes[ph] : null;
    const both = Boolean(s1 && s2);
    const stable = Boolean(both && s1.verdict === s2.verdict && (s1.verdict === "beneficial" || s1.verdict === "harmful"));
    const M = both && s1.m !== null && s2.m !== null ? r10((s1.m + s2.m) / 2) : null;
    e.phenotypes[ph] = { stable, M, listed: null, direction_pair: null, family_support: null, board_M: null };
  }
  const reservoir = rowList.filter((r) => r.census_role === "null-reservoir-control").map((r) => rowsOut[r.cell_id]);
  const rated = rowList.filter((r) => r.census_role === "rated").map((r) => rowsOut[r.cell_id]);
  const withM = (arr) => arr.filter((e) => e.phenotypes[ph].M !== null);

  // D8 floor
  const T = percentile95(withM(reservoir).map((e) => Math.abs(e.phenotypes[ph].M)));

  // D9 shortlist (sign agreement with the row's verdict)
  const listedIf = (e, floor, mValue) => {
    const v = e.phenotypes[ph];
    if (!v.stable || mValue === null || floor === null) return null;
    if (!(Math.abs(mValue) > floor)) return null;
    const verd = (e.repeat1.phenotypes && e.repeat1.phenotypes[ph]) ? e.repeat1.phenotypes[ph].verdict : null;
    if (verd === "beneficial" && mValue < 0) return "RELIEF";
    if (verd === "harmful" && mValue > 0) return "WORSEN";
    return null;
  };
  const relief = [];
  const worsen = [];
  for (const e of rated) {
    const tag = listedIf(e, T, e.phenotypes[ph].M);
    if (tag === "RELIEF") { e.phenotypes[ph].listed = "RELIEF"; relief.push(e); }
    else if (tag === "WORSEN") { e.phenotypes[ph].listed = "WORSEN"; worsen.push(e); }
  }
  const byId = (e) => "T:" + e.gene + "@" + e.perturbation;
  relief.sort((a, b) => (byId(a) < byId(b) ? -1 : 1));
  worsen.sort((a, b) => (byId(a) < byId(b) ? -1 : 1));

  // D10 DIRECTION_PAIR (both directions of a gene listed under one phenotype)
  const byGene = new Map();
  for (const e of [...relief, ...worsen]) {
    if (!byGene.has(e.gene)) byGene.set(e.gene, []);
    byGene.get(e.gene).push(e);
  }
  let sameSignPairs = 0;
  for (const [, list] of byGene) {
    if (list.length !== 2) continue;
    const [a, b] = list;
    const sameSign = (a.phenotypes[ph].M < 0 && b.phenotypes[ph].M < 0) || (a.phenotypes[ph].M > 0 && b.phenotypes[ph].M > 0);
    const tag = sameSign ? "SAME_SIGN" : "OPPOSITE_SIGN";
    a.phenotypes[ph].direction_pair = tag;
    b.phenotypes[ph].direction_pair = tag;
    if (sameSign) sameSignPairs++;
  }

  // D10 row flags — computed for every row, mirrored onto rows[cell].phenotypes[ph]
  const rowFlags = (e, cellId) => {
    const v = e.phenotypes[ph];
    const rowVerdict = e.repeat1 && e.repeat1.phenotypes ? e.repeat1.phenotypes[ph].verdict : null;
    let k = 0, n = 0;
    for (const fid of familyIds) {
      const pooled = [];
      for (const rep of [1, 2]) {
        const bk = ctx[cellId] && ctx[cellId].byKeys[rep];
        if (!bk) continue;
        for (const slug of familyMembers[fid]) {
          const cell = bk[slug] ? bk[slug][ph] : undefined;
          const eff = cell ? cell.effect : undefined;
          if (typeof eff === "number" && Number.isFinite(eff) && Math.abs(eff) >= 1) pooled.push({ effect: eff });
        }
      }
      const fv = verdictOf(pooled);
      if (fv !== "abstain") { n++; if (fv === rowVerdict) k++; }
    }
    v.family_support = n ? k + "/" + n : null;
    const boardM = {};
    for (const bn of Object.keys(boards)) {
      const m1 = ctx[cellId].byKeys[1] ? boardMean(ctx[cellId].byKeys[1], ph, boardSlugs[bn]) : null;
      const m2 = ctx[cellId].byKeys[2] ? boardMean(ctx[cellId].byKeys[2], ph, boardSlugs[bn]) : null;
      boardM[bn] = m1 !== null && m2 !== null ? r10((m1 + m2) / 2) : null;
    }
    v.board_M = boardM;
    v.m_r1 = e.repeat1 && e.repeat1.phenotypes ? e.repeat1.phenotypes[ph].m : null;
    v.m_r2 = e.repeat2 && e.repeat2.phenotypes ? e.repeat2.phenotypes[ph].m : null;
    v.verdict_r1 = rowVerdict;
    v.verdict_r2 = e.repeat2 && e.repeat2.phenotypes ? e.repeat2.phenotypes[ph].verdict : null;
    v.persistence_r1 = e.repeat1 ? e.repeat1.persistence_relation : null;
    v.persistence_r2 = e.repeat2 ? e.repeat2.persistence_relation : null;
  };
  for (const [cellId, e] of Object.entries(rowsOut)) rowFlags(e, cellId);

  // D10 entry for the shortlist arrays
  const flagEntry = (e) => {
    const v = e.phenotypes[ph];
    const cellId = "T:" + e.gene + "@" + e.perturbation;
    const dir = dirByKey.get(e.gene + "|" + e.perturbation) || null;
    return {
      cell_id: cellId,
      gene: e.gene,
      perturbation: e.perturbation,
      M: v.M,
      m_r1: v.m_r1,
      m_r2: v.m_r2,
      verdict: v.verdict_r1,
      conf_r1: e.repeat1.phenotypes[ph].conf_mean,
      conf_r2: e.repeat2.phenotypes[ph].conf_mean,
      family_support: v.family_support,
      board_M: v.board_M,
      persistence_r1: v.persistence_r1,
      persistence_r2: v.persistence_r2,
      cap_exceeded: e.cap_exceeded,
      direction_source: e.direction_source,
      directions_row_source: dir ? dir.source : null,
      directions_row_note: dir ? dir.note : null,
      direction_pair: v.direction_pair,
      cites: null, // added by T5
    };
  };
  flagEntries[ph] = { relief: relief.map(flagEntry), worsen: worsen.map(flagEntry) };

  // D12 (a)/(b)
  const ratedAbove = withM(rated).filter((e) => Math.abs(e.phenotypes[ph].M) > T).length;
  const resAbove = withM(reservoir).filter((e) => Math.abs(e.phenotypes[ph].M) > T).length;
  const ratedBoth = rated.filter((e) => e.repeat1.phenotypes && e.repeat2.phenotypes);
  const ratedStable = ratedBoth.filter((e) => e.phenotypes[ph].stable).length;
  const resBoth = reservoir.filter((e) => e.repeat1.phenotypes && e.repeat2.phenotypes);
  const resStable = resBoth.filter((e) => e.phenotypes[ph].stable).length;

  // D11 sensitivities (never change the primary list)
  const listIds = (pairs) => [...pairs.relief, ...pairs.worsen].map(byId).sort();
  const overlapWith = (ids, primaryIds) => ids.filter((x) => primaryIds.includes(x)).length;
  const primaryIds = [...flagEntries[ph].relief.map((x) => x.cell_id), ...flagEntries[ph].worsen.map((x) => x.cell_id)].sort();
  const sens = {};
  {
    // S1: floor over STABLE reservoir rows only
    const t1 = percentile95(reservoir.filter((e) => e.phenotypes[ph].stable && e.phenotypes[ph].M !== null).map((e) => Math.abs(e.phenotypes[ph].M)));
    const r1l = [], w1l = [];
    for (const e of rated) {
      const tag = listedIf(e, t1, e.phenotypes[ph].M);
      if (tag === "RELIEF") r1l.push(e); else if (tag === "WORSEN") w1l.push(e);
    }
    const ids1 = listIds({ relief: r1l, worsen: w1l });
    sens.S1 = { T: t1, relief_ids: r1l.map(byId).sort(), worsen_ids: w1l.map(byId).sort(), size: ids1.length, overlap_with_primary: overlapWith(ids1, primaryIds) };
  }
  {
    // S2: v2's mean_signal_effect in place of m (uniform; verdicts unchanged)
    for (const e of Object.values(rowsOut)) {
      const s1 = e.repeat1 && e.repeat1.phenotypes ? e.repeat1.phenotypes[ph] : null;
      const s2 = e.repeat2 && e.repeat2.phenotypes ? e.repeat2.phenotypes[ph] : null;
      e.phenotypes[ph].M_s2 = s1 && s2 && s1.mean_signal_effect_v2 !== null && s2.mean_signal_effect_v2 !== null ? r10((s1.mean_signal_effect_v2 + s2.mean_signal_effect_v2) / 2) : null;
    }
    const t2 = percentile95(withM(reservoir).filter((e) => e.phenotypes[ph].M_s2 !== null).map((e) => Math.abs(e.phenotypes[ph].M_s2)));
    const r2l = [], w2l = [];
    for (const e of rated) {
      const v = e.phenotypes[ph];
      if (!v.stable || v.M_s2 === null || t2 === null || !(Math.abs(v.M_s2) > t2)) continue;
      const verd = e.repeat1.phenotypes[ph].verdict;
      if (verd === "beneficial" && v.M_s2 < 0) r2l.push(e);
      else if (verd === "harmful" && v.M_s2 > 0) w2l.push(e);
    }
    const ids2 = listIds({ relief: r2l, worsen: w2l });
    sens.S2 = { T: t2, relief_ids: r2l.map(byId).sort(), worsen_ids: w2l.map(byId).sort(), size: ids2.length, overlap_with_primary: overlapWith(ids2, primaryIds) };
  }
  {
    // S3: each board on its own, with board m and a board-specific floor
    sens.S3 = {};
    for (const bn of Object.keys(boards)) {
      for (const [cellId, e] of Object.entries(rowsOut)) {
        const m1 = ctx[cellId].byKeys[1] ? boardMean(ctx[cellId].byKeys[1], ph, boardSlugs[bn]) : null;
        const m2 = ctx[cellId].byKeys[2] ? boardMean(ctx[cellId].byKeys[2], ph, boardSlugs[bn]) : null;
        e.phenotypes[ph]["M_board_" + bn] = m1 !== null && m2 !== null ? r10((m1 + m2) / 2) : null;
      }
      const key = "M_board_" + bn;
      const tb = percentile95(withM(reservoir).filter((e) => e.phenotypes[ph][key] !== null).map((e) => Math.abs(e.phenotypes[ph][key])));
      const rl = [], wl = [];
      for (const e of rated) {
        const v = e.phenotypes[ph];
        if (!v.stable || v[key] === null || tb === null || !(Math.abs(v[key]) > tb)) continue;
        const verd = e.repeat1.phenotypes[ph].verdict;
        if (verd === "beneficial" && v[key] < 0) rl.push(e);
        else if (verd === "harmful" && v[key] > 0) wl.push(e);
      }
      const ids3 = listIds({ relief: rl, worsen: wl });
      sens.S3[bn] = { T: tb, relief_ids: rl.map(byId).sort(), worsen_ids: wl.map(byId).sort(), size: ids3.length, overlap_with_primary: overlapWith(ids3, primaryIds) };
    }
  }

  phenotypesOut[ph] = {
    T,
    reservoir_n: withM(reservoir).length,
    reservoir_above_T: resAbove,
    rated_above_T: ratedAbove,
    stability: { rated_stable: ratedStable, rated_both: ratedBoth.length, reservoir_stable: resStable, reservoir_both: resBoth.length },
    relief_ids: flagEntries[ph].relief.map((x) => x.cell_id).sort(),
    worsen_ids: flagEntries[ph].worsen.map((x) => x.cell_id).sort(),
    same_sign_pairs: sameSignPairs,
    relief: flagEntries[ph].relief,
    worsen: flagEntries[ph].worsen,
    sensitivity: sens,
    controls: [],
  };
}

// ---- D12 (d) control calibration ----------------------------------------------
function loadStep0Controls(step0Dir) {
  const tranchePath = path.join(step0Dir, "tranche.json");
  if (!fs.existsSync(tranchePath)) {
    notes.push("step0_tranche_missing:" + step0Dir);
    return [];
  }
  const t = readJSON(tranchePath);
  const asks = Array.isArray(t) ? t : t.asks || [];
  const perAsk = new Map(); // ask_id -> {cell_id, profile, repeat}
  for (const a of asks) {
    const m = String(a.why_now || "").match(/repeat (\d+) of \d+ on ([a-z]+)/);
    if (!m) { notes.push("step0_why_now_unparseable:" + a.ask_id); continue; }
    perAsk.set(a.ask_id, { cell_id: a.cell_id, profile: m[2], repeat: Number(m[1]) });
  }
  // claims per cell dir; LAST extraction per ask wins
  const cellsRoot = path.join(step0Dir, "cells");
  const recByAsk = new Map();
  if (fs.existsSync(cellsRoot)) {
    for (const d of fs.readdirSync(cellsRoot).sort()) {
      const cd = path.join(cellsRoot, d, "claims");
      if (!fs.existsSync(cd)) continue;
      const byAsk = new Map();
      for (const f of fs.readdirSync(cd).sort()) {
        if (!f.endsWith(".json") || f.endsWith(".raw.json")) continue;
        const base = f.replace(/\.json$/, "");
        const askId = base.endsWith("_recover") ? base.slice(0, -"_recover".length) : base.slice(0, base.lastIndexOf("_"));
        byAsk.set(askId, f);
      }
      for (const [askId, f] of byAsk) {
        const doc = readJSON(path.join(cd, f));
        if (Array.isArray(doc.claims) && doc.claims.length === 1) recByAsk.set(askId, doc.claims[0]);
        else notes.push("step0_claims_count_not_1:" + d + "/" + f);
      }
    }
  }
  const byCell = new Map(); // cell_id -> {repeat: record}
  for (const [askId, meta] of perAsk) {
    if (meta.profile !== "osler") continue;
    const rec = recByAsk.get(askId);
    if (!rec) { notes.push("step0_osler_record_missing:" + askId); continue; }
    if (!byCell.has(meta.cell_id)) byCell.set(meta.cell_id, {});
    byCell.get(meta.cell_id)[meta.repeat] = rec;
  }
  const outC = [];
  for (const [cellId, reps] of [...byCell.entries()].sort((a, b) => (a[0] < b[0] ? -1 : 1))) {
    const per = {};
    for (const ph of PHENOTYPES) {
      const ms = {}; const vs = {};
      for (const rep of [1, 2]) {
        const rec = reps[rep];
        if (!rec) { notes.push("step0_repeat_missing:" + cellId + ":r" + rep); continue; }
        const st = repeatStats(modelsOf(rec), ph);
        ms[rep] = st.m; vs[rep] = st.verdict;
      }
      const present = [1, 2].filter((r) => ms[r] !== undefined && ms[r] !== null);
      per[ph] = {
        m_r1: ms[1] !== undefined ? ms[1] : null,
        m_r2: ms[2] !== undefined ? ms[2] : null,
        M: present.length ? r10(mean(present.map((r) => ms[r]))) : null,
        verdict_r1: vs[1] || null,
        verdict_r2: vs[2] || null,
      };
    }
    outC.push({ cell_id: cellId, phenotypes: per });
  }
  return outC;
}
const controls = loadStep0Controls(args.step0);
for (const ph of PHENOTYPES) phenotypesOut[ph].controls = controls.map((c) => ({ cell_id: c.cell_id, ...c.phenotypes[ph] }));

// ---- output -------------------------------------------------------------------
const out = {
  banner: BANNER,
  artifact: args.out,
  generated_by: "engine/census/score_gen1.mjs",
  definitions: "engine/census/gen1/REGISTRATION.json (D5–D12 verbatim; amendable only by a new registration version, which re-runs T3–T4)",
  registration_sha256: regSha,
  inventory_sha256: invSha,
  inputs: { inventory: args.inventory, registration: args.registration, step0: args.step0 },
  families_lens: DRAFT_LABEL,
  interpretations: {
    S2: "v2's mean_signal_effect (mean of |effect|>=1 cells, toFixed(2), null when none) replaces m uniformly in D7/D8/D9; verdicts and stability stay the full-model D5/D6 values",
    S3: "board m (mean over the board's member models, zeros included) replaces m in D7/D8/D9; verdicts and stability stay the full-model D5/D6 values",
    rounding: "emitted means are rounded to 10 decimals for byte-stable display; floor and listing comparisons use unrounded values",
  },
  families_loaded: familyIds.length > 0,
  controls_parsed: controls.length,
  notes,
  phenotypes: phenotypesOut,
  rows: rowsOut,
};
fs.mkdirSync(path.dirname(args.out), { recursive: true });
fs.writeFileSync(args.out, JSON.stringify(out, null, 2) + "\n");

console.log(BANNER);
console.log(DRAFT_LABEL);
for (const ph of PHENOTYPES) {
  const p = phenotypesOut[ph];
  console.log(`${ph} T=${p.T} reservoir_n=${p.reservoir_n} RELIEF=${p.relief.length} WORSEN=${p.worsen.length} same_sign_pairs=${p.same_sign_pairs} rated_above_T=${p.rated_above_T} reservoir_above_T=${p.reservoir_above_T} controls=${p.controls.length}`);
}
console.log(`notes=${notes.length}${notes.length ? " | " + notes.slice(0, 8).join("; ") : ""}`);