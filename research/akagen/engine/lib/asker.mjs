// asker.mjs — the serial OE ask driver's safety contract (brief §3), adapted
// from akapath/tools/cite-oe.mjs run mode (U11): ONE OeClient process per run,
// health checks, fatal-text classification, latency-baseline guard. No loop
// here — run.mjs owns the loop; this file owns the contract primitives.
import fs from "node:fs";
import path from "node:path";
import { OeClient } from "./oe-client.mjs";
import { requireOeServer } from "./ledger.mjs";

// cite-oe.mjs line-for-line: any of these in an ask error ends the night.
export const FATAL_ASK_RE = /403|datadome|challenge|rate.?limit|too many requests|not authenticated|login|sign in|unauthor/i;

// The full oe_ask contract (server schema verified 2026-09-20, dist/server.js
// lines 340-370): model_profile_name is a REAL server parameter (snow|sackett|
// osler) that the copied akapath client never sent — profile-less asks land on
// OE's default Light model (measured: the 2026-09-20 test run + first night
// asks; maintainer observed Osler; inputs payload carries no model_profile_name).
// This wrapper sends it EXPLICITLY and FAILS CLOSED: no profile, no ask.
// disable_caching matches the pilot contract (oe_ensemble sent disableCaching
// true; independent runs are the wing's provenance basis).
export async function askOE(client, question, { profile, timeoutSec = 600 }) {
  if (!profile || !["snow", "sackett", "osler"].includes(profile)) {
    throw new Error(`askOE: refusing an ask without an explicit model profile (got ${JSON.stringify(profile)}) — a silent default is a provenance bug`);
  }
  return client.call("oe_ask", {
    question,
    wait_for_completion: true,
    timeout_sec: timeoutSec,
    crossref_validate: true,
    disable_caching: true,
    personalization_enabled: false,
    model_profile_name: profile,
  }, (timeoutSec + 60) * 1000);
}

export function openClient(runDir) {
  const events = fs.appendFileSync; // keep binding local
  const client = new OeClient({
    serverPath: requireOeServer(), // fail fast with setup instructions if unset (T4 portability)
    onEvent: (o) => {
      if (o.kind === "server-stderr") {
        try { events(path.join(runDir, "oe-events.jsonl"), JSON.stringify({ at: new Date().toISOString(), kind: "server-stderr", line: String(o.line).slice(0, 300) }) + "\n"); } catch {}
      }
    },
  });
  return client;
}

// Returns the health object; calls abort() on any unhealthy sign (abort never
// returns: it exits the process after checkpointing).
export async function checkHealth(client, why, abort) {
  let h = null;
  try { h = await client.health(); } catch (e) { await abort(`oe_health failed (${why}): ${e.message}`); }
  if (!h?.healthy || h?.extension_connected === false) await abort(`oe_health unhealthy (${why}): ${JSON.stringify(h)}`);
  return h;
}

// Per-profile baseline (§5.4e, F9): the first five ask latencies PER PROFILE;
// an ask slower than 2x its own profile's baseline ends the night. A global
// baseline would abort the first snow ask after a handful of fast osler asks
// (or vice versa). latencies is a profile-keyed object of arrays.
export function baselineGuard(latencies, latencyMs, profile = null) {
  const key = profile || "default";
  if (!Array.isArray(latencies[key])) latencies[key] = [];
  const arr = latencies[key];
  arr.push(latencyMs);
  if (arr.length < 5) return null;
  const base = arr.slice(0, 5).reduce((a, b) => a + b, 0) / 5;
  return latencyMs > 2 * base ? { base: Math.round(base), latencyMs, profile: key } : null;
}

export async function fetchAnswer(res) {
  // oe_ask artifacts (verified shape, oe-client.mjs header): the MCP server
  // writes answer.md / citations.json etc. beside citationsJsonPath.
  const srcDir = res?.artifacts?.citationsJsonPath ? path.dirname(res.artifacts.citationsJsonPath) : null;
  if (!srcDir) return null;
  const p = path.join(srcDir, "answer.md");
  if (!fs.existsSync(p)) return null;
  return fs.readFileSync(p, "utf8");
}
