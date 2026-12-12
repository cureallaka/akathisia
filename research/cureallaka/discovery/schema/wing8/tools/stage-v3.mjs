// stage-v3.mjs -- T7. For each CLEARED lead, deduplicated by (PMID, readout slug), writes
// W8/staged/readouts/<slug>.md (once per slug) and W8/staged/edges/W8-<nnn>.md in the shape of
// Appendix A. The edge body is the verbatim abstract sentence quoted by the clearing judge
// (or the arbiter when the arbiter cleared it), then the pilot line. Frontmatter is built by
// code (never composed by hand), in a strict quoted-scalar style the validator parses.
//
// The clearing judge's quote: both judges SUPPORTED -> J1's quote; exactly one SUPPORTED and
// the arbiter SUPPORTED (non-load-bearing) -> the arbiter's quote. verification.quote_check is
// recomputed with quoteInAbstract over the panel's own haystack (title + " " + abstract).
//
// usage: node stage-v3.mjs
import fs from "node:fs";
import path from "node:path";
import {
  W8, WORK, readJSONL, writeJSONL, readJSON,
} from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";

const PILOT_LINE = "Wing-8 pilot, registration schema-wing8-pilot-v1.";
const DATE = "2026-10-02"; // the pilot's date per the handoff title; not wall-clock
const MODELS = {
  j1: "z-ai/glm-5.3-flash",
  j2: "anthropic/claude-opus-5.5",
  arbiter: "openai/gpt-6-astra",
};

const constructOf = (kind, readout) => {
  if (["RATING_SCALE", "CLINICAL_INTERVIEW", "OTHER"].includes(kind)) return "GLOBAL";
  if (["ACTIGRAPHY", "ACCELEROMETRY"].includes(kind)) return "OBJECTIVE_MOTOR";
  if (["ELECTROPHYSIOLOGY", "AUTONOMIC", "MRI"].includes(kind)) return "PHYSIOLOGICAL";
  if (kind === "PET") return String(readout).toUpperCase().includes("FDG") ? "PHYSIOLOGICAL" : "PHARMACOLOGICAL_CAUSE";
  if (kind === "SPECT") return "PHARMACOLOGICAL_CAUSE";
  if (["BLOOD_BIOMARKER", "GENETIC"].includes(kind)) return "RISK_MARKER";
  return null;
};

const slugify = (s) => String(s ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
  .toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "").replace(/-{2,}/g, "-");

const verdicts = readJSONL(path.join(W8, "runs", "panel", "verdicts.jsonl")).filter((r) => r.pass === "first");
const grounding = new Map(readJSONL(path.join(W8, "runs", "grounding.jsonl")).filter((r) => r.lead_id).map((r) => [r.lead_id, r]));
const groundRaw = new Map(readJSONL(path.join(WORK, "ground-raw.jsonl")).map((r) => [r.key, r]));
// abstracts + records keyed by pmid
const byPmid = new Map();
for (const r of groundRaw.values()) {
  if (r.pmid && r.record && r.abstract) byPmid.set(String(r.pmid), r);
}

const seatQuote = (itemId, seat) => {
  const f = path.join(WORK, "panel", "first", seat, `${itemId}.json`);
  const raw = readJSON(f);
  return raw.sanitized?.quote?.trim() ?? "";
};

// cleared leads, deterministic order (run, record_n, item_id)
const cleared = verdicts
  .filter((r) => r.final_state === "CLEARED" && r.set === "lead" && grounding.has(r.item_id))
  .sort((a, b) => (grounding.get(a.item_id).run - grounding.get(b.item_id).run) ||
    (grounding.get(a.item_id).record_n - grounding.get(b.item_id).record_n) ||
    a.item_id.localeCompare(b.item_id));

// dedup by (pmid, slug)
const seen = new Set();
const edges = [];
const droppedDup = [];
for (const v of cleared) {
  const g = grounding.get(v.item_id);
  const slug = slugify(g.readout);
  const key = `${g.pmid}::${slug}`;
  if (!g.pmid) throw new Error(`cleared lead ${v.item_id} has no PMID`);
  if (seen.has(key)) { droppedDup.push(v.item_id); continue; }
  seen.add(key);

  // clearing judge + quote
  let quote = null;
  const bothJudges = v.j1.verdict === "SUPPORTED" && v.j2.verdict === "SUPPORTED";
  const arbCleared = v.arbiter_called && v.arbiter?.verdict === "SUPPORTED";
  if (bothJudges) quote = seatQuote(v.item_id, "j1") || seatQuote(v.item_id, "j2");
  else if (arbCleared) quote = seatQuote(v.item_id, "arbiter");
  else throw new Error(`cleared lead ${v.item_id} without a clearing verdict`);
  if (!quote) throw new Error(`no clearing quote for ${v.item_id}`);

  // quote status over the panel's haystack
  const paper = byPmid.get(String(g.pmid));
  if (!paper) throw new Error(`abstract not found for pmid ${g.pmid} (${v.item_id})`);
  const quoteCheck = quoteInAbstract(quote, `${paper.record.title} ${paper.abstract}`);
  if (quoteCheck === "ABSENT") throw new Error(`clearing quote ABSENT for ${v.item_id}`);

  // labels: the panel's combined label when decisive, else the lead's own declared field
  // (grounding.jsonl always carries the lead-declared species/scope of the record)
  const speciesLabel = ["HUMAN", "ANIMAL", "IN_VITRO", "MIXED"].includes(v.labels.species)
    ? v.labels.species : g.species;
  const scopeLabel = ["AKATHISIA", "EPS_GENERAL", "OTHER_CONDITION"].includes(v.labels.scope)
    ? v.labels.scope : g.scope;
  const clinicalForm = v.labels.clinical_form === "DISAGREE" || v.labels.clinical_form == null
    ? "UNCLASSIFIABLE" : v.labels.clinical_form;

  const humanEvidence = scopeLabel === "AKATHISIA" && speciesLabel === "HUMAN" ? "DIRECT"
    : scopeLabel === "EPS_GENERAL" ? "EXTRAPOLATED_EPS_GENERAL"
      : scopeLabel === "OTHER_CONDITION" ? "EXTRAPOLATED_OTHER_CONDITION"
        : "NONE";
  const modelSystem = g.design_class === "RCT" ? "HUMAN_RCT"
    : ["HUMAN", "MIXED"].includes(speciesLabel) ? "HUMAN_OBS"
      : speciesLabel === "ANIMAL" ? "ANIMAL"
        : speciesLabel === "IN_VITRO" ? "CELL"
          : "HUMAN_OBS"; // species never null: grounding.jsonl always carries the lead's value
  const tier = g.tier_cap ?? "T4"; // Appendix A: T4 when the cap is null
  const sourceClass = g.source_class ?? "PRIMARY_PEER_REVIEWED";
  const reviewedBy = arbCleared
    ? [MODELS.j1, MODELS.j2, MODELS.arbiter] : [MODELS.j1, MODELS.j2];

  edges.push({
    item_id: v.item_id, run: g.run, record_n: g.record_n,
    slug, kind: g.kind, readout: g.readout, polarity: g.polarity,
    pmid: String(g.pmid), quote, quoteCheck, tier, sourceClass, modelSystem,
    clinicalForm, humanEvidence, reviewedBy,
    source_published: paper.record.source_published ?? String(g.year ?? ""),
  });
}

// ---- readout nodes (once per slug) ----
const slugs = [...new Set(edges.map((e) => e.slug))];
const kindBySlug = new Map();
const readoutBySlug = new Map();
for (const e of edges) {
  if (!kindBySlug.has(e.slug)) { kindBySlug.set(e.slug, e.kind); readoutBySlug.set(e.slug, e.readout); }
}
const stagedDir = path.join(W8, "staged");
fs.rmSync(stagedDir, { recursive: true, force: true });
fs.mkdirSync(path.join(stagedDir, "readouts"), { recursive: true });
fs.mkdirSync(path.join(stagedDir, "edges"), { recursive: true });

for (const slug of slugs) {
  const kind = kindBySlug.get(slug);
  const readout = readoutBySlug.get(slug);
  const construct = constructOf(kind, readout);
  if (!construct) throw new Error(`no construct for kind ${kind}`);
  const fm = [
    `id: "readout/${slug}"`,
    "type: readout",
    "schema_version: 3",
    `title: ${JSON.stringify(readout)}`,
    "aliases: []",
    "status: active",
    `created: ${DATE}`,
    `last_review: ${DATE}`,
    "reviewed_by: []",
    `readout_kind: ${kind}`,
    `construct: ${construct}`,
  ].join("\n");
  const body = `${readout}\n\n## Open questions\n`;
  fs.writeFileSync(path.join(stagedDir, "readouts", `${slug}.md`), `---\n${fm}\n---\n\n${body}`);
}

// ---- edges ----
const rows = [];
edges.forEach((e, i) => {
  const n = String(i + 1).padStart(3, "0");
  const id = `W8-${n}`;
  const to = ["ACTIGRAPHY", "ACCELEROMETRY"].includes(e.kind)
    // node ids are type/slug SINGULAR in this graph (gate0 matches ids, plural is a directory
    // name); Appendix A's literal `phenotypes/...` is recorded as a Brief correction
    ? "phenotype/motor-restlessness" : "phenotype/akathisia";
  const fm = [
    `id: "${id}"`,
    "schema_version: 3",
    `from: "readout/${e.slug}"`,
    `to: "${to}"`,
    "relation: MEASURES",
    `polarity: ${e.polarity}`,
    "epistemic: OBSERVED",
    `tier: ${e.tier}`,
    `source_class: ${e.sourceClass}`,
    "sponsor_conflict: false",
    "independent_sources: 1",
    "grounding:",
    `  - pmid: "${e.pmid}"`,
    "quantitative: null",
    `model_system: ${e.modelSystem}`,
    "corpus_counts: null",
    "derivation_path: []",
    "reasoning_step: null",
    "reasoning_grounding: []",
    "scope_note: null",
    "non_selective: false",
    "confound_note: null",
    'asserted_by: "roles/grounder"',
    "reviewed_by:",
    ...e.reviewedBy.map((m) => `  - "panel/${m}"`),
    `retrieved: ${DATE}`,
    `source_published: ${JSON.stringify(e.source_published)}`,
    `last_review: ${DATE}`,
    `clinical_form: ${e.clinicalForm}`,
    "causal_stage: NOT_APPLICABLE",
    `human_akathisia_evidence: ${e.humanEvidence}`,
    "provenance: DIRECT_MEASUREMENT",
    `observability: ${e.humanEvidence === "DIRECT" ? "MEASURABLE_IN_AKATHISIA" : "MEASURABLE_IN_RELATED_CONDITION"}`,
    "perturbability: NOT_APPLICABLE",
    "verification:",
    `  quote_check: ${e.quoteCheck}`,
    "  panel_state: PANEL_CLEARED_HUMAN_UNVERIFIED",
    "  registration: schema-wing8-pilot-v1",
  ].join("\n");
  const body = `${e.quote}\n\n${PILOT_LINE}\n`;
  fs.writeFileSync(path.join(stagedDir, "edges", `${id}.md`), `---\n${fm}\n---\n\n${body}`);
  rows.push({ id, item_id: e.item_id, pmid: e.pmid, slug: e.slug, quote_check: e.quoteCheck, tier: e.tier, model_system: e.modelSystem });
});
writeJSONL(path.join(stagedDir, "staged-manifest.jsonl"), rows);
console.log(JSON.stringify({
  cleared_leads: cleared.length,
  edges: edges.length,
  dropped_duplicate_pmid_slug: droppedDup.length,
  readout_nodes: slugs.length,
}, null, 2));