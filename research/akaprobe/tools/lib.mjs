// akaprobe shared library - validators, hashing, ascii gate. Zero dependencies.
// Every akaprobe tool imports from here; fail-loud throughout (AGENTS.md rule 7).
// Validators THROW (so tests can assert rejection); tools catch and fail().

import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";

export const WING = "akaprobe";

export function fail(msg) {
  console.error(`[akaprobe] FAIL: ${msg}`);
  process.exit(2);
}

export function sha256File(path) {
  return createHash("sha256").update(readFileSync(path)).digest("hex");
}

export function readJson(path) {
  try {
    return JSON.parse(readFileSync(path, "utf8"));
  } catch (err) {
    fail(`cannot read/parse JSON ${path}: ${err.message}`);
  }
}

// Deterministic write: fixed 2-space indent, trailing newline. Callers construct
// objects in fixed key order so --check byte-identity holds.
export function writeJson(path, obj) {
  writeFileSync(path, JSON.stringify(obj, null, 2) + "\n", "utf8");
}

// ---------- egress gates (AGENTS.md rule 3) ----------

// ASCII-only. Returns { ok, badChars } - badChars lists the offending code
// points with their context so a failure is fixable, not just fatal.
export function asciiCheck(text) {
  const bad = [];
  for (let i = 0; i < text.length; i++) {
    const c = text.charCodeAt(i);
    if (c > 0x7e || (c < 0x20 && c !== 0x0a && c !== 0x09)) {
      bad.push({ pos: i, code: c.toString(16), around: text.slice(Math.max(0, i - 30), i + 30) });
      if (bad.length >= 10) break;
    }
  }
  return { ok: bad.length === 0, badChars: bad };
}

// Zero verbatim patient quotes: no double-quoted span of >= 4 words anywhere in
// a probe. (The compiler never inserts quotes; this catches accidental ones.)
export function quoteCheck(text) {
  const spans = [...text.matchAll(/"([^"]{3,})"/g)].map((m) => m[1]);
  const bad = spans.filter((s) => s.trim().split(/\s+/).length >= 4);
  return { ok: bad.length === 0, badSpans: bad };
}

// Pure checker (testable): returns error strings for every violated gate.
export function probeGateErrors(text, maxChars = 5800) {
  const errs = [];
  const ascii = asciiCheck(text);
  if (!ascii.ok) errs.push(`egress gate: non-ASCII in probe: ${JSON.stringify(ascii.badChars.slice(0, 3))}`);
  if (text.length > maxChars) errs.push(`egress gate: probe is ${text.length} chars > ${maxChars}`);
  if (/\b[0-9a-f]{64}\b/.test(text)) errs.push("egress gate: probe contains a 64-hex user-hash-shaped string");
  if (/\b(P:[0-9]+|C:[0-9]+|rd_s:[^\s]+|rd_c:[^\s]+)\b/.test(text)) errs.push("egress gate: probe contains a corpus doc id");
  const quotes = quoteCheck(text);
  if (!quotes.ok) errs.push(`egress gate: verbatim quoted span in probe: ${JSON.stringify(quotes.badSpans.slice(0, 3))}`);
  return errs;
}

export function gateProbeText(text, maxChars = 5800) {
  const errs = probeGateErrors(text, maxChars);
  if (errs.length) fail(errs[0]);
  return { ascii_only: true, char_count: text.length, max_chars: maxChars };
}

// ---------- targeted schema validation (mirrors schema/*.schema.json) ----------
// These THROW (testable); tools wrap them: try { v(x) } catch (e) { fail(e.message) }

function req(obj, keys, where) {
  for (const k of keys) if (!(k in obj)) throw new Error(`schema gate: ${where} missing required ${k}`);
}

export function validateCluster(rec) {
  req(rec, ["schema", "cluster_id", "intervention_token", "source", "four_class", "power", "relief_class_preassigned", "confounds", "claims_narrative", "episode_fields", "provenance"], "cluster");
  if (rec.schema !== "akaprobe-cluster/v0") throw new Error("schema gate: cluster schema const");
  if (!/^[a-z0-9-]+$/.test(rec.cluster_id)) throw new Error("schema gate: cluster_id pattern");
  if (!["selector", "owner_commission"].includes(rec.source)) throw new Error("schema gate: cluster.source enum");
  req(rec.four_class, ["positive", "negative", "neutral", "indeterminate", "named_users"], "cluster.four_class");
  for (const k of ["positive", "negative", "neutral", "indeterminate", "conflicting", "confounded_reports", "named_users", "anon_users"]) {
    if (k in rec.four_class && (!Number.isInteger(rec.four_class[k]) || rec.four_class[k] < 0)) throw new Error(`schema gate: four_class.${k} must be a non-negative integer`);
  }
  if (!["R1-transmitter-handle", "R2-state-or-nutrient", "R3-folk-or-lifestyle", "unassigned"].includes(rec.relief_class_preassigned)) throw new Error("schema gate: relief_class enum");
  if (!Array.isArray(rec.confounds)) throw new Error("schema gate: confounds must exist (array)");
  if (!Array.isArray(rec.claims_narrative)) throw new Error("schema gate: claims_narrative must exist (array)");
  for (const s of rec.claims_narrative) if (typeof s !== "string" || s.length > 400) throw new Error("schema gate: claims_narrative entries <=400 chars");
  req(rec.episode_fields, ["note"], "cluster.episode_fields");
  req(rec.provenance, ["source_files"], "cluster.provenance");
  for (const f of rec.provenance.source_files) req(f, ["path", "sha256"], "provenance.source_files[]");
}

export function validateProbe(rec) {
  req(rec, ["schema", "probe_id", "cluster_id", "compiled_at_utc", "compiler_version", "gates", "text"], "probe");
  if (rec.schema !== "akaprobe-probe/v0") throw new Error("schema gate: probe schema const");
  if (!/^[a-z0-9-]+$/.test(rec.probe_id)) throw new Error("schema gate: probe_id pattern");
  const g = rec.gates;
  req(g, ["ascii_only", "char_count", "max_chars", "all_four_classes_present", "verbatim_patient_quotes", "user_hashes_present", "doc_ids_present"], "probe.gates");
  if (g.ascii_only !== true) throw new Error("schema gate: gates.ascii_only const true");
  if (g.max_chars !== 5800) throw new Error("schema gate: gates.max_chars const 5800");
  if (g.all_four_classes_present !== true) throw new Error("schema gate: gates.all_four_classes_present const true (denominator gate)");
  if (g.verbatim_patient_quotes !== 0) throw new Error("schema gate: zero verbatim patient quotes");
  if (g.user_hashes_present !== 0 || g.doc_ids_present !== 0) throw new Error("schema gate: zero hashes/doc ids");
  if (g.char_count !== rec.text.length) throw new Error("schema gate: gates.char_count must equal text length");
}

export function validateAdjudication(rec) {
  req(rec, ["schema", "adjudication_id", "cluster_id", "probe_id", "thread", "candidates", "corrections", "removals", "discriminators", "citations", "verdict", "gates", "provenance"], "adjudication");
  if (rec.schema !== "akaprobe-adjudication/v0") throw new Error("schema gate: adjudication schema const");
  if (!/^akaprobe-[a-z0-9-]+$/.test(rec.thread.slug)) throw new Error("schema gate: thread.slug must be an akaprobe-* convo");
  req(rec.thread, ["first_article_id", "turns"], "adjudication.thread");
  for (const t of rec.thread.turns) req(t, ["turn", "article_id", "model", "role"], "thread.turns[]");
  if (!Array.isArray(rec.candidates) || !Array.isArray(rec.corrections) || !Array.isArray(rec.removals) || !Array.isArray(rec.discriminators) || !Array.isArray(rec.citations)) {
    throw new Error("schema gate: candidates/corrections/removals/discriminators/citations must all exist (empty is data)");
  }
  for (const c of rec.corrections) req(c, ["turn", "article_id", "text"], "corrections[]");
  for (const c of rec.citations) {
    req(c, ["n", "raw_entry", "validation"], "citations[]");
    if (c.validation !== "PENDING") throw new Error("schema gate: v0 citation validation must be PENDING (crossref is the v1 path)");
  }
  req(rec.verdict, ["mechanism_established", "grade"], "verdict");
  if (rec.verdict.mechanism_established !== false) throw new Error("schema gate: verdict.mechanism_established const false (an OE chat never establishes a mechanism)");
  if (!["research-candidate", "unconvincing", "insufficient"].includes(rec.verdict.grade)) throw new Error("schema gate: verdict.grade enum");
  req(rec.provenance, ["harvest_run", "harvester_version", "thread_path"], "provenance");
}
