#!/usr/bin/env node
// akaprobe compiler v0 - one cluster record -> one paste-ready probe.
// Deterministic, zero-dependency, fail-loud. The probe is the only thing that
// enters an OE thread; everything else stays local. Gates enforced here
// (AGENTS.md rule 3, DESIGN.md section 5):
//   egress    - ASCII-only, <=5,800 chars, zero verbatim patient quotes
//               (lib.gateProbeText: also rejects user-hash-shaped strings and
//               corpus doc ids)
//   denominators - all four classes (positive/negative/neutral/indeterminate)
//               must appear in the text
//   banner    - no program-internal HYPOTHESIS banner in the outgoing text
//               (the counterpart sees only the thread; labeling lives in the
//               local record)
//   idempotence - --check requires byte-identical rerun
//
// Usage:
//   node tools/compile.mjs --cluster probes/niacin-flushing/cluster.json
//   node tools/compile.mjs --cluster probes/<id>/cluster.json --check

import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { join, dirname, basename } from "node:path";
import { fileURLToPath } from "node:url";
import { fail, writeJson, validateCluster, validateProbe, gateProbeText } from "./lib.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const COMPILER_VERSION = "akaprobe-compile-v0";

const argv = process.argv.slice(2);
const CHECK = argv.includes("--check");
const ci = argv.indexOf("--cluster");
const frIdx = argv.indexOf("--from-run");
let clusterPath = null;
if (ci >= 0 && argv[ci + 1]) {
  clusterPath = argv[ci + 1];
} else if (frIdx >= 0 && argv[frIdx + 1]) {
  // selector clusters live in runs/select-<today>/clusters.json; --from-run <token>
  // copies the one record into probes/<cluster_id>/cluster.json (deterministic),
  // then compiles it in place.
  const token = argv[frIdx + 1];
  const today = new Date().toISOString().slice(0, 10);
  const runPath = join(root, "runs", `select-${today}`, "clusters.json");
  if (!existsSync(runPath)) fail(`no selector run for today (${today}): ${runPath} - run node tools/select.mjs first`);
  const doc = JSON.parse(readFileSync(runPath, "utf8"));
  const wanted = doc.clusters.find((c) => c.cluster_id === token.toLowerCase().replace(/[^a-z0-9]+/g, "-"));
  if (!wanted) fail(`token '${token}' not in today's selector run (${doc.clusters.map((c) => c.cluster_id).join(", ")})`);
  wanted.provenance.selector_run = `select-${today}`;
  const outDir0 = join(root, "probes", wanted.cluster_id);
  mkdirSync(outDir0, { recursive: true });
  clusterPath = join(outDir0, "cluster.json");
  writeJson(clusterPath, wanted);
  console.log(`[akaprobe-compile] extracted ${wanted.cluster_id} from ${runPath}`);
} else {
  fail("usage: --cluster <path to cluster.json> | --from-run <token> [--check]");
}
if (!existsSync(clusterPath)) fail(`cluster record missing: ${clusterPath}`);

// ---------- egress text normalization (declared, mechanical) ----------
// Only typographic ASCII variants are normalized (curly quotes/dashes/ellipsis
// -> ASCII equivalents). Any remaining non-ASCII fails the gate.
function normalizeAscii(s) {
  return s
    .replace(/[\u2010-\u2015]/g, "-").replace(/\u2212/g, "-")
    .replace(/[\u2018\u2019\u201B]/g, "'").replace(/[\u201C\u201D]/g, '"')
    .replace(/\u2026/g, "...").replace(/\u00A0/g, " ")
    .replace(/\u2192/g, "->");
}

function renderProbe(cluster) {
  const fc = cluster.four_class;
  const L = [];
  L.push("Patient-community report summary (aggregated, uncontrolled self-reports).");
  L.push(`Substance under discussion: ${cluster.intervention_token}${cluster.form_split_available ? "" : " (the corpus does not separate product forms for this token)"}.`);
  L.push("Setting: people self-treating antipsychotic- or withdrawal-associated akathisia and reporting in online support communities. All numbers are user counts from a pseudonymised corpus of 11,795 patient narratives. Nothing below is established medicine; these are uncontrolled community reports.");
  L.push("");
  L.push("What the reports claim:");
  for (const c of cluster.claims_narrative) L.push(`- ${c}`);
  if (cluster.dose_pattern_narrated) L.push(`- Dose/form as narrated (aggregate pattern): ${cluster.dose_pattern_narrated}`);
  if (cluster.latency_pattern_narrated) L.push(`- Reported time-to-effect pattern: ${cluster.latency_pattern_narrated}`);
  if (cluster.reproducibility_pattern_narrated) L.push(`- Repeated-use / reproducibility pattern: ${cluster.reproducibility_pattern_narrated}`);
  L.push("");
  L.push("Known confounds (why these reports cannot establish cause or effect):");
  for (const c of cluster.confounds) L.push(`- ${c}`);
  L.push("");
  L.push("Questions:");
  L.push("1. Rank the plausible mechanisms that could explain the reported relief pattern. For each candidate, state whether that mechanism would predict rapid (minutes to an hour), same-day, or multi-day effects, and whether it predicts relief of inner restlessness specifically rather than sedation, distraction, or reduced movement.");
  L.push("2. For your leading candidate: name the affected cell type and brain region, and the direction of the signaling change. Label every mechanistic link in the chain as demonstrated in the literature or assumed.");
  L.push("3. Name the single most decision-relevant observation a support community could collect from its own uncontrolled reports to test your leading candidate against habituation, expectancy, sedation, and natural remission.");
  return normalizeAscii(L.join("\n")).trim() + "\n";
}

// ---------- build ----------
const cluster = JSON.parse(readFileSync(clusterPath, "utf8"));
try { validateCluster(cluster); } catch (e) { fail(e.message); }

// the four-class denominator gate: every class count must appear in the text
function fourClassGate(text, fc) {
  const missing = [];
  for (const k of ["positive", "negative", "neutral", "indeterminate"]) {
    if (!text.includes(String(fc[k]))) missing.push(`${k}=${fc[k]}`);
  }
  if (missing.length) fail(`denominator gate: class counts absent from probe text: ${missing.join(", ")}`);
}

const text = renderProbe(cluster);
gateProbeText(text); // egress gate (fail-loud)
fourClassGate(text, cluster.four_class);

const clusterId = cluster.cluster_id;
// selector clusters live in runs/select-*/clusters.json (all clusters in one
// file) -> compile into probes/<cluster_id>/; owner-compiled cluster records
// already live in their probe folder -> compile in place.
const outDir = cluster.provenance?.selector_run ? join(root, "probes", clusterId) : dirname(clusterPath);

const record = {
  schema: "akaprobe-probe/v0",
  probe_id: `probe-${clusterId}`,
  cluster_id: clusterId,
  compiled_at_utc: new Date().toISOString().replace(/\.\d{3}Z$/, "Z"),
  compiler_version: COMPILER_VERSION,
  commission: {
    source: cluster.source === "owner_commission" ? "owner-chat-reference" : "selector-cluster",
    authorization: cluster.provenance.commission_log ?? "pending - set when the thread is seeded (context.md)",
  },
  gates: { ...gateProbeText(text), all_four_classes_present: true, verbatim_patient_quotes: 0, user_hashes_present: 0, doc_ids_present: 0 },
  thread_slug: null,
  text,
};
try { validateProbe(record); } catch (e) { fail(e.message); }

const probeTextPath = join(outDir, "probe.txt");
const recordPath = join(outDir, "probe-record.json");

// ---------- fixed challenge-protocol turns (DESIGN.md section 4) ----------
// Deterministic protocol strings, emitted by the compiler so no session ever
// improvises the adversarial turns.
const TURN2_CHALLENGE = `Follow-up challenge on the same thread. For the ranking you gave:
1. For EACH candidate you ranked: name the affected cell type and brain region, and the direction of the signaling change. Label every mechanistic link in its chain as demonstrated in the literature or assumed.
2. State the strongest evidence AGAINST your leading candidate, including any experiment that points in the opposite direction.
3. Identify anything in your earlier ranking that should be withdrawn, downgraded, or re-labeled. If your earlier ranking presented a plausible-but-wrong mechanism as leading, say so explicitly.
4. Re-rank if needed.`;
const TURN3_DISCRIMINATORS = `Final follow-up on the same thread. For the candidates that survived your corrections:
1. For each: name the single most decision-relevant observable that an uncontrolled community report could contain, which would discriminate real relief of inner restlessness from sedation, from distraction, from expectancy/placebo, and from natural remission.
2. Say whether that observable is something a support community could realistically collect from its own posts (yes or no, plus what exactly to record: for example timing relative to dose, reproducibility across repeated attempts, flush presence, concomitant sedating medications).
3. State explicitly, for the record, whether ANY of the candidates establishes a mechanism of akathisia relief, or whether all remain research candidates.`;

if (CHECK) {
  const diskText = readFileSync(probeTextPath, "utf8");
  const diskRec = JSON.parse(readFileSync(recordPath, "utf8"));
  if (diskText !== text) fail(`--check: probe.txt is stale or hand-edited (${clusterPath})`);
  if (diskRec.text !== text) fail(`--check: probe-record.json text is stale or hand-edited (${clusterPath})`);
  console.log(`[akaprobe-compile] --check: ${clusterId} probe is byte-identical to a fresh deterministic compile (${text.length} chars)`);
} else {
  mkdirSync(outDir, { recursive: true });
  writeFileSync(probeTextPath, text, "utf8");
  writeJson(recordPath, record);
  writeFileSync(join(outDir, "turn2-challenge.txt"), TURN2_CHALLENGE + "\n", "utf8");
  writeFileSync(join(outDir, "turn3-discriminators.txt"), TURN3_DISCRIMINATORS + "\n", "utf8");
  console.log(`[akaprobe-compile] ${clusterId}: probe ${text.length} chars (gate max 5800), four-class denominators present, egress clean`);
  console.log(`[akaprobe-compile] wrote ${probeTextPath} (+ turn2-challenge.txt, turn3-discriminators.txt)`);
}
