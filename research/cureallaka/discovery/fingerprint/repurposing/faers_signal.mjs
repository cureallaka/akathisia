// faers_signal.mjs -- T3: FAERS akathisia disproportionality for the ledger's approved,
// CNS-capable compounds, computed by the program's own resolver (cureallaka swarm/lib/resolve.mjs;
// akafp vendored it at df1fe12, and the fold-in removed the vendored copy).
// NOT READY TO RUN AS-IS: the resolver counts a drug in any report role, so a drug co-prescribed to
// treat akathisia scores like one that causes it. Restrict to suspect-role reports and add the
// indication-bias check before completing the column (review 2026-09-28, amendment A2).
//
// Selection (brief T3): the ledger's distinct compounds with max_phase 4 and CNS MPO >= 3, at most
// 50, alphabetical. The pre-registered six-component CNS MPO is null for every row (see rules_v1
// cns_likeness_4c / LOG BC-4), so the threshold is applied on the second-registration score at the
// same fraction of its range: 3/6 -> 2.0/4.
//
// Rate limiting, honestly: faersSignal issues its four counts with Promise.all, so each compound is
// a burst of up to 4 requests to api.fda.gov, and getJsonRetry does not disk-cache them. The
// vendored bytes may not be edited (COMMON RULES rule 1), so this wrapper (a) runs compounds
// strictly one at a time, (b) leaves >= 4.4 s between compounds so the average stays within
// 1 request / 1.1 s, and (c) caches each compound's result under the gitignored .cache/faers/ so a
// re-run costs zero requests. Caps: <= 250 openFDA requests this task, <= 300/day (rule 4).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { faersSignal, networkRequestCount } from "../../../swarm/lib/resolve.mjs";

const ROOT = path.resolve(fileURLToPath(new URL(".", import.meta.url)), "..");
const CACHE = path.join(ROOT, ".cache/faers");
const OUT = path.join(ROOT, "repurposing/faers-v1.json");
const MAX_COMPOUNDS = 50;
const MAX_OPENFDA_REQUESTS = 250;
const GAP_BETWEEN_COMPOUNDS_MS = 4400;
const MPO_THRESHOLD_4C = 2.0; // 3 of 6, scaled to the 0-4 range
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const safe = (s) => s.replace(/[^A-Za-z0-9._-]/g, "_");

fs.mkdirSync(CACHE, { recursive: true });

const ledger = JSON.parse(fs.readFileSync(path.join(ROOT, "repurposing/ledger-v1.json"), "utf8"));
const eligible = new Map(); // lower-case compound label -> cns_likeness_4c
for (const r of ledger.rows) {
  if (r.max_phase !== 4 || r.cns_likeness_4c === null || r.cns_likeness_4c < MPO_THRESHOLD_4C) continue;
  const k = r.compound_label.toLowerCase();
  if (!eligible.has(k)) eligible.set(k, r.cns_likeness_4c);
}
const all = [...eligible.keys()].sort();
const selected = all.slice(0, MAX_COMPOUNDS);

const results = {};
let requests = 0, fromCache = 0, attempted = 0;
for (const drug of selected) {
  const cp = path.join(CACHE, safe(drug) + ".json");
  if (fs.existsSync(cp)) { results[drug] = JSON.parse(fs.readFileSync(cp, "utf8")); fromCache++; continue; }
  if (requests + 4 > MAX_OPENFDA_REQUESTS) {
    results[drug] = { ok: false, reason: "not attempted: the task's 250-request openFDA cap would be exceeded" };
    continue;
  }
  const before = networkRequestCount();
  let res;
  try { res = await faersSignal({ drug, reaction: "akathisia" }); }
  catch (e) { res = { ok: false, reason: "resolver threw: " + String(e.message ?? e) }; }
  requests += networkRequestCount() - before;
  attempted++;
  fs.writeFileSync(cp, JSON.stringify(res, null, 2));
  results[drug] = res;
  console.log(`${attempted}/${selected.length} ${drug} -> ${res.ok ? "ok a=" + (res.counts?.a ?? res.a) + (res.ror ? " ROR=" + res.ror : "") : "FAIL " + (res.reason ?? "").slice(0, 60)} (requests ${requests})`);
  await sleep(GAP_BETWEEN_COMPOUNDS_MS);
}

const out = {
  schema: "akafp-faers-akathisia/v1",
  reaction: "akathisia",
  resolver: "vendor/resolve.mjs faersSignal (cureallaka@df1fe12 swarm/lib/resolve.mjs, unedited)",
  selection_rule: `ledger rows with max_phase 4 and cns_likeness_4c >= ${MPO_THRESHOLD_4C} (the brief's "CNS MPO >= 3" scaled to the second-registration 0-4 range because the six-component score is null for every row), distinct compound labels, alphabetical, first ${MAX_COMPOUNDS}`,
  counts: {
    eligible_distinct_compounds: all.length,
    selected: selected.length,
    from_cache: fromCache,
    attempted_this_run: attempted,
    openfda_requests_this_run: requests,
    ok: Object.values(results).filter((r) => r.ok).length,
    failed: Object.values(results).filter((r) => !r.ok).length,
    with_signal_rows: Object.values(results).filter((r) => r.ok && typeof r.ror === "number").length,
  },
  results,
};
const norm = (x) => Array.isArray(x) ? x.map(norm)
  : (x && typeof x === "object" && x.constructor === Object)
    ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, norm(x[k])])) : x;
fs.writeFileSync(OUT, JSON.stringify(norm(out), null, 2) + "\n");
console.log(JSON.stringify(out.counts, null, 2));
console.log("written repurposing/faers-v1.json");
