# Mechanism Map P0 — completion run (HANDOFF-2026-10-04)

## What ran
This run closed the Mechanism Map P0 items left open: the arbiter-seat gate, bridge sources and
mapping review, earliest-paper anchors, the new-drug set, cause-side controls and engagement
sources, then the maintainer's follow-ups. Every number is in the generated block below.

## Gate
The served check first stopped Sol on a correctly routed call billed a prompt-cache write; priced
for cache reads and writes (amendment 1), Sol and Sol Pro each fell one positive short of TF1.
An audit of every gate item (amendment 2) dropped items rendered with the invalid form DISAGREE
and two faulty ones, kept two suspects as sound, and Sol then passed a fresh run on the corrected
set. Sol is the registered arbiter; the P0 task panels were adjudicated by Astra, registered then.

## Coverage
All bridge constructs but one have panel-cleared B-side sources; the unusable mappings stay
unusable after review, and a new replacement mapping gives relief-by-movement a usable
alternative. Most drug and chemical facts gained an earliest anchor without changing any held-out
set. Most new drugs have no cleared placebo comparison, in abstracts or US labels, and stay MIXED,
excluded from scoring. Review vetoed chlorpromazine as a cause-side control.

## Caveats
- The gate set came from G0's own papers and was audited by a model (Claude Opus 5.5) after the
  candidates' verdicts were known; the delegated reviews were also made by a model, not a human.
- C-side items are load-bearing: the arbiter can reject but never clear them.
- No J2 content-filter abstention occurred; spend stayed far below the box A2 caps.
- P0 is not registered: G0 v3 has not produced its triple-check file (tf.jsonl).

<!-- BEGIN GENERATED (tools/panel/p0-report.mjs) -->
### Arbiter-seat gate (P5)

| Candidate | TF1 | TF2 | DIR | ENT | REL | POL | Final states | Run | Spend (seat ledger, USD) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| openai/gpt-6.1-sol | 0.0833 | 0.125 | 2 | 1 | 0 | 0 | 5 | BLOCKED_ROUTING | 0.0558 | BLOCKED (routing) |
| openai/gpt-6.1-sol-pro | 0.7917 | 1 | 6 | 6 | 6 | 6 | 48 | COMPLETE | 2.1561 | FAIL |

Bars: TF1 ≥ 0.8, TF2 ≥ 0.9, each type ≥ 4 of 6.

Re-run under amendment 1 (served check priced for cache reads and writes; maintainer, 2026-10-04):

| Candidate | Source | TF1 | TF2 | DIR | ENT | REL | POL | Final states | Run | Spend (seat ledger, USD) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|
| openai/gpt-6.1-sol | SEATCAL-A1 re-run | 0.7917 | 0.9583 | 6 | 5 | 6 | 6 | 48 | COMPLETE | 0.753 | FAIL |
| openai/gpt-6.1-sol-pro | SEATCAL (standing; not re-run under amendment 1) | 0.7917 | 1 | 6 | 6 | 6 | 6 | 48 | COMPLETE | 2.1561 | FAIL |

Amendment 1 result: `openai/gpt-6-astra`.

Amendment 2 (maintainer-delegated): audit of all 48 items, {"NEG:EXCLUDE":5,"NEG:KEEP":19,"POS:EXCLUDE":2,"POS:KEEP":22}; excluded by reason {"ANIMAL_PROXY_MODEL_ENCODED_AS_AKATHISIA":1,"ENT_REPLACEMENT_NEAR_SYNONYM_OF_ABSTRACT_TERM":1,"INVALID_FORM_VALUE_DISAGREE":5}. Fresh runs on the kept items:

| Candidate | TF1 | TF2 | DIR | ENT | REL | POL | Final states | Run | Spend (seat ledger, USD) | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| openai/gpt-6.1-sol | 0.8636 | 1 | 4/4 | 5/5 | 5/5 | 5/5 | 41 | COMPLETE | 0.5539 | PASS |
| openai/gpt-6.1-sol-pro | — | — | — | — | — | — | — | — | — | NOT_RUN |

Sensitivity (earlier complete runs re-scored on the kept items; not used): openai/gpt-6.1-sol (SEATCAL-A1 run) TF1 0.8636, TF2 1, PASS; openai/gpt-6.1-sol-pro (SEATCAL run) TF1 0.8636, TF2 1, PASS.

Registered arbiter: `openai/gpt-6.1-sol` (bars for amendment 2: TF1 ≥ 0.8, TF2 ≥ 0.9, each type ≥ 2/3 of its kept items).

### Bridge (P6)

| C-term / mapping | Construct | Sources | Review | Unusable |
|---|---|---|---|---|
| c:subjective-restlessness M1 | construct:aversive-internal-state | 3 | CLEARED | no |
| c:subjective-restlessness M2 | construct:anxiety-like-arousal | 3 | INSUFFICIENT | yes |
| c:subjective-restlessness M3 | construct:interoceptive-distress | 3 | CLEARED | no |
| c:objective-restless-movement M1 | construct:locomotor-hyperactivity | 3 | CLEARED | no |
| c:objective-restless-movement M2 | construct:failed-motor-suppression | 3 | CLEARED | no |
| c:objective-restless-movement M3 | construct:repetitive-motor-output | 3 | CLEARED | no |
| c:relief-by-movement M1 | construct:movement-feedback-relief | 2 | CLEARED | no |
| c:relief-by-movement M2 | construct:prediction-mismatch-reduction | SEARCHED_NOT_FOUND | INSUFFICIENT | yes |
| c:relief-by-movement M3 | construct:movement-negative-reinforcement | 2 | INSUFFICIENT | yes |
| c:relief-by-movement M4 | construct:rhythmic-motion-calming | 1 | CLEARED | no |

| Separability endpoint | Gate | Sources |
|---|---|---|
| construct:orofacial-dyskinesia | G10 | 3 |
| construct:urge-to-move-at-rest-circadian | G11 | 3 |
| construct:drug-induced-parkinsonism | G1 | 3 |

| Panel | Rows | Final states | Arbiter calls | J2 filtered | Quote-invalid |
|---|---|---|---|---|---|
| construct-source | 113 | {"CLEARED":71,"REJECTED":42} | 10 | 0 | 0 |
| mapping-review | 9 | {"CLEARED":6,"INSUFFICIENT":3} | 3 | 0 | 0 |

### Anchors and held-out facts (P7)

Anchor lines: 37 ({"CLEARED":29,"NOT_FOUND":8}); by role: {"CAUSE_NULL_EVIDENCE:NOT_FOUND":1,"CONTROL_TREAT_NULL:CLEARED":5,"CONTROL_TREAT_NULL:NOT_FOUND":4,"SEED_CAUSE:CLEARED":10,"SEED_TREAT:CLEARED":14,"SEED_TREAT:NOT_FOUND":3}.

| Cutoff | Before anchors | After anchors | Held out after |
|---|---|---|---|
| 2006-01-01 | {"EXCLUDED_PRIOR_MENTION":12,"HELD_OUT":6,"IN_SLICE":29} | {"EXCLUDED_PRIOR_MENTION":6,"HELD_OUT":6,"IN_SLICE":35} | Gabapentin enacarbil, Lurasidone, antipsychotic dose increase, antipsychotic dose reduction, cariprazine, intracellular iron ion homeostasis |
| 2011-01-01 | {"EXCLUDED_PRIOR_MENTION":10,"HELD_OUT":5,"IN_SLICE":32} | {"EXCLUDED_PRIOR_MENTION":5,"HELD_OUT":5,"IN_SLICE":37} | Gabapentin enacarbil, antipsychotic dose increase, antipsychotic dose reduction, cariprazine, intracellular iron ion homeostasis |
| 2016-01-01 | {"EXCLUDED_PRIOR_MENTION":9,"HELD_OUT":4,"IN_SLICE":34} | {"EXCLUDED_PRIOR_MENTION":3,"HELD_OUT":4,"IN_SLICE":40} | Gabapentin enacarbil, antipsychotic dose increase, antipsychotic dose reduction, intracellular iron ion homeostasis |

### New drugs (P8) and cause-side controls (P9)

Universe: 242 drugs (ChEMBL_37); no trial record: 6. New per cutoff: {"2006-01-01":25,"2011-01-01":10,"2016-01-01":4}. Verdicts: {"ELEVATED":3,"MIXED":22}; MIXED with no CLEARED paper: 17.

| ChEMBL | Drug | First trial | New for | CLEARED / papers | Verdict |
|---|---|---|---|---|---|
| CHEMBL818 | iobenguane | 2009-08-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL178803 | blonanserin | 2009-01-01 | 2006-01-01 | 3 / 4 | MIXED |
| CHEMBL209821 | naluzotan | 2007-07-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL218166 | bifeprunox | 2008-10-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL372205 | lecozotan | 2008-01-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL419792 | sumanirole | 2007-03-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL596802 | pridopidine | 2010-09-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL1201222 | lisdexamfetamine | 2007-03-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL1201776 | tapentadol | 2007-07-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL1237021 | lurasidone | 2009-06-01 | 2006-01-01 | 8 / 8 | ELEVATED |
| CHEMBL1672054 | casopitant | 2009-06-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL2028019 | cariprazine | 2014-02-01 | 2006-01-01, 2011-01-01 | 8 / 8 | ELEVATED |
| CHEMBL2103832 | pardoprunox | 2009-01-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL2103857 | edivoxetine | 2010-04-01 | 2006-01-01 | 0 / 0 | MIXED |
| CHEMBL2104993 | vortioxetine | 2012-04-01 | 2006-01-01, 2011-01-01 | 0 / 0 | MIXED |
| CHEMBL2105760 | brexpiprazole | 2015-05-01 | 2006-01-01, 2011-01-01 | 8 / 8 | ELEVATED |
| CHEMBL2110900 | dapoxetine | 2006-01-01 | 2006-01-01 | 1 / 1 | MIXED |
| CHEMBL2111101 | pimavanserin | 2007-06-01 | 2006-01-01 | 1 / 1 | MIXED |
| CHEMBL2219425 | aripiprazole lauroxil | 2014-11-01 | 2006-01-01, 2011-01-01 | 4 / 5 | MIXED |
| CHEMBL3306803 | lumateperone | 2016-06-15 | 2006-01-01, 2011-01-01, 2016-01-01 | 2 / 2 | MIXED |
| CHEMBL3707331 | rolapitant | 2011-04-01 | 2006-01-01, 2011-01-01 | 0 / 0 | MIXED |
| CHEMBL3989686 | iferanserin | 2012-02-01 | 2006-01-01, 2011-01-01 | 0 / 0 | MIXED |
| CHEMBL4105630 | zuranolone | 2019-09-05 | 2006-01-01, 2011-01-01, 2016-01-01 | 0 / 0 | MIXED |
| CHEMBL4297646 | ampreloxetine | 2021-01-01 | 2006-01-01, 2011-01-01, 2016-01-01 | 0 / 0 | MIXED |
| CHEMBL4650337 | ulotaront | 2020-04-16 | 2006-01-01, 2011-01-01, 2016-01-01 | 0 / 0 | MIXED |

| Cause-side control | Drug | First trial | Evidence PMIDs |
|---|---|---|---|
| CHEMBL71 | chlorpromazine | 1964-07-06 | 8 |
| CHEMBL12713 | sertindole | 1996-03-01 | 3 |
| CHEMBL14376 | iloperidone | 1995-07-01 | 7 |
| CHEMBL21536 | xanomeline | 1994-10-01 | 3 |

Treatment-side controls (C facts, CONTROL_TREAT_NULL): 9. Incidence panel: {"CLEARED":427,"INSUFFICIENT":11}, arbiter calls 11, J2 filtered 0.

Label route for MIXED new drugs (box H1, registry/newdrugs-label-a1.json): 22 drugs; label verdicts {"ELEVATED":1,"UNRESOLVED":21}; reasons {"LABEL_HIGHER":1,"LABEL_NOT_REPORTED":7,"NO_US_LABEL":14}; after the label route {"ELEVATED":1,"MIXED":21}; resolved: aripiprazole lauroxil ELEVATED.

### Engagement sources (P11)

Drugs: 56 ({"CONTROL":4,"NEW":25,"SEED":29}). Affinity lines: 465 for 41 drugs. PET/SPECT papers judged: 126; CLEARED: 30 for 17 drugs. Label sources: 33 drugs with a US label (registry/label-sources-v1.jsonl).

### All task panels (J1 GLM 5.3 Flash, J2 Opus 5.5, arbiter on splits)

| Panel | Rows | Final states | Arbiter calls | J1 filtered | J2 filtered | Quote-invalid (any seat) | Unparseable (a judge) |
|---|---|---|---|---|---|---|---|
| construct-source | 113 | {"CLEARED":71,"REJECTED":42} | 10 | 0 | 0 | 0 | 0 |
| mapping-review | 9 | {"CLEARED":6,"INSUFFICIENT":3} | 3 | 0 | 0 | 0 | 0 |
| fact-check (anchors) | 178 | {"CLEARED":29,"INSUFFICIENT":34,"REJECTED":115} | 9 | 0 | 0 | 3 | 0 |
| incidence-check | 438 | {"CLEARED":427,"INSUFFICIENT":11} | 11 | 0 | 0 | 0 | 1 |
| occupancy | 126 | {"CLEARED":30,"INSUFFICIENT":4,"REJECTED":92} | 5 | 0 | 0 | 0 | 1 |
| construct-source (replacement M4) | 9 | {"CLEARED":1,"REJECTED":8} | 0 | 0 | 0 | 0 | 0 |
| mapping-review (replacement M4) | 1 | {"CLEARED":1} | 0 | 0 | 0 | 0 | 0 |
| label-incidence (box H1) | 8 | {"CLEARED":8} | 0 | 0 | 0 | 0 | 0 |

### Spend

| Seat-ledger phase | Calls | USD at seat prices | USD OpenRouter-reported | Void calls | By seat |
|---|---|---|---|---|---|
| seatcal-a1:openai/gpt-6.1-sol | 48 | 0.753 | 0.7578 | 0 | arbiter:openai/gpt-6.1-sol 48 calls $0.753 |
| seatcal-a2:openai/gpt-6.1-sol | 41 | 0.5539 | 0.5582 | 0 | arbiter:openai/gpt-6.1-sol 41 calls $0.5539 |
| seatcal:openai/gpt-6.1-sol | 6 | 0.0558 | 0.0565 | 1 | arbiter:openai/gpt-6.1-sol 6 calls $0.0558 |
| seatcal:openai/gpt-6.1-sol-pro | 48 | 2.1561 | 2.1364 | 0 | arbiter:openai/gpt-6.1-sol-pro 48 calls $2.1561 |
| tasks | 1808 | 8.6691 | 8.5711 | 0 | arbiter:openai/gpt-6-astra 38 calls $0.5702; j1:z-ai/glm-5.3-flash 888 calls $0.5772; j2:anthropic/claude-opus-5.5 882 calls $7.5217 |

| Router tier (since f7bab28, all UTC days) | Requests | USD at router prices |
|---|---|---|
| cheap | 889 | 0.5772 |
| frontier | 182 | 18.1651 |
| mid | 883 | 7.522 |

Caps (box A2): tasks $35; calibration {"openai/gpt-6.1-sol":15,"openai/gpt-6.1-sol-pro":20}.

### Owner-delegated reviews (performed by Claude Opus 5.5, a model, not a human)

| Item | Decision |
|---|---|
| bridge c:subjective-restlessness M2 (construct:anxiety-like-arousal) | KEEP_UNUSABLE |
| bridge c:relief-by-movement M2 (construct:prediction-mismatch-reduction) | KEEP_UNUSABLE |
| bridge c:relief-by-movement M3 (construct:movement-negative-reinforcement) | KEEP_UNUSABLE |
| new drugs with verdict MIXED (22) | EXCLUDE_FROM_SCORING |
| cause-side control chlorpromazine (CHEMBL71) | VETO |
| cause-side control sertindole (CHEMBL12713) | KEEP |
| cause-side control iloperidone (CHEMBL14376) | KEEP |
| cause-side control xanomeline (CHEMBL21536) | KEEP |
| J2 substitute seat | NONE_NOW |
| box H1 (openFDA terms) | unticked |

Cause-side controls after review: 3. Licences: INDRA DB (REST) OWNER-APPROVED 2026-10-04 (chat); Complex Portal OWNER-APPROVED 2026-10-04 (chat).

### Registrations

| Stage | State | Files | At |
|---|---|---|---|
| SEATCAL | COMMITTED | 19 | f06fe05 |
| SEATCAL-A1 | COMMITTED | 24 | 69fd622 |
| SEATCAL-A2 | COMMITTED | 35 | c190c2d |
| P0PANEL | COMMITTED | 26 | f2a370b |
| P0PANEL-L | COMMITTED | 37 | eae2731 |
| P0 | NOT REGISTERED: T7 s1 BLOCKED, waiting for G0 v3 discovery/schema/g0/v3/staged/tf.jsonl | — | — |
<!-- END GENERATED -->
