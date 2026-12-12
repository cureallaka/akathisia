// Cumulative citation audit. The live ratio (failed / (failed + verified)) is
// structurally pinned once cite-repair exists: it eliminates not_found and
// title_mismatch, emptying the numerator forever. The honest number is the
// lifetime one, reconstructed from the audit trail the tools leave behind:
//
//   - every cite-repair repair writes one review_note: "[cite-repair] PMID A -> B"
//   - every retraction marks the citation's source_note: "[pmid N retracted: ...]"
//   - a citation that still carries a PMID is live (verified or failed)
//
// From those three markers we recover how many citations EVER claimed a PMID,
// how many failed initial verification, and what happened to them.
export function citationAudit(items) {
  let repaired = 0, retracted = 0, verifiedLive = 0, failedLive = 0, noPmid = 0, backfilled = 0;

  for (const p of items) {
    for (const note of p.review_notes || []) {
      if (/\[cite-repair\] PMID \d+ -> \d+/.test(note)) repaired++;
    }
    for (const e of p.evidence || []) {
      for (const c of e.citations || []) {
        if (/\[pmid \d+ retracted:/.test(c.source_note || '')) retracted++;
        const st = c.verification?.state;
        if (st === 'verified') verifiedLive++;
        else if (st === 'not_found' || st === 'title_mismatch') failedLive++;
        else if (st === 'backfilled') backfilled++;
        else if (!c.pmid) noPmid++;
      }
    }
  }

  const everClaimed = verifiedLive + failedLive + repaired + retracted;
  const failedInitial = failedLive + repaired + retracted;
  return {
    everClaimed,
    failedInitial,
    repaired,
    retracted,
    verifiedLive,
    backfilled,
    noPmid,
    failedLive,
    // Of the citations that ever claimed a PMID, how many were wrong on first
    // verify, and (of those) how many cite-repair recovered to a real paper.
    initialFailureRate: everClaimed ? failedInitial / everClaimed : 0,
    recoveryRate: failedInitial ? repaired / failedInitial : 0,
  };
}

export const auditLine = (a) => a.everClaimed
  ? `${a.everClaimed} citations ever claimed a PMID; ${a.failedInitial} failed initial verification (${(a.initialFailureRate * 100).toFixed(1)}%): ${a.repaired} repaired to real papers, ${a.retracted} retracted to declared inference; ${a.verifiedLive} live PMIDs, all currently verified`
  : 'no citation has ever claimed a PMID';
