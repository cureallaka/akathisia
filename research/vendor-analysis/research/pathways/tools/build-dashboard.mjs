// Evidence-quality + vendor-overlap dashboard — deterministic aggregation over banked graphs.
// Zero OpenEvidence asks. Reads (all read-only):
//   pathways/graphs2/*.json        241 merged graphs (first pass + pass-2 patches; overflow included)
//   pathways/items.json            242 items {id,name,kind,status,unverified,vendors,families,mapNote}
//   pathways/citations-audit2.json the "merged" citation audit for graphs2 (tools/resolve-cites.mjs output)
//   <vendor>/review.md             six vendor reviews — quoted verbatim for safety/withdrawal statements ONLY
// Writes pathways/data/dashboard.js:  window.VA_DASHBOARD = {...};\n   (write-then-rename, plain UTF-8, no BOM)
//
// Rules:
//   - every number is recomputed from the files above; nothing is hard-coded or carried over from other pages
//   - citation OK/FAIL mirrors the OK constant in tools/resolve-cites.mjs (and build-data.mjs):
//       OK   = verified | repaired | relevant | on_topic | label
//       FAIL = everything else seen in the audit (mismatch, not_found, no_overlap, unresolved) + any unforeseen
//   - review.md matches are carried as exact lines with file path + line number; ambiguous matches are kept
//     deliberately — the quote speaks for itself; no classification is invented
//   - no network access; no dosing or medical guidance language anywhere in the payload
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");          // vendor-analysis/pathways
const VA = path.resolve(PW, "..");                                                    // vendor-analysis root
const P = (...p) => path.join(...p);
const readJson = f => JSON.parse(fs.readFileSync(f, "utf8"));
const writeAtomic = (f, s) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + ".tmp", s, "utf8"); fs.renameSync(f + ".tmp", f); };

// ---------- constants ----------
// The six vendors: items.json vendor string -> review folder under the VA root.
const VENDORS = [
  { key: "vendor a", folder: "vendor a" },
  { key: "vendor b", folder: "vendor b" },
  { key: "Vendor C", folder: "vendor c" },
  { key: "vendor f", folder: "vendor f" },
  { key: "vendor d", folder: "vendor d" },
  { key: "vendor e", folder: "vendor e" },
];
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]); // mirrors tools/resolve-cites.mjs
const GRADES = ["E1", "E2", "E3", "E4", "E5", "E6", "E0"];
const IDENT = ["verified", "tentative", "unverified", "unknown"]; // unstated nodes fall into "(none)" bucket

// Safety/withdrawal keyword patterns for the review.md scan. Broad by design: every hit is carried as a
// verbatim quote (file + line + text + which keyword fired) so an ambiguous match can speak for itself.
// A line that names no item is still recorded (as a vendor-level quote) — it is never silently dropped.
const SAFETY_PATTERNS = [
  ["withdrawn", /withdraw/i],
  ["hepatotoxicity", /hepatotox|fulminant/i],
  ["cardiotoxicity", /cardiotox/i],
  ["toxicity", /toxicit/i],
  ["discontinued/failed", /discontinu|\bfail/i],
  ["intoxication", /intoxicat/i],
  ["serotonin-syndrome/hypertensive-crisis", /serotonin[- ]syndrome|hypertensive[ -]crisis/i],
  ["narrow-therapeutic-index", /narrow[ -]therapeutic/i],
  ["oncogenic", /oncogenic/i],
  ["safety-flag/warning", /\bsafety\b|\bwarning/i],
];

// ---------- name-token normalization (mirrors tools/build-targets.mjs normLabel) ----------
// normKey: for ITEM NAME keys — parentheticals and salt words stripped ("NRH (dihydronicotinamide riboside)" → "nrh")
// normLine: for REVIEW LINES — parentheticals are KEPT: compound lists often live inside parentheses
const SALT = /\b(hydrochloride|dihydrochloride|hcl|sulfate|sulphate|mesylate|maleate|fumarate|tartrate|citrate|sodium|potassium|bromide|acetate|succinate|besylate|tosylate|phosphate|salt|oxalate)\b/g;
const normKey = s => String(s || "").toLowerCase().normalize("NFKD").replace(/\(.*?\)/g, " ").replace(SALT, " ").replace(/[^a-z0-9]+/g, " ").trim().replace(/\s+/g, " ");
const normLine = s => String(s || "").toLowerCase().normalize("NFKD").replace(SALT, " ").replace(/[^a-z0-9]+/g, " ").trim().replace(/\s+/g, " ");
const escRe = s => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const boundary = key => new RegExp("(?<![a-z0-9])" + escRe(key) + "(?![a-z0-9])");

// ---------- load items ----------
const items = readJson(P(PW, "items.json"));
const ITEM = new Map(items.map(i => [i.id, i]));
const familiesAll = [...new Set(items.flatMap(i => i.families || []))].sort();

// token map: normalized key -> item id (first item claims a key; collisions therefore never mis-merge)
// Keys are deliberately conservative — precision over recall: a false attachment would put a vendor
// quote on the wrong compound, while a miss only leaves the quote at vendor level. No fuzzy tokens.
const tokens = new Map(); // key -> id
const addTok = (key, id) => { if (key && key.length >= 2 && !tokens.has(key)) tokens.set(key, id); };
for (const it of items) {
  const parenGroups = [...String(it.name || "").matchAll(/\((.*?)\)/g)].map(m => m[1]);
  // paren-content keys must look specific (a digit or multiword) — generic single words like "analogue"
  // would drag quotes onto unrelated compounds
  const parenKey = normKey(parenGroups.join(" "));
  const keys = new Set([normKey(it.id), normKey(it.name), /\d/.test(parenKey) || /\s/.test(parenKey) ? parenKey : ""]);
  // paren-stripped name with a leading lone-letter qualifier dropped: "(S)-Fenclonine (pCPA)" → "fenclonine"
  const core = normKey(String(it.name || "").replace(/\(.*?\)/g, " ")).split(" ").filter(Boolean);
  while (core.length && /^[a-z]$/.test(core[0])) core.shift();
  if (core.length) keys.add(core.join(" "));
  for (const k of keys) addTok(k, it.id);
}
// resolve which items a line names (whole-word/token match on the normalized line)
function nameHits(line) {
  const nl = normLine(line);
  if (!nl) return [];
  const hits = new Set();
  for (const [key, id] of tokens) if (boundary(key).test(nl)) hits.add(id);
  return [...hits];
}

// ---------- citation audit (citations-audit2.json = the "merged" set for graphs2) ----------
const AUDIT_FILE = "citations-audit2.json";
const audit2 = readJson(P(PW, AUDIT_FILE));
const citeStatus = {};            // status -> record count over the whole file
let citeRecords = 0, citeRetrieved = 0, citeKeys = 0;
const citeByGraph = new Map();    // graph id -> { records, failed, ok }
for (const [gid, keys] of Object.entries(audit2)) {
  let records = 0, failed = 0, ok = 0;
  for (const k of Object.keys(keys)) {
    citeKeys++;
    for (const r of Array.isArray(keys[k]) ? keys[k] : []) {
      records++; citeRecords++;
      citeStatus[r.status] = (citeStatus[r.status] || 0) + 1;
      if (r.retrieved) citeRetrieved++;
      if (OK.has(r.status)) ok++; else failed++;
    }
  }
  citeByGraph.set(gid, { records, failed, ok });
}
const okCount = Object.entries(citeStatus).filter(([s]) => OK.has(s)).reduce((a, [, n]) => a + n, 0);
const failCount = citeRecords - okCount;

// ---------- graphs ----------
const GRADE_RE = /^E[0-6]$/;
const gradeTally = {}, gradesOutside = new Map(), identTally = {}, nodeKindTally = {};
let nEdges = 0, nEdgesOverflow = 0, nEdgesCited = 0, nNodes = 0, nNodesOverflow = 0, nPlaceholders = 0, nAkGraphs = 0;
const compounds = [];
for (const f of fs.readdirSync(P(PW, "graphs2")).filter(f => f.endsWith(".json")).sort()) {
  const id = f.replace(/\.json$/, "");
  const g = readJson(P(PW, "graphs2", f));
  const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])];
  const edges = [...(g.edges || []), ...(g.overflow?.edges || [])];
  nNodesOverflow += (g.overflow?.nodes || []).length; nEdgesOverflow += (g.overflow?.edges || []).length;
  nNodes += nodes.length; nEdges += edges.length;
  if (g.akathisia) nAkGraphs++;
  let e123 = 0, e0 = 0, unk = 0;
  for (const n of nodes) {
    const st = n.identity_status || "(none)";
    identTally[st] = (identTally[st] || 0) + 1;
    nodeKindTally[n.kind || "(none)"] = (nodeKindTally[n.kind || "(none)"] || 0) + 1;
    if (n.kind === "placeholder") nPlaceholders++;
    if (st === "unverified" || st === "unknown") unk++;
  }
  for (const e of edges) {
    const gr = e.evidence && typeof e.evidence === "object" ? e.evidence.grade : null;
    gradeTally[gr || "(none)"] = (gradeTally[gr || "(none)"] || 0) + 1;
    if (gr && !GRADE_RE.test(gr)) gradesOutside.set(gr, (gradesOutside.get(gr) || 0) + 1);
    if (gr === "E1" || gr === "E2" || gr === "E3") e123++;
    if (gr === "E0") e0++;
    if ((e.evidence?.citations || []).length) nEdgesCited++;
  }
  const it = ITEM.get(id);
  const c = citeByGraph.get(id) || { records: 0, failed: 0, ok: 0 };
  compounds.push({
    id, name: it?.name || g.compound?.name || id,
    kind: it?.kind || "unknown",
    status: it?.status ?? null,
    unverified: it?.unverified === true,
    vendors: it?.vendors || [],
    families: it?.families || [],
    nodes: nodes.length, edges: edges.length,
    e123, e123Share: edges.length ? Math.round(e123 / edges.length * 1000) / 10 : 0, e0,
    failedCitations: c.failed, citationRecords: c.records,
    weakIdNodes: unk,
    akathisia: !!g.akathisia,
  });
}
compounds.sort((a, b) => a.name.localeCompare(b.name) || a.id.localeCompare(b.id));

// ---------- review.md safety/withdrawal quotes ----------
const quotes = [];          // every matched line: {vendor, folder, file, line, match[], text, compounds[]}
for (const v of VENDORS) {
  const rel = P(v.folder, "review.md");
  const abs = P(VA, rel);
  if (!fs.existsSync(abs)) { console.error(`WARN: missing ${rel}`); continue; }
  const lines = fs.readFileSync(abs, "utf8").split(/\r?\n/);
  lines.forEach((raw, i) => {
    const line = raw.trim();
    if (!line) return;
    const match = SAFETY_PATTERNS.filter(([, re]) => re.test(line)).map(([k]) => k);
    if (!match.length) return;
    // association: for a markdown table row the quote belongs to the row's subject cell — the first cell
    // (left to right) that resolves to a catalog item; tables that lead with a row number still resolve
    // because the compound cell is tried next. Otherwise every item the line names. Unnamed lines stay
    // vendor-level. A resolved subject suppresses whole-line hits so unrelated names in the row don't inherit.
    let ids;
    if (/^\|/.test(line)) {
      const cells = line.split("|");
      ids = [];
      for (const cell of cells) {
        ids = nameHits(cell);
        if (ids.length) break;
      }
      if (!ids.length) ids = nameHits(line); // no cell resolves — fall back to whole-line hits
    } else {
      ids = nameHits(line);
    }
    quotes.push({ vendor: v.key, folder: v.folder, file: rel.replace(/\\/g, "/"), line: i + 1, match, text: line, compounds: ids.sort() });
  });
}
const quotesByCompound = new Map();
for (const q of quotes) for (const id of q.compounds) {
  if (!quotesByCompound.has(id)) quotesByCompound.set(id, []);
  quotesByCompound.get(id).push(q);
}
const vendorQuotes = quotes.filter(q => !q.compounds.length);

// ---------- safety & provenance cross-tab ----------
const safety = compounds
  .map(c => {
    const qs = quotesByCompound.get(c.id) || [];
    const flags = {
      unverified: c.unverified === true,
      reviewQuote: qs.length > 0,
      e0: c.e0 > 0,
      failedCitations: c.failedCitations > 0,
    };
    if (!flags.unverified && !flags.reviewQuote && !flags.e0 && !flags.failedCitations) return null;
    return {
      id: c.id, name: c.name, kind: c.kind, vendors: c.vendors,
      unverified: c.unverified, e0: c.e0, failedCitations: c.failedCitations,
      flags, quotes: qs.map(q => ({ vendor: q.vendor, file: q.file, line: q.line, match: q.match, text: q.text })),
    };
  })
  .filter(Boolean)
  .sort((a, b) => (Object.values(b.flags).filter(Boolean).length - Object.values(a.flags).filter(Boolean).length)
    || b.failedCitations - a.failedCitations || a.name.localeCompare(b.name));

// ---------- vendor overlap & fingerprint ----------
const vendorList = VENDORS.map(v => {
  const its = items.filter(i => (i.vendors || []).includes(v.key));
  const fams = {};
  for (const it of its) for (const f of it.families || []) fams[f] = (fams[f] || 0) + 1;
  return {
    key: v.key, folder: v.folder,
    items: its.length,
    exclusive: its.filter(i => (i.vendors || []).length === 1).length,
    families: Object.fromEntries(Object.entries(fams).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))),
  };
});
const vendSet = new Map(vendorList.map(v => [v.key, new Set(items.filter(i => (i.vendors || []).includes(v.key)).map(i => i.id))]));
const vendFam = new Map(vendorList.map(v => [v.key, new Set(Object.keys(v.families))]));
const jac = (A, B) => { const i = [...A].filter(x => B.has(x)).length; const u = A.size + B.size - i; return u ? i / u : 0; };
const jmx = sets => {
  const labels = [...sets.keys()];
  return { labels, matrix: labels.map(a => labels.map(b => Math.round(jac(sets.get(a), sets.get(b)) * 1000) / 1000)) };
};
const jaccard = { items: jmx(vendSet), families: jmx(vendFam) };
const multiplicityCounts = {};
for (let i = 1; i <= 6; i++) multiplicityCounts[i] = 0;
for (const it of items) { const n = (it.vendors || []).length; multiplicityCounts[n] = (multiplicityCounts[n] || 0) + 1; }
const multiplicity = { byN: multiplicityCounts, items: items.length };

// ---------- condition × mechanism matrix (pathways/data/condition-rollup.json — OPTIONAL section) ----------
// Consumes the condition roll-up data layer (tools/build-condition-rollup.mjs output). Join rule (stated
// in the page methods): byConcept[cid].compounds × items.json families lookup — perCompound is used only
// as an independent cross-check of the same aggregation. If the file is absent or unparseable the whole
// section is skipped gracefully and the page says so.
const ROLLUP_FILE = process.env.VA_ROLLUP_PATH || P(PW, "data", "condition-rollup.json"); // env override exists only to exercise the graceful-skip path
const ROLES = ["T", "Tp", "Tv", "A", "P", "W"];
let conditionMatrix;
try {
  if (!fs.existsSync(ROLLUP_FILE)) throw new Error("ABSENT");
  const R = readJson(ROLLUP_FILE);
  const concepts = (R.concepts || []).map(c => ({ id: c.id, label: c.label, theme: c.theme }));
  const themes = [...new Set(concepts.map(c => c.theme))];
  const cells = {};        // cid -> family -> { n, T, Tp, Tv, A, P, W }  (sparse; only nonzero cells kept)
  const zeroFams = {};     // cid -> number of the 18 families with zero compounds for that concept
  const famCovered = new Map(familiesAll.map(f => [f, new Set()])); // family -> unique compounds with ≥1 concept
  let rows = 0, rowsWithoutFamily = 0;
  for (const c of concepts) {
    const row = {}; cells[c.id] = row;
    for (const cp of (R.byConcept?.[c.id]?.compounds || [])) {
      rows++;
      const fams = ITEM.get(cp.id)?.families || [];
      if (!fams.length) { rowsWithoutFamily++; continue; }
      for (const f of fams) {
        const cell = row[f] || (row[f] = { n: 0, T: 0, Tp: 0, Tv: 0, A: 0, P: 0, W: 0 });
        cell.n++;
        for (const r of cp.roles || []) if (cell[r] !== undefined) cell[r]++; // roles overlap (T+A etc.); n is unique
        famCovered.get(f).add(cp.id);
      }
    }
    zeroFams[c.id] = familiesAll.length - Object.keys(row).length;
  }
  // cross-check: byConcept compounds vs perCompound graph->concept refs must aggregate identically
  const fromGraph = {}; let refs = 0;
  for (const [gid, e] of Object.entries(R.perCompound || {})) for (const cid of e.concepts || []) { refs++; (fromGraph[cid] = fromGraph[cid] || new Set()).add(gid); }
  let mismatched = 0;
  for (const c of concepts) {
    const a = new Set((R.byConcept?.[c.id]?.compounds || []).map(x => x.id));
    const b = fromGraph[c.id] || new Set();
    if (a.size !== b.size || [...a].some(x => !b.has(x))) mismatched++;
  }
  // EPS-silent families: no compound anywhere in the family carries ANY concept of the EPS & motor theme
  const epsTheme = themes.find(t => /EPS/i.test(t)) || null;
  const epsConcepts = epsTheme ? concepts.filter(c => c.theme === epsTheme) : [];
  const epsCovered = new Set();
  for (const c of epsConcepts) for (const f of Object.keys(cells[c.id])) epsCovered.add(f);
  const epsSilent = familiesAll.filter(f => !epsCovered.has(f));
  conditionMatrix = {
    available: true,
    file: "pathways/data/condition-rollup.json",
    generated: R.generated || null,
    banner: R.banner || "",
    method: R.method || null,
    join: "byConcept[concept].compounds × items.json families lookup (perCompound used only as the cross-check below)",
    concepts, themes,
    families: familiesAll,
    cells, zeroFams,
    epsTheme, epsConceptCount: epsConcepts.length, epsSilent,
    familyTotals: Object.fromEntries(familiesAll.map(f => [f, famCovered.get(f).size])),
    familyItems: Object.fromEntries(familiesAll.map(f => [f, items.filter(i => (i.families || []).includes(f)).length])),
    crosscheck: { conceptCompoundRows: rows, perCompoundRefs: refs, conceptsMismatched: mismatched, graphsWithoutConcepts: compounds.length - Object.keys(R.perCompound || {}).length, compoundRowsWithoutFamily: rowsWithoutFamily },
  };
} catch (e) {
  conditionMatrix = {
    available: false,
    file: "pathways/data/condition-rollup.json",
    note: e && e.message === "ABSENT"
      ? "Condition × mechanism matrix skipped: data/condition-rollup.json is absent — run node tools/build-condition-rollup.mjs (from pathways/) first, then rebuild this dashboard."
      : "Condition × mechanism matrix skipped: data/condition-rollup.json could not be parsed (" + String(e && e.message || e).slice(0, 200) + ").",
  };
  console.warn("matrix skipped: " + conditionMatrix.note);
}

// ---------- catalog overview ----------
const byGrade = Object.fromEntries(GRADES.map(g => [g, gradeTally[g] || 0]));
byGrade["(none)"] = gradeTally["(none)"] || 0;
for (const [g, n] of gradesOutside) byGrade[g] = n; // any grade outside E0..E6 (none expected; kept if found)
const byIdent = Object.fromEntries(IDENT.map(k => [k, identTally[k] || 0]));
byIdent["(none)"] = identTally["(none)"] || 0;
const itemsWithoutGraph = items.filter(i => !fs.existsSync(P(PW, "graphs2", i.id + ".json"))).map(i => ({ id: i.id, name: i.name, kind: i.kind, vendors: i.vendors || [] }));

const payload = {
  generated: new Date().toISOString(),
  banner: "HYPOTHESIS LANE · deterministic aggregation over banked graphs · not evidence, not treatment guidance",
  source_notes: [
    "Edges, grades, nodes, identity_status, akathisia flag: pathways/graphs2/*.json — all " + compounds.length + " merged graphs, first pass + second-pass patches, overflow.nodes/overflow.edges included; grades, signs and citation lists are read as-is, never altered or re-checked.",
    "Items, names, vendors, families, status, unverified flag: pathways/items.json (" + items.length + " items). " + itemsWithoutGraph.length + " item" + (itemsWithoutGraph.length === 1 ? " has" : "s have") + " no graphs2 graph (" + (itemsWithoutGraph.map(i => i.id).join(", ") || "none") + ") — counted in vendor totals, absent from the per-compound table. Item kind \"mechanism-class\" marks the vendor a pipeline cards; their graphs are labeled accordingly.",
    "Citation checks: pathways/citations-audit2.json — the \"merged\" audit written by tools/resolve-cites.mjs for graphs2 (includes edge citations, akathisia-record keys ak~*, node/edge revision keys ~revN and retraction keys ~ret). Every record under a graph's key counts toward that compound. OK set mirrors the OK constant in tools/resolve-cites.mjs: verified, repaired, relevant, on_topic, label; every other status is a fail (mismatch, not_found, no_overlap, unresolved in this file).",
    "citations-audit.json (first-pass graphs/ set) and citations-akathisia-v2.json (akathisia-attachment audits) were inspected and deliberately NOT aggregated here: citations-audit2.json covers all " + compounds.length + " graphs2 graphs, and every graph edge that carries citations has an audit key (edges without citations need none).",
    "Safety/withdrawal quotes: verbatim, exact lines from the six <vendor>/review.md files (file path + line number + the keyword pattern that fired: " + SAFETY_PATTERNS.map(p => p[0]).join(", ") + "). Ambiguous matches are included on purpose — the quote speaks for itself. Quotes that name no catalog item are listed as vendor-level notes. No classification is invented and no vendor description is paraphrased into a claim.",
    "identity_status in the graphs carries five values — verified, tentative, unverified, unknown, and (a few) unstated. \"tentative\" is beyond the documented verified/unverified/unknown trio and is reported as its own bucket, never merged into the others. Per-compound \"weak-ID nodes\" counts only unverified + unknown, as specified.",
    "Vendor Jaccard: items = share of the 242 items.json item ids sold by both vendors; families = share of the distinct items.json family values covered by both. Multiplicity counts items by how many of the six vendors list them.",
    "No network access, no OpenEvidence asks, no dosing or treatment language. Every number on the page is recomputable from the files named above.",
    conditionMatrix.available
      ? "Condition × mechanism matrix: pathways/data/condition-rollup.json (deterministic condition-concept label/condition-text aggregation over graphs2, built by tools/build-condition-rollup.mjs). Join rule: byConcept[concept].compounds × items.json families lookup; perCompound is used only as a cross-check (" + conditionMatrix.crosscheck.conceptCompoundRows + " compound rows vs " + conditionMatrix.crosscheck.perCompoundRefs + " graph refs, " + conditionMatrix.crosscheck.conceptsMismatched + " concepts mismatched). A concept mention is a node-label hint, not a verdict; polarity is not in the matcher. A compound with two families counts in each column; cell n = unique compounds and the T/Tp/Tv/A/P/W role counts overlap."
      : conditionMatrix.note,
  ],
  catalog: {
    graphs: compounds.length,
    items: items.length,
    itemsWithoutGraph,
    families: familiesAll,
    akathisiaGraphs: nAkGraphs,
    edges: { total: nEdges, inOverflow: nEdgesOverflow, cited: nEdgesCited, byGrade },
    nodes: { total: nNodes, inOverflow: nNodesOverflow, identity: byIdent, placeholderKind: nPlaceholders, byKind: Object.fromEntries(Object.entries(nodeKindTally).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))) },
    citations: {
      file: "pathways/" + AUDIT_FILE,
      records: citeRecords, keys: citeKeys, graphsCovered: Object.keys(audit2).length,
      byStatus: Object.fromEntries(Object.entries(citeStatus).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]))),
      okStatuses: [...OK].sort(),
      ok: okCount, failed: failCount,
      okRate: citeRecords ? Math.round(okCount / citeRecords * 10000) / 100 : 0,
      failRate: citeRecords ? Math.round(failCount / citeRecords * 10000) / 100 : 0,
      retrieved: citeRetrieved,
      graphsWithFail: [...citeByGraph.values()].filter(c => c.failed > 0).length,
    },
  },
  compounds,
  safety,
  vendorQuotes: vendorQuotes.map(q => ({ vendor: q.vendor, file: q.file, line: q.line, match: q.match, text: q.text })),
  vendors: Object.fromEntries(vendorList.map(v => [v.key, v])),
  jaccard,
  multiplicity,
  matrix: conditionMatrix,
};

// ---------- write ----------
const json = JSON.stringify(payload);
const outPath = P(PW, "data", "dashboard.js");
writeAtomic(outPath, "window.VA_DASHBOARD=" + json + ";\n");
const kb = (fs.statSync(outPath).size / 1024).toFixed(0);

// ---------- console report ----------
const gradeStr = GRADES.map(g => `${g}:${byGrade[g]}`).join(" ") + ` · (none):${byGrade["(none)"]}` +
  (gradesOutside.size ? ` · OUTSIDE E0–E6: ${[...gradesOutside].map(([k, v]) => k + "×" + v).join(", ")}` : "");
console.log(`graphs ${compounds.length} · edges ${nEdges} (${nEdgesOverflow} in overflow, ${nEdgesCited} with citations) · nodes ${nNodes} (${nNodesOverflow} in overflow)`);
console.log(`grades: ${gradeStr}`);
console.log(`identity: ${[...IDENT, "(none)"].map(k => `${k}:${byIdent[k]}`).join(" ")} · placeholder-kind nodes: ${nPlaceholders}`);
console.log(`node kinds: ${Object.entries(nodeKindTally).slice(0, 8).map(([k, v]) => k + "×" + v).join(", ")} …`);
console.log(`citations (${AUDIT_FILE}): ${citeRecords} records over ${citeKeys} keys in ${Object.keys(audit2).length} graphs · ` +
  Object.entries(citeStatus).map(([s, n]) => `${s}:${n}`).join(" ") + ` · ok ${okCount} / fail ${failCount} (fail rate ${payload.catalog.citations.failRate}%) · retrieved ${citeRetrieved} · graphs with ≥1 fail: ${payload.catalog.citations.graphsWithFail}`);
console.log(`akathisia graphs: ${nAkGraphs} · items ${items.length} (${itemsWithoutGraph.length} without graph) · unverified items: ${items.filter(i => i.unverified === true).length}`);
console.log(`safety cross-tab: ${safety.length} rows · review quotes: ${quotes.length} matched lines (${vendorQuotes.length} not attached to an item)`);
for (const v of VENDORS) {
  const qs = quotes.filter(q => q.vendor === v.key);
  console.log(`  ${v.key}: ${qs.length} quote line${qs.length === 1 ? "" : "s"}`);
  for (const q of qs) console.log(`    L${q.line} [${q.match.join(", ")}] → ${q.compounds.length ? q.compounds.join(", ") : "(no item named)"}`);
}
console.log(`vendors: ${vendorList.map(v => `${v.key}=${v.items} (${v.exclusive} exclusive)`).join(" · ")}`);
console.log(`multiplicity: ${Object.entries(multiplicity.byN).map(([n, c]) => `by ${n}: ${c}`).join(" · ")}`);
const topPair = m => { let best = null; for (let i = 0; i < m.labels.length; i++) for (let j = i + 1; j < m.labels.length; j++) { const v = m.matrix[i][j]; if (!best || v > best.v) best = { a: m.labels[i], b: m.labels[j], v }; } return best; };
console.log(`jaccard: top item pair ${topPair(jaccard.items).a} × ${topPair(jaccard.items).b} = ${topPair(jaccard.items).v} · top family pair ${topPair(jaccard.families).a} × ${topPair(jaccard.families).b} = ${topPair(jaccard.families).v}`);
if (conditionMatrix.available) {
  const m = conditionMatrix;
  const nonzero = Object.values(m.cells).reduce((a, row) => a + Object.keys(row).length, 0);
  console.log(`matrix: ${m.concepts.length} concepts in ${m.themes.length} themes × ${m.families.length} families · ${nonzero} nonzero cells · ${m.crosscheck.conceptCompoundRows} compound rows (crosscheck: ${m.crosscheck.conceptsMismatched} mismatched, ${m.crosscheck.graphsWithoutConcepts} graphs without concepts, ${m.crosscheck.compoundRowsWithoutFamily} rows without family)`);
  console.log(`  EPS & motor: ${m.epsConceptCount} concepts · EPS-silent families (${m.epsSilent.length}/${m.families.length}): ${m.epsSilent.join(", ") || "none"}`);
}
console.log(`wrote data/dashboard.js (${kb} KB)`);
