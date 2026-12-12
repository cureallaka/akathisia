// Corpus-to-prompt projection for the reviewer. One job: guarantee that what
// goes into the review request fits inside the character budget, because two
// independent failure modes kill the whole-corpus review once the corpus grows:
//
//  1. Input overflow - the naive "trim" used to keep every heavy field, so the
//     compacted text could be BIGGER than the original (observed: 4.4MB out of
//     a 700k budget), and providers reject oversized inputs outright.
//  2. Output starvation - an overgrown input leaves too little of the model's
//     window for the reviewer's own output, which dies with finish_reason=length
//     and produces no review at all.
//
// So compaction is staged: the richest projection that fits wins. Every stage is
// still real content; losing rationales hurts far less than losing reviews.
export const STAGE_NAMES = [
  'full',
  'no-rationales',
  'edge-slugs',
  'core-fields',
];

const summarizeRatings = (p) => Object.fromEntries(
  Object.entries(p.phenotype_ratings || {}).map(([k, v]) => [k, {
    effect: v.effect, confidence: v.confidence,
  }])
);

function projectFull(p) { return p; }

function projectNoRationales(p) {
  return {
    slug: p.slug, canonical_name: p.canonical_name, aliases: p.aliases, system: p.system,
    secondary_systems: p.secondary_systems, status: p.status, contested_reason: p.contested_reason,
    one_line: p.one_line,
    targets: p.targets,
    circuit_loci: p.circuit_loci,
    mechanism: {
      molecular: p.mechanism?.molecular, cellular: p.mechanism?.cellular,
      circuit: p.mechanism?.circuit, symptom: p.mechanism?.symptom,
      mode: p.mechanism?.mode, acts_on_component: p.mechanism?.acts_on_component,
      counter_argument: p.mechanism?.counter_argument,
    },
    phenotype_ratings: Object.fromEntries(Object.entries(p.phenotype_ratings || {}).map(([k, v]) => [k, {
      effect: v.effect, confidence: v.confidence, caveat: v.caveat,
    }])),
    interventions: (p.interventions || []).map((i) => ({ name: i.name, kind: i.kind, availability: i.availability })),
    evidence: p.evidence,
    risks: p.risks,
    contraindications: p.contraindications,
    interactions: p.interactions,
    biomarkers: p.biomarkers,
    testable_predictions: p.testable_predictions,
    open_questions: p.open_questions,
    differential_notes: p.differential_notes,
    review_notes: p.review_notes,
    scores: p.scores,
  };
}

function projectEdgeSlugs(p) {
  return {
    slug: p.slug, canonical_name: p.canonical_name, system: p.system, status: p.status,
    one_line: p.one_line,
    targets: (p.targets || []).map((t) => ({ symbol: t.symbol, direction: t.direction })),
    circuit_loci: p.circuit_loci,
    mechanism: {
      molecular: p.mechanism?.molecular, circuit: p.mechanism?.circuit,
      mode: p.mechanism?.mode, counter_argument: p.mechanism?.counter_argument,
    },
    phenotype_ratings: summarizeRatings(p),
    evidence: (p.evidence || []).map((e) => ({ tier: e.tier, claim: e.claim, verified_citations: (e.citations || []).filter((c) => c.verification?.state === 'verified').length })),
    risks: p.risks,
    interactions: (p.interactions || []).map((i) => ({ slug: i.slug, type: i.type })),
    review_notes: p.review_notes,
    scores: p.scores,
  };
}

function projectCoreFields(p) {
  return {
    slug: p.slug, canonical_name: p.canonical_name, system: p.system, status: p.status,
    one_line: p.one_line,
    targets: (p.targets || []).map((t) => t.symbol),
    circuit_loci: p.circuit_loci,
    mechanism_mode: p.mechanism?.mode,
    mechanism_molecular: p.mechanism?.molecular,
    counter_argument: p.mechanism?.counter_argument,
    phenotype_ratings: summarizeRatings(p),
    evidence_tiers: [...new Set((p.evidence || []).map((e) => e.tier))],
    supported_evidence: (p.evidence || []).some((e) => (e.citations || []).some((c) => c.verification?.state === 'verified')),
    risk_severities: (p.risks || []).map((r) => r.severity),
    interaction_slugs: (p.interactions || []).map((i) => i.slug),
    scores: {
      composite: p.scores?.composite, discovery_value: p.scores?.discovery_value,
      translational_readiness: p.scores?.translational_readiness, signature: p.scores?.signature,
      best_evidence_tier: p.scores?.best_evidence_tier,
    },
    review_notes: p.review_notes,
  };
}

const PROJECTORS = [projectFull, projectNoRationales, projectEdgeSlugs, projectCoreFields];

function serialize(items, projector) {
  return items.map((p) => JSON.stringify(projector(p), null, 1)).join('\n---\n');
}

// Hard guarantee: even the leanest projection must fit. Every record keeps an
// equal share of the budget minus separator overhead, so nothing is ever
// dropped - a record missing from review input would silently lose all its
// edges' context and come back as a reviewer "gap" next pass.
function truncateEqually(items, maxChars) {
  const sep = '\n---\n';
  const marker = '\n...[record truncated]';
  const n = Math.max(1, items.length);
  const perRecord = Math.max(200 + marker.length, Math.floor((maxChars - (n - 1) * sep.length) / n));
  return items.map((p) => {
    const body = serialize([p], projectCoreFields);
    return body.length <= perRecord ? body : `${body.slice(0, perRecord - marker.length)}${marker}`;
  }).join(sep);
}

export function fitToBudget(items, maxChars) {
  for (let s = 0; s < PROJECTORS.length; s++) {
    const text = serialize(items, PROJECTORS[s]);
    if (text.length <= maxChars) return { text, stage: STAGE_NAMES[s], degradedFromFull: s > 0 };
  }
  return { text: truncateEqually(items, maxChars), stage: 'truncated', degradedFromFull: true };
}
