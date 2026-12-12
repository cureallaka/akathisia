// worker.mjs -- one Ox Alpha agent, running one role contract against the graph.
//
//   node lab/worker.mjs --role grounder --task lab/tasks/ground-5ht2a.json
//   node lab/worker.mjs --role skeptic  --task <file> --steps 12 --dry
//
// ============================ THE CONTRACT IS THE PROMPT ============================
// The system prompt is agents/roles/<role>.md, loaded verbatim. It is NOT paraphrased
// here and NOT summarised. ORCHESTRATION.md calls those files "versioned prompt
// contracts, not documentation -- the orchestrator loads them, and changing one is a
// change to reported output, so it goes through git like code."
//
// A prompt assembled in this file would be an unversioned parameter affecting
// reported output, which CLAUDE.md constraint 6 forbids outright. So this file adds
// only HARNESS rules -- how tools behave, how many turns remain -- and never
// scientific instruction. If a role needs to behave differently, its contract
// changes, and the diff is reviewable.
//
// ============================ WHAT THIS FILE ENFORCES ============================
// Nothing about the science. The confinement lives in tools.mjs (grounding lock,
// Gate 0 revert, path check) because a limit stated in a prompt is a request. This
// file only sequences turns and counts the budget.

import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { chat, usage, MODEL } from "./ox.mjs";
import { makeTools } from "./tools.mjs";
import { verifiedCount } from "../swarm/lib/resolve.mjs";

const args = Object.fromEntries(
  process.argv.slice(2).reduce((a, x, i, arr) => (x.startsWith("--") ? [...a, [x.slice(2), arr[i + 1]]] : a), [])
);
const ROLE = args.role ?? "grounder";
const TASK_FILE = args.task;
const MAX_STEPS = Number(args.steps ?? 14);
const DRY = "dry" in args;

// ============================ MODEL GATE (before ANY network call) ============================
// ox.mjs exports MODEL = process.env.LAB_MODEL with no default: stealth/ox-alpha is
// retired from OpenRouter and the harness must never silently substitute a model
// (run records attribute every edge to the model that asserted it). Unset => say why
// and exit non-zero here, before any request is possible.
if (!MODEL) {
  console.error("worker.mjs: refusing to run. LAB_MODEL is not set.");
  console.error("The Ox arm's free model is no longer listed by "
    + "OpenRouter (verified 2026-09-23). Choose a model explicitly: "
    + "LAB_MODEL=<vendor/model> node lab/worker.mjs ... -- which as of 2026-09-23 "
    + "is a PAID model and therefore a maintainer decision (COMMON RULES #4). No "
    + "network call has been made.");
  process.exit(2);
}

const REPO = path.resolve(args.repo ?? process.cwd());
const GRAPH = path.join(REPO, "graph");

const git = (...a) => { try { return execFileSync("git", a, { cwd: REPO, encoding: "utf8" }).trim(); } catch { return ""; } };

// ---------- role contract ----------
const contractPath = path.join(REPO, "agents/roles", ROLE + ".md");
if (!fs.existsSync(contractPath)) {
  const have = fs.readdirSync(path.join(REPO, "agents/roles")).filter((f) => f.endsWith(".md") && f !== "README.md");
  console.error("No contract for role '" + ROLE + "'. Written contracts: " + have.map((f) => f.slice(0, -3)).join(", "));
  console.error("ORCHESTRATION.md lists twelve roles; only these have contracts. Write the contract before running the role.");
  process.exit(2);
}
const contract = fs.readFileSync(contractPath, "utf8");
const contractVersion = /contract_version:\s*(\S+)/.exec(contract)?.[1] ?? "unknown";

// ---------- task ----------
if (!TASK_FILE) { console.error("--task <file.json> is required."); process.exit(2); }
const task = JSON.parse(fs.readFileSync(path.resolve(TASK_FILE), "utf8"));

// ============================ THE HARNESS BLOCK ============================
// Operational facts the contract cannot know, kept deliberately free of scientific
// judgement. Two of these are ported straight from the another project pipeline because they
// were paid for there.
const HARNESS = `
--- HARNESS (operational; your role contract above governs everything scientific) ---

TOOLS. read_doc, read_graph, list_graph, list_literature and read_literature see this
repository. search_literature, fetch_full_text, resolve_id, faers_signal and
faers_top_drugs reach outside it. The outside tools are FREE -- they cost no request
budget -- so verifying is cheap and guessing is never justified by economy.

GROUNDING IS MECHANICAL. write_edge refuses any grounding identifier you have not
already passed through resolve_id in this session. This is not a style guide: the
identifier is checked against a set, and a refusal means the id was never resolved,
not that the write was phrased badly. Resolve first, then write.

GATE 0 RUNS ON EVERY WRITE. A write that violates the schema is REVERTED and the
gate's own error messages come back to you. Fix and rewrite; the file does not exist
until the gate is clean. This costs you a turn, not a request.

WHAT THIS ARM CANNOT DO. There is no patient corpus on this machine. corpus_ref
grounding, corpus_counts, and any claim about what patients report are unavailable
here and will be refused. If a question needs the corpus, say so and finish; do not
substitute literature for it.

BUDGET. You have a hard limit on turns, stated below and counted down every turn.
Each turn is one paid request against a small daily quota. Reading is cheap; turns
are not. When the countdown reaches 2, stop investigating and write what you have
grounded -- an edge that lands and can be reviewed beats a perfect one that never
gets written.

INSUFFICIENT IS A RESULT. Your contract says so and the harness agrees: finishing
with complete:false and a clear statement of what could not be grounded is a
successful run. Producing edges you cannot ground is a failed one, even if there are
more of them.
`.trim();

const SYSTEM = contract + "\n\n" + HARNESS;

// ---------- run ----------
const branch = "lab/" + ROLE + "/" + task.id;
const startSha = git("rev-parse", "HEAD");
const startBranch = git("rev-parse", "--abbrev-ref", "HEAD");

console.log("[" + ROLE + "] task '" + task.id + "'  contract v" + contractVersion);
console.log("[" + ROLE + "] model " + MODEL + "  budget " + JSON.stringify(usage()));
if (!DRY && startSha) {
  git("checkout", "-q", "-B", branch);
  console.log("[" + ROLE + "] branch " + branch + " (from " + startBranch + " @ " + startSha.slice(0, 7) + ")");
}

const tools = makeTools({ repoRoot: REPO, graphRoot: GRAPH, role: ROLE, dry: DRY });
const specs = Object.entries(tools)
  .filter(([k]) => !k.startsWith("__"))
  .map(([, t]) => ({ type: "function", function: t.spec }));

const messages = [
  { role: "system", content: SYSTEM },
  { role: "user", content:
      "TASK: " + task.title + "\n\n" + task.prompt +
      "\n\nYou have " + MAX_STEPS + " turns." },
];

let done = null;
let totalTokens = 0;
const toolCallLog = [];

for (let step = 1; step <= MAX_STEPS; step++) {
  const left = MAX_STEPS - step + 1;
  // ============================ WHY THE COUNTDOWN REPEATS ============================
  // Ported from the another project worker, where the note reads: a single up-front number
  // gets forgotten -- the first run spent all six turns researching and never called
  // edit_file at all. Restating it every turn is what makes it behave like a budget
  // rather than a fact mentioned once.
  messages.push({ role: "system", content: "TURNS REMAINING: " + left + (left <= 2 ? " -- stop investigating. Write what you have grounded, or finish with complete:false." : "") });

  let res;
  try {
    res = await chat({ messages, tools: specs, role: ROLE });
  } catch (e) {
    console.error("[" + ROLE + "] request failed: " + e.message);
    done = { summary: "run aborted: " + e.message, complete: false };
    break;
  }
  totalTokens += res.usage?.total_tokens ?? 0;

  const msg = res.message;
  // Ox returns reasoning in a separate field and content is frequently null on a
  // tool-calling turn. Treating that as an error would abort a healthy run.
  messages.push({ role: "assistant", content: msg.content ?? "", ...(msg.tool_calls ? { tool_calls: msg.tool_calls } : {}) });

  if (msg.content) console.log("\n[" + ROLE + " " + step + "/" + MAX_STEPS + "] " + String(msg.content).trim().slice(0, 1200));

  const calls = msg.tool_calls ?? [];
  if (!calls.length) {
    if (!msg.content) {
      // No content AND no tool call: the reasoning budget ate the whole response.
      // Nudging is cheaper than aborting, but it costs a request, so say so.
      console.log("[" + ROLE + " " + step + "] empty response (reasoning consumed the budget) -- nudging");
      messages.push({ role: "user", content: "You returned nothing. Call a tool, or call finish." });
      continue;
    }
    messages.push({ role: "user", content: "Continue: call a tool, or call finish when done." });
    continue;
  }

  for (const c of calls) {
    const name = c.function?.name;
    let a = {};
    try { a = JSON.parse(c.function?.arguments || "{}"); } catch { /* reported below */ }
    const brief = JSON.stringify(a).slice(0, 200);
    console.log("  -> " + name + " " + brief);
    toolCallLog.push({ step, name, args: a });

    let out;
    const t = tools[name];
    if (!t) out = "no such tool: " + name;
    else {
      try { out = await t.run(a); }
      catch (e) {
        // Tool errors are prompts. The another project worker learned this the direct way:
        // a raw EISDIR from Node cost a whole turn of the model reasoning about
        // what the error meant. Say what went wrong AND what to do instead.
        out = "TOOL ERROR: " + e.message;
      }
    }
    out = String(out ?? "");
    console.log("     " + out.split("\n").slice(0, 4).join("\n     ").slice(0, 700) + (out.length > 700 ? " ..." : ""));
    messages.push({ role: "tool", tool_call_id: c.id, name, content: out.slice(0, 200000) });

    if (name === "finish") done = a;
  }
  if (done) break;
}

// ---------- run record (ORCHESTRATION.md §6) ----------
// "when an edge is wrong, the question is which model, under which contract version,
// asserted it, and what else did that same run produce?" Without this record that
// question is unanswerable and a systematic error cannot be swept out.
const created = tools.__created;
const record = {
  run_id: new Date().toISOString().replace(/[:.]/g, "-") + "-" + ROLE + "-" + task.id,
  role: ROLE,
  contract_version: contractVersion,
  model: MODEL,
  task: { id: task.id, title: task.title },
  graph_commit: startSha || null,
  branch: DRY ? null : branch,
  started: new Date().toISOString(),
  turns_allowed: MAX_STEPS,
  turns_used: toolCallLog.length ? Math.max(...toolCallLog.map((t) => t.step)) : 0,
  ox_requests_after: usage(),
  total_tokens: totalTokens,
  identifiers_verified: verifiedCount(),
  nodes_created: created.nodes,
  edges_created: created.edges,
  tool_calls: toolCallLog.map((t) => t.name),
  outcome: done ?? { summary: "ran out of turns without calling finish", complete: false },
  dry_run: DRY,
};

const runDir = path.join(REPO, "agents/runs");
fs.mkdirSync(runDir, { recursive: true });
const runFile = path.join(runDir, record.run_id + ".json");
fs.writeFileSync(runFile, JSON.stringify(record, null, 2) + "\n");

console.log("\n=== run complete ===");
console.log("  role            " + ROLE + " (contract v" + contractVersion + ")");
console.log("  complete        " + (done?.complete ?? false));
console.log("  summary         " + String(done?.summary ?? "(none)").slice(0, 500));
console.log("  nodes created   " + (created.nodes.join(", ") || "(none)"));
console.log("  edges created   " + (created.edges.join(", ") || "(none)"));
console.log("  ids verified    " + verifiedCount());
console.log("  ox requests     " + JSON.stringify(usage()));
console.log("  run record      agents/runs/" + path.basename(runFile));
if (!DRY && startSha) {
  console.log("\n  review with:  git diff " + startBranch + "..." + branch);
  console.log("  discard with: git checkout " + startBranch + " && git branch -D " + branch);
}
process.exit(done?.complete ? 0 : 1);
