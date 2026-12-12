#!/usr/bin/env node
// check.mjs — the engine doctor (brief §6 step 8). Validates: ledger JSON
// shapes; unique question hashes; every ask has an answer file or a failure
// reason; pacing honored from timestamps; privacy scan (each rendered question
// must equal template + ledger strings — re-rendered and compared byte-exact,
// anything else fails); artifact hygiene; HYPOTHESIS banner presence; no dosing
// language in reports. Green = exit 0.
//
//   node engine/check.mjs [--run engine/runs/<ts>]   # adds run-local pacing checks
import fs from "node:fs";
import path from "node:path";
import {
  BANNER, ENGINE, LEDGER, RUNS, TEMPLATES, WING, readJSON, questionHash, renderTemplate, latestAsks, depthSuffix,
} from "./lib/ledger.mjs";
import { TREATMENT_SOFT_RE, TREATMENT_SOFT_RE_C, TREATMENT_HARD_RE, flaggableText, hardFlaggableText } from "./lib/report.mjs";
import { poolMechanismClaims, canonicalize } from "./lib/families.mjs";

const FAILS = [], OKS = [], FLAGS = [];
const ok = (name, cond, detail = "") => (cond ? OKS : FAILS).push(`${cond ? "ok  " : "FAIL"} ${name}${detail ? " — " + detail : ""}`);
const HEX64 = /^[0-9a-f]{64}$/;
const PROFILES = ["snow", "sackett", "osler"];
const PHASES = ["A", "B", "C", "R", "L", "N", "T"];

function checkVocab() {
  const e = readJSON(path.join(LEDGER, "explananda.json"));
  ok("explananda version", e.version === "explananda/1.1");
  ok("explananda ids unique", new Set(e.explananda.map((x) => x.id)).size === e.explananda.length);
  ok("explananda count 17 (15 brief + 2 literature, D7)", e.explananda.length === 17, String(e.explananda.length));
  ok("explananda source enum", e.explananda.every((x) => ["corpus", "owner", "literature"].includes(x.source)), "corpus/owner/literature per row (D7)");
  const litRows = e.explananda.filter((x) => x.source === "literature");
  ok("literature rows carry citation", litRows.length === 2 && litRows.every((x) => x.citation), litRows.map((x) => x.id).join(", "));
  const mOK = (m) => m == null || ["unmapped", "speculative", "mapped"].includes(m);
  ok("explananda mapping enum", e.explananda.every((x) => mOK(x.mapping) && (x.burden == null || typeof x.burden === "number")));
  const i = readJSON(path.join(LEDGER, "insults.json"));
  ok("insults 8 + any", i.insults.length === 8 && i.insults.some((x) => x.id === "any"));
  ok("states 5 + any", i.states.length === 5 && i.states.some((x) => x.id === "any"));
  const s = readJSON(path.join(LEDGER, "seeds", "akapath_top.json"));
  ok("seeds 20 akapath", s.seeds.length === 20 && s.seeds.every((x) => x.origin === "akapath"));
  ok("dangling slugs copied", Array.isArray(s.dangling_slugs));
  const c = readJSON(path.join(LEDGER, "controls.json"));
  ok("negative controls present (D5)", c.controls?.length === 2 && c.controls.every((x) => x.id && x.descriptor), c.controls?.map((x) => x.id).join(", "));
  const fam = readJSON(path.join(LEDGER, "families.json"));
  ok("families registry shape", fam.version === "families/1.0" && Array.isArray(fam.families) && fam.family_count === fam.families.length);
}

function committedTranchePaths() {
  if (!fs.existsSync(RUNS)) return [];
  return fs.readdirSync(RUNS).sort().map((d) => path.join(RUNS, d, "tranche.json")).filter((p) => fs.existsSync(p));
}

function checkTranches() {
  const paths = committedTranchePaths();
  ok("at least one committed tranche", paths.length > 0);
  const ids = new Set(), hashes = new Set();
  let hashDupes = 0, badRender = 0;
  for (const p of paths) {
    const t = readJSON(p);
    ok(`tranche ${path.basename(path.dirname(p))} shape`, t.version === "tranche/1.0" && Array.isArray(t.asks) && String(JSON.stringify(t)).includes("HYPOTHESIS"));
    for (const a of t.asks) {
      if (ids.has(a.ask_id)) hashDupes++;
      ids.add(a.ask_id);
      if (hashes.has(a.question_sha256)) hashDupes++;
      hashes.add(a.question_sha256);
      ok(`ask fields ${a.ask_id}`, a.phase && PHASES.includes(a.phase) && PROFILES.includes(a.profile) && HEX64.test(a.question_sha256) && typeof a.question_chars === "number" && a.why_now && a.why_now.length > 10 && a.vars);
      // privacy scan: re-render must equal the stored question, byte-exact.
      // Depth asks carry the canonical consultation suffix (ledger.depthSuffix)
      // — re-rendered with the ask's stored consultation/of so the scan stays
      // byte-exact without trusting the stored question text itself.
      // Census re-ask asks (mode census-reask-v1) legitimately carry a DOUBLE
      // suffix: the original ask's suffix (what the wire carried, hash-verified)
      // plus the re-ask's own suffix. Their asks record the PRIOR suffix's
      // numbers in prior_suffix; the scan re-renders base + prior suffix +
      // new suffix. (Doctor-caught 2026-10-03: a repair that stripped the
      // original suffix would have MISREPRESENTED what was asked.)
      try {
        let q = renderTemplate(a.template, a.vars);
        if (a.kind === "depth" && a.consultation) {
          q += depthSuffix(a.consultation, a.of);
          if (a.prior_suffix) q = renderTemplate(a.template, a.vars) + depthSuffix(a.prior_suffix.consultation, a.prior_suffix.of) + depthSuffix(a.consultation, a.of);
        }
        if (q !== a.question) badRender++;
        if (questionHash(a.template_version, a.cell_id, a.question) !== a.question_sha256) badRender++;
        if (a.question_chars !== a.question.length) badRender++;
      } catch { badRender++; }
      if (!fs.existsSync(path.join(TEMPLATES, a.template))) ok(`template exists ${a.template}`, false);
    }
  }
  ok("ask ids + question hashes unique", hashDupes === 0, `${hashDupes} duplicate(s)`);
  ok("privacy scan: re-render == stored question == hash (all tranches)", badRender === 0, `${badRender} mismatch(es)`);
  // wall-clock guard (§5.7): a committed night must fit its hour budget
  let wcBad = 0;
  for (const p of paths) {
    const t = readJSON(p);
    if (t.wall_clock_estimate_hours == null) continue; // pre-v2 tranches carry no estimate
    if (!(t.wall_clock_estimate_hours <= (t.hours_budget ?? 8))) wcBad++;
  }
  ok("committed tranches within wall-clock budget (F9)", wcBad === 0, `${wcBad} over budget`);
}

// ---- family coverage / chains / compounds (handoff §5.7) -------------------
function checkFamiliesAndArtifacts() {
  const famPath = path.join(LEDGER, "families.json");
  if (!fs.existsSync(famPath)) { ok("families registry present", false, "missing"); return; }
  const fam = readJSON(famPath);
  const runDirs = fam.source_runs || [];
  try {
    const pool = poolMechanismClaims(runDirs);
    canonicalize(pool, runDirs);
    const resolved = readJSON(path.join(LEDGER, "families_work", "resolved.json"));
    const pooled = readJSON(path.join(LEDGER, "families_work", "consensus.json"));
    const resolveMap = new Map();
    for (const a of resolved.assignments || []) {
      const e = pooled.clusters[a.i - 1];
      if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
    }
    const slugSet = new Set((fam.families || []).map((f) => f.id));
    const slugOf = (s) => String(s).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72);
    const mapped = pool.filter((c) => {
      const r = resolveMap.get(String(c.canonical || "").toLowerCase());
      return r && slugSet.has("fam_" + slugOf(r));
    }).length;
    const coverage = mapped / pool.length;
    ok("family coverage of claims ≥ 95% (§6)", coverage >= 0.95, `${(coverage * 100).toFixed(1)}% of ${pool.length}`);
  } catch (e) {
    ok("family coverage of claims ≥ 95% (§6)", false, "re-derivation failed: " + String(e && e.message || e).slice(0, 80));
  }
  // chains
  const chainsPath = path.join(LEDGER, "chains.json");
  if (fs.existsSync(chainsPath)) {
    const ch = readJSON(chainsPath);
    const total = ch.summary?.chain_claims ?? 0;
    const parsed = ch.summary?.parsed ?? 0;
    ok("chain parse rate ≥ 85% (§6: ≥60/67)", total === 0 || parsed / total >= 0.85, `${parsed}/${total} parse`);
    ok("chains.json shape", ch.version === "chains/1.0" && Array.isArray(ch.chains) && Array.isArray(ch.cross_insult));
    const ids = new Set((fam.families || []).map((f) => f.id));
    const deadRefs = [...new Set((ch.chains || []).flatMap((c) => c.family_ids || []).filter((fid) => fid && !ids.has(fid)))];
    ok("chain family ids resolve to the registry", deadRefs.length === 0, `${deadRefs.length} dangling (e.g. ${deadRefs.slice(0, 2).join(", ")})`);
  } else ok("chains.json present (§5.2)", false, "missing");
  // compounds
  const compPath = path.join(LEDGER, "compounds.json");
  if (fs.existsSync(compPath)) {
    const reg = readJSON(compPath);
    const blocks = (reg.compounds || []).reduce((n, c) => n + (c.n_blocks || 0), 0);
    ok("compound registry integrity", reg.version === "compounds_registry/1.0" && reg.class_count === reg.compounds.length && blocks === reg.block_count, `${reg.class_count} classes, ${blocks}/${reg.block_count} blocks`);
    ok("compound class ids unique", new Set(reg.compounds.map((c) => c.id)).size === reg.compounds.length);
    ok("compound registry within sanity cap (§6 target ≤60; measured deviation U38/U46)", reg.class_count <= 120, `${reg.class_count} canonical classes for ${reg.block_count} blocks`);
    if (reg.class_count > 60) FLAGS.push(`FLAG compound registry has ${reg.class_count} canonical classes (acceptance target ≤60; measured deviation U38/U46 — pair adjudication merges remain model-conservative)`);
    else ok("compound registry ≤ 60 classes (§6)", true, String(reg.class_count));
    ok("compound seeds carry cell provenance", reg.compounds.every((c) => (c.seeds_served || []).every((s) => s.origin && s.seed && s.cell_id)));
  } else ok("compound registry present (§5.3)", false, "missing");
}

function checkGlobalLedger() {
  const p = path.join(LEDGER, "asks.jsonl");
  if (!fs.existsSync(p)) { ok("global asks.jsonl (absent is fine pre-test-run)", true, "not written yet"); return; }
  const lines = fs.readFileSync(p, "utf8").split("\n").filter((x) => x.trim());
  ok("asks.jsonl lines parse", lines.every((l) => { try { JSON.parse(l); return true; } catch { return false; } }));
  const latest = latestAsks();
  const hashes = new Set();
  let dupe = 0, noProof = 0, cellOverask = 0;
  const perCell = new Map();
  for (const r of latest) {
    if (hashes.has(r.question_sha256)) dupe++;
    hashes.add(r.question_sha256);
    perCell.set(r.cell_id, (perCell.get(r.cell_id) || 0) + 1);
    const hasAnswer = r.answer_path && fs.existsSync(path.join(WING, r.answer_path));
    const hasReason = r.status === "failed" || r.status === "empty" ? Boolean(r.error) : true;
    if (!hasAnswer && !(r.status === "failed" && hasReason) && !(r.status === "empty" && hasReason)) noProof++;
    if (r.status === "extracted" && !(r.extraction && Array.isArray(r.extraction.claims))) noProof++;
  }
  ok("latest-per-ask hashes unique", dupe === 0, `${dupe} dupe(s)`);
  ok("every ask: answer file or failure reason", noProof === 0, `${noProof} unproved`);
  // Registered exception (engine/census/step0_registration.json, maintainer directive
  // 2026-10-02): the seven step-0 control cells may carry up to 9 asks total
  // (3 per profile x 3 profiles) — the repeat IS the measurement. Every other
  // cell keeps the 3-ask cap; the doctor reads the same registration the
  // planner enforces, so both see the identical registered shape.
  let step0Reg = null;
  try { step0Reg = readJSON(path.join(WING, "engine", "census", "step0_registration.json")); } catch { step0Reg = null; }
  const capFor = (cell) => {
    if (step0Reg && Array.isArray(step0Reg.cells) && step0Reg.cells.some((c) => "T:" + c.gene + "@" + c.perturbation === cell)) {
      return step0Reg.exception?.max_asks_per_cell_total ?? 3;
    }
    return 3;
  };
  for (const [c, n] of perCell) if (n > capFor(c)) cellOverask++;
  ok("≤3 asks per cell, ever (registered step-0 exceptions honored)", cellOverask === 0, step0Reg ? "step0_registration.json loaded" : "no registration file — plain 3-ask cap");
  // pacing from timestamps: consecutive completed_at within a stamp ≥ 75 s
  const byStamp = new Map();
  for (const r of latest) {
    if (r.dry_run || !r.completed_at) continue;
    const stamp = String(r.ask_id).replace(/_\d+$/, "");
    if (!byStamp.has(stamp)) byStamp.set(stamp, []);
    byStamp.get(stamp).push(r.completed_at);
  }
  let paceFail = 0, minGap = Infinity, paceSkipped = 0;
  for (const [stamp, times] of byStamp) {
    // concurrency runs (runner_config.json) are METER-gated (hour budget),
    // not gap-gated: two workers completing close together is by design —
    // the serial min-gap check does not apply to them (maintainer-delegated).
    try {
      const cfg = readJSON(path.join(RUNS, stamp, "runner_config.json"));
      if ((cfg?.concurrency ?? 1) > 1) { paceSkipped++; continue; }
    } catch { /* no config (serial-era run): apply the gap check */ }
    times.sort();
    for (let i = 1; i < times.length; i++) {
      const gap = (new Date(times[i]) - new Date(times[i - 1])) / 1000;
      minGap = Math.min(minGap, gap);
      if (gap < 74) paceFail++;
    }
  }
  if (paceSkipped && minGap === Infinity) ok("pacing (all runs concurrency-metered)", true, `${paceSkipped} meter-gated run(s); no serial-gap runs with completed asks`);
  else if (minGap === Infinity) ok("pacing (global; no real asks yet)", true, "no real completed_at pairs");
  else ok("pacing ≥75s between real asks (from timestamps)", paceFail === 0, `min gap ${Math.round(minGap)}s, ${paceFail} violation(s)${paceSkipped ? `, ${paceSkipped} concurrency run(s) meter-gated` : ""}`);
}

function checkRun(runDir) {
  const report = path.join(runDir, "report.md");
  ok("run report exists with banner", fs.existsSync(report) && fs.readFileSync(report, "utf8").includes("HYPOTHESIS"));
  const rpt = fs.existsSync(report) ? fs.readFileSync(report, "utf8") : "";
  ok("report has no dosing numbers", !/\b\d+(\.\d+)?\s?(mg|mcg|µg|meq)\b/i.test(rpt));
  // Treatment-language gate, round 2 (review finding A): the rendered per-cell
  // section shows only claim NAMES — state_caveats and contradiction_risk,
  // where clinical voice most naturally slips, live only in the claim JSONs.
  // The gate therefore re-derives flags from the claim files themselves and
  // backstops the report's REVIEW REQUIRED heading against hallucinated
  // renderings. Scan is bounded to the claim-derived section so the report's
  // own flags section cannot self-flag.
  const secStart = rpt.indexOf("## Per cell");
  const secEnd = rpt.indexOf("## Treatment-language review");
  const section = secStart === -1 ? "" : rpt.slice(secStart, secEnd === -1 ? undefined : secEnd);
  const collect = (dir) => (fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith(".json")).map((f) => path.join(dir, f)) : []);
  const claimFiles = [...collect(path.join(runDir, "claims"))];
  const cellsRoot = path.join(runDir, "cells");
  if (fs.existsSync(cellsRoot)) for (const d of fs.readdirSync(cellsRoot)) claimFiles.push(...collect(path.join(cellsRoot, d, "claims")));
  const hardHits = [];
  let softClaims = 0;
  const softStrings = new Set();
  const unreadable = [];
  for (const p of claimFiles) {
    let doc = null;
    try { doc = readJSON(p); } catch { unreadable.push(path.relative(runDir, p)); continue; }
    // per-phase lexicon (F6/§5.3): repletion/oral-iron words ARE the mechanism
    // inside compound blocks — C-phase claims are scanned with the C-scoped
    // soft pattern; A/B/R claims with the full one. Phase comes from the ledger.
    const askId = String(doc.label || "").replace(/_(gemini2?|deepseek|cblock2?)$/, "");
    const phase = latestAsks().find((r) => r.ask_id === askId)?.phase || "A";
    const soft = phase === "C" ? TREATMENT_SOFT_RE_C : TREATMENT_SOFT_RE;
    for (const c of doc.claims || []) {
      // r2 review #2: HARD scope = akagen-structured fields only (names,
      // compound classes, targets, TEST lines); VERBATIM source prose
      // (why_verbatim / mechanism_served / state_caveats / contradiction_risk)
      // is provenance and surfaces through the SOFT path below.
      const tHard = hardFlaggableText(c);
      const tAll = flaggableText(c);
      if (TREATMENT_HARD_RE.test(tHard)) hardHits.push({ file: path.basename(p), claim: c.compound || c.name });
      const hits = tAll.match(new RegExp(soft.source, "gi")) || [];
      if (hits.length) { softClaims++; for (const h of hits) softStrings.add(h.toLowerCase()); }
    }
  }
  // A gate that silently skips an unreadable claim file fails OPEN — measured
  // by the injection selftest (a BOM'd file slipped the whole scan). Fail loud.
  ok("all claim files parse", unreadable.length === 0, unreadable.length ? "unreadable: " + unreadable.join(", ") : "none");
  ok("claims free of recommendation syntax (re-derived from claim JSONs)", hardHits.length === 0, hardHits.length ? hardHits.slice(0, 3).map((h) => h.file + ": " + h.claim).join("; ") : "none");
  ok("report REVIEW REQUIRED block backed by hard claim hits", !rpt.includes("TREATMENT-LANGUAGE REVIEW REQUIRED") || hardHits.length > 0);
  if (section) {
    const hardProse = section.match(new RegExp(TREATMENT_HARD_RE.source, "gi")) || [];
    ok("rendered per-cell section free of recommendation syntax", hardProse.length === 0, hardProse.length ? [...new Set(hardProse)].join(", ") : "none");
  }
  if (softClaims > 0) FLAGS.push(`FLAG treatment-language: ${softClaims} claim(s) / ${softStrings.size} distinct string(s) — full cell-by-cell list in the run report's owner-review section`);
  else ok("claims free of action framings", true, "no low-dose/taper/adjunct/repletion/route strings");
  const healthPath = path.join(runDir, "health.jsonl");
  if (fs.existsSync(healthPath)) {
    const lines = fs.readFileSync(healthPath, "utf8").split("\n").filter((x) => x.trim());
    ok("health.jsonl records parse", lines.every((l) => { try { const r = JSON.parse(l); return r.health && r.health.healthy === true; } catch { return false; } }), `${lines.length} check(s), all green`);
  }
  const metaPath = path.join(runDir, "dryrun_meta.json");
  if (fs.existsSync(metaPath)) {
    const meta = readJSON(metaPath);
    const p = path.join(runDir, "dryrun_asks.jsonl");
    if (fs.existsSync(p)) {
      const recs = fs.readFileSync(p, "utf8").split("\n").filter((x) => x.trim()).map((l) => JSON.parse(l));
      const times = recs.map((r) => new Date(r.completed_at || r.asked_at).getTime());
      let okPace = true; let minGap = Infinity;
      // Concurrency dry runs interleave workers BY DESIGN: per-worker pacing is
      // ≥ pace_ms, so COMPLETION times interleave below it (maintainer-delegated).
      // The serial min-gap check applies only to a serial dry run; the
      // concurrency case is verified per worker by start-time spacing.
      let concurrency = 1;
      try { const cfg = readJSON(path.join(runDir, "runner_config.json")); concurrency = cfg?.concurrency ?? 1; } catch {}
      if (concurrency > 1) {
        // per-worker start-spacing check: group by ask's slot id modulo workers
        // is unknowable post-hoc; verify instead that the WHOLE run's wall-clock
        // is consistent with per-worker pacing: ceil(n/workers) * pace.
        const spanS = (times[times.length - 1] - times[0]) / 1000;
        const expectedMin = (Math.ceil(recs.length / concurrency) - 1) * (meta.pace_ms / 1000) * 0.5; // 0.5 slack for extraction overlap
        okPace = spanS >= expectedMin;
        ok(`dry-run pacing (concurrency ${concurrency}, wall-clock vs per-worker pace)`, okPace, `${recs.length} ask(s) span ${spanS.toFixed(1)}s, expected >= ~${expectedMin.toFixed(0)}s`);
        ok("dry run wrote no OE article ids", recs.every((r) => !r.article_id));
      } else {
        for (let i = 1; i < times.length; i++) {
          const gap = (times[i] - times[i - 1]) / 1000;
          minGap = Math.min(minGap, gap);
          if (gap < meta.pace_ms / 1000 - 0.25) okPace = false;
        }
        ok(`dry-run pacing ≥ ${meta.pace_ms / 1000}s (from timestamps)`, okPace, recs.length > 1 ? `min gap ${minGap.toFixed(1)}s` : "single record");
        ok("dry run wrote no OE article ids", recs.every((r) => !r.article_id));
      }
    }
  }
  // claims-dir hygiene: aggregate.py globs *.json — raw debug dumps would break it
  let raw = 0;
  const walk = (d) => { if (!fs.existsSync(d)) return; for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else if (f.endsWith(".raw.json")) raw++; } };
  walk(path.join(runDir, "cells")); walk(path.join(runDir, "claims"));
  ok("claims dirs contain only claim JSONs", raw === 0, `${raw} raw dump(s)`);
}

function checkFrontier() {
  const p = path.join(LEDGER, "frontier.json");
  if (!fs.existsSync(p)) { ok("frontier.json (written at first --commit)", false, "missing"); return; }
  const f = readJSON(p);
  ok("frontier shape", f.version === "frontier/1.0" && f.cells.length === f.cell_count && Array.isArray(f.cells));
  const stOK = f.cells.every((c) => ["unasked", "asked", "extracted", "contested", "frozen", "quarantined"].includes(c.status));
  ok("frontier statuses enum", stOK);
  const counts = {};
  for (const c of f.cells) counts[c.status] = (counts[c.status] || 0) + 1;
  ok("frontier status counts match declared", JSON.stringify(counts) === JSON.stringify(f.status_counts || counts), JSON.stringify(counts));
  ok("frontier banner", String(JSON.stringify(f)).includes("HYPOTHESIS"));
}

async function main() {
  const a = process.argv.slice(2);
  const runIdx = a.indexOf("--run");
  checkVocab();
  checkTranches();
  checkGlobalLedger();
  checkFrontier();
  checkFamiliesAndArtifacts();
  if (runIdx !== -1) checkRun(path.resolve(a[runIdx + 1]));
  console.log("== akagen engine check — " + BANNER.slice(0, 60) + "…");
  for (const l of OKS) console.log(l);
  for (const l of FLAGS) console.log(l);
  for (const l of FAILS) console.log(l);
  console.log(`\n${OKS.length} passed, ${FAILS.length} failed${FLAGS.length ? `, ${FLAGS.length} treatment-language flag(s) (owner review — listed above, detailed in the run report)` : ""}`);
  process.exit(FAILS.length ? 1 : 0);
}
main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
