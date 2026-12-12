// make-prereg.mjs -- T2 s3. Generates W8/preregistration-v1.json (schema
// "schema-wing-pilot-registration/v1"): sha256 of the template, both prompts, the calibration
// file, the seeds file and every tool then on disk under W8/tools (excluding this generator
// itself -- it cannot contain its own hash -- and excluding transport-only drivers that do not
// exist yet, noted in exclusions_note); the seats (J2 = anthropic/claude-opus-5.5 per the
// maintainer's 2026-10-02 correction, never Fable, prices owner-confirmed at $4/$20 per Mtok);
// temperature 0; shuffle seeds 20261002 (first) and 20261003 (repeat); the combination rule
// and thresholds of T5/T6 by reference to this file's commit; the caps (5 asks, $25). No
// timestamps (generated artifacts carry the producing commit's sha instead, rule 8).
//
// usage: node make-prereg.mjs
import fs from "node:fs";
import path from "node:path";
import { W8, ROOT, SEATS, SHUFFLE_SEEDS, CAPS, THRESHOLDS, SEAT_MAXTOK, REGISTRATION, sha256 } from "./lib.mjs";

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

const prereg = {
  schema: "schema-wing-pilot-registration/v1",
  registration: REGISTRATION,
  handoff: "discovery/schema/HANDOFF-2026-10-02.md",
  inputs_sha256: hashTree(W8, new Set(["preregistration-v1.json"])),
  tools_sha256: hashTree(path.join(W8, "tools"),
    new Set(["make-prereg.mjs", "oe-run.mjs", "oe-health.mjs"])),
  tools_excluded_note: "make-prereg.mjs generates this file and cannot contain its own hash; " +
    "oe-run.mjs / oe-health.mjs are transport-only drivers written later in T3 (they fetch and " +
    "store answers; they compute no signal) -- the analysis chain is hashed in full.",
  seats: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, {
    tier: s.tier, model: s.model, vendor: s.vendor,
    price_in_per_mtok: s.priceIn, price_out_per_mtok: s.priceOut, max_tokens: SEAT_MAXTOK[k],
  }])),
  seats_note: "Seat J2 (tier mid) is anthropic/claude-opus-5.5 by the maintainer's 2026-10-02 " +
    "correction -- never Fable; routed through swarm/router.mjs's TIER_MID env override with " +
    "router.mjs unedited; prices owner-confirmed 2026-10-02. swarm/router.mjs's own ledger " +
    "prices mid as Fable $3/$15 and cheap as $0 and stays understated; the pilot ledger " +
    "(W8/runs/panel/ledger.json, prices above) is the authority for the $25 cap.",
  temperature: 0,
  shuffle_seeds: SHUFFLE_SEEDS,
  combination_rule: "T5 s6 of discovery/schema/HANDOFF-2026-10-02.md, as committed with this " +
    "registration; PARTIAL counts as not SUPPORTED; an invalid quote makes a verdict " +
    "CANNOT_DETERMINE",
  load_bearing_rule: "T5 s3: tier cap T1 or T2, or either judge labels scope: OTHER_CONDITION",
  repeat_pass_rule: "T5 s5: J1 and J2 judge the 40 calibration items again (fresh calls, seed " +
    "20261003); the repeat pass decides nothing; it measures reproducibility",
  thresholds: THRESHOLDS,
  metrics: "T6 M1-M9 of discovery/schema/HANDOFF-2026-10-02.md",
  caps: { oe_asks: CAPS.asks, spend_usd: CAPS.spendUsd },
  spend_guard: "before every model call: pilot spend + (seat max tokens x output price + " +
    "8000 x input price) / 1e6 must not exceed $25; otherwise the task is BLOCKED at the cap",
  calibration_provenance: "40 items; claims written by the issuing session (Claude Opus 5.5, " +
    "an Anthropic model) from abstract sentences it verified; the papers were first suggested " +
    "by OpenEvidence; the expected labels are one model family's, never human-checked; treat " +
    "as fixtures, never as evidence",
};

const out = path.join(W8, "preregistration-v1.json");
fs.writeFileSync(out, JSON.stringify(prereg, null, 2) + "\n");
console.log(`preregistration -> ${path.relative(ROOT, out)}`);
console.log(`hashed: ${Object.keys(prereg.inputs_sha256).length} input file(s), ${Object.keys(prereg.tools_sha256).length} tool(s)`);