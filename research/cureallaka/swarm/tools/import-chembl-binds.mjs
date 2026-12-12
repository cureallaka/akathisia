// import-chembl-binds.mjs -- Graph import B: ChEMBL-grounded BINDS edges for the C5 post-withdrawal drugs.
//
//   node swarm/tools/import-chembl-binds.mjs            # dry run (default; network, cached)
//   node swarm/tools/import-chembl-binds.mjs --apply    # writes graph files + exports/imports/chembl-binds-2026-09-25.json
//
// The 35 pre-registered anchor pairs are akafp@7c9dfd6 FINDINGS.md §2. Molecule and target ids
// come from akafp's join (git show 7c9dfd6:chembl_targets.json -- never its working tree); the
// target is matched by UniProt accession (GABA-A: the complex whose pchembl_max equals the
// FINDINGS anchor value). Per pair: one activity request, then document batches (<= 20 ids)
// walked in descending pChEMBL (ties: assay_type B first, then lowest activity_id) until the
// first record whose document has a pubmed_id or doi -- that record grounds the edge.
// Network: ChEMBL web services only, 1 request/s, cache .handoff-scratch/net-cache/chembl/
// keyed by sha256(url), backoff on 429/5xx (<= 4 retries, then a tool failure). A rerun costs 0.
// Constraint 1: these edges ground binding only -- never an outcome, never relief.

import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { emitEdge, writeNode, yq } from "../lib/graph-write.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
const GRAPH = path.join(REPO, "graph");
const AKAFP = path.join(REPO, "..", "akafp");
const PIN = "7c9dfd6045b5c856c00d048d27b802c5c66efbfc";
const CACHE = path.join(REPO, ".handoff-scratch", "net-cache", "chembl");
const OUT = path.join(REPO, "exports", "imports", "chembl-binds-2026-09-25.json");
const API = "https://www.ebi.ac.uk/chembl/api/data/";
const FIRST_ID = 95;
const BUDGET = 400;
const APPLY = process.argv.includes("--apply");
const TODAY = (process.argv.find((a) => a.startsWith("--today=")) ?? "").slice(8)
  || new Date().toISOString().slice(0, 10);

// gene -> [receptor slug, UniProt accession | null (complex), node title]
// Accessions are those on akafp's own target records for these names (checked below against
// every record used); the GABA-A complex is matched by anchor value instead.
const TARGETS = {
  ADRB1: ["adrenergic-beta1", "P08588", "Beta-1 adrenergic receptor (ADRB1)"],
  ADRB2: ["adrenergic-beta2", "P07550", "Beta-2 adrenergic receptor (ADRB2)"],
  ADRA1A: ["adrenergic-alpha1a", "P35348", "Alpha-1A adrenergic receptor (ADRA1A)"],
  ADRA2A: ["adrenergic-alpha2a", "P08913", "Alpha-2A adrenergic receptor (ADRA2A)"],
  ADRA2B: ["adrenergic-alpha2b", "P18089", "Alpha-2B adrenergic receptor (ADRA2B)"],
  ADRA2C: ["adrenergic-alpha2c", "P18825", "Alpha-2C adrenergic receptor (ADRA2C)"],
  HTR2A: ["5ht2a", "P28223", null],
  HTR2C: ["serotonin-5ht2c", "P28335", "5-HT2C receptor (HTR2C)"],
  HTR1A: ["serotonin-5ht1a", "P08908", "5-HT1A receptor (HTR1A)"],
  SLC6A4: ["serotonin-transporter", "P31645", "Serotonin transporter (SLC6A4, SERT)"],
  SLC6A3: ["dopamine-transporter", "Q01959", "Dopamine transporter (SLC6A3, DAT)"],
  DRD2: ["dopamine-d2", "P14416", null],
  HRH1: ["histamine-h1", "P35367", null],
  CHRM1: ["muscarinic-m1", "P11229", "Muscarinic acetylcholine receptor M1 (CHRM1)"],
  CHRM3: ["muscarinic-m3", "P20309", "Muscarinic acetylcholine receptor M3 (CHRM3)"],
  CACNA2D1: ["alpha2delta-1", "P54289", "Voltage-gated calcium channel subunit alpha-2/delta-1 (CACNA2D1)"],
  CACNA2D2: ["alpha2delta-2", "Q9NY47", "Voltage-gated calcium channel subunit alpha-2/delta-2 (CACNA2D2)"],
  MTNR1A: ["melatonin-mt1", "P48039", "Melatonin receptor MT1 (MTNR1A)"],
  MTNR1B: ["melatonin-mt2", "P49286", "Melatonin receptor MT2 (MTNR1B)"],
  CNR1: ["cannabinoid-cb1", "P21554", "Cannabinoid receptor CB1 (CNR1)"],
  CNR2: ["cannabinoid-cb2", "P34972", "Cannabinoid receptor CB2 (CNR2)"],
  "GABA-A": ["gaba-a-benzodiazepine-site", null, "GABA-A receptor, benzodiazepine site"],
};
// The pre-registered pairs, in FINDINGS §2 order. GABA-A carries its FINDINGS anchor pChEMBL.
const PAIRS = [
  ["propranolol", "ADRB2"], ["propranolol", "ADRB1"],
  ["alprazolam", "GABA-A", 9.22], ["diazepam", "GABA-A", 8.38], ["clonazepam", "GABA-A", 9.07],
  ["lorazepam", "GABA-A", null],
  ["gabapentin", "CACNA2D1"], ["pregabalin", "CACNA2D1"], ["pregabalin", "CACNA2D2"],
  ["mirtazapine", "HTR2A"], ["mirtazapine", "HTR2C"], ["mirtazapine", "ADRA2A"],
  ["mirtazapine", "ADRA2C"], ["mirtazapine", "HRH1"],
  ["trazodone", "HTR2A"], ["trazodone", "SLC6A4"], ["trazodone", "HTR1A"],
  ["quetiapine", "DRD2"], ["quetiapine", "HTR2A"], ["quetiapine", "HRH1"], ["quetiapine", "ADRA1A"],
  ["clonidine", "ADRA2A"], ["clonidine", "ADRA2B"],
  ["melatonin", "MTNR1A"], ["melatonin", "MTNR1B"],
  ["diphenhydramine", "HRH1"], ["diphenhydramine", "CHRM1"],
  ["hydroxyzine", "HRH1"], ["hydroxyzine", "HTR2A"],
  ["benztropine", "CHRM1"], ["benztropine", "CHRM3"], ["benztropine", "SLC6A3"], ["benztropine", "HRH1"],
  ["cannabidiol", "CNR1"], ["cannabidiol", "CNR2"], ["cannabidiol", "HTR1A"],
];
const cap = (s) => s[0].toUpperCase() + s.slice(1);

// ---------- network: ChEMBL only, throttled, cached by sha256(url) ----------
let requests = 0, lastAt = 0;
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function getJson(url) {
  fs.mkdirSync(CACHE, { recursive: true });
  const file = path.join(CACHE, crypto.createHash("sha256").update(url).digest("hex") + ".json");
  if (fs.existsSync(file)) {
    const c = JSON.parse(fs.readFileSync(file, "utf8"));
    if (c.status === 200) return c.body;
  }
  for (let attempt = 0; attempt <= 4; attempt++) {
    if (requests >= BUDGET) throw new Error(`ChEMBL request budget ${BUDGET} exhausted`);
    const wait = 1000 - (Date.now() - lastAt);
    if (wait > 0) await sleep(wait);
    lastAt = Date.now();
    requests++;
    let status = 0, body = null;
    try {
      const r = await fetch(url, { headers: { accept: "application/json" } });
      status = r.status;
      body = status === 200 ? await r.json() : await r.text();
    } catch (e) { body = String(e); }
    fs.writeFileSync(file, JSON.stringify({ url, status, body }));
    if (status === 200) return body;
    if (status !== 429 && status < 500 && status !== 0) break;
    await sleep(2000 * 2 ** attempt);
  }
  return null; // tool failure
}

// ---------- inputs at the pin ----------
const join = JSON.parse(execFileSync("git", ["-C", AKAFP, "show", `${PIN}:chembl_targets.json`],
  { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 })).drugs;
const drugRec = (d) => join[cap(d)];

function pickTarget(drug, gene, anchor) {
  const rec = drugRec(drug);
  const [, acc] = TARGETS[gene];
  if (acc) return rec.targets.find((t) => t.target_type === "SINGLE PROTEIN"
    && t.uniprot.length === 1 && t.uniprot[0] === acc && t.pchembl_max != null) ?? null;
  if (anchor == null) return null;
  return rec.targets.find((t) => /GABA/i.test(t.pref_name ?? "") && t.pchembl_max === anchor) ?? null;
}

const order = (a, b) => (Number(b.pchembl_value) - Number(a.pchembl_value))
  || ((a.assay_type === "B" ? 0 : 1) - (b.assay_type === "B" ? 0 : 1))
  || (a.activity_id - b.activity_id);

async function choose(molecule, target) {
  const url = `${API}activity.json?molecule_chembl_id=${molecule}&target_chembl_id=${target}`
    + "&pchembl_value__isnull=false&limit=1000&only=activity_id,assay_chembl_id,document_chembl_id,"
    + "standard_type,standard_relation,standard_value,standard_units,pchembl_value,assay_type,target_organism";
  const act = await getJson(url);
  if (!act) return { reason: "tool failure: activity request" };
  const recs = (act.activities ?? []).filter((r) => r.pchembl_value != null).sort(order);
  const total = act.page_meta?.total_count ?? recs.length;
  if (!recs.length) return { reason: "no pChEMBL record for the pair", qualifying: 0 };
  const docs = new Map();
  let i = 0;
  while (i < recs.length) {
    const batch = [];
    for (const r of recs.slice(i)) {
      if (!docs.has(r.document_chembl_id) && !batch.includes(r.document_chembl_id)) batch.push(r.document_chembl_id);
      if (batch.length === 20) break;
    }
    if (batch.length) {
      const d = await getJson(`${API}document.json?document_chembl_id__in=${batch.join(",")}`
        + "&only=document_chembl_id,pubmed_id,doi,journal,year,doc_type&limit=20");
      if (!d) return { reason: "tool failure: document request", qualifying: total };
      for (const id of batch) docs.set(id, null);
      for (const doc of d.documents ?? []) docs.set(doc.document_chembl_id, doc);
    }
    for (; i < recs.length && docs.has(recs[i].document_chembl_id); i++) {
      const doc = docs.get(recs[i].document_chembl_id);
      if (doc && (doc.pubmed_id || doc.doi)) return { record: recs[i], doc, qualifying: total };
    }
  }
  return { reason: "no journal-sourced measurement", qualifying: total };
}

// ---------- run ----------
const molecules = [...new Set(PAIRS.map(([d]) => drugRec(d).chembl_id))].sort();
const molResp = await getJson(`${API}molecule.json?molecule_chembl_id__in=${molecules.join(",")}`
  + "&only=molecule_chembl_id,max_phase&limit=100");
const maxPhase = new Map((molResp?.molecules ?? []).map((m) => [m.molecule_chembl_id, m.max_phase]));
const approval = (p) => p == null ? "unknown" : Number(p) >= 4 ? "approved" : `clinical_phase_${Number(p)}`;

let nextId = FIRST_ID, written = 0, existing = 0;
const pairs = [];
const nodeWrites = [];
for (const [drug, gene, anchor] of PAIRS) {
  const [slug, acc, title] = TARGETS[gene];
  const rec = drugRec(drug);
  const t = pickTarget(drug, gene, anchor ?? null);
  const row = { drug, gene, receptor: "receptor/" + slug, molecule_chembl_id: rec.chembl_id,
    target_chembl_id: t?.target_chembl_id ?? null, uniprot: acc, akafp_pchembl_max: t?.pchembl_max ?? null };
  if (!t) { pairs.push({ ...row, edge_id: null, reason: "INSUFFICIENT: no record (anchor absent from akafp's human activity set)" }); continue; }
  if (acc === null) row.uniprot = null;
  const c = await choose(rec.chembl_id, t.target_chembl_id);
  if (!c.record) { pairs.push({ ...row, edge_id: null, qualifying_records: c.qualifying ?? null, reason: c.reason }); continue; }
  const id = "E-" + String(nextId++).padStart(6, "0");
  const r = c.record, doc = c.doc;
  const k = rec.targets_with_pchembl;
  const grounding = [];
  if (doc.pubmed_id) grounding.push({ scheme: "pmid", value: String(doc.pubmed_id) });
  else grounding.push({ scheme: "doi", value: String(doc.doi) });
  grounding.push({ scheme: "chembl", value: doc.document_chembl_id });
  pairs.push({ ...row, edge_id: id, qualifying_records: c.qualifying,
    chosen: { activity_id: r.activity_id, assay_chembl_id: r.assay_chembl_id, assay_type: r.assay_type,
      document_chembl_id: doc.document_chembl_id, pmid: doc.pubmed_id ?? null, doi: doc.doi ?? null,
      year: doc.year ?? null, standard_type: r.standard_type, standard_relation: r.standard_relation,
      standard_value: r.standard_value, standard_units: r.standard_units, pchembl_value: Number(r.pchembl_value) } });
  const body = [
    `${cap(drug)} binds ${title ?? gene} (ChEMBL target ${t.target_chembl_id}) in ChEMBL activity ${r.activity_id} (assay ${r.assay_chembl_id}, type ${r.assay_type}): ${r.standard_type} ${r.standard_relation ?? ""} ${r.standard_value} ${r.standard_units ?? ""}, pChEMBL ${r.pchembl_value}; organism ${r.target_organism ?? "not stated"}.`,
    "",
    `Chosen as the highest-pChEMBL record of ${c.qualifying} qualifying record(s) for ${rec.chembl_id} × ${t.target_chembl_id} whose document (${doc.document_chembl_id}${doc.journal ? ", " + doc.journal : ""}${doc.year ? " " + doc.year : ""}) carries a PubMed id or DOI.`,
    "",
    `Provenance: pair pre-registered in akafp@${PIN.slice(0, 7)} FINDINGS.md §2; molecule and target ids from akafp's chembl_targets.json; record fetched from ChEMBL web services (swarm/tools/import-chembl-binds.mjs). This edge grounds binding only — never an outcome, never a mechanism of relief (CLAUDE.md constraint 1).`,
  ].join("\n");
  const e = { graphDir: GRAPH, id, from: "compound/" + drug, to: "receptor/" + slug, relation: "BINDS",
    polarity: "SUPPORTS", epistemic: "OBSERVED", tier: "T1", source_class: "PRIMARY_PEER_REVIEWED",
    grounding, quantitative: { measure: `pChEMBL (${r.standard_type})`, value: Number(r.pchembl_value), unit: "-log10 M" },
    model_system: "HUMAN_IN_VITRO", non_selective: k >= 5,
    confound_note: `${drug} has pChEMBL values at ${k} human targets (akafp@7c9dfd6 join); this edge grounds binding only — never an outcome, never a mechanism of relief (CLAUDE.md constraint 1)`,
    asserted_by: "roles/grounder", today: TODAY, source_published: doc.year ? String(doc.year) : null, body };
  if (APPLY) { const w = emitEdge(e); w.written ? written++ : existing++; }
}

// ---------- nodes (receptor + compound) ----------
const usedGenes = [...new Set(PAIRS.map(([, g]) => g))];
for (const gene of usedGenes) {
  const [slug, acc, title] = TARGETS[gene];
  if (!title) continue; // existing node (5ht2a, dopamine-d2, histamine-h1)
  // GABA-A: the complex most pairs used (ties: lowest id); every edge names its own target.
  const tally = {};
  for (const p of pairs) if (p.gene === gene && p.target_chembl_id) tally[p.target_chembl_id] = (tally[p.target_chembl_id] ?? 0) + 1;
  const complex = Object.keys(tally).sort((a, b) => (tally[b] - tally[a]) || a.localeCompare(b))[0];
  const ext = acc ? `{uniprot: ${yq(acc)}}` : `{chembl: ${yq(complex)}}`;
  const idLine = acc ? `UniProt ${acc}` : `ChEMBL target ${complex} (the complex most anchor pairs used; each BINDS edge names the target it was measured on)`;
  nodeWrites.push({ graphDir: GRAPH, dir: "receptors", slug, type: "receptor", title, today: TODAY,
    extra: [["external_ids", ext]],
    body: ["## Summary", "", `${title}; ${idLine}.`, "",
      "Node type `receptor` is used for any protein target (receptor, transporter, channel subunit); the schema has no separate target type.",
      "", "## Open questions", "", "- Which BINDS edges to this target matter for akathisia, if any? Binding is not an outcome (constraint 1)."].join("\n") });
}
const drugs = [...new Set(PAIRS.map(([d]) => d))];
for (const drug of drugs) {
  const mol = drugRec(drug).chembl_id;
  nodeWrites.push({ graphDir: GRAPH, dir: "compounds", slug: drug, type: "compound", title: cap(drug), today: TODAY,
    extra: [["kinetic_class", yq("unknown")], ["onset_timescale", yq("unknown")], ["reversibility", yq("unknown")],
      ["taper_context", yq("untested")], ["approval_status", yq(approval(maxPhase.get(mol)))],
      ["external_ids", `{chembl: ${yq(mol)}}`]],
    body: ["## Summary", "", `${cap(drug)} (ChEMBL ${mol}); one of the C5 post-withdrawal drugs. Its BINDS edges ground receptor binding only.`,
      "", "## Kinetic profile", "", "Not assessed: `unknown` is a real answer and is not guessed (GRAPH_SCHEMA §2).",
      "", "## Taper context", "", "Untested.", "", "## Open questions", "",
      "- Which of its many binding targets, if any, bears on akathisia? Binding never upgrades an outcome signal (constraint 1)."].join("\n") });
}
if (APPLY) for (const n of nodeWrites) { const w = writeNode(n); w.written ? written++ : existing++; }

const edges = pairs.filter((p) => p.edge_id);
const summary = { schema: "graph-import/v1", import: "ChEMBL-grounded BINDS edges for the C5 post-withdrawal drugs",
  source: { wing: "akafp", sha: PIN, path: "chembl_targets.json + FINDINGS.md §2", api: "ChEMBL web services" },
  counts: { pairs: pairs.length, edges: edges.length, without_edge: pairs.length - edges.length },
  pairs };
if (APPLY) {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const text = JSON.stringify(summary, null, 2) + "\n";
  if (!fs.existsSync(OUT) || fs.readFileSync(OUT, "utf8") !== text) { fs.writeFileSync(OUT, text); written++; }
}
console.log(`${APPLY ? "apply" : "dry run"}: ${pairs.length} pairs, ${edges.length} BINDS edges `
  + `(${edges[0]?.edge_id ?? "-"}..${edges.at(-1)?.edge_id ?? "-"}), ${nodeWrites.length} node files checked; `
  + `ChEMBL requests this run ${requests}; files written ${written}, already present ${existing}`);
for (const p of pairs.filter((p) => !p.edge_id)) console.log(`  no edge: ${p.drug} → ${p.gene}: ${p.reason}`);
