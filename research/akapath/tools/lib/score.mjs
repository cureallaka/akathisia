// Deterministic scorer. The single source of truth for every number in `scores`.
// Mirrors docs/SCORING.md exactly - if you change one, change both.
import { ENUMS } from './core.mjs';

export const SCORER_VERSION = 'score/1.2.0';

const PHENOTYPES = ENUMS.phenotypes;
const TIER_W = ENUMS.evidence_tier_weights;

const BREADTH_STEP = 0.18;   // per extra phenotype helped
const BREADTH_MIN_EFFECT = 2; // effect >= +2 counts toward breadth
const FLAT_BONUS = 6;        // helps all four, none merely marginal
const HARM_MULT = 3.0;       // a worsening costs 3x what an equal gain earns
const CONTRA_PENALTY = 4;    // flat extra for any -3
const RAW_MAX = 20 * (1 + BREADTH_STEP * 3) + FLAT_BONUS; // 36.8

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const round = (v, d = 2) => Number(v.toFixed(d));

// A tier is a claim about what kind of evidence exists, and only a verified
// citation supports that claim. An entry whose citations are all unverified
// (pmid:null) or known-bad decays to mechanistic_inference weight: the claim
// still marks the mechanism as "someone asserts an RCT exists", but it can no
// longer carry RCT weight, and a fabricated or unverifiable citation cannot
// prop up a pathway's evidence strength. Verified entries keep full weight.
const UNSUPPORTED_FLOOR = 'mechanistic_inference';

function entryTierWeight(entry) {
  const claimed = TIER_W[entry.tier] ?? 0;
  if (claimed <= TIER_W[UNSUPPORTED_FLOOR]) return claimed;
  const cites = entry.citations || [];
  const supported = cites.some((c) => c.verification?.state === 'verified');
  return supported ? claimed : TIER_W[UNSUPPORTED_FLOOR];
}

function evidenceCounts(entry) {
  const cites = entry.citations || [];
  if (cites.length === 0) return true;
  return cites.some((c) => {
    const st = c.verification?.state;
    // `rejected` (since score/1.2.0) is a human adjudication that the citation
    // does not support the claim - it cannot keep the entry alive, exactly
    // like not_found / title_mismatch.
    if (st === 'not_found' || st === 'title_mismatch' || st === 'rejected') return false;
    return true;
  });
}

export function scorePathway(p) {
  const ratings = p.phenotype_ratings || {};
  const effects = {};
  for (const ph of PHENOTYPES) {
    const r = ratings[ph] || {};
    effects[ph] = Number.isFinite(r.effect) ? clamp(Math.round(r.effect), -3, 5) : 0;
  }
  const vals = PHENOTYPES.map((ph) => effects[ph]);

  const POS = vals.reduce((a, v) => a + Math.max(0, v), 0);
  const NEG = vals.reduce((a, v) => a + Math.max(0, -v), 0);
  const breadth = vals.filter((v) => v >= BREADTH_MIN_EFFECT).length;

  const breadthMult = 1 + BREADTH_STEP * Math.max(0, breadth - 1);
  const flatBonus = breadth === PHENOTYPES.length && Math.min(...vals) >= BREADTH_MIN_EFFECT ? FLAT_BONUS : 0;
  const harmPenalty = HARM_MULT * NEG + (vals.some((v) => v <= -3) ? CONTRA_PENALTY : 0);

  const raw = POS * breadthMult + flatBonus - harmPenalty;
  const breadth_score = clamp((100 * raw) / RAW_MAX, 0, 100);

  // Magnitude-weighted confidence: certainty about a 0 barely matters.
  let wsum = 0, csum = 0;
  for (const ph of PHENOTYPES) {
    const w = Math.abs(effects[ph]);
    const c = clamp(Number(ratings[ph]?.confidence ?? 0), 0, 1);
    wsum += w; csum += w * c;
  }
  const confidence = wsum > 0 ? csum / wsum : 0;

  // Direction-aware since score/1.2.0: a refuting entry can no longer LIFT a
  // pathway. evidence_strength takes the strongest tier over entries whose
  // direction is `supports`, `mixed`, or absent (absent keeps the pre-1.2.0
  // behaviour); entries with direction === 'refutes' contribute to
  // contradiction_strength instead. Both sides apply the same
  // verified-or-decays-to-floor rule through entryTierWeight(), so an
  // unverified refutation weighs at most mechanistic_inference (0.05) and a
  // verified refuting RCT weighs 1.0 - against the pathway, not for it.
  let evidence_strength = 0;
  let best_tier = null;
  let contradiction_strength = 0;
  let best_contra_tier = null;
  for (const e of p.evidence || []) {
    if (!evidenceCounts(e)) continue;
    const w = entryTierWeight(e);
    if (e.direction === 'refutes') {
      if (w > contradiction_strength) {
        contradiction_strength = w;
        best_contra_tier = w === (TIER_W[e.tier] ?? 0) ? e.tier : UNSUPPORTED_FLOOR;
      }
    } else if (w > evidence_strength) {
      evidence_strength = w;
      best_tier = w === (TIER_W[e.tier] ?? 0) ? e.tier : UNSUPPORTED_FLOOR;
    }
  }

  const composite = breadth_score * (0.6 + 0.4 * confidence);
  // composite is deliberately unchanged from 1.1.0: it is model belief, and
  // falsification acts through the two evidence lenses below. A contradiction
  // cancels readiness (max(0, ...)) and drives discovery_value toward the
  // composite ceiling times the residual, so a refuted pathway can only fall.
  const translational_readiness = composite * Math.max(0, evidence_strength - contradiction_strength);
  const discovery_value = composite * (1 - evidence_strength) * (1 - contradiction_strength);

  const sig = PHENOTYPES.map((ph) => `${ph[0].toUpperCase()}${effects[ph] >= 0 ? '+' : ''}${effects[ph]}`).join(' ');
  const explain =
    `${sig} | POS=${POS} NEG=${NEG} breadth=${breadth} ` +
    `raw=${round(POS)}x${round(breadthMult)}${flatBonus ? `+${flatBonus}` : ''}` +
    `${harmPenalty ? `-${round(harmPenalty)}` : ''}=${round(raw)} ` +
    `breadth_score=${round(breadth_score, 1)} conf=${round(confidence, 2)} ` +
    `evid=${round(evidence_strength, 2)}${best_tier ? `(${best_tier})` : ''} ` +
    `contra=${round(contradiction_strength, 2)}${best_contra_tier ? `(${best_contra_tier})` : ''} ` +
    `=> composite=${round(composite, 1)} translational=${round(translational_readiness, 1)} ` +
    `discovery=${round(discovery_value, 1)}`;

  return {
    breadth_score: round(breadth_score, 1),
    confidence: round(confidence, 2),
    evidence_strength: round(evidence_strength, 2),
    best_evidence_tier: best_tier,
    contradiction_strength: round(contradiction_strength, 2),
    best_contradiction_tier: best_contra_tier,
    composite: round(composite, 1),
    translational_readiness: round(translational_readiness, 1),
    discovery_value: round(discovery_value, 1),
    breadth,
    harm_penalty: round(harmPenalty, 1),
    signature: sig,
    scorer: SCORER_VERSION,
    explain,
  };
}

// Applies scores in place and returns the pathway. Anything an agent wrote
// under `scores` is discarded here - that is the point.
export function applyScores(p) {
  p.scores = scorePathway(p);
  p.provenance = p.provenance || {};
  p.provenance.scored_with = SCORER_VERSION;
  return p;
}
