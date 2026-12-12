// Builds the cross-compound akathisia archive page's data (../akathisia-data.js) from the archived
// fifth-turn answers (audit/akathisia-archived/*.json). The t5 akathisia pass was dropped on 2026-10-03
// (its fixed categories force a direction on every compound; an open, neutral question would be needed) —
// the 38 answers collected before that are surfaced as-is, labeled as an archived pass, with no new asks.
//   akathisia.html  reads window.AKATHISIA from this file (plain <script>, works from disk).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");            // pathways/
const ROOT = path.resolve(PW, "..");                                                    // vendor-analysis/
const read = (f, d) => fs.existsSync(path.join(PW, f)) ? JSON.parse(fs.readFileSync(path.join(PW, f), "utf8")) : d;
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };

const items = read("items.json", []);
const byName = new Map(items.map(it => [it.name, it]));
const S3 = read("pass3-state.json", {});
// 2026-10-14: the archived answers are now citation-checked (tools/cite-akathisia-archive.mjs);
// when its output exists, per-record and global cite stats ride along (additive fields; the page
// ignores what it does not read). Existence checks only — not support.
const CITE = read("citations-akathisia-archive.json", null);
const OKSTAT = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);
const DIR = "audit/akathisia-archived";
const files = fs.existsSync(path.join(PW, DIR)) ? fs.readdirSync(path.join(PW, DIR)).filter(f => f.endsWith(".json")) : [];

const out = [];
for (const f of files) {
  let j;
  try { j = JSON.parse(fs.readFileSync(path.join(PW, DIR, f), "utf8")); } catch { continue; }
  const it = byName.get(j.compound) || items.find(i => i.name && j.compound && i.name.toLowerCase() === j.compound.toLowerCase());
  const id = it ? it.id : f.replace(/\.json$/, "");
  const mech = (j.mechanisms || []).filter(x => x && typeof x === "object");
  const bio = (j.biomarkers || []).filter(x => x && typeof x === "object");
  const hum = (j.human_reports || []).filter(x => x && typeof x === "object");
  // the same summary shape akathisia.html's table expects (mech counts, persistent summary, first chains)
  const LIT = new Set(["E1", "E2", "E3", "E4"]);
  const ak = {
    relation: j.relation || null, persistent: j.persistent?.role || null, acute: j.acute?.role || null,
    repurposing: j.repurposing?.verdict || null, confidence: j.confidence || null, grade: j.persistent?.grade || null,
    mech: mech.length, mech_lit: mech.filter(x => LIT.has(x.grade)).length, bio: bio.length,
    human: hum.length, summary: String(j.persistent?.summary || "").slice(0, 280),
    chains: mech.slice(0, 3).map(x => String(x.chain || "").slice(0, 140)),
  };
  out.push({
    id,
    name: j.compound || (it && it.name) || id,
    vendors: it ? it.vendors : [],
    families: it ? it.families : [],
    relation: j.relation || null,
    confidence: j.confidence || null,
    persistent: j.persistent && typeof j.persistent === "object" ? {
      role: j.persistent.role || null, grade: j.persistent.grade || null, inferred: !!j.persistent.inferred, summary: j.persistent.summary || ""
    } : null,
    acute: j.acute && typeof j.acute === "object" ? {
      role: j.acute.role || null, grade: j.acute.grade || null, summary: j.acute.summary || ""
    } : null,
    mechanisms: mech.map(m => ({ chain: m.chain || "", direction: m.direction || null, relevance: m.relevance || null, grade: m.grade || null, inferred: !!m.inferred })),
    biomarkers: bio.map(b => ({ marker: b.marker || "", measure: b.measure || "", rationale: b.rationale || "", grade: b.grade || null })),
    repurposing: j.repurposing && typeof j.repurposing === "object" ? {
      verdict: j.repurposing.verdict || null, rationale: j.repurposing.rationale || "", test: j.repurposing.test || ""
    } : null,
    human_reports: hum.map(h => ({ type: h.type || null, finding: h.finding || "" })),
    ak,
    article_id: (S3[id] && S3[id].t5 && S3[id].t5.article_id) || j._article_id || null,
    done_at: (S3[id] && S3[id].t5 && S3[id].t5.done_at) || null,
    citations_checked: false, // set true below when the cite-check output covers this record
  });
  const ck = CITE && CITE.audits ? CITE.audits[id] : null;
  if (ck) {
    const rows = Object.values(ck).flat();
    const rec = out[out.length - 1];
    rec.citations_checked = rows.length > 0;
    rec.cite = {
      uses: rows.length,
      ok: rows.filter(r => OKSTAT.has(r.status)).length,
      failed: rows.filter(r => !OKSTAT.has(r.status)).length,
      retrieved: rows.filter(r => r.retrieved).length,
    };
  }
}
out.sort((a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: "base" }));

const counts = {};
for (const r of out) counts[r.relation || "unknown"] = (counts[r.relation || "unknown"] || 0) + 1;
const data = {
  generated: new Date().toISOString(),
  source: "archived OpenEvidence t5 akathisia answers (pathways/audit/akathisia-archived/); the pass was dropped 2026-10-03",
  coverage: { asked: out.length, catalog: items.length },
  counts,
  items: out,
};
if (CITE) data.cite_check = {
  checked: new Date(CITE.generated).toISOString(),
  tool: "pathways/tools/cite-akathisia-archive.mjs",
  note: "citation EXISTENCE checks (PubMed/Crossref) with the resolve-cites core; existence is not support",
  uses: Object.values(CITE.audits || {}).flatMap(Object.values).flat().length,
};
writeAtomic(path.join(ROOT, "akathisia-data.js"), "window.AKATHISIA=" + JSON.stringify(data) + ";\n");
console.log(`akathisia archive: ${out.length} answers (${items.length - out.length} of ${items.length} never asked) -> akathisia-data.js`, JSON.stringify(counts));