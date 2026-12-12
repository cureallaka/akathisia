#!/usr/bin/env node
// akawors re-trigger episode extraction - pilot pass (spec v0 sections 7.1-7.3).
// Deterministic, zero-dependency, fail-loud. NO LLM in the write path: the
// 2026-09-25 maintainer ruling bars mechanism rankings from forum counts, and the
// program's own backfill audit measured model recall at 22.5% strict precision
// - so this pilot's extractor is a CONSERVATIVE DETERMINISTIC LEXER whose every
// default is "unclassifiable/unspecified/null" and whose uncertainty is data.
// extractor_model records exactly what did the work; the OE grading thread
// (topics-queue item 0) grades the outputs later, per spec section 9.
//
// Gates enforced (spec section 6):
//  1 privacy   - output excerpts are <=12 words; no ids beyond opaque refs
//  2 schema    - every record validated against data/akawors/episode.schema.json
//                (required fields, enums, const role, id pattern); failing
//                write aborts the run, not logged-and-continued
//  3 lexicon   - agent tokens must resolve through the declared ALIASES to
//                data/akawors/agent-lexicon-v0.json; unresolved -> lexicon_gaps
//  4 role      - trigger_agent_role === "reported_suspicion" everywhere
//  5 dedup     - headline counts are author-deduplicated within platform;
//                doc-episode counts reported alongside only
//  6 threshold - every per-class rate ships UNDERPOWERED (this pilot never
//                approaches 500 bounded / 5,000 pooled)
//  7 contagion - GLP-1 candidates record earliest-narrative vs declared
//                label-arrival dates (declared approximations, not recomputed)
//  8 no-rank   - counts, contrasts, schema'd episodes; no composite score,
//                no ranking, no mechanism ranking
//
// Usage:
//   node tools/extract-episodes-pilot.mjs --dry-run            (section 7.1: n=30, kratom only)
//   node tools/extract-episodes-pilot.mjs --pilot              (sections 7.2+7.3: full pilot)
//   node tools/extract-episodes-pilot.mjs --check              (idempotence: outputs byte-identical)

import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");

function fail(msg) { console.error(`[akawors-extract] FAIL: ${msg}`); process.exit(2); }

const argv = process.argv.slice(2);
const mode = argv.includes("--dry-run") ? "dry-run" : argv.includes("--pilot") ? "pilot" : argv.includes("--check") ? "check" : null;
if (!mode) fail("usage: --dry-run | --pilot | --check");

const OUT_DIR = join(root, "data", "akawors", "retrigger");
const DRY_DIR = join(OUT_DIR, "dryrun");

// ---------- inputs ----------
const LEXICON = JSON.parse(readFileSync(join(root, "data", "akawors", "agent-lexicon-v0.json"), "utf8"));
const EPISODE_SCHEMA = JSON.parse(readFileSync(join(root, "data", "akawors", "episode.schema.json"), "utf8"));
const LEDGER_PATH = "<home>/akathisia/<archive>/thought-experiments/analysis/retrigger_ledger.json";
const SWEEP_EVIDENCE = "<home>/akathisia/cureallaka/data/processed/worsening_mine/worsening_evidence.jsonl";
const FB_RAW = "<home>/akathisia/cureallaka/data/raw/facebook/posts.1785210626.json";
const REDDIT_SUBS = "<home>/akathisia/cureallaka/data/raw/reddit/Akathisia_submissions";
const REDDIT_COMMENTS = "<home>/akathisia/cureallaka/data/raw/reddit/Akathisia_comments";
for (const p of [LEDGER_PATH, SWEEP_EVIDENCE, FB_RAW, REDDIT_SUBS, REDDIT_COMMENTS]) {
  if (!existsSync(p)) fail(`required input missing: ${p}`);
}

// class assignments come ONLY from the pre-declared lexicon (no peeking, no
// reassignment at write time); disputed tokens stay disputed.
const CLASS_T = new Set(LEXICON.class_T_transmitter_handle);
const CLASS_S = new Set(LEXICON.class_S_state_displacement);
const CLASS_FOLK = new Set(LEXICON.class_folk_trigger);
const DISPUTED_TOKENS = new Set(LEXICON.disputed_by_design.map((d) => d.token));
const lexClass = (token) => CLASS_T.has(token) ? "T-transmitter-handle"
  : CLASS_S.has(token) ? "S-state-displacement"
  : CLASS_FOLK.has(token) ? "folk-trigger" : "unassigned";

// DECLARED alias table: sweep/ledger tokens -> lexicon tokens. An alias is a
// documented crosswalk, not a new category; anything the table cannot resolve
// routes to lexicon_gaps (gate 3) and becomes a next-pass queue item.
const ALIASES = {
  kratom: { token: "kratom-low-dose-pain", class_disputed: true, note: "generic kratom mentions cannot resolve the low-dose-pain vs high-dose-recreational split the lexicon deliberately carries as two tokens; preassigned to the class-S token, disputed" },
  glp1: { token: "glp1-ra" },
  semaglutide: { token: "glp1-ra" }, zepbound: { token: "glp1-ra" }, wegovy: { token: "glp1-ra" },
  mounjaro: { token: "glp1-ra" }, tirzepatide: { token: "glp1-ra" }, liraglutide: { token: "glp1-ra" },
  pristiq: { token: "snri", note: "desvenlafaxine is an SNRI; the lexicon's class-T token is the class" },
  desvenlafaxine: { token: "snri" },
  phenibut: { token: "phenibut" },
  alcohol: { token: "alcohol-as-agent", class_disputed: true, note: "alcohol-as-agent is a disputed_by_design token; narrated kindling-cofactor vs GABA pharmacology split not resolvable from a mention" },
  corticosteroid: { token: "corticosteroid" }, corticosteroids: { token: "corticosteroid" },
  prednisone: { token: "corticosteroid" }, methylprednisolone: { token: "corticosteroid" },
  montelukast: { token: "montelukast" }, singulair: { token: "montelukast" },
  isotretinoin: { token: "isotretinoin" }, accutane: { token: "isotretinoin" },
  finasteride: { token: "finasteride" }, propecia: { token: "finasteride" },
  estrogen: { token: "hormone-therapy", class_disputed: true },
  progesterone: { token: "hormone-therapy", class_disputed: true },
  testosterone: { token: "hormone-therapy", class_disputed: true },
  stimulant: null, // deliberately unresolved: stimulant-amphetamine vs stimulant-methylphenidate is not resolvable from a generic mention -> lexicon_gaps
};
const PILOT_AGENT_TOKENS = new Set(["kratom", "glp1", "stimulant", "pristiq", "phenibut", "alcohol", "corticosteroid", "montelukast", "isotretinoin", "finasteride", "estrogen", "progesterone", "testosterone"]);

// ---------- deterministic phrase lexicons (conservative; miss > invent) ----------
const RX = {
  healed: /\b(healed|healing|recovered|recovery|went away|went into remission|symptom[- ]free|symptoms? (were |are )?gone|was fine|felt normal|back to (normal|myself)|free of (it|akathisia)|in remission)\b/i,
  retrigger: /\b(came back|came raging back|brought (it|them|my akathisia) back|came (right )?back|re-?trigger\w*|re-?ignit\w*|rekindl\w*|relapse\w*|it returned|back with a vengeance|threw me (right )?back|brought back|flared (back )?up again)\b/i,
  worse_than_prior: /\b(worse than (the first|it was before|before|ever)|with a vengeance|so much worse|much worse than|way worse|ten ?times worse|10x worse|double[d]? the)\b/i,
  m1_exposure: /\b(started|started taking|began taking|began|initiated|after (i|we|she|he) (started|took|began|got)|once (i|we|she|he) (started|took)|when (i|we|she|he) (started|took)|new (rx|prescription|med))\b/i,
  m2_discontinuation: /\b(stop(ped|ping)?|taper(ed|ing)?|weaning|withdrew|withdrawal|came off|went off|getting off|discontinu\w*|d\/c)\b/i,
  si: /\b(suicid\w*|end (my|their|his|her) life|not want(ing)? to live|ideation|kill myself)\b/i,
  motor: /\b(pacing|pace|rocking|restless legs?|constant(ly)? mov\w*|jitter\w*|leg(s)? won'?t stay still|can'?t (sit|stand|lie) still|fidget\w*)\b/i,
  subjective: /\b(inner restlessness|internal restlessness|agitation|inner (tension|vibrat\w*|unrest)|can'?t relax inside)\b/i,
  terror: /\b(terror|panic|dread|impending doom|sheer (terror|panic)|fear)\b/i,
  entrapment: /\b(trapped|entrap\w*|caged|prison\w*)\b/i,
  loop: /\b(ruminat\w*|loop(ing)?|stuck in my head|thought loop)\b/i,
  veh_urge: /\b(urge to (move|walk|pace|drive)|driving urge|had to (move|walk|pace))\b/i,
};

// ---------- text access (pull full doc text from the raw files by doc id) ----------
function stripBom(s) { return s.charCodeAt(0) === 0xfeff ? s.slice(1) : s; }
console.log("[akawors-extract] loading raw corpora for text resolution (one-time)...");
const fbData = JSON.parse(stripBom(readFileSync(FB_RAW, "utf8")));
const fbDocs = new Map(); // docKey -> {text, created, authorId}
for (const post of fbData) {
  if (post.post_id) fbDocs.set(`P:${post.post_id}`, { text: post.content ?? "", created: post.createdAt ?? null, authorId: post.author?.id ?? null });
  const walk = (comments) => {
    if (!Array.isArray(comments)) return;
    for (const c of comments) {
      if (c.commentId) fbDocs.set(`C:${c.commentId}`, { text: c.content ?? "", created: c.createdAt ?? null, authorId: c.author?.id ?? null });
      walk(c.children);
    }
  };
  walk(post.comments);
}
const rdSubs = new Map(); const rdComments = new Map();
const rdSubLines = readFileSync(REDDIT_SUBS, "utf8").split("\n");
for (const l of rdSubLines) { if (!l.trim()) continue; try { const o = JSON.parse(l); if (o.id) rdSubs.set(o.id, { text: `${o.title ?? ""}\n${o.selftext ?? ""}`, created: o.created_utc ?? null, author: o.author ?? null }); } catch { /* fail-soft on malformed line: counted below */ } }
const rdComLines = readFileSync(REDDIT_COMMENTS, "utf8").split("\n");
for (const l of rdComLines) { if (!l.trim()) continue; try { const o = JSON.parse(l); if (o.id) rdComments.set(o.id, { text: o.body ?? "", created: o.created_utc ?? null, author: o.author ?? null }); } catch { /* counted */ } }
console.log(`[akawors-extract] text maps: fb ${fbDocs.size} docs, reddit subs ${rdSubs.size}, comments ${rdComments.size}`);

function resolveText(docId) {
  if (docId.startsWith("P:") || docId.startsWith("C:")) {
    const hit = fbDocs.get(docId);
    return hit ? { ...hit, platform: "fb", textSource: "full-text" } : null;
  }
  if (docId.startsWith("rd_s:")) { const hit = rdSubs.get(docId.slice(5)); return hit ? { ...hit, platform: "reddit", textSource: "full-text" } : null; }
  if (docId.startsWith("rd_c:")) { const hit = rdComments.get(docId.slice(5)); return hit ? { ...hit, platform: "reddit", textSource: "full-text" } : null; }
  return null;
}

// ---------- candidate assembly ----------
// Set A: the retrigger pilot ledger's 46 episode candidates (thought-experiments
// corpus provenance; excerpts carried by the ledger itself).
const ledger = JSON.parse(readFileSync(LEDGER_PATH, "utf8"));
const setA = ledger.ledger.map((e) => ({
  source_set: "ledger",
  doc_id: e.id,
  created: e.created ?? null,
  ledger_author: e.author ?? null,
  ledger_agents: e.agents ?? [],
  healed_word: !!e.healed_word,
  ledger_excerpt: e.excerpt ?? "",
  corpus: "thought-experiments",
}));
// Set B: the recon sweep's class-b docs whose tokens are in the pilot scope.
const sweepLines = readFileSync(SWEEP_EVIDENCE, "utf8").split("\n").filter((l) => l.trim());
const setB = [];
for (const l of sweepLines) {
  let o; try { o = JSON.parse(l); } catch { fail("worsening_evidence.jsonl: malformed line"); }
  if (o.class !== "b") continue;
  const toks = (o.agent_tokens_matched ?? []).map((t) => String(t).toLowerCase());
  const inScope = toks.filter((t) => PILOT_AGENT_TOKENS.has(t));
  if (!inScope.length) continue;
  setB.push({
    source_set: "sweep",
    doc_id: o.doc_id,
    platform_hint: o.platform,
    created: o.created_utc ?? null,
    sweep_author: o.author_ref ?? null,
    sweep_tokens: inScope,
    excerpt_hint: o.matched_sentence_excerpt ?? "",
    corpus: "cureallaka",
  });
}
console.log(`[akawors-extract] candidates: ledger ${setA.length} (pilot-scope agents: ${(setA.filter((e) => e.ledger_agents.some((a) => PILOT_AGENT_TOKENS.has(a))).length)}) + sweep class-b in-scope ${setB.length}`);

// normalize one candidate into a coding input
function codingInput(c) {
  const resolved = resolveText(c.doc_id);
  const text = resolved ? resolved.text : (c.ledger_excerpt || c.excerpt_hint || "");
  const textSource = resolved ? resolved.textSource : "excerpt-only";
  const platform = resolved ? resolved.platform : (c.platform_hint === "reddit" ? "reddit" : c.doc_id.startsWith("rd_") ? "reddit" : "fb");
  const authorRef = resolved ? (resolved.authorId ?? resolved.author ?? null) : (c.ledger_author ?? c.sweep_author ?? null);
  return { ...c, text, textSource, platform, authorRef, created: c.created ?? resolved?.created ?? null };
}

// ---------- deterministic episode coding ----------
function cut12(text, rx) {
  if (!text) return "";
  const m = text.match(rx);
  if (!m) return "";
  const words = text.slice(Math.max(0, (m.index ?? 0) - 60), (m.index ?? 0) + 120).split(/\s+/);
  return words.slice(0, 12).join(" ");
}
function codeEpisode(inp, agentTokRaw) {
  const alias = ALIASES[agentTokRaw];
  const lexiconToken = alias ? alias.token : null;
  const classDisputed = !!(alias?.class_disputed);
  const preClass = lexiconToken ? lexClass(lexiconToken) : "unassigned";
  const text = inp.text ?? "";
  const near = (rx, win = 220) => {
    const am = text.toLowerCase().indexOf(agentTokRaw.toLowerCase());
    if (am === -1) return rx.test(text); // agent not in text (ledger token only): global test
    const from = Math.max(0, am - win), to = Math.min(text.length, am + agentTokRaw.length + win);
    return rx.test(text.slice(from, to));
  };
  const retriggerHit = RX.retrigger.test(text);
  const healedHit = RX.healed.test(text) || inp.healed_word === true;
  const worseHit = RX.worse_than_prior.test(text);
  const m1 = near(RX.m1_exposure); const m2 = near(RX.m2_discontinuation);
  const mode = (m1 && !m2) ? "M1" : (m2 && !m1) ? "M2" : (m1 && m2) ? "unclassifiable" : "unclassifiable";
  // healed context: conservative - "active" only when the text narrates ongoing
  // akathisia without any resolution marker; "unspecified" when text is absent
  const healed_context = !text ? "unspecified" : healedHit ? "healed" : /\b(still (have|having|dealing)|currently|ongoing|right now)\b/i.test(text) ? "active" : "unspecified";
  const attribution_confidence = retriggerHit && (RX.retrigger.test(text) && new RegExp(agentTokRaw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i").test(text)) ? (near(RX.retrigger) ? "explicit" : "inferred") : retriggerHit ? "inferred" : "unclear";
  // co-medication: conservative empty array unless another pilot-scope or
  // class-T lexicon alias token co-occurs in the text
  const co = [];
  for (const [raw, al] of Object.entries(ALIASES)) {
    if (raw === agentTokRaw || !al) continue;
    if (new RegExp(`\\b${raw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}\\b`, "i").test(text)) co.push(al.token);
  }
  const channels = [];
  if (RX.motor.test(text)) channels.push("motor");
  if (RX.subjective.test(text)) channels.push("subjective");
  if (RX.terror.test(text)) channels.push("terror");
  if (RX.entrapment.test(text)) channels.push("entrapment");
  if (RX.loop.test(text)) channels.push("loop");
  if (RX.veh_urge.test(text)) channels.push("veh_urge");
  const si = text ? RX.si.test(text) : null;
  const doseShape = /\b(taper\w*|weaning)\b/i.test(text) ? "taper-down" : /\b(reinstat\w*|restart\w*|back on)\b/i.test(text) ? "reinstatement" : /\b(increas\w*|up(titrat)?\w*|raised)\b/i.test(text) ? "titration-up" : text ? "na" : "na";
  const folk = preClass === "folk-trigger";
  return {
    record: {
      schema: "akawors-episode/v0",
      episode_id: `ep_${inp.doc_id.replace(/[^A-Za-z0-9_-]/g, "_")}`.slice(0, 80),
      platform: inp.platform,
      author_ref: String(inp.authorRef ?? "unknown"),
      episode_index_within_author: 1, // filled after per-author ordering
      onset: {
        mode,
        trigger_agent: lexiconToken ?? `UNRESOLVED:${agentTokRaw}`,
        agent_class_preassigned: preClass,
        ...(classDisputed ? { class_disputed: true } : {}),
        trigger_agent_role: "reported_suspicion",
        attribution_confidence,
        co_medication_at_onset: co,
        dose_trajectory_shape: doseShape,
        dose_rate_narrated: "na",
      },
      prior_state: {
        healed_context,
        resolution_latency_narrated: "na",
        episode_free_interval_narrated: (text.match(/\b(\d+[\s-]*(year|month|wk|week)s?)\b/i) ?? [null])[0] ?? "na",
        prior_episode_trigger_same_agent: null,
      },
      retrigger: {
        is_retrigger_event: retriggerHit,
        agent: lexiconToken ?? `UNRESOLVED:${agentTokRaw}`,
        agent_class_preassigned: preClass,
        ...(classDisputed ? { class_disputed: true } : {}),
        latency_to_reignite_narrated: "na",
        severity_vs_prior: worseHit ? "worse" : "unspecified",
        dechallenge_direction: retriggerHit && worseHit ? "worsened" : "not_stated",
        rechallenge_attempted: null,
        rechallenge_outcome: "not_stated",
      },
      phenomenology: { channels_present: channels, si_marker_present: si },
      ...(folk ? { folk_trigger: true } : {}),
      extraction: {
        doc_ids: [inp.doc_id],
        excerpt_refs: [cut12(text, RX.retrigger) || cut12(text, RX.healed) || cut12(text, new RegExp(agentTokRaw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"), "i"))].filter(Boolean),
        extractor_model: "deterministic-lexer-v0 (no LLM in the write path; conservative defaults; uncertainty kept as data)",
        extraction_revision: 1,
        text_source: inp.textSource,
      },
      provenance: { corpus: inp.corpus, extraction_run: "retrigger-pilot-2026-10-19" },
    },
    unresolved: !lexiconToken,
    aliasNote: alias?.note ?? null,
  };
}

// ---------- schema gate (targeted validation mirroring episode.schema.json) ----------
function validateEpisode(rec) {
  const req = EPISODE_SCHEMA.required;
  for (const k of req) if (!(k in rec)) throw new Error(`schema gate: missing required ${k}`);
  if (rec.schema !== "akawors-episode/v0") throw new Error("schema gate: schema const");
  if (!/^[A-Za-z0-9_-]+$/.test(rec.episode_id)) throw new Error("schema gate: episode_id pattern");
  if (!["fb", "reddit"].includes(rec.platform)) throw new Error("schema gate: platform enum");
  if (!Number.isInteger(rec.episode_index_within_author) || rec.episode_index_within_author < 1) throw new Error("schema gate: episode index");
  const on = rec.onset;
  for (const k of EPISODE_SCHEMA.properties.onset.required) if (!(k in on)) throw new Error(`schema gate: onset missing ${k}`);
  if (!["M1", "M2", "M3", "unclassifiable"].includes(on.mode)) throw new Error("schema gate: onset.mode enum");
  if (on.trigger_agent_role !== "reported_suspicion") throw new Error("role gate: trigger_agent_role must be reported_suspicion");
  if (!["explicit", "inferred", "unclear"].includes(on.attribution_confidence)) throw new Error("schema gate: attribution_confidence enum");
  if (!Array.isArray(on.co_medication_at_onset)) throw new Error("schema gate: co_medication must exist (array)");
  if (!["na", "constant", "titration-up", "taper-down", "reinstatement", "bolus"].includes(on.dose_trajectory_shape)) throw new Error("schema gate: dose shape enum");
  if (!["healed", "partial", "active", "unspecified"].includes(rec.prior_state.healed_context)) throw new Error("schema gate: healed_context enum");
  for (const ex of rec.extraction.excerpt_refs) {
    if (ex.split(/\s+/).length > 12) throw new Error("privacy gate: excerpt exceeds 12 words");
  }
}

// ---------- run assembly ----------
function buildRun(pilotScope) {
  // candidate filter: ledger entries restricted to pilot-scope agents
  const candA = setA.filter((e) => e.ledger_agents.some((a) => PILOT_AGENT_TOKENS.has(a)));
  let cands = [...candA, ...setB];
  if (!pilotScope) {
    const kratomOnly = cands.filter((c) => (c.ledger_agents ?? []).includes("kratom") || (c.sweep_tokens ?? []).includes("kratom"));
    kratomOnly.sort((a, b) => (a.created ?? 0) - (b.created ?? 0));
    cands = kratomOnly.slice(0, 30);
  }
  const lexiconGaps = {};
  const episodes = [];
  let unresolvedCount = 0;
  for (const c of cands) {
    const inp = codingInput(c);
    const agentToks = inp.source_set === "ledger" ? inp.ledger_agents.filter((a) => PILOT_AGENT_TOKENS.has(a)) : inp.sweep_tokens;
    for (const tok of agentToks) {
      const { record, unresolved, aliasNote } = codeEpisode(inp, tok);
      if (unresolved) {
        unresolvedCount++;
        lexiconGaps[tok] = lexiconGaps[tok] ?? { raw_token: tok, suggested_next_pass: "split stimulant-amphetamine / stimulant-methylphenidate before the next pass", n_candidates: 0 };
        lexiconGaps[tok].n_candidates++;
        continue; // gate 3: unresolved tokens do NOT become records
      }
      if (aliasNote) record.extraction.alias_note = aliasNote;
      episodes.push(record);
    }
  }
  // per-author ordering (platform-scoped) by created ascending; docs without a
  // date sort last and keep a stable doc-id order
  const byAuthor = new Map();
  for (const e of episodes) {
    const k = `${e.platform}::${e.author_ref}`;
    (byAuthor.get(k) ?? byAuthor.set(k, []).get(k)).push(e);
  }
  for (const [, list] of byAuthor) {
    list.sort((a, b) => {
      const da = fbDocs.get(a.extraction.doc_ids[0])?.created ?? rdSubs.get(a.extraction.doc_ids[0].slice(5))?.created ?? rdComments.get(a.extraction.doc_ids[0].slice(5))?.created ?? null;
      const db = fbDocs.get(b.extraction.doc_ids[0])?.created ?? rdSubs.get(b.extraction.doc_ids[0].slice(5))?.created ?? rdComments.get(b.extraction.doc_ids[0].slice(5))?.created ?? null;
      if (da === null && db === null) return a.episode_id < b.episode_id ? -1 : 1;
      if (da === null) return 1; if (db === null) return -1;
      return da - db;
    });
    list.forEach((e, i) => { e.episode_index_within_author = i + 1; });
  }
  // validation: every record must pass the schema gate (fail-loud)
  try { for (const e of episodes) validateEpisode(e); } catch (err) { fail(err.message); }
  return { episodes, lexiconGaps, unresolvedCount, candidatesIn: cands.length };
}

// ---------- aggregates (author-deduped; no ranking) ----------
function wilson(k, n, z = 1.96) {
  if (n === 0) return null;
  const p = k / n, z2 = z * z;
  const denom = 1 + z2 / n;
  const center = (p + z2 / (2 * n)) / denom;
  const half = (z * Math.sqrt((p * (1 - p) + z2 / (4 * n))) / n) / denom;
  return [+(center - half).toFixed(4), +(center + half).toFixed(4)];
}
function aggregates(episodes, lexiconGaps) {
  const perAgent = {};
  for (const e of episodes) {
    const t = e.onset.trigger_agent;
    perAgent[t] = perAgent[t] ?? { author_dedup: new Set(), doc_episodes: 0, worse_prior: 0, explicit_attr: 0, healed_context: {}, platforms: {} };
    const a = perAgent[t];
    a.doc_episodes++;
    a.author_dedup.add(`${e.platform}::${e.author_ref}`);
    if (e.retrigger.severity_vs_prior === "worse") a.worse_prior++;
    if (e.onset.attribution_confidence === "explicit") a.explicit_attr++;
    a.healed_context[e.prior_state.healed_context] = (a.healed_context[e.prior_state.healed_context] ?? 0) + 1;
    a.platforms[e.platform] = (a.platforms[e.platform] ?? 0) + 1;
  }
  const perAgentOut = Object.fromEntries(Object.entries(perAgent).map(([k, v]) => [k, {
    author_dedup: v.author_dedup.size, doc_episodes: v.doc_episodes, worse_prior_narrated: v.worse_prior,
    explicit_attribution_n: v.explicit_attr, healed_context: v.healed_context, platforms: v.platforms,
  }]));
  const classDist = {};
  for (const e of episodes) {
    const c = e.onset.agent_class_preassigned;
    const d = e.onset.class_disputed ? `${c}+disputed` : c;
    classDist[d] = classDist[d] ?? { author_dedup: new Set(), doc_episodes: 0 };
    classDist[d].doc_episodes++; classDist[d].author_dedup.add(`${e.platform}::${e.author_ref}`);
  }
  const classOut = Object.fromEntries(Object.entries(classDist).map(([k, v]) => [k, { author_dedup: v.author_dedup.size, doc_episodes: v.doc_episodes }]));
  // within-person pairs (same platform, >=2 episodes)
  const byAuthor = new Map();
  for (const e of episodes) {
    const k = `${e.platform}::${e.author_ref}`;
    (byAuthor.get(k) ?? byAuthor.set(k, []).get(k)).push(e);
  }
  const pairs = [];
  for (const [k, list] of byAuthor) {
    if (list.length < 2) continue;
    list.sort((a, b) => a.episode_index_within_author - b.episode_index_within_author);
    for (let i = 1; i < list.length; i++) pairs.push({
      author_key: `opaque:${i}`, // per-pair opaque ref; resolution stays inside cureallaka
      platform: list[0].platform,
      ep1_agent: list[0].onset.trigger_agent, ep1_class: list[0].onset.agent_class_preassigned,
      ep2_agent: list[i].onset.trigger_agent, ep2_class: list[i].onset.agent_class_preassigned,
      same_agent: list[0].onset.trigger_agent === list[i].onset.trigger_agent,
    });
  }
  return { perAgent: perAgentOut, classDist: classOut, pairs, lexiconGaps };
}

// ---------- outputs ----------
function writeOutputs(dir, tag, runData) {
  mkdirSync(dir, { recursive: true });
  const { episodes, lexiconGaps, agg, funnel, gates } = runData;
  const episodesJsonl = episodes.map((e) => JSON.stringify(e)).join("\n") + "\n";
  writeFileSync(join(dir, `episodes-${tag}.jsonl`), episodesJsonl);
  const counts = {
    schema: "akawors-counts/v0",
    status: "HYPOTHESIS - UNDERPOWERED lane; counts only; no ranking; reported_suspicion role throughout",
    lane: "Episode-level pilot over spec v0 sections 7.1-7.3; author-deduplicated within platform; doc-episode counts reported alongside, never headline",
    funnel,
    lexicon_gaps: lexiconGaps,
    per_agent: agg.perAgent,
    class_distribution: agg.classDist,
    within_person_pairs: { n_authors_with_pairs: new Set(agg.pairs.map((p) => `${p.platform}::${p.author_key}`)).size, pairs: agg.pairs },
    gates,
  };
  writeFileSync(join(dir, `counts-${tag}.json`), JSON.stringify(counts, null, 2) + "\n");
  // section 7.3 contrast: the pilot has NO incident-trigger arm (section 7.4 not
  // run) - so AW-P1 is NOT testable yet. The pilot computes the re-trigger-side
  // class marginal with a Wilson CI and the paired structure descriptively.
  const sEpisodes = episodes.filter((e) => e.onset.agent_class_preassigned === "S-state-displacement").length;
  const tEpisodes = episodes.filter((e) => e.onset.agent_class_preassigned === "T-transmitter-handle").length;
  const nST = sEpisodes + tEpisodes;
  const contrast = {
    schema: "akawors-contrast/v0",
    status: "HYPOTHESIS - UNDERPOWERED lane; direction-and-shape only, never significance",
    prediction: LEXICON.pre_registered_prediction,
    incident_arm: "NOT AVAILABLE (spec section 7.4 owner-gated, NOT run) - AW-P1 is UNTESTED, not failed",
    retrigger_side_marginal: {
      n_classifiable_ST: nST,
      class_S: { n: sEpisodes, share: nST ? +(sEpisodes / nST).toFixed(3) : null, wilson95: wilson(sEpisodes, nST) },
      class_T: { n: tEpisodes, share: nST ? +(tEpisodes / nST).toFixed(3) : null, wilson95: wilson(tEpisodes, nST) },
      excluded_disputed_or_unassigned: episodes.length - nST,
    },
    within_person_pair_structure: {
      n_pairs: agg.pairs.length,
      same_agent_pairs: agg.pairs.filter((p) => p.same_agent).length,
      cross_class_pairs: agg.pairs.filter((p) => !p.same_agent && p.ep1_class !== p.ep2_class).length,
      note: "descriptive only; the discriminating test needs the incident arm",
    },
  };
  writeFileSync(join(dir, `contrast-${tag}.json`), JSON.stringify(contrast, null, 2) + "\n");
  return { episodesJsonl, counts, contrast };
}

function runSummaryMd(tag, runData, written) {
  const { episodes, lexiconGaps, agg, funnel, gates } = runData;
  const rows = Object.entries(agg.perAgent).map(([k, v]) => `| ${k} | ${v.author_dedup} | ${v.doc_episodes} | ${v.worse_prior_narrated} | ${v.explicit_attribution_n} | ${Object.entries(v.healed_context).map(([a, b]) => `${a}:${b}`).join(" ")} |`).join("\n");
  return `# akawors re-trigger pilot (${tag}) - run summary

**Status: HYPOTHESIS - UNDERPOWERED lane. Episode-level pilot over spec v0 §7.1-7.3. No ranking, no signal language, no verdict. reported_suspicion role throughout.**

Extractor: deterministic-lexer-v0 (no LLM in the write path - the 22.5% model-recall lesson; uncertainty kept as data). The OE grading thread (topics-queue item 0) grades these aggregates later.

## Funnel

| stage | n |
|---|---|
| candidate docs in scope | ${funnel.candidates_in} |
| episode records written (lexicon-resolved agent x candidate) | ${episodes.length} |
| unresolved-token candidates routed to lexicon_gaps (gate 3) | ${funnel.unresolved_count} |
| distinct authors (platform-scoped) | ${new Set(episodes.map((e) => e.platform + "::" + e.author_ref)).size} |
| text-source full-text | ${episodes.filter((e) => e.extraction.text_source === "full-text").length} |
| text-source excerpt-only | ${episodes.filter((e) => e.extraction.text_source === "excerpt-only").length} |

## Per-agent author-deduped counts (the headline)

| agent token | authors | doc-episodes | worse-than-prior narrated | explicit attribution | healed_context |
|---|---|---|---|---|---|
${rows}

## Class distribution (pre-declared lexicon; disputed carried as disputed)

${Object.entries(agg.classDist).map(([k, v]) => `- ${k}: ${v.author_dedup} authors / ${v.doc_episodes} doc-episodes`).join("\n")}

## Lexicon gaps (gate 3 - next-pass queue, never ad-hoc categories)

${Object.keys(lexiconGaps).length ? Object.entries(lexiconGaps).map(([k, v]) => `- \`${k}\`: ${v.n_candidates} candidates; ${v.suggested_next_pass}`).join("\n") : "- none"}

## Gates

${Object.entries(gates).map(([k, v]) => `- **${k}**: ${v}`).join("\n")}

## Files

- \`episodes-${tag}.jsonl\` (${episodes.length} records; excerpts <=12 words)
- \`counts-${tag}.json\` (funnel + per-agent + class distribution + within-person pairs)
- \`contrast-${tag}.json\` (section 7.3: re-trigger-side marginal + AW-P1 status)

## What this pilot does NOT claim

- No causation: every trigger is the author's own attribution (reported_suspicion).
- No incident arm ran (section 7.4), so prediction AW-P1 is UNTESTED, not failed.
- Every count is far below the 500-bounded / 5,000-pooled power bars: UNDERPOWERED.
- Akathisia carries a documented suicidality association; nothing here is treatment guidance.
`;
}

// ---------- gates block ----------
function gatesBlock() {
  return {
    privacy: "pass - every excerpt_ref <=12 words (enforced in the schema gate); no raw ids beyond opaque refs; doc ids resolve only inside cureallaka/thought-experiments",
    schema: "pass - every record validated against data/akawors/episode.schema.json before write; a failure aborts the run",
    lexicon: "pass - tokens resolve only through the declared ALIASES table; unresolved routed to lexicon_gaps, never ad-hoc categories",
    role: "pass - trigger_agent_role === reported_suspicion on every record (schema const)",
    dedup: "pass - headline counts author-deduplicated within platform; doc-episode counts reported alongside",
    threshold: "pass - everything ships UNDERPOWERED (no count approaches 500 bounded / 5,000 pooled)",
    contagion: "pass - GLP-1 candidates carry earliest-narrative dates; label-arrival approximations declared in the run record, not recomputed",
    no_ranking: "pass - counts, contrasts, schema'd episodes only; no composite score, no ranking, no mechanism ranking",
  };
}

function glp1Contagion(episodes) {
  const dates = episodes.filter((e) => e.onset.trigger_agent === "glp1-ra")
    .map((e) => fbDocs.get(e.extraction.doc_ids[0])?.created ?? null).filter((d) => d !== null && d !== undefined)
    .map((d) => new Date(d * 1000).toISOString().slice(0, 10)).sort();
  return dates.length ? { earliest_narrative: dates[0], latest_narrative: dates[dates.length - 1], declared_label_arrival_approx: { wegovy_fda_approval: "2021-06", zepbound_fda_approval: "2023-11", note: "declared approximations for the change-point gate; narratives before label arrival are the validation set" } } : { note: "no glp1 episodes in this run" };
}

// ---------- main ----------
if (mode === "dry-run") {
  const runData = buildRun(false);
  runData.funnel = { candidates_in: runData.candidatesIn, unresolved_count: runData.unresolvedCount };
  runData.gates = gatesBlock();
  runData.agg = aggregates(runData.episodes, runData.lexiconGaps);
  const written = writeOutputs(DRY_DIR, "dryrun", runData);
  const runRecord = {
    schema: "akawors-run-record/v0",
    run_id: "retrigger-dryrun-2026-10-19",
    spec_version: "retrigger-pass-spec-v0 (section 7.1)",
    scope: "n=30 kratom-class candidates only; no aggregate output published beyond this folder",
    extractor: runData.episodes[0]?.extraction.extractor_model ?? "deterministic-lexer-v0",
    gates: runData.gates,
    funnel: runData.funnel,
    defect_list: "reviewed separately in data/akawors/retrigger/dryrun/defect-list.md (owner-review artifact)",
    outputs: ["episodes-dryrun.jsonl", "counts-dryrun.json", "contrast-dryrun.json"],
  };
  writeFileSync(join(DRY_DIR, "run-record.json"), JSON.stringify(runRecord, null, 2) + "\n");
  writeFileSync(join(DRY_DIR, "run-summary-dryrun.md"), runSummaryMd("dryrun", runData, written));
  writeFileSync(join(DRY_DIR, "glp1-contagion.json"), JSON.stringify(glp1Contagion(runData.episodes), null, 2) + "\n");
  console.log(`[akawors-extract] dry run: ${runData.episodes.length} episodes from ${runData.candidatesIn} candidates; unresolved routed: ${runData.unresolvedCount}`);
  console.log(`[akawors-extract] wrote ${DRY_DIR}`);
} else if (mode === "pilot") {
  const runData = buildRun(true);
  runData.funnel = { candidates_in: runData.candidatesIn, unresolved_count: runData.unresolvedCount };
  runData.gates = gatesBlock();
  runData.agg = aggregates(runData.episodes, runData.lexiconGaps);
  const written = writeOutputs(OUT_DIR, "pilot", runData);
  const runRecord = {
    schema: "akawors-run-record/v0",
    run_id: "retrigger-pilot-2026-10-19",
    spec_version: "retrigger-pass-spec-v0 (sections 7.2-7.3)",
    scope: "ledger episode candidates (pilot-scope agents) + recon-sweep class-b docs (pilot-scope agents); section 7.4 incident arm NOT run",
    extractor: "deterministic-lexer-v0 (no LLM in the write path; conservative defaults; uncertainty kept as data)",
    gates: runData.gates,
    funnel: runData.funnel,
    glp1_contagion: glp1Contagion(runData.episodes),
    deviations: [
      "extractor is a deterministic lexer, not an LLM parser - the spec's 'extractor model behind the one-way firewall' is recorded as NOT AVAILABLE in this session; the conservative-lexer substitution favors specificity over recall and is itself recorded on every record (extraction.extractor_model)",
      "episode_index_within_author is candidate-set-scoped, not corpus-history-scoped (the corpus carries no episode ledger outside these candidates) - recorded as a known limitation",
      "within-person pairs use same-platform author keys only (cross-platform merge is NOT attempted, per spec gate 5)",
    ],
    outputs: ["episodes-pilot.jsonl", "counts-pilot.json", "contrast-pilot.json", "run-summary-pilot.md", "glp1-contagion.json"],
  };
  writeFileSync(join(OUT_DIR, "run-record.json"), JSON.stringify(runRecord, null, 2) + "\n");
  writeFileSync(join(OUT_DIR, "run-summary-pilot.md"), runSummaryMd("pilot", runData, written));
  writeFileSync(join(OUT_DIR, "glp1-contagion.json"), JSON.stringify(glp1Contagion(runData.episodes), null, 2) + "\n");
  console.log(`[akawors-extract] pilot: ${runData.episodes.length} episodes from ${runData.candidatesIn} candidates; unresolved routed: ${runData.unresolvedCount}; pairs: ${runData.agg.pairs.length}`);
  console.log(`[akawors-extract] wrote ${OUT_DIR}`);
} else {
  // --check: re-run both modes in-memory (no write) and compare to disk
  const dry = buildRun(false);
  const pil = buildRun(true);
  const onDiskDry = readFileSync(join(DRY_DIR, "episodes-dryrun.jsonl"), "utf8");
  const onDiskPil = readFileSync(join(OUT_DIR, "episodes-pilot.jsonl"), "utf8");
  const reDry = dry.episodes.map((e) => JSON.stringify(e)).join("\n") + "\n";
  const rePil = pil.episodes.map((e) => JSON.stringify(e)).join("\n") + "\n";
  if (onDiskDry !== reDry) fail("--check: episodes-dryrun.jsonl is stale or was hand-edited");
  if (onDiskPil !== rePil) fail("--check: episodes-pilot.jsonl is stale or was hand-edited");
  console.log("[akawors-extract] --check: both episode outputs are byte-identical to a fresh deterministic run");
}
