// ledger.mjs — shared helpers for the akagen engine (brief §5): paths, atomic
// JSON IO, template rendering, question hashing (§3 rule 2), the global
// append-only ask log, frontier IO, and seed loading. No OE or OpenRouter
// calls here (AGENTS.md rule 6: scripts run the pipeline; this is the
// deterministic core they share).
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

export const LIB = path.dirname(fileURLToPath(import.meta.url));
export const ENGINE = path.resolve(LIB, "..");            // akagen/engine
export const WING = path.resolve(ENGINE, "..");           // akagen/
export const LEDGER = path.join(ENGINE, "ledger");
export const TEMPLATES = path.join(ENGINE, "templates");
export const RUNS = path.join(ENGINE, "runs");
export const PIPELINE = path.join(WING, "pipeline");

export const BANNER =
  "HYPOTHESIS WING — a model-consistency question ledger for mechanistic hypothesis " +
  "generation. Nothing here is evidence, nothing is treatment guidance, and no entry is " +
  "a reason for any person to start, stop, or change a medication (AGENTS.md rules 1, 5).";

// Resolves to null when unset so OFFLINE importers (status.mjs, check.mjs, …)
// keep working with no env var; anything about to launch the relay must call
// requireOeServer() and fail fast with the message below.
export function readAkagenConfig() {
  try { return JSON.parse(fs.readFileSync(path.join(WING, "akagen.config.json"), "utf8")); }
  catch { return {}; }
}
export const OE_SERVER =
  process.env.AKAGEN_OE_MCP_SERVER || readAkagenConfig().akagen_oe_mcp_server || null;
export function requireOeServer() {
  if (!OE_SERVER) {
    throw new Error(
      "ERROR: the openevidence-mcp server path is not configured.\n" +
      "Set exactly ONE of:\n" +
      "  1. env var AKAGEN_OE_MCP_SERVER to the openevidence-mcp dist/server.js, or\n" +
      '  2. a gitignored file akagen.config.json in the repo root: {"akagen_oe_mcp_server": "<abs path to dist/server.js>"}\n' +
      "Example (Windows): set AKAGEN_OE_MCP_SERVER=%USERPROFILE%/akathisia/openevidence-mcp/dist/server.js"
    );
  }
  return OE_SERVER;
}

export function readJSON(p) {
  // BOM-tolerant: PowerShell 5.1's `UTF8` writes a BOM, and a BOM makes
  // JSON.parse throw — measured by the gate selftest on 2026-09-20. aggregate.py
  // already reads utf-8-sig; node reads match it now.
  return JSON.parse(fs.readFileSync(p, "utf8").replace(/^\uFEFF/, ""));
}
export function writeJSON(p, obj) {
  const tmp = `${p}.${process.pid}.tmp`;
  fs.writeFileSync(tmp, JSON.stringify(obj, null, 2) + "\n", "utf8");
  fs.renameSync(tmp, p);
}

export const loadExplananda = () => readJSON(path.join(LEDGER, "explananda.json"));
export const loadInsults = () => readJSON(path.join(LEDGER, "insults.json"));
export const loadSeeds = () => readJSON(path.join(LEDGER, "seeds", "akapath_top.json"));
export const loadFrontier = () => { try { return readJSON(path.join(LEDGER, "frontier.json")); } catch { return null; } };
export const saveFrontier = (f) => writeJSON(path.join(LEDGER, "frontier.json"), f);

// ---- template rendering ({{placeholder}} substitution, longest key first) ----
export function render(text, vars) {
  let out = text;
  for (const k of Object.keys(vars).sort((a, b) => b.length - a.length)) {
    out = out.split("{{" + k + "}}").join(String(vars[k] ?? ""));
  }
  const leftover = out.match(/\{\{[^}\n]+\}\}/g);
  if (leftover) throw new Error("unrendered placeholders: " + leftover.join(", "));
  return out;
}
export function renderTemplate(file, vars) {
  return render(fs.readFileSync(path.join(TEMPLATES, file), "utf8"), vars);
}

// ---- question identity (§3 rule 2): sha256(template_version + cell_id + question)
export function questionHash(templateVersion, cellId, question) {
  return crypto.createHash("sha256").update(templateVersion + cellId + question, "utf8").digest("hex");
}

// Depth-ask suffix (handoff §5.4a): canonical text appended to the rendered
// template for second/third independent consultations — a new question hash by
// the brief's own rule, template version unchanged, blind re-consultation.
// Canonical here so plan.mjs renders it and check.mjs re-renders it for the
// privacy scan; the tranche ask carries consultation/of.
export const depthSuffix = (n, of) =>
  `\n\n(Independent consultation ${n} of ${of} for this cell — answer independently, without assuming any other consultation's conclusions.)`;

// ---- global ask log: engine/ledger/asks.jsonl, append-only EVENT log -------
// One line per state transition; consumers take the latest record per ask_id
// (U9: keeps the file append-only while statuses evolve mid-run; crash-safe:
// a killed run leaves earlier transitions intact).
export const asksPath = () => path.join(LEDGER, "asks.jsonl");
export function readAsks() {
  const p = asksPath();
  if (!fs.existsSync(p)) return [];
  return fs.readFileSync(p, "utf8").split("\n").filter((l) => l.trim()).map((l) => JSON.parse(l));
}
export function latestAsks() {
  const byId = new Map();
  for (const rec of readAsks()) byId.set(rec.ask_id, rec); // later lines win
  return [...byId.values()];
}
export function appendAsk(rec) { fs.appendFileSync(asksPath(), JSON.stringify(rec) + "\n"); }

// Hashes already committed to any tranche file (planning-time dedupe, stronger
// than ask-time dedupe: a rendered question planned once is never re-planned).
export function committedTranches() {
  const out = [];
  if (!fs.existsSync(RUNS)) return out;
  for (const d of fs.readdirSync(RUNS).sort()) {
    const p = path.join(RUNS, d, "tranche.json");
    if (fs.existsSync(p)) { try { out.push({ stamp: d, tranche: readJSON(p) }); } catch {} }
  }
  return out;
}

// ---- Phase C seeds from our own runs (never written back anywhere) ---------
export function loadAkagenClusters(consensusPath, tiers = ["UNANIMOUS", "STRONG"]) {
  const doc = readJSON(path.resolve(WING, consensusPath));
  return (doc.clusters || [])
    .filter((c) => tiers.includes(c.tier))
    .map((c) => ({
      origin: "akagen",
      slug: c.id,
      name: c.name,
      one_line: c.name + " — direction " + (c.direction || "state-dependent") +
        " in akathisia, model-consensus tier " + c.tier + " (" + c.n_runs + " of " + (doc.summary?.n_runs ?? "?") + " runs)",
      targets: [c.target].filter(Boolean),
      discovery_value: null,
      composite: null,
      meta: { tier: c.tier, direction: c.direction, system: c.system, n_runs: c.n_runs, source: consensusPath },
    }));
}

// ---- cell ids ---------------------------------------------------------------
export const cellIdA = (e, i, s) => `A:${e}@${i}@${s}`;
export const cellIdB = (i, s) => `B:${i}@${s}`;
export const cellIdC = (origin, slug) => `C:${origin}:${slug}`;

export function stampUTC(d = new Date()) {
  return d.toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z").replace("T", "T");
}
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
