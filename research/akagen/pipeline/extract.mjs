#!/usr/bin/env node
// extract.mjs — akagen stage 2: strict schema-bound extraction of one OE
// answer. The extractor may only report what the answer states; WHY must be a
// verbatim quote (AGENTS.md rule 4).
//
//   node pipeline/extract.mjs --run runs/<ts>_pilot --in answers/run1.md \
//        --model openai/gpt-6-astra --label run1_astra [--prompt prompts/extract_astra_v1.md]
//   node pipeline/extract.mjs --run ... --model z-ai/glm-5.3-flash --label run1_glm \
//        --prompt prompts/extract_cheap_v1.md

import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { costOf, ledgerTotal, formatLedgerTotal } from "./lib/cost.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const WING = path.resolve(HERE, "..");
const URL = "https://openrouter.ai/api/v1/chat/completions";

const PRICING = {
  "openai/gpt-6-astra": [10.0, 50.0],
  "anthropic/claude-fable-5-1": [3.0, 15.0],
  "google/gemini-3.8-flash": [0.75, 3.75],
  "z-ai/glm-5.3-flash": [0.0, 0.0],
};

function parseArgs() {
  const a = process.argv.slice(2);
  const o = {};
  for (let i = 0; i < a.length; i++) {
    if (a[i] === "--run") o.run = a[++i];
    else if (a[i] === "--in") o.in = a[++i];
    else if (a[i] === "--model") o.model = a[++i];
    else if (a[i] === "--label") o.label = a[++i];
    else if (a[i] === "--prompt") o.prompt = a[++i];
    else if (a[i] === "--schema") o.schema = a[++i];
    else if (a[i] === "--debug") o.debug = true;
  }
  for (const k of ["run", "in", "model", "label"]) {
    if (!o[k]) { console.error("ERROR: --" + k + " required"); process.exit(1); }
  }
  o.schema = ["compound", "mechanism", "recognition", "census-target"].includes(o.schema) ? o.schema : "mechanism";
  o.prompt = o.prompt || (o.schema === "compound"
    ? path.join(WING, "prompts", "extract_compound_v1.md")
    : o.schema === "recognition"
      ? path.join(WING, "prompts", "extract_recognition_v1.md")
      : o.schema === "census-target"
        ? path.join(WING, "prompts", "extract_census_target_v1.md")
        : o.model === "openai/gpt-6-astra"
          ? path.join(WING, "prompts", "extract_astra_v1.md")
          : path.join(WING, "prompts", "extract_cheap_v1.md"));
  return o;
}

function salvageObjects(text) {
  // Some reasoning models spend the whole budget thinking and never emit the
  // final channel; the JSON survives inside the reasoning text. Scan out every
  // complete top-level {...} object (string-aware brace depth) and parse each.
  const objs = [];
  let depth = 0, start = -1, inStr = false, esc = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (inStr) {
      if (esc) esc = false;
      else if (ch === "\\") esc = true;
      else if (ch === '"') inStr = false;
      continue;
    }
    if (ch === '"') { inStr = true; continue; }
    if (ch === "{") { if (depth === 0) start = i; depth++; }
    else if (ch === "}") {
      depth--;
      if (depth === 0 && start !== -1) {
        try { objs.push(JSON.parse(text.slice(start, i + 1))); } catch {}
        start = -1;
      }
    }
  }
  return objs;
}

function parseJsonArray(text) {
  let t = String(text || "").trim();
  t = t.replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  const first = t.indexOf("[");
  const last = t.lastIndexOf("]");
  if (first === -1 || last === -1 || last < first) throw new Error("no JSON array in response");
  t = t.slice(first, last + 1);
  try {
    return JSON.parse(t);
  } catch (e) {
    // common model-output repairs: smart quotes, trailing commas
    const fixed = t
      .replace(/[\u2018\u2019]/g, "'").replace(/[\u201C\u201D]/g, '"')
      .replace(/,\s*([\]}])/g, "$1");
    return JSON.parse(fixed);
  }
}

const SYSTEMS = ["dopaminergic","serotonergic","noradrenergic","GABAergic","glutamatergic","neuroimmune","endocrine/metabolic","other"];
const DIRS = ["overactive","underactive","dysregulated","state-dependent"];
const INTS = ["reduce","enhance","normalize","depends"];

function validate(items) {
  if (!Array.isArray(items)) throw new Error("extractor did not return an array");
  const COMPONENTS = ["subjective", "motor", "autonomic", "temporal"];
  const STATES = ["acute", "tardive", "withdrawal", "chronic", "any"];
  return items.map((it) => ({
    name: typeof it.name === "string" ? it.name : null,
    slug: typeof it.slug === "string" ? it.slug : null,
    target: it.target == null ? null : String(it.target),
    system: SYSTEMS.includes(it.system) ? it.system : "other",
    explains: Array.isArray(it.explains) ? it.explains.map(String).slice(0, 6) : [],
    direction: DIRS.includes(it.direction) ? it.direction : "state-dependent",
    intervention_direction: INTS.includes(it.intervention_direction) ? it.intervention_direction : "depends",
    components: Array.isArray(it.components) ? it.components.filter((c) => COMPONENTS.includes(c)).slice(0, 4) : [],
    state: STATES.includes(it.state) ? it.state : null,
    chain: typeof it.chain === "string" && it.chain.trim() ? it.chain.slice(0, 400) : null,
    why_verbatim: typeof it.why_verbatim === "string" ? it.why_verbatim.slice(0, 400) : null,
    key_evidence: Array.isArray(it.key_evidence) ? it.key_evidence.map(String).slice(0, 5) : [],
    test: it.test == null ? null : String(it.test).slice(0, 300),
  })).filter((it) => it.name);
}

// Phase C compound blocks (### C<n>.). Provenance rule 4 honored via
// mechanism_served, quoted verbatim: §4.4 defines no WHY line, and the
// block's load-bearing content is exactly that mechanism linkage.
const ACTIONS = ["antagonist", "agonist", "partial agonist", "modulator", "repletion/correction", "other"];
const FITS = ["matches", "opposes", "state-dependent"];
const SPECS = ["high", "medium", "low", "speculative"];

function validateCompound(items) {
  if (!Array.isArray(items)) throw new Error("extractor did not return an array");
  return items.map((it) => ({
    compound: typeof it.compound === "string" ? it.compound : null,
    compound_class: typeof it.class === "string" ? it.class : null,
    mechanism_served: typeof it.mechanism_served === "string" ? it.mechanism_served.slice(0, 400) : null,
    target: it.target == null ? null : String(it.target).slice(0, 300),
    action: ACTIONS.includes(it.action) ? it.action : "other",
    direction_fit: FITS.includes(it.direction_fit) ? it.direction_fit : "state-dependent",
    state_caveats: it.state_caveats == null ? null : String(it.state_caveats).slice(0, 400),
    contradiction_risk: it.contradiction_risk == null ? null : String(it.contradiction_risk).slice(0, 400),
    evidence: Array.isArray(it.evidence) ? it.evidence.map(String).slice(0, 5) : [],
    specificity: SPECS.includes(it.specificity) ? it.specificity : "speculative",
  })).filter((it) => it.compound);
}

// Phase L recognition blocks (### R<n>., recognize_v1): a synthesis answer,
// not a mechanism answer. Provenance rule 4 honored like compound blocks (U6
// precedent): no WHY line in the block spec, so the FEATURES line is quoted
// verbatim as the load-bearing content.
const RECOGNITIONS = ["recognized", "folded-into", "absent"];

function validateRecognition(items) {
  if (!Array.isArray(items)) throw new Error("extractor did not return an array");
  return items.map((it) => ({
    label: typeof it.label === "string" ? it.label.slice(0, 200) : null,
    recognition: RECOGNITIONS.includes(it.recognition) ? it.recognition : "absent",
    aliases: Array.isArray(it.aliases) ? it.aliases.map(String).slice(0, 12) : [],
    features: it.features == null ? null : String(it.features).slice(0, 800),
    fit: it.fit == null ? null : String(it.fit).slice(0, 400),
    evidence: Array.isArray(it.evidence) ? it.evidence.map(String).slice(0, 5) : [],
    why_verbatim: typeof it.why_verbatim === "string" ? it.why_verbatim.slice(0, 400) : null,
  })).filter((it) => it.label);
}

// Census pilot target records (### T., census_target_v1): ONE record per
// answer — the 40-cell target x model x phenotype matrix, the separate
// persistence axis, falsifier, species tag and citations as given. Provenance
// rule 4 honored via why_verbatim (the answer's SUMMARY-WHY) plus the per-model
// `why` lines. Cells the answer does not state numerically come out null —
// null cells are a FORMAT finding for the pilot's record checker, never
// silently filled.
const PHENOTYPES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const PERSISTENCE_RELATIONS = ["drives", "reverses", "neutral", "underdetermined"];
const SPECIES = ["human", "primate", "rodent", "in-vitro", "in-silico", "not-stated"];

function numCell(v) {
  if (v == null) return null;
  const n = Number(v);
  return Number.isFinite(n) ? n : null;
}
function effectCell(v) {
  const n = numCell(v);
  return n == null ? null : Math.max(-5, Math.min(5, n));
}
function confCell(v) {
  const n = numCell(v);
  return n == null ? null : Math.max(0, Math.min(1, n));
}

function validateCensusTarget(items) {
  // The answer carries ONE census record; tolerate either a bare object or a
  // one-element array from the model.
  const arr = Array.isArray(items) ? items : [items];
  if (!Array.isArray(items) && typeof items !== "object") throw new Error("extractor did not return a census record");
  return arr.map((it) => {
    if (!it || typeof it !== "object") return null;
    const models = {};
    for (const [slug, m] of Object.entries(it.models || {})) {
      if (!m || typeof m !== "object") continue;
      const cells = {};
      for (const ph of PHENOTYPES) {
        const c = m[ph];
        cells[ph] = c && typeof c === "object"
          ? { effect: effectCell(c.effect), conf: confCell(c.conf) }
          : { effect: null, conf: null };
      }
      models[String(slug)] = { ...cells, why: typeof m.why === "string" ? m.why.slice(0, 400) : null };
    }
    const pers = it.persistence_term && typeof it.persistence_term === "object" ? it.persistence_term : {};
    const fallbackName = it.target_id
      ? (String(it.target_id).toUpperCase() + (it.perturbation ? " " + it.perturbation : "")).slice(0, 200)
      : null;
    return {
      name: typeof it.name === "string" && it.name.trim() ? it.name.slice(0, 200) : fallbackName,
      target_id: typeof it.target_id === "string" ? it.target_id.trim().toUpperCase() : null,
      target_name: it.target_name == null ? null : String(it.target_name).slice(0, 200),
      uniprot: it.uniprot == null ? null : String(it.uniprot).slice(0, 32),
      census_tier: [1, 2].includes(Number(it.census_tier)) ? Number(it.census_tier) : null,
      census_layer: it.census_layer == null ? null : String(it.census_layer).slice(0, 80),
      perturbation: it.perturbation == null ? null : String(it.perturbation).slice(0, 300),
      models,
      persistence_term: {
        relation: PERSISTENCE_RELATIONS.includes(pers.relation) ? pers.relation : "underdetermined",
        species: SPECIES.includes(pers.species) ? pers.species : "not-stated",
        why: typeof pers.why === "string" ? pers.why.slice(0, 400) : null,
      },
      species_system: SPECIES.includes(it.species_system) ? it.species_system : "not-stated",
      direction_note: it.direction_note == null ? null : String(it.direction_note).slice(0, 500),
      falsifier: it.falsifier == null ? null : String(it.falsifier).slice(0, 500),
      citations: Array.isArray(it.citations)
        ? it.citations.slice(0, 12).map((c) => ({
            id: c && c.id != null ? String(c.id).slice(0, 120) : null,
            title: c && c.title != null ? String(c.title).slice(0, 300) : null,
            year: c && Number.isFinite(Number(c.year)) ? Number(c.year) : null,
          }))
        : [],
      why_verbatim: typeof it.why_verbatim === "string" ? it.why_verbatim.slice(0, 400) : null,
    };
  }).filter((it) => it && it.target_id);
}

// Census records arrive as ONE object (or an array of one); tolerate both.
function parseCensusRecord(text) {
  let t = String(text || "").trim();
  t = t.replace(/^```(?:json)?\s*/i, "").replace(/```\s*$/, "");
  if (t.startsWith("[")) return parseJsonArray(t);
  const first = t.indexOf("{");
  const last = t.lastIndexOf("}");
  if (first === -1 || last === -1 || last < first) throw new Error("no JSON object in response");
  return JSON.parse(t.slice(first, last + 1));
}

async function main() {
  const opts = parseArgs();
  const key = process.env.OPENROUTER_API_KEY;
  if (!key) { console.error("ERROR: OPENROUTER_API_KEY not set"); process.exit(1); }

  const prompt = fs.readFileSync(path.resolve(opts.prompt), "utf8").trim();
  let answer = fs.readFileSync(path.resolve(opts.in), "utf8");
  const isAstra = opts.model === "openai/gpt-6-astra";

  // Body shapes follow the proven swarm calls (cureallaka/swarm/astra.mjs):
  // Astra = reasoning_effort high + provider require_parameters, NO temperature
  // (a temperature param 404s the router: "No endpoints found that can handle
  // the requested parameters"). Flash-class cheap models take temperature and
  // need the "JSON only" directive plus a reasoning-field fallback, since some
  // providers leave message.content empty while reasoning eats the budget.
  let body;
  if (isAstra) {
    body = { model: opts.model, max_tokens: 32768, messages: [
      { role: "system", content: prompt },
      { role: "user", content: answer },
    ], reasoning_effort: "high", provider: { order: ["OpenAI"], require_parameters: true } };
  } else {
    body = { model: opts.model, max_tokens: 32768, temperature: 0, messages: [
      { role: "system", content: prompt + "\n\nDo not reason step by step. Output the JSON array immediately and completely." },
      { role: "user", content: "OUTPUT ONLY THE JSON ARRAY. NO ANALYSIS, NO REASONING TEXT.\n\n" + answer },
    ] };
  }

  console.error("[extract] " + opts.label + " -> " + opts.model + " (" + answer.length + " chars in)");
  const t0 = Date.now();
  const res = await fetch(URL, {
    method: "POST",
    headers: {
      Authorization: "Bearer " + key,
      "Content-Type": "application/json",
      "HTTP-Referer": "https://localhost/akagen",
      "X-Title": "akagen-strict-extraction",
    },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    console.error("[extract] ERROR " + res.status + ": " + (await res.text().catch(() => "")).slice(0, 400));
    process.exit(1);
  }
  const json = await res.json();
  if (opts.debug) {
    fs.writeFileSync(path.resolve(opts.in + "." + opts.label + ".raw.json"), JSON.stringify(json, null, 2));
  }
  const choice = json?.choices?.[0];
  let content = choice?.message?.content || "";
  if (!content.trim() && choice?.message?.reasoning) {
    content = String(choice.message.reasoning);  // some reasoning models emit the answer here
  }
  const price = PRICING[opts.model] || null; // unpriced model (e.g. deepseek fallback): cost stays null, tokens still logged
  // Null-not-zero (handoff T1, 2026-09-23): a response without usable `usage`
  // has UNKNOWN cost — tokens: null, cost_usd: null, usage_missing: true. 0
  // would silently fold into ledger totals as a real zero (the run5_gemini bug).
  const { usage, costUsd, usageMissing } = costOf(json, price);
  const finishReason = choice?.finish_reason || null;

  const V = opts.schema === "compound" ? validateCompound
    : opts.schema === "recognition" ? validateRecognition
    : opts.schema === "census-target" ? validateCensusTarget
    : validate;
  const P = opts.schema === "census-target" ? parseCensusRecord : parseJsonArray;
  let claims = null, salvaged = false;
  try {
    claims = V(P(content));
  } catch (e) {
    const salv = V(salvageObjects(content));
    if (!salv.length) {
      const errPath = path.resolve(opts.in + "." + opts.label + ".parse-error.txt");
      fs.writeFileSync(errPath, "PARSE ERROR: " + e.message + "\n\n" + content.slice(0, 4000));
      console.error("[extract] PARSE FAILED -> " + errPath);
      process.exit(1);
    }
    claims = salv;
    salvaged = true;
  }

  const runDir = path.join(WING, opts.run);
  fs.mkdirSync(path.join(runDir, "claims"), { recursive: true });
  const out = {
    label: opts.label,
    schema: opts.schema,
    model: json.model || opts.model,
    source_answer: path.basename(opts.in),
    extracted_at_utc: new Date().toISOString(),
    tokens: usage ? { input: usage.prompt_tokens, output: usage.completion_tokens } : null,
    cost_usd: costUsd,
    ...(usageMissing ? { usage_missing: true } : {}),
    elapsed_sec: Math.round((Date.now() - t0) / 100) / 10,
    finish_reason: finishReason,
    salvaged_from_reasoning: salvaged,
    // A run whose claims were salvaged out of a non-`stop` terminal state is a
    // partial salvage, not a clean extraction — labelled for downstream
    // exclusion (aggregate.py excludes finish_reason != "stop" or salvaged).
    ...(salvaged && finishReason !== "stop" ? { status: "salvaged_partial" } : {}),
    n_claims: claims.length,
    claims,
  };
  const outPath = path.join(runDir, "claims", opts.label + ".json");
  fs.writeFileSync(outPath, JSON.stringify(out, null, 2) + "\n");

  const ledgerPath = path.join(runDir, "ledger.json");
  let ledger = { runs: [], total_cost_usd: 0 };
  try { ledger = JSON.parse(fs.readFileSync(ledgerPath, "utf8")); } catch {}
  ledger.runs.push({ ts: out.extracted_at_utc, label: opts.label, model: out.model, cost_usd: out.cost_usd, tokens: out.tokens, ...(out.usage_missing ? { usage_missing: true } : {}) });
  const total = ledgerTotal(ledger.runs); // null costs stay unknown: total is a floor (≥), never a folded 0
  ledger.total_cost_usd = total.totalUsd;
  if (total.unpricedCalls) ledger.unpriced_calls = total.unpricedCalls;
  else delete ledger.unpriced_calls;
  fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2) + "\n");

  console.log(JSON.stringify({ label: opts.label, n_claims: claims.length, cost_usd: out.cost_usd, ledger_total: formatLedgerTotal(total), elapsed_sec: out.elapsed_sec, out: outPath }));
}

main().catch((e) => { console.error("FATAL: " + (e && (e.stack || e.message) || String(e))); process.exit(1); });
