// run-c-r3.mjs -- swarm curriculum r3: Pass C on the r1 Pass-A records (preregistration, runner, report, review).
//
//   node swarm/tools/run-c-r3.mjs --prereg [--check]   swarm/curriculum/preregistration-passc-r3.json
//   node swarm/tools/run-c-r3.mjs --dry-run            first A record: build the prompt, run the prompt checks, no call
//   node swarm/tools/run-c-r3.mjs --pilot              the registered pilot (first 2 A records) -> swarm/runs/A/C/pilot/
//   node swarm/tools/run-c-r3.mjs --run [--concurrency N]   the round -> swarm/runs/A/C/ (resumes)
//   node swarm/tools/run-c-r3.mjs --report [--check]   swarm/runs/A/C/RUN-REPORT-r3.md, generated from the records
//   node swarm/tools/run-c-r3.mjs --review [--check]   swarm/runs/A/C/review-r3.json, from the records and review-notes-r3.json
//
// Continues swarm/HANDOFF-2026-10-14b.md (r2, LOOP-STATUS DONE) under the maintainer's delegation:
// the r3 round was announced before this preregistration; amendment 1 (recorded in the
// preregistration) moved Pass C from the mid tier to the expensive tier after the registered
// v1 pilot was killed 166/166 by the provider's content filter. --run and --pilot refuse unless
// the preregistration is committed, unmodified on disk and --check-identical: nothing runs
// before the registration exists (the r2 brief's P8 discipline). Writes only under
// swarm/curriculum/ and swarm/runs/A/ (P7). The router is imported only after the process has
// changed directory into swarm/runs/A/router/, because router.mjs writes its ledger to
// <cwd>/swarm/ledger.json and the repo's swarm/ledger.json is tracked (r2 brief correction C2).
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
const C_DIR = join(RUNS_A, "C");
const C_PILOT = join(C_DIR, "pilot");
const PREREG = join(CUR, "preregistration-passc-r3.json");
const REPORT_MD = join(C_DIR, "RUN-REPORT-r3.md");
const ROUTER_CWD = join(RUNS_A, "router");

export const REGISTERED_TIER = "expensive"; // router.mjs TIER_EXPENSIVE (amendment 1; see prereg)
export const REGISTERED_MODEL = "openai/gpt-6-astra"; // router.mjs expensive-tier default
export const CAP_USD = 25; // amendment 2: pilot actuals ($0.231/call avg) project the round at ~$19.2; headroom over the v1 $20 cap
export const PILOT_N = 2;
// Identifier-shaped strings that would make Pass B applicable; the registered expectation is zero.
const ID_PATTERNS = [
  [/\bPMID:?\s*\d+/i, "pmid"],
  [/\bdoi:\S+/i, "doi"],
  [/10\.\d{4,9}\//, "doi-slash"],
  [/\bNCT\d{8}\b/, "nct"],
  [/\bCHEMBL\d+\b/, "chembl"],
  [/\bCID\s?\d{4,}\b/, "pubchem"],
  [/\b[OPQ][0-9][A-Z0-9]{5}\b/, "uniprot-ish"],
  [/\bPMID\b|\bet al\.|\(\d{4}\)/i, "citation-like"],
];

class Refuse extends Error {}
const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
const lf = (buf) => Buffer.from(buf.toString("latin1").replace(/\r\n/g, "\n"), "latin1");
const sha256 = (data) => createHash("sha256").update(data).digest("hex");
const serialize = (obj) => JSON.stringify(obj, null, 2) + "\n";
const round6 = (x) => Math.round(x * 1e6) / 1e6;
const git = (...args) => execFileSync("git", ["-C", ROOT, ...args], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
const recordName = (id) => id.replace("#", "--") + ".json";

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

function readRecords(dir) {
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter((n) => n.endsWith(".json")).sort(cmp).map((n) => JSON.parse(readFileSync(join(dir, n), "utf8")));
}

function aRecords() {
  // Dedupe by id with the MAIN generation winning: r1's pilot seeds were the sheet's first 3,
  // which the r1 round also ran, so runs/A/pilot/records duplicates 3 ids of runs/A/records
  // with independently generated mechanisms. The main generation is the record of record
  // (amendment 3); a pilot copy must never overwrite a main record's pairing.
  const main = readRecords(join(RUNS_A, "records"));
  const pilot = readRecords(join(RUNS_A, "pilot", "records"));
  const seen = new Set();
  const out = [];
  for (const r of [...main, ...pilot]) {
    if (seen.has(r.id)) continue;
    seen.add(r.id);
    out.push(r);
  }
  return out;
}

// Router import must happen only while cwd is ROUTER_CWD (its ledger follows the cwd).
async function withRouter(fn) {
  mkdirSync(join(ROUTER_CWD, "swarm"), { recursive: true });
  const prev = process.cwd();
  process.chdir(ROUTER_CWD);
  try { return await fn(); } finally { process.chdir(prev); }
}

// ---- preregistration -------------------------------------------------------------------------

async function buildPrereg() {
  const recs = aRecords();
  const mechCount = recs.reduce((n, r) => n + (r.response?.mechanisms?.length ?? 0), 0);
  const scan = { records_scanned: recs.length, hits: {} };
  for (const r of recs) {
    const text = JSON.stringify(r.response ?? {});
    for (const [re, name] of ID_PATTERNS) {
      const m = text.match(new RegExp(re.source, re.flags.includes("g") ? re.flags : re.flags + "g"));
      if (m) scan.hits[name] = (scan.hits[name] ?? 0) + m.length;
    }
  }
  const { TIERS } = await withRouter(async () => import("../router.mjs"));
  const tierCfg = TIERS[REGISTERED_TIER];
  if (tierCfg.model !== REGISTERED_MODEL) throw new Refuse(`router resolves the ${REGISTERED_TIER} tier to ${tierCfg.model}`);
  const mid = tierCfg;
  const tok = { in_central: 4200, out_central: 1400, in_worst: 5200, out_worst: 2600, attempts_worst: 2 };
  const perCall = (i, o) => round6((i / 1e6) * mid.costPerMInput + (o / 1e6) * mid.costPerMOutput);
  const n = recs.length;
  return serialize({
    tool: "swarm/tools/run-c-r3.mjs v1",
    what_this_is: "Preregistration for r3: Pass C (Falsify) on the r1 Pass-A records. Registered before any model call; re-registered on the expensive tier by amendment 1 (registered.amendments). Continues swarm/HANDOFF-2026-10-14b.md under the maintainer's 2026-10-14 delegation; the round was announced before this file was written.",
    round: "r3",
    inputs: { round_records: n - readRecords(join(RUNS_A, "pilot", "records")).length, pilot_records: readRecords(join(RUNS_A, "pilot", "records")).length, total: n, mechanisms_total: mechCount, source_brief: "swarm/HANDOFF-2026-10-14b.md", parent_round: "r1" },
    registered: {
      tier: REGISTERED_TIER, model_expected: REGISTERED_MODEL, temperature: 0.3, request_seed: 20261015,
      max_tokens: mid.maxTokens, usage_include: true, concurrency_default: 5,
      retry_rule: "one retry, only on transport error, empty content or unparseable JSON; never on a compliance shortfall",
      guard: `TIER_${REGISTERED_TIER.toUpperCase()} must be unset in the environment (the registered model is the router default)`,
      amendments: [
        "v2 (registered amendment 1): the v1 registration put Pass C on the mid tier (anthropic/claude-opus-5.5). Its pilot returned finish_reason content_filter on 166/166 calls (2 attempts x 83 records; empty content, no usage reported; served 'Claude Platform on AWS') - the same provider-side rejection that flagged the Opus 5.5 continuation session and that September's RUN-REPORT recorded as fable-5-1 anomaly 2. The registered pilot rule (stop, no silent fallback) was followed. This amendment re-registers Pass C on the expensive tier (openai/gpt-6-astra), which completed 1,223/1,223 Pass C calls on this corpus in September (RUN-REPORT-2026-09-18.md) with zero filter hits; cap unchanged at $20, with the runner's cap guard truncating the round before the cap rather than crossing it.",
        "v3 (registered amendment 2): the amended pilot on openai/gpt-6-astra returned 2/2 OK with billed per-call costs of $0.209 and $0.252 (average $0.231) - roughly twice the v1 central estimate. The full 83-record round projects to about $19.2, which the $20 cap would truncate near its end. The cap moves to $25 for headroom; the round's spend was re-announced at this actual before it ran.",
        "v4 (registered amendment 3): r1's pilot seeds were the sheet's first three, which the r1 round also ran, so runs/A/pilot/records duplicates three ids of runs/A/records with independently generated mechanisms. The un-deduped input list ran those three twice (83 calls; the later, pilot-generation verdicts overwrote the main-generation ones under the same filename). Correction: aRecords() now dedupes by id with the main generation winning; the three mismatched C records were deleted and their ids re-queued, and this round re-attacks them against the main generation (~$0.75). The duplicated first-pass calls (~$0.60) remain in the billed total as recorded spend. Effective inputs: 80 unique A records.",
      ],
    },
    pass_b: {
      decision: "structurally inapplicable: skipped",
      basis: "The A records were generated under a prompt that asked for no citations, and v1's scan found zero citation-like strings. The scan below re-verifies over every response; a nonzero count would change this decision.",
      evidence: scan,
    },
    prompt_rules: [
      "the Skeptic contract (agents/roles/skeptic.md) is the system prompt, as in swarm/passes/falsify.mjs",
      "the seed's experiment_needed is included verbatim as the open question; the origin claim the challenge attacked is NOT included (the seeds-v1 schema carries no claim or argument field)",
      "the origin slug/verdict/severity are labelled context only, never a thesis to defend (P6)",
      "per-mechanism verdicts cover every mechanism id, each with a one-line reason",
      "challenge edges use the pathway Pass C schema: attack_surface, claim_targeted, polarity, argument, evidence_id, severity, experiment_needed; polarity has no SUPPORTS",
      "INSUFFICIENT, not CONTRADICTS, when the only complaint is absent evidence",
      "no score, confidence, probability or weight key anywhere in the response",
    ],
    cost: {
      table: { per_m_input: mid.costPerMInput, per_m_output: mid.costPerMOutput, max_tokens: mid.maxTokens },
      tokens: tok,
      per_call_usd: { central: perCall(tok.in_central, tok.out_central), worst: perCall(tok.in_worst, tok.out_worst) },
      total_usd: { central: round6(perCall(tok.in_central, tok.out_central) * n), worst: round6(perCall(tok.in_worst, tok.out_worst) * n * tok.attempts_worst) },
      cap_usd: CAP_USD,
      cap_note: "the unbounded worst-case estimate exceeds the cap by design margin; the runner's per-launch bound stops the round before the cap rather than crossing it, and a truncation is reported, not hidden",
    },
    pilot: { n: PILOT_N, rule: `the first ${PILOT_N} A records in r1 file order; both must return status OK with a verdict for every mechanism; otherwise stop and report - no silent model fallback on the expensive tier` },
    success_criteria: {
      a: "every record: status OK, and response.mechanism_verdicts covers exactly the record's mechanism ids, each verdict in SURVIVES|WEAKENED|FALSIFIED|INSUFFICIENT with a non-empty reason",
      b: "every challenge carries exactly the seven schema keys with polarity in CONTRADICTS|NULL_RESULT|MIXED|INSUFFICIENT and severity in critical|major|minor; no SUPPORTS anywhere",
      c: "every record's overall verdict is in the same enum",
      d: "billed spend for the round, pilot included, is at most the cap",
    },
    no_self_grading: "the C model (anthropic/claude-opus-5.5) differs from the A model (z-ai/glm-5.3-flash); this round's reviewer is the GLM 5.3 Flash continuation session and reviews compliance only - findings recorded, nothing rewritten (P3/P8)",
    review_plan: "mechanical criteria over every record via --report; full read of a seeded 10-record sample (mulberry32 seed 20261016 over the round records, not the pilot) merged from review-notes-r3.json",
    movement_note: "r3 verdicts are first-class on the A mechanisms and live under swarm/runs/A/C/; origin-claim movement events fill only when a later round re-runs Pass C on the origin pathways (movement.mjs --since lists that trigger)",
  });
}

async function verifyRegistration() {
  const out = git("log", "-1", "--format=%H", "--", rel(PREREG));
  if (!out) throw new Refuse("the r3 preregistration has never been committed");
  const blob = execFileSync("git", ["-C", ROOT, "show", `${out.trim()}:${rel(PREREG)}`], { encoding: "buffer", maxBuffer: 1 << 24 });
  const disk = readFileSync(PREREG);
  if (sha256(lf(blob)) !== sha256(lf(disk))) throw new Refuse("the r3 preregistration on disk differs from its committed form");
  return { commit: out.trim().slice(0, 7), prereg: JSON.parse(disk.toString("utf8")) };
}

// ---- run -------------------------------------------------------------------------------------

async function runRound({ pilot, concurrency }) {
  const reg = await verifyRegistration();
  const tier = reg.prereg.registered.tier;
  const expected = reg.prereg.registered.model_expected;
  const envGuard = `TIER_${tier.toUpperCase()}`;
  if (process.env[envGuard]) throw new Refuse(`${envGuard} is set (${process.env[envGuard]}); the registered model is the router default`);
  // chdir before the router loads and stay there for the whole round: chat() writes the
  // router's ledger relative to the cwd, and the repo's swarm/ledger.json is tracked (C2).
  mkdirSync(join(ROUTER_CWD, "swarm"), { recursive: true });
  process.chdir(ROUTER_CWD);
  const fa = await import("../passes/falsify-a.mjs");
  const { TIERS } = await import("../router.mjs");
  const cfg = TIERS[tier];
  const model = cfg.model;
  if (model !== expected) throw new Refuse(`router resolves the ${tier} tier to ${model}`);

  const items = pilot ? aRecords().slice(0, PILOT_N) : aRecords();
  const base = pilot ? C_PILOT : C_DIR;
  const recDir = join(base, "records");
  mkdirSync(recDir, { recursive: true });
  const cpPath = join(base, "checkpoint.json");
  const state = existsSync(cpPath) ? JSON.parse(readFileSync(cpPath, "utf8"))
    : { round: pilot ? "r3-pilot" : "r3", registration_commit: reg.commit, model, done: [], failed: [], billed_usd: 0, unbilled_calls: 0, unbilled_router_estimate_usd: 0, calls: 0, max_call_usd: 0, cap_stopped: false };
  if (state.model !== model) throw new Refuse(`checkpoint model ${state.model} differs from ${model}`);
  const otherCp = pilot ? join(C_DIR, "checkpoint.json") : join(C_PILOT, "checkpoint.json");
  const otherSpend = existsSync(otherCp) ? (() => { const o = JSON.parse(readFileSync(otherCp, "utf8")); return o.billed_usd + 6 * o.unbilled_router_estimate_usd; })() : 0;
  const saveState = () => writeFileSync(cpPath, serialize(state), "utf8");

  const pin = cfg.costPerMInput / 1e6, pout = cfg.costPerMOutput / 1e6;
  const tableWorst = 5000 * pin + TIERS.mid.maxTokens * pout;
  const bound = () => Math.max(tableWorst, 2 * state.max_call_usd);
  const spent = () => otherSpend + state.billed_usd + 6 * state.unbilled_router_estimate_usd;
  let inflight = 0, stop = false;
  const mayLaunch = () => {
    if (stop) return false;
    if (spent() + (inflight + 1) * bound() > reg.prereg.cost.cap_usd) { stop = true; state.cap_stopped = true; return false; }
    return true;
  };

  const todo = items.filter((r) => !state.done.includes(r.id) && !state.failed.includes(r.id));
  console.log(`${pilot ? "PILOT" : "ROUND"}: ${todo.length} of ${items.length} A records to attack on ${model}; spent so far $${spent().toFixed(4)}; cap $${reg.prereg.cost.cap_usd}`);

  async function one(r) {
    const attempts = [];
    let last = null;
    for (let a = 1; a <= 2; a++) {
      if (!mayLaunch()) break;
      inflight++;
      let res = null, error = null;
      try { res = await fa.attackRecord(r); } catch (e) { error = String(e?.message ?? e).slice(0, 400); }
      inflight--;
      state.calls++;
      const billed = typeof res?.usage?.cost === "number" ? res.usage.cost : null;
      if (billed !== null) { state.billed_usd += billed; state.max_call_usd = Math.max(state.max_call_usd, billed); }
      else if (res) { state.unbilled_calls++; state.unbilled_router_estimate_usd += res.router_cost_estimate_usd ?? 0; }
      const parsed = res?.parsed;
      const mechs = r.response?.mechanisms ?? [];
      const covers = parsed !== null && typeof parsed === "object" && !Array.isArray(parsed)
        && Array.isArray(parsed.mechanism_verdicts)
        && parsed.mechanism_verdicts.length === mechs.length
        && mechs.every((m) => parsed.mechanism_verdicts.some((v) => v.id === m.id && fa.VERDICTS.includes(v.verdict)));
      const usable = res !== null && res.content.trim() !== "" && parsed !== null && typeof parsed === "object" && !Array.isArray(parsed) && covers;
      attempts.push({
        attempt: a, error, finish_reason: res?.finish_reason ?? null, served_model: res?.served_model ?? null, served_provider: res?.served_provider ?? null,
        prompt_tokens: res?.usage?.prompt_tokens ?? null, completion_tokens: res?.usage?.completion_tokens ?? null,
        reasoning_tokens: res?.usage?.completion_tokens_details?.reasoning_tokens ?? null,
        billed_usd: billed, router_estimate_usd: res?.router_cost_estimate_usd ?? null,
        content_chars: res ? res.content.length : null, usable,
      });
      last = res;
      if (usable) break;
    }
    if (attempts.length === 0) return;
    const ok = attempts.at(-1).usable;
    const record = {
      id: r.id, pass: "C", round: pilot ? "r3-pilot" : "r3",
      registration: rel(PREREG), registration_commit: reg.commit,
      target: { outcome: r.response?.outcome ?? null, mechanism_count: (r.response?.mechanisms ?? []).length, mechanism_ids: (r.response?.mechanisms ?? []).map((m) => m.id) },
      epistemic: "SPECULATIVE",
      model, status: ok ? "OK" : "FAILED",
      attempts,
      billed_usd: round6(attempts.reduce((n, x) => n + (x.billed_usd ?? 0), 0)),
      response: ok ? last.parsed : null,
      raw: last ? last.content : null,
      timestamp: new Date().toISOString(),
    };
    writeFileSync(join(recDir, recordName(r.id)), serialize(record), "utf8");
    (ok ? state.done : state.failed).push(r.id);
    saveState();
    console.log(`  ${ok ? "OK    " : "FAILED"} ${r.id}  attempts ${attempts.length}  $${record.billed_usd.toFixed(5)}  spent $${spent().toFixed(4)}`);
  }

  const queue = [...todo];
  const worker = async () => { while (queue.length && !stop) await one(queue.shift()); };
  await Promise.all(Array.from({ length: Math.min(concurrency, queue.length || 1) }, worker));
  state.done.sort(cmp); state.failed.sort(cmp);
  saveState();
  const remaining = items.filter((r) => !state.done.includes(r.id) && !state.failed.includes(r.id)).length;
  console.log(`${pilot ? "PILOT" : "ROUND"} END: done ${state.done.length}, failed ${state.failed.length}, remaining ${remaining}, calls ${state.calls}, billed $${state.billed_usd.toFixed(5)}, unbilled calls ${state.unbilled_calls}${state.cap_stopped ? ", CAP STOP" : ""}`);
  if (pilot) {
    const recs = items.slice(0, PILOT_N).map((r) => join(recDir, recordName(r.id))).filter(existsSync).map((p) => JSON.parse(readFileSync(p, "utf8")));
    const bad = recs.filter((r) => r.status === "FAILED").length;
    console.log(`PILOT RULE: ${bad} of ${PILOT_N} failed -> ${bad > 0 ? "STOP and report (no silent fallback on the expensive tier)" : "round proceeds on " + model}`);
    return bad > 0 ? 3 : 0;
  }
  return state.cap_stopped ? 4 : 0;
}

// ---- prompt dry-run --------------------------------------------------------------------------

async function dryRun() {
  const fa = await withRouter(async () => import("../passes/falsify-a.mjs"));
  const recs = aRecords();
  const r = recs[0];
  const m = fa.buildMessages(r);
  const all = m.map((x) => x.content.replace(fa.SKEPTIC_CONTRACT, "")).join("\n"); // the contract quotes "find evidence"
  const seedKeys = Object.keys(r.seed ?? {}).sort();
  const checks = {
    record: r.id,
    system_chars: m[0].content.length,
    user_chars: m[1].content.length,
    contract_included: m[0].content.startsWith(fa.SKEPTIC_CONTRACT),
    question_verbatim: m[1].content.includes(r.seed.experiment_needed),
    seed_keys: seedKeys,
    seed_has_no_origin_claim: !seedKeys.some((k) => ["argument", "claim_targeted", "attack_surface"].includes(k)),
    mechanisms_count: (r.response?.mechanisms ?? []).length,
    no_supports_in_schema: !/polarity": "[^"]*SUPPORTS/.test(all),
    no_api_key_in_prompt: !/sk-or-|Bearer/.test(all),
  };
  console.log(JSON.stringify(checks, null, 2));
  return Object.entries(checks).every(([k, v]) => typeof v !== "boolean" || v) ? 0 : 1;
}

// ---- report ----------------------------------------------------------------------------------

function buildReport() {
  const prereg = JSON.parse(readFileSync(PREREG, "utf8"));
  const main = readRecords(join(C_DIR, "records"));
  const pilot = readRecords(join(C_PILOT, "records"));
  const cp = existsSync(join(C_DIR, "checkpoint.json")) ? JSON.parse(readFileSync(join(C_DIR, "checkpoint.json"), "utf8")) : null;
  const pcp = existsSync(join(C_PILOT, "checkpoint.json")) ? JSON.parse(readFileSync(join(C_PILOT, "checkpoint.json"), "utf8")) : null;
  const sum = (xs) => xs.reduce((a, b) => a + b, 0);
  const tok = (recs, k) => sum(recs.flatMap((r) => r.attempts.map((a) => a[k] ?? 0)));
  const billed = (recs) => sum(recs.map((r) => r.billed_usd));
  const usd = (x) => "$" + x.toFixed(4);
  const total = billed(main) + billed(pilot);
  // Spend of record is the checkpoints' billed total: it includes calls whose records were
  // later replaced (the amendment-3 duplicates) and multi-attempt records in full.
  const cpSpend = (cp?.billed_usd ?? 0) + (pcp?.billed_usd ?? 0);
  const VERD = ["SURVIVES", "WEAKENED", "FALSIFIED", "INSUFFICIENT"];
  const verdicts = (recs) => { const o = {}; for (const r of recs) for (const v of r.response?.mechanism_verdicts ?? []) o[v.verdict] = (o[v.verdict] ?? 0) + 1; return o; };
  const crit = { a: true, b: true, c: true, d: cpSpend <= prereg.cost.cap_usd };
  const aFail = [], bFail = [], cFail = [];
  for (const r of [...pilot, ...main]) {
    if (r.status !== "OK") { aFail.push(r.id); bFail.push(r.id); cFail.push(r.id); continue; }
    const ids = (r.target?.mechanism_ids ?? []);
    const mv = r.response?.mechanism_verdicts ?? [];
    const covers = mv.length === ids.length && ids.every((id) => mv.some((v) => v.id === id && VERD.includes(v.verdict) && (v.reason ?? "").trim() !== ""));
    if (!covers) aFail.push(r.id);
    for (const ch of r.response?.challenges ?? []) {
      const keys = Object.keys(ch).sort();
      if (keys.join("|") !== prereg_prompt_keys || !prereg_polarities.includes(ch.polarity) || !["critical", "major", "minor"].includes(ch.severity)) { bFail.push(r.id); break; }
    }
    if (!VERD.includes(r.response?.verdict)) cFail.push(r.id);
  }
  crit.a = aFail.length === 0; crit.b = bFail.length === 0; crit.c = cFail.length === 0;
  const L = ["# r3: Pass C on the r1 Pass-A records: run report (swarm curriculum r3)", ""];
  L.push("Generated by `node swarm/tools/run-c-r3.mjs --report` from the records under `swarm/runs/A/C/`; do not edit by hand.");
  L.push("Registration: `swarm/curriculum/preregistration-passc-r3.json` (committed " + (main[0]?.registration_commit ?? pilot[0]?.registration_commit ?? "?") + ").", "");
  L.push("## Counts", "", "| | Pilot | Round |", "|---|---|---|");
  L.push(`| A records attacked | ${pilot.length} | ${main.length} |`);
  L.push(`| OK (parseable, every mechanism verdicted) | ${pilot.filter((r) => r.status === "OK").length} | ${main.filter((r) => r.status === "OK").length} |`);
  L.push(`| FAILED after one retry | ${pilot.filter((r) => r.status === "FAILED").length} | ${main.filter((r) => r.status === "FAILED").length} |`);
  L.push(`| calls | ${sum(pilot.map((r) => r.attempts.length))} | ${sum(main.map((r) => r.attempts.length))} |`);
  L.push(`| model (requested) | ${pilot[0]?.model ?? "-"} | ${main[0]?.model ?? "-"} |`);
  const served = (recs) => [...new Set(recs.flatMap((r) => r.attempts.map((a) => a.served_model).filter(Boolean)))].sort(cmp).join(", ") || "-";
  L.push(`| model (served) | ${served(pilot)} | ${served(main)} |`);
  L.push(`| prompt tokens | ${tok(pilot, "prompt_tokens")} | ${tok(main, "prompt_tokens")} |`);
  L.push(`| completion tokens | ${tok(pilot, "completion_tokens")} | ${tok(main, "completion_tokens")} |`, "");
  L.push("## Mechanism verdicts", "", "| verdict | count |", "|---|---|");
  const vt = verdicts([...pilot, ...main]);
  for (const v of VERD) L.push(`| ${v} | ${vt[v] ?? 0} |`);
  L.push(`| records with no verdicts | ${[...pilot, ...main].filter((r) => r.status !== "OK").length} |`, "");
  L.push("## Challenges", "", "| polarity | count |", "|---|---|");
  const pol = {};
  for (const r of [...pilot, ...main]) for (const ch of r.response?.challenges ?? []) pol[ch.polarity] = (pol[ch.polarity] ?? 0) + 1;
  for (const p of ["CONTRADICTS", "NULL_RESULT", "MIXED", "INSUFFICIENT"]) L.push(`| ${p} | ${pol[p] ?? 0} |`, "");
  L.push("## Cost", "", "| | USD |", "|---|---|");
  L.push(`| billed, pilot (OpenRouter usage.cost) | ${usd(billed(pilot))} |`);
  L.push(`| billed, round | ${usd(billed(main))} |`);
  L.push(`| billed, total (records) | ${usd(total)} |`);
  L.push(`| billed, total (checkpoints: includes replaced-call spend) | ${usd(cpSpend)} |`);
  L.push(`| preregistered estimate, central / worst | ${usd(prereg.cost.total_usd.central)} / ${usd(prereg.cost.total_usd.worst)} |`);
  L.push(`| cap | ${usd(prereg.cost.cap_usd)} |`);
  L.push(`| cap stop | ${cp?.cap_stopped || pcp?.cap_stopped ? "yes" : "no"} |`, "");
  L.push("## Registered criteria", "", "| | rule | result |", "|---|---|---|");
  L.push(`| a | ${prereg.success_criteria.a.slice(0, 60)}... | ${crit.a ? "PASS" : "FAIL: " + aFail.join(", ")} |`);
  L.push(`| b | challenge schema, no SUPPORTS | ${crit.b ? "PASS" : "FAIL: " + [...new Set(bFail)].join(", ")} |`);
  L.push(`| c | ${prereg.success_criteria.c} | ${crit.c ? "PASS" : "FAIL: " + cFail.join(", ")} |`);
  L.push(`| d | spend <= cap | ${crit.d ? "PASS" : "FAIL"} (${usd(cpSpend)} / ${usd(prereg.cost.cap_usd)}, checkpoint spend) |`, "");
  L.push("## Per record", "", "| record | status | mechanisms | challenges | billed |", "|---|---|---|---|---|");
  for (const r of [...pilot, ...main]) {
    L.push(`| \`${r.id}\`${r.round === "r3-pilot" ? " (pilot)" : ""} | ${r.status} | ${(r.response?.mechanism_verdicts ?? []).map((v) => v.id + ":" + v.verdict).join(", ") || "-"} | ${(r.response?.challenges ?? []).length} | ${usd(r.billed_usd)} |`);
  }
  return L.join("\n") + "\n";
}
const prereg_prompt_keys = "argument|attack_surface|claim_targeted|evidence_id|experiment_needed|polarity|severity"; // sorted key order, as compared
const prereg_polarities = ["CONTRADICTS", "NULL_RESULT", "MIXED", "INSUFFICIENT"];

// ---- review ----------------------------------------------------------------------------------

const REVIEW_JSON = join(C_DIR, "review-r3.json");
const REVIEW_NOTES = join(C_DIR, "review-notes-r3.json");
const FULL_READ = { prng: "mulberry32", seed: 20261016, n: 10, from: "round records (not the pilot), in file order, one shuffle" };

function buildReview() {
  const report = buildReport();
  const prereg = JSON.parse(readFileSync(PREREG, "utf8"));
  const main = readRecords(join(C_DIR, "records"));
  const pilot = readRecords(join(C_PILOT, "records"));
  const rows = [...pilot, ...main].map((r) => {
    const mv = r.response?.mechanism_verdicts ?? [];
    return {
      id: r.id, round: r.round, status: r.status, verdict: r.response?.verdict ?? null,
      mechanism_verdicts_ok: r.status === "OK" && mv.length === (r.target?.mechanism_ids ?? []).length,
      challenges: (r.response?.challenges ?? []).length,
      has_summary: typeof r.response?.summary === "string" && r.response.summary.trim() !== "",
      billed_usd: r.billed_usd,
    };
  });
  const rand = mulberry32(FULL_READ.seed);
  const ids = main.map((r) => r.id);
  for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(rand() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
  const sample = ids.slice(0, FULL_READ.n).sort(cmp);
  const notes = existsSync(REVIEW_NOTES) ? JSON.parse(readFileSync(REVIEW_NOTES, "utf8")) : null;
  const critLine = (label) => report.split("\n").find((l) => l.startsWith(`| ${label} `)) ?? "";
  return serialize({
    review: "swarm curriculum r3, Pass C on r1 Pass-A records: delegated compliance review",
    what_this_is: "Pass/fail compliance facts against the registered r3 criteria, plus a full read of a seeded sample. Not a score, rank or verdict on substance; nothing deleted or rewritten. Origin-claim movement is a later round's job.",
    registration: rel(PREREG),
    records: { pilot: pilot.length, round: main.length, total: rows.length },
    criteria_from_report: { a: critLine("a"), b: critLine("b"), c: critLine("c"), d: critLine("d") },
    shape: {
      overall_verdicts: rows.reduce((o, x) => ((o[x.verdict ?? "none"] = (o[x.verdict ?? "none"] ?? 0) + 1), o), {}),
      records_with_summary: rows.filter((x) => x.has_summary).length,
      total_challenges: sum2(rows.map((x) => x.challenges)),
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
const sum2 = (xs) => xs.reduce((a, b) => a + b, 0);

// ---- CLI -------------------------------------------------------------------------------------

function compareOrWrite(pairs, check) {
  for (const [p, content] of pairs) {
    if (!check) { mkdirSync(dirname(p), { recursive: true }); writeFileSync(p, content, "utf8"); console.log(`wrote ${rel(p)}`); continue; }
    if (!existsSync(p)) { console.log(`missing ${rel(p)}`); return 1; }
    if (sha256(lf(readFileSync(p))) !== sha256(lf(Buffer.from(content, "utf8")))) { console.log(`different ${rel(p)}`); return 1; }
    console.log(`identical  ${rel(p)}`);
  }
  return 0;
}

async function main(argv) {
  const has = (f) => argv.includes(f);
  const known = ["--prereg", "--dry-run", "--pilot", "--run", "--report", "--review", "--check", "--concurrency"];
  for (const a of argv) if (a.startsWith("--") && !known.includes(a)) throw new Refuse(`unknown flag ${a}`);
  const concurrency = Math.max(1, Number(argv[argv.indexOf("--concurrency") + 1] ?? 5) || 5);
  const check = has("--check");
  if (has("--prereg")) return compareOrWrite([[PREREG, await buildPrereg()]], check);
  if (has("--dry-run")) return dryRun();
  if (has("--pilot")) return runRound({ pilot: true, concurrency });
  if (has("--run")) return runRound({ pilot: false, concurrency });
  if (has("--report")) return compareOrWrite([[REPORT_MD, buildReport()]], check);
  if (has("--review")) return compareOrWrite([[REVIEW_JSON, buildReview()]], check);
  throw new Refuse("one of --prereg, --dry-run, --pilot, --run, --report, --review is required");
}

main(process.argv.slice(2)).then(
  (rc) => process.exit(rc ?? 0),
  (e) => { console.error(String(e?.message ?? e)); process.exit(2); }
);
