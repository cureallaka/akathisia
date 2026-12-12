// copied from cureallaka@51c36ed discovery/schema/g0/tools/lib.mjs (last changed 5b112d4) and adapted for
// the Mechanism Map P0 panels (discovery/mechmap/HANDOFF-2026-10-04.md T1): paths point at
// discovery/mechmap (MM) and MM/work; the G0-only constants (seats, caps, seeds, wings, thresholds,
// G0 enums) are removed, because seats come only from registry/seats-v1.json (P1, see v2lib.mjs);
// mulberry32, shuffle, combine, fillTemplate and cachedGetText are kept as G0 wrote them.
// Pure functions + a disk-cached fetch with per-host pacing. No model calls here; panel-v2.mjs
// owns the router calls. Caches and text-bearing files live only under the gitignored MM/work/.

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";

export const TOOLS_DIR = path.dirname(fileURLToPath(import.meta.url));   // MM/tools/panel
export const MM = path.resolve(TOOLS_DIR, "..", "..");                     // discovery/mechmap
export const ROOT = path.resolve(MM, "..", "..");                          // repo root (cureallaka)
export const REGISTRY = path.join(MM, "registry");
export const PROMPTS = path.join(REGISTRY, "prompts");
export const WORK = path.join(MM, "work");                                 // gitignored
export const CACHE_HTTP = path.join(WORK, "cache", "http");
export const ITEMS_DIR = path.join(WORK, "items");
export const RAW_DIR = path.join(WORK, "raw");
// HANDOFF-2026-10-05 P1: the run directory is a parameter (MM_RUN=P2); P0 stays the default.
// HANDOFF-2026-10-05b P1: P<digits> plus an optional upper-case letter (MM_RUN=P2B).
export const RUN_NAME = process.env.MM_RUN || "P0";
if (!/^P\d+[A-Z]?$/.test(RUN_NAME)) throw new Error(`MM_RUN must look like P<n> or P<n><LETTER>, got ${JSON.stringify(RUN_NAME)}`);
export const RUNS = path.join(MM, "runs", RUN_NAME);
export const ROUTER_MJS = pathToFileURL(path.join(ROOT, "swarm", "router.mjs")).href;

// ---------------- small utils ----------------
export const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
export const sha256 = (s) => crypto.createHash("sha256").update(String(s)).digest("hex");
export const readJSON = (f) => JSON.parse(fs.readFileSync(f, "utf8"));
export const readJSONL = (f) => fs.readFileSync(f, "utf8").split(/\r?\n/).filter((l) => l.trim()).map((l) => JSON.parse(l));
export function writeJSONL(f, rows) {
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, rows.map((r) => JSON.stringify(r)).join("\n") + (rows.length ? "\n" : ""));
}
export function appendJSONL(f, row) {
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.appendFileSync(f, JSON.stringify(row) + "\n");
}
export function sortKeysDeep(v) {
  if (Array.isArray(v)) return v.map(sortKeysDeep);
  if (v && typeof v === "object") {
    const o = {};
    for (const k of Object.keys(v).sort()) o[k] = sortKeysDeep(v[k]);
    return o;
  }
  return v;
}
export const sortedJSON = (v) => JSON.stringify(sortKeysDeep(v), null, 2) + "\n";
// LF-normalised file hash, as tools/register.py computes it.
export const fileSha256 = (f) => crypto.createHash("sha256").update(fs.readFileSync(f).toString("binary").replace(/\r\n/g, "\n"), "binary").digest("hex");

// ---------------- determinism ----------------
export function mulberry32(seed) {
  let a = Number(seed) >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export function shuffle(arr, seed) {
  const rand = mulberry32(seed);
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [a[i], a[j]] = [a[j], a[i]];
  }
  return a;
}

// ---------------- combination rule (G0, unchanged) ----------------
// Inputs are sanitized judge objects {verdict, ...} whose verdict is already mapped to
// SUPPORTED / NOT_SUPPORTED / CANNOT_DETERMINE (P2, v2lib.mjs mapVerdict); an invalid quote has
// already made the verdict CANNOT_DETERMINE (P3). Returns {final_state, arbiter_called}. The
// "split without arbiter" branch is defensive -- panel-v2.mjs always calls the arbiter on a split.
export function combine(j1, j2, arbiter, loadBearing) {
  const s1 = j1.verdict === "SUPPORTED";
  const s2 = j2.verdict === "SUPPORTED";
  if (s1 && s2) return { final_state: "CLEARED", arbiter_called: false };
  if (!s1 && !s2) {
    const bothCD = j1.verdict === "CANNOT_DETERMINE" && j2.verdict === "CANNOT_DETERMINE";
    return { final_state: bothCD ? "INSUFFICIENT" : "REJECTED", arbiter_called: false };
  }
  if (!arbiter) return { final_state: "INSUFFICIENT", arbiter_called: false, note: "split, no arbiter result" };
  if (!loadBearing) {
    if (arbiter.verdict === "SUPPORTED") return { final_state: "CLEARED", arbiter_called: true };
    if (arbiter.verdict === "NOT_SUPPORTED" || arbiter.verdict === "PARTIAL")
      return { final_state: "REJECTED", arbiter_called: true };
    return { final_state: "INSUFFICIENT", arbiter_called: true }; // CANNOT_DETERMINE (incl. invalid quote)
  }
  return { // load-bearing: the arbiter can never clear it
    final_state: arbiter.verdict === "SUPPORTED" ? "INSUFFICIENT" : "REJECTED",
    arbiter_called: true,
  };
}

// ---------------- prompt builder ----------------
export function fillTemplate(tpl, map) {
  return String(tpl ?? "").replace(/\{\{([A-Z0-9_]+)\}\}/g, (m, k) => (map[k] != null ? String(map[k]) : m));
}
export const unfilledSlots = (s) => [...String(s).matchAll(/\{\{([A-Z0-9_]+)\}\}/g)].map((m) => m[1]);

// ---------------- disk-cached HTTP with per-host pacing (§1.3, COMMON RULES 4, brief correction C3) ----------------
const MIN_GAP_MS = { "eutils.ncbi.nlm.nih.gov": 2500 }; // every other host: 1000
const UA = "akathisia-research-program/0.1";
const lastHit = new Map();
let liveRequests = 0;
export const liveRequestCount = () => liveRequests;

// Returns {url, status, body} -- status < 500 && != 429 outcomes are cached permanently
// (sha256(full URL) key); 429/5xx/network-0 are retried (<=4 tries, exponential back-off)
// and NOT cached as final (only settled answers are cached). Same record shape and key as
// MM/tools/panel/pubmed.py, so both share one cache.
export async function cachedGetText(url, { tries = 4 } = {}) {
  const key = sha256(url);
  const f = path.join(CACHE_HTTP, key.slice(0, 2), key + ".json");
  try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch { /* cache miss */ }
  fs.mkdirSync(path.dirname(f), { recursive: true });
  let host = "default";
  try { host = new URL(url).hostname; } catch { /* keep default */ }
  const gap = MIN_GAP_MS[host] ?? 1000;
  const wait = (lastHit.get(host) ?? 0) + gap - Date.now();
  if (wait > 0) await sleep(wait);
  let rec = null;
  for (let i = 0; i < tries; i++) {
    lastHit.set(host, Date.now());
    liveRequests++;
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA, Accept: "*/*" } });
      const body = await res.text();
      rec = { url, status: res.status, body };
      if (res.status < 500 && res.status !== 429) {
        fs.writeFileSync(f, JSON.stringify(rec));
        return rec;
      }
    } catch (e) {
      rec = { url, status: 0, body: String(e?.message ?? e) };
    }
    await sleep(Math.min(8000, 1500 * 2 ** i)); // 1.5s, 3s, 6s back-off between tries
  }
  return rec; // transient failure: caller decides (tool failure, not a finding)
}

export const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
export const EUTILS_TOOL = "tool=akathisia-research-program";

// Parse the JSON body of a cachedGetText record (null when the body is not JSON).
export const cachedBody = (rec) => {
  let b = null;
  try { b = JSON.parse(rec.body); } catch { /* not JSON */ }
  return b;
};
