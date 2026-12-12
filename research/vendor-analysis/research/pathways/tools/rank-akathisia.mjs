// Aggregate banked rater outputs into ../akathisia-rank-data.js for the rank viewer.
// Offline only: no research asks, no source/rating edits, no netting of anti and risk.
// Null anchors have a full-text-reviewed classification, separate from directional ratings.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";
import { assertLegacyRankWritable } from "./legacy-rank-write-guard.mjs";
import {
  STATE_KEYS as SK, ANTI_STATUSES, GRADE_WEIGHTS as W, PROVENANCE_MULTIPLIERS as M,
  reviewedClassifier, reviewFingerprint, scoreState,
} from "./rank-evidence.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
assertLegacyRankWritable(P(".."), "Legacy rank builder");
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };
const SECS = [...SK, "mech", "bio", "human", "inv"];
const src = fs.readFileSync(P("..", "akathisia-v2-data.js"), "utf8");
const V2 = JSON.parse(src.slice(src.indexOf("=") + 1).replace(/;\s*$/, ""));
const rowsById = new Map(V2.rows.map(r => [r.id, r]));
const args = process.argv.slice(2);
const ratingsDir = args[0] && !args[0].startsWith("--") ? args[0] : null;
const rubricLabel = args[1] && !args[1].startsWith("--") ? args[1] : "rank/RUBRIC.md v1";
const chunkDirName = ratingsDir ? "chunks-v2" : "chunks";
const allChunkFiles = fs.readdirSync(P("rank", chunkDirName))
  .filter(f => /^chunk-\d+(?:[a-z]\d*)?\.json$/.test(f)).sort();
// Prefer halves to full chunks, and finer splits to their parent half.
const fulls = allChunkFiles.filter(f => /^chunk-\d+\.json$/.test(f));
const halves = allChunkFiles.filter(f => /^chunk-\d+[a-z]\d*\.json$/.test(f));
const chunkFiles0 = new Set(halves);
for (const f of fulls) {
  const n = f.match(/^chunk-(\d+)\./)[1];
  if (!halves.some(h => h.startsWith(`chunk-${n}a`) || h.startsWith(`chunk-${n}b`))) chunkFiles0.add(f);
}
const chunkFiles = [...chunkFiles0].filter(f => {
  const stem = f.replace(/\.json$/, "");
  return ![...chunkFiles0].some(g => g !== f && g.length > f.length && g.startsWith(stem));
}).sort();
const problems = [], unrated = [];
const clip = (s, n) => { s = String(s ?? ""); return s.length > n ? s.slice(0, n - 1) + "…" : s; };

function resolve(row, a, dir, state) {
  if (!a || typeof a !== "object") return null;
  const { s, i, prov } = a;
  if (!SECS.includes(s) || !Number.isInteger(i) || i < 0 || !Object.hasOwn(M, prov)) {
    return { bad: `bad anchor ${JSON.stringify(a)}` };
  }
  const item = SK.includes(s) ? row.states?.[s]?.findings?.[i] :
    s === "inv" ? row.inventory?.[i] : row[s]?.[i];
  if (!item) return { bad: `${s}[${i}] out of range in ${row.id}` };
  const text = s === "bio" ? `${item.m}${item.ms ? " — " + item.ms : ""}` :
    s === "inv" ? `${item.c}${item.w ? " — " + item.w : ""}` : item.f ?? item.ch ?? "";
  return {
    id: row.id, state, status: row.states?.[state]?.status ?? null,
    s, i, dir, prov, why: String(a.why ?? ""),
    // Never clip classification inputs. The viewer visually clamps long quotes instead.
    t: text, g: item.g || null, inf: !!item.inf,
    st: Array.isArray(item.st) ? item.st : (SK.includes(s) ? [s] : []),
    ci: (item.ci || []).map(c => c.slice(0, 2)),
    score: (W[item.g] ?? 8) * M[prov], human: ["E1", "E2"].includes(item.g),
  };
}

// Read only leaf rating sets. Parent chunks that were split never double-count records.
const ratings = new Map();
const rPath = f => ratingsDir === null ? P("rank", f) : P("rank", ratingsDir, f);
for (const cf of chunkFiles) {
  const chunk = JSON.parse(fs.readFileSync(P("rank", chunkDirName, cf), "utf8"));
  const rf = rPath(cf.replace("chunk-", "ratings-"));
  if (!fs.existsSync(rf)) { unrated.push(...chunk.records.map(r => r.id)); continue; }
  let arr;
  try {
    const raw = fs.readFileSync(rf, "utf8");
    const m = raw.match(/```json\s*([\s\S]*?)```/) || raw.match(/```\s*([\s\S]*?)```/) || raw.match(/(\[[\s\S]*\])/);
    arr = JSON.parse(m ? m[1] : raw);
  } catch (e) {
    problems.push(`${cf}: ratings unparseable (${e.message})`);
    unrated.push(...chunk.records.map(r => r.id)); continue;
  }
  if (!Array.isArray(arr)) { problems.push(`${cf}: ratings not an array`); continue; }
  const got = new Map(arr.filter(x => x && typeof x === "object" && x.id).map(x => [x.id, x]));
  for (const rec of chunk.records) {
    const r = got.get(rec.id);
    if (!r) { unrated.push(rec.id); continue; }
    if (ratings.has(rec.id)) problems.push(`record in more than one active chunk: ${rec.id}`);
    ratings.set(rec.id, { st: r.st || {}, par: r.par || null });
  }
}

// Resolve everything before scoring or writing; the review is pinned to these complete inputs.
const pending = [], allAnchors = [];
for (const [id, rat] of ratings) {
  const row = rowsById.get(id);
  if (!row) { problems.push(`rating for unknown id ${id}`); continue; }
  const perState = {};
  for (const state of SK) {
    const spec = rat.st?.[state] || {};
    const mk = (list, dir) => {
      const out = [], seen = new Set();
      for (const a of Array.isArray(list) ? list : []) {
        const resolved = resolve(row, a, dir, state);
        if (resolved?.bad) { problems.push(`${id}/${state}: ${resolved.bad}`); continue; }
        if (!resolved) continue;
        const key = `${resolved.s}:${resolved.i}`;
        if (seen.has(key)) continue;
        seen.add(key); out.push(resolved); allAnchors.push(resolved);
      }
      return out;
    };
    perState[state] = { spec, antiItems: mk(spec.anti, "anti"), proItems: mk(spec.pro, "pro") };
  }
  pending.push({ row, rat, perState });
}
// Zero-anchor records do not affect the anchor fingerprint, but must never disappear.
for (const row of V2.rows) {
  if (!ratings.has(row.id) && !unrated.includes(row.id)) unrated.push(row.id);
}
if (rowsById.size !== V2.rows.length) problems.push("duplicate ids in the banked source rows");
if (problems.length || unrated.length) {
  throw new Error(`Rank inputs are incomplete/invalid; no output written. ${unrated.length} unrated ` +
    `(${unrated.join(", ")}); ${problems.join("; ")}`);
}
const review = JSON.parse(fs.readFileSync(P("rank", "anchor-types-v2.json"), "utf8"));
const classify = reviewedClassifier(review, allAnchors);

const parRows = [], auditAnchors = [];
let nSig = 0, nTolerability = 0, nWithEvidence = 0;
for (const { row, rat, perState } of pending) {
  let anySig = false, anyTol = false;
  row._rank = {};
  for (const state of SK) {
    const { spec, antiItems, proItems } = perState[state];
    const { audit, ...scored } = scoreState({ status: row.states?.[state]?.status, antiItems, proItems, classify });
    auditAnchors.push(...audit);
    const ten = spec.ten ? clip(spec.ten, 260) : null;
    row._rank[state] = { ...scored, ten, tension: !!ten || (scored.anti > 0 && scored.pro > 0) };
    if (scored.anti > 0 || scored.pro > 0) anySig = true;
    if (scored.tolerability > 0) anyTol = true;
  }
  row._par = rat.par ? clip(rat.par, 320) : null;
  if (rat.par) parRows.push({ id: row.id, name: row.name, par: row._par });
  if (anySig) nSig++;
  if (anyTol) nTolerability++;
  if (anySig || anyTol) nWithEvidence++;
}

// Cross-record tensions remain flags only: never scored, never netted.
let xparList = [];
const xpFile = P("rank", "crosstension.json");
if (fs.existsSync(xpFile)) xparList = JSON.parse(fs.readFileSync(xpFile, "utf8"));
for (const x of xparList) {
  if (!x?.id || !x.xpar) throw new Error("crosstension: bad entry; no output written");
  const row = rowsById.get(x.id);
  if (!row) throw new Error(`crosstension: unknown id ${x.id}; no output written`);
  row._xpar = clip(x.xpar, 420); row._xcites = x.cites || [];
  const existing = parRows.find(p => p.id === x.id);
  if (existing) { existing.xpar = row._xpar; existing.xcites = row._xcites; }
  else parRows.push({ id: row.id, name: row.name, par: null, xpar: row._xpar, xcites: row._xcites });
}

const states = {};
for (const state of SK) {
  const rows = [], nosig = [];
  for (const row of V2.rows.filter(r => r._rank)) {
    const { drivers, ...scores } = row._rank[state];
    const flat = { id: row.id, name: row.name, families: row.families, exposure: row.exposure,
      buckets: row.buckets, cites: row.cites, par: row._par || null,
      xpar: row._xpar || null, xcites: row._xcites || null, ...scores,
      ...Object.fromEntries(Object.entries(drivers).map(([axis, items]) => [`d_${axis}`, items])),
    };
    if (flat.anti > 0 || flat.pro > 0 || flat.tolerability > 0) rows.push(flat);
    else nosig.push(flat);
  }
  rows.sort((a, b) => b.anti - a.anti || b.pro - a.pro || a.name.localeCompare(b.name));
  nosig.sort((a, b) => a.name.localeCompare(b.name));
  const max = key => Math.max(1, ...rows.map(r => r[key]));
  states[state] = { rows, nosig,
    maxAnti: max("anti"), maxAntiD: max("anti_d"),
    maxPro: max("pro"), maxProD: max("pro_d"),
    maxTolerability: max("tolerability"), maxTolerabilityD: max("tolerability_d"),
  };
}
const counts = key => Object.fromEntries([...new Set(auditAnchors.map(a => a[key]))]
  .sort().map(k => [k, auditAnchors.filter(a => a[key] === k).length]));
const classification = { anchorCount: allAnchors.length, byKind: counts("kind"), byDisposition: counts("disposition") };
const generated = new Date().toISOString();
const out = {
  generated, against: V2.generated, rubric: rubricLabel, w: W, m: M,
  n: V2.rows.length, rated: ratings.size, nSig, nTolerability, nWithEvidence,
  method: { antiStatuses: ANTI_STATUSES, nullReview: "rank/anchor-types-v2.json",
    inputSha256: reviewFingerprint(allAnchors), directAggregation: "all direct anchors",
    sourceSha256: createHash("sha256").update(src).digest("hex") },
  classification, states, paradox: parRows, unrated: [], problems: [],
};
writeAtomic(P("rank", "tolerability-audit.json"), JSON.stringify({
  generated, against: V2.generated, method: out.method, classification,
  activeChunks: chunkFiles, anchors: auditAnchors,
}, null, 2) + "\n");
writeAtomic(P("..", "akathisia-rank-data.js"), "window.AKATHISIA_RANK=" + JSON.stringify(out) + ";\n");
const kb = Math.round(fs.statSync(P("..", "akathisia-rank-data.js")).size / 1024);
console.log(`akathisia-rank-data.js: ${ratings.size}/${V2.rows.length} rated, ${nSig} with directional signal, ` +
  `${nTolerability} with tolerability evidence, 0 unrated, 0 anchor problems, ${kb} KB [${rubricLabel}]`);
console.log("Anchor classification:", JSON.stringify(classification));
for (const state of SK) {
  const top = states[state].rows.filter(r => r.anti > 0).slice(0, 8).map(r => `${r.name} (${Math.round(r.anti)})`);
  console.log(`${state}: ${states[state].rows.length} with scored evidence — anti: ${top.join(" | ") || "none"}`);
}
