// import-passc.mjs -- Graph import A: akapath's 2026-09-23 Pass C refutations -> CONTRADICTS edges.
//
//   node swarm/tools/import-passc.mjs            # dry run (default): prints what would be written
//   node swarm/tools/import-passc.mjs --apply    # writes graph files + exports/imports/passc-2026-09-23.json
//
// Reads akapath ONLY at its pinned sha via `git show` (never its working tree):
//   runs/falsify-2026-09-23/verdicts.json  -> the 14 WEAKENED items and their 24 findings
//   pathways/<slug>.json                   -> canonical_name, aliases, one_line for each node
// Nodes: graph/mechanisms/<slug>.md (model-recall hypothesis records, not evidence).
// Edges: one CONTRADICTS edge per finding, ids from E-000071 in (item rank, finding index)
// order; epistemic OBSERVED for the contradicting fact the source reports (E-000045
// precedent); tier/source_class = designClassTierCap(classifyPubTypes(pubtypes, title)),
// then capped by docs/TIER-CROSSWALK.json's entry for the finding's akapath design_class --
// the weaker wins. No network. Idempotent: existing files are never rewritten.

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { classifyPubTypes, designClassTierCap } from "../lib/resolve.mjs";
import { emitEdge, writeNode } from "../lib/graph-write.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
const GRAPH = path.join(REPO, "graph");
const AKAPATH = path.join(REPO, "..", "akapath");
const PIN = "a2bf0a41220ae36e4d2fb513bada9001f45e7540";
const VERDICTS = "runs/falsify-2026-09-23/verdicts.json";
const OUT = path.join(REPO, "exports", "imports", "passc-2026-09-23.json");
const FIRST_ID = 71;
const TIERS = ["T1", "T2", "T3", "T4", "T5"];
const APPLY = process.argv.includes("--apply");
const TODAY = (process.argv.find((a) => a.startsWith("--today=")) ?? "").slice(8)
  || new Date().toISOString().slice(0, 10);

const atPin = (p) => JSON.parse(execFileSync("git", ["-C", AKAPATH, "show", `${PIN}:${p}`],
  { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }));
const weaker = (a, b) => (a == null ? b : b == null ? a
  : TIERS[Math.max(TIERS.indexOf(a), TIERS.indexOf(b))]);
const crosswalk = JSON.parse(fs.readFileSync(path.join(REPO, "docs", "TIER-CROSSWALK.json"), "utf8"));
const cw = (label) => crosswalk.entries.find((e) => e.vocabulary === "design-class" && e.label === label);

const verdicts = atPin(VERDICTS);
const items = verdicts.items.filter((i) => i.verdict === "WEAKENED").sort((a, b) => a.rank - b.rank);
const nodes = [], edges = [], skipped = [];
let nextId = FIRST_ID, written = 0, existing = 0;

for (const item of items) {
  const rec = atPin(`pathways/${item.slug}.json`);
  const nFindings = item.findings.length;
  const body = [
    "## Summary", "", String(rec.one_line ?? "").trim(), "",
    `Origin: akapath@${PIN.slice(0, 8)} pathways/${item.slug}.json — a model-recall hypothesis record, not evidence.`,
    "", "## Open questions", "",
    `- Pass C (akapath ${VERDICTS}, rank ${item.rank}) verdict: WEAKENED — ${nFindings} contradicting finding(s), imported as CONTRADICTS edges.`,
  ].join("\n");
  const def = { graphDir: GRAPH, dir: "mechanisms", slug: item.slug, type: "mechanism",
    title: rec.canonical_name ?? item.slug, aliases: (rec.aliases ?? []).slice(0, 5), today: TODAY, body };
  nodes.push({ id: "mechanism/" + item.slug, rank: item.rank, findings: nFindings });
  if (APPLY) { const r = writeNode(def); r.written ? written++ : existing++; }

  item.findings.forEach((f, idx) => {
    if (!f.pmid || !/^\d{6,9}$/.test(String(f.pmid))) {
      skipped.push({ rank: item.rank, slug: item.slug, finding_index: idx, reason: "no resolvable PMID" });
      return;
    }
    const id = "E-" + String(nextId++).padStart(6, "0");
    const dcResolver = classifyPubTypes(f.publication_types ?? [], f.title ?? null).split("|")[0];
    const cap = designClassTierCap(dcResolver);
    const cwe = cw(f.design_class);
    if (!cwe) throw new Error(`no crosswalk entry for design_class ${f.design_class}`);
    const tier = weaker(cap.tier, cwe.cureallaka_tier_ceiling) ?? "T5";
    const sourceClass = cap.source_class ?? cwe.source_class ?? "PRIMARY_PEER_REVIEWED";
    const phen = (f.phenotypes ?? []).join(", ") || "not stated";
    const quote = String(f.quote ?? "").trim().replace(/\s+/g, " ");
    const edgeBody = [
      String(f.claim ?? "").trim(), "",
      `"${quote}" (abstract, PMID ${f.pmid})`, "",
      `Provenance: akapath@${PIN.slice(0, 8)} ${VERDICTS}, item rank ${item.rank} (${item.slug}), finding ${idx}; Pass C verdict WEAKENED. Epistemic OBSERVED for the contradicting fact the source reports; that it bears on this pathway is the Skeptic's reading.`, "",
      `Tier basis: claimed ${f.proposed_tier ?? "?"} → ${tier} via ${dcResolver} (resolver cap ${cap.tier ?? "none"}) and akapath design_class ${f.design_class} (crosswalk ceiling ${cwe.cureallaka_tier_ceiling ?? "none"}); the weaker wins.`,
    ].join("\n");
    const e = { graphDir: GRAPH, id, from: "mechanism/" + item.slug, to: "phenotype/akathisia",
      relation: "CONTRADICTS", polarity: "CONTRADICTS", epistemic: "OBSERVED", tier,
      source_class: sourceClass, grounding: [{ scheme: "pmid", value: String(f.pmid) }],
      model_system: cwe.model_system, scope_note: `phenotypes: ${phen}; bears_on: ${f.bears_on} arm`,
      asserted_by: "roles/skeptic", today: TODAY, source_published: f.year ? String(f.year) : null,
      body: edgeBody };
    edges.push({ edge_id: id, item_rank: item.rank, slug: item.slug, finding_index: idx,
      pmid: String(f.pmid), tier, source_class: sourceClass, model_system: cwe.model_system,
      design_class_resolver: dcResolver, design_class_akapath: f.design_class });
    if (APPLY) {
      const file = path.join(GRAPH, "edges", id + ".md");
      if (fs.existsSync(file)) {
        const txt = fs.readFileSync(file, "utf8");
        if (!txt.includes(`from: "mechanism/${item.slug}"`) || !txt.includes(`pmid: "${f.pmid}"`))
          throw new Error(`${id} exists with different content -- refusing (ids are permanent)`);
      }
      const r = emitEdge(e); r.written ? written++ : existing++;
    }
  });
}

const summary = { schema: "graph-import/v1", import: "akapath Pass C 2026-09-23 refutations",
  source: { wing: "akapath", sha: PIN, path: VERDICTS },
  counts: { nodes: nodes.length, edges: edges.length, skipped: skipped.length },
  nodes, edges, skipped };
if (APPLY) {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const text = JSON.stringify(summary, null, 2) + "\n";
  if (!fs.existsSync(OUT) || fs.readFileSync(OUT, "utf8") !== text) { fs.writeFileSync(OUT, text); written++; }
}
console.log(`${APPLY ? "apply" : "dry run"}: ${nodes.length} nodes, ${edges.length} edges ` +
  `(${edges[0]?.edge_id ?? "-"}..${edges.at(-1)?.edge_id ?? "-"}), ${skipped.length} skipped; ` +
  `files written ${written}, already present ${existing}`);
const tally = {};
for (const e of edges) tally[e.tier] = (tally[e.tier] ?? 0) + 1;
console.log("tiers:", JSON.stringify(tally));
