// import-akasynth.mjs -- Graph import C: akasynth's competing hypotheses and registered experiments.
//
//   node swarm/tools/import-akasynth.mjs            # dry run (default)
//   node swarm/tools/import-akasynth.mjs --apply    # writes graph files + exports/imports/akasynth-2026-09-25.json
//
// Reads akasynth ONLY at its pinned sha via `git show`: the 7 main-arm models (models/*.json)
// and the 5 experiments (experiments/*.json). Hypothesis nodes H-0001..H-0007 in slug order;
// experiment nodes carry `tests:` = their targets that are imported hypotheses (blind-arm
// targets are listed in the body). No edges in this mode (the optional --edges step of the
// brief is not implemented). Idempotent: existing files are never rewritten. No network.

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { writeNode, yq } from "../lib/graph-write.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const REPO = path.join(HERE, "..", "..");
const GRAPH = path.join(REPO, "graph");
const AKASYNTH = path.join(REPO, "..", "akasynth");
const PIN = "22054be9c14acb3ad49ffb5627f326ef162ce0d2";
const OUT = path.join(REPO, "exports", "imports", "akasynth-2026-09-25.json");
const APPLY = process.argv.includes("--apply");
const TODAY = (process.argv.find((a) => a.startsWith("--today=")) ?? "").slice(8)
  || new Date().toISOString().slice(0, 10);

const git = (...a) => execFileSync("git", ["-C", AKASYNTH, ...a], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
const atPin = (p) => JSON.parse(git("show", `${PIN}:${p}`));
const list = (dir) => git("ls-tree", "--name-only", PIN, dir + "/").split("\n").filter((f) => f.endsWith(".json")).sort();

const models = list("models").map(atPin).sort((a, b) => a.slug.localeCompare(b.slug));
const experiments = list("experiments").map(atPin).sort((a, b) => a.slug.localeCompare(b.slug));
const hypIds = new Set(models.map((m) => m.slug));
const bullets = (xs) => (xs ?? []).map((x) => "- " + String(x).trim().replace(/\s*\n\s*/g, " ")).join("\n");
const firstSentence = (s) => { const t = String(s).trim(); const m = t.match(/^(.+?[.!?])(\s|$)/); return m ? m[1] : t; };

const nodes = [];
const hyps = [];
models.forEach((m, i) => {
  const nContra = m.edges.filter((e) => e.relation === "contradicts").length;
  const status = nContra >= 1 ? "contested" : "exploratory";
  const hid = "H-" + String(i + 1).padStart(4, "0");
  const others = models.filter((o) => o.slug !== m.slug).map((o) => "hypothesis/" + o.slug);
  const body = [
    "## Claim", "", m.one_line.trim(), "",
    "## Mechanism", "", m.mechanism.trim(), "",
    "## Weakest link", "", m.weakest_link.trim(), "",
    "## Kill condition", "", bullets(m.discriminating_experiments), "",
    "## Open questions", "", bullets(m.open_questions), "",
    `Provenance: akasynth@${PIN.slice(0, 7)} models/${m.slug}.json; origin: ${m.origin}. Literature-grounded model with explicit kill statements; its evidence edges are not imported in this pass.`,
  ].join("\n");
  nodes.push({ graphDir: GRAPH, dir: "hypotheses", slug: m.slug, type: "hypothesis", title: m.label,
    status, today: TODAY, body,
    extra: [["hypothesis_id", hid], ["competes_with", "[" + others.map(yq).join(", ") + "]"],
      ["explains", "[" + yq("phenotype/akathisia") + "]"], ["falsified_by", "null"]] });
  hyps.push({ hypothesis_id: hid, node_id: "hypothesis/" + m.slug, origin: m.origin, status,
    supports: m.edges.filter((e) => e.relation === "supports").length, contradicts: nContra,
    kill_conditions: (m.discriminating_experiments ?? []).length });
});

const exps = [];
for (const x of experiments) {
  const tests = x.targets.filter((t) => hypIds.has(t)).map((t) => "hypothesis/" + t);
  const blind = x.targets.filter((t) => !hypIds.has(t));
  const prior = (x.prior_evidence ?? []).map((p) =>
    `- ${String(p.claim ?? "").trim().replace(/\s*\n\s*/g, " ")} (${p.evidence_id}${p.year ? ", " + p.year : ""})`).join("\n");
  const body = [
    "## Purpose", "", x.one_line.trim(), "",
    "## Design", "", x.observation.trim(), "",
    "## Prior evidence", "", prior || "- none listed", "",
    "## Open questions", "",
    blind.length ? `- Also targets blind-arm model(s) not imported as hypotheses: ${blind.join(", ")}.` : "- Which outcome would each tested hypothesis survive?",
    "",
    `Provenance: akasynth@${PIN.slice(0, 7)} experiments/${x.slug}.json (origin: ${x.origin ?? "not stated"}).`,
  ].join("\n");
  nodes.push({ graphDir: GRAPH, dir: "experiments", slug: x.slug, type: "experiment",
    title: firstSentence(x.one_line), today: TODAY, body,
    extra: [["tests", "[" + tests.map(yq).join(", ") + "]"]] });
  exps.push({ node_id: "experiment/" + x.slug, tests, blind_arm_targets: blind });
}

let written = 0, existing = 0;
if (APPLY) for (const n of nodes) { const w = writeNode(n); w.written ? written++ : existing++; }
const summary = { schema: "graph-import/v1", import: "akasynth competing hypotheses + registered experiments",
  source: { wing: "akasynth", sha: PIN, paths: ["models/*.json", "experiments/*.json"] },
  counts: { hypotheses: hyps.length, experiments: exps.length, edges: 0 },
  hypotheses: hyps, experiments: exps };
if (APPLY) {
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  const text = JSON.stringify(summary, null, 2) + "\n";
  if (!fs.existsSync(OUT) || fs.readFileSync(OUT, "utf8") !== text) { fs.writeFileSync(OUT, text); written++; }
}
console.log(`${APPLY ? "apply" : "dry run"}: ${hyps.length} hypotheses (${hyps.map((h) => h.status).join(",")}), `
  + `${exps.length} experiments (tests per experiment: ${exps.map((e) => e.tests.length).join(",")}); `
  + `files written ${written}, already present ${existing}`);
