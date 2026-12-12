#!/usr/bin/env node
// provenance_spotcheck.mjs — seeded random audit of AGENTS.md rule 4
// ("PROVENANCE IS MANDATORY: every claim records which run(s) it came from,
// which extractor(s) extracted it, a verbatim why-quote from the source
// answer, and the citations as they appeared. No provenance, no claim.")
//
// Draws a seeded random sample of claims from the CURRENT graph data and
// verifies each one against the ledger and the saved OE answer on disk. The
// sample is reproducible: same seed + same disk => same claims, same verdicts.
//
//   node engine/tools/provenance_spotcheck.mjs                 # n=15, seed 20260921
//   node engine/tools/provenance_spotcheck.mjs --n 25 --seed 7
//   node engine/tools/provenance_spotcheck.mjs --json
//
// The four rule-4 elements, checked per claim:
//   run_id     the claim's ask id resolves to a ledger record whose answer
//              file exists on disk (the run it came from)
//   extractor  the claim file carries an extractor suffix AND the ledger
//              record carries extraction.model (which extractor extracted it)
//   why_quote  why_verbatim is non-empty AND occurs VERBATIM in the saved OE
//              answer markdown (whitespace-normalized). This is the only check
//              that can catch an invented quote, so it is the point of the tool.
//   citations  key_evidence is a non-empty array (the citations as given;
//              existence of the strings, not verification of the papers —
//              grounded.json is where citation existence is resolved)
//
// This tool NEVER writes to the ledger and never repairs data: a failing claim
// is reported with its id for a human to judge. Offline and deterministic: no
// OE ask, no OpenRouter call, no network.
import fs from "node:fs";
import path from "node:path";
import { ENGINE, WING, readJSON, latestAsks } from "../lib/ledger.mjs";
import { poolMechanismClaims, canonicalize } from "../lib/families.mjs";

const RUN_DIRS = ["runs/2026-09-20_test12", "runs/2026-09-20_night_r1", "runs/2026-09-21_night_r2"];
const GRAPH = path.join(ENGINE, "runs", "graph_preview_v1_1", "akagen_graph.json");

const arg = (flag, dflt) => {
  const i = process.argv.indexOf(flag);
  return i === -1 ? dflt : process.argv[i + 1];
};
const load = (p) => { try { return readJSON(p); } catch { return null; } };

// mulberry32 — a small deterministic PRNG so the sample is reproducible from
// the seed alone (Math.random would make the "seed" a lie).
function mulberry32(a) {
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const normWS = (s) => String(s || "").replace(/\s+/g, " ").trim();

// The claim→family join, replayed read-only exactly as build_graph_v1_1 does
// (canonicalize → resolveMap → family-merge fold → slug), so the sampling
// frame is the claims that are actually IN the current graph.
function joinedPool(graph) {
  const famIds = new Set(graph.nodes.filter((n) => n.kind === "mechanism").map((n) => n.id));
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS);
  const resolved = load(path.join(ENGINE, "ledger", "families_work", "resolved.json"));
  const pooledC = load(path.join(ENGINE, "ledger", "families_work", "consensus.json"));
  const resolveMap = new Map();
  for (const a of resolved?.assignments || []) {
    const e = pooledC?.clusters[a.i - 1];
    if (e && a.family) resolveMap.set(e.name.toLowerCase(), String(a.family).trim());
  }
  for (const c of pool) {
    const r = resolveMap.get(String(c.canonical || "").toLowerCase());
    if (r) c.canonical = r;
  }
  const famCons = load(path.join(ENGINE, "ledger", "families_work", "resolve_consolidate", "consolidated.json"));
  if (famCons) {
    const famNames = new Set([...resolveMap.values()].map((v) => v.toLowerCase()));
    const fEdges = new Map();
    for (const m of famCons.merges || []) {
      if (famNames.has(m.id.toLowerCase()) && famNames.has(m.merge_into.toLowerCase()) && m.id.toLowerCase() !== m.merge_into.toLowerCase()) {
        fEdges.set(m.id.toLowerCase(), m.merge_into);
      }
    }
    for (const c of pool) {
      let n = c.canonical, hops = 0;
      while (fEdges.has(String(n).toLowerCase()) && hops++ < 5) n = fEdges.get(String(n).toLowerCase());
      c.canonical = n;
    }
  }
  for (const c of pool) {
    const id = "fam_" + String(c.canonical || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72);
    c.family_id = famIds.has(id) ? id : null;
  }
  return pool.filter((c) => c.family_id); // the frame = claims present in the graph
}

// answer text per ask id, read once and cached
const answerCache = new Map();
function answerText(rec) {
  if (!rec?.answer_path) return null;
  if (answerCache.has(rec.ask_id)) return answerCache.get(rec.ask_id);
  const abs = path.isAbsolute(rec.answer_path) ? rec.answer_path : path.join(WING, rec.answer_path);
  const txt = fs.existsSync(abs) ? normWS(fs.readFileSync(abs, "utf8")) : null;
  answerCache.set(rec.ask_id, txt);
  return txt;
}

function checkClaim(c, byAsk) {
  const rec = byAsk.get(c.ask_id) || null;
  const answer = answerText(rec);
  const quote = normWS(c.why);
  const extractorSuffix = /_(gemini2?|deepseek|astra)$/.exec(c.label)?.[1] || null;

  const checks = {
    run_id: {
      ok: Boolean(rec) && Boolean(answer),
      detail: !rec ? "ask id not in ledger"
        : !rec.answer_path ? "ledger record has no answer_path"
        : !answer ? `answer file missing on disk: ${rec.answer_path}`
        : `${c.ask_id} -> ${rec.answer_path}`,
    },
    extractor: {
      ok: Boolean(extractorSuffix) && Boolean(rec?.extraction?.model),
      detail: `claim-file label suffix: ${extractorSuffix || "NONE"}; ledger extraction.model: ${rec?.extraction?.model || "NONE"}`,
    },
    why_quote: {
      ok: quote.length > 0 && Boolean(answer) && answer.includes(quote),
      detail: quote.length === 0 ? "why_verbatim empty"
        : !answer ? "no answer text to verify against"
        : answer.includes(quote) ? `verbatim match, ${quote.length} chars`
        : `NOT FOUND verbatim in the source answer (${quote.length} chars)`,
    },
    citations: {
      ok: Array.isArray(c.key_evidence) && c.key_evidence.length > 0,
      detail: `${(c.key_evidence || []).length} citation string(s) as given`,
    },
  };
  return {
    claim_id: `${c.label}#${c.ci}`, ask_id: c.ask_id, cell_id: c.cell_id, phase: c.phase,
    profile: c.profile, family_id: c.family_id, name: c.name,
    checks, pass: Object.values(checks).every((x) => x.ok),
  };
}

function main() {
  const n = Number(arg("--n", 15));
  const seed = Number(arg("--seed", 20260921));
  const graph = load(GRAPH);
  if (!graph) { console.error(`FATAL: no graph data at ${GRAPH}`); process.exit(2); }

  const frame = joinedPool(graph);
  // deterministic frame order, then a seeded Fisher-Yates draw of n
  frame.sort((a, b) => (a.label + "#" + a.ci).localeCompare(b.label + "#" + b.ci));
  const rnd = mulberry32(seed);
  const idx = frame.map((_, i) => i);
  for (let i = idx.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [idx[i], idx[j]] = [idx[j], idx[i]];
  }
  const sample = idx.slice(0, Math.min(n, frame.length)).map((i) => frame[i]);

  const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
  const results = sample.map((c) => checkClaim(c, byAsk));
  const passed = results.filter((r) => r.pass).length;
  const byElement = {};
  for (const k of ["run_id", "extractor", "why_quote", "citations"]) {
    byElement[k] = results.filter((r) => r.checks[k].ok).length;
  }

  const out = {
    tool: "engine/tools/provenance_spotcheck.mjs", rule: "AGENTS.md rule 4",
    graph: path.relative(WING, GRAPH).replace(/\\/g, "/"),
    graph_built_at: graph.meta?.built_at || null,
    seed, requested: n, frame_size: frame.length, sampled: results.length,
    pass_rate: `${passed}/${results.length}`,
    pass_rate_pct: results.length ? Math.round((passed / results.length) * 1000) / 10 : null,
    by_element: byElement, defects: results.filter((r) => !r.pass), results,
  };

  if (process.argv.includes("--json")) { console.log(JSON.stringify(out, null, 1)); return; }
  console.log(`provenance spot-check — ${out.rule}`);
  console.log(`graph: ${out.graph}   frame: ${out.frame_size} claims joined into the graph`);
  console.log(`seed: ${seed}   sample: ${results.length}\n`);
  for (const r of results) {
    console.log(`${r.pass ? "PASS" : "FAIL"}  ${r.claim_id}  [${r.cell_id}]  ${r.family_id}`);
    for (const [k, v] of Object.entries(r.checks)) {
      if (!v.ok || process.argv.includes("--verbose")) console.log(`      ${v.ok ? "ok  " : "FAIL"} ${k}: ${v.detail}`);
    }
  }
  console.log(`\npass rate: ${out.pass_rate} (${out.pass_rate_pct}%)`);
  console.log("by element: " + Object.entries(byElement).map(([k, v]) => `${k} ${v}/${results.length}`).join(", "));
  if (out.defects.length) {
    console.log(`\nDEFECTS (${out.defects.length}) — reported, NOT repaired (no hand-patching of claim data):`);
    for (const d of out.defects) {
      console.log(`  ${d.claim_id}: ` + Object.entries(d.checks).filter(([, v]) => !v.ok).map(([k, v]) => `${k} — ${v.detail}`).join("; "));
    }
  }
  process.exitCode = out.defects.length ? 1 : 0;
}

main();
