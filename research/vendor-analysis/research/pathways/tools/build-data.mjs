// Builds the viewer's data from items.json, graphs/ (first pass), graphs2/ (with second-pass patches),
// the citation audits and the batch states. Plain <script> includes, so pathways.html works from disk:
//   data/index.js     window.PATHWAYS = {generated, counts, items, search}   (PATHWAYS_<FOLDER> for a PATHWAYS_ROOT set)
//   data/c/<id>.js    window.PATHWAYS_G[id] = {base, merged}   (loaded when the compound is opened)
import fs from "node:fs";
import path from "node:path";
import { validate, normalize, EDGE_TYPES } from "./parse.mjs";
import { citationSites } from "./cite-keys.mjs";
import { HOME, ROOT } from "./pathways-root.mjs";

const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]); // mirrors resolve-cites.mjs

const P = (...p) => path.join(ROOT, ...p);
const read = (f, d) => fs.existsSync(P(f)) ? JSON.parse(fs.readFileSync(P(f), "utf8")) : d;
const items = read("items.json", []);
const audit = read("citations-audit.json", {}), audit2 = read("citations-audit2.json", {});
// akathisia schema v2.x records (tools/ak2.mjs) are checked by tools/check-cites.mjs --dir akathisia --prefix ak~
const auditAk2 = read("citations-akathisia-v2.json", { audits: {} }).audits || {};
const state = read("state.json", {}), state2 = read("pass2-state.json", {});
const counts = { ready: 0, pending: 0, failed: 0, pass2: 0, final: 0, akathisia: 0 };
const search = {};
// condition/effect vocabulary per compound: labels of the nodes a condition search should match
// (indications, adverse effects, clinical effects, phenotypes — the vocabulary conditions live in).
const TERM_KINDS = new Set(["indication", "adverse_effect", "clinical_effect", "phenotype"]);
const terms = {};
fs.mkdirSync(P("data", "c"), { recursive: true });

// write-then-rename, so a viewer opened mid-refresh never loads half a file. Windows: a file held
// open by a viewer (Chrome on a file:// page, an AV scan) often allows write-share but not
// delete-share, which makes rename-replacement fail with EPERM even though overwriting the bytes
// is fine — so after a few short rename retries (transient scanner locks), fall back to a direct
// overwrite of the destination with the same bytes and drop the tmp (2026-10-16, batch integration:
// data/c/5ht1a.js was held open this way through two failed builds).
const writeAtomic = (f, s) => {
  fs.writeFileSync(f + ".tmp", s);
  for (let i = 0; i < 5; i++) {
    try { fs.renameSync(f + ".tmp", f); return; }
    catch (e) {
      const retryable = e.code === "EPERM" || e.code === "EACCES";
      if (!retryable || i === 4) {
        // same bytes, non-atomic on this one file only (viewer already holds it open anyway)
        fs.writeFileSync(f, s);
        try { fs.rmSync(f + ".tmp", { force: true }); } catch {}
        if (!retryable) throw e;
        return;
      }
      Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 250);
    }
  }
};

function prepare(g, au, id) {
  const { errs, warns } = validate(g);
  const edges = [...(g.edges || []), ...(g.overflow?.edges || [])];
  for (const e of edges) {
    // types with a fixed direction override a contradictory sign (e.g. "treats" given as +1)
    const fixed = EDGE_TYPES[e.type];
    if (fixed === 1 || fixed === -1) e.sign = fixed;
    if (!e.evidence || typeof e.evidence !== "object") e.evidence = e.evidence ? { notes: String(e.evidence) } : {};
    const ev = e.evidence;
    const checks = au[e.id] || [];
    ev.cite_audit = checks;
    ev.cite_ok = checks.length ? checks.some(c => OK.has(c.status)) : null; // false: every citation failed -> unverified
  }
  // citations given with second-pass revisions and retractions
  for (const el of [...edges, ...(g.nodes || []), ...(g.overflow?.nodes || [])]) {
    (el._rev || []).forEach((r, k) => { r.cite_audit = au[`${el.id}~rev${k}`] || []; });
    if (el._retracted) el._retracted.cite_audit = au[`${el.id}~ret`] || [];
  }
  // akathisia-relevance record: same keys as resolve-cites.mjs
  const ak = g.akathisia;
  if (ak && String(ak.akathisia_version || "").startsWith("2.")) {
    for (const { key, obj } of citationSites(ak, "ak~")) {
      obj.cite_audit = (auditAk2[id] || {})[key] || [];
      obj.cite_ok = obj.cite_audit.length ? obj.cite_audit.some(c => OK.has(c.status)) : null;
    }
  } else if (ak) {
    const okOf = a => a.length ? a.some(c => OK.has(c.status)) : null;
    for (const [k, part] of [["persistent", ak.persistent], ["acute", ak.acute]]) if (part) { part.cite_audit = au[`ak~${k}`] || []; part.cite_ok = okOf(part.cite_audit); }
    for (const [list, pre] of [[ak.mechanisms, "mech"], [ak.biomarkers, "bio"], [ak.human_reports, "hum"]])
      (list || []).forEach((x, k) => { if (x && typeof x === "object") { x.cite_audit = au[`ak~${pre}${k}`] || []; x.cite_ok = okOf(x.cite_audit); } });
  }
  g.validation = { errors: errs, warnings: warns };
  return g;
}
// one line per compound for the cross-compound akathisia table
function akSummary(ak) {
  if (!ak) return null;
  if (String(ak.akathisia_version || "").startsWith("2.")) { // v2.x: per-state evidence status, no verdicts
    const obj = a => (Array.isArray(a) ? a : []).filter(x => x && typeof x === "object");
    const st = ak.states || {};
    return { version: ak.akathisia_version, states: Object.fromEntries(["acute", "tardive", "withdrawal", "chronic_persistent"].map(k => [k, { status: st[k]?.evidence_status || null, findings: obj(st[k]?.findings).length }])),
      inventory: obj(ak.eps_inventory).map(x => String(x.condition || "").slice(0, 60)), mech: obj(ak.mechanisms).length,
      mech_lit: obj(ak.mechanisms).filter(x => ["E1", "E2", "E3", "E4"].includes(x.grade)).length, bio: obj(ak.biomarkers).length, human: obj(ak.human_reports).length, open: obj(ak.open_questions).length };
  }
  const mech = (ak.mechanisms || []).filter(x => x && typeof x === "object");
  return {
    relation: ak.relation || null, persistent: ak.persistent?.role || null, acute: ak.acute?.role || null,
    repurposing: ak.repurposing?.verdict || null, confidence: ak.confidence || null, grade: ak.persistent?.grade || null,
    mech: mech.length, mech_lit: mech.filter(x => ["E1", "E2", "E3", "E4"].includes(x.grade)).length, bio: (ak.biomarkers || []).length,
    human: (ak.human_reports || []).length, summary: String(ak.persistent?.summary || "").slice(0, 280),
    chains: mech.slice(0, 3).map(x => String(x.chain || "").slice(0, 140)),
  };
}

for (const it of items) {
  const st = state[it.id] || {}, s2 = state2[it.id] || {};
  it.article_id = st.article_id || null;
  const f = P("graphs", `${it.id}.json`);
  if (!fs.existsSync(f)) {
    it.graph = ["parse_failed", "ask_failed", "error", "failed"].includes(st.status) ? "failed" : "pending";
    counts[it.graph]++;
    continue;
  }
  const base = prepare(normalize(JSON.parse(fs.readFileSync(f, "utf8"))), audit[it.id] || {}, it.id);
  base.provenance = { article_id: st.article_id || null, asked_at: st.asked_at || null, done_at: st.done_at || null, model: "OpenEvidence Snow" };
  const f2 = P("graphs2", `${it.id}.json`);
  let merged = null;
  if (fs.existsSync(f2)) {
    merged = prepare(JSON.parse(fs.readFileSync(f2, "utf8")), audit2[it.id] || {}, it.id);
    merged.provenance = base.provenance;
  }
  it.graph = "ready";
  it.partial = !!base._truncated;
  // second-pass status for the list: done once both turns (or the audit alone, when the sweep found nothing) are in
  const t3needed = s2.sweep?.status === "done" && (s2.sweep.listed || []).length > 0;
  const fin = t => ["done", "truncated"].includes(s2[t]?.status);
  it.p2 = merged ? { done: fin("t2") && (!t3needed ? s2.sweep?.status === "done" : fin("t3")), turns: merged.pass2.turns.map(t => t.turn),
    add: merged.pass2.turns.reduce((s, t) => s + t.counts.add_edges, 0), rev: merged.pass2.turns.reduce((s, t) => s + t.counts.revise, 0),
    ret: merged.pass2.turns.reduce((s, t) => s + t.counts.retract, 0) } : null;
  if (it.p2?.done) counts.pass2++;
  it.final = !!merged?.pass2?.turns?.some(t => t.turn === "t4");
  it.ak = akSummary(merged?.akathisia);
  if (it.final) counts.final++;
  if (it.ak) counts.akathisia++;
  counts.ready++;
  const g = merged || base;
  search[it.id] = [...(g.nodes || []), ...(g.overflow?.nodes || [])].map(n => n.label).join(" | ").toLowerCase();
  terms[it.id] = [...(g.nodes || []), ...(g.overflow?.nodes || [])].filter(n => TERM_KINDS.has(n.kind)).map(n => n.label).join(" | ").toLowerCase();
  writeAtomic(P("data", "c", `${it.id}.js`), `(window.PATHWAYS_G=window.PATHWAYS_G||{})[${JSON.stringify(it.id)}]=` + JSON.stringify({ base, merged }) + ";\n");
}

const out = { generated: new Date().toISOString(), counts, items, search };
// another item set (PATHWAYS_ROOT, e.g. pathways/watchlist) publishes its index as window.PATHWAYS_<FOLDER>, so
// pathways.html can load it beside the catalog's
const GLOBAL = ROOT === HOME ? "PATHWAYS" : "PATHWAYS_" + path.basename(ROOT).toUpperCase().replace(/\W/g, "_");
writeAtomic(P("data", "index.js"), `window.${GLOBAL}=` + JSON.stringify(out) + ";\n");
// the vendor map deep-searches this file (optional include; the map works without it); catalog items only
if (ROOT === HOME) writeAtomic(P("data", "terms.js"), "window.PATHWAYS_TERMS=" + JSON.stringify(terms) + ";\n");
if (fs.existsSync(P("data.js"))) fs.unlinkSync(P("data.js")); // superseded by data/
const size = fs.readdirSync(P("data", "c")).reduce((s, f) => s + fs.statSync(P("data", "c", f)).size, 0);
console.log("data:", JSON.stringify(counts), `index ${(fs.statSync(P("data", "index.js")).size / 1024).toFixed(0)} KB, per-compound ${(size / 1024 / 1024).toFixed(1)} MB total`);
