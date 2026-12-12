# akaprobe topics-queue (candidate clusters, owner-gated)

Every entry: cluster, why it is queued, deliverable, model plan, status.
**No OE asks without maintainer authorization** (AGENTS.md rule 8); direct maintainer
commissions are logged per-thread in the convo's `context.md`.

| # | cluster | why queued | deliverable | model plan | status |
|---|---|---|---|---|---|
| 0 | `niacin-flushing` | The unit test. The maintainer's 2026-11 hand-run chat is the reference artifact; the pipeline must reproduce (or measurably fail to reproduce) its correction event. Corpus: 28 users, 16 pos / 3 neg. | probe -> 3-turn protocol -> adjudication + replication note vs the reference chat | t1 sackett, t2 snow (-ModelOnce), t3 sackett | **HARVESTED 2026-11-29** (correction event class reproduced; see adjudication.json replication_note) |
| 1 | `magnesium` | Largest R2 (state-or-nutrient) cluster (213 users, 82 pos / 25 neg); no established akathisia mechanism; high expectancy/nutrient-deficit confound interest | probe -> 3-turn protocol -> adjudication | t1 sackett, t2 snow, t3 sackett | **HARVESTED 2026-11-29** (2 corrections, 13 removals; counterpart recomputed the denominators itself) |
| 2 | `iron` | R2 cluster (47 users, 19 pos / 3 neg); ties to the corpus's ferritin-D2 hypothesis line (HB-09); lowest-negatives R2 cluster | probe -> 3-turn protocol -> adjudication | t1 sackett, t2 snow, t3 sackett | **HARVESTED 2026-11-29** (1 correction, 11 removals; independent-arrival event: iron-D2/A1 biology surfaced without the withheld corpus hypothesis) |
| 3 | `taurine` | R2 (26 users, 12 pos / 3 neg); community miracle-adjacent claims; small | probe -> 3-turn protocol | sackett throughout | queued |
| 4 | `zinc` | R2 (27 users, 11 pos / 2 neg) | probe -> 3-turn protocol | sackett throughout | queued |
| 5 | `cyproheptadine` | R1 with literature precedent (5-HT2A antagonism); the corpus's own positives (21/5) vs the trial literature make a good divergence test | probe -> 3-turn protocol | sackett throughout | **HARVESTED 2026-11-29** (divergence on the record: counterpart surfaced the trial literature itself, incl. the NMA null for cyproheptadine AND a newer 50-patient placebo-controlled trial it had to correct itself on; 2 corrections, 7 removals) |
| 6 | `propranolol` | The evidence-backed anchor (841 users, 341 pos / 109 neg). NOT a miracle probe: run late, as the calibration row - if the pipeline cannot reproduce the known beta-blocker story honestly, the pipeline's probes are untrustworthy | probe -> 3-turn protocol | sackett + snow verification | queued (deliberately LAST) |
| 7 | `niacinamide` | The negative-contrast cluster (6 users, 1 pos / 3 neg) against niacin's 16/3; tests whether the pipeline handles "the corpus says this mostly did NOT work" honestly | probe -> 3-turn protocol | sackett throughout | **HARVESTED 2026-11-29** (negative-contrast test PASSED: no mechanism manufactured; counterpart added a worsening-predicting missing mechanism and withdrew its own binomial over-read; 1 correction, 7 removals) |
| - | episode-level relief pass (v1) | latency / reproducibility / habituation at corpus scale (deterministic lexer mirroring akalist's re-trigger extractor). Needed before any reproducibility probe can carry real fields | new extraction pass spec + run | none (no LLM in write path) | NOT BUILT (v0 nulls are data) |
| - | crossref validation for citations | akapath's cite-oe-artifacts machinery pointed at harvested adjudications | tools addition | none | queued |

Autonomous seeding cap: 2 new probe convos/day (AGENTS.md rule 8). Rows 0-2 ran
under the maintainer's 2026-11-29 in-chat commission ("…", accepting the
3-5-pilot offer); logged per-thread in each convo's context.md.
