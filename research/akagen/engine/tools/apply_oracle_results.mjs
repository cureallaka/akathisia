#!/usr/bin/env node
// apply_oracle_results.mjs — handoff 2026-09-25 T4: the consumer side of the
// corpus oracle. cureallaka evaluates akagen's registered queries next round and
// emits `corpus-result/v1` lines (brief Appendix A.3); this lands them in
// akagen's ledger by script, never by hand.
//
// Rules (mechanical):
//   mapping      query_id Q-akagen-P-NNNNN → PRED-akagen-NNNNN (cureallaka
//                numbers registered predictions that way); the prediction must
//                exist in runs/PREDICTIONS-2026-09-25/predictions.jsonl and carry
//                a corpus_query, else the line is SKIPPED with a reason
//   accepted     schema "corpus-result/v1", lane "HYPOTHESIS", a known verdict
//                and power_lane; anything else is SKIPPED, never guessed
//   ledger       engine/ledger/corpus_tests.json: per family (the prediction's
//                `about` ids) verdict counts and result ids
//                (<query_id>@<evaluated_at_commit>); one results file is the
//                whole set — a re-run replaces the ledger, it does not append
//   discriminated  flags.discriminated = true on a hypothesis only when ≥ 1 of
//                its predictions has verdict SUPPORTED or CONTRADICTED, at either
//                power_lane. The flag is only ever raised here, never lowered,
//                and the families map is also written as
//                corpus_tests.json#discriminated so build_hypotheses.mjs keeps
//                the flag on a rebuild
//   status       NEVER changed. The firewall: corpus results inform; a
//                cross-family panel decides (maintainer ruling 2026-09-25 #2)
// A SUPPORTED verdict is a model-consistency hypothesis meeting a counts-only
// corpus question in the HYPOTHESIS lane — never evidence, never a ranking,
// never treatment guidance (AGENTS.md 1, 5).
//
//   node engine/tools/apply_oracle_results.mjs <results.jsonl>           # dry run: print the plan, write nothing
//   node engine/tools/apply_oracle_results.mjs <results.jsonl> --apply   # write corpus_tests.json + flags
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { stable } from "./operationalize_tests.mjs";
import { saveHypotheses } from "../lib/hypotheses.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..", "..");
const PREDICTIONS = "runs/PREDICTIONS-2026-09-25/predictions.jsonl";
const CORPUS_TESTS = path.join(WING, "engine", "ledger", "corpus_tests.json");
const HYPOTHESES = path.join(WING, "engine", "ledger", "hypotheses.json");
export const VERDICTS = ["INSUFFICIENT", "NOT_EVALUABLE", "DESCRIPTIVE", "SUPPORTED", "CONTRADICTED", "CONSISTENT", "INCONCLUSIVE"];
export const DISCRIMINATING = ["SUPPORTED", "CONTRADICTED"];
export const POWER_LANES = ["POWERED_BOUNDED", "UNDERPOWERED"];

export const predictionIdOf = (qid) => {
  const m = /^Q-akagen-P-(\d{5})$/.exec(qid || "");
  return m ? "PRED-akagen-" + m[1] : null;
};

// results: parsed lines ([{line, obj|null}]); predictions: prediction/v1 records;
// hypotheses: hypotheses.json doc. Pure: returns the plan, mutates nothing.
export function plan(results, predictions, hypotheses) {
  const byId = new Map(predictions.map((p) => [p.id, p]));
  const skipped = [], applied = [];
  for (const { line, obj } of results) {
    const qid = obj?.query_id ?? null;
    const skip = (reason) => skipped.push({ line, query_id: qid, reason });
    if (!obj) { skip("not JSON"); continue; }
    if (obj.schema !== "corpus-result/v1") { skip("schema is not corpus-result/v1"); continue; }
    if (obj.lane !== "HYPOTHESIS") { skip("lane is not HYPOTHESIS"); continue; }
    if (!VERDICTS.includes(obj.verdict)) { skip(`unknown verdict ${obj.verdict}`); continue; }
    if (!POWER_LANES.includes(obj.power_lane)) { skip(`unknown power_lane ${obj.power_lane}`); continue; }
    const pid = predictionIdOf(qid);
    if (!pid) { skip("query_id is not Q-akagen-P-NNNNN"); continue; }
    const pred = byId.get(pid);
    if (!pred) { skip(`${pid} not registered`); continue; }
    if (!pred.corpus_query) { skip(`${pid} registered without a corpus_query`); continue; }
    applied.push({ result_id: `${qid}@${obj.evaluated_at_commit ?? "unknown"}`, query_id: qid, prediction_id: pid,
      verdict: obj.verdict, power_lane: obj.power_lane, families: [...pred.about] });
  }
  const families = {};
  for (const a of applied) for (const f of a.families) {
    families[f] ??= { by_verdict: {}, results: [] };
    families[f].by_verdict[a.verdict] = (families[f].by_verdict[a.verdict] || 0) + 1;
    families[f].results.push({ result_id: a.result_id, prediction_id: a.prediction_id, verdict: a.verdict, power_lane: a.power_lane });
  }
  const discriminated = {};
  for (const [f, v] of Object.entries(families)) {
    const ids = v.results.filter((r) => DISCRIMINATING.includes(r.verdict)).map((r) => r.result_id);
    if (ids.length) discriminated[f] = [...new Set(ids)].sort();
  }
  const hypIds = new Set((hypotheses?.hypotheses || []).map((h) => h.id));
  const flagChanges = Object.keys(discriminated).sort().filter((f) => hypIds.has(f))
    .filter((f) => !hypotheses.hypotheses.find((h) => h.id === f).flags?.discriminated);
  const unknownFamilies = Object.keys(families).filter((f) => !hypIds.has(f)).sort();
  const count = (xs, k) => xs.reduce((m, x) => ((m[x[k]] = (m[x[k]] || 0) + 1), m), {});
  return {
    counts: { result_lines: results.length, applied: applied.length, skipped: skipped.length,
      by_verdict: count(applied, "verdict"), by_power_lane: count(applied, "power_lane"),
      families_with_results: Object.keys(families).length, families_discriminated: Object.keys(discriminated).length },
    families, discriminated: { families: discriminated }, flagChanges, unknownFamilies, skipped,
  };
}

// Apply a plan to a hypotheses doc: raise flags only, recount the summary flag.
export function applyFlags(hypotheses, flagChanges) {
  const set = new Set(flagChanges);
  for (const h of hypotheses.hypotheses) if (set.has(h.id)) h.flags.discriminated = true;
  if (hypotheses.summary?.flags) hypotheses.summary.flags.discriminated = hypotheses.hypotheses.filter((h) => h.flags?.discriminated).length;
  return hypotheses;
}

export function ledgerDoc(p, resultsRel, resultsSha) {
  return JSON.parse(stable({
    lane: "HYPOTHESIS WING — corpus-oracle verdicts on akagen's registered predictions, per family. Counts-only answers in the HYPOTHESIS lane; not evidence, not a ranking, never treatment guidance (AGENTS.md 1, 5). Statuses are never changed by this file.",
    generated_by: "node engine/tools/apply_oracle_results.mjs <results.jsonl> --apply",
    inputs: { results: resultsRel, results_sha256: resultsSha, predictions: PREDICTIONS },
    rules: { mapping: "Q-akagen-P-NNNNN -> PRED-akagen-NNNNN", discriminated: "≥1 prediction with verdict SUPPORTED or CONTRADICTED, either power_lane", status: "never changed" },
    counts: p.counts, discriminated: p.discriminated, families: p.families, skipped: p.skipped,
  }));
}

function main() {
  const file = process.argv[2];
  if (!file || file.startsWith("--")) { console.error("usage: apply_oracle_results.mjs <results.jsonl> [--apply]"); process.exit(2); }
  const raw = fs.readFileSync(path.resolve(file));
  const results = raw.toString("utf8").split("\n").map((l, i) => ({ line: i + 1, l })).filter((x) => x.l.trim())
    .map(({ line, l }) => { try { return { line, obj: JSON.parse(l) }; } catch { return { line, obj: null }; } });
  const predictions = fs.readFileSync(path.join(WING, PREDICTIONS), "utf8").trim().split("\n").map((l) => JSON.parse(l));
  const hypotheses = JSON.parse(fs.readFileSync(HYPOTHESES, "utf8"));
  const p = plan(results, predictions, hypotheses);
  console.log(JSON.stringify(p.counts));
  console.log("flags.discriminated false→true:", p.flagChanges.length ? p.flagChanges.join(", ") : "none");
  if (p.unknownFamilies.length) console.log("families not in hypotheses.json (ledgered, no flag):", p.unknownFamilies.join(", "));
  for (const s of p.skipped.slice(0, 20)) console.log(`skip line ${s.line} (${s.query_id ?? "-"}): ${s.reason}`);
  if (!process.argv.includes("--apply")) {
    console.log("DRY RUN — would write engine/ledger/corpus_tests.json" + (p.flagChanges.length ? " and flags in engine/ledger/hypotheses.json" : "") + "; nothing written. Statuses are never changed.");
    return;
  }
  const rel = path.relative(WING, path.resolve(file)).split(path.sep).join("/");
  const sha = crypto.createHash("sha256").update(raw).digest("hex");
  fs.writeFileSync(CORPUS_TESTS, JSON.stringify(ledgerDoc(p, rel, sha), null, 1) + "\n");
  if (p.flagChanges.length) saveHypotheses(applyFlags(hypotheses, p.flagChanges));
  console.log("wrote engine/ledger/corpus_tests.json" + (p.flagChanges.length ? " and engine/ledger/hypotheses.json (flags only)" : ""));
}
const IS_MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (IS_MAIN) main();
