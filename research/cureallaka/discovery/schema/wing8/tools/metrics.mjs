// metrics.mjs -- computes M1-M9 of T6 from the tracked artifacts and writes W8/metrics.json
// (sorted keys, no wall-clock time; stamped with the producing commit sha). T1 s4.
//
// M1 grounding yield       RESOLVED distinct references / distinct well-formed references   >= 0.70
// M2 quote fidelity        leads whose QUOTE is not ABSENT / leads RESOLVED with an abstract >= 0.90
// M3 sensitivity           CLEARED among the TRUE calibration items                          >= 0.85
// M4 specificity           not CLEARED among FALSE + FLIPPED + SWAPPED                       >= 0.90
// M5 seeded catch          FLIPPED and SWAPPED not CLEARED + FABRICATED not RESOLVED         >= 0.90, and FABRICATED 10/10
// M6 label accuracy        per seat vs expected on calibration: species >= 0.90, scope >= 0.85
//                          (design and clinical_form reported only)
// M7 reproducibility       Cohen's kappa, verdict, first vs repeat pass, per seat            >= 0.80 both
//                          (inter-family kappa and CLEARED-PMID Jaccard reported only)
// M8 coverage              distinct KIND values among CLEARED leads >= 6, and a CLEARED lead
//                          whose READOUT contains "barnes"
// M9 caps                  OpenEvidence asks <= 5, pilot spend <= $25
//
// usage: node metrics.mjs [--out <W8/metrics.json>]
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import {
  W8, ROOT, WORK, THRESHOLDS, REGISTRATION, readJSONL, sortedJSON,
} from "./lib.mjs";

export function computeMetrics(p) {
  const paths = {
    calib: path.join(W8, "calibration-v1.jsonl"),
    seeds: path.join(W8, "seeds-v1.jsonl"),
    grounding: path.join(W8, "runs", "grounding.jsonl"),
    verdicts: path.join(W8, "runs", "panel", "verdicts.jsonl"),
    ledger: path.join(W8, "runs", "panel", "ledger.json"),
    oeDir: path.join(W8, "runs", "oe"),
    prereg: path.join(W8, "preregistration-v1.json"),
    exclusions: path.join(W8, "exclusions.json"),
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
  const verdicts = fs.existsSync(paths.verdicts) ? readJSONL(paths.verdicts) : [];
  const ledger = fs.existsSync(paths.ledger) ? JSON.parse(fs.readFileSync(paths.ledger, "utf8")) : { seats: {}, totalCostUsd: 0 };
  const asks = fs.existsSync(paths.oeDir)
    ? fs.readdirSync(paths.oeDir).filter((f) => /^R\d+\.json$/.test(f)).length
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
  const m1 = {
    distinct_references: refKeys.size,
    resolved: [...refKeys.values()].filter((x) => x.resolved).length,
    value: refKeys.size ? [...refKeys.values()].filter((x) => x.resolved).length / refKeys.size : null,
    pass: refKeys.size ? [...refKeys.values()].filter((x) => x.resolved).length / refKeys.size >= thr.M1 : false,
  };

  // ---- M2 quote fidelity ----
  const resolvedLeads = leads.filter((r) => r.resolve_status === "RESOLVED" && r.has_abstract);
  const m2 = {
    resolved_with_abstract: resolvedLeads.length,
    quote_not_absent: resolvedLeads.filter((r) => r.quote_status === "EXACT" || r.quote_status === "COMPACT").length,
    value: resolvedLeads.length
      ? resolvedLeads.filter((r) => r.quote_status === "EXACT" || r.quote_status === "COMPACT").length / resolvedLeads.length
      : null,
    pass: resolvedLeads.length
      ? resolvedLeads.filter((r) => r.quote_status === "EXACT" || r.quote_status === "COMPACT").length / resolvedLeads.length >= thr.M2
      : false,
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
  // run-to-run overlap of CLEARED PMIDs (first: final CLEARED; repeat: both judges SUPPORTED) -- reported only
  const pmidsOf = (ids) => new Set(ids.map((id) => calibById.get(id)?.pmid).filter(Boolean));
  const clearedFirst = pmidsOf(calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED")).filter(cleared));
  const clearedRepeat = pmidsOf(calibIds("TRUE").concat(calibIds("FALSE")).concat(calibIds("FLIPPED"))
    .filter((id) => repeatById.get(id) && repeatById.get(id).j1?.verdict === "SUPPORTED" && repeatById.get(id).j2?.verdict === "SUPPORTED"));
  const jac = (A, B) => (A.size + B.size ? [...A].filter((x) => B.has(x)).length / new Set([...A, ...B]).size : null);
  kappa.cleared_pmid_jaccard = { first_vs_repeat: jac(clearedFirst, clearedRepeat), reported_only: true };

  // ---- pairwise Jaccard of RESOLVED PMIDs across the three OpenEvidence runs (maintainer addendum
  // 2026-10-02, directive 2, reported only): the brief's M7 named the pass-to-pass overlap; the
  // run-to-run paper overlap across R1/R2/R3 was the missing item. No threshold, no verdict
  // impact. ----
  const resolvedPmidsByRun = {};
  for (const r of leads) {
    if (r.resolve_status === "RESOLVED" && r.pmid) (resolvedPmidsByRun[r.run] ??= new Set()).add(String(r.pmid));
  }
  const runSets = Object.values(resolvedPmidsByRun);
  const paperRuns = new Map(); // pmid -> number of runs it was RESOLVED in
  for (const s of runSets) for (const p of s) paperRuns.set(p, (paperRuns.get(p) ?? 0) + 1);
  const runOverlap = {
    jaccard_R1_R2: resolvedPmidsByRun.R1 && resolvedPmidsByRun.R2 ? jac(resolvedPmidsByRun.R1, resolvedPmidsByRun.R2) : null,
    jaccard_R1_R3: resolvedPmidsByRun.R1 && resolvedPmidsByRun.R3 ? jac(resolvedPmidsByRun.R1, resolvedPmidsByRun.R3) : null,
    jaccard_R2_R3: resolvedPmidsByRun.R2 && resolvedPmidsByRun.R3 ? jac(resolvedPmidsByRun.R2, resolvedPmidsByRun.R3) : null,
    papers_in_3_runs: [...paperRuns.values()].filter((c) => c === 3).length,
    papers_in_2_runs: [...paperRuns.values()].filter((c) => c === 2).length,
    papers_in_1_run: [...paperRuns.values()].filter((c) => c === 1).length,
    distinct_resolved_papers: paperRuns.size,
    reported_only: true,
  };
  const m7 = {
    j1: kappa.j1, j2: kappa.j2, inter_family: kappa.inter_family, cleared_pmid_jaccard: kappa.cleared_pmid_jaccard,
    run_resolved_pmid_overlap: runOverlap,
    thresholds: thr.M7,
    pass: (kappa.j1.k ?? -1) >= thr.M7.kappa && (kappa.j2.k ?? -1) >= thr.M7.kappa,
  };

  // ---- M8 coverage ----
  const clearedLeads = first.filter((r) => r.final_state === "CLEARED" && r.set === "lead");
  const leadById = new Map(leads.map((r) => [r.lead_id, r]));
  const kinds = new Set(clearedLeads.map((r) => leadById.get(r.item_id)?.kind).filter(Boolean));
  const barnes = clearedLeads.some((r) => String(leadById.get(r.item_id)?.readout ?? "").toLowerCase().includes("barnes"));
  const m8 = {
    cleared_leads: clearedLeads.length,
    distinct_kinds: [...kinds].sort(),
    n_kinds: kinds.size,
    barnes_present: barnes,
    pass: kinds.size >= thr.M8.kinds && barnes === thr.M8.barnes,
  };

  // ---- M9 caps ----
  const m9 = {
    oe_asks: asks, pilot_spend_usd: Math.round(ledger.totalCostUsd * 1e4) / 1e4,
    per_seat: Object.fromEntries(Object.entries(ledger.seats ?? {}).map(([k, v]) => [k, {
      requests: v.requests, inputTokens: v.inputTokens, outputTokens: v.outputTokens, costUsd: Math.round(v.costUsd * 1e4) / 1e4,
    }])),
    pass: asks <= thr.M9.asks && ledger.totalCostUsd <= thr.M9.spendUsd,
  };

  const metrics = { registration: REGISTRATION, thresholds_used: thr, prereg_mismatch, m1, m2, m3, m4, m5, m6, m7, m8, m9 };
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
  const outPath = outIdx >= 0 ? process.argv[outIdx + 1] : path.join(W8, "metrics.json");
  let commit = null;
  try { commit = spawnSync("git", ["rev-parse", "--short", "HEAD"], { cwd: ROOT, encoding: "utf8" }).stdout.trim(); } catch { /* offline */ }
  const metrics = computeMetrics({ commit });
  fs.mkdirSync(path.dirname(outPath), { recursive: true });
  fs.writeFileSync(outPath, sortedJSON(metrics));
  console.log(`metrics -> ${outPath}: verdict ${metrics.verdict}, failing ${metrics.failing_metrics.join(",") || "none"}`);
}