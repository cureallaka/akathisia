// Deterministic, offline evidence separation for the derived rank (not a clinical verdict).
// Null decisions are reviewed against FULL source text, not guessed from clipped text/regexes.
// A review fingerprint pins all active anchor inputs: changed inputs require a new review.
import { createHash } from "node:crypto";

export const STATE_KEYS = ["acute", "tardive", "withdrawal", "chronic_persistent"];
export const ANTI_STATUSES = ["documented", "conflicting"];
export const GRADE_WEIGHTS = { E1: 100, E2: 55, E3: 30, E4: 12, E5: 6, E6: 3 };
export const PROVENANCE_MULTIPLIERS = { direct: 1, class: 0.6, target: 0.35, inferred: 0.25 };
const NULL_KINDS = new Set(["tolerability", "unassessed", "efficacy_null"]);
const TOL_BASES = new Set(["ae_null", "placebo_level", "pv_null", "comparative_tolerability"]);

export const anchorKey = a => `${a.id}/${a.state}/${a.dir}/${a.s}/${a.i}`;
export const sourceKey = a => `${a.id}/${a.dir}/${a.s}/${a.i}`;
export const sum = items => items.reduce((n, x) => n + x.score, 0);
export const top5 = items => items.slice().sort((a, b) => b.score - a.score).slice(0, 5);
const best3 = items => items.slice().sort((a, b) => b.score - a.score).slice(0, 3);
export const antiEligible = status => ANTI_STATUSES.includes(status);

export function reviewFingerprint(anchors) {
  // Explicit field order, sorted independently of chunk/record enumeration order.
  // Generation timestamps and display clipping deliberately play no part.
  const inputs = anchors.map(a => ({
    id: a.id, state: a.state, status: a.status ?? null, dir: a.dir,
    s: a.s, i: a.i, prov: a.prov, why: a.why ?? "", t: a.t ?? "",
    g: a.g ?? null, inf: !!a.inf, st: a.st ?? [],
  })).sort((a, b) => anchorKey(a).localeCompare(anchorKey(b), "en"));
  return createHash("sha256").update(JSON.stringify(inputs)).digest("hex");
}

export function reviewedClassifier(review, anchors) {
  if (review?.version !== 1 || !Array.isArray(review.decisions) || !review.expectedKindCounts ||
      typeof review.expectedKindCounts !== "object" || Array.isArray(review.expectedKindCounts)) {
    throw new Error("Invalid null-anchor review: expected version 1, decisions[] and expectedKindCounts.");
  }
  const fingerprint = reviewFingerprint(anchors);
  if (review.anchorCount !== anchors.length || review.inputSha256 !== fingerprint) {
    throw new Error(`Null-anchor review is stale: ${anchors.length} active anchors, SHA256 ${fingerprint}. ` +
      "Review the full changed source/rater inputs and update rank/anchor-types-v2.json before rebuilding. No output written.");
  }
  const active = new Set(anchors.map(sourceKey));
  const activeRefs = new Set(anchors.map(anchorKey));
  const decisions = new Map();
  for (const d of review.decisions) {
    const key = d.state ? anchorKey(d) : sourceKey(d);
    if (!d.id || !["anti", "pro"].includes(d.dir) || !Number.isInteger(d.i) ||
        !NULL_KINDS.has(d.kind) || !d.reason?.trim() ||
        (d.kind === "tolerability" && !TOL_BASES.has(d.basis))) {
      throw new Error(`Invalid null-anchor decision: ${JSON.stringify(d)}`);
    }
    if (!(d.state ? activeRefs : active).has(key)) throw new Error(`Null decision has no active anchor: ${key}`);
    if (decisions.has(key)) throw new Error(`Duplicate null-anchor decision: ${key}`);
    decisions.set(key, d);
  }
  const classify = anchor => {
    const d = decisions.get(anchorKey(anchor)) || decisions.get(sourceKey(anchor));
    return d ? { kind: d.kind, basis: d.basis || d.kind, type_reason: d.reason } :
      { kind: "directional", basis: "reviewed_rater_direction" };
  };
  // The input hash protects source/rater drift; counts also catch an accidentally
  // deleted/added review decision when the source inputs themselves are unchanged.
  const actual = {};
  for (const anchor of anchors) {
    const kind = classify(anchor).kind;
    actual[kind] = (actual[kind] || 0) + 1;
  }
  const kinds = new Set(["directional", ...NULL_KINDS]);
  for (const kind of new Set([...Object.keys(actual), ...Object.keys(review.expectedKindCounts)])) {
    const expected = review.expectedKindCounts[kind] ?? 0;
    if (!kinds.has(kind) || !Number.isSafeInteger(expected) || expected < 0 || expected !== (actual[kind] || 0)) {
      throw new Error(`Null-anchor decision counts disagree with reviewed inventory (${kind}: ` +
        `expected ${expected}, got ${actual[kind] || 0}). Re-review the decisions; no output written.`);
    }
  }
  return classify;
}

export function provenanceMix(items) {
  const total = sum(items);
  return Object.fromEntries(Object.keys(PROVENANCE_MULTIPLIERS).map(p =>
    [p, total ? Math.round(sum(items.filter(x => x.prov === p)) / total * 100) : 0]));
}

export function scoreState({ status, antiItems, proItems, classify }) {
  const antiTyped = antiItems.map(x => ({ ...x, ...classify(x) }));
  const proTyped = proItems.map(x => ({ ...x, ...classify(x) }));
  const candidates = antiTyped.filter(x => x.kind === "directional");
  const pro = proTyped.filter(x => x.kind === "directional");
  const eligible = antiEligible(status);
  const anti = eligible ? candidates : [];
  const blocked = eligible ? [] : candidates;
  // The same null source in both direction lists must not double-count tolerability.
  const tolMap = new Map();
  for (const x of [...antiTyped, ...proTyped].filter(x => x.kind === "tolerability")) {
    const key = `${x.s}:${x.i}`;
    if (!tolMap.has(key) || tolMap.get(key).score < x.score) tolMap.set(key, x);
  }
  const tolerability = [...tolMap.values()];
  const excluded = [...antiTyped, ...proTyped].filter(x => NULL_KINDS.has(x.kind) && x.kind !== "tolerability");
  const antiAll = top5(anti), proAll = top5(pro), tolAll = top5(tolerability);
  // Preserve the existing direct-mode contract: ALL direct anchors, not overall top-5.
  const antiD = anti.filter(x => x.prov === "direct");
  const proD = pro.filter(x => x.prov === "direct");
  const tolD = tolerability.filter(x => x.prov === "direct");
  return {
    status: status ?? null,
    anti_eligible: eligible,
    anti: sum(antiAll), pro: sum(proAll), tolerability: sum(tolAll),
    anti_d: sum(antiD), pro_d: sum(proD), tolerability_d: sum(tolD),
    // Unscored hypothesis/gap details are retained for review, never moved to tolerability.
    anti_blocked: sum(top5(blocked)),
    counts: { anti: anti.length, pro: pro.length, tolerability: tolerability.length,
      anti_blocked: blocked.length, excluded: excluded.length },
    mix: provenanceMix([...antiAll, ...proAll]),
    mix_d: provenanceMix([...antiD, ...proD]),
    drivers: {
      anti: antiAll.slice(0, 3), pro: proAll.slice(0, 3), tolerability: tolAll.slice(0, 3),
      anti_d: best3(antiD), pro_d: best3(proD), tolerability_d: best3(tolD),
      anti_blocked: best3(blocked), excluded: best3(excluded),
    },
    audit: [...antiTyped, ...proTyped].map(x => ({ ...x,
      disposition: x.kind === "tolerability" ? "tolerability" :
        x.kind !== "directional" ? "excluded" :
          x.dir === "anti" && !eligible ? "status_gated" : x.dir,
    })),
  };
}
