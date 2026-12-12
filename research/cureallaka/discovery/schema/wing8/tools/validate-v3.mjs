// validate-v3.mjs -- T7. Checks every Appendix A field and enum on the staged v3 files:
// readout nodes (id/type/schema_version/title/aliases/status/created/last_review/reviewed_by/
// readout_kind/construct + the construct mapping incl. the FDG-PET rule) and edges (every v2
// field of graph/_templates/edge.md plus the schema-3 fields clinical_form, causal_stage,
// human_akathisia_evidence, provenance, observability, perturbability, verification{}; the
// Appendix A rules: MEASURES from readout nodes, to motor-restlessness iff the readout kind is
// ACTIGRAPHY/ACCELEROMETRY, DIRECT only with a HUMAN_* model_system, no reviewed_by/asserted_by
// overlap, and the pilot line in the body). Prints counts; exits 1 with the error list.
//
// usage: node validate-v3.mjs
import fs from "node:fs";
import path from "node:path";
import { W8, KINDS, FORMS } from "./lib.mjs";

const staged = path.join(W8, "staged");
const errors = [];
const err = (file, msg) => errors.push(`${file}: ${msg}`);

function parseFrontmatter(text) {
  const m = /^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/.exec(text);
  if (!m) return null;
  const fm = {};
  let lastKey = null;
  for (const raw of m[1].split(/\r?\n/)) {
    if (!raw.trim()) continue;
    const top = /^([a-z_]+):\s*(.*)$/.exec(raw);
    if (top && !raw.startsWith(" ") && !raw.startsWith("-")) {
      lastKey = top[1];
      fm[lastKey] = top[2].trim();
      continue;
    }
    if (raw.startsWith("  - ")) {
      if (!Array.isArray(fm[lastKey])) fm[lastKey] = [];
      fm[lastKey].push(raw.slice(4).trim());
      continue;
    }
    const nested = /^  ([a-z_]+):\s*(.*)$/.exec(raw);
    if (nested && lastKey) {
      if (typeof fm[lastKey] !== "object" || fm[lastKey] == null || Array.isArray(fm[lastKey])) fm[lastKey] = {};
      fm[lastKey][nested[1]] = nested[2].trim();
    }
  }
  return { fm, body: m[2] };
}
const unquote = (v) => (typeof v === "string" ? v.replace(/^"(.*)"$/, "$1") : v);
// inline "[]" parses as the literal string "[]" (my frontmatter parser is line-based); accept
// either the literal or an actually empty array.
const emptyList = (v) => v === "[]" || (Array.isArray(v) && v.length === 0);

// ---- readout nodes ----
const CONSTRUCT = { GLOBAL: ["RATING_SCALE", "CLINICAL_INTERVIEW", "OTHER"], OBJECTIVE_MOTOR: ["ACTIGRAPHY", "ACCELEROMETRY"], PHYSIOLOGICAL: ["ELECTROPHYSIOLOGY", "AUTONOMIC", "MRI"], PHARMACOLOGICAL_CAUSE: ["SPECT"], RISK_MARKER: ["BLOOD_BIOMARKER", "GENETIC"] };
const constructOf = (kind, title) => {
  if (kind === "PET") return String(title).toUpperCase().includes("FDG") ? "PHYSIOLOGICAL" : "PHARMACOLOGICAL_CAUSE";
  for (const [c, kinds] of Object.entries(CONSTRUCT)) if (kinds.includes(kind)) return c;
  return null;
};
const readouts = new Map();
const rdDir = path.join(staged, "readouts");
for (const f of fs.readdirSync(rdDir).sort()) {
  const slug = f.replace(/\.md$/, "");
  const { fm, body } = parseFrontmatter(fs.readFileSync(path.join(rdDir, f), "utf8")) ?? {};
  if (!fm) { err(f, "unreadable frontmatter"); continue; }
  if (unquote(fm.id) !== `readout/${slug}`) err(f, `id ${fm.id} != readout/${slug}`);
  if (fm.type !== "readout") err(f, `type ${fm.type}`);
  if (fm.schema_version !== "3") err(f, `schema_version ${fm.schema_version}`);
  if (!unquote(fm.title)?.trim()) err(f, "title empty");
  if (!emptyList(fm.aliases)) err(f, "aliases must be []");
  if (fm.status !== "active") err(f, `status ${fm.status}`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fm.created ?? "")) err(f, `created ${fm.created}`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fm.last_review ?? "")) err(f, `last_review ${fm.last_review}`);
  if (!emptyList(fm.reviewed_by)) err(f, "reviewed_by must be []");
  if (!KINDS.includes(fm.readout_kind)) err(f, `readout_kind ${fm.readout_kind}`);
  const want = constructOf(fm.readout_kind, unquote(fm.title));
  if (fm.construct !== want) err(f, `construct ${fm.construct} != ${want} for ${fm.readout_kind}`);
  if (!body || !body.trim()) err(f, "empty body");
  readouts.set(slug, { fm, body });
}

// ---- edges ----
const V2_FIELDS = ["id", "schema_version", "from", "to", "relation", "polarity", "epistemic", "tier",
  "source_class", "sponsor_conflict", "independent_sources", "grounding", "quantitative", "model_system",
  "corpus_counts", "derivation_path", "reasoning_step", "reasoning_grounding", "scope_note", "non_selective",
  "confound_note", "asserted_by", "reviewed_by", "retrieved", "source_published", "last_review"];
const V3_FIELDS = ["clinical_form", "causal_stage", "human_akathisia_evidence", "provenance", "observability",
  "perturbability", "verification"];
const SOURCE_CLASSES = ["PRIMARY_PEER_REVIEWED", "SECONDARY_REVIEW", "PREPRINT", "REGISTRY", "CORPUS", "PATENT", "SPONSOR_MATERIAL", "NONE"];
const MODEL_SYSTEMS = ["HUMAN_RCT", "HUMAN_OBS", "HUMAN_IN_VITRO", "ANIMAL", "CELL", "IN_SILICO", "CORPUS"];
const EDGE_DIR = path.join(staged, "edges");
let n = 0;
for (const f of fs.readdirSync(EDGE_DIR).sort()) {
  n++;
  const { fm, body } = parseFrontmatter(fs.readFileSync(path.join(EDGE_DIR, f), "utf8")) ?? {};
  if (!fm) { err(f, "unreadable frontmatter"); continue; }
  if (f !== `${unquote(fm.id)}.md`) err(f, `filename/id mismatch: ${fm.id}`);
  for (const k of [...V2_FIELDS, ...V3_FIELDS]) if (!(k in fm)) err(f, `missing field ${k}`);
  if (fm.schema_version !== "3") err(f, `schema_version ${fm.schema_version}`);
  const from = unquote(fm.from);
  const to = unquote(fm.to);
  if (!from?.startsWith("readout/")) err(f, `from ${from} is not a readout node`);
  else {
    const slug = from.slice("readout/".length);
    if (!readouts.has(slug)) err(f, `from ${from} has no staged readout node`);
    else {
      const kind = readouts.get(slug).fm.readout_kind;
      const wantTo = ["ACTIGRAPHY", "ACCELEROMETRY"].includes(kind)
        ? "phenotype/motor-restlessness" : "phenotype/akathisia"; // singular node ids (disk wins)
      if (to !== wantTo) err(f, `to ${to} != ${wantTo} for kind ${kind}`);
    }
  }
  if (fm.relation !== "MEASURES") err(f, `relation ${fm.relation}`);
  if (!["SUPPORTS", "NULL_RESULT", "CONTRADICTS"].includes(fm.polarity)) err(f, `polarity ${fm.polarity}`);
  if (fm.epistemic !== "OBSERVED") err(f, `epistemic ${fm.epistemic}`);
  if (!/^T[1-5]$/.test(fm.tier ?? "")) err(f, `tier ${fm.tier}`);
  if (!SOURCE_CLASSES.includes(fm.source_class)) err(f, `source_class ${fm.source_class}`);
  if (fm.sponsor_conflict !== "false") err(f, `sponsor_conflict ${fm.sponsor_conflict}`);
  if (fm.independent_sources !== "1") err(f, `independent_sources ${fm.independent_sources}`);
  const g = fm.grounding;
  if (!Array.isArray(g) || !g.length || !/pmid:\s*"\d+"/.test(g[0] ?? "")) err(f, `grounding ${JSON.stringify(g)}`);
  if (fm.quantitative !== "null") err(f, `quantitative ${fm.quantitative}`);
  if (!MODEL_SYSTEMS.includes(fm.model_system)) err(f, `model_system ${fm.model_system}`);
  if (fm.corpus_counts !== "null") err(f, `corpus_counts ${fm.corpus_counts}`);
  if (fm.derivation_path !== "[]") err(f, `derivation_path ${fm.derivation_path}`);
  if (fm.reasoning_step !== "null") err(f, `reasoning_step ${fm.reasoning_step}`);
  if (fm.reasoning_grounding !== "[]") err(f, `reasoning_grounding ${fm.reasoning_grounding}`);
  if (fm.scope_note !== "null") err(f, `scope_note ${fm.scope_note}`);
  if (fm.non_selective !== "false") err(f, `non_selective ${fm.non_selective}`);
  if (fm.confound_note !== "null") err(f, `confound_note ${fm.confound_note}`);
  if (unquote(fm.asserted_by) !== "roles/grounder") err(f, `asserted_by ${fm.asserted_by}`);
  if (!Array.isArray(fm.reviewed_by) || fm.reviewed_by.length < 2) err(f, `reviewed_by ${JSON.stringify(fm.reviewed_by)}`);
  if (Array.isArray(fm.reviewed_by) && fm.reviewed_by.map(unquote).includes(unquote(fm.asserted_by)))
    err(f, "reviewed_by contains asserted_by (constraint 12)");
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fm.retrieved ?? "")) err(f, `retrieved ${fm.retrieved}`);
  if (!/^\d{4}$/.test(unquote(fm.source_published) ?? "")) err(f, `source_published ${fm.source_published}`);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(fm.last_review ?? "")) err(f, `last_review ${fm.last_review}`);
  if (!FORMS.includes(fm.clinical_form)) err(f, `clinical_form ${fm.clinical_form}`);
  if (!["INDUCTION", "MAINTENANCE", "PERSISTENCE", "NOT_APPLICABLE"].includes(fm.causal_stage)) err(f, `causal_stage ${fm.causal_stage}`);
  if (!["DIRECT", "EXTRAPOLATED_EPS_GENERAL", "EXTRAPOLATED_OTHER_CONDITION", "NONE"].includes(fm.human_akathisia_evidence)) err(f, `human_akathisia_evidence ${fm.human_akathisia_evidence}`);
  if (fm.human_akathisia_evidence === "DIRECT" && !String(fm.model_system).startsWith("HUMAN_"))
    err(f, `DIRECT requires a HUMAN_* model_system (got ${fm.model_system})`);
  if (!["DIRECT_MEASUREMENT", "PHARMACOLOGICAL_INFERENCE", "CROSS_CONDITION_EXTRAPOLATION", "MODEL_DERIVED"].includes(fm.provenance)) err(f, `provenance ${fm.provenance}`);
  if (!["MEASURABLE_IN_AKATHISIA", "MEASURABLE_IN_RELATED_CONDITION", "NOT_OBSERVABLE_TODAY"].includes(fm.observability)) err(f, `observability ${fm.observability}`);
  if (!["DRUGGABLE_APPROVED", "DRUGGABLE_EXPERIMENTAL", "PERTURBABLE_NON_PHARM", "NONE", "NOT_APPLICABLE"].includes(fm.perturbability)) err(f, `perturbability ${fm.perturbability}`);
  const ver = fm.verification ?? {};
  if (!["EXACT", "COMPACT"].includes(ver.quote_check)) err(f, `verification.quote_check ${ver.quote_check}`);
  if (ver.panel_state !== "PANEL_CLEARED_HUMAN_UNVERIFIED") err(f, `verification.panel_state ${ver.panel_state}`);
  if (ver.registration !== "schema-wing8-pilot-v1") err(f, `verification.registration ${ver.registration}`);
  if (!body?.trim() || !body.includes("Wing-8 pilot, registration schema-wing8-pilot-v1.")) err(f, "body missing the pilot line");
  if (body?.trim().split(/\r?\n/)[0]?.trim().length < 20) err(f, "body quote missing/short");
}

console.log(JSON.stringify({ readout_nodes: readouts.size, edges: n, errors: errors.length }, null, 2));
if (errors.length) {
  for (const e of errors) console.error("  - " + e);
  process.exit(1);
}
console.log("validate-v3: 0 errors");