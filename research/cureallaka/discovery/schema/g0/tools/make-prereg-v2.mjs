// make-prereg-v2.mjs -- writes G0/v2/preregistration-v2.json: the sha256 of every v2 input and
// tool, the item lists, seats, seeds, thresholds, caps and rules. Committed alone, before the
// first v2 panel call. No timestamps (byte-stable).
//
// usage: node make-prereg-v2.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, PILOT, SEATS, SEAT_MAXTOK, sha256, sortedJSON, readJSONL } from "./lib.mjs";
import { V2, WORK_V2, REGISTRATION_V2, CAPS_V2, SHUFFLE_SEEDS_V2, THRESHOLDS_V2, REPEAT_LEAD_FRACTION, CLAIM_TYPES, PERTURBATIONS } from "./v2lib.mjs";

const h = (f) => sha256(fs.readFileSync(f));
const rel = (f) => path.relative(G0, f).replace(/\\/g, "/");
const inputs = [
  path.join(V2, "panel-judge-v2.txt"), path.join(V2, "panel-arbiter-v2.txt"), path.join(V2, "aliases-v1.json"),
  path.join(V2, "calibration-hard-v1.jsonl"), path.join(V2, "runs", "nodes.jsonl"),
  path.join(PILOT, "calibration-v1.jsonl"), path.join(PILOT, "seeds-v1.jsonl"),
];
const tools = ["v2lib.mjs", "resolve-nodes-v2.mjs", "make-hard-calibration.mjs", "build-items-v2.mjs", "panel-v2.mjs",
  "stage-g0-v2.mjs", "metrics-v2.mjs", "selftest-v2.mjs", "make-prereg-v2.mjs", "lib.mjs", "quote-check.mjs", "resolve-nodes.mjs", "parse-records.mjs"]
  .map((t) => path.join(G0, "tools", t));
const first = readJSONL(path.join(WORK_V2, "panel", "items-first.jsonl"));
const rep = readJSONL(path.join(WORK_V2, "panel", "items-repeat.jsonl"));
const setCounts = (xs) => xs.reduce((m, x) => { m[x.set] = (m[x.set] ?? 0) + 1; return m; }, {});

const reg = {
  schema: "schema-g0-registration/v2",
  registration: REGISTRATION_V2,
  purpose: "G0 fix pass after the 2026-10-04 delegated review (g0/REVIEW-2026-10-04.md fixes 1-5). v1 artifacts are unchanged.",
  inputs_sha256: Object.fromEntries(inputs.map((f) => [rel(f), h(f)])),
  tools_sha256: Object.fromEntries(tools.map((f) => [rel(f), h(f)])),
  items: {
    first_pass: { count: first.length, by_set: setCounts(first), ids_sha256: sha256(first.map((i) => i.item_id).sort().join("\n")), content_sha256: h(path.join(WORK_V2, "panel", "items-first.jsonl")) },
    repeat_pass: { count: rep.length, by_set: setCounts(rep), ids_sha256: sha256(rep.map((i) => i.item_id).sort().join("\n")), lead_fraction: REPEAT_LEAD_FRACTION },
  },
  seats: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, { tier: s.tier, model: s.model, vendor: s.vendor, priceIn: s.priceIn, priceOut: s.priceOut, maxTokens: SEAT_MAXTOK[k] }])),
  temperature: 0,
  shuffle_seeds: SHUFFLE_SEEDS_V2,
  concurrency: 4,
  caps: { v2_spend_usd: CAPS_V2.spendUsd, note: "v2 has its own ledger; G0 total (v1 5.5325 + v2) stays inside box A2's $40" },
  labels: { claim_type: CLAIM_TYPES, perturbation: PERTURBATIONS },
  rules: {
    judging: "panel-judge-v2.txt / panel-arbiter-v2.txt: v1's rules plus explicit over-reading rules (NOT_SUPPORTED for scope, species, design, causality, significance, subgroup or magnitude overreach; PARTIAL for a proposal stated as established) and the claim_type and perturbation labels",
    combination: "v1 unchanged (lib.mjs combine): both SUPPORTED -> CLEARED; arbiter on splits; the arbiter cannot clear a load-bearing item (tier cap T1/T2, or either judge labels OTHER_CONDITION)",
    labels: "the judges' value when they agree, else the arbiter's if called, else DISAGREE",
    claim_type: "FINDING only if every seat that labelled the item said FINDING; else BACKGROUND if any said BACKGROUND; else PROPOSAL",
    staging: "tools/stage-g0-v2.mjs header rules S1-S8 (sha-pinned above): FAILS_TO_TREAT re-expressed as TREATS; one edge per (PMID, from, relation, to, polarity); BACKGROUND excluded; staged only if stageable leads outnumber non-cleared leads; PROPOSAL edges SPECULATIVE with no tier cap",
    resolution: "tools/resolve-nodes-v2.mjs header (sha-pinned): reviewed aliases, name variants, ChEMBL synonym fix with parent collapse, OLS4 own-ontology filter with label priority, UniProt -> existing graph receptor, bare connection parts; never picks among several candidates",
  },
  thresholds: THRESHOLDS_V2,
  verdict_rule: "PASS only if M1-M7, M9, M10 and M11 pass; M8, M12 and the staging summary are reported only",
  promotion: "none: box B1 stays unticked; v2 stages under g0/v2/staged/ and stops",
};
fs.writeFileSync(path.join(V2, "preregistration-v2.json"), sortedJSON(reg));
console.log(JSON.stringify({ written: "g0/v2/preregistration-v2.json", first_pass: reg.items.first_pass.count, repeat_pass: reg.items.repeat_pass.count, inputs: inputs.length, tools: tools.length }));
