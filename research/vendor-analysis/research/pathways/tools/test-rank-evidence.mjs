// Offline unit + real-corpus regression tests. Run after the normal rank rebuild:
// node --test tools/test-rank-evidence.mjs
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { reviewedClassifier, reviewFingerprint, antiEligible, scoreState,
  ANTI_STATUSES, STATE_KEYS, GRADE_WEIGHTS, PROVENANCE_MULTIPLIERS } from "./rank-evidence.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const anchor = (changes = {}) => ({ id: "fixture", state: "acute", status: "documented", dir: "anti",
  s: "acute", i: 0, prov: "direct", why: "banked reading", t: "Full banked text.",
  g: "E1", inf: false, st: ["acute"], ci: [], score: 100, human: true, ...changes });
const reviewFor = (anchors, decisions = []) => {
  const expectedKindCounts = {};
  for (const a of anchors) {
    const sameSource = d => d.id === a.id && d.dir === a.dir && d.s === a.s && d.i === a.i;
    const d = decisions.find(d => sameSource(d) && d.state === a.state) ||
      decisions.find(d => sameSource(d) && !d.state);
    const kind = d?.kind || "directional";
    expectedKindCounts[kind] = (expectedKindCounts[kind] || 0) + 1;
  }
  return { version: 1, anchorCount: anchors.length,
    inputSha256: reviewFingerprint(anchors), decisions, expectedKindCounts };
};
const typed = (items, decisions = []) => reviewedClassifier(reviewFor(items, decisions), items);
const score = (status, antiItems, proItems = [], decisions = []) => scoreState({
  status, antiItems, proItems, classify: typed([...antiItems, ...proItems], decisions),
});
const decision = (x, kind, basis = "ae_null") => ({ id: x.id, dir: x.dir, s: x.s, i: x.i,
  kind, basis, reason: "Reviewed full-text fixture." });

test("grade and provenance weights remain unchanged", () => {
  assert.deepEqual(GRADE_WEIGHTS, { E1: 100, E2: 55, E3: 30, E4: 12, E5: 6, E6: 3 });
  assert.deepEqual(PROVENANCE_MULTIPLIERS, { direct: 1, class: 0.6, target: 0.35, inferred: 0.25 });
});
test("only documented and conflicting states permit anti scoring", () => {
  assert.deepEqual(ANTI_STATUSES, ["documented", "conflicting"]);
  for (const status of ANTI_STATUSES) assert.equal(antiEligible(status), true);
  for (const status of ["not_studied", "studied_not_found", "insufficient", null, undefined, "unknown", "Documented"])
    assert.equal(antiEligible(status), false, String(status));
});
test("review fingerprints are stable across enumeration order and ignore timestamps", () => {
  const a = anchor(), b = anchor({ i: 1 });
  assert.equal(reviewFingerprint([a, b]), reviewFingerprint([b, { ...a, generated: "later" }]));
});
test("full text beyond old 300-character clipping boundary invalidates stale review", () => {
  const original = anchor({ t: "x".repeat(350) + " No movement adverse events reported." });
  const review = reviewFor([original]);
  assert.throws(() => reviewedClassifier(review, [{ ...original, t: original.t + " Changed." }]), /review is stale/);
});
test("full why beyond old 200-character clipping boundary is also pinned", () => {
  const a = anchor({ why: "x".repeat(220) + " null reading" });
  assert.throws(() => reviewedClassifier(reviewFor([a]), [{ ...a, why: a.why + " changed" }]), /review is stale/);
});
test("changed state, status, direction, provenance, grade, and inference require review", () => {
  const a = anchor(), review = reviewFor([a]);
  for (const changed of [{ state: "tardive" }, { status: "not_studied" }, { dir: "pro" },
    { prov: "class" }, { g: "E3" }, { inf: true }]) {
    assert.throws(() => reviewedClassifier(review, [{ ...a, ...changed }]), /review is stale/);
  }
});
test("unreviewed anchors, duplicate or orphan decisions, and invalid kinds are rejected", () => {
  const a = anchor(), d = decision(a, "tolerability");
  assert.throws(() => reviewedClassifier(reviewFor([a]), [a, anchor({ i: 1 })]), /review is stale/);
  assert.throws(() => typed([a], [d, d]), /Duplicate/);
  assert.throws(() => typed([a], [{ ...d, i: 99 }]), /no active anchor/);
  assert.throws(() => typed([a], [{ ...d, kind: "safe" }]), /Invalid null-anchor decision/);
  assert.throws(() => typed([a], [{ ...d, basis: "not_studied" }]), /Invalid null-anchor decision/);
});
test("state-specific decisions take precedence over source-wide decisions", () => {
  const a = anchor(), b = anchor({ state: "tardive" });
  const classify = typed([a, b], [decision(a, "tolerability"),
    { ...decision(b, "unassessed"), state: "tardive" }]);
  assert.equal(classify(a).kind, "tolerability");
  assert.equal(classify(b).kind, "unassessed");
});
test("AE-null anchors move to tolerability, never anti or risk", () => {
  const a = anchor();
  const s = score("documented", [a], [], [decision(a, "tolerability")]);
  assert.equal(s.anti, 0); assert.equal(s.anti_d, 0); assert.equal(s.pro, 0);
  assert.equal(s.tolerability, 100); assert.equal(s.tolerability_d, 100);
  assert.equal(s.drivers.tolerability[0].kind, "tolerability");
  assert.deepEqual(s.mix, { direct: 0, class: 0, target: 0, inferred: 0 });
});
test("missing-assessment and therapeutic-null evidence earns neither efficacy nor tolerability", () => {
  const a = anchor(), b = anchor({ i: 1 });
  const s = score("documented", [a, b], [], [decision(a, "unassessed"), decision(b, "efficacy_null")]);
  assert.equal(s.anti + s.pro + s.tolerability, 0);
  assert.equal(s.counts.excluded, 2);
  assert.equal(s.anti_blocked, 0);
});
test("status gating does not relabel a hypothesis as tolerability or erase risk", () => {
  const a = anchor(), p = anchor({ i: 1, dir: "pro", score: 55 });
  const s = score("not_studied", [a], [p]);
  assert.equal(s.anti, 0); assert.equal(s.anti_d, 0); assert.equal(s.anti_blocked, 100);
  assert.equal(s.pro, 55); assert.equal(s.tolerability, 0);
  assert.equal(s.drivers.anti_blocked[0].t, a.t);
  assert.deepEqual(s.audit.map(x => x.disposition), ["status_gated", "pro"]);
});
test("tolerability remains available independently of the anti state gate", () => {
  const a = anchor(), b = anchor({ i: 1, score: 55 });
  const s = score("studied_not_found", [a, b], [], [decision(b, "tolerability", "placebo_level")]);
  assert.equal(s.anti, 0); assert.equal(s.anti_blocked, 100); assert.equal(s.tolerability, 55);
});
test("top-five total and all-direct aggregation contracts are preserved", () => {
  const anti = Array.from({ length: 6 }, (_, i) => anchor({ i, score: 100 - i }));
  anti.push(anchor({ i: 6, prov: "class", score: 200 }));
  const pro = anti.map(a => ({ ...a, dir: "pro" }));
  const s = score("conflicting", anti, pro);
  assert.equal(s.anti, 200 + 100 + 99 + 98 + 97);
  assert.equal(s.anti_d, 100 + 99 + 98 + 97 + 96 + 95);
  assert.equal(s.pro, s.anti); assert.equal(s.pro_d, s.anti_d);
  assert.equal(s.drivers.anti.length, 3); assert.equal(s.drivers.anti_d[0].score, 100);
});
test("the same source null is not double-counted across direction lists", () => {
  const a = anchor(), p = anchor({ dir: "pro" });
  const s = score("documented", [a], [p], [decision(a, "tolerability"), decision(p, "tolerability")]);
  assert.equal(s.tolerability, 100); assert.equal(s.counts.tolerability, 1);
});
test("scoring does not mutate the original resolved anchors", () => {
  const a = anchor(), before = structuredClone(a);
  score("insufficient", [a], [], [decision(a, "tolerability")]);
  assert.deepEqual(a, before);
});

const audit = JSON.parse(fs.readFileSync(path.join(PW, "rank/tolerability-audit.json"), "utf8"));
const review = JSON.parse(fs.readFileSync(path.join(PW, "rank/anchor-types-v2.json"), "utf8"));
const rankSrc = fs.readFileSync(path.join(PW, "../akathisia-rank-data.js"), "utf8");
const rank = JSON.parse(rankSrc.slice(rankSrc.indexOf("=") + 1).replace(/;\s*$/, ""));
const find = (id, state, section, i, dir = "anti") => {
  const item = audit.anchors.find(a => a.id === id && a.state === state && a.s === section && a.i === i && a.dir === dir);
  assert.ok(item, `${id}/${state}/${section}[${i}]/${dir}`); return item;
};

test("all 775 active real anchors match the pinned full-text review", () => {
  assert.equal(audit.anchors.length, 775);
  assert.equal(audit.anchors.filter(a => a.dir === "anti").length, 479);
  assert.equal(audit.anchors.filter(a => a.dir === "pro").length, 296);
  assert.equal(reviewFingerprint(audit.anchors), review.inputSha256);
  assert.doesNotThrow(() => reviewedClassifier(review, audit.anchors));
});
test("accidental decision deletion and missing inventory counts fail closed", () => {
  const changed = structuredClone(review);
  changed.decisions = changed.decisions.filter(d => !(d.id === "gala" && d.s === "acute" && d.i === 1));
  assert.throws(() => reviewedClassifier(changed, audit.anchors), /decision counts disagree/);
  const missingCounts = structuredClone(review); delete missingCounts.expectedKindCounts;
  assert.throws(() => reviewedClassifier(missingCounts, audit.anchors), /Invalid null-anchor review/);
});
test("real PV reporting nulls cannot be mistaken for observed movement benefit", () => {
  assert.equal(find("5ht2c", "acute", "human", 0).kind, "tolerability");
  assert.equal(find("ulot", "acute", "acute", 3).kind, "tolerability");
});
test("real mixed-benefit/ancillary-null and nNOS/NO cases retain the rater direction", () => {
  for (const a of [find("5ht1a", "acute", "mech", 0), find("agma", "tardive", "mech", 1),
    find("crocin", "acute", "human", 1), find("thn102", "acute", "human", 1),
    find("cgl", "tardive", "tardive", 0), find("pira", "tardive", "inv", 1)]) {
    assert.equal(a.kind, "directional", `${a.id}/${a.s}/${a.i}`);
  }
});
test("measured placebo-level safety endpoint is distinct from unrelated biomarker null", () => {
  assert.equal(find("crocin", "acute", "human", 0).kind, "tolerability");
  assert.equal(find("crocin", "acute", "human", 1).kind, "directional");
  assert.equal(find("gala", "acute", "acute", 1).kind, "tolerability");
});
test("real AE ascertainment with no BARS is still labeled limited tolerability, not efficacy", () => {
  assert.equal(find("ss31", "acute", "acute", 0).kind, "tolerability");
  assert.equal(find("ss31", "acute", "acute", 0).disposition, "tolerability");
});
test("all real risk anchors survive unchanged, including null ancillary qualifiers", () => {
  assert.ok(audit.anchors.filter(a => a.dir === "pro").every(a => a.kind === "directional" && a.disposition === "pro"));
  assert.equal(find("5ht1a", "acute", "acute", 1, "pro").kind, "directional");
});
test("every rebuilt state obeys the anti gate; every record is accounted for once", () => {
  assert.equal(rank.rated, 119); assert.equal(rank.n, 119);
  assert.deepEqual(rank.problems, []); assert.deepEqual(rank.unrated, []);
  for (const state of STATE_KEYS) {
    const all = [...rank.states[state].rows, ...rank.states[state].nosig];
    assert.equal(all.length, 119, state); assert.equal(new Set(all.map(x => x.id)).size, 119);
    for (const r of all) {
      if (!antiEligible(r.status)) {
        assert.equal(r.anti, 0, `${r.id}/${state}`); assert.equal(r.anti_d, 0);
        assert.deepEqual(r.d_anti, []); assert.deepEqual(r.d_anti_d, []);
      }
      assert.ok(r.d_anti.every(x => x.kind === "directional"));
      assert.ok(r.d_tolerability.every(x => x.kind === "tolerability"));
      assert.ok(r.d_tolerability_d.every(x => x.prov === "direct"));
    }
  }
});
