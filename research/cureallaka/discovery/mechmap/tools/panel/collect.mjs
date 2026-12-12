// collect.mjs -- turn P0 verdict tables into the registry files (HANDOFF-2026-10-04 P6-P11). Generated, never
// typed (rule 8); no text is read except ids and enums; every registry edit is a targeted replacement that
// keeps the file's own layout, and is re-parsed and checked before it is written.
//
//   node discovery/mechmap/tools/panel/collect.mjs bridge      # runs/P0/bridge-{sources,review} -> registry/bridge-v1.json
//   node discovery/mechmap/tools/panel/collect.mjs anchors     # runs/P0/anchors -> registry/c-anchors-v1.jsonl
//   node discovery/mechmap/tools/panel/collect.mjs newdrugs    # runs/P0/incidence -> registry/newdrugs-v1.jsonl, controls-v1.json cause_side
//   node discovery/mechmap/tools/panel/collect.mjs occupancy   # runs/P0/occupancy -> registry/occupancy-sources-v1.jsonl
//   node discovery/mechmap/tools/panel/collect.mjs engagement  # registry/engagement-sources-v1.json pointers + sha256
// add --check to compare with the files on disk instead of writing (exit 1 when stale); --root <dir> is a test hook.
import fs from "node:fs";
import path from "node:path";
import * as L from "./lib.mjs";
import { readJSON, readJSONL, fileSha256 } from "./lib.mjs";
import { aggregateDrug } from "./v2lib.mjs";

const CHECK = process.argv.includes("--check");
// --root <dir>: test hook -- read and write <dir>/registry, <dir>/work/items and <dir>/runs/P0 instead of MM's
const rootArg = (() => { const i = process.argv.indexOf("--root"); return i >= 0 ? path.resolve(process.argv[i + 1]) : null; })();
const REGISTRY = rootArg ? path.join(rootArg, "registry") : L.REGISTRY;
const ITEMS_DIR = rootArg ? path.join(rootArg, "work", "items") : L.ITEMS_DIR;
const RUNS = rootArg ? path.join(rootArg, "runs", "P0") : L.RUNS;
const stale = [];
function emit(file, text) {
  const old = fs.existsSync(file) ? fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n") : null;
  if (CHECK) { if (old !== text) stale.push(path.basename(file)); return; }
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, text);
}
const jsonl = (rows) => rows.map((r) => JSON.stringify(sortKeys(r))).join("\n") + (rows.length ? "\n" : "");
const sortKeys = (v) => (Array.isArray(v) ? v.map(sortKeys) : v && typeof v === "object" ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, sortKeys(v[k])])) : v);
const pretty = (o) => JSON.stringify(o, null, 2) + "\n";
const verdicts = (name) => {
  const f = path.join(RUNS, name, "verdicts.jsonl");
  if (!fs.existsSync(f)) throw new Error(`missing ${path.relative(RUNS, f)}`);
  const m = new Map();
  for (const r of readJSONL(f)) m.set(r.item_id, r);
  return m;
};
const itemIndex = (name) => readJSONL(path.join(ITEMS_DIR, `${name}.jsonl`)).map((i) => ({ item_id: i.item_id, group: i.group, order: i.order, pmid: i.pmid, published: i.published ?? null }));
function requireComplete(items, rows, label) {
  const missing = items.filter((i) => !rows.has(i.item_id));
  if (missing.length) throw new Error(`${label}: ${missing.length} item(s) without a verdict row`);
}
// Group mode (stop at first CLEARED): a group is complete when it has a CLEARED row or rows for all its items.
function groupOutcome(items, rows) {
  const sorted = items.slice().sort((a, b) => a.order - b.order);
  for (const it of sorted) {
    const r = rows.get(it.item_id);
    if (!r) return { complete: false };
    if (r.final_state === "CLEARED") return { complete: true, cleared: it, row: r, judged: sorted.indexOf(it) + 1 };
  }
  return { complete: true, cleared: null, judged: sorted.length };
}
const byGroup = (items) => { const g = new Map(); for (const i of items) { if (!g.has(i.group)) g.set(i.group, []); g.get(i.group).push(i); } return g; };

// ---------------- bridge (P6) ----------------
// Each mapping / endpoint is one line ending in its "sources" (and "review") fields; replace that tail
// in place (idempotent), leaving the rest of the line and the file's layout untouched.
function setTail(text, construct, tail) {
  const lines = text.split("\n");
  const i = lines.findIndex((l) => l.includes(`"construct": "${construct}"`));
  const re = /"sources": .*\}(,?)\s*$/;
  if (i < 0 || !re.test(lines[i])) throw new Error(`bridge-v1.json: no line for ${construct}`);
  lines[i] = lines[i].replace(re, (m0, comma) => `${tail}}${comma}`);
  return lines.join("\n");
}
function bridge() {
  const file = path.join(REGISTRY, "bridge-v1.json");
  let text = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n");
  const b = JSON.parse(text);
  const srcItems = itemIndex("bridge-sources"), revItems = itemIndex("bridge-review");
  const srcRows = verdicts("bridge-sources"), revRows = verdicts("bridge-review");
  requireComplete(srcItems, srcRows, "bridge-sources"); requireComplete(revItems, revRows, "bridge-review");
  const groups = byGroup(srcItems);
  const sourcesOf = (cid) => {
    const its = (groups.get(cid) ?? []).slice().sort((a, b) => a.order - b.order);
    const cleared = its.filter((i) => srcRows.get(i.item_id).final_state === "CLEARED").slice(0, 3).map((i) => String(i.pmid));
    return cleared.length ? cleared : "SEARCHED_NOT_FOUND";
  };
  const summary = { constructs: {}, mappings: {} };
  const revByGroup = new Map(revItems.map((i) => [i.group, revRows.get(i.item_id)]));
  for (const ct of b.c_terms) for (const mk of Object.keys(ct.mappings).sort()) {
    const m = ct.mappings[mk];
    const sources = sourcesOf(m.construct);
    const review = revByGroup.get(`${ct.c_term}/${mk}`)?.final_state;
    if (!review) throw new Error(`no review row for ${ct.c_term} ${mk}`);
    const unusable = sources === "SEARCHED_NOT_FOUND" || review !== "CLEARED";
    text = setTail(text, m.construct, `"sources": ${JSON.stringify(sources)}, "review": "${review}"${unusable ? ', "unusable": true' : ""}`);
    summary.constructs[m.construct] = { judged: (groups.get(m.construct) ?? []).length, sources };
    summary.mappings[`${ct.c_term}/${mk}`] = { construct: m.construct, review, unusable };
  }
  for (const ep of b.separability_endpoints) {
    const sources = sourcesOf(ep.construct);
    text = setTail(text, ep.construct, `"sources": ${JSON.stringify(sources)}`);
    summary.constructs[ep.construct] = { judged: (groups.get(ep.construct) ?? []).length, sources };
  }
  text = text.replace(/"status": "DRAFT \(P0\)\. Constructs and definitions drafted; construct sources OPEN; panel mapping review OPEN;/,
    '"status": "DRAFT (P0). Constructs and definitions drafted; construct sources and panel mapping review recorded by HANDOFF-2026-10-04 T4 (runs/P0/bridge-sources, runs/P0/bridge-review);');
  const after = JSON.parse(text);
  for (const ct of after.c_terms) for (const m of Object.values(ct.mappings)) if (m.sources === "OPEN" || m.review === "OPEN") throw new Error("bridge edit incomplete");
  for (const ep of after.separability_endpoints) if (ep.sources === "OPEN") throw new Error("bridge edit incomplete");
  emit(file, text);
  emit(path.join(RUNS, "bridge", "summary.json"), pretty(sortKeys(summary)));
  return { constructs_with_sources: Object.values(summary.constructs).filter((c) => c.sources !== "SEARCHED_NOT_FOUND").length,
    mappings_cleared: Object.values(summary.mappings).filter((m) => m.review === "CLEARED").length,
    mappings_unusable: Object.values(summary.mappings).filter((m) => m.unusable).length };
}

// ---------------- anchors (P7) ----------------
function anchors() {
  const facts = readJSONL(path.join(REGISTRY, "c-facts-v1.jsonl")).filter((f) => ["DRUG", "CHEMICAL"].includes(f.perturbation.kind));
  const items = itemIndex("anchors"), rows = verdicts("anchors");
  const groups = byGroup(items);
  const lines = [], summary = {};
  for (const f of facts.slice().sort((a, b) => (a.fact_id < b.fact_id ? -1 : 1))) {
    const g = groups.get(f.fact_id) ?? [];
    const o = g.length ? groupOutcome(g, rows) : { complete: true, cleared: null, judged: 0 };
    if (!o.complete) throw new Error(`anchors: group ${f.fact_id} is incomplete`);
    if (o.cleared) lines.push({ fact_id: f.fact_id, pmid: String(o.cleared.pmid), published: o.cleared.published, basis: o.row.basis ?? null, panel_state: "CLEARED", quote_sha256: o.row.quote_sha256 ?? null });
    else lines.push({ fact_id: f.fact_id, pmid: null, published: null, basis: null, panel_state: "NOT_FOUND", quote_sha256: null });
    summary[f.fact_id] = { candidates: g.length, judged: o.judged, state: o.cleared ? "CLEARED" : "NOT_FOUND" };
  }
  emit(path.join(REGISTRY, "c-anchors-v1.jsonl"), jsonl(lines));
  emit(path.join(RUNS, "anchors", "summary.json"), pretty(sortKeys(summary)));
  return { facts: lines.length, cleared: lines.filter((l) => l.panel_state === "CLEARED").length, not_found: lines.filter((l) => l.panel_state === "NOT_FOUND").length };
}

// ---------------- new drugs and cause-side controls (P8-P10, P9) ----------------
function newdrugs() {
  const universe = readJSON(path.join(REGISTRY, "drug-universe-v1.json"));
  const retr = readJSON(path.join(RUNS, "newdrugs", "retrieval.json"));
  const items = itemIndex("incidence"), rows = verdicts("incidence");
  requireComplete(items, rows, "incidence");
  const groups = byGroup(items);
  const agg = {}, newLines = [], controls = [];
  for (const d of universe.drugs) {
    const r = retr.drugs[d.chembl];
    if (!r) throw new Error(`no retrieval record for ${d.chembl}`);
    const papers = (groups.get(d.chembl) ?? []).slice().sort((a, b) => a.order - b.order).map((i) => {
      const v = rows.get(i.item_id);
      return { pmid: String(i.pmid), design: v.design ?? null, class: v.class ?? null, panel_state: v.final_state, quote_sha256: v.quote_sha256 ?? null };
    });
    const dated = r.first_trial !== "NO_TRIAL_RECORD";
    const verdict = dated ? aggregateDrug(papers.map((p) => ({ final_state: p.panel_state, class: p.class, design: p.design }))) : null;
    agg[d.chembl] = { label: d.label, first_trial: r.first_trial, new_for: r.new_for, papers: papers.length,
      cleared: papers.filter((p) => p.panel_state === "CLEARED").length, verdict: verdict ?? "NOT_ASSESSED_NO_TRIAL_RECORD" };
    if (r.new_for.length) newLines.push({ chembl: d.chembl, label: d.label, first_trial: r.first_trial, new_for: r.new_for, evidence: papers, verdict });
    if (dated && r.first_trial < "2011-01-01" && verdict === "NOT_ELEVATED" && !r.new_for.includes("2011-01-01"))
      controls.push({ chembl: d.chembl, label: d.label, first_trial: r.first_trial, new_for: r.new_for,
        evidence_pmids: papers.filter((p) => p.panel_state === "CLEARED").map((p) => p.pmid) });
  }
  emit(path.join(REGISTRY, "newdrugs-v1.jsonl"), jsonl(newLines));
  emit(path.join(RUNS, "newdrugs", "aggregates.json"), pretty(sortKeys({ schema: "mechmap/p0-incidence-aggregates/v1", rule: "P10 over CLEARED papers", drugs: agg })));
  const cfile = path.join(REGISTRY, "controls-v1.json");
  const c = JSON.parse(fs.readFileSync(cfile, "utf8"));
  c.cause_side = {
    status: "DERIVED (HANDOFF-2026-10-04 P9, T5)",
    rule: c.cause_side.rule,
    standing: c.cause_side.standing,
    derivation: "universe drugs (registry/drug-universe-v1.json) whose first-trial date is before 2011-01-01 and whose P10 aggregate over CLEARED incidence-check papers is NOT_ELEVATED; new_for lists any earlier cutoff at which the drug is also new (a time-slice run at that cutoff must not use it as a control)",
    drugs: controls,
  };
  emit(cfile, pretty(c));
  const cuts = retr.cutoffs;
  return { new_per_cutoff: Object.fromEntries(cuts.map((x) => [x, newLines.filter((l) => l.new_for.includes(x)).length])),
    new_verdicts: newLines.reduce((o, l) => ((o[l.verdict] = (o[l.verdict] ?? 0) + 1), o), {}), controls: controls.length,
    controls_also_new_2006: controls.filter((x) => x.new_for.length).length };
}

// ---------------- occupancy sources (P11.2) ----------------
function occupancy() {
  const items = itemIndex("occupancy"), rows = verdicts("occupancy");
  requireComplete(items, rows, "occupancy");
  const lines = items.slice().sort((a, b) => (a.group < b.group ? -1 : a.group > b.group ? 1 : a.order - b.order)).map((i) => {
    const v = rows.get(i.item_id);
    return { chembl: i.group, pmid: String(i.pmid), targets: v.targets ?? [], panel_state: v.final_state, quote_sha256: v.quote_sha256 ?? null };
  });
  emit(path.join(REGISTRY, "occupancy-sources-v1.jsonl"), jsonl(lines));
  return { lines: lines.length, cleared: lines.filter((l) => l.panel_state === "CLEARED").length,
    drugs_with_cleared: new Set(lines.filter((l) => l.panel_state === "CLEARED").map((l) => l.chembl)).size };
}

// ---------------- engagement-sources pointers (P11, last step) ----------------
function engagement() {
  const file = path.join(REGISTRY, "engagement-sources-v1.json");
  let text = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n");
  const universe = readJSON(path.join(REGISTRY, "drug-universe-v1.json"));
  const rel = (f) => "registry/" + path.basename(f);
  const ptr = (f, extra = {}) => ({ file: rel(f), sha256: fileSha256(f), ...extra });
  const block = {
    affinity: ptr(path.join(REGISTRY, "affinity-v1.jsonl"), { chembl_release: universe.chembl_release, rule: "P11.1: ChEMBL Ki/Kd, human targets, pchembl not null; one line per drug x target" }),
    occupancy_sources: ptr(path.join(REGISTRY, "occupancy-sources-v1.jsonl"), { rule: "P11.2: PET/SPECT occupancy papers routed B, judged with prompts/occupancy-v1.txt; values are extracted in phase P2" }),
    label_sources: fs.existsSync(path.join(REGISTRY, "label-sources-v1.jsonl")) ? ptr(path.join(REGISTRY, "label-sources-v1.jsonl")) : "OPEN (box H1 unticked: openFDA not called)",
    drugs: ptr(path.join(RUNS, "engagement", "drugs.json")),
  };
  block.drugs.file = "runs/P0/engagement/drugs.json";
  const line = `  "p0_sources": ${JSON.stringify(sortKeys(block))},\n`;
  if (text.includes('"p0_sources"')) text = text.replace(/  "p0_sources": .*,\n/, () => line);
  else text = text.replace(/\n  "entries": \[/, () => `\n${line}  "entries": [`);
  text = text.replace(/"status": "DRAFT \(P0\)\. Seed entries verified against PubMed 2026-10-04; the list per seed drug is OPEN"/,
    '"status": "DRAFT (P0). Seed entries verified against PubMed 2026-10-04; per-drug affinity and PET-source lists recorded by HANDOFF-2026-10-04 T6 (p0_sources); label sources OPEN unless p0_sources says otherwise"');
  const j = JSON.parse(text);
  if (!j.p0_sources?.affinity?.sha256) throw new Error("engagement edit failed");
  emit(file, text);
  return { pointers: Object.keys(block).length };
}

const cmd = process.argv[2];
const fns = { bridge, anchors, newdrugs, occupancy, engagement };
if (!fns[cmd]) { console.error("usage: collect.mjs bridge|anchors|newdrugs|occupancy|engagement [--check]"); process.exit(2); }
const out = fns[cmd]();
if (CHECK) { console.log(stale.length ? `check FAILED: stale ${stale.join(", ")}` : "check OK"); process.exit(stale.length ? 1 : 0); }
console.log(JSON.stringify({ [cmd]: out }));
