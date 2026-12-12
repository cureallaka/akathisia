#!/usr/bin/env node
// oe_ensemble.mjs — akagen stage 1: submit N independent OpenEvidence runs and
// fetch their answers. Uses the local openevidence-mcp client (relay auth).
//
//   node pipeline/oe_ensemble.mjs submit --run runs/<ts>_pilot --runs 5 --profile <account>
//   node pipeline/oe_ensemble.mjs fetch  --run runs/<ts>_pilot [--timeout 600]
//
// Rules honored here (AGENTS.md): prompts carry aggregate labels only; every
// ask is logged with its article id; disable_caching forces independent runs.

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..");
// Portability (handoff T4, 2026-09-23): no machine-specific default. Set the
// env var OE_MCP_DIST (or a gitignored akagen.config.json {"oe_mcp_dist": ...})
// to the openevidence-mcp dist/ folder; the script fails with instructions.
function readConfigFile() {
  try { return JSON.parse(fs.readFileSync(path.join(WING, "akagen.config.json"), "utf8")); }
  catch { return {}; }
}
function requireDist() {
  const fromEnv = process.env.OE_MCP_DIST;
  const fromFile = readConfigFile().oe_mcp_dist;
  const v = fromEnv || fromFile;
  if (!v) {
    console.error(
      "ERROR: the openevidence-mcp dist/ path is not configured.\n" +
      "Set exactly ONE of:\n" +
      "  1. env var OE_MCP_DIST to the openevidence-mcp dist/ folder, or\n" +
      '  2. a gitignored file akagen.config.json in the repo root: {"oe_mcp_dist": "<abs path to dist>"}\n' +
      "Example (Windows): set OE_MCP_DIST=%USERPROFILE%/akathisia/openevidence-mcp/dist"
    );
    process.exit(1);
  }
  return v;
}
const DIST = requireDist(); // module-level: oe_ensemble is inherently an OE tool; fail before any side effect
const PROMPT_FILE = path.join(WING, "prompts", "gen_symptoms_v1.md");
const SLEEP_MS = 2500;

const dist = (p) => import(pathToFileURL(path.join(DIST, p)).href);

function parseArgs(argv) {
  const opts = { mode: argv[2], run: null, runs: 5, profile: "snow", timeout: 600 };
  for (let i = 3; i < argv.length; i++) {
    if (argv[i] === "--run") opts.run = argv[++i];
    else if (argv[i] === "--runs") opts.runs = parseInt(argv[++i], 10);
    else if (argv[i] === "--profile") opts.profile = argv[++i];
    else if (argv[i] === "--timeout") opts.timeout = parseInt(argv[++i], 10);
  }
  if (!opts.run) { console.error("ERROR: --run runs/<ts> required"); process.exit(1); }
  return opts;
}

function runDir(run) { return path.join(WING, run); }
function asksPath(run) { return path.join(runDir(run), "asks.json"); }

function readPrompt(runs) {
  let text = fs.readFileSync(PROMPT_FILE, "utf8").trim();
  return text;
}

async function main() {
  const opts = parseArgs(process.argv);
  const cfg = (await import(pathToFileURL(path.join(DIST, "config.js")).href));
  const cli = (await import(pathToFileURL(path.join(DIST, "openevidence-client.js")).href));
  const relay = (await import(pathToFileURL(path.join(DIST, "relay-client.js")).href));

  const config = cfg.resolveConfig();
  const rc = await relay.connectSharedRelay(config);
  const session = rc ? await rc.openSession() : null;
  if (!session) { console.error("ERROR: relay session unavailable"); process.exit(1); }
  const client = new cli.OpenEvidenceClient(config);
  client.useRelay(session);
  await client.init();
  const auth = await client.getAuthStatus();
  if (!auth.authenticated) { console.error("ERROR: OE not authenticated, status " + auth.statusCode); process.exit(1); }

  if (opts.mode === "submit") {
    fs.mkdirSync(runDir(opts.run), { recursive: true });
    const prompt = readPrompt(opts.runs);
    const manifest = { created_at: new Date().toISOString(), profile: opts.profile, runs: opts.runs, asks: [] };
    for (let i = 1; i <= opts.runs; i++) {
      const question = prompt + "\n\n(Ensemble run " + i + " of " + opts.runs + ". Answer independently.)";
      const created = await client.ask({
        question,
        modelProfileName: opts.profile,
        disableCaching: true,
        personalizationEnabled: false,
        articleType: "Ask OpenEvidence Light with citations",
        variantConfigurationFile: "prod",
      });
      manifest.asks.push({ run: String(i), article_id: created.id, status: "pending", question_chars: question.length });
      fs.writeFileSync(asksPath(opts.run), JSON.stringify(manifest, null, 2) + "\n");
      console.error("[ensemble] run " + i + "/" + opts.runs + " submitted -> " + created.id);
      await new Promise((r) => setTimeout(r, SLEEP_MS));
    }
    console.log(JSON.stringify({ submitted: manifest.asks.length, asks: manifest.asks }, null, 2));
    return;
  }

  if (opts.mode === "fetch") {
    const manifest = JSON.parse(fs.readFileSync(asksPath(opts.run), "utf8"));
    fs.mkdirSync(path.join(runDir(opts.run), "answers"), { recursive: true });
    for (const a of manifest.asks) {
      if (a.status === "fetched") { console.error("[fetch] run " + a.run + " already saved"); continue; }
      console.error("[fetch] waiting for run " + a.run + " (" + a.article_id + ")...");
      let article;
      try {
        article = await client.waitForArticle(a.article_id, { timeoutMs: opts.timeout * 1000, intervalMs: 5000 });
      } catch (e) {
        console.error("[fetch] run " + a.run + " WAIT FAILED: " + (e && e.message));
        continue;
      }
      const answer = cli.extractAnswerText(article) || "";
      const header = [
        "<!-- akagen ensemble answer -->",
        "<!-- run: " + a.run + " | article: " + a.article_id + " | profile: " + manifest.profile + " -->",
        "<!-- fetched_at_utc: " + new Date().toISOString() + " | chars: " + answer.length + " -->",
        "",
      ].join("\n");
      fs.writeFileSync(path.join(runDir(opts.run), "answers", "run" + a.run + ".md"), header + answer + "\n");
      a.status = answer ? "fetched" : "empty";
      a.answer_chars = answer.length;
      fs.writeFileSync(asksPath(opts.run), JSON.stringify(manifest, null, 2) + "\n");
      console.error("[fetch] run " + a.run + " saved (" + answer.length + " chars)");
    }
    console.log(JSON.stringify(manifest, null, 2));
    return;
  }

  console.error("ERROR: mode must be submit|fetch");
  process.exit(1);
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
