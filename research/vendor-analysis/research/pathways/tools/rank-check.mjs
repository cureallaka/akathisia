// Shape-check every ratings-*.json against its chunk: parse, id set, item sanity (s/i/prov).
// Usage: node tools/rank-check.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const RANK = path.join(PW, "rank");
const sub = process.argv[2] || null; // e.g. "ratings-v2" → rank/ratings-v2/ratings-*.json
const SECS = new Set(["acute", "tardive", "withdrawal", "chronic_persistent", "mech", "bio", "human", "inv"]);
const PROV = new Set(["direct", "class", "target", "inferred"]);
for (const f of fs.readdirSync(sub ? path.join(RANK, sub) : RANK).filter(f => /^ratings-.+\.json$/.test(f)).sort()) {
  const suf = f.match(/^ratings-(.+)\.json$/)[1];
  const chunk = JSON.parse(fs.readFileSync(path.join(PW, "rank", suf.endsWith("1") || suf.endsWith("2") || suf.endsWith("3") ? "chunks-v2" : (sub ? "chunks-v2" : "chunks"), `chunk-${suf}.json`), "utf8"));
  const lens = new Map(chunk.records.map(r => [r.id, {
    acute: r.states.acute.findings.length, tardive: r.states.tardive.findings.length,
    withdrawal: r.states.withdrawal.findings.length, chronic_persistent: r.states.chronic_persistent.findings.length,
    mech: r.mech.length, bio: r.bio.length, human: r.human.length, inv: r.inv.length,
  }]));
  let arr;
  try { arr = JSON.parse(fs.readFileSync(sub ? path.join(RANK, sub, f) : path.join(RANK, f), "utf8")); } catch (e) { console.log(`${f}: PARSE FAIL ${e.message}`); continue; }
  const ids = arr.filter(x => x?.id).map(x => x.id);
  const bad = [];
  const want = chunk.records.map(r => r.id);
  for (const id of want) if (!ids.includes(id)) bad.push(`missing ${id}`);
  for (const id of ids) if (!want.includes(id)) bad.push(`extra ${id}`);
  let n = 0;
  for (const r of arr) {
    for (const k of ["acute", "tardive", "withdrawal", "chronic_persistent"]) {
      const st = r.st?.[k] || {};
      for (const side of ["anti", "pro"]) for (const a of (st[side] || [])) {
        n++;
        if (!SECS.has(a.s)) bad.push(`${r.id}/${k} bad section ${a.s}`);
        else {
          const L = lens.get(r.id);
          if (!Number.isInteger(a.i) || a.i < 0 || a.i >= L[a.s]) bad.push(`${r.id}/${k} ${a.s}[${a.i}] out of range (len ${L[a.s]})`);
        }
        if (!PROV.has(a.prov)) bad.push(`${r.id}/${k} bad prov ${a.prov}`);
      }
    }
  }
  console.log(`${f}: ${arr.length} records, ${n} anchors, ${bad.length ? "PROBLEMS: " + bad.slice(0, 6).join("; ") : "OK"}`);
}
