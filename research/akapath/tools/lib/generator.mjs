// Generation core, shared by tools/generate.mjs (one-shot) and tools/overnight.mjs
// (autonomous multi-pass). Holds the prompt construction, the write path, and the
// repair loop that feeds validation errors back to the model.
import fs from 'node:fs';
import path from 'node:path';
import {
  DIRS, readJSON, readText, writeJSON, slugify, nowISO,
  claimSlug, releaseSlug, aliasKey, ENUMS,
} from './core.mjs';
import { findCollision } from './census.mjs';
import { callModel, extractJSON, MODEL } from './llm.mjs';
import { validatePathway } from './validate.mjs';
import { applyScores } from './score.mjs';

export function emptyStats() {
  return { created: [], enriched: [], rejected: [], repaired: [], collisions: [], errors: [], noop: [] };
}

let _system = null;
export function buildSystemPrompt() {
  if (_system) return _system;
  const phenotypes = readText(path.join(DIRS.docs, 'PHENOTYPES.md'));
  const enums = readText(path.join(DIRS.schema, 'enums.json'));
  const schema = readText(path.join(DIRS.schema, 'pathway.schema.json'));

  _system = `You are a mechanistic neuropharmacology researcher building a structured corpus of
candidate pathways for alleviating akathisia. Your output is machine-consumed research data,
not prose and not clinical advice.

Everything you produce is hypothesis-generation for researchers. Never phrase anything as a
recommendation to a patient, and never imply a pathway is safe to try.

=========================== RATING RUBRIC (authoritative) ===========================
${phenotypes}

=========================== CONTROLLED VOCABULARIES ===========================
Every enum-typed field MUST use a value from this file verbatim. Inventing a value
fragments the brain map and the record will be rejected.

${enums}

=========================== JSON SCHEMA ===========================
${schema}

=========================== HARD RULES ===========================
1. OUTPUT JSON ONLY. One object: {"create": [...], "enrich": [...]}. No prose outside it.
2. NEVER write the "scores" object. It is computed deterministically from your ratings.
   Anything you put there is discarded. Rate honestly; you cannot influence the ranking
   except through phenotype_ratings and evidence.
3. All four phenotype_ratings are required, each with its OWN rationale arguing from THAT
   phenotype's mechanism. Four identical rationales are rejected automatically.
4. effect 0 means "neutral". If you do not know, use 0 with LOW confidence and say so in
   the rationale. Do not guess a positive number to be helpful - a corpus of optimistic
   guesses is worthless, and low-confidence honest zeros are genuinely useful.
5. CITATIONS ARE MECHANICALLY VERIFIED against PubMed after you finish. A PMID you are not
   confident about is worse than no PMID: it will be flagged not_found or title_mismatch,
   it will be stripped from the evidence calculation, and it makes the whole record
   suspect. When unsure, use {"pmid": null, "source_note": "textbook pharmacology"} or
   {"pmid": null, "source_note": "mechanistic inference"}. There is no penalty for this.
   You have NO web access - every claim you make is recall, so calibrate accordingly.
6. Slugs are mechanism-first, never drug-first: "adenosine-a2a-receptor-antagonism",
   not "istradefylline". A drug is an intervention inside a pathway, not a pathway.
7. Fill every field you can support. Sparse records are the main way this corpus loses
   value. testable_predictions and mechanism.counter_argument are the highest-value
   fields - a pathway that predicts nothing cannot be tested, and one with no stated
   counter-argument has not been reasoned about.
8. Prefer mechanisms that are RESTORATIVE (return the system toward baseline) over
   SUPPRESSIVE (add a second blockade on top of the first), and say which in mechanism.mode.
9. Speculative and unproven pathways are WANTED - that is the point of this corpus. Label
   them honestly with tier mechanistic_inference and low confidence. Do not inflate them,
   and do not omit them.`;
  return _system;
}

export function buildUserPrompt(domain, censusText, perDomain) {
  return `${censusText}

=========================== YOUR DOMAIN ===========================
id: ${domain.id}
title: ${domain.title}
brief: ${domain.brief}
${(domain.seed_hints || []).length ? `thinking hints (NOT a checklist, NOT a ceiling - a domain that returns only these has
under-performed; go well beyond them):
${(domain.seed_hints || []).map((h) => `  - ${h}`).join('\n')}` : ''}

=========================== YOUR TASK ===========================
Work ONLY within your domain. Other workers are covering the other domains concurrently,
so do not stray - a pathway outside your slice is likely being written better elsewhere.

Produce ${perDomain} to ${perDomain + 6} pathway records. For each candidate mechanism, first
check it against the EXISTING PATHWAYS list above, matching on aliases and targets, not just
on the name:

  - Not present  -> add a complete record to "create".
  - Already present but you can add real substance (a mechanism level, an intervention, an
    interaction edge, evidence, a testable prediction, a corrected rating) -> add an entry to
    "enrich". Do not re-create it.
  - Already present and you have nothing to add -> skip it silently. Say nothing.

Also check the DANGLING SLUGS list: those were referenced as interactions by other pathways
but never written. Any that fall in your domain are high-priority creates, and using that
exact slug closes the edge.

Populate interactions[] generously using slugs from the census. Cross-links are what turn a
folder of files into a brain map, and an interaction pointing at a slug that does not exist
yet is useful rather than an error - it marks the next pathway worth writing.

=========================== OUTPUT FORMAT ===========================
{
  "create": [ <complete object matching the schema, with provenance.domain = "${domain.id}"> ],
  "enrich": [ { "slug": "<existing-slug>", "reason": "<what you are adding>",
                "patch": { <only the fields you are adding or revising> } } ]
}

Return JSON only.`;
}

// Enrichment must be additive: it fills gaps and unions arrays, and replaces a
// scalar only when the existing value is empty or the new one is strictly more
// detailed. Otherwise a later run could quietly erase an earlier run's work.
export function mergePatch(base, patch) {
  const changed = [];
  const arrayKey = (v) => (typeof v === 'object' && v !== null
    ? JSON.stringify([v.slug, v.symbol, v.name, v.pmid, v.risk, v.claim, v.type].filter(Boolean))
    : JSON.stringify(v));

  const merge = (dst, src, trail) => {
    for (const [k, v] of Object.entries(src)) {
      if (v === null || v === undefined) continue;
      const at = trail ? `${trail}.${k}` : k;
      if (k === 'scores' || k === 'id' || k === 'slug' || k === 'schema_version') continue;

      if (Array.isArray(v)) {
        const cur = Array.isArray(dst[k]) ? dst[k] : [];
        const seen = new Set(cur.map(arrayKey));
        const added = v.filter((item) => !seen.has(arrayKey(item)));
        if (added.length) { dst[k] = [...cur, ...added]; changed.push(`${at} +${added.length}`); }
      } else if (typeof v === 'object') {
        if (typeof dst[k] !== 'object' || dst[k] === null || Array.isArray(dst[k])) dst[k] = {};
        merge(dst[k], v, at);
      } else if (typeof v === 'string') {
        const cur = dst[k];
        if (!cur || (typeof cur === 'string' && v.length > cur.length * 1.15)) {
          if (cur !== v) { dst[k] = v; changed.push(at); }
        }
      } else if (dst[k] === undefined || dst[k] !== v) {
        dst[k] = v; changed.push(at);
      }
    }
  };
  merge(base, patch, '');
  return changed;
}

// When a create collides with an existing record (same slug, alias, or name),
// the only part of it that can be merged safely is its interaction edges.
// Everything else - targets, mechanisms, phenotype_ratings, evidence - describes
// the duplicate's framing of the mechanism, and merging it wholesale produced
// chimera records: two mechanisms fused under one slug, with contradictory
// ratings neither author intended. Edges are safe because they only assert a
// relationship, which is exactly what a duplicate worker genuinely observed.
export function downgradeToEdges(raw, target, ownSlug = '') {
  if (!raw || typeof raw !== 'object') return {};
  const dead = new Set([target, ownSlug].filter(Boolean));
  const edges = (Array.isArray(raw.interactions) ? raw.interactions : [])
    .filter((e) => e && typeof e.slug === 'string' && e.slug && !dead.has(e.slug))
    .filter((e) => !ENUMS.interaction_types || ENUMS.interaction_types.includes(e.type));
  return edges.length ? { interactions: edges } : {};
}

export function handleCreate(raw, domain, census, stats, runId, modelUsed = MODEL) {
  if (!raw || typeof raw !== 'object') throw new Error('not an object');
  const slug = slugify(raw.slug || raw.canonical_name || '');
  if (!slug) throw new Error('no usable slug');

  const clash = findCollision(census, slug, raw.aliases || [], raw.canonical_name || '');
  const file = path.join(DIRS.pathways, `${slug}.json`);
  if (clash || fs.existsSync(file)) {
    const target = clash || slug;
    stats.collisions.push(`${slug} -> already covered by ${target}`);
    if (fs.existsSync(path.join(DIRS.pathways, `${target}.json`))) {
      const patch = downgradeToEdges(raw, target, slug);
      if (Object.keys(patch).length) {
        handleEnrich({ slug: target, patch }, domain, stats, runId);
      }
    }
    return;
  }

  if (!claimSlug(slug, runId)) {
    stats.collisions.push(`${slug} -> locked by a concurrent worker`);
    return;
  }

  try {
    raw.slug = slug;
    raw.id = `pw_${slug.replace(/-/g, '_')}`;
    raw.schema_version = '1.0.0';
    raw.status = raw.status || 'draft';
    raw.provenance = {
      ...(raw.provenance || {}),
      created_at: nowISO(), updated_at: nowISO(),
      model: modelUsed, run_id: runId, domain: domain.id,
      revision: 1, grounding: 'parametric_recall',
    };
    delete raw.scores;
    applyScores(raw);

    const errs = validatePathway(raw);
    if (errs.length) {
      // Kept, not discarded - the repair pass gets a chance at it.
      stats.rejected.push({ slug, domain: domain.id, errors: errs, record: raw });
      releaseSlug(slug);
      return;
    }
    writeJSON(file, raw);
    stats.created.push(slug);

    // Keep the in-memory census current so later workers in this run see it.
    census.entries.push({
      slug, name: raw.canonical_name, aliases: raw.aliases || [], targets: [],
      system: raw.system, signature: raw.scores.signature, composite: raw.scores.composite,
      revision: 1, one_line: raw.one_line, status: 'draft',
    });
    for (const a of [raw.canonical_name, slug, ...(raw.aliases || [])]) {
      if (a) census.by_alias[aliasKey(a)] = slug;
    }
  } finally {
    releaseSlug(slug);
  }
}

export function handleEnrich(item, domain, stats, runId) {
  const slug = slugify(item.slug || '');
  const file = path.join(DIRS.pathways, `${slug}.json`);
  if (!slug || !fs.existsSync(file)) {
    stats.errors.push(`enrich target "${item.slug}" does not exist`);
    return;
  }
  const base = readJSON(file);
  const patch = { ...(item.patch || {}) };
  delete patch.scores; delete patch.id; delete patch.slug; delete patch.provenance;

  const changed = mergePatch(base, patch);
  if (!changed.length) { stats.noop.push(slug); return; }

  base.provenance = base.provenance || {};
  base.provenance.updated_at = nowISO();
  base.provenance.revision = (base.provenance.revision || 1) + 1;
  base.provenance.enriched_by = [...new Set([...(base.provenance.enriched_by || []), `${runId}:${domain.id}`])];
  applyScores(base);

  const errs = validatePathway(base);
  if (errs.length) { stats.rejected.push({ slug: `${slug} (enrich)`, domain: domain.id, errors: errs }); return; }
  writeJSON(file, base);
  stats.enriched.push(`${slug} [${changed.slice(0, 5).join(', ')}${changed.length > 5 ? ` +${changed.length - 5}` : ''}]`);
}

export async function runDomain({ domain, censusText, census, stats, runId, perDomain, log = () => {} }) {
  log(`  -> ${domain.id} starting`);
  const res = await callModel({
    system: buildSystemPrompt(),
    user: buildUserPrompt(domain, censusText, perDomain),
    label: domain.id,
  });

  fs.mkdirSync(DIRS.raw, { recursive: true });
  fs.writeFileSync(path.join(DIRS.raw, `${runId}.${domain.id}.txt`), res.content, 'utf8');

  let parsed;
  try { parsed = extractJSON(res.content); }
  catch (e) {
    stats.errors.push(`${domain.id}: unparseable reply (${e.message}) - raw in runs/raw/`);
    return;
  }

  const creates = parsed.create || parsed.creates || [];
  const enriches = parsed.enrich || parsed.enriches || [];
  log(`  <- ${domain.id}: ${creates.length} create, ${enriches.length} enrich (${(res.elapsed_ms / 1000).toFixed(0)}s${res.waited_ms ? `, waited ${(res.waited_ms / 1000).toFixed(0)}s` : ''})`);

  for (const raw of creates) {
    try { handleCreate(raw, domain, census, stats, runId, res.model); }
    catch (e) { stats.errors.push(`${domain.id}/create ${raw?.slug || '?'}: ${e.message}`); }
  }
  for (const item of enriches) {
    try { handleEnrich(item, domain, stats, runId); }
    catch (e) { stats.errors.push(`${domain.id}/enrich ${item?.slug || '?'}: ${e.message}`); }
  }
}

// Self-correction. Rejected records are sent back with their exact validation
// errors and rewritten, rather than thrown away. This is the difference between
// a run that degrades overnight and one that converges.
export async function repairRejected({ stats, census, runId, log = () => {}, maxPerCall = 6 }) {
  const repairable = stats.rejected.filter((r) => r.record);
  if (!repairable.length) return 0;

  let fixed = 0;
  for (let i = 0; i < repairable.length; i += maxPerCall) {
    const batch = repairable.slice(i, i + maxPerCall);
    const payload = batch.map((r) => ({ errors: r.errors, record: r.record }));

    const user = `These pathway records FAILED validation. Each is given with the exact validator
errors it produced. Fix every error and return the corrected records.

Rules for this repair:
- Fix ONLY what the errors name, plus anything obviously required to make the record valid.
- Do not weaken the content to pass. If a rationale was rejected for being identical across
  phenotypes, write four genuinely different rationales - do not just reword one.
- If an error says a negative effect needs a matching risks[] entry, add the real risk.
- If an enum value was rejected, pick the correct value from the vocabulary; do not invent.
- Never write "scores".

${JSON.stringify(payload, null, 1)}

Return JSON only: {"create": [ <corrected records> ]}`;

    let res;
    try {
      res = await callModel({ system: buildSystemPrompt(), user, label: 'repair', temperature: 0.3 });
    } catch (e) {
      log(`  ! repair batch failed: ${e.message}`);
      continue;
    }

    let parsed;
    try { parsed = extractJSON(res.content); }
    catch { log('  ! repair reply unparseable'); continue; }

    const before = stats.created.length;
    for (const raw of parsed.create || []) {
      const dom = { id: batch.find((b) => b.record?.slug === raw.slug)?.domain || 'repair' };
      try { handleCreate(raw, dom, census, stats, runId, res.model); }
      catch (e) { stats.errors.push(`repair ${raw?.slug || '?'}: ${e.message}`); }
    }
    const gained = stats.created.length - before;
    fixed += gained;
    log(`  <- repair: ${gained}/${batch.length} record(s) recovered`);
  }

  // Anything still rejected after repair stays rejected, minus what got through.
  const created = new Set(stats.created);
  stats.repaired = stats.rejected.filter((r) => created.has(r.slug)).map((r) => r.slug);
  stats.rejected = stats.rejected.filter((r) => !created.has(r.slug));
  return fixed;
}
