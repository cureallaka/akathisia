// Cross-compound table data for the akathisia schema v2.x records (akathisia/<id>.json, tools/ak2.mjs) ->
// ../akathisia-v2-data.js (window.AKATHISIA_V2), read by ../akathisia-v2.html. Zero OpenEvidence asks.
// Full-content export: rows carry every sourced finding with its context, grade (E1–E6), inferred flag and
// citations (compact [id, title, year] arrays), plus the complete eps_inventory, mechanisms, biomarkers,
// human_reports and open_questions — the viewer renders a whole record without re-reading
// pathways/akathisia/<id>.json. No ranking by verdict (there are none in v2.1 or v2.2): rows carry per-state
// evidence status and finding counts, and the citation check (citations-akathisia-v2.json) when it exists —
// existence checks, not support.
// NOTE (2026-10-16): the sealed v3 rank build byte-pinned the 119-row version of this output
// (rank-akathisia-v3.mjs historicalBaseline). That pin was released when the 122 v2.2 records were
// attached and this file was rebuilt at 241 rows (SESSION-REPORT-2026-10-16 Addendum 7); the v3 rank
// must be re-sealed against the live corpus before its --check passes again (maintainer decision).
// Rows carry `ver` (the record's akathisia_version, "2.1" or "2.2") because the two schemas file null
// findings under different statuses. The ⌀ absence reading is still derived client-side in
// akathisia-v2.html with the same rule as tools/negexist-audit.mjs. Rebuild only when banked records change.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const read = (f, d) => fs.existsSync(path.join(PW, f)) ? JSON.parse(fs.readFileSync(path.join(PW, f), "utf8")) : d;
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const STATES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const items = read("items.json", []), byId = new Map(items.map(i => [i.id, i]));
const S = read("akathisia-v2-state.json", {});
const CITE = read("citations-akathisia-v2.json", { audits: {} });
const roll = read("data/eps-rollup.json", { candidates: [] });
const rollById = new Map(roll.candidates.map(c => [c.id, c]));
const obj = a => (Array.isArray(a) ? a : []).filter(x => x && typeof x === "object");
const cites = a => obj(a).map(c => [c.id || null, String(c.title || ""), c.year ?? null]);
const ctx = c => (c && typeof c === "object") ? Object.fromEntries(Object.entries(c).filter(([, v]) => v != null && v !== "")) : null;

const rows = [];
for (const f of fs.readdirSync(path.join(PW, "akathisia")).filter(f => f.endsWith(".json")).sort()) {
  const id = f.replace(/\.json$/, "");
  const r = read(`akathisia/${f}`, null);
  if (!r || !String(r.akathisia_version || "").startsWith("2.")) continue;
  const st = r.states || {};
  const audits = Object.values(CITE.audits?.[id] || {}).flat();
  const uniq = new Map(audits.map(c => [c.id || c.cite || c.claimed_title, c]));
  const mech = obj(r.mechanisms);
  rows.push({
    id, ver: String(r.akathisia_version), name: byId.get(id)?.name || r.compound || id, families: byId.get(id)?.families || [],
    exposure: rollById.get(id)?.exposure || null, buckets: rollById.get(id)?.buckets || [],
    states: Object.fromEntries(STATES.map(k => {
      const fnd = obj(st[k]?.findings);
      return [k, {
        status: st[k]?.evidence_status || null, n: fnd.length,
        findings: fnd.map(x => ({ f: String(x.finding || ""), cx: ctx(x.context), g: x.grade || null,
          inf: !!x.inferred, ci: cites(x.citations),
          ...(typeof x.absence === "boolean" ? { absence: x.absence } : {}) })),
      }];
    })),
    // an inventory entry without a grade is Snow saying "no source located" for that condition: kept, shown as such
    inventory: obj(r.eps_inventory).map(x => ({ c: String(x.condition || ""), w: String(x.what_is_documented || ""),
      st: Array.isArray(x.states) ? x.states : [], g: x.grade || null, inf: !!x.inferred, ci: cites(x.citations) })),
    mech: mech.map(x => ({ ch: String(x.chain || ""), n: Array.isArray(x.node_ids) ? x.node_ids : [],
      st: Array.isArray(x.states) ? x.states : [], g: x.grade || null, inf: !!x.inferred, ci: cites(x.citations) })),
    nMech: mech.length, nMechLit: mech.filter(x => ["E1", "E2", "E3", "E4"].includes(x.grade)).length,
    bio: obj(r.biomarkers).map(x => ({ m: String(x.marker || ""), ms: String(x.measure || ""), r: String(x.rationale || ""), g: x.grade || null, ci: cites(x.citations) })),
    human: obj(r.human_reports).map(x => ({ t: String(x.type || ""), f: String(x.finding || ""), ci: cites(x.citations) })),
    open: obj(r.open_questions).map(x => ({ q: String(x.question || ""), s: String(x.study_that_would_answer_it || "") })),
    cites: { uses: audits.length, distinct: uniq.size, ok: [...uniq.values()].filter(c => OK.has(c.status)).length, failed: [...uniq.values()].filter(c => !OK.has(c.status)).length },
    article_id: r._article_id || S[id]?.article_id || null, asked_at: S[id]?.asked_at || null, attempts: S[id]?.attempts || null,
    summary: String(r._summary || ""),
  });
}
const failed = Object.entries(S).filter(([, s]) => !["done", "truncated", "pending", "running"].includes(s.status)).map(([id, s]) => ({ id, name: byId.get(id)?.name || id, status: s.status, attempts: s.attempts }));
const out = { generated: new Date().toISOString(), schema: [...new Set(rows.map(r => r.ver))].sort().join("+"), n: rows.length, candidates: roll.candidates.length, failed, rows };
writeAtomic(path.join(PW, "..", "akathisia-v2-data.js"), "window.AKATHISIA_V2=" + JSON.stringify(out) + ";\n");
const kb = Math.round(fs.statSync(path.join(PW, "..", "akathisia-v2-data.js")).size / 1024);
console.log(`akathisia-v2-data.js: ${rows.length} v2 records (${failed.length} failed asks listed), full content, ${kb} KB`);
