// Acceptance check for the akathisia v2.1 probe (AKATHISIA_SCHEMA_V2_REGISTRATION.md, amendment A3). Zero asks.
// Reads akathisia-v2-state.json, akathisia/<id>.json, graphs2/<id>.json, citations-akathisia-v2.json (run
// tools/check-cites.mjs --dir akathisia --out citations-akathisia-v2.json --refs "audit/raw/{id}.ak2.citations.json" --prefix ak~ first)
// and the v1 archive baseline (citations-akathisia-archive.json). Prints each criterion; writes ak2-probe-acceptance.json.
// Criteria 2 and 5 also need a human/model read of the printed claims — the script lists them, it cannot judge support.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { shapeErrors } from "./ak2.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (f, d) => fs.existsSync(path.join(PW, f)) ? JSON.parse(fs.readFileSync(path.join(PW, f), "utf8")) : d;
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const IDS = (process.argv[2] || "seleg,ara290,5ht2c").split(",");
const STATES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const S = read("akathisia-v2-state.json", {});
const AUD = read("citations-akathisia-v2.json", { audits: {} }).audits || {};
const BASE = read("citations-akathisia-archive.json", { audits: {} }).audits || {};
const obj = a => (Array.isArray(a) ? a : []).filter(x => x && typeof x === "object");
const res = {};

// 1 parse + shape on attempt 1
res.c1 = IDS.map(id => ({ id, status: S[id]?.status, attempts: S[id]?.attempts, shape: shapeErrors(read(`akathisia/${id}.json`, null)) }));
res.c1_pass = res.c1.every(x => x.status === "done" && x.attempts === 1 && !x.shape.length);

// 3 node anchoring
res.c3 = IDS.map(id => {
  const r = read(`akathisia/${id}.json`, {}), g = read(`graphs2/${id}.json`, {});
  const ids = new Set([...(g.nodes || []), ...(g.overflow?.nodes || [])].map(n => n.id));
  const used = obj(r.mechanisms).flatMap(m => m.node_ids || []);
  return { id, used: used.length, unresolved: used.filter(x => !ids.has(x)) };
});
res.c3_pass = res.c3.every(x => !x.unresolved.length);

// 4 citations vs the v1 archive baseline
const rate = A => { const rows = Object.values(A).flatMap(o => Object.values(o).flat()); return { uses: rows.length, failed: rows.filter(c => !OK.has(c.status)).length }; };
const probeAud = Object.fromEntries(IDS.map(id => [id, AUD[id] || {}]));
const p = rate(probeAud), b = rate(BASE);
res.c4 = { probe: { ...p, share: p.uses ? +(p.failed / p.uses).toFixed(4) : null }, baseline: { ...b, share: +(b.failed / b.uses).toFixed(4) },
  allowed_failed: Math.floor(p.uses * b.failed / b.uses) + 1, statuses: Object.values(probeAud).flatMap(o => Object.values(o).flat()).reduce((t, c) => (t[c.status] = (t[c.status] || 0) + 1, t), {}) };
res.c4_pass = p.uses > 0 && p.failed <= res.c4.allowed_failed;

// 2 + 5: no state "documented" without a cited finding (mechanical part); list claims for the read
res.c25 = IDS.map(id => {
  const r = read(`akathisia/${id}.json`, {}), st = r.states || {};
  const bad = STATES.filter(k => st[k]?.evidence_status === "documented" && !obj(st[k]?.findings).some(f => obj(f.citations).length || (f.citations || []).length));
  return { id, documented_without_cited_finding: bad,
    states: Object.fromEntries(STATES.map(k => [k, `${st[k]?.evidence_status} (${obj(st[k]?.findings).length})`])),
    inventory: obj(r.eps_inventory).map(x => `${x.condition} [${x.grade}] — ${String(x.what_is_documented || "").slice(0, 200)}`),
    findings: STATES.flatMap(k => obj(st[k]?.findings).map(f => `${k}: [${f.grade}] ${String(f.finding || "").slice(0, 240)} — cites: ${(f.citations || []).map(c => typeof c === "object" ? (c.title || c.id) : c).join(" | ").slice(0, 200)}`)) };
});
res.c25_mechanical_pass = res.c25.every(x => !x.documented_without_cited_finding.length);

// 6 v1 -> v2.1 on 5ht2c (report only)
const v1 = read("audit/akathisia-archived/5ht2c.json", null), v2 = read("akathisia/5ht2c.json", null);
if (v1 && v2) res.c6 = { v1: { relation: v1.relation, persistent: v1.persistent?.role, acute: v1.acute?.role, repurposing: v1.repurposing?.verdict, mechanisms: obj(v1.mechanisms).length, persistent_summary: String(v1.persistent?.summary || "").slice(0, 300) },
  v2: { states: res.c25.find(x => x.id === "5ht2c")?.states, inventory: obj(v2.eps_inventory).length, mechanisms: obj(v2.mechanisms).length, open_questions: obj(v2.open_questions).length } };

fs.writeFileSync(path.join(PW, "ak2-probe-acceptance.json"), JSON.stringify({ generated: new Date().toISOString(), ids: IDS, ...res }, null, 1));
console.log(JSON.stringify(res, null, 1));
console.log(`\nmechanical: c1 ${res.c1_pass ? "PASS" : "FAIL"} · c3 ${res.c3_pass ? "PASS" : "FAIL"} · c4 ${res.c4_pass ? "PASS" : "FAIL"} · c2/c5 mechanical ${res.c25_mechanical_pass ? "PASS" : "FAIL"} (claims listed above still need a read)`);
