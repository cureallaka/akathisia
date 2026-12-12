# akawors §7.1 dry run — defect list (owner-review artifact)

Run: `retrigger-dryrun-2026-10-19` · scope: n=30 kratom-class candidates ·
extractor: deterministic-lexer-v0 · all eight gates enforced, none triggered.
This file is the spec §7.1 deliverable: the run record plus a defect list. It
records what the lexer visibly cannot do, so the next pass can budget for it —
these are defects of the pilot tool, not findings about akathisia.

## Defects

1. **Class-S saturation is an artifact of the pilot's scope, not a finding.**
   The candidate pool is class-B sweep docs + the ledger, both selected BY
   re-trigger language about pilot-scope (class-S-heavy) agents. The contrast's
   S-share 0.99 with CI [0.97, 0.97] is selection, not pharmacology. §7.4 (the
   incident-trigger arm) is the control; until it runs, AW-P1 is UNTESTED.
2. **No negation handling.** "X didn't help" and "X made it worse" are both
   matches near an agent token. The `worse_prior_narrated` field and
   `attribution_confidence` are keyword-verified but not negation-aware.
3. **Alias crosswalk is coarse.** Generic "kratom" mentions cannot resolve the
   lexicon's deliberate low-dose-pain vs high-dose-recreational split; all carry
   `class_disputed: true`. Alcohol resolves to the disputed `alcohol-as-agent`
   token (34 authors land there). "Stimulant" is deliberately UNRESOLVED
   (4 candidates routed to lexicon_gats — the lexicon's two stimulant tokens are
   not resolvable from a generic mention).
4. **`co_medication_at_onset` is co-occurrence, not a medication list.** It
   lists pilot-scope aliases present in the same text; it is not parsed dosing
   or timing. Empty array is data, not omission.
5. **`episode_index_within_author` is candidate-set-scoped**, not corpus-history
   scoped. An author's true episode order is unknown from these candidates
   alone; the index is ordering evidence within this run's candidate set.
6. **`healed_context: unspecified` dominates** (54/83 kratom doc-episodes) —
   the lexer's healed-context regexes are conservative by design; the honest
   miss-rate is carried rather than papered over with inference.
7. **Excerpt provenance is word-capped but not privacy-gate-reviewed.** The
   formal gate (`evaluation/gates/gate_privacy.py`) has not run on this output;
   a clean run there remains a precondition for any public shipping.
8. **Reddit comment map is 41,375 of 40,621 lines expected** — the map loaded
   41,375 keys, slightly more than the sweep's doc count because the map indexes
   every parsed line while the sweep's funnel counts text-bearing docs. No data
   loss; recorded so the number is not mysterious.

## What would kill the pilot's value (spec §10 check)

- §7.4 has not run, so the discriminating prediction is untested, not failed.
- The episode-pair structure is thin but real (74 pairs from 36 authors, 72
  same-agent); whether it survives §7.4's incident arm is the next decision.
- Privacy gate: satisfied structurally (≤12-word excerpts); the formal gate run
  is still required before anything ships.

## Recommendation recorded for the maintainer

§7.2/§7.3 pilot outputs are produced and gated; the next increment is §7.4
(incident-trigger arm) before any reading of the S/T marginal — per spec §10,
the marginal without its control arm is an artifact of scope.
