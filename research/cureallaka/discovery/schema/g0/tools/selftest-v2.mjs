// selftest-v2.mjs -- offline checks of the deterministic v2 rules: name variants, the claim_type
// rule, the relation convention, sanitizeVerdictV2's new labels, and staging (dedupe, BACKGROUND
// exclusion, contested keys, PROPOSAL -> SPECULATIVE with no tier, perturbation hint). No network,
// no model call. Prints "selftest-v2 PASS" or the failing case.
import assert from "node:assert/strict";
import { claimTypeFinal, normaliseRelation, sanitizeVerdictV2 } from "./v2lib.mjs";
import { variants } from "./resolve-nodes-v2.mjs";
import { stageEdges } from "./stage-g0-v2.mjs";

const cases = [];
const t = (name, fn) => cases.push([name, fn]);

t("variants: parenthetical, plural, compound hyphen", () => {
  assert.deepEqual(variants("HSP-70 (HSPA1A)", "PROTEIN").slice(0, 3), ["HSP-70 (HSPA1A)", "HSP-70", "HSPA1A"]);
  assert.ok(variants("SNc dopaminergic neurons", "CELL_TYPE").includes("SNc dopaminergic neuron"));
  assert.ok(variants("astrocytes", "CELL_TYPE").includes("astrocyte"));
  assert.ok(variants("SCH 23390", "COMPOUND").includes("SCH-23390"));
  assert.ok(!variants("glass", "REGION").includes("glas"), "double-s words are not singularised");
});
t("claim_type rule", () => {
  const s = (c) => ({ claim_type: c });
  assert.equal(claimTypeFinal(s("FINDING"), s("FINDING"), null, false), "FINDING");
  assert.equal(claimTypeFinal(s("FINDING"), s("PROPOSAL"), null, false), "PROPOSAL");
  assert.equal(claimTypeFinal(s("FINDING"), s("BACKGROUND"), null, false), "BACKGROUND");
  assert.equal(claimTypeFinal(s("FINDING"), s("FINDING"), s("PROPOSAL"), true), "PROPOSAL");
  assert.equal(claimTypeFinal(s("FINDING"), s(null), null, false), "PROPOSAL");
});
t("relation convention", () => {
  assert.deepEqual(normaliseRelation("FAILS_TO_TREAT", "NULL_RESULT"), { relation: "TREATS", polarity: "NULL_RESULT", normalised: true });
  assert.deepEqual(normaliseRelation("FAILS_TO_TREAT", "SUPPORTS"), { relation: "TREATS", polarity: "NULL_RESULT", normalised: true });
  assert.deepEqual(normaliseRelation("FAILS_TO_TREAT", "CONTRADICTS"), { relation: "TREATS", polarity: "SUPPORTS", normalised: true });
  assert.equal(normaliseRelation("TREATS", "SUPPORTS").normalised, false);
});
t("sanitizeVerdictV2 keeps valid labels, nulls bad ones, voids an absent quote", () => {
  const hay = "Title. The drug reduced akathisia in all patients.";
  const ok = sanitizeVerdictV2({ verdict: "SUPPORTED", quote: "The drug reduced akathisia in all patients.", claim_type: "FINDING", perturbation: "DRUG_GIVEN" }, hay);
  assert.equal(ok.verdict, "SUPPORTED"); assert.equal(ok.claim_type, "FINDING"); assert.equal(ok.perturbation, "DRUG_GIVEN");
  const bad = sanitizeVerdictV2({ verdict: "SUPPORTED", quote: "Not in the abstract at all.", claim_type: "X", perturbation: "Y" }, hay);
  assert.equal(bad.verdict, "CANNOT_DETERMINE"); assert.equal(bad.quote_invalid, true); assert.equal(bad.claim_type, null); assert.equal(bad.perturbation, null);
});
t("staging: dedupe, background, contested, proposal, hint", () => {
  const it = (id, o = {}) => ({ item_id: id, pmid: "1", from_id: "A", to_id: "B", relation: "TREATS", polarity: "SUPPORTS", wing: "1", run: "W1R1", tier_cap: "T1", oe_form: "ACUTE", oe_stage: "NOT_STATED", quote_status: "EXACT", ...o });
  const v = (state, ct, pert = "DRUG_GIVEN") => ({ final_state: state, claim_type: ct, load_bearing: false, labels: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "ACUTE", perturbation: pert } });
  const items = [
    it("L1"), it("L2", { run: "W4R1", wing: "4" }),                                              // same key, two cleared findings -> one edge
    it("L3", { pmid: "2", relation: "FAILS_TO_TREAT", polarity: "NULL_RESULT" }),                  // normalised to TREATS/NULL_RESULT
    it("L4", { pmid: "3" }), it("L5", { pmid: "3" }),                                              // 1 cleared vs 1 rejected -> contested
    it("L6", { pmid: "4" }),                                                                       // background -> excluded
    it("L7", { pmid: "5", from_perturbation_hint: "BLOCKADE_OR_INHIBITION" }),                     // proposal + alias hint
  ];
  const vm = new Map([["L1", v("CLEARED", "FINDING")], ["L2", v("CLEARED", "FINDING")], ["L3", v("CLEARED", "FINDING")],
    ["L4", v("CLEARED", "FINDING")], ["L5", v("REJECTED", "FINDING")], ["L6", v("CLEARED", "BACKGROUND")], ["L7", v("CLEARED", "PROPOSAL", "NOT_APPLICABLE")]]);
  const { edges, excluded } = stageEdges(items, vm);
  assert.equal(edges.length, 3);
  const e1 = edges.find((e) => e.pmid === "1"); assert.deepEqual(e1.lead_ids, ["L1", "L2"]); assert.deepEqual(e1.wings, ["1", "4"]); assert.equal(e1.tier_cap, "T1");
  const e2 = edges.find((e) => e.pmid === "2"); assert.equal(e2.relation, "TREATS"); assert.equal(e2.polarity, "NULL_RESULT"); assert.equal(e2.relation_normalised, true);
  const e5 = edges.find((e) => e.pmid === "5"); assert.equal(e5.epistemic, "SPECULATIVE"); assert.equal(e5.tier_cap, null); assert.equal(e5.perturbation, "BLOCKADE_OR_INHIBITION");
  assert.ok(excluded.some((x) => x.reason === "CONTESTED_BY_PANEL"));
  assert.ok(excluded.some((x) => x.reason === "BACKGROUND_CLAIM" && x.lead_id === "L6"));
});

let fail = null;
for (const [name, fn] of cases) { try { fn(); } catch (e) { fail = `${name}: ${e.message}`; break; } }
if (fail) { console.error("selftest-v2 FAIL -- " + fail); process.exit(1); }
console.log(`selftest-v2 PASS (${cases.length} cases)`);
