// The patient-reported (community) data: where it is, how to load it, and the rules it must keep.
// Shared by build.mjs and tools/check.mjs. Node built-ins only.
//
// Rules (maintainer-approved): totals only, never a number under min_cell (10) people, no quotes,
// no ranking. A count of null is hidden: either under 10, or a second cell hidden so the first
// cannot be worked out by subtraction (tools/export-community.py, suppress()). So a hidden cell
// is shown as "not shown", never as 0 and never as "fewer than 10" (it may be more), and nothing
// is computed from it. Only a whole block that is null (a by_type entry, stopped) had fewer than 10.

import { readFileSync, existsSync } from "node:fs";
import { join } from "node:path";

export const CATS = ["helped", "no_change", "unclear", "worse"];             // treatment outcomes, in bar order
export const STOP_CATS = ["better", "unchanged", "mixed_or_unclear", "worse"]; // after stopping a cause, in bar order
export const TYPES = ["acute", "chronic", "withdrawal", "tardive"];
export const KINDS = ["medicine", "supplement", "non-drug", "other"];

// data/community/ once the export has landed (meta.json with a real source_commit),
// otherwise the clearly fake fixture in tools/fixtures/community/.
export function communitySource(root, { fixture = false } = {}) {
  const real = join(root, "data", "community");
  const fake = join(root, "tools", "fixtures", "community");
  if (fixture) return { dir: fake, isFixture: true, reason: "--fixture" };
  const metaFile = join(real, "meta.json");
  if (!existsSync(metaFile)) return { dir: fake, isFixture: true, reason: "data/community/meta.json not found" };
  let meta;
  try { meta = JSON.parse(readFileSync(metaFile, "utf8")); } catch { return { dir: fake, isFixture: true, reason: "data/community/meta.json does not parse" }; }
  if (!/^[0-9a-f]{7,40}$/i.test(String(meta.source_commit || ""))) return { dir: fake, isFixture: true, reason: "data/community/meta.json has no real source_commit" };
  return { dir: real, isFixture: false, reason: "" };
}

export function loadCommunity(dir) {
  const read = (n) => JSON.parse(readFileSync(join(dir, n), "utf8"));
  const meta = read("meta.json");
  const treatments = read("treatments.json");
  const causes = read("causes.json");
  const descriptors = existsSync(join(dir, "descriptors.json")) ? read("descriptors.json") : { rows: [] };
  return { meta, treatments, causes, descriptors };
}

const isCount = (v) => v === null || (Number.isInteger(v) && v >= 0);

// Every problem with the data, as strings. Empty means the data keeps the rules.
export function checkCommunity(data) {
  const problems = [];
  const { meta, treatments, causes, descriptors } = data;
  const MIN = Number.isInteger(meta.min_cell) ? meta.min_cell : 10;
  if (MIN < 10) problems.push(`meta.min_cell is ${meta.min_cell}; the maintainer's rule is 10`);

  const count = (where, v) => {
    if (v === undefined) return;
    if (!isCount(v)) { problems.push(`${where}: not a count (${JSON.stringify(v)})`); return; }
    if (v !== null && v < MIN) problems.push(`${where}: ${v} is under ${MIN} and must be suppressed (null)`);
  };
  // Within one partition (outcomes that add up to n), check the known cells and the suppressed ones.
  const partitions = [];
  const partition = (where, obj, cats, kind) => {
    if (!obj || obj.n === null || obj.n === undefined) return;
    const cells = cats.map((c) => obj[c]);
    if (cells.some((v) => v === undefined)) { problems.push(`${where}: missing one of ${cats.join(", ")}`); return; }
    const known = cells.filter((v) => v !== null);
    const sum = known.reduce((a, b) => a + b, 0);
    if (sum > obj.n) problems.push(`${where}: outcomes add up to ${sum}, more than n = ${obj.n}`);
    partitions.push({ where, n: obj.n, sum, nulls: cells.length - known.length, kind });
  };

  for (const [k, v] of Object.entries(meta)) if (k !== "min_cell" && (typeof v === "number")) count(`meta.${k}`, v);
  if (meta.platforms && typeof meta.platforms === "object") {
    for (const [k, v] of Object.entries(meta.platforms)) if (typeof v === "number" || v === null) count(`meta.platforms.${k}`, v);
  }

  const rows = Array.isArray(treatments.rows) ? treatments.rows : (problems.push("treatments.rows is not a list"), []);
  const keys = new Set();
  for (const r of rows) {
    const w = `treatments ${r.key}`;
    if (!r.key || typeof r.key !== "string") problems.push("a treatment row has no key");
    if (keys.has(r.key)) problems.push(`${w}: duplicate key`);
    keys.add(r.key);
    if (!r.label || typeof r.label !== "string") problems.push(`${w}: no label`);
    if (!KINDS.includes(r.kind)) problems.push(`${w}: kind "${r.kind}" is not one of ${KINDS.join(", ")}`);
    count(`${w} n`, r.n);
    for (const c of [...CATS, "changed_other_things"]) count(`${w} ${c}`, r[c]);
    if (r.n !== null && Number.isInteger(r.changed_other_things) && r.n - r.changed_other_things < MIN) problems.push(`${w}: changed_other_things leaves fewer than ${MIN} (n minus it)`);
    partition(w, r, CATS, "treatment");
    if (r.by_type && typeof r.by_type === "object") {
      for (const [t, v] of Object.entries(r.by_type)) {
        if (!TYPES.includes(t)) problems.push(`${w}: unknown type ${t}`);
        if (v === null) continue;
        count(`${w} ${t} n`, v.n);
        for (const c of CATS) count(`${w} ${t} ${c}`, v[c]);
        partition(`${w} ${t}`, v, CATS, "treatment");
      }
    }
  }
  for (const f of Array.isArray(treatments.families) ? treatments.families : []) {
    const w = `family ${f.key}`;
    if (!f.key || !f.label) problems.push(`${w}: needs key and label`);
    count(`${w} n`, f.n);
    for (const c of [...CATS, "changed_other_things"]) count(`${w} ${c}`, f[c]);
    if (f.n !== null && Number.isInteger(f.changed_other_things) && f.n - f.changed_other_things < MIN) problems.push(`${w}: changed_other_things leaves fewer than ${MIN} (n minus it)`);
    partition(w, f, CATS, "treatment");
    if (f.by_type && typeof f.by_type === "object") {
      for (const [t, v] of Object.entries(f.by_type)) {
        if (v === null) continue;
        count(`${w} ${t} n`, v.n);
        for (const c of CATS) count(`${w} ${t} ${c}`, v[c]);
        partition(`${w} ${t}`, v, CATS, "treatment");
      }
    }
  }
  for (const r of Array.isArray(causes.rows) ? causes.rows : (problems.push("causes.rows is not a list"), [])) {
    const w = `cause ${r.key}`;
    if (!r.label) problems.push(`${w}: no label`);
    count(`${w} n`, r.n);
    if (r.stopped) {
      count(`${w} stopped n`, r.stopped.n);
      for (const c of STOP_CATS) count(`${w} stopped ${c}`, r.stopped[c]);
      partition(`${w} stopped`, r.stopped, STOP_CATS, "stopped");
    }
  }
  count("descriptors.universe_n", descriptors.universe_n);
  for (const d of Array.isArray(descriptors.rows) ? descriptors.rows : []) {
    if (!d.label) problems.push("a descriptor has no label");
    count(`descriptor ${d.label} n`, d.n);
  }

  // If every complete partition adds up exactly to n, the outcomes are exhaustive. Then a partition
  // with exactly one hidden cell gives it away (n minus the others), and so do hidden cells that
  // together hold fewer than min_cell people. (Same rule as suppress() in tools/export-community.py.)
  for (const kind of ["treatment", "stopped"]) {
    const ps = partitions.filter((p) => p.kind === kind);
    const complete = ps.filter((p) => p.nulls === 0);
    const exhaustive = complete.length > 0 && complete.every((p) => p.sum === p.n);
    if (!exhaustive) continue;
    for (const p of ps) {
      if (p.nulls === 1) problems.push(`${p.where}: one suppressed outcome can be worked out from n (${p.n} - ${p.sum} = ${p.n - p.sum})`);
      if (p.nulls > 1 && p.n - p.sum < MIN) problems.push(`${p.where}: the hidden outcomes add up to ${p.n - p.sum}, under ${MIN}, which anyone can work out`);
    }
  }
  return problems;
}

// Numbers as shown on the site.
export const fmt = (v) => (v === null || v === undefined ? "not shown" : Number(v).toLocaleString("en-US"));
