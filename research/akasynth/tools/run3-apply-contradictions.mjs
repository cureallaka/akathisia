#!/usr/bin/env node
// run3-apply-contradictions.mjs — deterministic application of the run-3 Pass C candidates
// to blind models (docs/RUN3-PREREGISTRATION.md §3). NO SCORING here. For each model it can:
//   - remove designated edges (only ever relation="contradicts"; every removal is copied
//     verbatim into the sidecar with its reason — nothing is deleted from the record),
//   - add curated contradiction edges (provenance "run3-passC"), skipping exact duplicates.
// It writes an application log with old/new sha256 per touched file and a sidecar file.
// It performs NO verification of the new edges itself: run tools/ground.mjs --blind after,
// then re-run this tool with --post-ground to mechanically drop any run3-passC edge that
// failed to resolve/verify or whose source is dated > 2010 (logged as rejected/withheld).
// Usage:
//   node tools/run3-apply-contradictions.mjs --candidates <curated.json>
//   node tools/run3-apply-contradictions.mjs --post-ground
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const MODELS = path.join(ROOT, "blind", "models");
const PASSDIR = path.join(ROOT, "blind", "runs", "RUN3-PASS");
const SIDECAR = path.join(PASSDIR, "REPLACED-EDGES-SIDECAR.json");
const LOG = path.join(PASSDIR, "APPLICATION-LOG.json");
const RES = new Set(["resolved", "verified"]);
const sha = (p) => crypto.createHash("sha256").update(fs.readFileSync(p)).digest("hex");

const candIdx = process.argv.indexOf("--candidates");
const POST = process.argv.includes("--post-ground");
if (!POST && candIdx < 0) { console.error("need --candidates <file> or --post-ground"); process.exit(1); }

const readJson = (p, d) => { try { return JSON.parse(fs.readFileSync(p, "utf8")); } catch { return d; } };
const loadSidecar = () => readJson(SIDECAR, { note: "edges removed from blind models by run 3 (verbatim, with reasons). Nothing is deleted from the project record.", entries: [] });
const loadLog = () => readJson(LOG, { applications: [] });
const writeModel = (m, rawNL) => fs.writeFileSync(path.join(MODELS, m.slug + ".json"), JSON.stringify(m, null, 2) + rawNL);

if (!POST) {
  const curated = readJson(process.argv[candIdx + 1], null);
  if (!curated || !Array.isArray(curated.applications)) { console.error("bad candidates file"); process.exit(1); }
  const sidecar = loadSidecar();
  const log = loadLog();
  for (const app of curated.applications) {
    const file = path.join(MODELS, app.slug + ".json");
    if (!fs.existsSync(file)) { console.error(`SKIP ${app.slug}: no such model file`); continue; }
    const raw = fs.readFileSync(file, "utf8");
    const m = JSON.parse(raw);
    const rawNL = raw.endsWith("\n") ? "\n" : "";
    const rec = { slug: app.slug, old_sha256: sha(file), added: [], removed: [], skipped: [] };
    for (const rm of app.remove || []) {
      const i = m.edges.findIndex((e) => e.relation === "contradicts" && e.evidence_id === rm.evidence_id);
      if (i < 0) { rec.skipped.push({ kind: "remove", evidence_id: rm.evidence_id, why: "no matching contradicts edge" }); continue; }
      const [edge] = m.edges.splice(i, 1);
      sidecar.entries.push({ slug: app.slug, reason: rm.reason || "unspecified", removed_edge: edge });
      rec.removed.push({ evidence_id: rm.evidence_id, reason: rm.reason || "unspecified" });
    }
    for (const c of app.add || []) {
      if (!/^PMID:\d+$/.test(c.pmid)) { rec.skipped.push({ kind: "add", pmid: c.pmid, why: "not a PMID id" }); continue; }
      if (m.edges.some((e) => e.evidence_id === c.pmid && e.relation === "contradicts")) { rec.skipped.push({ kind: "add", pmid: c.pmid, why: "duplicate contradicts edge" }); continue; }
      const edge = {
        claim: c.claim, evidence_id: c.pmid, tier: c.tier, epistemic: c.epistemic,
        relation: "contradicts", title: c.title, authors: c.authors, year: c.year, journal: c.journal,
        provenance: "run3-passC",
      };
      m.edges.push(edge);
      rec.added.push({ evidence_id: c.pmid, title: c.title, tier: c.tier, epistemic: c.epistemic, rationale: c.rationale || "", load_bearing_claim_attacked: c.load_bearing_claim_attacked || "" });
    }
    if (rec.added.length || rec.removed.length) { writeModel(m, rawNL); rec.new_sha256 = sha(file); }
    else rec.unchanged = true;
    log.applications = log.applications.filter((x) => x.slug !== app.slug).concat(rec);
    console.log(`${app.slug}: +${rec.added.length} -${rec.removed.length} skipped:${rec.skipped.length}${rec.unchanged ? " (unchanged)" : ""}`);
  }
  fs.mkdirSync(PASSDIR, { recursive: true });
  fs.writeFileSync(SIDECAR, JSON.stringify(sidecar, null, 2));
  fs.writeFileSync(LOG, JSON.stringify(log, null, 2));
  console.log(`-> sidecar: ${path.relative(ROOT, SIDECAR)} (${sidecar.entries.length} entries)`);
  console.log(`-> log: ${path.relative(ROOT, LOG)}`);
  process.exit(0);
}

// --post-ground: mechanically drop run3-passC edges that did not ground/verify, or whose
// source is post-2010 (the pre-registered year gate). Every drop is logged.
const index = readJson(path.join(ROOT, "blind", "evidence", "index.json"), {});
const log = loadLog();
const postLog = { checked_at: new Date().toISOString(), dropped: [], withheld_post2011: [], kept: 0 };
for (const f of fs.readdirSync(MODELS).filter((x) => x.endsWith(".json"))) {
  const raw = fs.readFileSync(path.join(MODELS, f), "utf8");
  const m = JSON.parse(raw);
  const rawNL = raw.endsWith("\n") ? "\n" : "";
  const keep = [];
  for (const e of m.edges) {
    if (e.provenance !== "run3-passC") { keep.push(e); continue; }
    const ev = index[e.evidence_id];
    if (!ev || !RES.has(ev.status)) { postLog.dropped.push({ slug: m.slug, evidence_id: e.evidence_id, why: `grounding status=${ev ? ev.status : "absent"}` }); continue; }
    const yr = parseInt(String(ev.pubdate || "").slice(0, 4), 10);
    if (Number.isFinite(yr) && yr > 2010) { postLog.withheld_post2011.push({ slug: m.slug, evidence_id: e.evidence_id, pubdate: ev.pubdate, why: "source dated > 2010 (pre-registered year gate)" }); continue; }
    keep.push(e); postLog.kept++;
  }
  if (keep.length !== m.edges.length) {
    m.edges = keep;
    writeModel(m, rawNL);
  }
}
fs.writeFileSync(path.join(PASSDIR, "POST-GROUND-LOG.json"), JSON.stringify(postLog, null, 2));
console.log(`POST-GROUND: kept ${postLog.kept} run3-passC edges; dropped ${postLog.dropped.length} unresolvable; withheld ${postLog.withheld_post2011.length} post-2011.`);
