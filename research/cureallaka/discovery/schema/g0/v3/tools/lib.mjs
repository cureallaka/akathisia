// G0 v3 copy (discovery/schema/HANDOFF-2026-10-04.md T1 s1) of cureallaka@39073ee
// discovery/schema/g0/tools/lib.mjs (last changed dc84170). Adapted: V3/G0 paths (this file now
// lives in g0/v3/tools/), CAPS ($25, no asks), SHUFFLE_SEEDS (P4: 20261005 / 20261006),
// REGISTRATION schema-g0-v3. Everything else is v1/v2's, unchanged; v3 makes no network call
// besides the router (cachedGetText below is kept but unused).
//
// lib.mjs -- shared helpers for the G0 master-schema tools (discovery/schema/HANDOFF-2026-10-03.md T1).
// Copy of the wing-8 pilot's lib.mjs; paths retargeted (W8 -> G0; caches under .cache/g0/,
// work under work/g0/); CAPS/SHUFFLE_SEEDS/REGISTRATION/THRESHOLDS per R7/R8; panel.mjs line 26 kept.
// Pure functions + a disk-cached fetch with per-host pacing. No model calls here; panel.mjs
// owns the router calls. Every path constant resolves inside the repo, caches inside the two
// gitignored folders of §1.1 (.cache/g0/ and work/g0/).

import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath, pathToFileURL } from "node:url";
import { quoteInAbstract } from "./quote-check.mjs";

export const TOOLS_DIR = path.dirname(fileURLToPath(import.meta.url));
export const V3 = path.resolve(TOOLS_DIR, "..");                       // discovery/schema/g0/v3
export const G0 = path.resolve(V3, "..");                              // discovery/schema/g0
export const PILOT = path.resolve(G0, "..", "wing8");                  // discovery/schema/wing8 (read-only pilot inputs)
export const ROOT = path.resolve(G0, "..", "..", "..");                // repo root
export const CACHE_HTTP = path.join(ROOT, "discovery", "schema", ".cache", "g0", "http");
export const RESOLVER_CACHE = path.join(ROOT, "discovery", "schema", ".cache", "g0", "resolver");
export const WORK = path.join(ROOT, "discovery", "schema", "work", "g0");
export const RESOLVE_MJS = pathToFileURL(path.join(ROOT, "swarm", "lib", "resolve.mjs")).href;

// ---------------- enums (Appendix A template / panel-judge-v1.txt) ----------------
export const KINDS = ["RATING_SCALE", "CLINICAL_INTERVIEW", "ACTIGRAPHY", "ACCELEROMETRY",
  "ELECTROPHYSIOLOGY", "AUTONOMIC", "PET", "SPECT", "MRI", "BLOOD_BIOMARKER", "GENETIC", "OTHER"]; // pilot (wing8) enums, kept for the pilot fixtures
export const G0_KINDS = ["PROTEIN", "CELL_TYPE", "REGION", "CONNECTION", "PROCESS", "COMPOUND", "SYMPTOM", "AKATHISIA"];
export const G0_RELATIONS = ["AGONIZES", "ANTAGONIZES", "BINDS", "MODULATES_POSITIVELY", "MODULATES_NEGATIVELY",
  "INHIBITS_TRANSPORT", "UPREGULATES", "DOWNREGULATES", "EXPRESSED_IN", "PROJECTS_TO", "CAUSES",
  "CONTRIBUTES_TO", "EXACERBATES", "PREVENTS", "TREATS", "FAILS_TO_TREAT", "INDUCES", "PREDISPOSES_TO", "CO_OCCURS_WITH"];
export const POLARITIES = ["SUPPORTS", "NULL_RESULT", "CONTRADICTS"];
export const FORMS = ["ACUTE", "TARDIVE", "WITHDRAWAL_EMERGENT", "PERSISTENT_POST_WITHDRAWAL",
  "CHRONIC_UNSPECIFIED", "UNCLASSIFIABLE", "MIXED"];
export const SCOPES = ["AKATHISIA", "EPS_GENERAL", "OTHER_CONDITION"];
export const SPECIES = ["HUMAN", "ANIMAL", "IN_VITRO"];
export const JUDGE_VERDICTS = ["SUPPORTED", "NOT_SUPPORTED", "PARTIAL", "CANNOT_DETERMINE"];
export const DESIGN_LABELS = ["PRIMARY_STUDY", "REVIEW_OR_META_ANALYSIS", "CASE_REPORT", "OTHER"];
export const SPECIES_LABELS = ["HUMAN", "ANIMAL", "IN_VITRO", "MIXED", "NOT_STATED"];

// ---------------- money, seats, caps ----------------
// Pilot-ledger prices (§4 F6 as owner-corrected 2026-10-02): J2 seat is
// anthropic/claude-opus-5.5 at $4 in / $20 out per Mtok (owner-confirmed). The router's own
// table prices mid (Fable) $3/$15 and cheap $0 -- both stale for this pilot; the pilot ledger
// below is the authority for the $25 cap (swarm/ledger.json stays understated; the report
// states both).
export const SEATS = {
  j1: { seat: "j1", tier: "cheap", model: "z-ai/glm-5.3-flash", vendor: "Zhipu", priceIn: 0.15, priceOut: 0.5 },
  j2: { seat: "j2", tier: "mid", model: "anthropic/claude-opus-5.5", vendor: "Anthropic", priceIn: 4.0, priceOut: 20.0 },
  arbiter: { seat: "arbiter", tier: "frontier", model: "openai/gpt-6-astra", vendor: "OpenAI", priceIn: 10.0, priceOut: 50.0 },
};
// T1 s3: maxTokens 16384 for cheap, 4096 for mid and frontier.
export const SEAT_MAXTOK = { j1: 16384, j2: 4096, arbiter: 4096 };
export const CAPS = { asks: 0, spendUsd: 25 };                   // v3: box A1 unticked, box A2 $25
export const SHUFFLE_SEEDS = { first: 20261005, repeat: 20261006 }; // v3 P4
export const REGISTRATION = "schema-g0-v3";
// R1 run list and order: wings W1-W7 + W9; order = all R1s, then all R2s, then all R3s; within
// a round the wing order is W7, W1, W9, W2, W3, W4, W5, W6 (persistence first).
export const G0_WINGS = [7, 1, 9, 2, 3, 4, 5, 6];
export const G0_ROUNDS = ["R1", "R2", "R3"];
export const runList = () => G0_ROUNDS.flatMap((k) => G0_WINGS.map((w) => `W${w}${k}`));
// T6 thresholds, as pre-registered in T2 (metrics.mjs cross-checks the prereg file against these).
// R8: M8 (node resolution) is reported only -- no threshold. M9: 30 asks / $40.
export const THRESHOLDS = {
  M1: 0.7, M2: 0.9, M3: 0.85, M4: 0.9, M5: 0.9,
  M6: { species: 0.9, scope: 0.85 },
  M7: { kappa: 0.8 },
  M9: { asks: 30, spendUsd: 40 },
};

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

// ---------------- determinism (T1 s3 / selftest s6) ----------------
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

// ---------------- title similarity (adapted from tools/vendor/verify-refs.reference.mjs) ----------------
const stripTags = (s) => String(s ?? "").replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
export const words = (s) => stripTags(s).toLowerCase().normalize("NFKD")
  .replace(/[^a-z0-9 ]+/g, " ").split(" ").filter((w) => w.length > 2);
export const STOP = new Set(["the", "and", "for", "with", "from", "into", "its", "are", "was",
  "were", "this", "that", "their", "between", "after", "during"]);
// Shared words (length >= 3, stop-words removed) / the larger word set.
export function titleSim(a, b) {
  const A = new Set(words(a).filter((w) => !STOP.has(w)));
  const B = new Set(words(b).filter((w) => !STOP.has(w)));
  if (!A.size || !B.size) return 0;
  let n = 0;
  for (const w of A) if (B.has(w)) n++;
  return n / Math.max(A.size, B.size);
}

// ---------------- combination rule (pre-registered, T5 s6) ----------------
// Inputs are sanitized judge objects {verdict, quote_invalid, ...}: an invalid or absent
// quote already made the verdict CANNOT_DETERMINE (PARTIAL counts as not SUPPORTED).
// Returns {final_state, arbiter_called}. The "split without arbiter" branch is defensive --
// panel.mjs always calls the arbiter on a split; selftest exercises it.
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

// ---------------- verdict sanitisation ----------------
// parsed = parseJsonLoose output (may be garbage). haystack = title + " " + abstract.
// One retry is the caller's business; this maps a parsed object to the sanitised judge shape.
export function sanitizeVerdict(parsed, haystack) {
  if (!parsed || typeof parsed !== "object" || Array.isArray(parsed))
    return { verdict: "CANNOT_DETERMINE", quote: "", quote_invalid: false, unparseable: true };
  const v = String(parsed.verdict ?? "");
  if (!JUDGE_VERDICTS.includes(v))
    return { verdict: "CANNOT_DETERMINE", quote: "", quote_invalid: false, unparseable: true };
  const out = {
    verdict: v,
    quote: typeof parsed.quote === "string" ? parsed.quote : "",
    species: SPECIES_LABELS.includes(parsed.species) ? parsed.species : null,
    design: DESIGN_LABELS.includes(parsed.design) ? parsed.design : null,
    scope: SCOPES.includes(parsed.scope) ? parsed.scope : null,
    clinical_form: FORMS.includes(parsed.clinical_form) ? parsed.clinical_form : null,
    reason: String(parsed.reason ?? "").slice(0, 200),
    unparseable: false,
  };
  out.quote_invalid = false;
  if (v !== "CANNOT_DETERMINE") {
    const q = out.quote.trim();
    if (!q || quoteInAbstract(q, haystack) === "ABSENT") {
      out.verdict = "CANNOT_DETERMINE";
      out.quote_invalid = true;
    }
  }
  return out;
}

// ---------------- prompt builders ----------------
export function fillTemplate(tpl, map) {
  return String(tpl ?? "").replace(/\{\{([A-Z0-9_]+)\}\}/g, (m, k) => (map[k] != null ? String(map[k]) : m));
}
const judgeCore = (j) => ({
  verdict: j.verdict, quote: j.quote_invalid ? "" : (j.quote ?? ""),
  species: j.species, design: j.design, scope: j.scope, clinical_form: j.clinical_form, reason: j.reason,
});
export function buildJudgePrompt(tpl, item) {
  return fillTemplate(tpl, { CLAIM: item.claim, TITLE: item.title, ABSTRACT: item.abstract });
}
export function buildArbiterPrompt(tpl, item, j1, j2) {
  return fillTemplate(tpl, {
    CLAIM: item.claim, TITLE: item.title, ABSTRACT: item.abstract,
    J1: JSON.stringify(judgeCore(j1)), J2: JSON.stringify(judgeCore(j2)),
  });
}

// ---------------- disk-cached HTTP with per-host pacing (§1.3, COMMON RULES 4) ----------------
// §1.3 of the 2026-10-03 brief: E-utilities >= 2.5 s apart (the copied wing8 value was 1.1 s --
// corrected here on first count: 437 eutils cache entries had already accrued at 1.1 s spacing;
// NCBI's keyless IP ceiling is 3/s so nothing was refused, but the brief's spacing governs now).
const MIN_GAP_MS = { "eutils.ncbi.nlm.nih.gov": 2500 }; // every other host: 1000
const UA = "akathisia-research-program/0.1";
const lastHit = new Map();
let liveRequests = 0;
export const liveRequestCount = () => liveRequests;

// Returns {url, status, body} — status < 500 && != 429 outcomes are cached permanently
// (sha256(full URL) key); 429/5xx/network-0 are retried (<=4 tries, exponential back-off)
// and NOT cached as final (resolve.mjs precedent: only settled answers are cached).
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