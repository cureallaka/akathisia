# P6 — the comparator comparison (P6-COMPARISON)

<!-- BEGIN GENERATED (runs/P6/render_report.py from runs/P6/counts.json + runs/P6/overlap.json) -->

Seal: verified OK before any file was opened (`runs/P6/seal-verify.json`; `registry/unseal-2026-10-12.json`).

### Claims and entity mentions (private claim lists, measured here)

| measure | lab | cleanslate |
|---|---|---|
| claims | 45 | 41 |
| claims with a mapped entity | 45 | 41 |
| claims with only unmapped entities | 0 | 0 |
| entity mentions, total | 265 | 259 |
| entity mentions, mapped EXACT | 224 | 223 |
| entity mentions, mapped RELATED | 13 | 9 |
| entity mentions, unmapped | 28 | 27 |

COMPARATOR_ONLY entities (names stay private): lab 13, cleanslate 13, union 19.

### P5o candidates under ALL_M1 — overlap labels

| label | lab | cleanslate |
|---|---|---|
| MENTIONED_SAME_SIGN | 1 | 1 |
| MENTIONED_OPPOSITE_SIGN | 0 | 0 |
| MENTIONED_UNSIGNED | 7 | 3 |
| NOT_MENTIONED | 225 | 229 |
| candidates in the mapping set | 233 |  |
| candidates mentioned by either lab | 8 |  |
| candidates with mixed same/opposite signs in a lab | 0 |  |

Every candidate's P5o standing is null (shortlist answer NO_CANDIDATE); the failure reasons are copied from `runs/P5O/shortlist.json`. Rows below: the candidates mentioned by either lab (the full 233-row table is `runs/P6/overlap.json`).

| candidate id | lab (same/opposite/unsigned) | cleanslate (same/opposite/unsigned) | P5o failure reasons |
|---|---|---|---|
| fam:FPLX:ADRB | MENTIONED_UNSIGNED (0/0/1) | NOT_MENTIONED (0/0/0) | E_NEG |
| uniprot:P07550 | MENTIONED_UNSIGNED (0/0/2) | NOT_MENTIONED (0/0/0) | E_NEG |
| uniprot:P08908 | MENTIONED_UNSIGNED (0/0/1) | NOT_MENTIONED (0/0/0) | TRIGGER_CLASSES, N2, GATE_G5 |
| uniprot:P14416 | MENTIONED_SAME_SIGN (13/0/16) | MENTIONED_SAME_SIGN (11/0/9) | N2, E_NEG |
| uniprot:P21728 | MENTIONED_UNSIGNED (0/0/12) | MENTIONED_UNSIGNED (0/0/11) | N2, E_NEG |
| uniprot:P28223 | MENTIONED_UNSIGNED (0/0/5) | MENTIONED_UNSIGNED (0/0/2) | TRIGGER_CLASSES, N1, N2, E_NEG, GATE_G5 |
| uniprot:P35462 | MENTIONED_UNSIGNED (0/0/7) | MENTIONED_UNSIGNED (0/0/4) | TRIGGER_CLASSES, N1, N2, E_NEG, GATE_G5 |
| uniprot:P63096 | MENTIONED_UNSIGNED (0/0/1) | NOT_MENTIONED (0/0/0) | N1, N2, E_NEG |

### V-B reference links — asserted or not

| link | lab | cleanslate |
|---|---|---|
| VB1 | ASSERTED | NOT_ASSERTED |
| VB2 | NOT_ASSERTED | NOT_ASSERTED |
| VB3 | NOT_ASSERTED | NOT_ASSERTED |
| VB4 | NOT_ASSERTED | NOT_ASSERTED |
| VB5 | NOT_ASSERTED | NOT_ASSERTED |
| VB6 | NOT_ASSERTED | NOT_ASSERTED |
| VB7 | NOT_ASSERTED | NOT_ASSERTED |
| VB8 | NOT_ASSERTED | NOT_ASSERTED |
| VB9 | NOT_ASSERTED | NOT_ASSERTED |
| VB10 | NOT_ASSERTED | NOT_ASSERTED |

### Registered pilot chains (PILOT-SYNTHESIS-2026-10-08.md, EXPLORATORY)

| chain | as registered | lab | cleanslate |
|---|---|---|---|
| C1 | haloperidol -> indirect-pathway MSNs -> aversive internal state (marker bridge) | NOT_ASSERTED | NOT_ASSERTED |
| C2 | haloperidol -> striatum -> pallidum -> subthalamic nucleus -> parkinsonism | NOT_ASSERTED | NOT_ASSERTED |
| C3 | lasting D2 rise after haloperidol withdrawal -> motor constructs | ASSERTED | NOT_ASSERTED |

### Gap-register categories (runs/P5O/gaps.json)

| category | lab | cleanslate |
|---|---|---|
| UNASSESSABLE_BY_GATE | NOT_ASSERTED (0 claims) | NOT_ASSERTED (0 claims) |
| ROLE_DRUGS_NO_START | ASSERTED (1 claims) | ASSERTED (1 claims) |
| ENGAGEMENT_UNKNOWN | ASSERTED (2 claims) | ASSERTED (1 claims) |
| DEFERRED_STATE_SPECIFIC | ASSERTED (1 claims) | ASSERTED (2 claims) |
| UNVERIFIED_TRIPLES | NOT_ASSERTED (0 claims) | ASSERTED (1 claims) |

<!-- END GENERATED -->

## What the comparison shows, and what it does not

The two named reports were read under the maintainer's P6-ACCESS grant, after the seal had been verified; the paths read are recorded in the unseal record. The comparison is descriptive: it reports where the comparator and the registered run P5o overlap and diverge, using ids, labels and counts. It scores nothing and ranks nothing.

Standing and disclosures: the comparator's independence is partial, as `registry/sealed.json`'s `standing` field describes it — OpenEvidence was load-bearing in both labs and also informed this program's design, the labs and this program draw on the same model families and literature, and cleanslate's seed list came from a sister project's retrieval. The 2026-10-06 exposure of the orchestration session stands unchanged in `registry/sealed-exposures.json`. Agreement is not evidence. Divergence is not a refutation. Neither side is ground truth.

Claim-level descriptions of the comparator reports stay in the private claim lists, outside every repo (content firewall, brief §0 rule 8).

Where the substance lives: the private claim lists (path in `registry/unseal-2026-10-12.json` and in the worker's final report) hold the claim-level comparison; the comparator-only entity names stay private, with their counts in the tables above; `runs/P6/overlap.json` carries every candidate row, including the unmentioned ones.
