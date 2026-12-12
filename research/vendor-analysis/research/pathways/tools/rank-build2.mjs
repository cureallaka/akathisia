// Build v2 (graph-aware) rater chunks with embedded cross-record briefs, final split layout:
// rank/chunks-v2/chunk-01a..10b (halves) + chunk-07a1/2/3 (thirds of chunk-07's first half).
// Mirrors rank-chunks.mjs record shape + rank-splitN/splitT layout; appends `xbrief` per record.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { assertLegacyRankWritable } from "./legacy-rank-write-guard.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
assertLegacyRankWritable(P(".."), "Legacy v2 chunk builder");
const src = fs.readFileSync(P("..", "akathisia-v2-data.js"), "utf8");
const V2 = JSON.parse(src.slice(src.indexOf("=") + 1).replace(/;\s*$/, ""));
const briefs = JSON.parse(fs.readFileSync(P("rank", "graph-briefs.json"), "utf8"));
const outDir = P("rank", "chunks-v2");
fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) fs.unlinkSync(path.join(outDir, f));

const withI = (arr, keys) => (arr || []).map((x, i) => ({ i, ...Object.fromEntries(keys.map(k => [k, x[k]])) }));
const rec = r => ({
  id: r.id, name: r.name, full: r.compound || null, families: r.families || [], exposure: r.exposure || null,
  buckets: r.buckets || [], summary: r.summary || "",
  states: Object.fromEntries(["acute", "tardive", "withdrawal", "chronic_persistent"].map(k => {
    const s = r.states?.[k] || {};
    return [k, { status: s.status || null, findings: (s.findings || []).map((f, i) => ({ i, f: f.f, cx: f.cx || null, g: f.g, inf: f.inf, ci: (f.ci || []).map(c => c.slice(0, 2)) })) }];
  })),
  mech: withI(r.mech, ["ch", "st", "g", "inf", "ci"]),
  bio: withI(r.bio, ["m", "ms", "r", "g", "ci"]),
  human: withI(r.human, ["t", "f", "ci"]),
  inv: withI(r.inventory, ["c", "w", "st", "g", "inf", "ci"]),
});
const rawCompound = id => { try { return JSON.parse(fs.readFileSync(P("akathisia", id + ".json"), "utf8")).compound || null; } catch { return null; } };

const rows = V2.rows.map(r => ({ ...rec(r), full: rawCompound(r.id) || r.compound || null, xbrief: briefs[r.id] || null }));
const chunks = [];
for (let i = 0; i < rows.length; i += 12) chunks.push(rows.slice(i, i + 12));

const pieces = []; // {name, records}
chunks.forEach((c, n) => {
  const num = String(n + 1).padStart(2, "0");
  if (n + 1 === 7) {
    const half = Math.ceil(c.length / 2), a = c.slice(0, half), b = c.slice(half);
    const t = Math.ceil(a.length / 3);
    pieces.push({ name: `chunk-07a1`, records: a.slice(0, t) });
    pieces.push({ name: `chunk-07a2`, records: a.slice(t, 2 * t) });
    pieces.push({ name: `chunk-07a3`, records: a.slice(2 * t) });
    pieces.push({ name: `chunk-07b`, records: b });
  } else {
    const half = Math.ceil(c.length / 2);
    pieces.push({ name: `chunk-${num}a`, records: c.slice(0, half) });
    pieces.push({ name: `chunk-${num}b`, records: c.slice(half) });
  }
});
let sz = 0;
for (const p of pieces) {
  const f = path.join(outDir, p.name + ".json");
  fs.writeFileSync(f, JSON.stringify({ rubric: "pathways/rank/RUBRIC-v2.md", graph: true, piece: p.name, against: V2.generated, records: p.records }, null, 1));
  const b = fs.statSync(f).size; sz += b;
  console.log(`${p.name}: ${p.records.length} rec, ${(b / 1024).toFixed(0)} KB — ${p.records.map(r => r.id).join(" ")}`);
}
console.log(`${pieces.length} pieces, ${(sz / 1024).toFixed(0)} KB total (v2 includes graph briefs)`);
