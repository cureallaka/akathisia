#!/usr/bin/env node
// Checks every emitted PMID against the real PubMed record, then re-scores.
//
//   node tools/verify.mjs [--recheck] [--quiet]
//
// Uses no LLM requests at all - E-utilities is free and unauthenticated, so this
// costs nothing from the ox-alpha budget. Run it after every generate.
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, argFlag, preserveAdjudication } from './lib/core.mjs';
import { fetchSummaries, classify } from './lib/pubmed.mjs';
import { designClassFor, resolvePubtypes, UNRESOLVED } from './pubtype-audit.mjs';
import { applyScores } from './lib/score.mjs';
import { ENUMS } from './lib/core.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';
import { citationAudit, auditLine } from './lib/cite-audit.mjs';

const RECHECK = !!argFlag('recheck', false);
const QUIET = !!argFlag('quiet', false);

async function main() {
  const items = loadPathways();
  if (!items.length) { console.log('no pathways to verify'); return; }

  // Collect every PMID that still needs checking. "backfilled" is terminal
  // here: a recheck would compare the stored actual_title against itself
  // (similarity 1.0) and silently promote it to verified. Promotion is a
  // separate, deliberate review - never a side effect of a recheck.
  // "rejected" (human adjudication, 2026-09-23) is equally terminal: the human
  // decided the citation does not support the claim, and a recheck that only
  // proves the paper EXISTS must never resurrect it.
  const pending = new Set();
  for (const { data } of items) {
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (!c.pmid) continue;
        if (c.verification?.state === 'backfilled') continue;
        if (c.verification?.state === 'rejected') continue;
        if (!RECHECK && c.verification?.state && c.verification.state !== 'unchecked') continue;
        pending.add(String(c.pmid));
      }
    }
  }

  console.log(`\nakapath verify: ${items.length} pathways, ${pending.size} PMID(s) to check`);
  const summaries = pending.size ? await fetchSummaries([...pending]) : new Map();

  const tally = { verified: 0, title_mismatch: 0, not_found: 0, no_pmid: 0, unchecked: 0 };
  const flagged = [];
  const overclaims = [];
  let touched = 0;

  // Existence is not design. A PMID can resolve, its title can match, and the
  // paper can still be a hypothesis essay carrying a `rct_human_adjacent` tier -
  // which is exactly what the 2026-09-21 audit found on the corpus's then
  // top-ranked translational record (PMID 11229973, publication type Review).
  // Verification now also asks WHAT KIND of paper it is, and flags a tier that
  // claims more than the publication types can support. It flags; it does not
  // rewrite. Tiers are agent-authored judgements and a human or a generator
  // pass corrects them - see docs/SCORING.md, "Design class".
  const TIER_W = ENUMS.evidence_tier_weights;
  const designCache = new Map();
  async function designFor(pmid, summary) {
    const key = String(pmid);
    if (designCache.has(key)) return designCache.get(key);
    let pubtypes = summary?.pubtypes || [];
    if (!pubtypes.length) {
      // esummary sometimes returns no pubtype at all (it did for 11229973).
      // resolvePubtypes falls back to efetch and caches both.
      try { pubtypes = (await resolvePubtypes(key)).pubtypes || []; } catch { pubtypes = []; }
    }
    const out = { pubtypes, ...designClassFor(pubtypes) };
    designCache.set(key, out);
    return out;
  }

  for (const { file, data } of items) {
    let dirty = false;
    for (const e of data.evidence || []) {
      for (const c of e.citations || []) {
        if (c.pmid && (c.verification?.state === 'backfilled' || c.verification?.state === 'rejected' || (!RECHECK && c.verification?.state && c.verification.state !== 'unchecked'))) {
          tally[c.verification.state] = (tally[c.verification.state] || 0) + 1;
          continue;
        }
        const existing = c.verification || null;
        if (c.pmid && !summaries.has(String(c.pmid))) {
          // batch failed for this id; leave it alone rather than mislabelling it
          c.verification = preserveAdjudication(existing, { state: 'unchecked', checked_at: new Date().toISOString(), actual_title: null, title_similarity: null });
        } else {
          c.verification = preserveAdjudication(existing, classify(c, c.pmid ? summaries.get(String(c.pmid)) : null));
        }
        dirty = true;
        tally[c.verification.state] = (tally[c.verification.state] || 0) + 1;
        if (c.pmid && (c.verification.state === 'verified' || c.verification.state === 'title_mismatch')) {
          // Stamp the design class at verification time, so future citations
          // carry it without a separate audit pass. Also flag - never rewrite -
          // a claimed tier that exceeds what the publication types support.
          const d = await designFor(c.pmid, summaries.get(String(c.pmid)));
          if (d.pubtypes.length) {
            c.publication_types = d.pubtypes;
            c.design_class = d.design_class;
            const claimed = TIER_W[e.tier] ?? 0;
            const ceiling = d.design_class === UNRESOLVED ? null : (TIER_W[d.design_class] ?? 0);
            if (ceiling !== null && claimed > ceiling) {
              overclaims.push(`${data.slug}: PMID ${c.pmid} claims ${e.tier} (${claimed}) but publication types [${d.pubtypes.join(', ')}] support only ${d.design_class} (${ceiling})`);
            }
          }
        }
        if (c.verification.state === 'not_found' || c.verification.state === 'title_mismatch') {
          flagged.push(`${data.slug}: PMID ${c.pmid} ${c.verification.state}` +
            (c.verification.actual_title ? ` (claimed "${(c.title || '').slice(0, 55)}" / actual "${c.verification.actual_title.slice(0, 55)}")` : ''));
        }
      }
    }
    const before = data.scores?.evidence_strength;
    applyScores(data);
    if (dirty || data.scores.evidence_strength !== before) {
      writeJSON(file, data);
      touched++;
    }
  }

  saveCensus(buildCensus());

  console.log(`\n  verified        ${tally.verified || 0}`);
  console.log(`  title_mismatch  ${tally.title_mismatch || 0}`);
  console.log(`  not_found       ${tally.not_found || 0}`);
  console.log(`  no_pmid         ${tally.no_pmid || 0}   (declared inference - fine)`);
  if (tally.backfilled) console.log(`  backfilled      ${tally.backfilled}   (orchestrator-attached; NOT scored until promoted)`);
  if (tally.unchecked) console.log(`  unchecked       ${tally.unchecked}   (PubMed unreachable; rerun later)`);
  console.log(`  files updated   ${touched}`);

  if (flagged.length && !QUIET) {
    console.log(`\n  ${flagged.length} suspect citation(s) - these no longer count toward evidence_strength:`);
    for (const f of flagged.slice(0, 25)) console.log(`   ! ${f}`);
    if (flagged.length > 25) console.log(`   ... ${flagged.length - 25} more`);
  }

  if (overclaims.length && !QUIET) {
    console.log(`\n  ${overclaims.length} design-class overclaim(s) - the claimed tier exceeds what the publication types support (flagged, not rewritten; see docs/SCORING.md):`);
    for (const o of overclaims.slice(0, 25)) console.log(`   ! ${o}`);
    if (overclaims.length > 25) console.log(`   ... ${overclaims.length - 25} more`);
  }

  // The live ratio (failed/(failed+verified)) is structurally pinned once
  // cite-repair runs: it eliminates not_found and title_mismatch, emptying the
  // numerator. The honest headline is the LIFETIME audit trail, not this pass.
  const audit = citationAudit(items.map((x) => x.data));
  console.log(`\n  citation audit (lifetime): ${auditLine(audit)}`);
  if (audit.everClaimed && audit.initialFailureRate > 0.3) {
    console.log('  -> initial recall-failure rate above 30%: agent-emitted PMIDs are unreliable at the source; lean on mechanism, not references.');
  }
  console.log(`\nnext: npm run brainmap`);
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
