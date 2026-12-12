# G0 v2 — fix pass report (2026-10-04)

**What this is:** the fix pass for the five problems in `../REVIEW-2026-10-04.md`. Nothing new was
asked of OpenEvidence; v2 re-uses G0's 25 answers and their grounding. v1 is unchanged. Nothing has
been written into `graph/`, and box B1 stays unticked.

**What changed:**
1. **Name resolution:** a reviewed alias table, name variants, the ChEMBL synonym bug fixed, an
   own-ontology filter for OLS4, and existing graph receptors reused.
2. **The judge prompts** now carry explicit over-reading rules and two new labels: `claim_type`
   (FINDING, PROPOSAL or BACKGROUND) and `perturbation`.
3. **A hard calibration set** of 22 items: 13 overstated claims and 9 accurate ones.
4. **Staging** writes one edge per distinct finding. Background statements are excluded, and so
   are findings the panel contested. Proposals are marked SPECULATIVE with no tier.
   FAILS_TO_TREAT is re-expressed as TREATS.

Registration `37a0b65` came before the first v2 panel call. Two amendments followed, both before
any metric was computed. Amendment 1 (`e30c431`) re-ran items with empty seat-J2 answers.
Amendment 2 (`dc84170`) found those answers were the provider's content filter refusing Opus on
ordinary pharmacology abstracts. It aborted the re-run and restored the original rows, with J2
counted as abstaining.

**Read with these caveats:**
- **J2 abstained on 117 of 510 lead items (23%).** Of those, 52 still cleared through J1 plus the
  arbiter (two other families), 48 ended INSUFFICIENT and 17 REJECTED. The one hard positive that
  failed (H19) is a J2 abstention on a load-bearing item.
- **The panel still judges the claim sentence, not the FROM–RELATION–TO triple.** An edge can
  carry a well-supported claim under a wrongly encoded triple. One review example (rat "anxiety
  model" → haloperidol INDUCES akathisia) is now staged as SPECULATIVE rather than removed.
- **The hard set was written by an Anthropic model on G0's own papers.** J2 is the same family.
- **Remaining work before promotion (B1):**
  - a triple-faithfulness check;
  - a maintainer decision on node types for `local:` ids and composed cell ids;
  - a different route for the filtered J2 items.

<!-- METRICS:BEGIN -->
**Verdict: PASS** · registration schema-g0-v2 · metrics commit dc84170

| Id | Metric | Value | Result |
|---|---|---|---|
| M1 | Grounding yield (carried from v1) | 98.3% | pass |
| M2 | Quote fidelity (carried from v1) | 96.9% | pass |
| M3 | Easy TRUE items cleared | 20/20 | pass |
| M4 | Easy negatives not cleared | 30/30 | pass |
| M5 | Seeded catch (FLIPPED, SWAPPED; FABRICATED carried) | 100.0% | pass |
| M6 | Labels on easy items, species / scope | J1 100.0% / 97.5%; J2 92.5% / 95.0% | pass |
| M7 | Repeat κ on 62 calibration items | J1 1.000; J2 0.972 | pass |
| M9 | v2 panel spend | $12.96 of $20 | pass |
| M10 | Hard negatives not cleared | 13/13 | pass |
| M11 | Hard positives cleared | 8/9 | pass |
| M8 | Node resolution (reported) | v1 101/208 → v2 187/208 | reported |
| M12 | claim_type correct on hard positives (reported) | final 88.9%; J1 100.0%; J2 88.9% | reported |

Hard set by type (cleared/items): ACCURATE 8/9; ANIMAL_AS_HUMAN 0/2; ASSOCIATION_AS_CAUSE 0/1; BACKGROUND_AS_FINDING 0/1; EPS_AS_AKATHISIA 0/3; MAGNITUDE_INFLATION 0/1; NS_AS_SIGNIFICANT 0/1; OPEN_AS_CONTROLLED 0/1; OTHER_CONDITION_AS_AKATHISIA 0/1; PROPOSAL_AS_FINDING 0/2.

Leads, first pass: CLEARED 382, INSUFFICIENT 58, REJECTED 70. Cleared leads by claim_type: BACKGROUND 6, FINDING 300, PROPOSAL 76. Lead repeat agreement (51 items): J1 94.1%, J2 100.0%.

Staged: 184 distinct edges from 106 papers; by effect class DRUG_EFFECT 71, MECHANISM 113; by claim_type FINDING 142, PROPOSAL 42; excluded BACKGROUND_CLAIM 6, CONTESTED_BY_PANEL 14.
<!-- METRICS:END -->
