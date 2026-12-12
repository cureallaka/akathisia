// Build cross-record graph briefs for the v2 (graph-aware) rating pass.
// For each banked record: find sibling records whose mechanism GRAPH shares node keys
// (xref primary_ids or de-prefixed node ids), and quote the sibling's direction-bearing
// text that mentions the shared nodes. Output: rank/graph-briefs.json {id: brief}.
// Zero asks; reads only banked graphs + v2-data rows.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
const src = fs.readFileSync(P("..", "akathisia-v2-data.js"), "utf8");
const V2 = JSON.parse(src.slice(src.indexOf("=") + 1).replace(/;\s*$/, ""));
const ADMIN = new Set(["class", "oral", "iv", "sc", "im", "po", "dose", "adme", "pk", "cmax", "tmax", "halflife", "bioavail", "metabolism", "excretion", "delivers", "administered"]);
const norm = s => String(s || "").toLowerCase().replace(/^n_/, "");
const escRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");

const gkeys = new Map(); // id -> {keys:Set, labels:Map(key->shortLabel)}
for (const r of V2.rows) {
  let g = null;
  for (const d of ["graphs", "graphs2"]) {
    try { g = JSON.parse(fs.readFileSync(P(d, r.id + ".json"), "utf8")); break; } catch {}
  }
  if (!g) continue;
  const keys = new Set(), labels = new Map();
  for (const n of g.nodes || []) {
    const kind = norm(n.id);
    if (ADMIN.has(kind)) continue;
    let key = null, short = null;
    if (n.primary_id && /^(PubChem|UniProt|ChEBI|MONDO|MedDRA|GO|UBERON|CL):/.test(n.primary_id)) { key = n.primary_id; }
    else { key = "id:" + kind; }
    if (!key) continue;
    short = (n.label || "").split(/[(/(]/)[0].trim().slice(0, 30) || n.id;
    keys.add(key); if (!labels.has(key)) labels.set(key, short);
  }
  if (keys.size) gkeys.set(r.id, { keys, labels });
}
console.log(`graphs loaded: ${gkeys.size}/${V2.rows.length} records`);

const rows = Object.fromEntries(V2.rows.map(r => [r.id, r]));
const briefs = {};
let nBriefs = 0, totLines = 0, maxSize = 0;
for (const r of V2.rows) {
  const me = gkeys.get(r.id); if (!me) continue;
  const cands = [];
  for (const [sid, s] of gkeys) {
    if (sid === r.id) continue;
    const shared = [...me.keys].filter(k => s.keys.has(k));
    if (!shared.length) continue;
    const strong = shared.some(k => /^(UniProt|PubChem):/.test(k));
    cands.push({ sid, shared, score: shared.length + (strong ? 2 : 0) });
  }
  cands.sort((a, b) => b.score - a.score);
  const lines = [];
  for (const c of cands.slice(0, 4)) {
    const S = rows[c.sid]; if (!S) continue;
    const toks = new Set();
    for (const k of c.shared) {
      const lb = (me.labels.get(k) || "").replace(/\s*\(.*$/, "");
      for (const w of lb.split(/[^A-Za-z0-9]+/)) if (w.length >= 4 && !/^(receptor|agonist|antagonist|inhibitor|activity|level|chronic|acute|extracellular|dopamine|serotonin|transporter|decreased|increased|neuron|neurons|protein|process|signaling)$/i.test(w)) toks.add(w);
      if (k.startsWith("id:")) toks.add(k.slice(3));
    }
    if (!toks.size) continue;
    const tokRe = new RegExp([...toks].map(escRe).join("|"), "i");
    const pool = [];
    for (const m of S.mech || []) if (m.ch && tokRe.test(m.ch)) pool.push(`mech E${(m.g || "?").replace("E", "")}: ${m.ch}`);
    for (const k of ["acute", "tardive", "withdrawal", "chronic_persistent"])
      for (const f of S.states?.[k]?.findings || []) if (f.f && tokRe.test(f.f)) pool.push(`${k === "acute" ? "acute" : k === "chronic_persistent" ? "chronic" : k} finding E${(f.g || "?").replace("E", "")}: ${f.f}`);
    for (const h of S.human || []) if (h.f && tokRe.test(h.f)) pool.push(`human: ${h.f}`);
    const picked = pool.slice(0, 2);
    for (const p of picked) lines.push(`↔ ${S.name} (shares ${c.shared.length} node${c.shared.length === 1 ? "" : "s"}): ${p.replace(/\s+/g, " ").slice(0, 190)}`);
  }
  if (!lines.length) continue;
  const brief = lines.join("\n");
  briefs[r.id] = brief;
  nBriefs++; totLines += lines.length; maxSize = Math.max(maxSize, brief.length);
}
fs.writeFileSync(P("rank", "graph-briefs.json"), JSON.stringify(briefs, null, 1));
console.log(`briefs: ${nBriefs}/${V2.rows.length} records, ${totLines} lines, max ${maxSize} chars`);
const top = ["ulot", "5ht1a", "sarco", "nebo", "a2a"].filter(id => briefs[id]);
for (const id of top) console.log(`--- ${id} ---\n${briefs[id].slice(0, 500)}`);
