// The M1 credit and key preflight (discovery/mechmap/HANDOFF-2026-10-27 T3; a copy of preflight_b3.mjs with threshold C
// from box A, R12; written in T3, run only in T7 and T9, before the dry run). Two free GETs and no model call: OpenRouter's
// key endpoint, then its credits endpoint. Their answers are a HYPOTHESIS (as in preflight_b3.mjs): GET /api/v1/key returns
// data.limit_remaining (null when the key has no limit), GET /api/v1/credits returns data.total_credits and
// data.total_usage; a missing field stops the script like a non-200.
// The key is process.env.OPENROUTER_API_KEY, read the way swarm/router.mjs:125 reads it (brief correction B6, D-099); it
// is never printed, logged or written, and neither is any header or body. Output: one JSON line with the threshold, the
// two HTTP status codes and two numbers (limit remaining, credits remaining = total_credits - total_usage), then
// `PREFLIGHT OK` or `PREFLIGHT BLOCKED key|credits: <reason>`. The first failure stops the script: the credits GET is not
// sent after a failed key GET. C is $33 (box A, before T7) by default and $8 with `--threshold 8` (before T9's V-A, R12);
// any other argument or threshold exits 2 before the key is read or any request is sent. Exit 0 only when both GETs
// return 200 with their fields, limit remaining (when not null) is at least C and credits remaining at least C. Exit 3
// (key): no key, the key GET not 200 or lacking its field, a 401 or 403, or limit remaining below C. Exit 4 (credits): a
// 402, the credits GET not 200 or lacking its fields, or credits remaining below C. No retry, no other key, no file written.
//
//   node discovery/mechmap/tools/panel/preflight_m1.mjs                 (T7: C = $33)
//   node discovery/mechmap/tools/panel/preflight_m1.mjs --threshold 8   (T9: C = $8)
import path from "node:path";
import { pathToFileURL } from "node:url";

export const CAP_USD = 33; // C = box A (HANDOFF-2026-10-27 §1.1, R12), as panel-m1.mjs BOX_A
export const THRESHOLDS = [33, 8]; // R12: $33 before T7, $8 before T9
export const ENDPOINTS = { key: "https://openrouter.ai/api/v1/key", credits: "https://openrouter.ai/api/v1/credits" };
export const EXIT = { key: 3, credits: 4, usage: 2 };
const isNum = (v) => typeof v === "number" && Number.isFinite(v);
const dataOf = (r) => (r.json && typeof r.json.data === "object" && r.json.data !== null ? r.json.data : null);

// C from the arguments: none gives $33; `--threshold 8` (or 33) gives that; anything else is null (exit 2).
export function thresholdOf(argv) {
  if (argv.length === 0) return CAP_USD;
  if (argv.length === 2 && argv[0] === "--threshold" && /^\d+(\.\d+)?$/.test(argv[1]) && THRESHOLDS.includes(Number(argv[1]))) return Number(argv[1]);
  return null;
}

// Pure checks of one answer ({status, json}); each returns null or [kind, reason]. Reasons carry no header or body.
export function checkKey(r, cap = CAP_USD) {
  if (r.status === 402) return ["credits", "HTTP 402 from the key endpoint"];
  if (r.status !== 200) return ["key", `HTTP ${r.status || "no answer"} from the key endpoint`];
  const d = dataOf(r);
  if (!d || !("limit_remaining" in d)) return ["key", "the key endpoint's answer has no data.limit_remaining"];
  if (d.limit_remaining !== null && !isNum(d.limit_remaining)) return ["key", "data.limit_remaining is neither null nor a number"];
  if (d.limit_remaining !== null && d.limit_remaining < cap) return ["key", `the key's limit remaining is below $${cap}`];
  return null;
}
export function checkCredits(r, cap = CAP_USD) {
  if (r.status === 401 || r.status === 403) return ["key", `HTTP ${r.status} from the credits endpoint`];
  if (r.status !== 200) return ["credits", `HTTP ${r.status || "no answer"} from the credits endpoint`];
  const d = dataOf(r);
  if (!d || !isNum(d.total_credits) || !isNum(d.total_usage)) return ["credits", "the credits endpoint's answer lacks data.total_credits or data.total_usage"];
  if (d.total_credits - d.total_usage < cap) return ["credits", `credits remaining are below $${cap}`];
  return null;
}

// One GET; a network failure or timeout is status 0. Only the status and the parsed body leave this function.
async function getJson(url, key) {
  try {
    const res = await fetch(url, { headers: { Authorization: `Bearer ${key}` }, signal: AbortSignal.timeout(30000) });
    let json = null;
    try { json = await res.json(); } catch { /* not JSON: the field check fails */ }
    return { status: res.status, json };
  } catch {
    return { status: 0, json: null };
  }
}

async function main() {
  const cap = thresholdOf(process.argv.slice(2));
  if (cap === null) {
    console.error(`usage: preflight_m1.mjs [--threshold 8]  (R12: C is $${THRESHOLDS[0]} before T7, $${THRESHOLDS[1]} before T9); nothing was sent`);
    process.exitCode = EXIT.usage;
    return;
  }
  const key = process.env.OPENROUTER_API_KEY;
  const round = (x) => Math.round(x * 1e4) / 1e4;
  const out = { threshold_usd: cap, key_status: null, credits_status: null, limit_remaining: null, credits_remaining: null };
  let fail = key ? null : ["key", "OPENROUTER_API_KEY is not set"];
  if (!fail) {
    const k = await getJson(ENDPOINTS.key, key);
    out.key_status = k.status;
    const kd = k.status === 200 ? dataOf(k) : null;
    if (kd && isNum(kd.limit_remaining)) out.limit_remaining = round(kd.limit_remaining);
    fail = checkKey(k, cap);
    if (!fail) {
      const c = await getJson(ENDPOINTS.credits, key);
      out.credits_status = c.status;
      const cd = c.status === 200 ? dataOf(c) : null;
      if (cd && isNum(cd.total_credits) && isNum(cd.total_usage)) out.credits_remaining = round(cd.total_credits - cd.total_usage);
      fail = checkCredits(c, cap);
    }
  }
  console.log(JSON.stringify(out));
  console.log(fail ? `PREFLIGHT BLOCKED ${fail[0]}: ${fail[1]}` : `PREFLIGHT OK: limit and credits each at least $${cap.toFixed(2)}`);
  process.exitCode = fail ? EXIT[fail[0]] : 0;
}

if (process.argv[1] && import.meta.url.toLowerCase() === pathToFileURL(path.resolve(process.argv[1])).href.toLowerCase()) await main();
