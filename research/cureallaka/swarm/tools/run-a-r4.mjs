// run-a-r4.mjs -- swarm curriculum r4: Pass-A round 2 (seeds-v2 from the r3 C-on-A challenges).
//
//   node swarm/tools/run-a-r4.mjs --sheet [--check]    swarm/curriculum/sheet-r4.{json,md}
//   node swarm/tools/run-a-r4.mjs --prereg [--check]   swarm/curriculum/preregistration-passa-r4.json
//   node swarm/tools/run-a-r4.mjs --dry-run            first sheet seed: prompt built and checked, no call
//   node swarm/tools/run-a-r4.mjs --run --pilot        the registered pilot (first 3 sheet seeds) -> swarm/runs/A/r4/pilot/
//   node swarm/tools/run-a-r4.mjs --run [--fallback] [--concurrency N]   the round -> swarm/runs/A/r4/ (resumes)
//   node swarm/tools/run-a-r4.mjs --report [--check]   swarm/runs/A/r4/RUN-REPORT-r4.md, generated from the records
//   node swarm/tools/run-a-r4.mjs --review [--check]   swarm/runs/A/r4/review-r4.json, from the records and review-notes-r4.json
//
// Brief: swarm/HANDOFF-2026-10-16.md (r4). Shaped on swarm/tools/run-a.mjs (r2); a new tool, not an
// edit, because run-a.mjs's r1 registration pins expand.mjs's exact prompt bytes and the historical
// registrations must keep rebuilding identical. Pass A runs on swarm/passes/expand-r4.mjs, which
// carries the two recorded hardenings (r1: mandatory kills + incompatible_with; r3's falsify-a
// hardening is in falsify-a.mjs for the next Pass C). The sheet, preregistration and report modes
// are deterministic and write no wall-clock time. --run refuses unless the preregistration is
// committed, unmodified and --check-identical (P8). Selection is stratified and seeded (mulberry32),
// never "best" (P3). Writes only under swarm/curriculum/ and swarm/runs/A/r4/ (P7); the router is
// imported only after the process has changed directory into swarm/runs/A/router/ (14b correction C2).
//
// Exit codes: 0 done / identical; 1 --check different; 2 refused; 4 stopped at the cap.

import { readFileSync, writeFileSync, mkdirSync, existsSync, readdirSync } from "node:fs";
import { join, resolve, dirname, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const rel = (p) => relative(ROOT, p).split(sep).join("/");
const CUR = join(ROOT, "swarm", "curriculum");
const RUNS_A = join(ROOT, "swarm", "runs", "A");
const RUNS_R4 = join(RUNS_A, "r4");
const SEEDS_PATH = join(CUR, "seeds-v2.json");
const SHEET_JSON = join(CUR, "sheet-r4.json");
const SHEET_MD = join(CUR, "sheet-r4.md");
const PREREG = join(CUR, "preregistration-passa-r4.json");
const REPORT_MD = join(RUNS_R4, "RUN-REPORT-r4.md");
const ROUTER_CWD = join(RUNS_A, "router");

// The seeds-v2 pin: built by `swarm/lib/curriculum.mjs --in swarm/runs/A/C/records --shape r3a`
// (v2) from the r3 C-on-A records at input commit 8539886; adopted as r4's input under the
// maintainer's 2026-10-14 review delegation (the loop's own round input, as ADOPTION.md did for r1).
export const SEEDS_SHA256 = "eb21db44410ab4ce082019e0175da4e1fca18101027b9385cefd90483da31a81";
export const SELECTION = {
  prng: "mulberry32",
  seed: 20261016,
  n: 80,
  slug_cap: 2,
  falsified: "one seed from the FALSIFIED-verdict record (the inventory holds 8 FALSIFIED-verdict seeds from 1 record)",
  // No hard per-stratum minimums: the first draft's minimums starved each other under the slug cap
  // (the r3 challenges cluster several severities on one A-record slug), so the registered rule is
  // the FALSIFIED rule plus the remainder draw under the cap; the cap (2 per A-record slug, 80
  // slugs) itself guarantees >= 40 distinct questions on the sheet, and the realized table records
  // the severity mix the draw produced.
  minimums: [],
  remainder_strata: null,
};
export const REGISTERED_MODEL = "z-ai/glm-5.3-flash"; // router.mjs TIER_CHEAP default
export const FALLBACK_MODEL = "deepseek/deepseek-v4.1-flash"; // the registered pilot fallback (r2's rule)
export const CAP_USD = 20;
export const SHRINK_ABOVE_USD = 10;
export const PILOT_N = 3;
export const MAX_TOKENS = 16384; // router.mjs TIERS.cheap.maxTokens
const EST = { chars_per_token_central: 4, chars_per_token_worst: 3, output_tokens_central: 6000, attempts_worst: 2 };

class Refuse extends Error {}
const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
const lf = (buf) => Buffer.from(buf.toString("latin1").replace(/\r\n/g, "\n"), "latin1");
const sha256 = (data) => createHash("sha256").update(data).digest("hex");
const serialize = (obj) => JSON.stringify(obj, null, 2) + "\n";
const round6 = (x) => Math.round(x * 1e6) / 1e6;
const git = (...args) => execFileSync("git", ["-C", ROOT, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();

// mulberry32: a 32-bit seedable PRNG (Tommy Ettinger's); returns floats in [0, 1).
export function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function loadSeeds() {
  const buf = readFileSync(SEEDS_PATH);
  const sha = sha256(lf(buf));
  if (sha !== SEEDS_SHA256) throw new Refuse(`seeds-v2.json sha256 ${sha} is not the registered pin`);
  return JSON.parse(buf.toString("utf8"));
}

// ---- sheet (P8 selection) -------------------------------------------------------------------

export function selectSheet(seeds) {
  const rand = mulberry32(SELECTION.seed);
  const order = [...seeds]; // seeds-v2 order is P1 order; the shuffle below is the only randomness
  for (let i = order.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }
  const picked = new Map();
  const perSlug = new Map();
  const canTake = (s) => !picked.has(s.id) && (perSlug.get(s.slug) ?? 0) < SELECTION.slug_cap;
  const take = (s, stratum) => { picked.set(s.id, stratum); perSlug.set(s.slug, (perSlug.get(s.slug) ?? 0) + 1); };

  const fSlugs = new Set(seeds.filter((s) => s.verdict === "FALSIFIED").map((s) => s.slug));
  const fDone = new Set();
  for (const s of order) if (s.verdict === "FALSIFIED" && !fDone.has(s.slug) && canTake(s)) { take(s, "FALSIFIED"); fDone.add(s.slug); }
  if (fDone.size !== fSlugs.size) throw new Error("FALSIFIED quota not filled");
  for (const q of SELECTION.minimums) {
    let n = 0;
    for (const s of order) {
      if (n === q.count) break;
      if (s.verdict === q.verdict && s.severity === q.severity && canTake(s)) { take(s, `${q.verdict}|${q.severity}`); n++; }
    }
    if (n < q.count) throw new Error(`minimum ${q.verdict}|${q.severity} not filled (${n})`);
  }
  const remainder = SELECTION.n - picked.size;
  let n = 0;
  const anyStratum = SELECTION.remainder_strata === null;
  for (const s of order) {
    if (n === remainder) break;
    const k = `${s.verdict}|${s.severity}`;
    if ((anyStratum || SELECTION.remainder_strata.includes(k)) && canTake(s)) { take(s, "remainder " + k); n++; }
  }
  if (picked.size !== SELECTION.n) throw new Error(`sheet has ${picked.size} seeds, not ${SELECTION.n}`);

  const sheetSeeds = seeds.filter((s) => picked.has(s.id)).map((s) => ({ ...s, stratum: picked.get(s.id) }));
  const realized = {};
  for (const s of sheetSeeds) realized[s.stratum] = (realized[s.stratum] ?? 0) + 1;
  const byCell = {};
  for (const s of sheetSeeds) { const k = `${s.verdict}|${s.severity}`; byCell[k] = (byCell[k] ?? 0) + 1; }
  const sortKeys = (o) => Object.fromEntries(Object.entries(o).sort((a, b) => cmp(a[0], b[0])));
  return {
    realized: sortKeys(realized),
    by_verdict_severity: sortKeys(byCell),
    distinct_slugs: new Set(sheetSeeds.map((s) => s.slug)).size,
    max_per_slug: Math.max(...[...perSlug.values()].filter((v) => v > 0)),
    seeds: sheetSeeds,
  };
}

function buildSheet() {
  const art = loadSeeds();
  const sel = selectSheet(art.seeds);
  const sheet = {
    tool: "swarm/tools/run-a-r4.mjs r4 sheet",
    input: { seeds: "swarm/curriculum/seeds-v2.json", sha256: SEEDS_SHA256, commit: art.input.commit,
             source: art.input.source, tool: art.tool },
    selection: {
      prng: SELECTION.prng, seed: SELECTION.seed, n: SELECTION.n, slug_cap: SELECTION.slug_cap,
      falsified: SELECTION.falsified, minimums: SELECTION.minimums, remainder_strata: SELECTION.remainder_strata,
      realized: sel.realized, by_verdict_severity: sel.by_verdict_severity,
      distinct_slugs: sel.distinct_slugs, max_per_slug: sel.max_per_slug,
    },
    seeds: sel.seeds,
  };
  return { json: serialize(sheet), md: renderSheetMd(sheet), sheet };
}

function renderSheetMd(sheet) {
  const L = ["# Pass-A round 2 sheet (swarm curriculum r4)", ""];
  L.push(`Generated by \`swarm/tools/run-a-r4.mjs --sheet\` from \`${sheet.input.seeds}\` (sha256 \`${sheet.input.sha256.slice(0, 12)}…\`, ` +
    `input commit \`${sheet.input.commit}\`, source \`${sheet.input.source}\`). ${sheet.seeds.length} seeds, drawn by a seeded stratified shuffle ` +
    `(${sheet.selection.prng}, seed ${sheet.selection.seed}); listed in file order (slug, then challenge index). The order is not a ranking, ` +
    "and the draw is not a judgement of quality. Do not edit by hand: regenerate with `--sheet`.", "");
  L.push("| Stratum | Seeds |", "|---|---|");
  for (const [k, v] of Object.entries(sheet.selection.realized)) L.push(`| ${k.replaceAll("|", "\\|")} | ${v} |`);
  L.push("");
  L.push("Each open question is a Pass-C Skeptic's own `experiment_needed` text, quoted verbatim (r3's challenges over the r1");
  L.push("Pass-A records). For each seed, Pass A drafts the competing mechanisms this experiment would discriminate, per");
  L.push("`agents/roles/scientist.md`. The origin line is context only: it says where the question came from, and it is not a thesis");
  L.push("to defend (`DISCOVERY_LAB.md` section 6).", "");
  for (const s of sheet.seeds) {
    L.push(`## \`${s.id}\``, "");
    L.push(`Origin (context only): \`${s.slug}\`, verdict ${s.verdict}, severity ${s.severity}, polarity ${s.polarity ?? "none"}; stratum ${s.stratum}.`, "");
    for (const line of s.experiment_needed.split("\n")) L.push(line === "" ? ">" : "> " + line);
    L.push("", "Task: draft the competing mechanisms this experiment would discriminate, per `agents/roles/scientist.md`.", "");
  }
  return L.join("\n");
}

// ---- preregistration ------------------------------------------------------------------------

async function buildPrereg() {
  const { json: sheetJson, md: sheetMd, sheet } = buildSheet();
  const ex = await import("../passes/expand-r4.mjs");
  const { TIERS } = await import("../router.mjs");
  const cheap = TIERS.cheap;
  const pin = cheap.costPerMInput / 1e6, pout = cheap.costPerMOutput / 1e6;
  const messages = sheet.seeds.map((s) => ex.buildMessages(s));
  const chars = messages.map((m) => m.reduce((n, x) => n + x.content.length, 0));
  const inC = chars.map((c) => Math.ceil(c / EST.chars_per_token_central));
  const inW = chars.map((c) => Math.ceil(c / EST.chars_per_token_worst));
  const perCentral = inC.map((t) => t * pin + EST.output_tokens_central * pout);
  const perWorst = inW.map((t) => (t * pin + MAX_TOKENS * pout) * EST.attempts_worst);
  const sum = (xs) => xs.reduce((a, b) => a + b, 0);
  const totalCentral = sum(perCentral), totalWorst = sum(perWorst);
  const contract = readFileSync(join(ROOT, ex.CONTRACT_PATH));
  const prereg = {
    registration: "swarm curriculum r4, Pass-A round 2",
    brief: "swarm/HANDOFF-2026-10-16.md",
    registered_before_any_call: "This file is committed before the first model call; swarm/tools/run-a-r4.mjs --run refuses unless it is committed, unmodified and --check-identical.",
    input: {
      ...sheet.input,
      adoption: "seeds-v2.json was emitted by swarm/lib/curriculum.mjs v2 (shape r3a) from the r3 C-on-A records (input commit 8539886) and is adopted as r4's input under the maintainer's 2026-10-14 review delegation, the same basis as ADOPTION.md for r1; the sha256 pin above is the adoption record",
    },
    selection: {
      ...sheet.selection,
      procedure: "One Fisher-Yates shuffle of seeds-v2.json's seeds (file order) driven by mulberry32(seed). Scanning the shuffled order: (1) one seed from the FALSIFIED-verdict record; (2) the minimums, in the order listed; (3) the remainder from remainder_strata. A slug (one r1 A record) is taken at most slug_cap times sheet-wide. The sheet lists the picks in file order. The minimums are the inventory's three largest minority strata, registered here before any call; the remainder draws from WEAKENED|major (744 available) first.",
      inventory: "seeds-v2: 876 seeds from 80 r3 C-on-A records over 80 r1 A-record slugs; WEAKENED|major 744, WEAKENED|critical 78, WEAKENED|minor 14, INSUFFICIENT|major 28, INSUFFICIENT|critical 4, FALSIFIED|major 5, FALSIFIED|critical 3; dedupe 0 (no collision across the r3 challenges).",
    },
    sheet: {
      json: rel(SHEET_JSON), json_sha256: sha256(Buffer.from(sheetJson, "utf8")),
      md: rel(SHEET_MD), md_sha256: sha256(Buffer.from(sheetMd, "utf8")),
      n: sheet.seeds.length,
    },
    model: {
      tier: "cheap (TIER_CHEAP)", model: REGISTERED_MODEL, max_tokens: MAX_TOKENS,
      temperature: ex.RUN_SETTINGS.temperature, reasoning: ex.RUN_SETTINGS.reasoning, seed: ex.RUN_SETTINGS.seed,
      usage_accounting: "OpenRouter usage.include = true; each call's billed usage.cost is the cost of record",
      pilot_rule: `Before the round, the first ${PILOT_N} sheet seeds run as a pilot under these settings (records kept under swarm/runs/A/r4/pilot/). If at least 2 of the ${PILOT_N} end with empty or unparseable content after their one retry, the whole round runs on ${FALLBACK_MODEL} instead, with the identical prompt. Otherwise it runs on ${REGISTERED_MODEL}. Pilot calls count toward the cap. The cheap tier completed 83/83 Pass-A calls in r2 with zero content-filter hits.`,
      fallback_model: FALLBACK_MODEL,
    },
    prompt: {
      builder: "swarm/passes/expand-r4.mjs buildMessages(seed)",
      hardenings: [
        "r1's recorded review hardening (review-notes-r1.json): every mechanism's incompatible_with lists at least one other mechanism id, and kills is mandatory and never empty - both now stated in the instructions (expand.mjs itself stays byte-identical: the r1 registration pins its prompt)",
        "the origin line says 'attacking the mechanisms drafted for the seed' because r4's seeds originate in C-on-A records, not pathway reviews",
        "falsify-a.mjs carries r3's recorded challenge-schema hardening (exactly the seven keys) for the NEXT Pass-C round; it does not affect this Pass-A round",
      ],
      contract: ex.CONTRACT_PATH,
      contract_sha256: sha256(lf(contract)),
      system_prompt_sha256: sha256(Buffer.from(ex.SYSTEM_PROMPT, "utf8")),
      messages_sha256: sha256(Buffer.from(JSON.stringify(messages), "utf8")),
      user_message: "the seed's experiment_needed verbatim as OPEN QUESTION, then an ORIGIN line (slug, verdict, severity) labelled context only, not a thesis to defend (P6)",
      // Outside the contract text, which itself quotes "find evidence that X" as the pattern to refuse.
      phrase_checks: { find_evidence_outside_contract: messages.filter((m) => /find evidence/i.test(m.map((x) => x.content.replace(ex.SCIENTIST_CONTRACT, "")).join("\n"))).length },
    },
    run: {
      concurrency: "5 (at most 10)",
      retry: "one retry per seed, only on a transport error, empty content, or content with no parseable JSON object. No retry on a schema or compliance shortfall: that is a recorded finding, not a re-draw.",
      cap_stop: `Before each call the runner projects billed spend + (calls in flight + 1) x a per-call bound; it stops launching, finishes the calls in flight and checkpoints when the projection crosses $${CAP_USD}.`,
      checkpoint: "swarm/runs/A/r4/checkpoint.json (pilot: swarm/runs/A/r4/pilot/checkpoint.json); --run resumes from it",
      router_ledger: "router.mjs's own ledger lands at swarm/runs/A/router/swarm/ledger.json (estimate only; brief C2)",
    },
    cost: {
      pricing_source: "router.mjs TIERS.cheap table (maintainer ruling 2026-10-02), an estimate. The September run found a router table 6x low for another model, so the round meters billed cost.",
      price_per_mtok_usd: { input: cheap.costPerMInput, output: cheap.costPerMOutput },
      basis: "input tokens from the 80 actual prompts (characters / 4 central, / 3 worst); output 6,000 tokens per call central (reasoning plus content, an assumption), the 16,384 max_tokens ceiling worst; worst also assumes every seed needs its retry. r2 basis: 83 cheap-tier calls billed $0.0639 (RUN-REPORT-r1.md).",
      prompt_chars: { min: Math.min(...chars), max: Math.max(...chars), total: sum(chars) },
      per_seed_usd: { central_max: round6(Math.max(...perCentral)), worst_max: round6(Math.max(...perWorst)) },
      total_usd: { central: round6(totalCentral), worst: round6(totalWorst) },
      cap_usd: CAP_USD,
      shrink_rule: `N shrinks if the central total exceeds $${SHRINK_ABOVE_USD}`,
      shrink_triggered: totalCentral > SHRINK_ABOVE_USD,
    },
    success_criteria: {
      a: "Every record carries at least 2 mutually incompatible mechanisms (outcome COMPETING_MECHANISMS, >= 2 mechanisms, each naming at least one other listed mechanism in incompatible_with), or the contract's valid outcome ADEQUATELY_EXPLAINED_NO_COMPETITOR with a non-empty reason.",
      b: "Every mechanism has non-empty statement, explains, fails_to_explain and kills, and a level from: " + ex.LEVELS.join(", ") + ". The hardened prompt states both requirements; a shortfall remains a recorded finding, never a re-draw.",
      c: "Zero mechanism statements match /\\bclearly\\b|\\bstrongly suggests\\b|\\bwell[- ]established\\b/i.",
      d: `Billed spend for the round, pilot included, is at most $${CAP_USD}.`,
      judged: "In T4, as pass/fail compliance facts over all records (swarm/passes/expand-r4.mjs compliance()); a record that failed after its retry counts as failing (a) and (b). Not scores. A criterion that fails is a recorded finding, never a hidden repair.",
    },
    kill_condition_rule: "Every mechanism's kills field states the observation that would kill it (scientist.md: mandatory; Gate 0 enforces it on graph nodes).",
    no_self_grading: "T4 checks compliance only. Nothing is ranked, rated, deleted or rewritten; verdicts on substance come only from a later Pass C by a different role and model.",
    out_of_scope: "Pass B/C on the r4 records is a later brief with its own preregistration and cap.",
  };
  return { json: serialize(prereg), prereg, sheetJson, sheetMd };
}

// ---- --check helper -------------------------------------------------------------------------

function compareOrWrite(files, check) {
  let same = true;
  for (const [p, text] of files) {
    if (check) {
      const eq = existsSync(p) && Buffer.from(text, "utf8").equals(lf(readFileSync(p)));
      console.log(`${existsSync(p) ? (eq ? "identical" : "DIFFERENT") : "MISSING  "}  ${rel(p)}`);
      if (!eq) same = false;
    } else {
      mkdirSync(dirname(p), { recursive: true });
      writeFileSync(p, text, "utf8");
      console.log(`wrote ${rel(p)}`);
    }
  }
  return check && !same ? 1 : 0;
}

// ---- runner ---------------------------------------------------------------------------------

const recordName = (id) => id.replace("#c", "--c") + ".json";

async function verifyRegistration() {
  const tracked = git("log", "-1", "--format=%H", "--", rel(PREREG));
  if (!tracked) throw new Refuse("the preregistration is not committed");
  const dirty = git("status", "--porcelain", "--", rel(PREREG), rel(SHEET_JSON), "swarm/passes/expand-r4.mjs", "swarm/tools/run-a-r4.mjs");
  if (dirty) throw new Refuse("the preregistration, sheet, expand-r4.mjs or run-a-r4.mjs has uncommitted changes:\n" + dirty);
  const { json } = await buildPrereg();
  if (!Buffer.from(json, "utf8").equals(lf(readFileSync(PREREG)))) throw new Refuse("the preregistration does not rebuild identical");
  return { commit: tracked.slice(0, 7), prereg: JSON.parse(json) };
}

async function runRound({ pilot, fallback, concurrency }) {
  if (process.env.TIER_CHEAP && !fallback) throw new Refuse(`TIER_CHEAP is set (${process.env.TIER_CHEAP}); the registered model is the router default`);
  if (fallback) process.env.TIER_CHEAP = FALLBACK_MODEL;
  mkdirSync(join(ROUTER_CWD, "swarm"), { recursive: true });
  process.chdir(ROUTER_CWD); // before the router loads: its ledger follows the cwd (brief C2)
  const reg = await verifyRegistration();
  const ex = await import("../passes/expand-r4.mjs");
  const { TIERS } = await import("../router.mjs");
  const model = TIERS.cheap.model;
  if (model !== (fallback ? FALLBACK_MODEL : REGISTERED_MODEL)) throw new Refuse(`router resolves the cheap tier to ${model}`);

  const sheet = JSON.parse(readFileSync(SHEET_JSON, "utf8"));
  const items = pilot ? sheet.seeds.slice(0, PILOT_N) : sheet.seeds;
  const base = pilot ? join(RUNS_R4, "pilot") : RUNS_R4;
  const recDir = join(base, "records");
  mkdirSync(recDir, { recursive: true });
  const cpPath = join(base, "checkpoint.json");
  const state = existsSync(cpPath) ? JSON.parse(readFileSync(cpPath, "utf8"))
    : { round: pilot ? "r4-pilot" : "r4", registration_commit: reg.commit, model, done: [], failed: [], billed_usd: 0, unbilled_calls: 0, unbilled_router_estimate_usd: 0, calls: 0, max_call_usd: 0, cap_stopped: false };
  if (state.model !== model) throw new Refuse(`checkpoint model ${state.model} differs from ${model}`);
  // Spend across the whole round (pilot + main) counts toward the cap.
  const otherCp = pilot ? join(RUNS_R4, "checkpoint.json") : join(RUNS_R4, "pilot", "checkpoint.json");
  const otherSpend = existsSync(otherCp) ? (() => { const o = JSON.parse(readFileSync(otherCp, "utf8")); return o.billed_usd + 6 * o.unbilled_router_estimate_usd; })() : 0;
  const saveState = () => writeFileSync(cpPath, serialize(state), "utf8");

  const pin = TIERS.cheap.costPerMInput / 1e6, pout = TIERS.cheap.costPerMOutput / 1e6;
  const tableWorst = 4000 * pin + MAX_TOKENS * pout;
  const bound = () => Math.max(tableWorst, 2 * state.max_call_usd);
  const spent = () => otherSpend + state.billed_usd + 6 * state.unbilled_router_estimate_usd;
  let inflight = 0, stop = false;
  const mayLaunch = () => {
    if (stop) return false;
    if (spent() + (inflight + 1) * bound() > CAP_USD) { stop = true; state.cap_stopped = true; return false; }
    return true;
  };

  const todo = items.filter((s) => !state.done.includes(s.id) && !state.failed.includes(s.id));
  console.log(`${pilot ? "PILOT" : "ROUND"}: ${todo.length} of ${items.length} seeds to run on ${model}; spent so far $${spent().toFixed(4)}; cap $${CAP_USD}`);

  async function one(s) {
    const attempts = [];
    let last = null;
    for (let a = 1; a <= 2; a++) {
      if (!mayLaunch()) break;
      inflight++;
      let r = null, error = null;
      try { r = await ex.expandSeed(s); } catch (e) { error = String(e?.message ?? e).slice(0, 400); }
      inflight--;
      state.calls++;
      const billed = typeof r?.usage?.cost === "number" ? r.usage.cost : null;
      if (billed !== null) { state.billed_usd += billed; state.max_call_usd = Math.max(state.max_call_usd, billed); }
      else if (r) { state.unbilled_calls++; state.unbilled_router_estimate_usd += r.router_cost_estimate_usd ?? 0; }
      const usable = r !== null && r.content.trim() !== "" && r.parsed !== null && typeof r.parsed === "object" && !Array.isArray(r.parsed);
      attempts.push({
        attempt: a, error, finish_reason: r?.finish_reason ?? null, served_model: r?.served_model ?? null, served_provider: r?.served_provider ?? null,
        prompt_tokens: r?.usage?.prompt_tokens ?? null, completion_tokens: r?.usage?.completion_tokens ?? null,
        reasoning_tokens: r?.usage?.completion_tokens_details?.reasoning_tokens ?? null,
        billed_usd: billed, router_estimate_usd: r?.router_cost_estimate_usd ?? null,
        content_chars: r ? r.content.length : null, usable,
      });
      last = r;
      if (usable) break;
    }
    if (attempts.length === 0) return; // cap stop before the first attempt: the seed stays to-do
    const ok = attempts.at(-1).usable;
    const { stratum, ...seed } = s;
    const record = {
      id: s.id, pass: "A", round: pilot ? "r4-pilot" : "r4",
      registration: rel(PREREG), registration_commit: reg.commit,
      seed: { ...seed, stratum },
      epistemic: "SPECULATIVE",
      model, status: ok ? "OK" : "FAILED",
      attempts,
      billed_usd: round6(attempts.reduce((n, x) => n + (x.billed_usd ?? 0), 0)),
      response: ok ? last.parsed : null,
      raw: last ? last.content : null,
      timestamp: new Date().toISOString(),
    };
    writeFileSync(join(recDir, recordName(s.id)), serialize(record), "utf8");
    (ok ? state.done : state.failed).push(s.id);
    saveState();
    console.log(`  ${ok ? "OK    " : "FAILED"} ${s.id}  attempts ${attempts.length}  $${record.billed_usd.toFixed(5)}  spent $${spent().toFixed(4)}`);
  }

  const queue = [...todo];
  const worker = async () => { while (queue.length && !stop) await one(queue.shift()); };
  await Promise.all(Array.from({ length: Math.min(concurrency, queue.length || 1) }, worker));
  state.done.sort(cmp); state.failed.sort(cmp);
  saveState();
  const remaining = items.filter((s) => !state.done.includes(s.id) && !state.failed.includes(s.id)).length;
  console.log(`${pilot ? "PILOT" : "ROUND"} END: done ${state.done.length}, failed ${state.failed.length}, remaining ${remaining}, calls ${state.calls}, billed $${state.billed_usd.toFixed(5)}, unbilled calls ${state.unbilled_calls}${state.cap_stopped ? ", CAP STOP" : ""}`);
  if (pilot) {
    const recs = items.map((s) => join(recDir, recordName(s.id))).filter(existsSync).map((p) => JSON.parse(readFileSync(p, "utf8")));
    const bad = recs.filter((r) => r.status === "FAILED").length;
    console.log(`PILOT RULE: ${bad} of ${PILOT_N} failed after retry -> ${bad >= 2 ? "FALLBACK to " + FALLBACK_MODEL : "round runs on " + model}`);
  }
  return state.cap_stopped ? 4 : 0;
}

async function dryRun() {
  const { sheet } = buildSheet();
  const ex = await import("../passes/expand-r4.mjs");
  const s = sheet.seeds[0];
  const m = ex.buildMessages(s);
  const all = m.map((x) => x.content.replace(ex.SCIENTIST_CONTRACT, "")).join("\n"); // the contract quotes the banned phrase
  const checks = {
    seed: s.id,
    system_chars: m[0].content.length,
    user_chars: m[1].content.length,
    contract_included: m[0].content.startsWith(ex.SCIENTIST_CONTRACT),
    seed_text_verbatim: m[1].content.includes(s.experiment_needed),
    origin_labelled_context: m[1].content.includes("context only, not a thesis to defend"),
    hardening_kills: /kills field is mandatory and never empty/.test(m[0].content),
    hardening_incompatible: /incompatible_with lists at least one other mechanism id/.test(m[0].content),
    no_find_evidence: !/find evidence/i.test(all),
    no_api_key_in_prompt: !/sk-or-|Bearer/.test(all),
  };
  console.log(JSON.stringify(checks, null, 2));
  console.log("--- user message ---\n" + m[1].content);
  return Object.entries(checks).every(([k, v]) => typeof v !== "boolean" || v) ? 0 : 1;
}

// ---- run report -----------------------------------------------------------------------------

function readRecords(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((n) => n.endsWith(".json")).sort(cmp).map((n) => JSON.parse(readFileSync(join(dir, n), "utf8")));
}

function buildReport() {
  const prereg = JSON.parse(readFileSync(PREREG, "utf8"));
  const main = readRecords(join(RUNS_R4, "records"));
  const pilot = readRecords(join(RUNS_R4, "pilot", "records"));
  const cp = existsSync(join(RUNS_R4, "checkpoint.json")) ? JSON.parse(readFileSync(join(RUNS_R4, "checkpoint.json"), "utf8")) : null;
  const pcp = existsSync(join(RUNS_R4, "pilot", "checkpoint.json")) ? JSON.parse(readFileSync(join(RUNS_R4, "pilot", "checkpoint.json"), "utf8")) : null;
  const sum = (xs) => xs.reduce((a, b) => a + b, 0);
  const tok = (recs, k) => sum(recs.flatMap((r) => r.attempts.map((a) => a[k] ?? 0)));
  const billed = (recs) => sum(recs.map((r) => r.billed_usd));
  const usd = (x) => "$" + x.toFixed(4);
  const total = billed(main) + billed(pilot);
  const unbilled = (cp?.unbilled_calls ?? 0) + (pcp?.unbilled_calls ?? 0);
  const L = ["# Pass-A round 2: run report (swarm curriculum r4)", ""];
  L.push("Generated by `node swarm/tools/run-a-r4.mjs --report` from the records under `swarm/runs/A/r4/`; do not edit by hand.");
  L.push("Registration: `swarm/curriculum/preregistration-passa-r4.json` (committed " + (main[0]?.registration_commit ?? pilot[0]?.registration_commit ?? "?") + ").", "");
  L.push("## Counts", "", "| | Pilot | Round |", "|---|---|---|");
  L.push(`| seeds on the sheet | ${PILOT_N} | ${prereg.sheet.n} |`);
  L.push(`| records written | ${pilot.length} | ${main.length} |`);
  L.push(`| OK (parseable object) | ${pilot.filter((r) => r.status === "OK").length} | ${main.filter((r) => r.status === "OK").length} |`);
  L.push(`| FAILED after one retry | ${pilot.filter((r) => r.status === "FAILED").length} | ${main.filter((r) => r.status === "FAILED").length} |`);
  L.push(`| seeds that used the retry | ${pilot.filter((r) => r.attempts.length > 1).length} | ${main.filter((r) => r.attempts.length > 1).length} |`);
  L.push(`| calls | ${sum(pilot.map((r) => r.attempts.length))} | ${sum(main.map((r) => r.attempts.length))} |`);
  L.push(`| model (requested) | ${pilot[0]?.model ?? "-"} | ${main[0]?.model ?? "-"} |`);
  const served = (recs) => [...new Set(recs.flatMap((r) => r.attempts.map((a) => a.served_model).filter(Boolean)))].sort(cmp).join(", ") || "-";
  L.push(`| model (served) | ${served(pilot)} | ${served(main)} |`);
  L.push(`| prompt tokens | ${tok(pilot, "prompt_tokens")} | ${tok(main, "prompt_tokens")} |`);
  L.push(`| completion tokens | ${tok(pilot, "completion_tokens")} | ${tok(main, "completion_tokens")} |`);
  L.push(`| of which reasoning | ${tok(pilot, "reasoning_tokens")} | ${tok(main, "reasoning_tokens")} |`);
  const fr = (recs) => { const o = {}; for (const r of recs) for (const a of r.attempts) o[a.finish_reason ?? "none"] = (o[a.finish_reason ?? "none"] ?? 0) + 1; return Object.entries(o).sort((a, b) => cmp(a[0], b[0])).map(([k, v]) => `${k} ${v}`).join(", ") || "-"; };
  L.push(`| finish reasons (per call) | ${fr(pilot)} | ${fr(main)} |`, "");
  L.push("## Cost", "", "| | USD |", "|---|---|");
  L.push(`| billed, pilot (OpenRouter usage.cost) | ${usd(billed(pilot))} |`);
  L.push(`| billed, round | ${usd(billed(main))} |`);
  L.push(`| billed, total | ${usd(total)} |`);
  L.push(`| calls with no billed cost reported | ${unbilled} |`);
  L.push(`| router table estimate, total | ${usd(sum([...pilot, ...main].flatMap((r) => r.attempts.map((a) => a.router_estimate_usd ?? 0))))} |`);
  L.push(`| preregistered estimate, central / worst | ${usd(prereg.cost.total_usd.central)} / ${usd(prereg.cost.total_usd.worst)} |`);
  L.push(`| cap | ${usd(prereg.cost.cap_usd)} |`);
  L.push(`| headroom under the cap | ${usd(prereg.cost.cap_usd - total)} |`);
  L.push(`| cap stop | ${cp?.cap_stopped || pcp?.cap_stopped ? "yes" : "no"} |`, "");
  const failures = [...pilot, ...main].filter((r) => r.status === "FAILED" || r.attempts.some((a) => a.error));
  L.push("## Failures and retries", "");
  if (failures.length === 0) L.push("None.", "");
  else {
    L.push("| record | round | status | attempt errors / finish reasons |", "|---|---|---|---|");
    for (const r of failures) L.push(`| \`${r.id}\` | ${r.round} | ${r.status} | ${r.attempts.map((a) => a.error ? "error: " + a.error.replace(/\|/g, "/").slice(0, 80) : "finish " + a.finish_reason + (a.usable ? "" : " (unusable)")).join("; ")} |`);
    L.push("");
  }
  L.push("## Per seed", "", "| record | stratum | status | calls | prompt tok | completion tok | billed |", "|---|---|---|---|---|---|---|");
  for (const r of [...pilot, ...main]) {
    L.push(`| \`${r.id}\`${r.round === "r4-pilot" ? " (pilot)" : ""} | ${r.seed.stratum.replaceAll("|", "\\|")} | ${r.status} | ${r.attempts.length} | ${tok([r], "prompt_tokens")} | ${tok([r], "completion_tokens")} | ${usd(r.billed_usd)} |`);
  }
  return L.join("\n") + "\n";
}

// ---- delegated compliance review (T4) -------------------------------------------------------

const REVIEW_JSON = join(RUNS_R4, "review-r4.json");
const REVIEW_NOTES = join(RUNS_R4, "review-notes-r4.json");
export const FULL_READ = { prng: "mulberry32", seed: 20261017, n: 10, from: "round records (not the pilot), in file order, one shuffle" };
// Informational only (not a registered criterion): other hedging or certainty words, and citation-like strings the
// prompt asked the model not to write.
const HEDGE_RE = /\b(likely|unlikely|probably|presumably|undoubtedly|certainly|well[- ]known|established|proven|definitively)\b/gi;
const CITE_RE = /\b(PMID|doi:|10\.\d{4,}\/|et al\.|NCT\d{8})|\(\d{4}\)/gi;

async function buildReview() {
  const ex = await import("../passes/expand-r4.mjs");
  const prereg = JSON.parse(readFileSync(PREREG, "utf8"));
  const main = readRecords(join(RUNS_R4, "records"));
  const pilot = readRecords(join(RUNS_R4, "pilot", "records"));
  const all = [...pilot, ...main];
  const rows = all.map((r) => {
    const c = ex.compliance(r.response);
    const mechs = Array.isArray(r.response?.mechanisms) ? r.response.mechanisms : [];
    const text = JSON.stringify(r.response ?? {});
    return {
      id: r.id, round: r.round, status: r.status, outcome: r.response?.outcome ?? null,
      a_competing: r.status === "OK" && c.a_competing,
      b_fields: r.status === "OK" && c.b_fields,
      c_no_confidence_language: c.c_no_confidence_language,
      confidence_hits: c.confidence_hits,
      score_keys: c.score_keys,
      mechanism_count: c.mechanism_count, distinct_levels: c.distinct_levels, distinct_predictions: c.distinct_predictions,
      components_named: mechs.every((m) => Array.isArray(m?.components) && m.components.length > 0 && m.components.every((x) => ex.COMPONENTS.includes(x))),
      info_hedge_words: [...new Set((text.match(HEDGE_RE) ?? []).map((w) => w.toLowerCase()))].sort(cmp),
      info_citation_like: [...new Set(text.match(CITE_RE) ?? [])].sort(cmp),
    };
  });
  const count = (k) => rows.filter((x) => x[k]).length;
  const billed = all.reduce((n, r) => n + r.billed_usd, 0);
  const criteria = {
    a: { rule: prereg.success_criteria.a, pass: count("a_competing") === rows.length, records_passing: count("a_competing"), records: rows.length, failing: rows.filter((x) => !x.a_competing).map((x) => x.id) },
    b: { rule: prereg.success_criteria.b, pass: count("b_fields") === rows.length, records_passing: count("b_fields"), records: rows.length, failing: rows.filter((x) => !x.b_fields).map((x) => x.id) },
    c: { rule: prereg.success_criteria.c, pass: count("c_no_confidence_language") === rows.length, records_passing: count("c_no_confidence_language"), records: rows.length, failing: rows.filter((x) => !x.c_no_confidence_language).map((x) => x.id) },
    d: { rule: prereg.success_criteria.d, pass: billed <= prereg.cost.cap_usd, billed_usd: round6(billed), cap_usd: prereg.cost.cap_usd },
  };
  const rand = mulberry32(FULL_READ.seed);
  const ids = main.map((r) => r.id);
  for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
  const sample = ids.slice(0, FULL_READ.n).sort(cmp);
  const notes = existsSync(REVIEW_NOTES) ? JSON.parse(readFileSync(REVIEW_NOTES, "utf8")) : null;
  const tally = (k) => { const o = {}; for (const x of rows) for (const w of x[k]) o[w] = (o[w] ?? 0) + 1; return Object.fromEntries(Object.entries(o).sort((a, b) => cmp(a[0], b[0]))); };
  return serialize({
    review: "swarm curriculum r4, Pass-A round 2: delegated compliance review (HANDOFF-2026-10-16.md T4)",
    what_this_is: "Pass/fail compliance facts against the registered criteria and scientist.md, plus a full read of a seeded sample. Not a score, rank or verdict on substance; nothing deleted or rewritten. Substance is a later Pass C's job, by a different role and model.",
    registration: rel(PREREG),
    records: { pilot: pilot.length, round: main.length, total: rows.length },
    criteria,
    all_criteria_pass: Object.values(criteria).every((x) => x.pass),
    shape: {
      outcomes: rows.reduce((o, x) => ((o[x.outcome ?? "none"] = (o[x.outcome ?? "none"] ?? 0) + 1), o), {}),
      mechanism_count: rows.reduce((o, x) => ((o[x.mechanism_count] = (o[x.mechanism_count] ?? 0) + 1), o), {}),
      distinct_levels: rows.reduce((o, x) => ((o[x.distinct_levels] = (o[x.distinct_levels] ?? 0) + 1), o), {}),
      records_with_one_prediction_per_mechanism: rows.filter((x) => x.distinct_predictions === x.mechanism_count).length,
      records_naming_components_on_every_mechanism: count("components_named"),
      records_with_score_keys: rows.filter((x) => x.score_keys.length).length,
    },
    informational: {
      note: "Not registered criteria. Hedge or certainty words anywhere in a response (regex HEDGE_RE), and citation-like strings (CITE_RE) the prompt asked the model not to write: records containing each.",
      hedge_words: tally("info_hedge_words"),
      citation_like: tally("info_citation_like"),
    },
    full_read: {
      ...FULL_READ,
      sample,
      reviewer: notes?.reviewer ?? null,
      label: notes?.label ?? null,
      checklist: notes?.checklist ?? null,
      reads: sample.map((id) => ({ id, ...(notes?.reads?.[id] ?? { notes: null }) })),
      summary: notes?.summary ?? null,
    },
    per_record: rows,
  });
}

// ---- CLI ------------------------------------------------------------------------------------

async function main(argv) {
  const has = (f) => argv.includes(f);
  const known = ["--sheet", "--prereg", "--dry-run", "--run", "--pilot", "--fallback", "--report", "--review", "--check", "--concurrency"];
  for (let i = 0; i < argv.length; i++) {
    if (!known.includes(argv[i])) throw new Refuse(`unknown argument ${argv[i]}`);
    if (argv[i] === "--concurrency") i++;
  }
  const check = has("--check");
  if (has("--sheet")) { const { json, md } = buildSheet(); return compareOrWrite([[SHEET_JSON, json], [SHEET_MD, md]], check); }
  if (has("--prereg")) { const { json } = await buildPrereg(); return compareOrWrite([[PREREG, json]], check); }
  if (has("--dry-run")) return dryRun();
  if (has("--report")) return compareOrWrite([[REPORT_MD, buildReport()]], check);
  if (has("--review")) return compareOrWrite([[REVIEW_JSON, await buildReview()]], check);
  if (has("--run")) {
    const ci = argv.indexOf("--concurrency");
    const concurrency = ci >= 0 ? Number(argv[ci + 1]) : 5;
    if (!Number.isInteger(concurrency) || concurrency < 1 || concurrency > 10) throw new Refuse("--concurrency must be 1..10");
    return runRound({ pilot: has("--pilot"), fallback: has("--fallback"), concurrency });
  }
  throw new Refuse("one of --sheet, --prereg, --dry-run, --run, --report, --review is required");
}

if (import.meta.main) {
  try { process.exitCode = await main(process.argv.slice(2)); }
  catch (e) {
    if (e instanceof Refuse) { console.error("run-a-r4: refused: " + e.message); process.exitCode = 2; }
    else { console.error(e?.stack ?? String(e)); process.exitCode = 3; }
  }
}
