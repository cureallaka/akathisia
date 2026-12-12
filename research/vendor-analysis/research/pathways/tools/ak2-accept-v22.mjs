// Acceptance check for the akathisia v2.2 probe (AKATHISIA_SCHEMA_V2_REGISTRATION.md, Amendment v2.2).
// Zero asks. Tagged side-car paths only: akathisia-v22-state.json, akathisia-v22/<id>.json,
// citations-akathisia-v22.json (run tools/check-cites.mjs --dir akathisia-v22 --out citations-akathisia-v22.json
// --refs "audit/raw/v22/{id}.ak2.citations.json" --prefix ak22~ first). The banked v2.1 corpus is only READ
// (baseline + the c6 comparator). Writes ak2-v22-probe-acceptance.json.
// Criteria 2/c2 and 5 still need a human/model read of the printed claims — the script lists them.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { shapeErrors } from "./ak2.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (f, d) => fs.existsSync(path.join(PW, f)) ? JSON.parse(fs.readFileSync(path.join(PW, f), "utf8")) : d;
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const IDS = (process.argv[2] || "seleg,ara290,5ht2c").split(",");
const STATES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const NULLISH = /no|not|none|without|fail|absent|lack|null|unchanged|did not|does not|zero/i;
const S = read("akathisia-v22-state.json", {});
const AUD = read("citations-akathisia-v22.json", { audits: {} }).audits || {};
const BASE = read("citations-akathisia-archive.json", { audits: {} }).audits || {};
const obj = a => (Array.isArray(a) ? a : []).filter(x => x && typeof x === "object");
const rec = id => read(`akathisia-v22/${id}.json`, null);
const res = {};

// c1 parse + shape on attempt 1
res.c1 = IDS.map(id => ({ id, status: S[id]?.status, attempts: S[id]?.attempts, shape: shapeErrors(rec(id)) }));
res.c1_pass = res.c1.every(x => x.status === "done" && x.attempts === 1 && !x.shape.length);

// c3 node anchoring
res.c3 = IDS.map(id => {
  const r = rec(id) || {}, g = read(`graphs2/${id}.json`, {});
  const ids = new Set([...(g.nodes || []), ...(g.overflow?.nodes || [])].map(n => n.id));
  const used = obj(r.mechanisms).flatMap(m => m.node_ids || []);
  return { id, used: used.length, unresolved: used.filter(x => !ids.has(x)) };
});
res.c3_pass = res.c3.every(x => !x.unresolved.length);

// c4 citations vs the v1 archive baseline
const rate = A => { const rows = Object.values(A).flatMap(o => Object.values(o).flat()); return { uses: rows.length, failed: rows.filter(c => !OK.has(c.status)).length }; };
const probeAud = Object.fromEntries(IDS.map(id => [id, AUD[id] || {}]));
const p = rate(probeAud), b = rate(BASE);
res.c4 = { probe: { ...p, share: p.uses ? +(p.failed / p.uses).toFixed(4) : null }, baseline: { ...b, share: +(b.failed / b.uses).toFixed(4) },
  allowed_failed: Math.floor(p.uses * b.failed / b.uses) + 1, statuses: Object.values(probeAud).flatMap(o => Object.values(o).flat()).reduce((t, c) => (t[c.status] = (t[c.status] || 0) + 1, t), {}) };
res.c4_pass = p.uses > 0 && p.failed <= res.c4.allowed_failed;

// v2.2 negative-existence criteria (Amendment v2.2 acceptance item 2)
res.v22 = IDS.map(id => {
  const r = rec(id) || {}, st = r.states || {};
  const snf_no_cited_null = [], ns_with_findings = [], non_null_under_negative = [], absence_misuse = [];
  for (const k of STATES) {
    const x = st[k] || {}, finds = obj(x.findings);
    if (x.evidence_status === "studied_not_found") {
      if (!finds.some(f => (obj(f.citations).length) && (NULLISH.test(String(f.finding || "")) || f.absence === true)))
        snf_no_cited_null.push(k);
      for (const f of finds) if (!NULLISH.test(String(f.finding || "")) && f.absence !== true) non_null_under_negative.push(`${k}: ${String(f.finding || "").slice(0, 140)}`);
    }
    if (x.evidence_status === "not_studied" && finds.length) ns_with_findings.push(`${k} (${finds.length})`);
    for (const f of finds) if (f.absence === true && !NULLISH.test(String(f.finding || ""))) absence_misuse.push(`${k}: ${String(f.finding || "").slice(0, 140)}`);
  }
  return { id, snf_no_cited_null, ns_with_findings, non_null_under_negative, absence_misuse,
    states: Object.fromEntries(STATES.map(k => [k, `${st[k]?.evidence_status} (${obj(st[k]?.findings).length})`])) };
});
res.v22_pass = res.v22.every(x => !x.snf_no_cited_null.length && !x.ns_with_findings.length && !x.non_null_under_negative.length && !x.absence_misuse.length);

// c2/c5 mechanical part + the claims listed for the human read
res.c25 = IDS.map(id => {
  const r = rec(id) || {}, st = r.states || {};
  const bad = STATES.filter(k => st[k]?.evidence_status === "documented" && !obj(st[k]?.findings).some(f => obj(f.citations).length || (f.citations || []).length));
  return { id, documented_without_cited_finding: bad,
    states: Object.fromEntries(STATES.map(k => [k, `${st[k]?.evidence_status} (${obj(st[k]?.findings).length})`])),
    inventory: obj(r.eps_inventory).map(x => `${x.condition} [${x.grade}] — ${String(x.what_is_documented || "").slice(0, 200)}`),
    findings: STATES.flatMap(k => obj(st[k]?.findings).map(f => `${k}: [${f.grade}${f.absence === true ? "·absence" : ""}] ${String(f.finding || "").slice(0, 240)} — cites: ${(f.citations || []).map(c => typeof c === "object" ? (c.title || c.id) : c).join(" | ").slice(0, 200)}`)),
    open_questions: obj(r.open_questions).map(x => String(x.question || "").slice(0, 200)) };
});
res.c25_mechanical_pass = res.c25.every(x => !x.documented_without_cited_finding.length);

// c6 comparator: banked v2.1 vs the v2.2 probe record (report only)
res.c6 = IDS.map(id => {
  const v21 = read(`akathisia/${id}.json`, null), v22 = rec(id);
  if (!v21 || !v22) return { id, note: "missing record for comparison" };
  return { id,
    v21: { states: Object.fromEntries(STATES.map(k => [k, `${v21.states?.[k]?.evidence_status} (${obj(v21.states?.[k]?.findings).length})`])), mechanisms: obj(v21.mechanisms).length, open_questions: obj(v21.open_questions).length },
    v22: { states: res.v22.find(x => x.id === id)?.states, mechanisms: obj(v22.mechanisms).length, open_questions: obj(v22.open_questions).length } };
});

fs.writeFileSync(path.join(PW, "ak2-v22-probe-acceptance.json"), JSON.stringify({ generated: new Date().toISOString(), ids: IDS, ...res }, null, 1));
console.log(JSON.stringify(res, null, 1));
console.log(`\nmechanical: c1 ${res.c1_pass ? "PASS" : "FAIL"} · c3 ${res.c3_pass ? "PASS" : "FAIL"} · c4 ${res.c4_pass ? "PASS" : "FAIL"} · v2.2 negexist ${res.v22_pass ? "PASS" : "FAIL"} · c2/c5 mechanical ${res.c25_mechanical_pass ? "PASS" : "FAIL"} (claims above still need a read)`);
