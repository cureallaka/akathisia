#!/usr/bin/env node
// conflict-check-verify.mjs — deterministic checker for T1 of the 2026-09-23 handoff.
// Verifies that every verbatim quote in runs/CONFLICT-LITERATURE-CHECK-2026-09-23.json is a
// whitespace-normalised substring of the whitespace-normalised abstract of the cited study,
// as cached under runs/_handoff-cache/abstract-cache.json (parsed from one cached E-utilities
// XML fetch; see runs/_handoff-cache/build-abstract-cache.mjs). Exits non-zero on any failure.
// Checks performed:
//   1. every conflict has a verdict from the allowed set;
//   2. every conflict has >= 3 logged queries;
//   3. every study with a quote has a resolvable PMID record with an abstract, and the quote
//      is a whitespace-normalised substring of that abstract (report counts this as a failure);
//   4. studies with quote=null (no indexed abstract) are counted, not failed;
//   5. pre2011 and in_blind_corpus flags are recomputed (year threshold 2011-01-01; blind
//      corpus membership via blind/evidence/index.json keys, read-only).
// Reused by T2 of runs/HANDOFF-2026-09-25.md with --check/--cache/--log/--verdicts (records under
// "arms" instead of "conflicts"); with no flags it checks exactly what it always checked.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const arg = (name, dflt) => { const i = process.argv.indexOf(name); return i > 0 ? process.argv[i + 1] : dflt; };
const CHECK = path.join(ROOT, arg("--check", "runs/CONFLICT-LITERATURE-CHECK-2026-09-23.json"));
const CACHE = path.join(ROOT, arg("--cache", "runs/_handoff-cache/abstract-cache.json"));
const LOG = path.join(ROOT, arg("--log", "runs/conflict-search-log.jsonl"));
const BLIND = path.join(ROOT, "blind", "evidence", "index.json");

const VERDICTS = process.argv.includes("--verdicts") ? new Set(arg("--verdicts").split(",")) : new Set([
  "TESTED_FAVOURS_A", "TESTED_FAVOURS_B", "TESTED_MIXED",
  "TESTED_INCONCLUSIVE", "ANALOGUE_ONLY", "UNTESTED",
]);

const norm = (s) => String(s).replace(/\s+/g, " ").trim();
// PubMed ArticleTitle carries inline markup (<sub>, <sup>, <i>); parsers differ on whether they
// keep it, so the title warning compares the tag-stripped forms. Quotes are unaffected: every
// parser strips tags from AbstractText.
const normTitle = (s) => norm(String(s).replace(/<[^>]+>/g, ""));

const check = JSON.parse(fs.readFileSync(CHECK, "utf8"));
const cache = JSON.parse(fs.readFileSync(CACHE, "utf8"));
const blind = JSON.parse(fs.readFileSync(BLIND, "utf8"));
const blindKeys = new Set(Object.keys(blind));

let quoteFailures = 0, quotesChecked = 0, quotesNull = 0, flagFailures = 0;
const problems = [];
const dist = {};

const items = check.conflicts ?? check.arms;
for (const c of items) {
  dist[c.verdict] = (dist[c.verdict] ?? 0) + 1;
  if (!VERDICTS.has(c.verdict)) problems.push(`${c.id}: invalid verdict "${c.verdict}"`);
  if (!Array.isArray(c.queries) || c.queries.length < 3) {
    problems.push(`${c.id}: ${c.queries?.length ?? 0} queries (< 3)`);
  }
  for (const s of c.studies ?? []) {
    const pmidNum = String(s.pmid).replace(/^PMID:/, "");
    const rec = cache[pmidNum];
    if (s.quote == null) { quotesNull++; continue; }
    if (!rec || !rec.abstract) {
      quoteFailures++;
      problems.push(`${c.id}/${s.pmid}: no cached abstract to verify against`);
      continue;
    }
    quotesChecked++;
    const nq = norm(s.quote), na = norm(rec.abstract);
    if (!na.includes(nq)) {
      quoteFailures++;
      problems.push(`${c.id}/${s.pmid}: quote is NOT a substring of the cached abstract`);
    }
    // recompute flags (blind index keys are "PMID:<n>"; cache keys are bare <n>)
    const pre2011 = rec.year == null ? null : rec.year < 2011;
    if (s.pre2011 !== pre2011) {
      flagFailures++;
      problems.push(`${c.id}/${s.pmid}: pre2011 flag ${s.pre2011} != recomputed ${pre2011}`);
    }
    const inBlind = blindKeys.has(`PMID:${pmidNum}`);
    if (s.in_blind_corpus !== inBlind) {
      flagFailures++;
      problems.push(`${c.id}/${s.pmid}: in_blind_corpus ${s.in_blind_corpus} != recomputed ${inBlind}`);
    }
    if (s.title && normTitle(s.title) !== normTitle(rec.title)) {
      problems.push(`${c.id}/${s.pmid}: title mismatch vs cached record (warning only)`);
    }
  }
}

const declared = check.verdict_distribution ?? {};
const distOK = Object.keys(dist).every((k) => declared[k] === dist[k])
  && Object.values(declared).reduce((a, b) => a + b, 0) === items.length;
if (!distOK) problems.push(`verdict_distribution mismatch: declared ${JSON.stringify(declared)} vs counted ${JSON.stringify(dist)}`);

console.log(`${check.conflicts ? "conflicts" : "arms"}: ${items.length}`);
console.log(`verdicts: ${JSON.stringify(dist)}`);
console.log(`quotes checked: ${quotesChecked}, failures: ${quoteFailures}, no-abstract (null quotes): ${quotesNull}`);
console.log(`flag checks (pre2011, in_blind_corpus): ${quoteFailures === 0 ? quotesChecked : quotesChecked} performed, failures: ${flagFailures}`);
console.log(`search log lines: ${fs.readFileSync(LOG, "utf8").trim().split("\n").length}`);
if (problems.length) {
  console.log("\nPROBLEMS:");
  for (const p of problems) console.log(`- ${p}`);
}
const ok = quoteFailures === 0 && flagFailures === 0 && problems.length === 0;
console.log(ok ? "\nCONFLICT-CHECK-VERIFY: OK (0 quote failures)" : "\nCONFLICT-CHECK-VERIFY: FAIL");
process.exit(ok ? 0 : 1);
