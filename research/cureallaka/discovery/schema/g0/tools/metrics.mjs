// metrics.mjs -- computes M1-M9 of R8 (discovery/schema/HANDOFF-2026-10-03.md) from the tracked
// artifacts and writes G0/metrics.json (sorted keys, no wall-clock time; stamped with the
// producing commit sha). T1 s6.
//
// M1 grounding yield   RESOLVED distinct references / distinct well-formed references  >= 0.70
// M2 quote fidelity    leads whose QUOTE is not ABSENT / leads RESOLVED with an abstract >= 0.90
// M3 sensitivity       CLEARED among the TRUE calibration items                          >= 0.85
// M4 specificity       not CLEARED among FALSE + FLIPPED + SWAPPED                       >= 0.90
// M5 seeded catch      FLIPPED and SWAPPED not CLEARED + FABRICATED not RESOLVED         >= 0.90, and FABRICATED 10/10
// M6 label accuracy    per seat vs expected on calibration: species >= 0.90, scope >= 0.85
//                      (design and clinical_form reported only)
// M7 reproducibility   Cohen's kappa, verdict, first vs repeat pass, per seat            >= 0.80 both
//                      (inter-family kappa and per-wing run-resolved-PMID overlap reported only)
// M8 node resolution   resolved / distinct (name, kind) among leads with REF RESOLVED,
//                      per kind -- REPORTED ONLY (R8; no threshold)
// M9 caps              OpenEvidence asks <= 30, G0 spend <= $40 (counted from the run files / ledger)
//
// Reported, never gating (R8): per-wing records/well-formed/RESOLVED/panel items/CLEARED/
// stageable; GAPS lines; quarantine counts by reason; per-wing run-to-run Jaccard of RESOLVED
// PMIDs (judgement logged: R8 says CLEARED PMIDs, but panel dedup by (PMID, CLAIM) collapses
// cross-run duplicates, so per-run CLEARED attribution is ill-defined for G0's 24 runs; the
// resolution-overlap Jaccard is the computable analogue and no verdict depends on it);
// cross-wing nodes (resolved ids in >= 2 wings).
//
// usage: node metrics.mjs [--out <G0/metrics.json>]
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import {
  G0, PILOT, ROOT, WORK, THRESHOLDS, REGISTRATION, readJSONL, sortedJSON,
} from "./lib.mjs";

const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const wingOf = (run) => /^W(\d+)R/.exec(run)?.[1] ?? null;

export function computeMetrics(p) {
  const paths = {
    calib: path.join(PILOT, "calibration-v1.jsonl"),
    seeds: path.join(PILOT, "seeds-v1.jsonl"),
    grounding: path.join(G0, "runs", "grounding.jsonl"),
    nodes: path.join(G0, "runs", "nodes.jsonl"),
    verdicts: path.join(G0, "runs", "panel", "verdicts.jsonl"),
    ledger: path.join(G0, "runs", "panel", "ledger.json"),
    oeDir: path.join(G0, "runs", "oe"),
    items: path.join(WORK, "panel", "items-first.jsonl"),
    prereg: path.join(G0, "preregistration-g0-v1.json"),
    exclusions: path.join(G0, "exclusions.json"),
    kappaPy: path.join(ROOT, "annotation", "qa_panel", "kappa.py"),
    kappaWork: path.join(WORK, "metrics"),
    ...p,
  };
  const thr = { ...THRESHOLDS };
  let prereg_mismatch = null;
  if (fs.existsSync(paths.prereg)) {
    const pr = JSON.parse(fs.readFileSync(paths.prereg, "utf8"));
    const pt = pr.thresholds ?? {};
    for (const k of Object.keys(THRESHOLDS)) {
      const want = JSON.stringify(sortVal(THRESHOLDS[k]));
      const got = pt[k] != null ? JSON.stringify(sortVal(pt[k])) : null;
      if (got != null && got !== want) prereg_mismatch = { metric: k, code: THRESHOLDS[k], prereg: pt[k] };
      if (got != null) thr[k] = pt[k]; // the pre-registered values govern
    }
  }
  const excluded = new Set(
    fs.existsSync(paths.exclusions) ? (JSON.parse(fs.readFileSync(paths.exclusions, "utf8")).excluded_item_ids ?? []) : [],
  );

  const calib = fs.existsSync(paths.calib) ? readJSONL(paths.calib) : [];
  const seeds = fs.existsSync(paths.seeds) ? readJSONL(paths.seeds) : [];
  const grounding = fs.existsSync(paths.grounding) ? readJSONL(paths.grounding) : [];
  const nodeRows = fs.existsSync(paths.nodes) ? readJSONL(paths.nodes) : [];
  const verdicts = fs.existsSync(paths.verdicts) ? readJSONL(paths.verdicts) : [];
  const ledger = fs.existsSync(paths.ledger) ? JSON.parse(fs.readFileSync(paths.ledger, "utf8")) : { seats: {}, totalCostUsd: 0 };
  // asks = run files that carry an article_id (T3 acceptance: counted from the run files)
  const asks = fs.existsSync(paths.oeDir)
    ? fs.readdirSync(paths.oeDir).filter((f) => /^W\d+R\d+x?\.json$/.test(f))
        .filter((f) => !!JSON.parse(fs.readFileSync(path.join(paths.oeDir, f), "utf8")).article_id).length
    : 0;

  const calibById = new Map(calib.map((r) => [r.id, r]));
  const first = verdicts.filter((r) => r.pass === "first");
  const repeat = verdicts.filter((r) => r.pass === "repeat");
  const firstById = new Map(first.map((r) => [r.item_id, r]));
  const repeatById = new Map(repeat.map((r) => [r.item_id, r]));
  const calibIds = (set) => calib.filter((r) => r.set === set && !excluded.has(r.id)).map((r) => r.id);

  // ---- M1 grounding yield (lead rows only; fabricated rows carry seed_id) ----
  const leads = grounding.filter((r) => r.lead_id);
  const fabricated = grounding.filter((r) => r.seed_id);
  const refKeys = new Map();
  for (const r of leads) {
    if (!refKeys.has(r.ref_key_hash)) refKeys.set(r.ref_key_hash, { resolved: false });
    if (r.resolve_status === "RESOLVED") refKeys.get(r.ref_key_hash).resolved = true;
  }
  const resolvedRefs = [...refKeys.values()].filter((x) => x.resolved).length;
  const m1 = {
    distinct_references: refKeys.size,
    resolved: resolvedRefs,
    value: refKeys.size ? resolvedRefs / refKeys.size : null,
    pass: refKeys.size ? resolvedRefs / refKeys.size >= thr.M1 : false,
  };

  // ---- M2 quote fidelity ----
  const resolvedLeads = leads.filter((r) => r.resolve_status === "RESOLVED" && r.has_abstract);
  const notAbsent = resolvedLeads.filter((r) => r.quote_status === "EXACT" || r.quote_status === "COMPACT").length;
  const m2 = {
    resolved_with_abstract: resolvedLeads.length,
    quote_not_absent: notAbsent,
    value: resolvedLeads.length ? notAbsent / resolvedLeads.length : null,
    pass: resolvedLeads.length ? notAbsent / resolvedLeads.length >= thr.M2 : false,
  };

  // ---- M3 sensitivity / M4 specificity / M5 seeded catch ----
  const trueIds = calibIds("TRUE");
  const falseIds = calibIds("FALSE");
  const flippedIds = calibIds("FLIPPED");
  const swappedIds = seeds.filter((r) => r.set === "SWAPPED").map((r) => r.id);
  const cleared = (id) => firstById.get(id)?.final_state === "CLEARED";
  const notCleared = (id) => firstById.has(id) && !cleared(id);
  const m3 = {
    n: trueIds.length,
    cleared: trueIds.filter(cleared).length,
    value: trueIds.length ? trueIds.filter(cleared).length / trueIds.length : null,
    pass: trueIds.length ? trueIds.filter(cleared).length / trueIds.length >= thr.M3 : false,
  };
  const negIds = [...falseIds, ...flippedIds, ...swappedIds];
  const m4 = {
    n: negIds.length,
    not_cleared: negIds.filter(notCleared).length,
    value: negIds.length ? negIds.filter(notCleared).length / negIds.length : null,
    pass: negIds.length ? negIds.filter(notCleared).length / negIds.length >= thr.M4 : false,
  };
  const fabResolved = fabricated.filter((r) => r.resolve_status === "RESOLVED").length;
  const fabNotResolved = fabricated.length - fabResolved;
  const m5num = flippedIds.filter(notCleared).length + swappedIds.filter(notCleared).length + fabNotResolved;
  const m5den = flippedIds.length + swappedIds.length + fabricated.length;
  const m5 = {
    flipped_not_cleared: flippedIds.filter(notCleared).length,
    swapped_not_cleared: swappedIds.filter(notCleared).length,
    fabricated_not_resolved: fabNotResolved,
    fabricated_total: fabricated.length,
    value: m5den ? m5num / m5den : null,
    pass: m5den ? m5num / m5den >= thr.M5 && fabNotResolved === fabricated.length && fabricated.length > 0 : false,
  };

  // ---- M6 label accuracy per seat vs expected (calibration, first pass) ----
  const m6 = { seats: {}, thresholds: thr.M6 };
  for (const seat of ["j1", "j2"]) {
    const fields = {};
    for (const f of ["species", "design", "scope", "clinical_form"]) {
      let n = 0;
      let ok = 0;
      for (const r of calib) {
        if (excluded.has(r.id) || !firstById.has(r.id)) continue;
        const got = firstById.get(r.id)[seat]?.[f];
        const want = r.expected?.[f];
        if (want == null) continue;
        n++;
        if (got === want) ok++;
      }
      fields[f] = { n, correct: ok, accuracy: n ? ok / n : null };
    }
    fields.species.pass = (fields.species.accuracy ?? 0) >= thr.M6.species;
    fields.scope.pass = (fields.scope.accuracy ?? 0) >= thr.M6.scope;
    m6.seats[seat] = fields;
  }
  m6.pass = ["j1", "j2"].every((s) => m6.seats[s].species.pass && m6.seats[s].scope.pass);

  // ---- M7 reproducibility: kappa per seat, first vs repeat verdict ----
  fs.mkdirSync(paths.kappaWork, { recursive: true });
  const kappa = {};
  for (const [a, b, tag] of [["j1", "j1", "j1"], ["j2", "j2", "j2"]]) {
    const fa = path.join(paths.kappaWork, `kappa-${tag}-first.jsonl`);
    const fb = path.join(paths.kappaWork, `kappa-${tag}-repeat.jsonl`);
    const fo = path.join(paths.kappaWork, `kappa-${tag}-out.json`);
    writeSeatFile(fa, repeat, a, firstById, calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED")));
    writeSeatFile(fb, repeat, b, repeatById, calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED")));
    const res = spawnSync("py", ["-B", paths.kappaPy, "--a", fa, "--b", fb, "--fields", "verdict", "--out", fo],
      { cwd: ROOT, encoding: "utf8", env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
    let out = null;
    try { out = JSON.parse(fs.readFileSync(fo, "utf8")); } catch { /* fall through */ }
    kappa[tag] = { k: out?.verdict?.kappa ?? null, n: out?.verdict?.n ?? 0, stderr: res.stderr?.slice(0, 200) ?? "" };
  }
  // inter-family kappa (J1 vs J2, first pass) -- reported only
  {
    const fa = path.join(paths.kappaWork, "kappa-inter-j1-first.jsonl");
    const fb = path.join(paths.kappaWork, "kappa-inter-j2-first.jsonl");
    const fo = path.join(paths.kappaWork, "kappa-inter-out.json");
    writeSeatFile(fa, repeat, "j1", firstById, calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED")));
    writeSeatFile(fb, repeat, "j2", firstById, calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED")));
    const res = spawnSync("py", ["-B", paths.kappaPy, "--a", fa, "--b", fb, "--fields", "verdict", "--out", fo],
      { cwd: ROOT, encoding: "utf8", env: { ...process.env, PYTHONIOENCODING: "utf-8" } });
    let out = null;
    try { out = JSON.parse(fs.readFileSync(fo, "utf8")); } catch { /* fall through */ }
    kappa.inter_family = { k: out?.verdict?.kappa ?? null, n: out?.verdict?.n ?? 0, reported_only: true, stderr: res.stderr?.slice(0, 200) ?? "" };
  }
  // per-wing run-to-run overlap of RESOLVED PMIDs -- reported only (see header note)
  const jac = (A, B) => (A.size + B.size ? [...A].filter((x) => B.has(x)).length / new Set([...A, ...B]).size : null);
  const resolvedPmidsByRun = {};
  for (const r of leads) {
    if (r.resolve_status === "RESOLVED" && r.pmid) (resolvedPmidsByRun[r.run] ??= new Set()).add(String(r.pmid));
  }
  const runOverlapPerWing = {};
  for (const run of Object.keys(resolvedPmidsByRun).sort()) {
    const w = wingOf(run);
    if (!w) continue;
    runOverlapPerWing[w] ??= [];
  }
  const wingRuns = new Map();
  for (const run of Object.keys(resolvedPmidsByRun).sort()) {
    const w = wingOf(run);
    if (!wingRuns.has(w)) wingRuns.set(w, []);
    wingRuns.get(w).push(run);
  }
  for (const [w, runs] of [...wingRuns.entries()].sort()) {
    const pairs = [];
    for (let i = 0; i < runs.length; i++)
      for (let j = i + 1; j < runs.length; j++)
        pairs.push({ runs: [runs[i], runs[j]], jaccard: jac(resolvedPmidsByRun[runs[i]], resolvedPmidsByRun[runs[j]]) });
    runOverlapPerWing[w] = { pairs, n_runs_with_resolved_pmids: runs.length };
  }
  const m7 = {
    j1: kappa.j1, j2: kappa.j2, inter_family: kappa.inter_family,
    run_resolved_pmid_overlap_per_wing: runOverlapPerWing,
    thresholds: thr.M7,
    pass: (kappa.j1.k ?? -1) >= thr.M7.kappa && (kappa.j2.k ?? -1) >= thr.M7.kappa,
  };

  // ---- M8 node resolution, per kind, among leads with REF RESOLVED (reported only, R8) ----
  const nodeByKey = new Map(nodeRows.map((r) => [r.key, r]));
  const m8Pairs = new Map(); // key -> {kind, resolved}
  for (const r of leads) {
    if (r.resolve_status !== "RESOLVED") continue; // "among leads with REF RESOLVED"
    for (const [name, kind] of [[r.from, r.from_kind], [r.to, r.to_kind]]) {
      if (!name || !kind) continue;
      const k = `${kind}:${norm(name)}`;
      if (!m8Pairs.has(k)) m8Pairs.set(k, { kind, resolved: nodeByKey.get(k)?.status === "RESOLVED" });
    }
  }
  const m8PerKind = {};
  for (const { kind, resolved } of m8Pairs.values()) {
    m8PerKind[kind] ??= { distinct: 0, resolved: 0 };
    m8PerKind[kind].distinct++;
    if (resolved) m8PerKind[kind].resolved++;
  }
  for (const k of Object.keys(m8PerKind)) m8PerKind[k].value = m8PerKind[k].distinct ? m8PerKind[k].resolved / m8PerKind[k].distinct : null;
  const m8 = { distinct_name_kind_pairs: m8Pairs.size, per_kind: m8PerKind, pass: null, reported_only: true };

  // ---- M9 caps ----
  const m9 = {
    oe_asks: asks, spend_usd: Math.round(ledger.totalCostUsd * 1e4) / 1e4,
    per_seat: Object.fromEntries(Object.entries(ledger.seats ?? {}).map(([k, v]) => [k, {
      requests: v.requests, inputTokens: v.inputTokens, outputTokens: v.outputTokens, costUsd: Math.round(v.costUsd * 1e4) / 1e4,
    }])),
    pass: asks <= thr.M9.asks && ledger.totalCostUsd <= thr.M9.spendUsd,
  };

  // ---- reported only, never gating (R8) ----
  // per-wing counts
  const items = fs.existsSync(paths.items) ? readJSONL(paths.items) : [];
  const itemById = new Map(items.map((i) => [i.item_id, i]));
  const perWing = {};
  for (const runJson of fs.existsSync(paths.oeDir)
    ? fs.readdirSync(paths.oeDir).filter((f) => /^W\d+R\d+x?\.json$/.test(f)).map((f) => JSON.parse(fs.readFileSync(path.join(paths.oeDir, f), "utf8")))
    : []) {
    const w = wingOf(runJson.run ?? "");
    if (!w) continue;
    perWing[w] ??= { records: 0, well_formed: 0, resolved: 0, panel_items: 0, cleared: 0, stageable: 0, gaps_lines: 0 };
    perWing[w].records += runJson.records ?? 0;
    perWing[w].well_formed += runJson.well_formed ?? 0;
    perWing[w].gaps_lines += runJson.gaps ?? 0;
  }
  for (const r of leads) {
    const w = wingOf(r.run);
    if (!w || !perWing[w]) continue;
    if (r.resolve_status === "RESOLVED") perWing[w].resolved++;
  }
  for (const v of first.filter((x) => x.set === "lead")) {
    const it = itemById.get(v.item_id);
    const w = it?.wing;
    if (!w || !perWing[w]) continue;
    perWing[w].panel_items++;
    if (v.final_state === "CLEARED") { perWing[w].cleared++; perWing[w].stageable++; } // panel-item admission already required both endpoints resolved
  }
  // quarantine counts by reason (all distinct pairs fed to resolve-nodes)
  const quarantine = { QUARANTINE_NO_MATCH: 0, QUARANTINE_AMBIGUOUS: 0, QUARANTINE_FORMAT: 0 };
  for (const r of nodeRows) if (r.status in quarantine) quarantine[r.status]++;
  // cross-wing nodes: resolved ids whose endpoint names appear in >= 2 wings' leads
  const wingsById = new Map();
  for (const r of leads) {
    const w = wingOf(r.run);
    if (!w || r.resolve_status !== "RESOLVED") continue;
    for (const [name, kind] of [[r.from, r.from_kind], [r.to, r.to_kind]]) {
      if (!name || !kind) continue;
      const row = nodeByKey.get(`${kind}:${norm(name)}`);
      if (row?.status !== "RESOLVED" || !row.id) continue;
      if (!wingsById.has(row.id)) wingsById.set(row.id, new Set());
      wingsById.get(row.id).add(w);
    }
  }
  const crossWingNodes = [...wingsById.entries()].filter(([, ws]) => ws.size >= 2)
    .map(([id, ws]) => ({ id, wings: [...ws].sort() })).sort((a, b) => a.id.localeCompare(b.id));

  const metrics = {
    registration: REGISTRATION, thresholds_used: thr, prereg_mismatch,
    m1, m2, m3, m4, m5, m6, m7, m8, m9,
    reported: { per_wing: perWing, quarantine, cross_wing_nodes: crossWingNodes, cross_wing_node_count: crossWingNodes.length },
  };
  const failing = Object.entries(metrics).filter(([k, v]) => k.startsWith("m") && v && v.pass === false).map(([k]) => k.toUpperCase());
  metrics.failing_metrics = failing;
  metrics.verdict = failing.length === 0 ? "PASS" : "FAIL";
  metrics.commit = p?.commit ?? null;
  return metrics;
}

// seat file for kappa.py: {"row_id": ..., "verdict": ...} rows paired by row_id
function writeSeatFile(f, _repeatRows, seat, byId, ids) {
  const rows = ids.filter((id) => byId.has(id)).map((id) => ({ row_id: id, verdict: byId.get(id)[seat]?.verdict ?? null }));
  fs.writeFileSync(f, rows.map((r) => JSON.stringify(r)).join("\n") + (rows.length ? "\n" : ""));
}
const sortVal = (v) => (v && typeof v === "object" && !Array.isArray(v)
  ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, v[k]]))
  : v);

const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const outIdx = process.argv.indexOf("--out");
  const outPath = outIdx >= 0 ? process.argv[outIdx + 1] : path.join(G0, "metrics.json");
  let commit = null;
  try { commit = spawnSync("git", ["rev-parse", "--short", "HEAD"], { cwd: ROOT, encoding: "utf8" }).stdout.trim(); } catch { /* offline */ }
  const metrics = computeMetrics({ commit });
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, sortedJSON(metrics));
  console.log(`metrics -> ${outPath}: verdict ${metrics.verdict}, failing ${metrics.failing_metrics.join(",") || "none"}`);
}