// Adapted copy of swarm/tools/populate-graph.mjs L48 (yq), L223 (frontmatterDict), L224-228 (blockScalar), L229-258 (writeNode), L414-457 (emitEdge); parameterised (graph dir, date, body, every edge-template field) — populate-graph.mjs itself stays frozen.
//
// graph-write.mjs -- the one place importers render graph markdown.
// Field order and defaults follow graph/_templates/node.md and edge.md.
// Non-overwriting: an existing file is never touched (node and edge ids are permanent);
// both writers return { written, file } so an importer can report idempotence.

import fs from "node:fs";
import path from "node:path";

export const yq = (s) => JSON.stringify(String(s ?? "")); // YAML-safe double-quoted scalar

export function frontmatterDict(lines) { return "---\n" + lines.join("\n") + "\n---\n"; }

export function blockScalar(label, text, fmLines) {
  const t = String(text ?? "").trim();
  fmLines.push(label + ": >");
  for (const ln of t.split("\n")) fmLines.push("  " + ln);
}

const flow = (obj) => "{" + Object.entries(obj).map(([k, v]) =>
  k + ": " + (typeof v === "number" ? String(v) : yq(v))).join(", ") + "}";

// def: { graphDir, dir, slug, type, title, aliases?, status? (default active), today, body, extra? }
// `extra` = ordered [key, rendered-value] pairs for type-specific fields (e.g. compound kinetics).
export function writeNode(def) {
  const dirPath = path.join(def.graphDir, def.dir);
  const file = path.join(dirPath, def.slug + ".md");
  if (fs.existsSync(file)) return { written: false, file };
  const fm = [
    "id: " + yq(def.type + "/" + def.slug),
    "type: " + def.type,
    "schema_version: 1",
    "title: " + yq(def.title),
    "aliases: " + (def.aliases?.length ? "[" + def.aliases.map(yq).join(", ") + "]" : "[]"),
    "status: " + (def.status ?? "active"),
  ];
  for (const [k, v] of def.extra ?? []) fm.push(k + ": " + v);
  fm.push("created: " + def.today, "last_review: " + def.today, "reviewed_by: []");
  fs.mkdirSync(dirPath, { recursive: true });
  fs.writeFileSync(file, frontmatterDict(fm) + "\n" + def.body.trim() + "\n");
  return { written: true, file };
}

// def: { graphDir, id, from, to, relation, polarity, epistemic, tier, source_class,
//        grounding: [{scheme, value}], quantitative?, model_system?, corpus_counts?,
//        derivation_path?, reasoning_step?, reasoning_grounding?, scope_note?,
//        non_selective?, confound_note?, independent_sources?, asserted_by, today,
//        source_published?, body }
export function emitEdge(def) {
  const dir = path.join(def.graphDir, "edges");
  const file = path.join(dir, def.id + ".md");
  if (fs.existsSync(file)) return { written: false, file };
  const fm = [
    "id: " + yq(def.id),
    "schema_version: 2",
    "from: " + yq(def.from),
    "to: " + yq(def.to),
    "relation: " + def.relation,
    "polarity: " + def.polarity,
    "epistemic: " + (def.epistemic ?? "OBSERVED"),
    "tier: " + def.tier,
    "source_class: " + def.source_class,
    "sponsor_conflict: false",
    "independent_sources: " + (def.independent_sources ?? 1),
    "grounding:",
    ...def.grounding.map((g) => "  - " + g.scheme + ": " + yq(g.value)),
    "quantitative: " + (def.quantitative ? flow(def.quantitative) : "null"),
    "model_system: " + (def.model_system ?? "null"),
    "corpus_counts: " + (def.corpus_counts ? flow(def.corpus_counts) : "null"),
    "derivation_path: [" + (def.derivation_path ?? []).map(yq).join(", ") + "]",
  ];
  if (def.reasoning_step) blockScalar("reasoning_step", def.reasoning_step, fm);
  else fm.push("reasoning_step: null");
  fm.push("reasoning_grounding: " + ((def.reasoning_grounding ?? []).length
    ? "\n" + def.reasoning_grounding.map((g) => "  - " + g.scheme + ": " + yq(g.value)).join("\n")
    : "[]"));
  fm.push("scope_note: " + (def.scope_note ? yq(def.scope_note) : "null"));
  fm.push("non_selective: " + (def.non_selective ? "true" : "false"));
  if (def.non_selective && def.confound_note) blockScalar("confound_note", def.confound_note, fm);
  else fm.push("confound_note: null");
  fm.push("asserted_by: " + yq(def.asserted_by));
  fm.push("reviewed_by: []");
  fm.push("retrieved: " + def.today);
  fm.push("source_published: " + (def.source_published ? yq(def.source_published) : "null"));
  fm.push("last_review: " + def.today);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(file, frontmatterDict(fm) + "\n" + def.body.trim() + "\n");
  return { written: true, file };
}
