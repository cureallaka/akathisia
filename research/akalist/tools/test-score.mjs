#!/usr/bin/env node
// akalist self-tests. Must pass before score/build outputs are trusted.
import { readFileSync, writeFileSync, unlinkSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const node = process.execPath;

let failures = 0;
const check = (name, fn) => {
  try { fn(); console.log(`PASS  ${name}`); }
  catch (e) { failures++; console.log(`FAIL  ${name}: ${e.message}`); }
};
const assert = (cond, msg) => { if (!cond) throw new Error(msg); };

// 1. engine runs clean
check("engine runs clean", () => {
  const out = execFileSync(node, [join(root, "tools", "score.mjs")], { encoding: "utf8" });
  assert(out.includes("wrote"), "engine did not report writing scores");
  assert(!out.includes("FAIL"), "engine printed FAIL");
});

// 2. scores file exists with all entries under all vectors
const scores = JSON.parse(readFileSync(join(root, "data", "scores.json"), "utf8"));
const register = JSON.parse(readFileSync(join(root, "data", "register-v2.1.json"), "utf8"));
check("all seated entries scored under all vectors", () => {
  const seated = register.entries.filter((e) => !e.excluded_from_scoring);
  for (const [v, block] of Object.entries(scores.vectors)) {
    assert(block.rows.length === seated.length, `${v}: row count mismatch`);
    const ids = new Set(block.rows.map((r) => r.id));
    for (const e of seated) assert(ids.has(e.id), `${v}: missing ${e.id}`);
  }
});

// 3. protection cap honored: no protected entry lifts more than cap ranks
check("protection cap honored (<= 1 rank lift)", () => {
  for (const [v, block] of Object.entries(scores.vectors)) {
    for (const r of block.rows) {
      const lift = r.rank_no_protection - r.rank_protected;
      assert(lift <= 1, `${v}: ${r.id} lifted ${lift} ranks (cap is 1)`);
    }
  }
});

// 4. calibration anchors are explicitly PENDING (honesty guard)
check("anchors marked PENDING-CALIBRATION", () => {
  const anchors = JSON.parse(readFileSync(join(root, "data", "anchors.json"), "utf8"));
  assert(anchors.status === "PENDING-CALIBRATION", "anchors must stay PENDING until the calibration pass");
  assert(anchors.anchors.length >= 10, "anchor set too small");
});

// 5. fail-loud: a mutated register with a bad proxy distance must exit non-zero
check("fail-loud on unknown coefficient", () => {
  const bad = JSON.parse(JSON.stringify(register));
  const idx = bad.entries.findIndex((e) => !e.excluded_from_scoring);
  bad.entries[idx].proxy.distance = "Bogus";
  const tmp = join(root, "data", "register-bad.tmp.json");
  writeFileSync(tmp, JSON.stringify(bad));
  let threw = false;
  try {
    execFileSync(node, [join(root, "tools", "score.mjs")], { encoding: "utf8", env: { ...process.env, AKALIST_REGISTER: tmp } });
  } catch { threw = true; }
  unlinkSync(tmp);
  assert(threw, "engine accepted an unknown coefficient (must fail loud)");
});

// ---------- viewer fidelity (viewer/index.html must mirror the data) ----------
const viewerPath = join(root, "viewer", "index.html");
const viewerSrc = readFileSync(viewerPath, "utf8");

// 6. embedded scores payload matches data/scores.json exactly
check("viewer embeds scores.json verbatim", () => {
  const scoresOnDisk = JSON.parse(readFileSync(join(root, "data", "scores.json"), "utf8"));
  const start = viewerSrc.indexOf("var scores = ");
  assert(start !== -1, "viewer does not embed a scores payload");
  const payloadStart = viewerSrc.indexOf("{", start);
  // find the matching end: payload is JSON.stringify output followed by ";\n"
  const end = viewerSrc.indexOf(";\n", payloadStart);
  assert(end !== -1, "scores payload terminator not found");
  const embedded = JSON.parse(viewerSrc.slice(payloadStart, end));
  assert(JSON.stringify(embedded) === JSON.stringify(scoresOnDisk), "embedded scores differ from data/scores.json");
  const ranks = Object.values(embedded.vectors).flatMap((v) => v.rows.map((r) => [r.rank_no_protection, r.rank_protected]));
  assert(ranks.length > 0, "embedded payload has no ranks");
});

// 7. default static order = engine's first vector, protection-capped order
check("viewer static default order matches engine (first vector, capped)", () => {
  const scoresDisk = JSON.parse(readFileSync(join(root, "data", "scores.json"), "utf8"));
  const firstVec = Object.keys(scoresDisk.vectors)[0];
  const expected = scoresDisk.vectors[firstVec].rows
    .slice().sort((a, b) => a.rank_protected - b.rank_protected).map((r) => r.id);
  const bodyStart = viewerSrc.indexOf('<tbody id="matrixbody">');
  const bodyEnd = viewerSrc.indexOf("</tbody>", bodyStart);
  const body = viewerSrc.slice(bodyStart, bodyEnd);
  const got = [...body.matchAll(/<tr class="entry" id="e-([a-z0-9-]+)"/g)].map((m) => m[1]);
  assert(JSON.stringify(got) === JSON.stringify(expected), `static order mismatch: ${got.join(",")} vs ${expected.join(",")}`);
});

// 8. viewer legend constants match params.json (no invented numbers)
check("viewer legend constants match params.json", () => {
  const params = JSON.parse(readFileSync(join(root, "data", "params.json"), "utf8"));
  const cond = String(params.conditional_sign_penalty); // "0.8"
  assert(viewerSrc.includes(`times; ${cond}`) || viewerSrc.includes(`× ${cond}`), `conditional penalty ${cond} not surfaced in viewer legend`);
  const sameAxis = String(params.axis_discounts["same-axis-same-direction"]); // "0.5"
  assert(viewerSrc.includes(sameAxis), "same-axis discount not surfaced in viewer legend");
  const overlap = String(params.axis_discounts["partial-overlap"]); // "0.75"
  assert(viewerSrc.includes(overlap), "partial-overlap discount not surfaced in viewer legend");
});

// 9. every seated entry renders exactly one entry row + one notes row
check("viewer renders every seated entry (entry+notes rows)", () => {
  const seated = register.entries.filter((e) => !e.excluded_from_scoring);
  for (const e of seated) {
    assert(viewerSrc.includes(`<tr class="entry" id="e-${e.id}"`), `missing entry row for ${e.id}`);
    assert(viewerSrc.includes(`<tr class="notes-row" id="notes-${e.id}"`), `missing notes row for ${e.id}`);
  }
  // folded entries appear as fold cards, not matrix rows
  for (const f of register.entries.filter((e) => e.excluded_from_scoring)) {
    assert(!viewerSrc.includes(`<tr class="entry" id="e-${f.id}"`), `folded entry ${f.id} must not be a matrix row`);
  }
});

// 10. honesty markers survive into the generated HTML
check("viewer keeps the honesty markers", () => {
  assert(viewerSrc.includes("HYPOTHESIS LANE"), "hypothesis-lane banner missing");
  const status = JSON.parse(readFileSync(join(root, "data", "scores.json"), "utf8")).params_status;
  assert(viewerSrc.includes(status), "params status string missing from viewer");
  assert(viewerSrc.includes("provisional-until-anchored"), "provisional-until-anchored label missing");
});

// 11. the explicit worsens view: filter chips + per-entry data attributes
//     (the mirror's liability column made queryable; feeds no score)
check("viewer exposes the explicit worsens view (chips + data attributes)", () => {
  const withWorsens = register.entries.filter((e) => (e.worsening_mirror?.claims ?? []).some((c) => c.direction === "worsens"));
  const withMay = register.entries.filter((e) => (e.worsening_mirror?.claims ?? []).some((c) => c.direction === "may-worsen"));
  const withState = register.entries.filter((e) => (e.worsening_mirror?.claims ?? []).some((c) => c.direction === "state-contingent-worsens"));
  assert(withWorsens.length > 0 && withMay.length > 0 && withState.length > 0, "mirror directions missing from the register itself");
  for (const e of withWorsens) assert(viewerSrc.includes(`data-worsens="1"`), `entry ${e.id} carries a worsens claim but the viewer row does not flag it`);
  for (const e of register.entries.filter((x) => !withWorsens.includes(x))) {
    if (viewerSrc.includes(`id="e-${e.id}"`)) {
      const row = viewerSrc.slice(viewerSrc.indexOf(`id="e-${e.id}"`));
      const rowEnd = row.indexOf("</tr>");
      assert(!row.slice(0, rowEnd).includes('data-worsens="1"'), `entry ${e.id} has no worsens claim but is flagged as one`);
    }
  }
  for (const key of ["worsens", "mayworsen", "stateworsen"]) {
    assert(viewerSrc.includes(`data-filter="${key}"`), `filter chip ${key} missing`);
    assert(viewerSrc.includes(`${key}: function (tr)`), `FILTERS.${key} missing from viewer JS`);
  }
  assert(viewerSrc.includes("worsens (explicit)"), "explicit worsens chip label missing");
});

// 12. culprit substrate: ingested, gated, evidence-typed, verdict-free
const culprit = JSON.parse(readFileSync(join(root, "data", "akawors", "culprit-register.json"), "utf8"));
check("culprit register: ingestion shape + gates + verdict-free substrate", () => {
  assert(culprit.schema === "akawors-culprit/v0", "culprit register schema mismatch");
  assert(culprit.status === "gated-substrate-pending-calibration", "culprit register must stay gated-substrate-pending-calibration");
  assert(culprit.gates?.calibration === "pending", "calibration gate must be recorded pending");
  const vendor = culprit.records.filter((r) => r.source.kind === "vendor-akathisia-v2-batch");
  assert(vendor.length === 119, `expected 119 ingested vendor records, got ${vendor.length}`);
  const statuses = new Set(["documented", "insufficient", "studied_not_found", "conflicting", "not_studied"]);
  for (const r of culprit.records) {
    for (const s of ["acute", "tardive", "withdrawal", "chronic_persistent"]) {
      assert(statuses.has(r.states[s].evidence_status), `${r.id}.${s}: bad evidence_status`);
    }
    // verdict-free: no role/direction/verdict keys anywhere in the record
    const flat = JSON.stringify(r).toLowerCase();
    for (const bad of ['"role":', '"relation":', '"direction":', '"verdict":']) {
      assert(!flat.includes(bad), `${r.id}: carries a forbidden verdict key ${bad}`);
    }
    assert(Array.isArray(r.confound_flags), `${r.id}: confound_flags missing`);
  }
  // K3: the indication confound must travel with the row that holds D2-antiemetic data
  const expo = culprit.records.find((r) => r.source.kind === "akafp-exposure-lane");
  assert(expo, "akafp exposure-lane row missing");
  assert(expo.confound_flags.includes("indication-confounded"), "K3 indication-confounded flag missing from the exposure-lane row");
  assert(expo.exposure_lane.D2_antiemetic.metoclopramide_W === 1, "exposure row must carry metoclopramide W verbatim");
  // mirror joins are declared, not inferred
  const istra = culprit.records.find((r) => r.id === "istra");
  assert(istra && istra.mirror_join === "a2a-antagonism", "istra must join a2a-antagonism through the declared table");
  const joined = vendor.filter((r) => r.mirror_join);
  assert(joined.every((r) => register.entries.some((e) => e.id === r.mirror_join)), "a mirror join points at a nonexistent help-register entry");
});

check("viewer renders the culprit substrate section", () => {
  assert(viewerSrc.includes('id="culprit"'), "culprit section heading missing");
  assert(viewerSrc.includes("Culprit substrate"), "culprit nav link missing");
  assert(viewerSrc.includes(culprit.status), "culprit status string missing from viewer");
  assert(viewerSrc.includes("evidence-typed, not role-typed"), "evidence-typed legend missing");
  for (const id of ["istra", "vmat2", "akafp-exposure-lane-negatives"]) {
    assert(viewerSrc.includes(`>${id}<`), `culprit row ${id} missing from viewer`);
  }
  assert(viewerSrc.includes("no role or direction enums"), "verdict-free legend sentence missing");
});

// 13. culprit register idempotence: the tool re-derives byte-identical output
check("culprit ingestion is deterministic (--check)", () => {
  const out = execFileSync(node, [join(root, "tools", "ingest-vendor-v2.mjs"), "--check"], { encoding: "utf8" });
  assert(out.includes("byte-identical"), "--check did not confirm byte-identity");
});

if (failures > 0) { console.log(`\n${failures} test(s) FAILED`); process.exit(1); }
console.log("\nall tests passed");
