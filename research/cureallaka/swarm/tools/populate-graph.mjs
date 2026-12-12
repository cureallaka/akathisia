// populate-graph.mjs -- WP-1 T5: render graph nodes and edges from the T3 re-grounding.
//
// Inputs:
//   swarm/runs/reground-2026-09-21.json  (last run; T3 CONFIRMED + TIER_MISMATCH Pass B edges)
//   swarm/runs/C/*.json                  (verdict FALSIFIED; CONTRADICTS challenges with a
//                                         resolvable evidence_id become CONTRADICTS edges)
// Outputs:
//   graph/edges/E-0000NN.md (from E-000003), graph/{mechanisms,compounds,receptors,circuits,
//   phenotypes}/<slug>.md -- deterministic; existing files are never overwritten (node ids
//   permanent; the two seed edges are untouched).
//
// Division of labour: the DECISIONS table below is the hand-authored per-edge mapping
// (subject entity, relation, endpoint, model_system, scope) made by the executor while
// reading every claim; this script only renders. Epistemic policy: every emitted edge is
// OBSERVED for its own factual core and says so in its body; where the abstract reports a
// pathway arm rather than the akathisia endpoint itself, the body carries an explicit
// Scope line so the akathisia attribution stays visibly the pathway's claim, not this
// edge's. No edge is written INFERRED this round, so no derivation_path/Reasoning-step
// cases arise (v2 requires a real derivation edge; the graph has none yet to derive from).
//
// Tier rule (handoff T5): tier = the weaker of the claimed tier ceiling and the design-class
// cap of the resolved identifier -- i.e. exactly the demotion the T3 run computed. For
// design_class OTHER with no pubtype cap (no demotion computed), the Pass B claimed ceiling
// stands after record-level classification, per the resolver's own rule "classify from the
// record itself; do not default upward" (basis recorded per edge in the ledger).
//
// Network: only the Pass C CONTRADICTS identifiers not already in the resolver cache.
// DOIs are chained to PMIDs via Europe PMC REST (allowed host, 1,100 ms throttle, response
// cached under swarm/.cache/reground/doi-pmid/), then resolved through ../lib/resolve.mjs
// (its own 1,100 ms/host throttle and cache). Second run: zero requests.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { resolveId, networkRequestCount } from "../lib/resolve.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const SWARM = path.join(HERE, "..");
const REPO = path.join(SWARM, "..");
const GRAPH = path.join(REPO, "graph");
const RUNS = path.join(SWARM, "runs");
const DOI_PMID_CACHE = path.join(SWARM, ".cache", "reground", "doi-pmid");

const TODAY = "2026-09-21";
const TIERS = ["T1", "T2", "T3", "T4", "T5"];

const readJson = (f) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { return null; } };
const yq = (s) => JSON.stringify(String(s ?? "")); // YAML-safe double-quoted scalar

function weakerOf(a, b) { return TIERS[Math.max(TIERS.indexOf(a), TIERS.indexOf(b))]; }

// Published year straight from the resolver's disk cache (the reground run populated it).
function cachedYear(scheme, value) {
  const safe = String(value).replace(/[^A-Za-z0-9._-]/g, "_");
  try {
    const rec = JSON.parse(fs.readFileSync(path.join(SWARM, ".cache", "resolver", scheme, safe + ".json"), "utf8"));
    return rec?.record?.source_published ?? null;
  } catch { return null; }
}

// ---------- Pass B per-edge decisions (hand-authored; see file header) ----------
// [slug, evidenceIndex]: { from, relation, to, model_system, scope }
const D = {
  "acute-akathisia-multichannel-response-sequencing:0": {
    from: "compound/propranolol", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "NMA of antipsychotic-induced akathisia trials; the akathisia endpoint itself is what the source reports." },
  "adenosine-a2a-receptor-antagonism:7": {
    from: "receptor/adenosine-a2a", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "ANIMAL", scope: "primate haloperidol-induced movement-disorder endpoint; the akathisia attribution is the pathway's extrapolation, not this source's." },
  "alpha2a-adrenoceptor-agonism:0": {
    from: "compound/clonidine", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "open series / case reports; smallest clinical basis in the graph this round." },
  "amantadine-dual-arm-attribution:0": {
    from: "compound/amantadine", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "tardive dyskinesia trials with akathisia assessments; akathisia is a subset of the reported outcome." },
  "astrocytic-gaba-bestrophin-tonic-inhibition:0": {
    from: "mechanism/astrocytic-gaba-bestrophin-tonic-inhibition", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "CELL", scope: "glial source arm only (co-culture/slice); no akathisia endpoint in the source." },
  "bdnf-trkb-signaling-restoration:5": {
    from: "mechanism/bdnf-trkb-signaling-restoration", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "delivery-vehicle arm (exercise -> BDNF, psychiatric motor/affective outcomes); akathisia endpoint not measured." },
  "cns-penetrant-h1-antagonism:1": {
    from: "receptor/histamine-h1", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: null, model_system_note: "review of arousal anatomy", scope: "sedation arm of the pathway; no akathisia endpoint in the source." },
  "cystine-glutamate-antiporter-restoration:0": {
    from: "mechanism/cystine-glutamate-antiporter-restoration", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "NAC human signal is real but condition-dependent (positive bipolar/TTM, null cannabis/OCD); no akathisia trial." },
  "d2-occupancy-window-dose-individualisation:0": {
    from: "receptor/dopamine-d2", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "PET occupancy window (response 60-70%, EPS above ~78%); akathisia is one of the EPS endpoints." },
  "dopaminergic-polypharmacy-burden-audit:1": {
    from: "compound/metoclopramide", relation: "INDUCES", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "prokinetic-dose akathisia/dystonia in controlled GI use and regulatory reviews." },
  "dose-reduction-of-causative-agent:6": {
    from: "mechanism/dose-reduction-of-causative-agent", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "dose-reduction trials; Pass C flags that the cited source chiefly establishes a relapse trade-off, not the asserted rating improvement." },
  "evening-melanopsin-light-avoidance:0": {
    from: "mechanism/evening-melanopsin-light-avoidance", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "melatonin-suppression physiology only; akathisia relevance is the pathway's sleep-mediated claim." },
  "grm5-negative-allosteric-modulation:0": {
    from: "mechanism/grm5-negative-allosteric-modulation", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "anti-dyskinetic signal in PD L-DOPA dyskinesia: positive phase IIa, not reproduced in phase IIb." },
  "histamine-precursor-supplementation:1": {
    from: "receptor/histamine-h3", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: null, model_system_note: "review of autoreceptor pharmacology", scope: "H3 autoreceptor self-limiting feedback; no akathisia endpoint." },
  "htr2a-antagonism-slow-wave-sleep-restoration:0": {
    from: "receptor/5ht2a", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "slow-wave-sleep endpoint; akathisia relevance is the pathway's sleep-restoration claim." },
  "htr2a-gain-amplifier-family-rule:0": {
    from: "compound/pimavanserin", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "PD-psychosis endpoint establishes clinical tractability of selective 5-HT2A blockade; akathisia not the endpoint." },
  "hyperbolic-proportional-dose-tapering:1": {
    from: "mechanism/hyperbolic-proportional-dose-tapering", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "adjacent discontinuation syndromes (benzodiazepines, SSRIs), not akathisia itself." },
  "kappa-opioid-receptor-antagonism:3": {
    from: "receptor/kappa-opioid", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "MDD KOR programmes: target engagement without clinical separation; negative-signal scope." },
  "labile-iron-pool-sequestration-ferroptosis-resistance:1": {
    from: "mechanism/labile-iron-pool-sequestration-ferroptosis-resistance", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "TD-spectrum oxidative-marker finding; akathisia per se not separated." },
  "lc-striatal-adaptive-gain-explore-exploit:0": {
    from: "mechanism/lc-striatal-adaptive-gain-explore-exploit", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: null, model_system_note: "integrative theory/review", scope: "theory-level assignment of tonic LC-NE as gain parameter; no akathisia endpoint." },
  "lipophilic-beta-adrenoceptor-antagonism:0": {
    from: "compound/propranolol", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "NMA: propranolol reduces acute neuroleptic-induced akathisia vs placebo." },
  "locus-coeruleus-histaminergic-drive-suppression:0": {
    from: "receptor/histamine-h1", relation: "CONTRIBUTES_TO", to: "circuit/locus-coeruleus",
    model_system: null, model_system_note: "review of TMN->LC anatomy", scope: "TMN histamine innervation of LC via H1; akathisia relevance is downstream pathway framing." },
  "melatonin-mtnr1a-mtnr1b-agonism:1": {
    from: "compound/melatonin", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "ANIMAL", scope: "rodent haloperidol orofacial dyskinesia (tardive-spectrum model); not human akathisia." },
  "monoamine-depletion-psychiatric-safety-surveillance:1": {
    from: "mechanism/monoamine-depletion-psychiatric-safety-surveillance", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "safety-bounding arm: low psychiatric AE rates under titrated VMAT2 dosing." },
  "occult-iron-loss-source-audit:0": {
    from: "mechanism/occult-iron-loss-source-audit", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "donor-cohort ferritin decline with donation frequency (INTERVAL); akathisia relevance is the pathway's iron-balance claim." },
  "plasma-level-guided-taper-steering:0": {
    from: "mechanism/plasma-level-guided-taper-steering", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "TDM-guided dosing feasibility (target attainment, some clinical endpoints); akathisia endpoint not measured." },
  "postsynaptic-d2-supersensitivity-tardive:2": {
    from: "mechanism/postsynaptic-d2-supersensitivity-tardive", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "VMAT2 TD trials support drive-reduction improving the syndrome; mechanism attribution is the pathway's." },
  "propranolol-dual-arm-attribution:0": {
    from: "compound/propranolol", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "propranolol > placebo in randomised double-blind trials; the 'best-evidenced single agent in this corpus' clause is corpus-interpretive (Pass B's own confound note)." },
  "riluzole-presynaptic-glutamate-release-reduction:0": {
    from: "compound/riluzole", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "ALS survival trials establish tolerability of chronic antiglutamate exposure; no akathisia endpoint." },
  "serotonergic-htr2a-lc-excitation:1": {
    from: "compound/mirtazapine", relation: "TREATS", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "low-dose mirtazapine add-on improved neuroleptic-induced akathisia (RCT); receptor attribution is the pathway's inference." },
  "slc1a1-eaat3-neuronal-glutamate-clearance:0": {
    from: "mechanism/slc1a1-eaat3-neuronal-glutamate-clearance", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "ANIMAL", scope: "EAAC1-deficient mouse phenotype; akathisia relevance is the pathway's redox claim." },
  "sleep-fragmentation-microglial-priming-loop:0": {
    from: "mechanism/sleep-fragmentation-microglial-priming-loop", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "ANIMAL", scope: "mouse sleep-loss microglia/phagocytosis finding; akathisia relevance is the pathway's claim." },
  "social-evaluative-threat-stigma-arousal-amplification:0": {
    from: "mechanism/social-evaluative-threat-stigma-arousal-amplification", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_OBS", scope: "cortisol stress-response meta-analysis; akathisia relevance is the pathway's arousal-amplification claim." },
  "striatal-histamine-h2-cassette-lever:6": {
    from: "receptor/histamine-h2", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: null, model_system_note: "review of striatal cAMP pharmacology", scope: "H2 Gs-coupling/striatal expression; no akathisia endpoint." },
  "tlr4-microglial-priming-suppression:1": {
    from: "mechanism/tlr4-microglial-priming-suppression", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "minocycline add-on in early psychosis: some positive double-blind trials, later replications mixed." },
  "uncompetitive-nmda-channel-blockade:0": {
    from: "mechanism/uncompetitive-nmda-channel-blockade", relation: "CONTRIBUTES_TO", to: "phenotype/akathisia",
    model_system: "HUMAN_RCT", scope: "amantadine improves TD severity vs placebo in small randomised trials (NMA)." },
};

// ---------- nodes to create ----------
const NODE_DEFS = [
  // phenotype
  { dir: "phenotypes", slug: "akathisia", type: "phenotype", title: "Akathisia",
    body: "Inner restlessness with an urge to move, classically with neuroleptic exposure; the composite clinical endpoint every pathway in this seeding round targets. The graph keeps motor and subjective components as separate phenotype nodes (motor-restlessness, subjective-restlessness); component-specific edges must target those." },
  // circuits
  { dir: "circuits", slug: "locus-coeruleus", type: "circuit", title: "Locus coeruleus",
    body: "Noradrenergic nucleus; target of the histaminergic-drive-suppression pathway (TMN -> H1 -> LC firing). Created as the endpoint of edge E-000024-style anatomy claims." },
  // receptors
  { dir: "receptors", slug: "adenosine-a2a", type: "receptor", title: "Adenosine A2A receptor",
    body: "Striatopallidal GABAergic neuron receptor; antagonism counteracts D2-blockade-direction motor effects in primate haloperidol models (see graph edges). No UniProt accession verified this round -- add one only with a resolved source." },
  { dir: "receptors", slug: "dopamine-d2", type: "receptor", title: "Dopamine D2 receptor (DRD2)",
    body: "Primary antipsychotic target; the occupancy-window edge grounds the 60-70% response / >78% EPS window this pathway individualises within." },
  { dir: "receptors", slug: "histamine-h1", type: "receptor", title: "Histamine H1 receptor",
    body: "TMN arousal receptor; H1 blockade produces sedation and mediates TMN -> LC excitation (two edges this round)." },
  { dir: "receptors", slug: "histamine-h2", type: "receptor", title: "Histamine H2 receptor",
    body: "Gs-coupled, striatally expressed; sits inside the cAMP machinery processing dopamine signalling (review-grounded)." },
  { dir: "receptors", slug: "histamine-h3", type: "receptor", title: "Histamine H3 receptor",
    body: "Autoreceptor restraining further histamine release; makes steady-state histamine elevation self-limiting (review-grounded)." },
  { dir: "receptors", slug: "kappa-opioid", type: "receptor", title: "Kappa-opioid receptor (OPRK1)",
    body: "Target of MDD-directed KOR antagonist programmes; target engagement achieved, clinical separation not demonstrated." },
  // compounds
  { dir: "compounds", slug: "propranolol", type: "compound", title: "Propranolol",
    kinetic: { kinetic_class: "acute", onset_timescale: "minutes", reversibility: "reversible", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Lipophilic beta-adrenoceptor antagonist. The best-evidenced single agent for neuroleptic-induced akathisia in the Pass B grounding (three edges this round, all capped T3 by the underlying network meta-analysis). Created as the subject of treatment-efficacy edges." },
  { dir: "compounds", slug: "amantadine", type: "compound", title: "Amantadine",
    kinetic: { kinetic_class: "acute", onset_timescale: "days", reversibility: "unknown", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Uncompetitive NMDA-channel blocker with dopaminergic actions; randomised evidence in tardive dyskinesia with akathisia assessments (two edges this round, capped T3)." },
  { dir: "compounds", slug: "clonidine", type: "compound", title: "Clonidine",
    kinetic: { kinetic_class: "acute", onset_timescale: "hours", reversibility: "unknown", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Alpha-2 adrenoceptor agonist; improved neuroleptic-induced akathisia in small open series and case reports (edge capped T4 -- case-series design)." },
  { dir: "compounds", slug: "metoclopramide", type: "compound", title: "Metoclopramide",
    kinetic: { kinetic_class: "acute", onset_timescale: "minutes", reversibility: "reversible", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "D2-blocking antiemetic/prokinetic; produces akathisia and dystonia at prokinetic doses (INDUCES edge) -- the core fact behind the polypharmacy-burden audit pathway." },
  { dir: "compounds", slug: "melatonin", type: "compound", title: "Melatonin",
    kinetic: { kinetic_class: "neuromodulatory", onset_timescale: "hours", reversibility: "unknown", taper_context: "untested", approval_status: "otc_supplement" },
    body: "MTNR1A/1B agonist; attenuated haloperidol-induced orofacial dyskinesia and striatal oxidative stress in rodents (edge capped T1, model_system ANIMAL)." },
  { dir: "compounds", slug: "riluzole", type: "compound", title: "Riluzole",
    kinetic: { kinetic_class: "neuromodulatory", onset_timescale: "weeks", reversibility: "unknown", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Antiglutamate agent; prolongs survival in ALS -- grounding the tolerability of chronic human CNS antiglutamate exposure, not any akathisia endpoint." },
  { dir: "compounds", slug: "mirtazapine", type: "compound", title: "Mirtazapine",
    kinetic: { kinetic_class: "acute", onset_timescale: "days", reversibility: "reversible", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Alpha-2 antagonist antidepressant with 5-HT2A/2C, H1 and alpha-1 antagonism; low-dose add-on improved neuroleptic-induced akathisia in a double-blind RCT. Deliberately non-selective -- see the edge's confound_note." },
  { dir: "compounds", slug: "pimavanserin", type: "compound", title: "Pimavanserin",
    kinetic: { kinetic_class: "neuromodulatory", onset_timescale: "days", reversibility: "unknown", taper_context: "untested", approval_status: "approved_other_indication" },
    body: "Selective 5-HT2A inverse agonist; met its primary endpoint in Parkinson disease psychosis -- establishing clinical tractability of selective 5-HT2A blockade at tolerable doses." },
];

// ---------- helpers ----------
function frontmatterDict(lines) { return "---\n" + lines.join("\n") + "\n---\n"; }
function blockScalar(label, text, fmLines) {
  const t = String(text ?? "").trim();
  fmLines.push(label + ": >");
  for (const ln of t.split("\n")) fmLines.push("  " + ln);
}
function writeNode(def) {
  const dirPath = path.join(GRAPH, def.dir);
  fs.mkdirSync(dirPath, { recursive: true });
  const file = path.join(dirPath, def.slug + ".md");
  if (fs.existsSync(file)) return { written: false, file };
  const id = def.type + "/" + def.slug;
  const fm = [
    "id: " + yq(id),
    "type: " + def.type,
    "schema_version: 1",
    "title: " + yq(def.title),
    "aliases: []",
    "status: active",
  ];
  if (def.type === "compound") {
    for (const [k, v] of Object.entries(def.kinetic ?? {})) fm.push(k + ": " + yq(v));
    fm.push("external_ids: {}");
  }
  fm.push("created: " + TODAY, "last_review: " + TODAY, "reviewed_by: []");
  let body = "## Summary\n\n" + def.body + "\n";
  if (def.type === "compound") {
    body += "\n## Kinetic profile\n\nTemplate values copied as " + yq(def.kinetic?.kinetic_class) + "/"
      + yq(def.kinetic?.onset_timescale) + "; do not read pharmacokinetic precision into them.\n"
      + "\n## Taper context\n\nUntested this round.\n";
  }
  body += "\n## Open questions\n\n- Which of this node's claims are actually load-bearing in the edges that cite it?\n";
  fs.writeFileSync(file, frontmatterDict(fm) + "\n" + body);
  return { written: true, file };
}

// ---------- Pass C CONTRADICTS identifiers ----------
function parseEvidenceId(raw) {
  const s = String(raw ?? "").trim();
  let m = s.match(/^PMID:?\s*([0-9]{6,9})$/i);
  if (m) return { scheme: "pmid", value: m[1] };
  m = s.match(/^DOI:?\s*(10\.\S+?)\.?$/i) || s.match(/^(10\.\d{4,9}\/\S+?)\.?$/);
  if (m) return { scheme: "doi", value: m[1] };
  return null;
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function europePmcDoiToPmid(doi) {
  const safe = doi.replace(/[^A-Za-z0-9._-]/g, "_");
  const cacheFile = path.join(DOI_PMID_CACHE, safe + ".json");
  const cached = readJson(cacheFile);
  if (cached) return cached;
  const url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=" +
    encodeURIComponent('DOI:"' + doi + '"') + "&format=json&pageSize=1";
  let out = { doi, pmid: null, reason: null };
  for (let i = 0; i < 3; i++) {
    try {
      const res = await fetch(url, { headers: { "User-Agent": "akathisia-research-program/0.1" } });
      if (res.ok) {
        const j = await res.json();
        const hit = j?.resultList?.result?.[0] ?? null;
        const pmid = hit && hit.source === "MED" && hit.id ? String(hit.id) : null;
        out = { doi, pmid, reason: pmid ? null : "no MEDLINE record for this DOI in Europe PMC" };
        fs.mkdirSync(DOI_PMID_CACHE, { recursive: true });
        fs.writeFileSync(cacheFile, JSON.stringify(out, null, 2));
        await sleep(1100); // shared 1 req/s budget
        return out;
      }
      if (res.status === 429 || res.status >= 500) { await sleep(4000 * 2 ** i); continue; }
      out.reason = "Europe PMC HTTP " + res.status;
      fs.mkdirSync(DOI_PMID_CACHE, { recursive: true });
      fs.writeFileSync(cacheFile, JSON.stringify(out, null, 2));
      return out;
    } catch (e) { await sleep(4000 * 2 ** i); }
  }
  fs.mkdirSync(DOI_PMID_CACHE, { recursive: true });
  fs.writeFileSync(cacheFile, JSON.stringify(out, null, 2));
  return out;
}

// ---------- main ----------
const reg = readJson(path.join(RUNS, "reground-2026-09-21.json"));
if (!reg || !Array.isArray(reg.runs) || !reg.runs.length) {
  console.error("populate-graph: no reground JSON at swarm/runs/reground-2026-09-21.json");
  process.exit(2);
}
const run = reg.runs[reg.runs.length - 1];
const passB = run.edges.filter((e) => e.verdict === "CONFIRMED" || e.verdict === "TIER_MISMATCH");

const refusals = [];
const passBSelected = [];
for (const e of passB) {
  const key = e.slug + ":" + e.evidence_index;
  const d = D[key];
  if (!d) { refusals.push({ slug: e.slug, eidx: e.evidence_index, reason: "no hand-authored decision entry (BUG)" }); continue; }
  const oks = e.resolutions.filter((r) => r.ok);
  if (!oks.length) { refusals.push({ slug: e.slug, eidx: e.evidence_index, reason: "no resolvable identifier (constraint 11)" }); continue; }
  passBSelected.push({ e, d, oks });
}

// FALSIFIED pathways -> CONTRADICTS challenges with resolvable evidence_id
const cFiles = fs.readdirSync(path.join(RUNS, "C")).filter((f) => f.endsWith(".json")).sort();
const contradicts = [];
const falsifiedSeen = new Set();
for (const f of cFiles) {
  const rec = readJson(path.join(RUNS, "C", f));
  if (!rec || rec.verdict !== "FALSIFIED") continue;
  falsifiedSeen.add(rec.slug);
  for (const ch of rec.challenges ?? []) {
    if (ch.polarity !== "CONTRADICTS") continue;
    const id = parseEvidenceId(ch.evidence_id);
    if (!id) continue;
    contradicts.push({ slug: rec.slug, ch, id });
  }
}

// resolve CONTRADICTS identifiers
const contraResolved = [];
for (const c of contradicts) {
  let id = c.id;
  let cap = null, title = null, journal = null, year = null, srcClass = null, note = "";
  let gotRecord = false;
  if (id.scheme === "pmid") {
    const r = await resolveId("pmid", id.value);
    if (r.ok) {
      gotRecord = true;
      cap = r.record.tier_cap; title = r.record.title; journal = r.record.journal; year = r.record.source_published;
      srcClass = cap?.source_class ?? r.record.source_class_hint;
    } else note = "pmid " + id.value + " did not resolve: " + (r.reason ?? "");
  } else {
    const link = await europePmcDoiToPmid(id.value);
    if (link.pmid) {
      const r = await resolveId("pmid", link.pmid);
      if (r.ok) {
        gotRecord = true;
        cap = r.record.tier_cap; title = r.record.title; journal = r.record.journal; year = r.record.source_published;
        srcClass = cap?.source_class ?? r.record.source_class_hint;
        id = { scheme: "pmid", value: link.pmid };
        note = "DOI " + c.id.value + " -> PMID " + link.pmid;
      } else note = "DOI " + c.id.value + " -> PMID " + link.pmid + " failed to resolve: " + (r.reason ?? "");
    } else {
      const dr = await resolveId("doi", id.value);
      if (dr.ok) {
        gotRecord = true;
        title = dr.record.title; journal = dr.record.journal; year = dr.record.source_published;
        srcClass = dr.record.source_class_hint;
        note = "no MEDLINE PMID for DOI " + c.id.value + "; Crossref record only";
      } else note = "DOI " + c.id.value + " unresolved: " + (dr.reason ?? link.reason ?? "");
    }
  }
  if (!gotRecord) {
    refusals.push({ slug: c.slug, eidx: c.ch.evidence_id, reason: "identifier unresolved (constraint 11): " + note });
    continue;
  }
  if (!srcClass || !cap || !cap.tier) {
    // A record exists but the registry states no design (pubtype list empty, or
    // Crossref gives only "journal-article"). Per the resolver's own rule -- "classify
    // from the record itself; do not default upward" -- the design cap is UNKNOWN, so
    // the edge takes the conservative T3 ceiling until someone reads the record and
    // classifies it. The rationale is written into the edge body.
    srcClass = "PRIMARY_PEER_REVIEWED";
    cap = { tier: "T3", source_class: "PRIMARY_PEER_REVIEWED",
      rationale: "peer-reviewed record but study design not classifiable from registry metadata; conservative T3 cap pending record-level classification" };
  }
  contraResolved.push({ ...c, id, cap, title, journal, year, srcClass, note });
}

// ---------- emit nodes ----------
let nodesWritten = 0;
for (const def of NODE_DEFS) { const r = writeNode(def); if (r.written) nodesWritten++; }
const mechSlugs = new Set();
for (const { e } of passBSelected) if (e && D[e.slug + ":" + e.evidence_index].from.startsWith("mechanism/")) mechSlugs.add(e.slug);
for (const c of contraResolved) mechSlugs.add(c.slug);
for (const slug of mechSlugs) {
  const falsified = falsifiedSeen.has(slug);
  const r = writeNode({
    dir: "mechanisms", slug, type: "mechanism", title: slug.replace(/-/g, " ").replace(/\b\w/g, (m) => m.toUpperCase()),
    body: "Named causal chain imported from the akapath pathway record `" + slug + "` (2026-09-21 seeding round). "
      + "The akathisia attribution is this node's hypothesis; what the literature actually supports lives on the edges pointing here. "
      + (falsified ? "The Pass C adversarial pass returned verdict FALSIFIED for this pathway (swarm/runs/C/" + slug + ".json); its CONTRADICTS edges are in the graph.\n"
        : "Pass B grounding lives in swarm/runs/B/" + slug + ".json; the publication-type re-grounding is swarm/runs/reground-2026-09-21.json.\n"),
  });
  if (r.written) nodesWritten++;
}

// ---------- emit edges ----------
let eid = 2; // E-000003 next
const nextId = () => { eid += 1; return "E-" + String(eid).padStart(6, "0"); };
let edgesWritten = 0;
const skippedExisting = [];
const edgeIndex = [];

function emitEdge({ id, from, to, relation, polarity, tier, source_class, grounding, model_system,
  asserted_by, body, confound, non_selective }) {
  const dir = path.join(GRAPH, "edges");
  fs.mkdirSync(dir, { recursive: true });
  const file = path.join(dir, id + ".md");
  if (fs.existsSync(file)) {
    // No clobber: edge ids are permanent once committed. A rerun over changed inputs
    // must never silently rewrite an existing id; the skip is reported in the summary.
    skippedExisting.push(id);
    return;
  }
  const fm = [
    "id: " + yq(id),
    "schema_version: 2",
    "from: " + yq(from),
    "to: " + yq(to),
    "relation: " + relation,
    "polarity: " + polarity,
    "epistemic: OBSERVED",
    "tier: " + tier,
    "source_class: " + source_class,
    "sponsor_conflict: false",
    "independent_sources: 1",
    "grounding:",
    ...grounding.map((g) => "  - " + g.scheme + ": " + yq(g.value)),
    "quantitative: null",
    "model_system: " + (model_system ? model_system : "null"),
    "corpus_counts: null",
    "derivation_path: []",
    "reasoning_step: null",
    "reasoning_grounding: []",
    "scope_note: null",
    "non_selective: " + (non_selective ? "true" : "false"),
  ];
  if (non_selective && confound) blockScalar("confound_note", confound, fm);
  else fm.push("confound_note: null");
  fm.push("asserted_by: " + yq(asserted_by));
  fm.push("reviewed_by: []");
  fm.push("retrieved: " + TODAY);
  fm.push("source_published: " + (body.source_published ? yq(body.source_published) : "null"));
  fm.push("last_review: " + TODAY);
  fs.writeFileSync(file, frontmatterDict(fm) + "\n" + body.text + "\n");
  edgesWritten++;
  edgeIndex.push(id + " | " + from + " -> " + to + " | " + relation + "/" + polarity + " | " + tier + " | " + source_class);
}

for (const { e, d, oks } of passBSelected) {
  const id = nextId();
  const first = oks[0];
  let capTier = first.tier_cap?.tier ?? null;
  let tier = capTier && TIERS.includes(capTier) ? weakerOf(e.claimed_tier_ceiling, capTier) : e.claimed_tier_ceiling;
  if (e.demoted_tier) tier = e.demoted_tier.new;
  const sourceClass = first.tier_cap?.source_class ?? "PRIMARY_PEER_REVIEWED";
  const resolutionLines = oks.map((r) => "- " + r.scheme + ":" + r.value + " -- \"" + (r.title ?? "?") + "\""
    + (r.journal ? " (" + r.journal + (cachedYear(r.scheme, r.value) ? ", " + cachedYear(r.scheme, r.value) : "") + ")" : "")
    + (r.design_class ? "; design_class " + r.design_class + (r.tier_cap?.tier ? ", cap " + r.tier_cap.tier : ", no pubtype cap (record-classified)") : ""));
  const parts = [];
  parts.push(e.claim.trim());
  parts.push("Basis (Pass B chain of custody): " + (e.chain_of_custody ?? "not recorded").trim());
  parts.push("Resolution:\n" + resolutionLines.join("\n"));
  if (e.demoted_tier) parts.push("Tier: claimed " + e.demoted_tier.old + ", demoted to " + e.demoted_tier.new
    + " -- " + e.demoted_tier.because + " (docs/EPISTEMICS.md cap; computed by swarm/tools/reground.mjs).");
  else parts.push("Tier: " + tier + " within the design-class cap (no demotion computed by the T3 re-grounding).");
  parts.push("Scope: " + d.scope + " Epistemic: OBSERVED for the claim's factual core above; where the source reports a pathway arm rather than akathisia itself, the akathisia attribution remains the pathway's claim.");
  if (e.confound_note) parts.push("Confound (Pass B): " + e.confound_note.trim());
  parts.push("Source record: swarm/runs/B/" + e.slug + ".json edges[" + e.evidence_index + "]; re-grounded 2026-09-21 (swarm/tools/reground.mjs, run 2).");
  const nonSel = d.from.startsWith("compound/mirtazapine");
  const year = cachedYear(oks[0].scheme, oks[0].value);
  emitEdge({
    id, from: d.from, to: d.to, relation: d.relation, polarity: "SUPPORTS",
    tier, source_class: sourceClass, grounding: oks.map((r) => ({ scheme: r.scheme, value: r.value })),
    model_system: d.model_system, asserted_by: "roles/grounder",
    confound: nonSel ? "Mirtazapine antagonizes 5-HT2A/2C, H1 and alpha-1 receptors and is sedating; the measured benefit cannot be attributed to 5-HT2A blockade without a selective probe. A selective 5-HT2A agent tested against this phenotype would resolve it." : null,
    non_selective: nonSel,
    body: { text: parts.join("\n\n"), source_published: year },
  });
}

for (const c of contraResolved) {
  const id = nextId();
  const parts = [];
  parts.push("Pass C skeptic challenge (severity " + c.ch.severity + "; attack surface: " + c.ch.attack_surface
    + ") falsifying pathway `" + c.slug + "`.");
  parts.push("Claim targeted: " + c.ch.claim_targeted.trim());
  parts.push("Argument: " + c.ch.argument.trim());
  parts.push("Experiment that would resolve it: " + c.ch.experiment_needed.trim());
  parts.push("Grounding resolution: " + c.id.scheme + ":" + c.id.value + " -- \"" + (c.title ?? "?") + "\""
    + (c.journal ? " (" + c.journal + (c.year ? ", " + c.year : "") + ")" : "")
    + (c.note ? "; " + c.note : "")
    + (c.cap.tier ? "; design-class cap " + c.cap.tier + (c.cap.rationale ? " (" + c.cap.rationale + ")" : "") : ""));
  parts.push("Pathway verdict: FALSIFIED (swarm/runs/C/" + c.slug + ".json). Epistemic: OBSERVED for the contradicting fact the source reports; the falsification logic is the Skeptic's argument, recorded above in full.");
  emitEdge({
    id, from: "mechanism/" + c.slug, to: "phenotype/akathisia", relation: "CONTRADICTS",
    polarity: "CONTRADICTS", tier: c.cap.tier, source_class: c.srcClass,
    grounding: [{ scheme: c.id.scheme, value: c.id.value }],
    model_system: null, asserted_by: "roles/skeptic", confound: null, non_selective: false,
    body: { text: parts.join("\n\n"), source_published: c.year ?? null },
  });
}

// ---------- summary ----------
const summary = {
  passB_candidates: passB.length,
  passB_selected: passBSelected.length,
  falsified_pathways: falsifiedSeen.size,
  contradicts_challenges_resolvable: contradicts.length,
  contradicts_written: contraResolved.length,
  nodes_written: nodesWritten,
  edges_written: edgesWritten,
  edges_skipped_existing: skippedExisting,
  refusals,
  network_requests: networkRequestCount(),
};
console.log(JSON.stringify(summary, null, 2));
console.log("edge index:");
for (const l of edgeIndex) console.log("  " + l);
