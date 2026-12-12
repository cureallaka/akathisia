#!/usr/bin/env node
// test_consensus_vs_gated.mjs — offline unit tests for the T2 tool's statistics
// and tokenization (no network, no ledgers needed).
//
//   node engine/tools/test_consensus_vs_gated.mjs
import assert from "node:assert/strict";
import { fisherOneSided, tokens, containment, THRESHOLD } from "./consensus_vs_gated.mjs";

// 1. Known 2x2 tables, probabilities derivable by hand from the hypergeometric:
//    (2,0,0,2): margins (2,2,2,2,4); P(X=2)=C(2,2)C(2,0)/C(4,2)=1/6 -> P(X>=2)=1/6.
//    (3,1,1,3): margins (4,4,4,4,8); P(X>=3)=(16+1)/70=17/70.
//    (4,0,1,3): margins (4,4,5,3,8); P(X>=4)=C(4,4)C(4,0)/70=1/70.
assert.ok(Math.abs(fisherOneSided(2, 0, 0, 2) - 1 / 6) < 1e-9);
assert.ok(Math.abs(fisherOneSided(3, 1, 1, 3) - 17 / 70) < 1e-9);
assert.ok(Math.abs(fisherOneSided(4, 0, 1, 3) - 5 / 70) < 1e-9);

// 2. Symmetric table: P(X>=5) for (5,5,5,5) = 124130/184756 ~ 0.67186
//    (upper half of a symmetric hypergeometric + half the mode).
assert.ok(Math.abs(fisherOneSided(5, 5, 5, 5) - 124130 / 184756) < 1e-9);

// 3. Degenerate margins: X has support on a single point -> tail = 1.
assert.ok(Math.abs(fisherOneSided(3, 0, 4, 0) - 1) < 1e-9);

// 4. Strong opposite-direction association: replicated never contradicted (a=0)
//    while proposed mostly are -> the upper tail from 0 covers ~everything -> p ~ 1.
const p4 = fisherOneSided(0, 10, 8, 2);
assert.ok(p4 > 0.99, "a=0 upper tail ~ 1, got " + p4);

// 5. Tokenization: plural fold, stop words, receptor spellings agree across
//    hyphen styles ("5-HT2A" == "5ht2a" -> token "5ht2a").
const t = tokens("D2-Receptors and the 5-HT2A Serotonin Receptors");
assert.ok(t.has("d2") && t.has("5ht2a"));
assert.ok(!t.has("the") && !t.has("and"));
assert.deepEqual([...tokens("5ht2a")], [...tokens("5-HT2A")]);

// 6. Containment directionality.
assert.equal(containment(tokens("locus coeruleus"), tokens("locus coeruleus noradrenergic hyperactivity")), 1);

console.log("ok — fisher exact on known 2x2 + degenerate cases; tokens; containment");
