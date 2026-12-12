#!/usr/bin/env node
// cite-quarantine-backfill - Phase 3 (overnight #2). The 14 backfilled
// citations attached by cite-backfill came from a path whose positive control
// MEASURED 0/10 gate-pass (runs/cite-recall-control-results.json: feeding claim
// prose to PubMed's title-oriented matcher retrieved the true paper 0/16 at k=8
// and 1/16 at k=50, and the 0.65 containment gate rejected the true paper 10/10).
// They have not earned promotion and must not ride along inside a number
// labelled as cite-oe's result.
//
// QUARANTINE, NOT DELETION: the citation stays in place (still "backfilled",
// still score-neutral); this tool adds an explicit review_note recording that
// the attaching path was later measured at 0/10 and the attachment is
// unsupported pending manual review. Deleting them would destroy the evidence
// that the negative result is real. Idempotent: the note is added once.
import { DIRS, loadPathways, writeJSON, nowISO } from './lib/core.mjs';

const NOTE = '[cite-backfill QUARANTINE] The attaching path (cite-backfill) was later measured at 0/10 gate-pass on known-answer controls (runs/cite-recall-control-results.json; full original control 0/16 @k=8, 1/16 @k=50; its 0.65 containment gate rejected the true paper 10/10). This attachment is UNSUPPORTED pending manual review. It is deliberately NOT deleted - the negative result is evidence - and it stays score-neutral (backfilled never satisfies evidence_strength). Added by cite-quarantine-backfill.';

function citationTool(c) {
  const note = String(c.source_note || '');
  if (note.startsWith('[cite-oe]')) return 'cite-oe';
  if (note.startsWith('[cite-backfill]')) return 'cite-backfill';
  return 'unknown';
}

const dryRun = !process.argv.includes('--apply');
const items = loadPathways();
const touched = [];
for (const { file, data } of items) {
  const hits = [];
  for (const e of data.evidence || []) {
    for (const c of e.citations || []) {
      if (c.verification?.state === 'backfilled' && citationTool(c) === 'cite-backfill') hits.push(c.pmid);
    }
  }
  if (!hits.length) continue;
  const already = (data.review_notes || []).some((n) => String(n).startsWith('[cite-backfill QUARANTINE]'));
  touched.push({ slug: data.slug, pmids: hits, already });
  if (dryRun || already) continue;
  data.review_notes = [...new Set([...(data.review_notes || []), NOTE])];
  data.provenance = data.provenance || {};
  data.provenance.quarantine = [...new Set([...(data.provenance.quarantine || []), `cite-backfill:${nowISO().slice(0, 10)}`])];
  writeJSON(file, data);
}

console.log(`\n=== cite-backfill QUARANTINE (${dryRun ? 'DRY RUN' : 'APPLIED'}) ===`);
console.log(`  records with cite-backfill-attached backfilled citations: ${touched.length}`);
console.log(`  citations: ${touched.reduce((a, t) => a + t.pmids.length, 0)}`);
for (const t of touched) console.log(`    ${t.slug.padEnd(56)} PMIDs ${t.pmids.join(', ')}${t.already ? ' (already quarantined)' : ''}`);
if (dryRun) console.log(`\n  dry run only - pass --apply to write the review_notes.`);
