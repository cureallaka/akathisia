// EPS roll-up across the merged compound graphs (graphs2/) — ZERO OpenEvidence asks.
// Deterministic, offline, label- and condition-text only. Produces:
//   data/eps-rollup.json        machine-readable: per-bucket + per-compound EPS exposure
//   EPS-ROLLUP-<date>.md        the human report (this session's deliverable)
// Purpose (IDEAS.md §3 "EPS as its own category" + §4A derivation): the hints-first candidate list
// for the redesigned akathisia pass, and the join targets for the EPS condition-map pass.
// Mechanism research only — not dosing or medical guidance; label-text matching, not a verdict.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); // pathways/
const read = (f, d) => fs.existsSync(path.join(PW, f)) ? JSON.parse(fs.readFileSync(path.join(PW, f), "utf8")) : d;
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };

const items = read("items.json", []);
const byId = new Map(items.map(it => [it.id, it]));
const DATE = new Date().toISOString().slice(0, 10);

// Curated EPS term list (IDEAS.md §3). Case-insensitive label regexes; buckets are independent
// (a "tardive dyskinesia" label hits both `tardive` and `dyskinesia`). restless_legs is a FLAG,
// excluded from the candidate union (RLS is not akathisia). NMS is EPS-adjacent but distinct — not a bucket.
const BUCKETS = [
  ["akathisia", /akathisi/i],
  ["tardive", /tardive/i],
  ["dyskinesia", /dyskinesi/i],
  ["dystonia", /dystoni/i],
  ["parkinsonism", /parkinson/i],
  ["bradykinesia", /bradykinesi/i],
  ["rigidity", /\brigidity|cogwheel/i],
  ["tremor", /\btremor/i],
  ["rabbit_syndrome", /rabbit syndrome/i],
  ["extrapyramidal", /extrapyramidal|\beps\b/i],
  ["catalepsy", /cataleps/i],
];
const FLAG_RESTLESS_LEGS = /restless legs/i;
const CLINICAL_KINDS = new Set(["indication", "adverse_effect", "clinical_effect"]);
const PHENOTYPE_KINDS = new Set(["phenotype"]);

const graphsDir = path.join(PW, "graphs2");
const files = fs.readdirSync(graphsDir).filter(f => f.endsWith(".json")).sort();
const kindDist = {};
const perBucket = Object.fromEntries(BUCKETS.map(([b]) => [b, { compounds: [], clinical: 0, pathway: 0, mechanism_layer_only: 0 }]));
const conditionHits = {}; // bucket -> Map(id -> count) — condition-string-only signal, counted separately
for (const [b] of BUCKETS) conditionHits[b] = {};
const candidates = [];
const silent = [];
let restlessLegsOnly = 0;

for (const f of files) {
  const id = f.replace(/\.json$/, "");
  const g = JSON.parse(fs.readFileSync(path.join(graphsDir, f), "utf8"));
  const it = byId.get(id);
  const name = it?.name || g.compound?.name || id;
  const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])];
  const edges = [...(g.edges || []), ...(g.overflow?.edges || [])];
  for (const n of nodes) if (n.kind) kindDist[n.kind] = (kindDist[n.kind] || 0) + 1;

  // node id -> unique evidence grades of edges touching it
  const nodeGrades = new Map();
  for (const e of edges) {
    const gr = e.evidence?.grade || null;
    for (const nid of [e.source, e.target]) {
      if (!nid) continue;
      if (!nodeGrades.has(nid)) nodeGrades.set(nid, new Set());
      if (gr) nodeGrades.get(nid).add(gr);
    }
  }

  const bucketHits = {}; // bucket -> hits[]
  let hitAnyLabel = false, anyClinical = false, anyPheno = false, anyMech = false, anyCausal = false, anyTherapeutic = false;
  let rlsHit = false, condOnly = 0;
  const condBuckets = new Map(); // bucket -> count

  for (const n of nodes) {
    if (!n.label) continue;
    if (FLAG_RESTLESS_LEGS.test(n.label)) rlsHit = true;
    for (const [b, re] of BUCKETS) {
      if (!re.test(n.label)) continue;
      (bucketHits[b] ||= []).push({
        node_id: n.id, label: n.label, layer: n.layer ?? null, kind: n.kind || null,
        primary_id: n.primary_id || null, tier: n.tier || null,
        edge_grades: [...(nodeGrades.get(n.id) || [])].sort(),
      });
      hitAnyLabel = true;
      if (CLINICAL_KINDS.has(n.kind)) { anyClinical = true; if (n.kind === "adverse_effect") anyCausal = true; if (n.kind !== "adverse_effect") anyTherapeutic = true; }
      else if (PHENOTYPE_KINDS.has(n.kind)) anyPheno = true;
      else anyMech = true;
    }
  }
  // condition strings on edges (secondary signal — a compound whose graphs mention "Parkinson's disease adjunct"
  // only as an edge condition, with no EPS node label)
  for (const e of edges) {
    const cond = e.condition?.applies_when;
    if (!cond) continue;
    if (FLAG_RESTLESS_LEGS.test(cond)) rlsHit = true;
    for (const [b, re] of BUCKETS) {
      if (!re.test(cond)) continue;
      condBuckets.set(b, (condBuckets.get(b) || 0) + 1);
      if (!hitAnyLabel) condOnly = condOnly; // counted per bucket below regardless
    }
  }

  const bucketsHit = BUCKETS.filter(([b]) => (bucketHits[b] || []).length).map(([b]) => b);
  const condBucketsHit = [...condBuckets.entries()].map(([b, c]) => ({ bucket: b, n: c }));
  const exposure = anyClinical ? "clinical" : (anyPheno || anyMech) ? "pathway" : (condBucketsHit.length ? "condition_only" : "none");
  const roleHints = [anyCausal ? "causal" : null, anyTherapeutic ? "therapeutic" : null].filter(Boolean);

  for (const [b, hits] of Object.entries(bucketHits)) {
    perBucket[b].compounds.push({ id, name, hits });
    if (anyClinical) perBucket[b].clinical++;
    else if (anyPheno || anyMech) perBucket[b].pathway++;
    else perBucket[b].mechanism_layer_only++;
  }
  for (const { bucket, n } of condBucketsHit) conditionHits[bucket][id] = n;

  if (exposure === "none") { silent.push(id); if (rlsHit) restlessLegsOnly++; continue; }
  const topHits = BUCKETS.flatMap(([b]) => (bucketHits[b] || []).map(h => ({ ...h, bucket: b })))
    .sort((a, b) => (CLINICAL_KINDS.has(b.kind) - CLINICAL_KINDS.has(a.kind)) || a.layer - b.layer).slice(0, 2)
    .map(h => `[${h.bucket}] ${String(h.label).slice(0, 80)}`);
  candidates.push({
    id, name, exposure, role_hints: roleHints, buckets: bucketsHit,
    n_label_hits: BUCKETS.reduce((s, [b]) => s + (bucketHits[b]?.length || 0), 0),
    n_condition_hits: condBucketsHit.reduce((s, x) => s + x.n, 0),
    top_hits: topHits,
  });
  if (rlsHit && !hitAnyLabel) restlessLegsOnly++;
}

candidates.sort((a, b) => a.name.localeCompare(b.name, undefined, { sensitivity: "base" }));
silent.sort();

const bucketCounts = BUCKETS.map(([b]) => ({
  bucket: b,
  compounds: perBucket[b].compounds.length,
  clinical: perBucket[b].clinical,
  pathway: perBucket[b].pathway,
  mechanism_layer_only: perBucket[b].mechanism_layer_only,
  condition_string_only: Object.keys(conditionHits[b]).length,
}));

const out = {
  banner: "HYPOTHESIS-ADJACENT ROLL-UP — deterministic label/condition-text aggregation over graphs2/; zero OpenEvidence asks. Mechanism research only, not evidence, not dosing or medical guidance.",
  generated: new Date().toISOString(),
  source: "pathways/graphs2/*.json (242 merged graphs; label text + edge condition.applies_when only — notes not searched)",
  method: {
    buckets: Object.fromEntries(BUCKETS),
    restless_legs: "flag only, excluded from the candidate union (RLS is not akathisia)",
    exposure: "clinical = ≥1 EPS hit on an indication/adverse_effect/clinical_effect node; pathway = EPS hits on phenotype/mechanism-layer nodes only; condition_only = no EPS label but an EPS edge condition",
    clinical_kinds: [...CLINICAL_KINDS],
  },
  kind_distribution: kindDist,
  bucket_counts: bucketCounts,
  condition_hits: conditionHits,
  candidates,
  eps_silent: silent,
};
writeAtomic(path.join(PW, "data", "eps-rollup.json"), JSON.stringify(out, null, 1));

// ---- report ----
const md = [];
md.push(`# EPS roll-up across the compound graphs — ${DATE}`);
md.push("");
md.push(`*${out.banner}*`);
md.push("");
md.push(`Source: \`graphs2/\` merged graphs, **${candidates.length + silent.length} of 242 items scanned** (label text + edge conditions only; node notes not searched).`);
md.push("");
md.push("## Bucket counts");
md.push("");
md.push("| bucket | compounds with ≥1 hit | of which clinical-layer | phenotype | mechanism-layer only | condition-string only |");
md.push("|---|---|---|---|---|---|");
for (const b of bucketCounts) md.push(`| ${b.bucket} | ${b.compounds} | ${b.clinical} | ${b.pathway} | ${b.mechanism_layer_only} | ${b.condition_string_only} |`);
md.push("");
md.push(`**Hints-first candidate list (any EPS label hit): ${candidates.length} compounds** — the sparse asking set for the redesigned akathisia pass. Exposure classes: clinical = the graph itself carries EPS at its indication/adverse/clinical layer; pathway = EPS appears only on phenotype/mechanism nodes; condition_only = EPS exists only in an edge condition.`);
md.push("");
md.push("## Candidates (sorted by name)");
md.push("");
md.push("| id | name | exposure | role hints | buckets | top hits |");
md.push("|---|---|---|---|---|---|");
for (const c of candidates) {
  md.push(`| ${c.id} | ${c.name} | ${c.exposure} | ${c.role_hints.join("+") || "—"} | ${c.buckets.join(", ")} | ${c.top_hits.map(h => h.replace(/\|/g, "\\|")).join("; ")} |`);
}
md.push("");
md.push(`## EPS-silent: ${silent.length} compounds`);
md.push("");
md.push("No EPS term in any node label or edge condition. Full list in `data/eps-rollup.json` (`eps_silent`). First 30:");
md.push("");
md.push(silent.slice(0, 30).map(id => `${id} (${byId.get(id)?.name || id})`).join(" · ") + (silent.length > 30 ? ` — and ${silent.length - 30} more` : ""));
md.push("");
md.push(`Restless-legs-only flags (RLS matched but no EPS bucket): ${restlessLegsOnly}.`);
md.push("");
md.push("## Caveats");
md.push("");
md.push("- Label-text matching is a **hint**, not a verdict: a compound can be EPS-relevant with no label carrying the term, and a 'treats parkinsonism' indication is the opposite polarity of an 'extrapyramidal adverse effect'. The `role_hints` column only separates causal (adverse_effect) from therapeutic (indication/clinical_effect) signals; phenotype/mechanism hits are neither.");
md.push("- Buckets are independent string flags — 'tardive dyskinesia' counts in both `tardive` and `dyskinesia`; no clinical knowledge is implied by any bucket.");
md.push("- Node notes and edge `via`/quant fields are not searched; ontology IDs (`primary_id`) ride along on every hit in the JSON for the condition-graph join.");
md.push("- Zero OpenEvidence asks were made to produce this file.");
writeAtomic(path.join(PW, `EPS-ROLLUP-${DATE}.md`), md.join("\n") + "\n");

const tally = { candidates: candidates.length, silent: silent.length, clinical: candidates.filter(c => c.exposure === "clinical").length, pathway: candidates.filter(c => c.exposure === "pathway").length, condition_only: candidates.filter(c => c.exposure === "condition_only").length };
console.log(`EPS roll-up: ${candidates.length} EPS-touched, ${silent.length} EPS-silent of ${candidates.length + silent.length} graphs -> data/eps-rollup.json + EPS-ROLLUP-${DATE}.md`);
console.log(JSON.stringify(tally), JSON.stringify(bucketCounts));
