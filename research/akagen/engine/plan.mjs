#!/usr/bin/env node
// plan.mjs — the akagen engine planner (brief §3, §6 step 6). DRY-RUN BY
// DEFAULT: builds frontier.json from the ledger vocabularies, ranks the next
// tranche per §3 rule 4, prints it with why_now, and REFUSES any question whose
// sha256 already exists (asked before, or committed to any tranche file).
// Writes nothing unless --commit.
//
//   node engine/plan.mjs                          # rank + print the next tranche (default 12)
//   node engine/plan.mjs --test                   # the owner-prescribed §7 12-ask test tranche
//   node engine/plan.mjs --commit --stamp <ts>    # write runs/<ts>/tranche.json + frontier.json
//   node engine/plan.mjs --consensus runs/2026-09-20_pilot/consensus.json
//
// An ask without a why_now is a planner bug (§3 rule 4) — this file refuses to
// emit one.
import fs from "node:fs";
import path from "node:path";
import {
  BANNER, ENGINE, RUNS, loadExplananda, loadInsults, loadSeeds, loadAkagenClusters,
  renderTemplate, questionHash, writeJSON, saveFrontier, stampUTC, depthSuffix,
} from "./lib/ledger.mjs";
import { buildCells, applyLedger, rankCells, bandOf, BAND_ORDER, bandCap, eligible, whyNow, knownHashes } from "./lib/frontier.mjs";

function parseArgs() {
  const o = { n: 12, test: false, commit: false, stamp: null, profile: "snow", consensus: "runs/2026-09-20_pilot/consensus.json", lCap: 20, hours: 8 };
  const a = process.argv.slice(2);
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--n") o.n = parseInt(a[++i], 10);
    else if (a[i] === "--test") o.test = true;
    else if (a[i] === "--commit") o.commit = true;
    else if (a[i] === "--stamp") o.stamp = a[++i];
    else if (a[i] === "--profile") o.profile = a[++i];
    else if (a[i] === "--consensus") o.consensus = a[++i];
    else if (a[i] === "--l-cap") o.lCap = parseInt(a[++i], 10);
    else if (a[i] === "--hours") o.hours = Number(a[++i]);
  }
  return o;
}

// §7 test tranche: 4 A cells (the §4.2 priority order, insult/state any),
// 4 B cells, 2 akagen UNANIMOUS compound seeds, 2 top akapath census seeds.
function pickTestCells(cells, seeds) {
  const wanted = [
    "A:S-terror-ego-alien@any@any", "A:P-autonomic-surge@any@any",
    "A:S-pressure-buildup@any@any", "A:S-no-sleep-relief@any@any",
    "B:d2-antagonist-antiemetic@acute", "B:ssri-snri@acute",
    "B:benzodiazepine-withdrawal@withdrawal", "B:any@chronic",
  ];
  const byId = new Map(cells.map((c) => [c.cell_id, c]));
  const picked = wanted.map((id) => {
    const c = byId.get(id);
    if (!c) throw new Error("test cell missing from frontier: " + id);
    return c;
  });
  const unan = cells
    .filter((c) => c.origin === "akagen" && c.seed?.meta?.tier === "UNANIMOUS")
    .sort((a, b) => (a.seed.slug < b.seed.slug ? -1 : 1));
  if (unan.length < 2) throw new Error("test tranche needs 2 UNANIMOUS akagen clusters, found " + unan.length);
  picked.push(unan[0], unan[1]);
  const top2 = seeds.seeds.filter((s) => s.discovery_value != null).slice(0, 2);
  for (const s of top2) {
    const c = byId.get("C:akapath:" + s.slug);
    if (!c) throw new Error("census seed cell missing: " + s.slug);
    picked.push(c);
  }
  return picked;
}

async function main() {
  const opts = parseArgs();
  const explananda = loadExplananda();
  const insults = loadInsults();
  const seeds = loadSeeds();
  const clusters = loadAkagenClusters(opts.consensus);
  const built = buildCells({ explananda, insults, seeds, clusters });
  const cells = applyLedger(built.cells);
  const seedExclusions = built.seedExclusions;
  const hashes = knownHashes();
  const stamp = opts.stamp || stampUTC();

  let candidates;
  const refusals = [];
  // depth asks append a numbered independent-consultation suffix to the
  // question (handoff §5.4a: a new hash by the brief's own rule; the template
  // version stays honest). Text is deliberately minimal — it must NOT leak
  // any previous answer's content (blind re-consultation).
  const DEPTH_SUFFIX = (e) => depthSuffix(e.consultation, e.of);
  const renderAsk = (cell, profile, elig) => {
    let question = renderTemplate(cell.template, cell.vars);
    if (elig && elig.kind === "depth") question += DEPTH_SUFFIX(elig);
    return { cell, profile, elig: elig || null, question, hash: questionHash(cell.template_version, cell.cell_id, question) };
  };
  if (opts.test) {
    candidates = pickTestCells(cells, seeds).map((cell) => renderAsk(cell, eligible(cell)?.profile || opts.profile, null));
    for (const r of candidates) {
      if (hashes.has(r.hash)) {
        console.error("REFUSED (test): " + r.cell.cell_id + " — question hash already asked or committed (§3 rule 2); the test tranche must never be double-committed");
        process.exit(1);
      }
    }
  } else {
    // Planner v2 (handoff §3½): hypothesis state first, coverage bands as
    // tiebreakers. Phase L (band 0, osler) runs FIRST on its own cap (--l-cap;
    // outside the snow cap per §5-ending "cap 60 snow plus up to 20 Phase L").
    // Snow bands: osler-mismatch re-asks → controls → residual → contested →
    // B any-state → depth seconds → fresh coverage mop-up. Deferred band (9)
    // is never planned without a maintainer request (U29).
    const ranked = rankCells(cells);
    const byBand = new Map();
    for (const c of ranked) {
      const b = bandOf(c);
      if (!byBand.has(b)) byBand.set(b, []);
      byBand.get(b).push(c);
    }
    candidates = [];
    const taken = new Map();
    const inTranche = new Set();
    const handled = new Set(); // ineligible or hash-refused: never re-tried, never double-logged
    const counts = { l: 0, s: 0 }; // L asks live outside the snow cap (§5-ending)
    const takeFrom = (bands, cap, capKey) => {
      for (const b of bands) {
        if (counts[capKey] >= cap) break;
        const bandCapN = capKey === "l" ? opts.lCap : bandCap(b, opts.n);
        for (const c of byBand.get(b) || []) {
          if (counts[capKey] >= cap || (taken.get(b + ":" + capKey) || 0) >= bandCapN) break;
          if (inTranche.has(c.cell_id) || handled.has(c.cell_id)) continue;
          const e = eligible(c);
          if (!e) { handled.add(c.cell_id); continue; }
          const r = renderAsk(c, e.profile, e);
          if (hashes.has(r.hash)) { handled.add(c.cell_id); refusals.push({ cell_id: c.cell_id, question_sha256: r.hash, why: "question hash already asked or committed (§3 rule 2)" }); continue; }
          hashes.add(r.hash);
          candidates.push(r);
          inTranche.add(c.cell_id);
          counts[capKey]++;
          taken.set(b + ":" + capKey, (taken.get(b + ":" + capKey) || 0) + 1);
        }
      }
    };
    takeFrom([0], opts.lCap, "l"); // Phase L, osler, run first (D7)
    takeFrom([1, 2, 3, 4, 5, 6, 7, 8], opts.n, "s");
    // mop-up (U20): if caps left the SNOW tranche short (a band exhausted),
    // walk the snow bands again WITHOUT caps so the night is never underspent.
    for (const b of [1, 2, 3, 4, 5, 6, 7, 8]) {
      if (counts.s >= opts.n) break;
      for (const c of byBand.get(b) || []) {
        if (counts.s >= opts.n) break;
        if (inTranche.has(c.cell_id) || handled.has(c.cell_id)) continue;
        const e = eligible(c);
        if (!e) continue;
        const r = renderAsk(c, e.profile, e);
        if (hashes.has(r.hash)) { refusals.push({ cell_id: c.cell_id, question_sha256: r.hash, why: "question hash already asked or committed (§3 rule 2)" }); continue; }
        hashes.add(r.hash);
        candidates.push(r);
        inTranche.add(c.cell_id);
        counts.s++;
      }
    }
  }

  const asks = [];
  let nn = 0;
  for (const { cell, profile, question, hash, elig } of candidates) {
    // selection already enforced §3 rule 2 dedupe; this loop only numbers asks
    nn++;
    asks.push({
      ask_id: `${stamp}_${String(nn).padStart(2, "0")}`,
      cell_id: cell.cell_id, phase: cell.phase, template: cell.template,
      template_version: cell.template_version, question_sha256: hash,
      profile: profile || opts.profile, question_chars: question.length,
      kind: elig?.kind || "first", question, vars: cell.vars,
      consultation: elig?.consultation ?? null, of: elig?.of ?? null,
      why_now: whyNow(cell, profile || opts.profile, elig?.kind || null),
    });
  }

  // wall-clock budget (F9): per-profile latency baselines from MEASURED nights
  // (night r2 review #5: snow mean 264.9 s / p95 387 s / max 556.8 s — 2.3x
  // test12; osler mean 33.5 s. The old 310/83 figures came from night r1's
  // smaller sample). Estimate uses the mean + the 75 s pace floor; the printed
  // line carries the distribution so an over-budget night is judged on data.
  const LATENCY_S = { snow: 265, sackett: 265, osler: 34 };
  const LATENCY_NOTE = "measured night r2: snow mean 265s p95 387s max 557s; osler mean 34s";
  const estSeconds = asks.reduce((n, a) => n + (LATENCY_S[a.profile] || 300) + 75, 0);
  const estHours = Math.round((estSeconds / 3600) * 10) / 10;

  console.log("== akagen engine planner v2 " + (opts.test ? "(§7 TEST TRANCHE)" : "(hypothesis-state ranking, handoff §3½)") + " — " + BANNER);
  console.log(`cells in frontier: ${cells.length} (A ${cells.filter((c) => c.phase === "A").length}, B ${cells.filter((c) => c.phase === "B").length}, C ${cells.filter((c) => c.phase === "C").length}, R ${cells.filter((c) => c.phase === "R").length}, L ${cells.filter((c) => c.phase === "L").length}, N ${cells.filter((c) => c.phase === "N").length}) | consensus source: ${opts.consensus}`);
  if (seedExclusions.length) {
    console.log(`seed exclusions (intervention-shaped census entries, §4.4): ${seedExclusions.length}`);
    for (const x of seedExclusions) console.log(`  excluded ${x.seed}`);
  }
  console.log(`proposed ${asks.length} ask(s), refused ${refusals.length} by hash`);
  const comp = asks.reduce((m, a) => ((m[a.phase] = (m[a.phase] || 0) + 1), m), {});
  const kinds = asks.reduce((m, a) => ((m[a.kind] = (m[a.kind] || 0) + 1), m), {});
  const snow = asks.filter((a) => a.profile !== "osler").length;
  console.log(`composition: snow ${snow}/cap ${opts.n} + osler(L) ${comp.L || 0}/cap ${opts.lCap} | phases A ${comp.A || 0}, B ${comp.B || 0}, C ${comp.C || 0}, R ${comp.R || 0}, N ${comp.N || 0}, L ${comp.L || 0} | kinds ${JSON.stringify(kinds)}`);
  console.log(`wall-clock estimate: ${estSeconds}s ≈ ${estHours} h (budget ${opts.hours} h; ${LATENCY_NOTE}; + 75 s pace${estHours > opts.hours ? " — OVER BUDGET" : ""})`);
  for (const a of asks) {
    console.log(`\n[${a.ask_id}] ${a.phase} ${a.cell_id}  profile=${a.profile}  chars=${a.question_chars}${a.kind && a.kind !== "first" ? "  kind=" + a.kind : ""}`);
    console.log(`  hash=${a.question_sha256.slice(0, 16)}…`);
    console.log(`  why_now: ${a.why_now}`);
  }
  for (const r of refusals) console.log(`REFUSED ${r.cell_id}: ${r.why}`);

  if (!opts.commit) { console.log("\n(dry run — nothing written; pass --commit --stamp <ts> to write)"); return; }
  if (estHours > opts.hours) {
    console.error(`FATAL: tranche wall-clock estimate ${estHours} h exceeds the ${opts.hours} h budget — shrink --n/--l-cap (§5.7: never plan a night over the wall-clock budget)`);
    process.exit(1);
  }

  const runDir = path.join(RUNS, stamp);
  fs.mkdirSync(runDir, { recursive: true });
  const frontier = {
    version: "frontier/1.0", lane: BANNER, generated_at_utc: new Date().toISOString(),
    consensus_source: opts.consensus, cell_count: cells.length,
    seed_exclusions: seedExclusions,
    status_counts: cells.reduce((m, c) => ((m[c.status] = (m[c.status] || 0) + 1), m), {}),
    cells,
  };
  saveFrontier(frontier);
  const tranche = {
    version: "tranche/1.0", lane: BANNER, mode: opts.test ? "test" : "ranked-v2",
    created_at_utc: new Date().toISOString(), stamp, cap: asks.length,
    snow_cap: opts.n, l_cap: opts.lCap, hours_budget: opts.hours,
    wall_clock_estimate_s: estSeconds, wall_clock_estimate_hours: estHours,
    consensus_source: opts.consensus, seed_exclusions: seedExclusions, refusals, asks,
  };
  writeJSON(path.join(runDir, "tranche.json"), tranche);
  console.log(`\nCOMMITTED: ${path.join(runDir, "tranche.json")} (${asks.length} asks) + engine/ledger/frontier.json (${cells.length} cells)`);
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
