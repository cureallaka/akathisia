// make-prereg.mjs -- G0 v3 registration (discovery/schema/HANDOFF-2026-10-04.md T2 s1), written before any
// panel call. Writes V3/preregistration-v3.json: schema "schema-g0-registration/v3", the sha256 (of the
// LF-normalised bytes) of both prompts, the calibration file and every V3/tools/ file, the input hashes,
// the F5 seats, temperature 0, the P4 seeds, P5-P7 by reference to the brief's T0 commit, the $25 cap,
// and the implementation choices the brief leaves open. No timestamps. --check: exit 1 if stale.
import fs from "node:fs";
import path from "node:path";
import { ROOT, SEATS, SEAT_MAXTOK, sha256, sortedJSON, readJSONL } from "./lib.mjs";
import {
  V3, WORK_V3, STAGED_V2, ABSTRACTS_V2, JUDGE_PROMPT, ARBITER_PROMPT, CALIBRATION, CALIBRATION_SHA256,
  CAPS_V3, SHUFFLE_SEEDS_V3, REGISTRATION_V3, UNSCORED, THRESHOLDS_TF,
} from "./v2lib.mjs";
import { SEED as CAL_SEED } from "./make-tf-calibration.mjs";
import { BRIEF_COMMIT, BRIEF_PATH } from "./make-prompts.mjs";

export const OUT = path.join(V3, "preregistration-v3.json");
const rel = (f) => path.relative(ROOT, f).replace(/\\/g, "/");
const lfSha = (f) => sha256(fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n"));
const fileEntry = (f) => ({ path: rel(f), sha256: lfSha(f) });

export function buildPrereg() {
  const toolsDir = path.join(V3, "tools");
  const tools = Object.fromEntries(fs.readdirSync(toolsDir).filter((f) => f.endsWith(".mjs")).sort().map((f) => [f, lfSha(path.join(toolsDir, f))]));
  const cal = readJSONL(CALIBRATION);
  const count = (pred) => cal.filter(pred).length;
  return {
    schema: "schema-g0-registration/v3",
    registration: REGISTRATION_V3,
    brief: { path: BRIEF_PATH, commit: BRIEF_COMMIT, note: "the brief as committed at T0 s2; the rules below are by reference to it" },
    rules_by_reference: {
      P1: "§6 P1 edge rendering (clinical_form DISAGREE shown as UNCLASSIFIABLE, amendment 2)",
      P2: "§6 P2 items (one per staged edge plus the 24 NEG edges; TF_NO_ABSTRACT without a model call)",
      P3: "§6 P3 calibration set (POS 24, NEG 24, KNOWN 7; reuse of the mechmap file; two items not scored)",
      P4: "§6 P4 panel procedure",
      P5: "§6 P5 combination rule",
      P6: "§6 P6 metrics and verdict",
      P7: "§6 P7 promotable edges (deferred with T4 by maintainer decision D5; not used in this run)",
    },
    prompts: { judge: fileEntry(JUDGE_PROMPT), arbiter: fileEntry(ARBITER_PROMPT), source: `Appendix A and Appendix A + B of ${BRIEF_PATH} at ${BRIEF_COMMIT}, extracted by tools/make-prompts.mjs` },
    calibration: { ...fileEntry(CALIBRATION), expected_sha256: CALIBRATION_SHA256, seed: CAL_SEED,
      counts: { POS: count((r) => r.set === "POS"), NEG: count((r) => r.set === "NEG"), KNOWN: count((r) => r.set === "KNOWN") },
      neg_by_type: Object.fromEntries(["DIR", "ENT", "REL", "POL"].map((t) => [t, count((r) => r.type === t)])),
      unscored: UNSCORED, unscored_source: "discovery/mechmap/runs/P0/seatcal/audit-v1.jsonl (amendment 2)" },
    tools: { dir: rel(toolsDir), sha256: tools },
    inputs: {
      staged_edges: fileEntry(path.join(STAGED_V2, "edges.jsonl")),
      staged_nodes: fileEntry(path.join(STAGED_V2, "nodes.jsonl")),
      review_sample: fileEntry(path.join(ROOT, "discovery", "schema", "g0", "review", "sample-v1.jsonl")),
      abstracts_f7_gitignored: fileEntry(ABSTRACTS_V2),
      items_first_gitignored: fileEntry(path.join(WORK_V3, "panel", "items-first.jsonl")),
      items_repeat_gitignored: fileEntry(path.join(WORK_V3, "panel", "items-repeat.jsonl")),
    },
    seats: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, { tier: s.tier, model: s.model, vendor: s.vendor, price_in_per_mtok: s.priceIn, price_out_per_mtok: s.priceOut, max_tokens: SEAT_MAXTOK[k] }])),
    temperature: { sent: 0, note: "openai/gpt-6-astra (arbiter) does not accept temperature and ignores it: sent, not honoured (P4)" },
    no_fable: "owner ruling 2026-10-02: no model call uses Fable; J2 is anthropic/claude-opus-5.5",
    seeds: { first_pass_shuffle: SHUFFLE_SEEDS_V3.first, repeat_pass_shuffle: SHUFFLE_SEEDS_V3.repeat, calibration: CAL_SEED },
    passes: {
      first: "J1 and J2 on all 208 items (184 staged + 24 NEG); the arbiter on every item the judges did not both answer FAITHFUL or both NOT_FAITHFUL",
      repeat: "J1 and J2 again, fresh calls, on the 48 POS and NEG items; no arbiter, no final state",
    },
    cap_usd: CAPS_V3.spendUsd,
    spend_measure: "the v3 panel ledger (V3/runs/panel/ledger.json) at the F5 prices",
    decision_rule: {
      verdict: "PASS only if TF1, TF2, TF4 (J1) and TF6 pass; otherwise FAIL naming each failing metric",
      thresholds: { TF1_min: THRESHOLDS_TF.TF1, TF2_min: THRESHOLDS_TF.TF2, TF3_named_below_fraction: "2/3", TF4_kappa_j1_min: THRESHOLDS_TF.TF4_kappa_j1, TF6_max_usd: THRESHOLDS_TF.TF6_spend_usd },
      scored: "TF1-TF3 leave out the two unscored items (23 POS, 23 NEG; TF3 DIR 6, ENT 5, REL 6, POL 6)",
      sensitivity: "TF1 and TF2 over all 48 items are reported beside them and never decide the verdict",
      reported_only: ["TF3", "TF4 J2", "TF5", "TF7", "TF8"],
      expected_direction: "POS items TF_CLEARED; NEG items not TF_CLEARED",
    },
    implementation_choices: [
      "quote rule: a missing or empty quote is valid; a non-string quote is invalid; matching is case-sensitive after collapsing whitespace, against the title and against the abstract separately; an invalid quote makes that seat CANNOT_DETERMINE with problem null",
      "a verdict outside FAITHFUL/NOT_FAITHFUL/CANNOT_DETERMINE is a parse failure; a problem code outside the Appendix A list is kept as null",
      "finish_reason content_filter is an abstention (CANNOT_DETERMINE, filtered: true) whatever the content; never retried",
      "an empty reply (no content, no usage) is a transport failure: one retry, then CANNOT_DETERMINE (transport_failed)",
      "a parse failure: one retry, then CANNOT_DETERMINE (unparseable)",
      "a chat() exception (including a 10-minute call timeout): one retry after 15 s; a second exception stops the run with the item unjudged (no verdict row), and a resumed run judges it afresh; swarm/router.mjs's own 429/5xx retries sit below this rule",
      "seat check: the router tier must report the seat's model, and OpenRouter's served model, when given, must be that slug or a dated or variant form of it; otherwise the run stops",
      "arbiter prompt: JUDGE 1 is J1's sanitized {verdict, problem, quote} as JSON (quote blank when invalid); JUDGE 2 is the same for J2, or ABSTAINED when J2 was filtered",
      "four items in flight; before each call a worst-case cost (maxTokens x price out + 8,000 x price in) is reserved against the $25 cap, and the cap stops the run",
      "TF4: annotation/qa_panel/kappa.py over the seat verdicts, CANNOT_DETERMINE (including abstentions) counted as a category; an undefined kappa fails J1's gate",
      "TF8 persistence: labels.clinical_form or oe_form PERSISTENT_POST_WITHDRAWAL, or oe_stage PERSISTENCE (each criterion also reported); wing 7: wings contains 7",
      "tf_problem is null for every state except TF_REJECTED",
      "one panel at a time: work/g0/v3/panel.pid; before each pass the driver waits while discovery/mechmap/work/panel-p2.pid names a live process, holding no pid file of its own while it waits (amendment 1)",
    ],
    amendments: [{
      id: 1,
      first_registered_commit: "3f4c7c8",
      before_any_panel_call: true,
      change: "tools/panel-tf.mjs: the driver writes work/g0/v3/panel.pid only when it takes its turn (Mechanism Map panel not alive, re-checked after writing) and removes it while it waits; before, it wrote the file at start-up and then waited",
      reason: "the Mechanism Map P1/P2 brief waits on work/g0/v3/panel.pid before each of its passes; two drivers that each hold a pid file while waiting on the other's would deadlock",
      unchanged: "prompts, calibration, items, seats, seeds, cap, P4-P6 rules and every other tool",
    }],
  };
}

function main() {
  const out = sortedJSON(buildPrereg());
  if (process.argv.includes("--check")) {
    const ok = fs.existsSync(OUT) && fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") === out;
    console.log(ok ? "check OK" : "check FAILED: preregistration-v3.json differs from a fresh build");
    process.exit(ok ? 0 : 1);
  }
  fs.writeFileSync(OUT, out);
  console.log(JSON.stringify({ wrote: rel(OUT), sha256: sha256(out), tools: Object.keys(buildPrereg().tools.sha256).length }));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("make-prereg.mjs")) main();
