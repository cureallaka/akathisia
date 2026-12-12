#!/usr/bin/env node
// run.mjs — the akagen serial runner (brief §6 step 7). Takes a COMMITTED
// tranche, drives ONE oe-client process, and for each ask:
// ask -> save answer -> extract -> stage cell -> checkpoint -> pace.
//
//   node engine/run.mjs --tranche engine/runs/<ts>/tranche.json [--pace 75]
//        [--cap 120] [--dry-run] [--ask-timeout 300] [--extract-model google/gemini-3.8-flash]
//
// Safety contract (§3, adapted from akapath/tools/cite-oe.mjs run mode, U11):
// serial asks; pace floor 75 s; oe_health pre-run and at 50 then every 50;
// checkpoint after every ask (global asks.jsonl events + files on disk);
// PERMANENT abort on: unhealthy relay, two consecutive ask failures, any
// 403/challenge/DataDome/rate-limit/login text, or ask latency > 2x the
// first-five-ask baseline. A flagged account ends the project.
// --dry-run (U12): everything except the OE ask (fake answer marked DRY RUN)
// and except extraction/aggregation (proven on real answers in Phase 0 step 5).
// A dry run never writes the global ledger or poisons question hashes.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  BANNER, WING, RUNS, readJSON, writeJSON, latestAsks, appendAsk, sleep,
} from "./lib/ledger.mjs";import { openClient, checkHealth, askOE, FATAL_ASK_RE, baselineGuard, fetchAnswer } from "./lib/asker.mjs";
import { extractOne, stageCell, aggregate } from "./lib/extractor.mjs";
import { writeReport } from "./lib/report.mjs";

const ENGINE = path.dirname(fileURLToPath(import.meta.url));

function parseArgs() {
  const o = { tranche: null, pace: 75, cap: 120, dryRun: false, askTimeout: 600, extractModel: "google/gemini-3.8-flash", fallbackModel: "deepseek/deepseek-v4.1-flash", concurrency: 1, hourBudget: null, oeDb: null, hourBudgetTest: false, baselineMultiplier: null };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--tranche") o.tranche = a[++i];
    else if (a[i] === "--pace") o.pace = Number(a[++i]);
    else if (a[i] === "--cap") o.cap = Number(a[++i]);
    else if (a[i] === "--dry-run") o.dryRun = true;
    else if (a[i] === "--ask-timeout") o.askTimeout = Number(a[++i]);
    else if (a[i] === "--extract-model") o.extractModel = a[++i];
    else if (a[i] === "--fallback-model") o.fallbackModel = a[++i];
    else if (a[i] === "--concurrency") o.concurrency = Math.max(1, Number(a[++i]) || 1);
    else if (a[i] === "--hour-budget") o.hourBudget = Number(a[++i]);
    else if (a[i] === "--oe-db") o.oeDb = a[++i];
    else if (a[i] === "--hour-budget-test") o.hourBudgetTest = true;
    else if (a[i] === "--baseline-multiplier") o.baselineMultiplier = Number(a[++i]);
  }
  if (!o.tranche && !o.hourBudgetTest) { console.error("ERROR: --tranche <engine/runs/<ts>/tranche.json> required (or --hour-budget-test)"); process.exit(1); }
  o.baselineMultiplier = o.baselineMultiplier ?? (o.concurrency > 1 ? 3 : 2); // maintainer 2026-10-03: 3x under concurrency
  return o;
}

// --hour-budget (maintainer throughput directive, 2026-10-03): before each ask,
// count the ACCOUNT's asks in the LAST 60 MINUTES from the openevidence-mcp
// ledger (READ-ONLY — every session). At >= the budget, wait until the OLDEST
// ask in the window ages out (+5 s margin), then re-check, logging every
// check. Read failures retry 10 x 60 s and then FATAL: this meter protects the
// shared account. (--day-budget 600/24h is DROPPED — superseded by this meter.)
async function hourBudgetCount(oeDbPath) {
  const { DatabaseSync } = await import("node:sqlite");
  const os = await import("node:os");
  const dbPath = oeDbPath || path.join(os.homedir(), ".openevidence-mcp", "db", "oe.sqlite");
  const db = new DatabaseSync(dbPath, { readOnly: true });
  try {
    const since = Date.now() - 60 * 60 * 1000;
    const row = db.prepare("SELECT COUNT(*) AS n, MIN(asked_at) AS oldest FROM ask_log WHERE asked_at >= ?").get(since);
    return { count: row?.n ?? 0, oldest: row?.oldest ?? null };
  } finally { db.close(); }
}

async function hourBudgetGate(opts, log) {
  for (;;) {
    let res = null;
    try { res = await hourBudgetCount(opts.oeDb); }
    catch (e) {
      let tries = 1;
      for (; tries <= 10; tries++) {
        log(`hour-budget: ledger read failed (${String(e.message).slice(0, 80)}) — retry ${tries}/10 in 60 s`);
        await sleep(60_000);
        try { res = await hourBudgetCount(opts.oeDb); break; } catch (e2) { e = e2; }
      }
      if (!res) throw new Error("hour-budget: the account ledger stayed unreadable after 10 tries — aborting rather than asking unprotected");
    }
    if (res.count < opts.hourBudget) { log(`hour-budget: ${res.count} account ask(s) in the last 60 min < ${opts.hourBudget} — clear to ask`); return; }
    const oldestAgeOut = res.oldest ? res.oldest + 60 * 60 * 1000 + 5000 - Date.now() : 60_000;
    const waitMs = Math.max(oldestAgeOut, 30_000);
    log(`hour-budget: ${res.count} account ask(s) in the last 60 min >= ${opts.hourBudget} — waiting ${Math.round(waitMs / 1000)} s for the oldest to age out, then re-checking`);
    await sleep(waitMs);
  }
}

function readDoneLocal(runDir) {
  const p = path.join(runDir, "dryrun_asks.jsonl");
  const map = new Map();
  if (fs.existsSync(p)) for (const l of fs.readFileSync(p, "utf8").split("\n").filter((x) => x.trim())) { const r = JSON.parse(l); map.set(r.ask_id, r); }
  return map;
}

async function main() {
  const opts = parseArgs();
  // --hour-budget-test: one offline account-ledger check (no tranche, no ask,
  // no files written) — proves the query and the threshold decision offline
  // (maintainer directive: "…").
  if (opts.hourBudgetTest) {
    if (!opts.hourBudget) { console.error("ERROR: --hour-budget-test needs --hour-budget <max> (use a small value like 1 to force the wait branch)"); process.exit(1); }
    try {
      const res = await hourBudgetCount(opts.oeDb);
      console.log(JSON.stringify({ hour_budget_test: true, account_asks_last_60min: res.count, oldest_in_window_epoch_ms: res.oldest, budget: opts.hourBudget, decision: res.count < opts.hourBudget ? "clear to ask" : `would wait until the oldest ages out (≈ ${Math.max(0, Math.round((res.oldest + 60 * 60 * 1000 + 5000 - Date.now()) / 1000))} s), then re-check` }));
      process.exit(0);
    } catch (e) { console.error("hour-budget-test FAILED: " + e.message); process.exit(1); }
  }
  const tranchePath = path.resolve(opts.tranche);
  const tranche = readJSON(tranchePath);
  if (tranche.version !== "tranche/1.0") { console.error("ERROR: not a tranche/1.0 file: " + tranchePath); process.exit(1); }
  // Fail closed on profile plumbing (maintainer catch, 2026-09-20): every ask must
  // carry an explicit profile — the runner sends it on the wire and refuses to
  // start otherwise. The pre-fix run's asks went to OE's default Light model.
  for (const a of tranche.asks) {
    if (!["snow", "sackett", "osler"].includes(a.profile)) {
      console.error(`FATAL: ask ${a.ask_id} carries profile ${JSON.stringify(a.profile)} — refusing to run with unset/unknown model profiles`);
      process.exit(1);
    }
  }
  const runDir = path.dirname(tranchePath);
  const runDirRel = path.relative(WING, runDir).replace(/\\/g, "/");
  fs.mkdirSync(path.join(runDir, "answers"), { recursive: true });
  const paceMs = (opts.dryRun ? opts.pace : Math.max(opts.pace, 75)) * 1000; // 75 s floor is a real-ask safety contract (§3)
  const cap = Math.max(0, Math.min(opts.cap, tranche.asks.length));

  // pidfile guard (cite-oe pattern): never two runners.
  const pidPath = path.join(runDir, "run.pid");
  if (fs.existsSync(pidPath)) {
    try { const prev = JSON.parse(fs.readFileSync(pidPath, "utf8")); process.kill(prev.pid, 0); console.error(`fatal: another run is active (pid ${prev.pid}, started ${prev.started_at}). Never run two.`); process.exit(1); }
    catch { /* stale lock */ }
  }
  fs.writeFileSync(pidPath, JSON.stringify({ pid: process.pid, started_at: new Date().toISOString(), dry_run: opts.dryRun }));
  if (opts.dryRun) writeJSON(path.join(runDir, "dryrun_meta.json"), { dry_run: true, pace_ms: paceMs, cap, started_at: new Date().toISOString() });

  const abortReasons = [];
  let client = null;
  const abort = async (reason) => {
    abortReasons.push(reason);
    console.error(`\n*** RUN ABORTED: ${reason} ***`);
    try { fs.appendFileSync(path.join(runDir, "abort.log"), JSON.stringify({ at: new Date().toISOString(), reason, abortReasons }) + "\n"); } catch {}
    if (client) { try { await client.stop(); } catch {} }
    try { fs.unlinkSync(pidPath); } catch {}
    process.exit(2);
  };

  const done = opts.dryRun ? readDoneLocal(runDir) : new Map(latestAsks().map((r) => [r.ask_id, r]));
  const records = [];
  // baseline + worker-pool state live below (maintainer throughput directive 2026-10-03)

  if (!opts.dryRun) {
    client = openClient(runDir);
    try { await client.initialize(); } catch (e) { await abort(`oe server initialize failed: ${e.message}`); }
    console.error("[run] oe server up: " + JSON.stringify(client.serverInfo));
  }
  // Health checks are CHECKPOINTED (U22): every result lands in health.jsonl
  // so the morning report can show relay condition at each boundary instead of
  // asserting "all green" from an absent artifact.
  const checkHealthLogged = async (why) => {
    if (opts.dryRun) return null;
    const h = await checkHealth(client, why, abort);
    try { fs.appendFileSync(path.join(runDir, "health.jsonl"), JSON.stringify({ at: new Date().toISOString(), why, health: h }) + "\n"); } catch {}
    return h;
  };
  if (!opts.dryRun) await checkHealthLogged("pre-run");
  console.error(`[run] ${opts.dryRun ? "DRY RUN — " : ""}${cap} ask(s) queued, pace ${paceMs / 1000}s, tranche ${tranche.stamp} (${BANNER.slice(0, 40)}…)`) ;

  const doExtract = async (baseRec, answerPath, ask) => {
    appendAsk(baseRec); // checkpoint 1: fetched (a resume re-appends; latest line wins)
    const ex = await extractOne({ runDirRel, answerAbs: answerPath, askId: ask.ask_id, schema: ask.phase === "C" ? "compound" : ask.phase === "L" ? "recognition" : ask.phase === "T" ? "census-target" : "mechanism", extractModel: opts.extractModel, fallbackModel: opts.fallbackModel });
    const rec2 = { ...baseRec, status: ex.ok ? "extracted" : "failed", completed_at: new Date().toISOString(), extraction: { model: ex.model, claims_path: ex.claims_path, parse_ok: ex.ok, claims: ex.claims, error: ex.error || null } };
    appendAsk(rec2); // checkpoint 2: extraction outcome
    records.push(rec2); done.set(ask.ask_id, rec2);
    if (ex.ok) {
      const st = await stageCell({ runDir, runDirRel, cellId: ask.cell_id, phase: ask.phase, claimsAbsPath: path.join(WING, ex.claims_path), label: ex.label });
      ex.claims_path = st.claims_path || ex.claims_path; // C claims move into the cell dir (top-level consensus is mechanism-only)
      console.error(`[run] ${ask.ask_id} ${ask.cell_id} -> ${ex.claims.length} claim(s) (${ex.model}, attempt ${ex.attempts}) staged ${st.kind}`);
    } else {
      console.error(`[run] ${ask.ask_id} extraction FAILED: ${ex.error}`);
    }
    return rec2;
  };

  // Latency baseline (maintainer-delegated): under concurrency the serial
  // baseline misfires — archive it and re-take, with the 3x multiplier.
  const baselinePath = path.join(runDir, "latency_baseline.json");
  const latencies = (() => { try { return readJSON(baselinePath); } catch { return {}; } })();
  const saveBaseline = () => { try { writeJSON(baselinePath, latencies); } catch {} };
  if (opts.concurrency > 1 && latencies.__concurrency !== opts.concurrency) {
    const hadSerial = Object.keys(latencies).some((k) => !k.startsWith("__"));
    if (hadSerial) { try { fs.renameSync(baselinePath, path.join(runDir, "latency_baseline.serial.json")); } catch {} }
    latencies.__concurrency = opts.concurrency;
    latencies.__multiplier = opts.baselineMultiplier;
    saveBaseline();
    console.error(`[run] latency baseline re-taken for concurrency ${opts.concurrency} (serial baseline archived; abort multiplier ${opts.baselineMultiplier}x)`);
  }
  const saveMeta = () => { try { writeJSON(path.join(runDir, "runner_config.json"), { concurrency: opts.concurrency, hour_budget: opts.hourBudget, baseline_multiplier: opts.baselineMultiplier, pace_s: opts.pace, cap, started_at: new Date().toISOString() }); } catch {} };
  saveMeta();

  // ---- worker pool (maintainer throughput directive 2026-10-03) -------------------
  // concurrency 2, per-worker 75 s pace, the registered tranches. Shared state:
  // one queue, one done-map, one failure streak, one completion counter. The
  // hour-budget meter gates every ask; the 429 ladder backs off and retries the
  // same ask; 403/challenge/DataDome/login stays fatal; two consecutive
  // non-rate-limit failures abort.
  const queue = tranche.asks.slice();
  let qHead = 0;
  // the cap bounds ASK ATTEMPTS: claimed increments at claim time (check-then-
  // act across two workers could otherwise overshoot by one — measured 9 for
  // --cap 8 in the first dry run)
  const state = { asked: 0, claimed: 0, consecutive: 0, completed: 0, successCount: 0, lastBoundary: 0, abortFlag: false };
  const workerLastStart = Array.from({ length: opts.concurrency }, () => 0);
  const hourLog = (msg) => { try { fs.appendFileSync(path.join(runDir, "hour_budget.jsonl"), JSON.stringify({ at: new Date().toISOString(), msg }) + "\n"); } catch {} };
  const RATE_LIMIT_RE = /\brate.?limit\b|\btoo many requests\b|\b429\b/i;

  const workerLoop = async (w) => {
    for (;;) {
      if (state.abortFlag) return;
      if (state.claimed >= cap) { console.error("[run] cap reached"); return; }
      if (qHead >= queue.length) { console.error(`[run] worker ${w}: queue drained`); return; }
      const ask = queue[qHead++];
      // NOTE: skipped asks (done/resume-extract/dry-done) do NOT consume the
      // cap — the cap bounds fresh ask attempts (measured: the first chain run
      // fired the default cap 120 after ~20 fresh asks because skips counted).
      try { await processOne(ask, w); } catch (e) { console.error(`[run] worker ${w} unexpected error on ${ask.ask_id}: ${e.message}`); }
    }
  };

  const processOne = async (ask, w) => {
    const prev = done.get(ask.ask_id);
    if (prev && ["extracted", "failed", "empty", "aborted"].includes(prev.status)) { console.error("[run] skip (done: " + prev.status + "): " + ask.ask_id); return; }
    if (opts.dryRun && prev?.status === "fetched") { console.error("[run] skip (dry done): " + ask.ask_id); return; }
    if (!opts.dryRun && prev?.status === "fetched" && prev.answer_path && fs.existsSync(path.join(WING, prev.answer_path))) {
      // crash-resume: the ask itself completed (checkpoint 1) but extraction
      // did not — re-extract from the saved answer; never re-ask OE.
      console.error("[run] resume-extract (answer already on disk): " + ask.ask_id);
      await doExtract({ ...prev, asked_at: prev.asked_at }, path.join(WING, prev.answer_path), ask);
      return;
    }
    state.claimed++; // fresh ask attempt — counted against the cap from here
    // per-worker pace, START-anchored (maintainer 2026-10-03: "…"):
    // the worker's next ask starts >= paceMs after ITS previous START, so ask
    // latency and extraction overlap the wait instead of extending the cycle
    // (completion-anchored pacing measured 2 workers at ~58/h — the meter was
    // not the only bottleneck).
    if (workerLastStart[w]) { const wait = workerLastStart[w] + paceMs - Date.now(); if (wait > 0) await sleep(wait); }
    workerLastStart[w] = Date.now();
    if (opts.hourBudget && !opts.dryRun) await hourBudgetGate(opts, hourLog);
    const rec = {
      ask_id: ask.ask_id, cell_id: ask.cell_id, phase: ask.phase, template_version: ask.template_version,
      question_sha256: ask.question_sha256, profile: ask.profile, question_chars: ask.question_chars,
      why_now: ask.why_now, asked_at: new Date().toISOString(),
    };
    let t0 = Date.now();
    let answerText;
    if (opts.dryRun) {
      answerText = "<!-- DRY RUN — no OE ask was made. Placeholder answer for loop-timing proof only. -->\n";
      rec.latency_s = 0; rec.article_id = null; rec.status = "fetched"; rec.dry_run = true;
      rec.completed_at = new Date().toISOString();
      state.asked++; // the cap counter counts dry completions too — a pre-existing
      // serial-era bug that concurrency made visible (a dry run with --cap 8
      // drained all 502 rows because only real successes incremented)
    } else {
      // the 429 ladder (maintainer-delegated): back off 5/10/20/40/60 min
      // and retry the SAME ask; if the ladder exhausts with zero successful
      // asks (globally) since it began, stop and report "possible chat-count
      // cap" — that one needs the owner. Never a retry loop around anything
      // else; two consecutive non-rate-limit failures abort.
      const BACKOFF_MIN = [5, 10, 20, 40, 60];
      let ladderStart = 0, successCountAtLadderStart = 0;
      for (let attempt = 0; ; attempt++) {
        // the latency measures THIS attempt only: t0 resets after every
        // backoff sleep (measured 2026-10-03: a successful post-backoff retry
        // recorded a 36-minute "latency" and tripped the 3x guard)
        t0 = Date.now();
        let res = null, err = null;
        try { res = await askOE(client, ask.question, { profile: ask.profile, timeoutSec: opts.askTimeout }); } catch (e) { err = e; }
        if (!err) {
          state.consecutive = 0; state.asked++; state.successCount++; state.lastSuccessAt = Date.now();
          rec.latency_s = Math.round((Date.now() - t0) / 100) / 10; rec.completed_at = new Date().toISOString();
          rec.article_id = res?.article_id ?? null;
          const slow = baselineGuard(latencies, Date.now() - t0, ask.profile, opts.baselineMultiplier);
          saveBaseline();
          if (slow) { state.abortFlag = true; await abort(`ask latency ${slow.latencyMs}ms exceeds ${opts.baselineMultiplier}x the early-run baseline ${slow.base}ms`); }
          answerText = await fetchAnswer(res);
          if (!rec.article_id || answerText == null) {
            rec.status = "empty"; rec.error = "oe_ask returned no article_id or no answer.md artifact";

          }
          rec.status = "fetched";
          break;
        }
        const msg = String(err.message);
        if (RATE_LIMIT_RE.test(msg)) {
          if (!ladderStart) { ladderStart = Date.now(); successCountAtLadderStart = state.successCount; }
          const waitedMin = (Date.now() - ladderStart) / 60000;
          const successSince = state.successCount - successCountAtLadderStart;
          if (attempt >= BACKOFF_MIN.length || (successSince === 0 && waitedMin >= 60)) {
            writeJSON(path.join(runDir, "possible_chat_count_cap.json"), { at: new Date().toISOString(), ask_id: ask.ask_id, error: msg.slice(0, 300), ladder_minutes_waited: Math.round(waitedMin * 10) / 10, successful_asks_since_ladder_start: successSince, note: "429s continued past a full hour with zero successful asks — owner-handled (engine/README.md cost model)" });
            state.abortFlag = true;
            await abort("possible chat-count cap: 429s continued past a full hour with zero successful asks — stop and report (owner-handled)");
          }
          const mins = BACKOFF_MIN[Math.min(attempt, BACKOFF_MIN.length - 1)];
          const line = `[run] 429/rate-limit on ${ask.ask_id} — back off ${mins} min (ladder step ${attempt + 1}/${BACKOFF_MIN.length}), then retry`;
          console.error(line); hourLog(line);
          rec.status = "failed"; rec.completed_at = new Date().toISOString(); rec.error = ("429 backoff " + mins + "m: " + msg).slice(0, 300); rec.latency_s = Math.round((Date.now() - t0) / 100) / 10;
          appendAsk(rec); // per-attempt ledger event; latest line wins per ask
          await sleep(mins * 60_000);
          t0 = Date.now(); // the retry's latency starts here — backoff sleep excluded (maintainer directive 2026-10-03)
          continue; // retry the SAME ask
        }
        state.consecutive++;
        rec.status = "failed"; rec.completed_at = new Date().toISOString(); rec.error = msg.slice(0, 300); rec.latency_s = Math.round((Date.now() - t0) / 100) / 10;
        appendAsk(rec); records.push(rec);
        console.error(`[run] ask_failed (${state.consecutive}): ${rec.error}`);
        if (FATAL_ASK_RE.test(msg)) { state.abortFlag = true; await abort(`fatal ask error: ${msg}`); }
        if (state.consecutive >= 2) { state.abortFlag = true; await abort("two consecutive ask failures"); }

        return;
      }
    }
    const answerPath = path.join(runDir, "answers", ask.ask_id + ".md");
    const header = ["<!-- akagen engine answer -->", "<!-- ask: " + ask.ask_id + " | cell: " + ask.cell_id + " | profile: " + ask.profile + (rec.article_id ? " | article: " + rec.article_id : " | DRY RUN: no article") + " -->", "<!-- fetched_at_utc: " + (rec.completed_at || rec.asked_at) + " -->", ""].join("\n");
    fs.writeFileSync(answerPath, header + answerText + "\n");
    rec.answer_path = path.relative(WING, answerPath).replace(/\\/g, "/");
    if (opts.dryRun) {
      rec.extraction = { skipped: "dry-run (U12)", parse_ok: false, claims: [] };
      fs.appendFileSync(path.join(runDir, "dryrun_asks.jsonl"), JSON.stringify(rec) + "\n");
      records.push(rec);
    } else {
      await doExtract(rec, answerPath, ask);
      state.completed++;
      if (state.completed % 50 === 0 && state.lastBoundary !== state.completed) {
        state.lastBoundary = state.completed;
        await checkHealthLogged(`tranche boundary ${state.completed}`);
        await sleep(30000);
      }
    }

  }

  await Promise.all(Array.from({ length: opts.concurrency }, (_, w) => workerLoop(w)));

  if (!opts.dryRun && state.asked > 0) await checkHealthLogged("end-of-run"); // close the relay state even when the run never hits the in-loop 50 boundary
  if (!opts.dryRun && !String(tranche.mode || "").startsWith("census-")) {
    // Census tranches (pilot + step 0 + later) carry no mechanism claims (T
    // claims are staged into their cells), so the top-level mechanism
    // consensus would be an empty artifact — skip it instead of writing a
    // misleading consensus.json.
    const agg = await aggregate(runDirRel); // top-level consensus.json
    console.error("[run] top-level aggregate: " + (agg.ok ? "ok" : agg.err));
  }
  const out = writeReport(runDir, tranche, records, { dryRun: opts.dryRun });
  if (client) { try { await client.stop(); } catch {} }
  try { fs.unlinkSync(pidPath); } catch {}
  console.log(JSON.stringify({ run: tranche.stamp, dry_run: opts.dryRun, asks_this_invocation: records.length, report: path.relative(WING, out), aborted: abortReasons.length }));
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
