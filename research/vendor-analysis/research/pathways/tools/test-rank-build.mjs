// Validate the rebuilt rank against source anchors and a pre-change backup.
// Usage: node tools/test-rank-build.mjs rank/backup-pre-tolerability-YYYYMMDD-HHMMSS [--rebuild]
// --rebuild additionally proves that another normal build changes timestamps only.
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";
import { assertLegacyRankWritable } from "./legacy-rank-write-guard.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const ROOT = path.resolve(PW, "..");
const baselineArg = process.argv[2];
if (!baselineArg || baselineArg.startsWith("--")) throw new Error("Supply the pre-change backup directory; see usage in this script.");
const BASE = path.resolve(PW, baselineArg);
const hash = text => createHash("sha256").update(text).digest("hex");
const readJSON = file => JSON.parse(fs.readFileSync(file, "utf8"));
const readData = file => { const text = fs.readFileSync(file, "utf8"); return JSON.parse(text.slice(text.indexOf("=") + 1).replace(/;\s*$/, "")); };
const dataFile = path.join(ROOT, "akathisia-rank-data.js");
const auditFile = path.join(PW, "rank/tolerability-audit.json");
let deterministicRebuild = false;
if (process.argv.includes("--rebuild")) {
  assertLegacyRankWritable(ROOT, "Legacy rank rebuild test");
  const oldData = readData(dataFile), oldAudit = readJSON(auditFile);
  const result = spawnSync(process.execPath, ["tools/rank-akathisia.mjs", "ratings-v2", "rank/RUBRIC-v2.md"], { cwd: PW, stdio: "inherit" });
  if (result.error) throw result.error;
  assert.equal(result.status, 0, "normal rebuild failed");
  const newData = readData(dataFile), newAudit = readJSON(auditFile);
  for (const data of [oldData, newData, oldAudit, newAudit]) delete data.generated;
  assert.deepEqual(newData, oldData, "rebuild changed more than rank generation timestamp");
  assert.deepEqual(newAudit, oldAudit, "rebuild changed more than audit generation timestamp");
  deterministicRebuild = true;
}
const before = readData(path.join(BASE, "akathisia-rank-data.js"));
const rank = readData(dataFile), source = readData(path.join(ROOT, "akathisia-v2-data.js"));
const audit = readJSON(auditFile), review = readJSON(path.join(PW, "rank/anchor-types-v2.json"));
const STATES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const AXES = ["anti", "pro", "tolerability"];
const W = { E1: 100, E2: 55, E3: 30, E4: 12, E5: 6, E6: 3 };
const M = { direct: 1, class: 0.6, target: 0.35, inferred: 0.25 };
const eligible = status => status === "documented" || status === "conflicting";
const sum = items => items.reduce((n, a) => n + a.score, 0);
const top = (items, n) => items.slice().sort((a, b) => b.score - a.score).slice(0, n);
const identity = a => ({ s: a.s, i: a.i, dir: a.dir, prov: a.prov, score: a.score,
  g: a.g, inf: a.inf, st: a.st, ci: a.ci, human: a.human });
const identities = list => list.map(identity);
const sourceById = new Map(source.rows.map(r => [r.id, r]));

// Verify the backup itself and that all non-output inputs are still byte-identical.
const expectedChanged = new Set(["akathisia-rank.html", "akathisia-rank-data.js", "pathways/tools/rank-akathisia.mjs"]);
let backupChecksums = 0, preservedInputs = 0;
const manifest = fs.readFileSync(path.join(BASE, "SHA256SUMS"), "utf8").replace(/^\uFEFF/, "");
for (const line of manifest.trim().split(/\r?\n/)) {
  const match = line.match(/^([a-f0-9]{64}) \*(.+)$/);
  assert.ok(match, `bad checksum manifest line: ${line}`);
  const [, expected, relative] = match;
  assert.equal(hash(fs.readFileSync(path.join(BASE, relative))), expected, `backup altered: ${relative}`);
  backupChecksums++;
  if (!expectedChanged.has(relative)) {
    assert.equal(hash(fs.readFileSync(path.join(ROOT, relative))), expected, `banked/rater input altered: ${relative}`);
    preservedInputs++;
  }
}
assert.equal(rank.n, source.rows.length); assert.equal(rank.rated, 119);
assert.equal(rank.against, source.generated); assert.equal(rank.generated, audit.generated);
assert.deepEqual(rank.problems, []); assert.deepEqual(rank.unrated, []);
assert.deepEqual(rank.paradox, before.paradox, "paradox/cross-record flags changed");
assert.equal(audit.anchors.length, 775);
assert.equal(new Set(audit.anchors.map(a => `${a.id}/${a.state}/${a.dir}/${a.s}/${a.i}`)).size, 775);
const kindCounts = {};
for (const a of audit.anchors) {
  const row = sourceById.get(a.id);
  assert.ok(row, `unknown source row ${a.id}`);
  const item = STATES.includes(a.s) ? row.states[a.s].findings[a.i] : a.s === "inv" ? row.inventory[a.i] : row[a.s][a.i];
  const text = a.s === "bio" ? `${item.m}${item.ms ? " — " + item.ms : ""}` :
    a.s === "inv" ? `${item.c}${item.w ? " — " + item.w : ""}` : item.f ?? item.ch ?? "";
  assert.equal(a.t, text, `source text changed in anchor ${a.id}/${a.s}/${a.i}`);
  assert.equal(a.status, row.states[a.state].status);
  assert.equal(a.g, item.g || null); assert.equal(a.inf, !!item.inf);
  assert.deepEqual(a.ci, (item.ci || []).map(c => c.slice(0, 2)));
  assert.equal(a.score, (W[item.g] ?? 8) * M[a.prov]);
  const matching = review.decisions.filter(d => d.id === a.id && d.s === a.s && d.i === a.i && d.dir === a.dir && (!d.state || d.state === a.state));
  const decision = matching.find(d => d.state) || matching[0];
  assert.equal(a.kind, decision?.kind || "directional", `decision mismatch ${a.id}/${a.state}/${a.s}/${a.i}`);
  kindCounts[a.kind] = (kindCounts[a.kind] || 0) + 1;
}
assert.deepEqual(kindCounts, review.expectedKindCounts);

// Exercise the real builder in a disposable fixture: deleting a ZERO-anchor record
// from a chunk must fail before overwriting either existing output. Never edit live inputs.
const zeroAnchorId = source.rows.find(r => !audit.anchors.some(a => a.id === r.id))?.id;
assert.ok(zeroAnchorId, "expected a real zero-anchor record for the coverage regression");
const fixture = fs.mkdtempSync(path.join(tmpdir(), "rank-coverage-test-"));
let coverageGuard;
try {
  const fixturePW = path.join(fixture, "pathways");
  fs.mkdirSync(path.join(fixturePW, "tools"), { recursive: true });
  for (const name of ["rank-akathisia.mjs", "rank-evidence.mjs", "legacy-rank-write-guard.mjs"]) {
    fs.copyFileSync(path.join(PW, "tools", name), path.join(fixturePW, "tools", name));
  }
  fs.copyFileSync(path.join(ROOT, "akathisia-v2-data.js"), path.join(fixture, "akathisia-v2-data.js"));
  for (const name of ["chunks-v2", "ratings-v2"]) {
    fs.cpSync(path.join(PW, "rank", name), path.join(fixturePW, "rank", name), { recursive: true });
  }
  fs.copyFileSync(path.join(PW, "rank/anchor-types-v2.json"), path.join(fixturePW, "rank/anchor-types-v2.json"));
  const chunkFile = audit.activeChunks.find(name => readJSON(path.join(PW, "rank/chunks-v2", name)).records.some(r => r.id === zeroAnchorId));
  assert.ok(chunkFile);
  const chunkPath = path.join(fixturePW, "rank/chunks-v2", chunkFile), chunk = readJSON(chunkPath);
  chunk.records = chunk.records.filter(r => r.id !== zeroAnchorId);
  fs.writeFileSync(chunkPath, JSON.stringify(chunk));
  const sentinelData = path.join(fixture, "akathisia-rank-data.js");
  const sentinelAudit = path.join(fixturePW, "rank/tolerability-audit.json");
  const previousData = "window.AKATHISIA_RANK=" + JSON.stringify({ n: 0, rated: 0,
    states: Object.fromEntries(STATES.map(state => [state, { rows: [], nosig: [] }])) }) + ";\n";
  fs.writeFileSync(sentinelData, previousData);
  fs.writeFileSync(sentinelAudit, "PREVIOUS AUDIT MUST REMAIN");
  const logFile = path.join(fixture, "expected-failure.log"), fd = fs.openSync(logFile, "w");
  let result;
  try { result = spawnSync(process.execPath, ["tools/rank-akathisia.mjs", "ratings-v2", "rank/RUBRIC-v2.md"],
    { cwd: fixturePW, stdio: ["ignore", fd, fd] }); }
  finally { fs.closeSync(fd); }
  if (result.error) throw result.error;
  assert.notEqual(result.status, 0, "builder accepted deletion of a zero-anchor source record");
  const log = fs.readFileSync(logFile, "utf8");
  assert.ok(log.includes(zeroAnchorId) && /no output written/i.test(log), log);
  assert.equal(fs.readFileSync(sentinelData, "utf8"), previousData);
  assert.equal(fs.readFileSync(sentinelAudit, "utf8"), "PREVIOUS AUDIT MUST REMAIN");
  coverageGuard = { passed: true, omittedZeroAnchorRecord: zeroAnchorId, bothExistingOutputsPreserved: true };
} finally { fs.rmSync(fixture, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); }
let numericChecks = 0, riskBaselineChecks = 0, driverChecks = 0;
const stateSummary = {};
for (const state of STATES) {
  const current = rank.states[state], previous = new Map(before.states[state].rows.map(r => [r.id, r]));
  const allRows = [...current.rows, ...current.nosig];
  assert.equal(allRows.length, 119); assert.equal(new Set(allRows.map(r => r.id)).size, 119);
  for (const r of allRows) {
    const anchors = audit.anchors.filter(a => a.id === r.id && a.state === state);
    const anti = anchors.filter(a => a.dir === "anti" && a.kind === "directional" && eligible(r.status));
    const pro = anchors.filter(a => a.dir === "pro" && a.kind === "directional");
    const blocked = anchors.filter(a => a.dir === "anti" && a.kind === "directional" && !eligible(r.status));
    const excluded = anchors.filter(a => !["directional", "tolerability"].includes(a.kind));
    const tolMap = new Map();
    for (const a of anchors.filter(x => x.kind === "tolerability")) {
      const key = `${a.s}:${a.i}`;
      if (!tolMap.has(key) || tolMap.get(key).score < a.score) tolMap.set(key, a);
    }
    const candidates = { anti, pro, tolerability: [...tolMap.values()] };
    assert.equal(r.status, sourceById.get(r.id).states[state].status);
    assert.equal(r.anti_eligible, eligible(r.status));
    for (const axis of AXES) for (const suffix of ["", "_d"]) {
      const items = suffix ? candidates[axis].filter(x => x.prov === "direct") : top(candidates[axis], 5);
      assert.equal(r[axis + suffix], sum(items), `${r.id}/${state}/${axis + suffix}`); numericChecks++;
      assert.deepEqual(identities(r["d_" + axis + suffix]), identities(top(items, 3)), `wrong drivers: ${r.id}/${state}/${axis + suffix}`); driverChecks++;
    }
    assert.equal(r.anti_blocked, sum(top(blocked, 5)));
    assert.deepEqual(r.counts, { anti: anti.length, pro: pro.length, tolerability: tolMap.size,
      anti_blocked: blocked.length, excluded: excluded.length });
    assert.deepEqual(identities(r.d_anti_blocked), identities(top(blocked, 3)));
    assert.deepEqual(identities(r.d_excluded), identities(top(excluded, 3)));
    const old = previous.get(r.id);
    for (const suffix of ["", "_d"]) {
      assert.equal(r["pro" + suffix], old?.["pro" + suffix] ?? 0, `historical risk changed: ${r.id}/${state}`);
      assert.deepEqual(identities(r["d_pro" + suffix]), identities(old?.["d_pro" + suffix] || []));
      riskBaselineChecks++;
      assert.ok(r["anti" + suffix] <= (old?.["anti" + suffix] ?? 0) + 1e-8, "anti cannot increase from only removals/gating");
    }
    const positive = AXES.some(axis => r[axis] > 0);
    assert.equal(current.rows.includes(r), positive, `rank/no-score partition wrong: ${r.id}/${state}`);
  }
  for (const [axis, field] of [["anti", "Anti"], ["pro", "Pro"], ["tolerability", "Tolerability"]]) {
    assert.equal(current["max" + field], Math.max(1, ...current.rows.map(r => r[axis])));
    assert.equal(current["max" + field + "D"], Math.max(1, ...current.rows.map(r => r[axis + "_d"])));
  }
  stateSummary[state] = { withScoredEvidence: current.rows.length, unranked: current.nosig.length,
    positiveAnti: current.rows.filter(r => r.anti > 0).length,
    positiveRisk: current.rows.filter(r => r.pro > 0).length,
    positiveTolerability: current.rows.filter(r => r.tolerability > 0).length,
    topAnti: current.rows.filter(r => r.anti > 0).slice(0, 5).map(r => ({ id: r.id, name: r.name, score: r.anti })),
  };
}
const movers = {};
for (const id of ["ulot", "tirz", "ss31", "thn102", "maoa", "tropi", "gala", "sperm", "sarco"]) {
  const old = before.states.acute.rows.find(r => r.id === id);
  const r = [...rank.states.acute.rows, ...rank.states.acute.nosig].find(r => r.id === id);
  movers[id] = { name: r.name, status: r.status, antiBefore: old?.anti ?? 0,
    antiAfter: r.anti, riskBefore: old?.pro ?? 0, riskAfter: r.pro, tolerability: r.tolerability };
}
const result = { status: "passed", generated: rank.generated, baseline: BASE,
  backupChecksums, preservedInputs, resolvedAnchors: audit.anchors.length,
  numericChecks, driverChecks, riskBaselineChecks, deterministicRebuild, coverageGuard,
  classification: rank.classification, states: stateSummary, acuteExamples: movers };
fs.writeFileSync(path.join(PW, "rank/tolerability-validation.json"), JSON.stringify(result, null, 2) + "\n");
console.log(JSON.stringify(result, null, 2));
