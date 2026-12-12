# G0 v3 — triple-check report (2026-10-05)

**What ran:** a second panel pass judged each staged G0 v2 edge itself (the FROM–RELATION–TO triple,
polarity, perturbation, species and clinical form) against its paper's title and abstract, plus the
corrupted calibration edges, under registration `3f4c7c8` (amendment 1, `70a26a9`: a pid hand-off
between panel drivers, made before any panel call). J1 `z-ai/glm-5.3-flash` and J2
`anthropic/claude-opus-5.5` judged every item; the arbiter `openai/gpt-6-astra` decided every item
without a unanimous FAITHFUL or NOT_FAITHFUL; J1 and J2 judged the POS and NEG items again for TF4.
T4 (node mapping, promotion dry-run) is deferred by maintainer decision D5.

- **Verdict: PASS.** TF1, TF2, TF4 (J1) and TF6 pass; no metric failed.
- **TF8:** among all staged edges, the wing 7 edges and the persistence edges, most are TF_CLEARED
  (TF8 row; the state table below gives every final state).
- **Abstentions:** J2's content filter fired on a few first-pass items and on none in the repeat
  pass (TF5), far less often than on v2's claim prompts; the arbiter rejected each of those edges.

**Read with these caveats:**
- The POS labels come from a delegated model review by Opus, the same family as J2.
- The NEG corruptions are synthetic edits. The panel cleared one POL corruption (TF3) and three
  KNOWN edges whose review codes are a lost sign, a vague encoding and a polarity convention (TF7).
- Two calibration items are unscored on an audit made after a gate's verdicts were known (P3);
  scored, TF1 and TF2 would still pass (the all-item values in their rows).
- Nothing has been promoted: nothing was written to `graph/`, and box B1 stays unticked.

<!-- METRICS:BEGIN -->
**Verdict: PASS** · registration schema-g0-v3 · tools commit 70a26a9 · first-pass items 208/208, repeat 48/48

| Id | Metric | Value | Result |
|---|---|---|---|
| TF1 | Sensitivity: TF_CLEARED among scored POS | 23/23 = 100.0% (all 24: 23/24) | pass (≥ 80.0%) |
| TF2 | Specificity: not TF_CLEARED among scored NEG | 22/23 = 95.7% (all 24: 22/24) | pass (≥ 90.0%) |
| TF3 | Catch per corruption type (scored) | DIR 6/6; ENT 5/5; POL 5/6; REL 6/6 | reported; below two thirds: none |
| TF4 | Repeat κ on the verdict, 48 POS+NEG items | J1 0.918 (n 48); J2 1.000 (n 48; abstained on 0 items) | J1 pass (≥ 0.7); J2 reported |
| TF5 | Abstentions (filtered), first pass / repeat | j1 0 / 0; j2 3 / 0; arbiter 0 / 0 | reported |
| TF6 | v3 panel spend | $3.3189 of $25 | pass |
| TF7 | KNOWN items not TF_CLEARED | 4/7 | reported |
| TF8 | Staged edges TF_CLEARED: all / wing 7 / persistence | 138/184 / 34/41 / 8/10 | reported |

| Final state | TF_CLEARED | TF_REJECTED | TF_INSUFFICIENT | TF_NO_ABSTRACT | MISSING |
|---|---|---|---|---|---|
| POS (24) | 23 | 1 | 0 | 0 | 0 |
| NEG (24) | 2 | 22 | 0 | 0 | 0 |
| KNOWN (7) | 3 | 4 | 0 | 0 | 0 |
| All staged edges | 138 | 44 | 2 | 0 | 0 |
| Wing 7 (41) | 34 | 7 | 0 | 0 | 0 |
| Persistence (10) | 8 | 1 | 1 | 0 | 0 |
| FINDING (142) | 115 | 25 | 2 | 0 | 0 |
| PROPOSAL (42) | 23 | 19 | 0 | 0 | 0 |

Staged edges TF_CLEARED with claim_type FINDING: 115. Persistence = labels.clinical_form or oe_form PERSISTENT_POST_WITHDRAWAL, or oe_stage PERSISTENCE: clinical_form 1, oe_form 2, oe_stage 10 edges (union 10).

TF3 states by type: DIR: TF_REJECTED 6; ENT: TF_REJECTED 5; POL: TF_CLEARED 1, TF_REJECTED 5; REL: TF_REJECTED 6. Unscored (amendment 2): X-36d46b0618, X-dd887b0c00.

TF5 final states of first-pass items where a seat abstained: j1: none; j2: TF_REJECTED 3; arbiter: none. Staged edges with J2 filtered: 3, of which not TF_CLEARED: 3. Other seat failures (first / repeat): transport j1 0/0, j2 0/0, arbiter 0/0; unparseable j1 4/1, j2 0/0, arbiter 0/0; invalid quote j1 0/0, j2 6/0, arbiter 0/0. Arbiter calls (first pass): 28.

TF6 spend by seat: arbiter $0.4273 (28 calls); j1 $0.2024 (276 calls); j2 $2.6891 (256 calls). TF_REJECTED staged edges by problem: NOT_IN_ABSTRACT 2, OTHER 1, PERTURBATION_LOST 2, POLARITY_WRONG 7, RELATION_TOO_STRONG 22, WRONG_ENTITY 10.

TF7 KNOWN items: X-0d873bccda TF_REJECTED RELATION_TOO_STRONG [PROPOSAL_STAGED_AS_FINDING]; X-58b8de881c TF_REJECTED RELATION_TOO_STRONG [PROPOSAL_STAGED_AS_FINDING]; X-850a1f7a57 TF_CLEARED [ENCODING_SIGN_LOST]; X-a44b02f771 TF_CLEARED [ENCODING_VAGUE]; X-be62e05088 TF_REJECTED RELATION_TOO_STRONG [OVERREAD_OFF_TOPIC]; X-c6b9f4b4df TF_CLEARED [RELATION_POLARITY_CONVENTION]; X-d5b36e77ce TF_REJECTED RELATION_TOO_STRONG [DUPLICATE_PAPER_OF_9, PROPOSAL_STAGED_AS_FINDING].
<!-- METRICS:END -->
