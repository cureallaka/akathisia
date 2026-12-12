// Post-run inspection per HARNESS-PROMPT.md steps 4-5. Read-only. Delete after use.
import fs from "node:fs";
import path from "node:path";

const RUNS = path.join(process.cwd(), "swarm", "runs");

// ---- Pass B ----
const bDir = path.join(RUNS, "B");
const bFiles = fs.readdirSync(bDir).filter(f => f.endsWith(".json"));
let bGrounded = 0, bUngrounded = 0, bNoEdges = 0, bErrors = 0, bModelCalls = 0, bMisrep = 0, bEdgesTotal = 0;
for (const f of bFiles) {
  const d = JSON.parse(fs.readFileSync(path.join(bDir, f), "utf8"));
  if (d.error) { bErrors++; continue; }
  const edges = Array.isArray(d.edges) ? d.edges : [];
  bEdgesTotal += edges.length;
  if (edges.length === 0) bNoEdges++;
  if (d.model) bModelCalls++;
  if (edges.some(e => e.verdict === "GROUNDED")) bGrounded++;
  else bUngrounded++;
  bMisrep += edges.filter(e => e.verdict === "MISREPRESENTED").length;
}
console.log("=== PASS B (n=" + bFiles.length + ") ===");
console.log("grounded(" + bGrounded + ") ungrounded(" + bUngrounded + ") noEdges_shortCircuit(" + bNoEdges + ") errors(" + bErrors + ")");
console.log("model calls:", bModelCalls, "| total edges:", bEdgesTotal, "| MISREPRESENTED edges:", bMisrep);

// ---- Pass C ----
const cDir = path.join(RUNS, "C");
const cFiles = fs.readdirSync(cDir).filter(f => f.endsWith(".json"));
const verdicts = {};
let cErrors = 0, challengesTotal = 0, sevCritical = 0, sevMajor = 0, sevMinor = 0, cFilesWithChallenges = 0;
const polarity = {};
for (const f of cFiles) {
  const d = JSON.parse(fs.readFileSync(path.join(cDir, f), "utf8"));
  const v = d.verdict || "error";
  verdicts[v] = (verdicts[v] || 0) + 1;
  if (v === "error") cErrors++;
  const ch = Array.isArray(d.challenges) ? d.challenges : [];
  challengesTotal += ch.length;
  if (ch.length > 0) cFilesWithChallenges++;
  for (const c of ch) {
    if (c.severity === "critical") sevCritical++;
    else if (c.severity === "major") sevMajor++;
    else if (c.severity === "minor") sevMinor++;
    if (c.polarity) polarity[c.polarity] = (polarity[c.polarity] || 0) + 1;
  }
}
console.log("\n=== PASS C (n=" + cFiles.length + ") ===");
console.log("verdicts:", JSON.stringify(verdicts));
const surv = (verdicts.SURVIVES || 0) + (verdicts.WEAKENED || 0) + (verdicts.INSUFFICIENT || 0);
console.log("survival rate:", (100 * surv / cFiles.length).toFixed(1) + "%", "| errors:", cErrors);
console.log("challenges:", challengesTotal, "in", cFilesWithChallenges, "pathways | severity: critical(" + sevCritical + ") major(" + sevMajor + ") minor(" + sevMinor + ")");
console.log("polarity:", JSON.stringify(polarity));

// ---- Synthesis ----
const s = JSON.parse(fs.readFileSync(path.join(RUNS, "synthesis", "synthesis.json"), "utf8"));
const r = s.result || {};
console.log("\n=== SYNTHESIS ===");
console.log("model:", s.model);
console.log("clusters:", (r.clusters || []).length);
console.log("discriminating_experiments:", (r.discriminating_experiments || []).length);
console.log("gaps:", (r.gaps || []).length);
console.log("contradictions:", (r.contradictions || []).length);
console.log("top_5_by_discovery_value:", JSON.stringify(r.top_5_by_discovery_value || []));
if (Array.isArray(r.clusters)) {
  for (const c of r.clusters) {
    console.log("  cluster: " + (c.name || "?") + " [" + (c.strength || "?") + "] pathways=" + (Array.isArray(c.pathways) ? c.pathways.length : "?"));
  }
}
