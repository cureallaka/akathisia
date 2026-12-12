// make-prereg.mjs -- T2 s3 of discovery/schema/HANDOFF-2026-10-03.md. Generates
// G0/preregistration-g0-v1.json (schema "schema-wing-pilot-registration/v1"): sha256 of the eight
// G0 templates, the pilot's prompts + calibration + seeds files (read-only inputs from
// discovery/schema/wing8/, R6/R7: unchanged, sha-checked), and every tool then on disk under
// G0/tools (excluding this generator itself -- it cannot contain its own hash -- and excluding
// transport-only drivers that do not exist yet, noted in exclusions_note); the seats (J2 =
// anthropic/claude-opus-5.5, never Fable, prices as measured in §4 F5); temperature 0; shuffle
// seeds 20261003 (first) and 20261004 (repeat) per R7; the combination rule and thresholds of
// R6/R8 by reference to this file's commit; the caps (30 asks, $40). No timestamps (generated
// artifacts carry the producing commit's sha instead, rule 8).
//
// usage: node make-prereg.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, PILOT, ROOT, SEATS, SHUFFLE_SEEDS, CAPS, THRESHOLDS, SEAT_MAXTOK, REGISTRATION, runList, sha256 } from "./lib.mjs";

const hashTree = (dir, skip) => {
  const out = {};
  const walk = (d, prefix) => {
    for (const e of fs.readdirSync(d, { withFileTypes: true }).sort((a, b) => a.name.localeCompare(b.name))) {
      const p = path.join(d, e.name);
      const key = prefix + e.name;
      if (e.isDirectory()) walk(p, key + "/");
      else if (!skip.has(key)) out[key] = sha256(fs.readFileSync(p));
    }
  };
  walk(dir, "");
  return out;
};

const pilotFile = (name) => {
  const p = path.join(PILOT, name);
  return { [name]: sha256(fs.readFileSync(p)) };
};

const prereg = {
  schema: "schema-g0-registration/v1",
  registration: REGISTRATION,
  handoff: "discovery/schema/HANDOFF-2026-10-03.md",
  brief_commit: "e915c10", // the brief-as-issued commit (R1-R9 rules text unchanged since)
  run_order: runList(), // R1: all R1s, then R2s, then R3s; within a round W7, W1, W9, W2, W3, W4, W5, W6
  replacement_rule: "T3 s3.7: a run that errored, came back empty, or has well_formed < records/2 gets one replacement ask <run>x, within the 30-ask cap",
  inputs_sha256: {
    ...hashTree(G0, new Set(["preregistration-g0-v1.json"])),
    ...pilotFile("calibration-v1.jsonl"),
    ...pilotFile("seeds-v1.jsonl"),
    ...pilotFile("panel-judge-v1.txt"),
    ...pilotFile("panel-arbiter-v1.txt"),
  },
  tools_sha256: hashTree(path.join(G0, "tools"),
    new Set(["make-prereg.mjs", "oe-run.mjs", "oe-batch.mjs"])),
  tools_excluded_note: "make-prereg.mjs generates this file and cannot contain its own hash; " +
    "oe-run.mjs / oe-batch.mjs are transport-only drivers written later in T3 (they fetch and " +
    "store answers; they compute no signal) -- the analysis chain is hashed in full.",
  seats: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, {
    tier: s.tier, model: s.model, vendor: s.vendor,
    price_in_per_mtok: s.priceIn, price_out_per_mtok: s.priceOut, max_tokens: SEAT_MAXTOK[k],
  }])),
  seats_note: "Seat J2 (tier mid) is anthropic/claude-opus-5.5 (maintainer ruling 2026-10-02: no " +
    "model call uses Fable) -- routed through swarm/router.mjs's TIER_MID env override with " +
    "router.mjs unedited; prices as re-verified in the 2026-10-03 brief §4 F5. swarm/router.mjs's " +
    "own ledger prices mid as Fable $3/$15 and cheap as $0 and stays understated; the G0 ledger " +
    "(G0/runs/panel/ledger.json, prices above) is the authority for the $40 cap.",
  temperature: 0,
  shuffle_seeds: SHUFFLE_SEEDS,
  combination_rule: "R7 of discovery/schema/HANDOFF-2026-10-03.md, as committed with this " +
    "registration; the pilot's combination rule (discovery/schema/HANDOFF-2026-10-02.md " +
    "lines 330-345) unchanged; PARTIAL counts as not SUPPORTED; an invalid quote makes a verdict " +
    "CANNOT_DETERMINE",
  load_bearing_rule: "R6 of the 2026-10-03 brief: tier cap T1 or T2, or either judge labels scope: OTHER_CONDITION",
  rules_reference: "R5-R9 of discovery/schema/HANDOFF-2026-10-03.md, by reference to this " +
    "brief's commit e915c10 and the commit carrying this registration file",
  repeat_pass_rule: "R7: J1 and J2 judge the 40 calibration items again (fresh calls, seed " +
    "20261004); the repeat pass decides nothing; it measures reproducibility",
  thresholds: THRESHOLDS,
  metrics: "R8 M1-M9 of discovery/schema/HANDOFF-2026-10-03.md",
  caps: { oe_asks: CAPS.asks, spend_usd: CAPS.spendUsd },
  spend_guard: "before every model call: G0 spend + (seat max tokens x output price + " +
    "8000 x input price) / 1e6 must not exceed $40; otherwise the task is BLOCKED at the cap",
  calibration_provenance: "40 items reused unchanged from the wing-8 pilot (R6, sha-checked): " +
    "claims written by the issuing session (Claude Opus 5.5, an Anthropic model) from abstract " +
    "sentences it verified; the papers were first suggested by OpenEvidence; the expected labels " +
    "are one model family's, never human-checked; treat as fixtures, never as evidence",
};

const out = path.join(G0, "preregistration-g0-v1.json");
fs.writeFileSync(out, JSON.stringify(prereg, null, 2) + "\n");
console.log(`preregistration -> ${path.relative(ROOT, out)}`);
console.log(`hashed: ${Object.keys(prereg.inputs_sha256).length} input file(s), ${Object.keys(prereg.tools_sha256).length} tool(s)`);