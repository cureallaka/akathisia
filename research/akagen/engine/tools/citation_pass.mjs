#!/usr/bin/env node
// citation_pass.mjs — the grounded flag's evidence (handoff F5): every family's
// KEY EVIDENCE strings are checked against real PubMed records via E-utilities
// (free, no key; 400 ms shared throttle; a 429 is retried once and NEVER cached
// as absence). "literature_anchored" stops meaning "a string was present".
// Output: engine/ledger/grounded.json {strings, families} — consumed by
// build_hypotheses (grounded flag) and check.mjs.
//
//   node engine/tools/citation_pass.mjs [--limit N]
//
// Egress (AGENTS.md rule 3): queries carry author/year/journal tokens ONLY —
// the strings are citations as they appeared in OE answers, no corpus text.
// Zero OE asks; zero OpenRouter.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { ENGINE, readJSON, writeJSON, sleep } from "../lib/ledger.mjs";
import { poolMechanismClaims, canonicalize } from "../lib/families.mjs";

// (T3, 2026-09-23): pilot_citations.mjs imports the throttle/parse helpers from
// this file; main() below therefore only runs when THIS file is the entry point.
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);

const EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
// 2026-09-23 COMMON RULES #4: E-utilities at most 1 request / 2.5 s shared by
// seven agents on one IP (NCBI keyless ceiling 3/s for the whole IP). The old
// 400 ms default predates that rule; overridable upward only via env.
const MIN_INTERVAL_MS = Number(process.env.AKAGEN_EUTILS_MIN_INTERVAL_MS) || 2500;
let lastCall = 0;
export async function euThrottled(url) {
  const wait = lastCall + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();
  let res;
  try { res = await fetch(url, { headers: { "User-Agent": "akagen/1.0 (research tooling; citation existence)" } }); }
  catch (e) { throw new Error("E-utilities fetch failed: " + e.message); }
  if (res.status === 429) {
    await sleep(2000);
    lastCall = Date.now();
    res = await fetch(url, { headers: { "User-Agent": "akagen/1.0 (research tooling; citation existence)" } });
  }
  if (!res.ok) throw new Error("E-utilities HTTP " + res.status);
  return res;
}

const STOP = new Set(["a", "an", "the", "of", "in", "on", "for", "and", "or", "to", "with", "by", "from", "at", "as", "is", "are", "et", "al", "study", "trial", "review"]);
const norm = (s) => String(s || "").toLowerCase().replace(/\[\d+\]/g, " ").replace(/[^a-z0-9\s]/g, " ").split(/\s+/).filter((w) => w.length > 2 && !STOP.has(w));
const queryFrom = (s) => norm(s).slice(0, 9).join(" ");
export { norm, queryFrom, MIN_INTERVAL_MS, EUTILS };

const RUN_DIRS = (function () {
  const runs = [];
  const dir = path.join(ENGINE, "runs");
  for (const d of fs.readdirSync(dir).sort()) if (fs.existsSync(path.join(dir, d, "claims")) && !d.startsWith("_")) runs.push("engine/runs/" + d);
  return runs;
})();

async function main() {
  const limit = process.argv.includes("--limit") ? Number(process.argv[process.argv.indexOf("--limit") + 1]) : Infinity;
  // claim → family via the registry resolution (same chain as build_chains)
  const famDoc = readJSON(path.join(ENGINE, "ledger", "families.json"));
  const resolved = readJSON(path.join(ENGINE, "ledger", "families_work", "resolved.json"));
  const pooled = readJSON(path.join(ENGINE, "ledger", "families_work", "consensus.json"));
  const resolveMap = new Map();
  for (const a of resolved.assignments || []) {
    const e = pooled.clusters[a.i - 1];
    if (e && a.family) resolveMap.set(e.name.toLowerCase(), "fam_" + String(a.family).toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/-+/g, "-").replace(/^-|-$/g, "").slice(0, 72));
  }
  const famIds = new Set((famDoc.families || []).map((f) => f.id));
  const pool = poolMechanismClaims(RUN_DIRS);
  canonicalize(pool, RUN_DIRS); // attach c.canonical (stage-2.5 outputs) before family resolution
  for (const c of pool) {
    const fam = resolveMap.get(String(c.canonical || "").toLowerCase());
    c.family_id = fam && famIds.has(fam) ? fam : null;
  }
  // unique evidence strings → claims mapping (strings are shared; per-family counts distinct)
  const strings = new Map(); // norm-text -> {text, families:Set, queries...}
  for (const c of pool) for (const ev of c.key_evidence || []) {
    if (/^inference\b/i.test(ev.trim()) || !ev.trim()) continue;
    const key = norm(ev).join(" ").slice(0, 200);
    if (!key) continue;
    let rec = strings.get(key);
    if (!rec) { rec = { text: ev.slice(0, 300), families: new Set(), resolved: null, pmcount: null, pmids: [] }; strings.set(key, rec); }
    if (c.family_id) rec.families.add(c.family_id);
  }
  console.error(`[cite] ${strings.size} unique evidence strings across ${RUN_DIRS.length} run(s)`);
  let done = 0, resolvedCount = 0, failed = 0;
  for (const [key, rec] of strings) {
    if (done >= limit) break;
    const q = queryFrom(rec.text);
    if (!q) { rec.resolved = false; rec.pmcount = 0; done++; continue; }
    try {
      const res = await euThrottled(`${EUTILS}/esearch.fcgi?db=pubmed&term=${encodeURIComponent(q + " AND pubmed[filter]")}&retmode=json&retmax=3`);
      const j = await res.json();
      const ids = j?.esearchresult?.idlist || [];
      rec.pmcount = Number(j?.esearchresult?.count ?? ids.length);
      rec.pmids = ids.map(String);
      rec.query = q;
      rec.resolved = rec.pmcount > 0;
      if (rec.resolved) resolvedCount++;
    } catch (e) {
      failed++;
      rec.resolved = null; // null = NOT CHECKED (429/network) — never cached as absence
      rec.error = String(e.message).slice(0, 120);
    }
    done++;
    if (done % 50 === 0) console.error(`[cite] ${done}/${Math.min(limit, strings.size)} — resolved ${resolvedCount}, failed ${failed}`);
  }
  // family rollup
  const families = {};
  for (const f of famDoc.families || []) families[f.id] = { n_strings: 0, resolved: 0, unresolved: 0, unchecked: 0, resolved_any: false };
  for (const rec of strings.values()) {
    for (const fid of rec.families) {
      const e = families[fid];
      if (!e) continue;
      e.n_strings++;
      if (rec.resolved === true) { e.resolved++; e.resolved_any = true; }
      else if (rec.resolved === false) e.unresolved++;
      else e.unchecked++;
    }
  }
  const doc = {
    version: "grounded/1.0",
    lane: "HYPOTHESIS WING — citation EXISTENCE only (does a PubMed record match these author/year/journal tokens?). Existence is not support and not evidence; agreement is model consistency (AGENTS.md rules 4, 5).",
    generated_at_utc: new Date().toISOString(), source_runs: RUN_DIRS,
    eutils: { throttle_ms: MIN_INTERVAL_MS, note: "429 retried once, never cached as absence; null resolution = unchecked" },
    summary: { strings: strings.size, checked: done, resolved: resolvedCount, failed },
    strings: Object.fromEntries([...strings.entries()].map(([k, v]) => [k, { ...v, families: [...v.families] }])),
    families,
  };
  writeJSON(path.join(ENGINE, "ledger", "grounded.json"), doc);
  console.log(JSON.stringify(doc.summary, null, 1));
  const anyGrounded = Object.values(families).filter((f) => f.resolved_any).length;
  console.log(`families with ≥1 resolving string: ${anyGrounded}/${Object.keys(families).length}`);
}
if (IS_MAIN) main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
