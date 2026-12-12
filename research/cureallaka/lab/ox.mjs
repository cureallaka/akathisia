// ox.mjs -- the only place that talks to OpenRouter.
//
// Ported from the another project pipeline (tools/pipeline/ox.mjs), which learned the two
// facts below the expensive way. Everything else in this arm goes through here so
// the request budget is counted in exactly one place.

import fs from "node:fs";
import path from "node:path";

// ============================ MODEL GATE (2026-09-23) ============================
// stealth/ox-alpha is gone: OpenRouter no longer lists it (GET /api/v1/models,
// 458 models, 2026-09-23 -- docs/HANDOFF-2026-09-23.md §3.4 #3). The arm cannot
// run as configured, and a silent fallback to some other model would break the
// run records' model attribution (agents/runs/ exists precisely so a bad run is
// traceable to the model that made it). So there is NO default: the model must
// be chosen explicitly, per run, via LAB_MODEL.
//
//   LAB_MODEL=vendor/model node lab/worker.mjs ...
//
// Unset, worker.mjs prints why and exits non-zero BEFORE any network call. A
// chosen model is (as of 2026-09-23) a PAID model -- nothing has been run since
// the fold-in, and zero paid calls happen without the maintainer's ticked box.
export const MODEL = process.env.LAB_MODEL || "";
if (!MODEL) {
  // Export-time guard: any module that imports MODEL without LAB_MODEL set gets
  // an empty string and must refuse to run (worker.mjs checks and exits).
  console.error("ox.mjs: LAB_MODEL is not set. The Ox arm's free model was retired from "
    + "OpenRouter (no longer listed, verified 2026-09-23); this harness has no "
    + "default model and must never silently substitute one. Re-run with "
    + "LAB_MODEL=<vendor/model> -- which as of 2026-09-23 means a PAID model, an "
    + "owner decision. No network call has been made.");
}
const URL = "https://openrouter.ai/api/v1/chat/completions";

// ============================ WHY max_tokens IS LARGE ============================
// Ox Alpha is a reasoning model and returns its thinking in a SEPARATE `reasoning`
// field on the message. Measured on the another project pipeline 2026-08-25: a request with
// max_tokens = 24 came back 200 OK, finish_reason present, completion_tokens = 24 --
// and `content: null`, because the reasoning consumed the whole budget before any
// content was emitted.
//
// So a small cap does not truncate the answer, it DELETES it, with no error. Never
// lower this to "save tokens": tokens are free on this model, requests are what is
// scarce, and a null-content response costs a request and returns nothing.
//
// Re-verified on this arm 2026-08-26: a tool-calling probe at max_tokens 2048
// returned content:null with a valid tool_call, which is the same shape. Callers
// must handle content === null on every turn, not treat it as an error.
const DEFAULT_MAX_TOKENS = 8192;

// ============================ WHAT THE NUMBERS SAID ============================
// Kept as the measurement, not as a live constraint -- see LIMITERS ARE OFF below.
// Tokens are free. OpenRouter DOCUMENTS a request ceiling, and it is invisible: /auth/key reports
// `limit_remaining: null`, so nothing tells you how close you are until a 429 arrives
// mid-run and the arm looks broken rather than throttled.
//
// Documented 2026-08-26: when `is_free_tier` is false the ceiling is
// 1000 requests/day and 20/minute. (While is_free_tier is true it is 50/day, and a
// lapsed balance silently drops it back -- check that flag before raising anything
// here.) Those are the DOCUMENTED numbers; see below for why they are not enforced.
//
// One design consequence survives the caps coming off, because it was never really
// about the quota: the arbitrage on this model is the 1M context window, not
// concurrency. Few enormous requests beat many small ones on latency, on coherence,
// and on the amount of evidence a single reasoning pass can hold at once. Twenty
// chatty subagents would still be the wrong shape at zero cost.
// ============================ LIMITERS ARE OFF ============================
// The community reports that the documented per-day request ceiling does not apply
// to stealth/ox-alpha, and the operator has instructed that the caps come off. Both
// are now effectively unlimited by default. (The same call was made, for the same
// reasons, in the another project pipeline -- see another project/tools/pipeline/ox.mjs.)
//
// THE LEDGER STILL COUNTS, and that is deliberate. It is not a limiter:
//
//   - /auth/key reports `limit_remaining: null`, so the count exists NOWHERE else.
//     Without this file there is no record of what an unattended overnight run
//     actually spent, and "cost per surviving edge" (ORCHESTRATION.md §5) becomes
//     unanswerable -- along with the §3 claim that Ground is the cheap pass, which
//     is checkable only because byRole is recorded.
//   - If the ceiling turns out to be real after all, the ledger is the only thing
//     that will say so before a 429 does.
//
// Set OX_DAILY_CAP / OX_RPM_CAP to real numbers to put the guard back.
//
// The 429/5xx retry with backoff further down is NOT a limiter either -- it is error
// handling. If a ceiling does exist, removing that would turn a brief pause into a
// dead run.
const LEDGER = path.join(process.cwd(), ".lab", "usage.json");
const DAILY_CAP = Number(process.env.OX_DAILY_CAP ?? Number.MAX_SAFE_INTEGER);
const RPM_CAP = Number(process.env.OX_RPM_CAP ?? Number.MAX_SAFE_INTEGER);

const today = () => new Date().toISOString().slice(0, 10);

function readLedger() {
  try {
    const l = JSON.parse(fs.readFileSync(LEDGER, "utf8"));
    if (l.day === today()) return l;
  } catch { /* absent, or from a previous day */ }
  return { day: today(), count: 0, recent: [], byRole: {} };
}

function writeLedger(l) {
  fs.mkdirSync(path.dirname(LEDGER), { recursive: true });
  fs.writeFileSync(LEDGER, JSON.stringify(l, null, 2) + "\n");
}

export function usage() {
  const l = readLedger();
  // Report an uncapped budget as such. Printing `remaining: 9007199254740967` in every
  // run header is noise that reads like a bug.
  const capped = DAILY_CAP < Number.MAX_SAFE_INTEGER;
  return {
    day: l.day, used: l.count,
    cap: capped ? DAILY_CAP : "unlimited",
    remaining: capped ? Math.max(0, DAILY_CAP - l.count) : "unlimited",
    byRole: l.byRole ?? {},
  };
}

// Reserve BEFORE the call, not after. A crash mid-request still consumed provider
// quota, so the pessimistic order is the correct one.
function reserve(role) {
  const l = readLedger();
  if (l.count >= DAILY_CAP) {
    throw new Error(
      "OX BUDGET EXHAUSTED: " + l.count + "/" + DAILY_CAP + " requests used on " + l.day + ".\n" +
      "  This cap is OFF by default; something set OX_DAILY_CAP. Raise or unset it."
    );
  }
  const now = Date.now();
  l.recent = (l.recent ?? []).filter((t) => now - t < 60000);
  const waitMs = l.recent.length >= RPM_CAP ? 60000 - (now - l.recent[0]) + 250 : 0;
  l.recent.push(now);
  l.count += 1;
  // Per-role counts, because ORCHESTRATION.md §5 asks for "cost per surviving edge"
  // and that question cannot be answered from a single total. It also makes the
  // §3 model-tier claim checkable: if Ground is outspending Falsify, the passes
  // are the wrong way round and the arm is paying most for its cheapest work.
  l.byRole = l.byRole ?? {};
  l.byRole[role ?? "unknown"] = (l.byRole[role ?? "unknown"] ?? 0) + 1;
  writeLedger(l);
  return waitMs;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

/**
 * One chat completion. Retries 429/5xx with backoff, honouring Retry-After.
 * Returns the raw `message` object -- callers MUST handle `content === null`.
 */
export async function chat(opts = {}) {
  const { messages, tools, toolChoice, maxTokens, temperature, signal, role } = opts;
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) throw new Error("OPENROUTER_API_KEY is not set in this shell.");

  const body = {
    model: MODEL,
    max_tokens: maxTokens ?? DEFAULT_MAX_TOKENS,
    messages,
    ...(tools ? { tools, tool_choice: toolChoice ?? "auto" } : {}),
    ...(temperature != null ? { temperature } : {}),
  };

  for (let attempt = 0; attempt < 5; attempt++) {
    const wait = reserve(role);
    if (wait > 0) {
      console.error("  [ox] local RPM cap reached, sleeping " + Math.ceil(wait / 1000) + "s");
      await sleep(wait);
    }

    const res = await fetch(URL, {
      method: "POST",
      signal,
      headers: {
        Authorization: "Bearer " + key,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://localhost/akathisia-lab",
        "X-Title": "akathisia-discovery-lab",
      },
      body: JSON.stringify(body),
    });

    if (res.status === 429 || res.status >= 500) {
      const ra = Number(res.headers.get("retry-after"));
      const backoff = Number.isFinite(ra) && ra > 0 ? ra * 1000 : Math.min(30000, 2 ** attempt * 1500);
      console.error("  [ox] " + res.status + ", retrying in " + Math.ceil(backoff / 1000) + "s (attempt " + (attempt + 1) + "/5)");
      await sleep(backoff);
      continue;
    }

    const json = await res.json().catch(() => null);
    if (!res.ok) {
      throw new Error("OpenRouter " + res.status + ": " + String(JSON.stringify(json)).slice(0, 400));
    }

    const choice = json?.choices?.[0];
    if (!choice) throw new Error("No choice in response: " + String(JSON.stringify(json)).slice(0, 300));
    return { message: choice.message, finishReason: choice.finish_reason, usage: json.usage };
  }
  throw new Error("OpenRouter: retries exhausted");
}

/**
 * Parse JSON out of a model response that may be fenced or prefaced with prose.
 *
 * Ox Alpha supports `response_format` but NOT JSON-schema enforcement and NOT
 * `seed` (AGENTS.md §4 in the another project repo). So structured output is a request, not
 * a guarantee, and nothing downstream may depend on the model having honoured it.
 * Returns null rather than throwing -- an unparseable response is an expected
 * outcome to be handled, not an exception to be caught.
 */
export function parseJsonLoose(text) {
  if (typeof text !== "string" || !text.trim()) return null;
  const fenced = /```(?:json)?\s*([\s\S]*?)```/i.exec(text);
  const candidates = [fenced?.[1], text].filter(Boolean);
  for (const c of candidates) {
    try { return JSON.parse(c.trim()); } catch { /* try the next shape */ }
    const span = /[{[][\s\S]*[}\]]/.exec(c);
    if (span) { try { return JSON.parse(span[0]); } catch { /* fall through */ } }
  }
  return null;
}
