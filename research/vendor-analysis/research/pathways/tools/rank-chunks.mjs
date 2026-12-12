// Split the full-content akathisia-v2-data.js rows into rater chunk files (rank/chunks/chunk-NN.json),
// each record carrying printed `i` indices per ratable section so rater anchors are verifiable.
// Zero OpenEvidence asks; reads only already-banked files.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { assertLegacyRankWritable } from "./legacy-rank-write-guard.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
assertLegacyRankWritable(P(".."), "Legacy chunk builder");
const src = fs.readFileSync(P("..", "akathisia-v2-data.js"), "utf8");
const V2 = JSON.parse(src.slice(src.indexOf("=") + 1).replace(/;\s*$/, ""));
const CHUNK = 12;
const outDir = P("rank", "chunks");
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
// pull the raw compound string (longer, has class-precedent wording) from the banked record itself
const rawCompound = id => { try { return JSON.parse(fs.readFileSync(P("akathisia", id + ".json"), "utf8")).compound || null; } catch { return null; } };

const rows = V2.rows.map(r => ({ ...rec(r), full: rawCompound(r.id) || r.compound || null }));
const chunks = [];
for (let i = 0; i < rows.length; i += CHUNK) chunks.push(rows.slice(i, i + CHUNK));
chunks.forEach((c, n) => {
  const file = `chunk-${String(n + 1).padStart(2, "0")}.json`;
  fs.writeFileSync(path.join(outDir, file), JSON.stringify({ rubric: "pathways/rank/RUBRIC.md", chunk: n + 1, against: V2.generated, records: c }, null, 1));
  console.log(`${file}: ${c.length} records — ${c.map(r => r.id).join(" ")}`);
});
console.log(`total ${rows.length} records in ${chunks.length} chunks (against v2 data ${V2.generated})`);
