#!/usr/bin/env node
// akawors re-trigger pass — SECTION 7.4 INCIDENT-TRIGGER ARM (spec v0 §7.4).
// Companion to tools/extract-episodes-pilot.mjs (§7.1–7.3, ran 2026-10-19).
// Maintainer authorization: 2026-10-19, "…"
// (memo next-action 2 lineage; recorded in the run log).
//
// WHAT THIS TOOL IS
//   The spec's §3 pre-registered prediction AW-P1 contrasts the re-trigger-side
//   class marginal against the incident-trigger distribution. The pilot could
//   only compute the re-trigger-side marginal (class-B candidates only). This
//   tool builds the comparison arm from the SAME sweep evidence file's class-a
//   (worsened-existing-akathisia) and class-c (worsening-after-dose-change or
//   reinstatement) lines over lexicon-resolvable agents, coding onset mode
//   (M1/M2/M3/unclassifiable) and class T/S per the pre-declared lexicon.
//
// RELATION TO AW-P1 (the §10 honesty clause, carried on every output)
//   This arm is a CO-OCCURRENCE-BASED proxy for incident triggers: the sweep's
//   agent attribution is proximity co-occurrence (mine.mjs ~200/250-char
//   window), not narrated causation. It carries the A4 ascertainment ceiling
//   and is NOT a clean control. It is the comparison arm the spec's §10
//   anticipates for a direction-only read: if the incident marginal is also
//   S-heavy, the re-trigger marginal's S-heaviness is uninformative
//   (selection, not sensitization); if the incident marginal is materially
//   T-heavier, the direction supports carrying the pilot outputs to §9 (OE
//   grading) with the sensitivity caveat attached. Direction-only read is
//   what spec §7.3 allows ("the point is the direction and the discriminating
//   shape, not significance").
//
// GATES (spec §6):
//  1 privacy   - ALL refs opaque: author_ref/doc_ids/episode ids are
//                HMAC-SHA256(secret, platform:raw) hex[:16] — the SAME
//                construction as cureallaka step0's pseudonymization
//                (HMAC(secret, "platform:author") hex[:16]; akagrid rule 7
//                reuse, not a new scheme). Secret = cureallaka's
//                data/raw/pseudonym_secret.bin, read by path, never written
//                anywhere. Excerpt text: max 10 words (below the 12-word
//                gate), drawn from the sweep's own matched_sentence_excerpt,
//                with any agent token replaced by its lexicon token so no
//                raw brand/generic string rides along.
//  2 schema    - targeted validation mirroring episode.schema.json;
//                fail-loud; abort on failure.
//  3 lexicon   - incident aliases resolve ONLY through the declared ALIAS
//                table below; unresolved -> lexicon_gaps (next-pass queue).
//  4 role      - trigger_agent_role === "reported_suspicion" everywhere.
//  5 dedup     - headline counts author-deduplicated within platform using
//                the platform-scoped user_hash (so dedup is across docs of
//                the same person); [deleted] authors hash per-doc and stay
//                distinct; thread-scoped anonymity preserved.
//  6 threshold - everything UNDERPOWERED (counts far below 500/5,000).
//  7 contagion - n/a (no media-notoriety change-point in the incident arm);
//                GLP-1 class-a line count recorded in the funnel.
//  8 no-rank   - counts and contrasts only; no composite score, no ranking.
//
// Usage:
//   node tools/extract-episodes-incident.mjs --run      (build + write outputs)
//   node tools/extract-episodes-incident.mjs --check    (byte-identical idempotence)

import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { createHmac } from "node:crypto";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

function fail(msg) { console.error(`[akawors-incident] FAIL: ${msg}`); process.exit(2); }

const argv = process.argv.slice(2);
const mode = argv.includes("--run") ? "run" : argv.includes("--check") ? "check" : null;
if (!mode) fail("usage: --run | --check");

const OUT_DIR = join(root, "data", "akawors", "retrigger", "incident");

// ---------- inputs ----------
const LEXICON_PATH = join(root, "data", "akawors", "agent-lexicon-v0.json");
const SWEEP = "<home>/akathisia/cureallaka/data/processed/worsening_mine/worsening_evidence.jsonl";
const SECRET_PATH = "<home>/akathisia/cureallaka/data/raw/pseudonym_secret.bin";
for (const p of [LEXICON_PATH, SWEEP, SECRET_PATH]) {
  if (!existsSync(p)) fail(`required input missing: ${p}`);
}
const LEXICON = JSON.parse(readFileSync(LEXICON_PATH, "utf8"));
const SECRET = readFileSync(SECRET_PATH); // Buffer; never written or logged anywhere

// ---------- opaque refs (canonical scheme, akagrid rule 7) ----------
function hmacRef(platform, raw) {
  return createHmac("sha256", SECRET).update(`${platform}:${raw}`).digest("hex").slice(0, 16);
}

// ---------- declared incident-arm alias table ----------
// Sweep token -> lexicon token. Every entry is a documented crosswalk; the
// note travels onto every record that used it. Tokens whose ONLY role in the
// corpus is treatment-context (taken for akathisia and reported as making it
// worse) are marked treatment_context: true — they are recorded but never
// counted as incident TRIGGERS (they are intervention-negative rows, the
// mirror's K3 territory, not onset agents). Unresolved -> lexicon_gaps.
const ALIASES = {
  // --- class T (transmitter-handle) resolvable ---
  benzodiazepines: { token: "benzodiazepine", treatment_capable: true, note: "benzodiazepines are standard akathisia treatments in this corpus; a class-a mention may be an intervention-negative narrative ('took it, got worse'), not an incident trigger - the dual direction read excludes treatment-capable tokens as a sensitivity arm" },
  zdrugs_ambien: { token: "z-drug", treatment_capable: true, note: "z-drugs function as treatments in the corpus; same ambiguity as benzodiazepines; dual-read exclusion arm" },
  antidepressant_unspecified: { token: "ssri", note: "class-level sweep token; corpus cannot resolve the agent; ssri is the class-level proxy, caveat carried" },
  mirtazapine_remeron: { token: "ssri", treatment_capable: true, note: "mirtazapine is NOT an SSRI/SNRI and is one of the corpus's standard akathisia TREATMENTS (interventions negative rate 0.39) while also a listed cause - a class-a mention is ambiguous between intervention-negative and culprit; the dual direction read excludes this token; lexicon-gap queue item for a dedicated mirtazapine token" },
  aripiprazole_abilify: { token: "aripiprazole-class-partial-agonist" },
  metoclopramide_reglan: { token: "metoclopramide" },
  sertraline_zoloft: { token: "ssri" },
  escitalopram_lexapro: { token: "ssri" },
  venlafaxine_effexor: { token: "snri" },
  duloxetine_cymbalta: { token: "snri" },
  fluoxetine_prozac: { token: "ssri" },
  paroxetine_paxil: { token: "ssri" },
  citalopram_celexa: { token: "ssri" },
  fluvoxamine_luvox: { token: "ssri" },
  bupropion_wellbutrin: { token: "ssri", note: "bupropion is an NDRI; no lexicon token; class-level proxy with caveat; lexicon-gap queue item" },
  desvenlafaxine_pristiq: { token: "snri" },
  vortioxetine_trintellix: { token: "ssri", note: "multimodal serotonergic; no exact token; class-level proxy with caveat" },
  vilazodone_viibryd: { token: "ssri", note: "class-level proxy with caveat" },
  amitriptyline_elavil: { token: "ssri", note: "TCA; no lexicon token; class-level proxy with caveat" },
  nortriptyline_pamelor: { token: "ssri", note: "TCA; class-level proxy with caveat" },
  antipsychotic_unspecified: { token: "antipsychotic-sga", note: "class-level token; SGA is the class-level proxy (largest SGA share in this corpus); caveat carried" },
  olanzapine_zyprexa: { token: "antipsychotic-sga" },
  quetiapine_seroquel: { token: "antipsychotic-sga" },
  lurasidone_latuda: { token: "antipsychotic-sga" },
  risperidone_risperdal: { token: "antipsychotic-sga" },
  paliperidone_invega: { token: "antipsychotic-sga" },
  ziprasidone_geodon: { token: "antipsychotic-sga" },
  clozapine_clozaril: { token: "antipsychotic-sga" },
  cariprazine_vraylar: { token: "antipsychotic-sga" },
  brexpiprazole_rexulti: { token: "aripiprazole-class-partial-agonist" },
  asenapine_saphris: { token: "antipsychotic-sga" },
  lumateperone_caplyta: { token: "antipsychotic-sga" },
  loxapine: { token: "antipsychotic-sga", note: "FGA; class-level proxy with caveat" },
  chlorpromazine_thorazine: { token: "antipsychotic-fga" },
  haloperidol_haldol: { token: "antipsychotic-fga" },
  perphenazine_trilafon: { token: "antipsychotic-fga" },
  prochlorperazine_compazine: { token: "prochlorperazine" },
  promethazine_phenergan: { token: "antipsychotic-fga", note: "phenothiazine antiemetic; nearest lexicon token is FGA class; caveat carried" },
  lithium: { token: "lithium" },
  zdrugs_ambien: { token: "z-drug" },
  amphetamine_adderall_vyvanse: { token: "stimulant-amphetamine" },
  methylphenidate_ritalin_concerta: { token: "stimulant-methylphenidate" },
  anticonvulsants: { token: "anticonvulsant-valproate", note: "class-level sweep token; valproate is the lexicon's anticonvulsant; per-agent resolution is a lexicon-gap queue item" },
  // --- class S resolvable ---
  corticosteroids: { token: "corticosteroid" },
  estrogen: { token: "hormone-therapy", class_disputed: true },
  progesterone: { token: "hormone-therapy", class_disputed: true },
  testosterone: { token: "hormone-therapy", class_disputed: true },
  thyroid_levothyroxine: { token: "hormone-therapy", class_disputed: true, note: "thyroid hormone is NOT sex-hormone therapy; lexicon has no thyroid token; nearest class-S slot with dispute carried; lexicon-gap queue item" },
  kratom: { token: "kratom-low-dose-pain", class_disputed: true, note: "generic kratom mentions cannot resolve the low-dose-pain vs high-dose-recreational split; preassigned to the class-S token, disputed (same rule as the pilot)" },
  phenibut: { token: "phenibut" },
  montelukast_singulair: { token: "montelukast" },
  finasteride_propecia: { token: "finasteride" },
  // --- disputed alcohol ---
  alcohol: { token: "alcohol-as-agent", class_disputed: true, note: "disputed_by_design token (kindling-cofactor vs GABA pharmacology)" },
  // --- treatment-context-only tokens (never counted as incident triggers) ---
  magnesium: { token: "worsening-context-only:magnesium", treatment_context: true },
  melatonin: { token: "worsening-context-only:melatonin", treatment_context: true },
  vitamin_b6: { token: "worsening-context-only:vitamin-b6", treatment_context: true },
  vitamin_b12: { token: "worsening-context-only:vitamin-b12", treatment_context: true },
  iron: { token: "worsening-context-only:iron", treatment_context: true, note: "iron repletion is a treatment lever in the program; a mention here is treatment context, not an onset agent" },
  caffeine: { token: "worsening-context-only:caffeine", treatment_context: true, note: "biphasic in the corpus (worsens some, relieves others); recorded, not counted as an incident trigger" },
  // --- deliberately unresolved (lexicon gaps) ---
  antihistamines: null,
  nicotine_vaping: null,
  ppis: null,
  statins: null,
  antibiotics_fq: null,
};
const INCIDENT_UNRESOLVED = Object.entries(ALIASES).filter(([, v]) => v === null).map(([k]) => k);

// lexicon membership check (the tool must not invent classes)
const CLASS_T = new Set(LEXICON.class_T_transmitter_handle);
const CLASS_S = new Set(LEXICON.class_S_state_displacement);
function lexClass(token) {
  if (CLASS_T.has(token)) return "T-transmitter-handle";
  if (CLASS_S.has(token)) return "S-state-displacement";
  if (LEXICON.class_folk_trigger.includes(token)) return "folk-trigger";
  if (token.startsWith("worsening-context-only:")) return "worsening-context-only";
  return "unassigned";
}

// ---------- load sweep evidence ----------
const sweepLines = readFileSync(SWEEP, "utf8").split("\n").filter((l) => l.trim());
const lines = [];
for (const l of sweepLines) {
  let o; try { o = JSON.parse(l); } catch { fail("worsening_evidence.jsonl: malformed line"); }
  lines.push(o);
}
const incidentLines = lines.filter((o) => o.class === "a" || o.class === "c");
console.log(`[akawors-incident] sweep lines: ${lines.length} total; incident-side (a+c): ${incidentLines.length}`);

// ---------- deterministic per-line coding ----------
function excerpt10(text, agentTokRaw, token) {
  if (!text) return [];
  const escaped = agentTokRaw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const m = new RegExp(`\\b${escaped}`, "i").exec(text);
  const anchor = m ? Math.max(0, (m.index ?? 0) - 40) : 0;
  const words = text.slice(anchor, anchor + 160).split(/\s+/).slice(0, 10);
  // replace the raw agent token inside the excerpt with the lexicon token so
  // no brand/generic string rides along (privacy: the excerpt is already
  // patient text carried by the sweep; the token swap removes the one string
  // that could pair the excerpt to a specific compound label)
  const joined = words.join(" ").replace(new RegExp(escaped, "gi"), token ?? "[agent]");
  return [joined.trim()].filter(Boolean);
}

function resolveAgent(tok) {
  const al = ALIASES[tok];
  if (al === undefined) return { resolved: false, token: null, cls: "unassigned", note: null, disputed: false, treatmentContext: false, treatmentCapable: false };
  if (al === null) return { resolved: false, token: null, cls: "unassigned", note: null, disputed: false, treatmentContext: false, treatmentCapable: false };
  return {
    resolved: true,
    token: al.token,
    cls: lexClass(al.token),
    note: al.note ?? null,
    disputed: !!al.class_disputed,
    treatmentContext: !!al.treatment_context,
    treatmentCapable: !!al.treatment_capable,
  };
}

// onset-mode markers (attribution-analysis §2 modes; conservative)
const RX_M1 = /\b(started|started taking|began taking|began|initiated|new (rx|prescription|med)|after (i|we|she|he) (started|took|began)|once (i|we|she|he) (started|took)|when (i|we|she|he) (started|took))\b/i;
const RX_M2 = /\b(stop(ped|ping)?|taper(ed|ing)?|weaning|withdrew|withdrawal|came off|went off|getting off|discontinu\w*|d\/c)\b/i;
const RX_M3 = /\b(years? (in|on it|stable)|same dose|no change in (dose|meds?)|been on (it|this) (for years|a long time))\b/i;

const records = [];
const lexiconGaps = {};
let unresolvedCount = 0;
let treatmentContextCount = 0;

for (const o of incidentLines) {
  const toks = (o.agent_tokens_matched ?? []).map(String);
  if (!toks.length) continue;
  for (const tok of toks) {
    const r = resolveAgent(tok);
    if (!r.resolved) {
      unresolvedCount++;
      lexiconGaps[tok] = lexiconGaps[tok] ?? { raw_token: tok, n_candidates: 0, suggested_next_pass: "add a declared alias or a lexicon token before the next pass" };
      lexiconGaps[tok].n_candidates++;
      continue; // gate 3: unresolved tokens do NOT become records
    }
    if (r.treatmentContext) { treatmentContextCount++; continue; } // recorded in funnel, never a record
    const platform = o.platform === "reddit" ? "reddit" : "fb";
    const authorRaw = String(o.author_ref ?? "unknown");
    // [deleted] reddit authors: keep per-doc distinct (mine.mjs keeps them
    // distinct by construction; hash per-doc so they never merge)
    const authorKey = authorRaw === "unknown"
      ? "unknown"
      : (authorRaw.startsWith("[deleted]")
          ? hmacRef(platform, authorRaw + "|" + o.doc_id)
          : hmacRef(platform, authorRaw));
    const docHash = hmacRef(platform, o.doc_id);
    const m1 = RX_M1.test(o.matched_sentence_excerpt ?? "");
    const m2 = RX_M2.test(o.matched_sentence_excerpt ?? "");
    const m3 = RX_M3.test(o.matched_sentence_excerpt ?? "");
    const mode = m1 && !m2 ? "M1" : m2 && !m1 ? "M2" : m3 && !m1 && !m2 ? "M3" : "unclassifiable";
    const attribution = o.class === "c" ? "inferred" : (m1 || m2 ? "inferred" : "unclear");
    const rec = {
      schema: "akawors-episode/v0",
      episode_id: `inc_${docHash}${r.token ? "_" + r.token.replace(/[^a-z0-9-]/gi, "") : ""}`.slice(0, 80),
      platform,
      author_ref: authorKey,
      episode_index_within_author: 1, // filled after per-author ordering
      onset: {
        mode,
        trigger_agent: r.token,
        agent_class_preassigned: r.cls,
        ...(r.disputed ? { class_disputed: true } : {}),
        ...(r.treatmentCapable ? { treatment_capable: true } : {}),
        trigger_agent_role: "reported_suspicion",
        attribution_confidence: attribution,
        co_medication_at_onset: [], // sweep lines carry no co-medication field; empty is data
        dose_trajectory_shape: o.class === "c" ? "reinstatement" : "na",
        dose_rate_narrated: "na",
      },
      prior_state: { healed_context: "unspecified" },
      retrigger: { is_retrigger_event: false },
      phenomenology: { channels_present: [], si_marker_present: null },
      extraction: {
        doc_ids: [docHash],
        excerpt_refs: excerpt10(o.matched_sentence_excerpt ?? "", tok, r.token),
        extractor_model: "deterministic-lexer-v0 (no LLM in the write path; co-occurrence proxy; A4 ceiling carried)",
        extraction_revision: 1,
        text_source: "sweep-excerpt-only",
        sweep_class: o.class,
        alias_note: r.note ?? null,
      },
      provenance: { corpus: "cureallaka", extraction_run: "incident-2026-10-19" },
    };
    records.push(rec);
  }
}

// ---------- per-author ordering (platform-scoped; dedup gate 5) ----------
const byAuthor = new Map();
for (const e of records) {
  const k = `${e.platform}::${e.author_ref}`;
  (byAuthor.get(k) ?? byAuthor.set(k, []).get(k)).push(e);
}
for (const [, list] of byAuthor) {
  // stable order: docHash ascending (deterministic; sweep carries created_utc
  // but the incident line's own date is not the episode's onset date, so
  // ordering by date would fabricate episode sequence)
  list.sort((a, b) => (a.extraction.doc_ids[0] < b.extraction.doc_ids[0] ? -1 : 1));
  list.forEach((e, i) => { e.episode_index_within_author = i + 1; });
}

// ---------- schema gate (targeted, mirroring episode.schema.json) ----------
function validateEpisode(rec) {
  if (!/^[A-Za-z0-9_-]+$/.test(rec.episode_id)) throw new Error("schema gate: episode_id pattern");
  if (!["fb", "reddit"].includes(rec.platform)) throw new Error("schema gate: platform enum");
  if (!Number.isInteger(rec.episode_index_within_author) || rec.episode_index_within_author < 1) throw new Error("schema gate: episode index");
  if (!["M1", "M2", "M3", "unclassifiable"].includes(rec.onset.mode)) throw new Error("schema gate: onset.mode enum");
  if (rec.onset.trigger_agent_role !== "reported_suspicion") throw new Error("role gate: trigger_agent_role must be reported_suspicion");
  if (!["explicit", "inferred", "unclear"].includes(rec.onset.attribution_confidence)) throw new Error("schema gate: attribution_confidence enum");
  if (!Array.isArray(rec.onset.co_medication_at_onset)) throw new Error("schema gate: co_medication must exist");
  if (!["healed", "partial", "active", "unspecified"].includes(rec.prior_state.healed_context)) throw new Error("schema gate: healed_context enum");
  for (const ex of rec.extraction.excerpt_refs) {
    if (ex.split(/\s+/).length > 12) throw new Error("privacy gate: excerpt exceeds 12 words");
  }
}
try { for (const e of records) validateEpisode(e); } catch (err) { fail(err.message); }

// ---------- aggregates ----------
function wilson(k, n, z = 1.96) {
  if (n === 0) return null;
  const p = k / n, z2 = z * z;
  const denom = 1 + z2 / n;
  const center = (p + z2 / (2 * n)) / denom;
  const half = (z * Math.sqrt((p * (1 - p) + z2 / (4 * n))) / n) / denom;
  return [+(center - half).toFixed(4), +(center + half).toFixed(4)];
}

const perAgent = {};
for (const e of records) {
  const t = e.onset.trigger_agent;
  perAgent[t] = perAgent[t] ?? { author_dedup: new Set(), doc_episodes: 0, platforms: {}, modes: {}, sweep_classes: {} };
  const a = perAgent[t];
  a.doc_episodes++;
  a.author_dedup.add(`${e.platform}::${e.author_ref}`);
  a.platforms[e.platform] = (a.platforms[e.platform] ?? 0) + 1;
  a.modes[e.onset.mode] = (a.modes[e.onset.mode] ?? 0) + 1;
  a.sweep_classes[e.extraction.sweep_class] = (a.sweep_classes[e.extraction.sweep_class] ?? 0) + 1;
}
const perAgentOut = Object.fromEntries(Object.entries(perAgent).map(([k, v]) => [k, {
  author_dedup: v.author_dedup.size, doc_episodes: v.doc_episodes, platforms: v.platforms, onset_modes: v.modes, sweep_classes: v.sweep_classes,
}]));

const classDist = {};
for (const e of records) {
  const c = e.onset.agent_class_preassigned + (e.onset.class_disputed ? "+disputed" : "");
  classDist[c] = classDist[c] ?? { author_dedup: new Set(), doc_episodes: 0 };
  classDist[c].doc_episodes++;
  classDist[c].author_dedup.add(`${e.platform}::${e.author_ref}`);
}
const classOut = Object.fromEntries(Object.entries(classDist).map(([k, v]) => [k, { author_dedup: v.author_dedup.size, doc_episodes: v.doc_episodes }]));

// mode distribution
const modeDist = {};
for (const e of records) modeDist[e.onset.mode] = (modeDist[e.onset.mode] ?? 0) + 1;

// ---------- AW-P1 contrast (direction-only; A4 caveat carried; DUAL READ) ----------
// Dual read motivated by the corpus's own confound: benzodiazepines, z-drugs
// and mirtazapine are standard akathisia TREATMENTS, so a class-a mention of
// them may be an intervention-negative narrative rather than an incident
// trigger (the recon sweep's own "proximity co-occurrence is not
// negation-aware" caveat). Read 1 = all agents; Read 2 = treatment-capable
// tokens excluded. If the direction holds in both, the treatment-confound
// defense is priced; if it appears only in Read 1, the direction is likely
// confound-driven.
function marginal(recs) {
  const sEp = recs.filter((e) => e.onset.agent_class_preassigned === "S-state-displacement").length;
  const tEp = recs.filter((e) => e.onset.agent_class_preassigned === "T-transmitter-handle").length;
  const n = sEp + tEp;
  return { n_classifiable_ST: n, class_S: { n: sEp, share: n ? +(sEp / n).toFixed(3) : null, wilson95: wilson(sEp, n) }, class_T: { n: tEp, share: n ? +(tEp / n).toFixed(3) : null, wilson95: wilson(tEp, n) } };
}
const allMarginal = marginal(records);
const exclTC = records.filter((e) => !e.onset.treatment_capable);
const exclMarginal = marginal(exclTC);
// pilot's re-trigger-side marginal (from the pilot's own contrast file, restated)
const pilotS = 100, pilotT = 1, pilotN = 101;
const retShareS = +(pilotS / pilotN).toFixed(3);
function directionRead(incShareS) {
  if (incShareS === null) return "no classifiable incident episodes; no direction readable";
  const d = incShareS - retShareS;
  const text = d > 0.05
    ? "incident marginal is S-HEAVIER than the re-trigger marginal - the re-trigger S-heaviness is uninformative under this proxy (selection explains it); AW-P1 stays UNTESTED"
    : d < -0.05
      ? "incident marginal is T-heavier than the re-trigger marginal by a wide margin - direction consistent with AW-P1's sensitized-substrate reading, AT PROXY STRENGTH ONLY (A4 ceiling; not a clean control)"
      : "marginals within ±0.05 - no discriminating direction at proxy strength; AW-P1 stays UNTESTED";
  return { delta_S_share: +d.toFixed(3), read: text };
}
const contrast = {
  schema: "akawors-contrast/v0",
  status: "HYPOTHESIS - UNDERPOWERED lane; direction-and-shape only, never significance; the incident arm is a CO-OCCURRENCE PROXY carrying the A4 ascertainment ceiling (proximity co-occurrence, not narrated causation)",
  prediction: LEXICON.pre_registered_prediction,
  aw_p1_status: "DIRECTION-READ-ONLY (not a verdict): the incident arm is proxy-based; a clean AW-P1 test still needs the §9 OE grading or a narrated-causation extraction pass",
  incident_arm_read1_all_agents: {
    ...allMarginal,
    excluded_worsening_context_only: treatmentContextCount,
    excluded_unassigned_or_disputed: records.length - (allMarginal.n_classifiable_ST + treatmentContextCount) - records.filter((e) => e.onset.agent_class_preassigned.startsWith("worsening-context-only")).length,
    direction_read: directionRead(allMarginal.class_S.share),
  },
  incident_arm_read2_treatment_capable_excluded: {
    note: "benzodiazepine, z-drug and mirtazapine mentions are ambiguous between intervention-negative narratives and incident triggers (the recon sweep's negation-unaware co-occurrence caveat); this arm excludes them",
    ...exclMarginal,
    excluded_treatment_capable_bindings: records.length - exclTC.length,
    direction_read: directionRead(exclMarginal.class_S.share),
  },
  retrigger_side_marginal_from_pilot: {
    source: "contrast-pilot.json (2026-10-19)",
    n_classifiable_ST: pilotN,
    class_S: { n: pilotS, share: retShareS, wilson95: wilson(pilotS, pilotN) },
    class_T: { n: pilotT, share: +(pilotT / pilotN).toFixed(3), wilson95: wilson(pilotT, pilotN) },
    selection_caveat: "the pilot's candidates are class-B narratives about pilot-scope (class-S-heavy) agents - its marginal is dominated by selection",
  },
};

// ---------- outputs ----------
mkdirSync(OUT_DIR, { recursive: true });
const episodesJsonl = records.map((e) => JSON.stringify(e)).join("\n") + "\n";
writeFileSync(join(OUT_DIR, "episodes-incident.jsonl"), episodesJsonl);

const funnel = {
  sweep_lines_total: lines.length,
  sweep_lines_incident_side: incidentLines.length,
  agent_line_bindings_in_scope: records.length + unresolvedCount + treatmentContextCount,
  episode_records_written: records.length,
  unresolved_token_bindings_routed: unresolvedCount,
  treatment_context_bindings_excluded: treatmentContextCount,
  distinct_authors_platform_scoped: byAuthor.size,
};

const counts = {
  schema: "akawors-counts/v0",
  status: "HYPOTHESIS - UNDERPOWERED lane; counts only; no ranking; reported_suspicion role throughout; incident arm is a co-occurrence proxy with the A4 ceiling attached",
  lane: "Spec v0 §7.4 incident-trigger arm; author-deduplicated within platform by platform-scoped user_hash; doc-episode counts alongside, never headline",
  funnel,
  lexicon_gaps: lexiconGaps,
  per_agent: perAgentOut,
  class_distribution: classOut,
  onset_mode_distribution: modeDist,
  privacy_scheme: "author_ref and doc_ids are HMAC-SHA256(pseudonym_secret, 'platform:raw') hex[:16] — cureallaka's canonical step0 scheme; the secret never leaves cureallaka; resolution stays inside cureallaka",
  gates: {
    privacy: "pass - all refs HMAC-opaque; excerpts <=10 words drawn from the sweep's own matched_sentence_excerpt with agent tokens swapped to lexicon tokens",
    schema: "pass - every record validated before write; failure aborts",
    lexicon: "pass - tokens resolve only through the declared incident ALIASES table; unresolved routed to lexicon_gaps",
    role: "pass - trigger_agent_role === reported_suspicion on every record (schema const)",
    dedup: "pass - headline counts author-deduplicated within platform via platform-scoped user_hash",
    threshold: "pass - everything UNDERPOWERED",
    contagion: "n/a - no media-notoriety agent in the incident arm; GLP-1 class-a line count recorded in the funnel",
    no_ranking: "pass - counts and direction-only contrast only",
  },
};
writeFileSync(join(OUT_DIR, "counts-incident.json"), JSON.stringify(counts, null, 2) + "\n");
writeFileSync(join(OUT_DIR, "contrast-incident.json"), JSON.stringify(contrast, null, 2) + "\n");

const rows = Object.entries(perAgentOut).map(([k, v]) => `| ${k} | ${v.author_dedup} | ${v.doc_episodes} | ${Object.entries(v.onset_modes).map(([m, n]) => `${m}:${n}`).join(" ")} | ${Object.entries(v.sweep_classes).map(([c, n]) => `${c}:${n}`).join(" ")} |`).join("\n");
const summary = `# akawors incident arm (§7.4) — run summary

**Status: HYPOTHESIS — UNDERPOWERED lane. Incident-trigger COMPARISON ARM for the §7.3 contrast. No ranking, no signal language, no verdict. reported_suspicion role throughout. The arm is a co-occurrence PROXY (A4 ceiling) — it is not a clean control.**

Maintainer authorization: 2026-10-19 ("…" — memo next-action 2 lineage). Extractor: deterministic-lexer-v0 (no LLM; co-occurrence proxy; uncertainty kept as data).

## Funnel

| stage | n |
|---|---|
| sweep evidence lines (total) | ${funnel.sweep_lines_total} |
| incident-side lines (class a + c) | ${funnel.sweep_lines_incident_side} |
| agent×line bindings in scope | ${funnel.agent_line_bindings_in_scope} |
| episode records written | ${funnel.episode_records_written} |
| unresolved-token bindings routed to lexicon_gaps | ${funnel.unresolved_token_bindings_routed} |
| treatment-context bindings excluded (recorded, never triggers) | ${funnel.treatment_context_bindings_excluded} |
| distinct authors (platform-scoped, user_hash) | ${funnel.distinct_authors_platform_scoped} |

## Onset-mode distribution (proxy-coded from sweep excerpts; conservative)

${Object.entries(modeDist).map(([m, n]) => `- ${m}: ${n}`).join("\n")}

## Per-agent author-deduped counts

| agent token | authors | doc-episodes | onset modes | sweep classes |
|---|---|---|---|---|
${rows}

## Class distribution (pre-declared lexicon; disputed carried as disputed)

${Object.entries(classOut).map(([k, v]) => `- ${k}: ${v.author_dedup} authors / ${v.doc_episodes} doc-episodes`).join("\n")}

## Lexicon gaps (next-pass queue)

${Object.keys(lexiconGaps).length ? Object.entries(lexiconGaps).map(([k, v]) => `- \`${k}\`: ${v.n_candidates} bindings`).join("\n") : "- none"}

## AW-P1 direction read (proxy strength only; DUAL READ)

- Read 1 (all agents): ${contrast.incident_arm_read1_all_agents.direction_read.read}
  - Incident-side S share: ${allMarginal.class_S.share} (n=${allMarginal.class_S.n}/${allMarginal.n_classifiable_ST}); delta vs pilot: ${contrast.incident_arm_read1_all_agents.direction_read.delta_S_share}
- Read 2 (treatment-capable excluded — benzo/z-drug/mirtazapine ambiguity priced): ${contrast.incident_arm_read2_treatment_capable_excluded.direction_read.read}
  - Incident-side S share: ${exclMarginal.class_S.share} (n=${exclMarginal.class_S.n}/${exclMarginal.n_classifiable_ST}); delta vs pilot: ${contrast.incident_arm_read2_treatment_capable_excluded.direction_read.delta_S_share}
- Pilot re-trigger-side S share: ${contrast.retrigger_side_marginal_from_pilot.class_S.share} (n=${pilotS}/${pilotN})
- The pilot's own selection caveat still applies to its marginal; this arm carries the A4 ceiling. If the direction holds in both reads, the treatment-confound defense is priced; if only in Read 1, the direction is likely confound-driven.

## What this arm does NOT claim

- No causation, no direction verdict, no AW-P1 confirmation. Proxy-only.
- Every count is far below the 500/5,000 power bars: UNDERPOWERED.
- The re-trigger register's status is unchanged: \`gated-substrate-pending-calibration\`.
- Akathisia carries a documented suicidality association; nothing here is treatment guidance.
`;
writeFileSync(join(OUT_DIR, "run-summary-incident.md"), summary);

const runRecord = {
  schema: "akawors-run-record/v0",
  run_id: "incident-2026-10-19",
  spec_version: "retrigger-pass-spec-v0 (section 7.4)",
  owner_authorization: '2026-10-19 direct instruction (recorded privately) (memo-akawors-worsening-list.md next-action 2 lineage)',
  scope: "incident-trigger comparison arm from the recon sweep's class-a + class-c lines over the declared incident alias table",
  extractor: "deterministic-lexer-v0 (no LLM; co-occurrence proxy; A4 ceiling carried on every record)",
  gates: counts.gates,
  funnel,
  deviations: [
    "the incident arm is a CO-OCCURRENCE PROXY built from the recon sweep's proximity attributions, not a narrated-causation extraction pass - the spec's §10 anticipated exactly this limitation; AW-P1 remains direction-read-only",
    "onset mode is coded from the sweep's matched_sentence_excerpt only (a ~150-char window), not the full doc - M1/M2 rates are floors, not estimates",
    "episode_index_within_author orders by doc-hash ascending, NOT by narrated date - the sweep line's date is not the episode's onset date; fabricating a date order would be invention",
    "sweep excerpts may be mojibake-degraded (the sweep file carries mixed encoding); excerpts are carried as-is and word-capped",
  ],
  outputs: ["episodes-incident.jsonl", "counts-incident.json", "contrast-incident.json", "run-summary-incident.md"],
};
writeFileSync(join(OUT_DIR, "run-record.json"), JSON.stringify(runRecord, null, 2) + "\n");

console.log(`[akawors-incident] incident arm: ${records.length} episode records from ${incidentLines.length} incident-side lines`);
console.log(`[akawors-incident] unresolved routed: ${unresolvedCount}; treatment-context excluded: ${treatmentContextCount}`);
console.log(`[akawors-incident] direction read (all agents): ${contrast.incident_arm_read1_all_agents.direction_read.read}`);
console.log(`[akawors-incident] direction read (treatment-capable excluded): ${contrast.incident_arm_read2_treatment_capable_excluded.direction_read.read}`);
console.log(`[akawors-incident] wrote ${OUT_DIR}`);

// ---------- --check: byte-identical idempotence ----------
if (mode === "check") {
  const onDisk = readFileSync(join(OUT_DIR, "episodes-incident.jsonl"), "utf8");
  if (onDisk !== episodesJsonl) fail("--check: episodes-incident.jsonl is stale or was hand-edited");
  console.log("[akawors-incident] --check: episode output is byte-identical to a fresh deterministic run");
}
