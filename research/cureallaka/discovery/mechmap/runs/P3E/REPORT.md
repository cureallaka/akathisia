# Mechanism Map P3e — report

P3e read the next registered window of the circuit query's relevance order (QF_cell_to_circuit), mapped
necessity and sufficiency findings about behaviour through the readout table, showed bare cell populations and regions
to the judges as their activity, judged the new statements and the re-rendered ones, and built store r3e for P5u.
Every count below is generated from the run's files by `tools/p3e_report.py`.

Caveats that bound every number here:
- R3 reads titles and abstracts only, and the registered query decided which papers were read: a link absent from this
  store may simply be in a paper this window did not reach, or only in a full text.
- "Activity of" is a reading of a bare population or region end, chosen by the program (SPEC v1.10) and shown to the
  judges; a judge clearing it agrees the abstract supports that reading, not that the authors measured activity.
  FORMS_COMPLEX and EXPRESSED_IN statements keep their bare names (brief correction C7).
- A necessity or sufficiency finding is read as a contribution to the construct its behaviour measure maps to
  (CONTRIBUTES_TO for a same-direction phrase, INHIBITS for an opposite one, brief correction C6) and is flagged, so a
  path through it can be counted apart; it is not a dose-response or effect-size claim.
- Seat S decides some items with J1 alone, where J2 abstained on its content filter; the S audit measures S against J2
  but clears nothing.
- The re-rendered statements were judged again under the registered rendering change; their earlier verdicts stay on
  record in store r3d's gate and in their store r3e gate rows (brief correction C8 records why J2 judged them again).

<!-- BEGIN GENERATED (tools/p3e_report.py) -->

Selection: QF_cell_to_circuit esearch count 506, retmax 375, retrieved "2026-10-08", returned 375, sort "relevance", status 200; ranks 126-375 (250); dropped as read by P3a 2, by P3c 2; kept 246, routed B 245, C 1, NO_ABSTRACT 0, NO_RECORD 0; selected 245. Today's ranks 1-125 that are P3c's QF PMIDs: 124.

Extraction (COMPLETE): papers OK 245; statements as extracted 1092; 245 calls, $3.5766 at seat prices (box E5 cap $7), void 0.

Resolution (mentions by kind and outcome, all runs): CELL_POPULATION:AMBIGUOUS 9, CELL_POPULATION:RESOLVED 498, CELL_POPULATION:UNRESOLVED 531, DRUG:AMBIGUOUS 14, DRUG:RESOLVED 2856, DRUG:UNRESOLVED 1202, PLACE:AMBIGUOUS 3, PLACE:RESOLVED 1453, PLACE:UNRESOLVED 248, PROTEIN:AMBIGUOUS 62, PROTEIN:RESOLVED 1310, PROTEIN:UNRESOLVED 506, PROTEIN_FAMILY_OR_COMPLEX:AMBIGUOUS 27, PROTEIN_FAMILY_OR_COMPLEX:RESOLVED 178, PROTEIN_FAMILY_OR_COMPLEX:UNRESOLVED 435, REGION:AMBIGUOUS 1, REGION:RESOLVED 398, REGION:UNRESOLVED 122, SMALL_MOLECULE:RESOLVED 452, SMALL_MOLECULE:UNRESOLVED 282.

Readout candidates (P3e): excluded_judged_all_seven 7, excluded_on_purpose 1, new_items 623, new_phrases 89, new_statements 112, p3e_candidate_statements 120, p3e_distinct_phrases 97. Readout review v5 (COMPLETE): v5_items 623, v5_item_states {"ENTERED": 67, "NOT_ENTERED": 556}, v5_pairs_entered 67, v5_rows 34, v5_multi_phrases 14, j2_calls 114, s_calls 5.

| Table v5 new phrase | construct(s) | direction |
|---|---|---|
| accurate forelimb reaching | drug-induced-parkinsonism | OPPOSITE_DIRECTION |
| all subtypes (axial, limb, orolingual) of aim | repetitive-motor-output | SAME_DIRECTION |
| chronic social defeat stress induced hypolocomotion | locomotor-hyperactivity | OPPOSITE_DIRECTION |
| conditioned place preference (conditioned place preference) | aversive-internal-state | OPPOSITE_DIRECTION |
| contralateral turning behavior | repetitive-motor-output | SAME_DIRECTION |
| directed exploration | anxiety-like-arousal | OPPOSITE_DIRECTION |
| disturbed gait | drug-induced-parkinsonism | SAME_DIRECTION |
| dopaminergic motor stimulation | locomotor-hyperactivity | SAME_DIRECTION |
| dyskinetic episode | failed-motor-suppression | SAME_DIRECTION |
| dyskinetic limb movement | failed-motor-suppression | SAME_DIRECTION |
| expression of signaled active avoidance | aversive-internal-state | SAME_DIRECTION |
| forelimb use | drug-induced-parkinsonism | OPPOSITE_DIRECTION |
| global abnormal involuntary movement score | failed-motor-suppression | SAME_DIRECTION |
| hyperactivity in response to dopamine stimulation | locomotor-hyperactivity | SAME_DIRECTION |
| jumping/escaping behavior | aversive-internal-state | SAME_DIRECTION |
| levodopa induced dyskinesia | failed-motor-suppression | SAME_DIRECTION |
| limb tremor | drug-induced-parkinsonism | SAME_DIRECTION |
| locomotor hypoactivity | locomotor-hyperactivity | OPPOSITE_DIRECTION |
| locomotor performance | drug-induced-parkinsonism | OPPOSITE_DIRECTION |
| locomotor suppression | locomotor-hyperactivity | OPPOSITE_DIRECTION |
| motor activation | locomotor-hyperactivity | SAME_DIRECTION |
| motor function | drug-induced-parkinsonism | OPPOSITE_DIRECTION |
| neuroleptic induced catalepsy | drug-induced-parkinsonism | SAME_DIRECTION |
| peak severity of dyskinesia | orofacial-dyskinesia | SAME_DIRECTION |
| reward | aversive-internal-state | OPPOSITE_DIRECTION |
| signaled active avoidance | aversive-internal-state | SAME_DIRECTION |
| signaled active avoidance response | aversive-internal-state | SAME_DIRECTION |
| signs of parkinsonism | drug-induced-parkinsonism | SAME_DIRECTION |
| stimulation induced movement | drug-induced-parkinsonism | OPPOSITE_DIRECTION |
| stress like effects on rapid eye movement sleep | anxiety-like-arousal | SAME_DIRECTION |
| suppression of erroneous lever pushing during intertrial interval | failed-motor-suppression | OPPOSITE_DIRECTION |
| symptoms of rigidity | drug-induced-parkinsonism | SAME_DIRECTION |
| transient punishment | aversive-internal-state | SAME_DIRECTION |
| turning | repetitive-motor-output | SAME_DIRECTION |
| antipsychotic induced vacuous chewing movement | failed-motor-suppression, orofacial-dyskinesia, repetitive-motor-output | MULTI_READOUT |
| general motility | drug-induced-parkinsonism, locomotor-hyperactivity | MULTI_READOUT |
| generalized agitation | anxiety-like-arousal, aversive-internal-state | MULTI_READOUT |
| head | failed-motor-suppression, repetitive-motor-output | MULTI_READOUT |
| hyperkinesia | failed-motor-suppression, locomotor-hyperactivity | MULTI_READOUT |
| involuntary orofacial movement | failed-motor-suppression, orofacial-dyskinesia, repetitive-motor-output | MULTI_READOUT |
| latency to movement initiation | anxiety-like-arousal, drug-induced-parkinsonism, failed-motor-suppression, locomotor-hyperactivity | MULTI_READOUT |
| optically triggered anxiety like behavior | anxiety-like-arousal, aversive-internal-state | MULTI_READOUT |
| oral bout | orofacial-dyskinesia, repetitive-motor-output | MULTI_READOUT |
| oral movement | orofacial-dyskinesia, repetitive-motor-output | MULTI_READOUT |
| parkinsonian motor behavior | drug-induced-parkinsonism, locomotor-hyperactivity | MULTI_READOUT |
| purposeless oral movements (chewing, jaw tremor, tongue darting) | failed-motor-suppression, orofacial-dyskinesia, repetitive-motor-output | MULTI_READOUT |
| restful slowing in the dark zone | failed-motor-suppression, locomotor-hyperactivity | MULTI_READOUT |
| self grooming | anxiety-like-arousal, repetitive-motor-output | MULTI_READOUT |

Store r3e: 7356 extracted (by run P3A 3425, P3C 2839, P3E 1092), dropped DUPLICATE 38, 5643 quarantined (163 of them place parts or construct copies), 1986 admitted (by run P3A 956, P3C 726, P3E 304); derived 467 (place parts 47, MULTI_READOUT copies 360).

Carry-over of store r3d: defects 0, identical 1667, new_in_r3e 319, r3d_statements 1667.

Necessity and sufficiency statements admitted: admitted 34, by_flag {"NECESSITY": 26, "SUFFICIENCY": 8}, by_relation_and_sign {"CONTRIBUTES_TO:+1": 26, "INHIBITS:-1": 8}, by_run_and_flag {"P3A:NECESSITY": 7, "P3C:NECESSITY": 6, "P3C:SUFFICIENCY": 2, "P3E:NECESSITY": 13, "P3E:SUFFICIENCY": 6}, by_subject_level {"L1": 8, "L2": 2, "L3": 5, "L4": 19}, multi_readout_copies 16.

Quarantine reasons: AMBIGUOUS_OBJECT 49, AMBIGUOUS_OBJECT_PLACE 2, AMBIGUOUS_SUBJECT 64, AMBIGUOUS_SUBJECT_PLACE 2, NO_SITE 14, SITE_UNPARSED 3, STATE_WITHOUT_REGIMEN 14, UNMAPPED_READOUT 1644, UNRESOLVED_OBJECT 1067, UNRESOLVED_OBJECT_PLACE 145, UNRESOLVED_SUBJECT 2011, UNRESOLVED_SUBJECT_PLACE 103, VALIDATION_M04 1, VALIDATION_M05 331, VARIABLE_WITHOUT_PLACE 193; unmapped readouts by run and cause: P3A:AS_SUBJECT 118, P3A:NO_PHRASE 659, P3C:AS_SUBJECT 41, P3C:NO_PHRASE 550, P3C:RELATION 1, P3E:AS_SUBJECT 92, P3E:NO_PHRASE 183; relation quarantine by relation: MODULATES_POSITIVELY 1.

Admitted by relation: ACTIVATES 67, ADAPTS_DOWN 15, ADAPTS_UP 53, CONTRIBUTES_TO 549, DECREASES_AMOUNT 151, DEPHOSPHORYLATES 2, EXCITES 68, EXPRESSED_IN 84, FORMS_COMPLEX 10, INCREASES_AMOUNT 322, INHIBITS 461, INHIBITS_FIRING 70, NECESSARY_FOR 17, PHOSPHORYLATES 3, PROJECTS_TO 111, RELEASES 3.

Admitted by level: L1 12, L2 1, L3 145, L4 891, L6 937; by state: ACUTE 951, ADAPTED 247, EARLY_WITHDRAWAL 247, GENERIC 482, LATE_WITHDRAWAL 21, NAIVE 38.

Gate (COMPLETE): items by kind and group NEW:1 247, NEW:2 3, NEW:3 55, RERENDER:1 31. Carried over: P3A:CLEARED 77, P3A:NOT_CLEARED 8, P3A:NOT_JUDGED:PROPOSAL 8, P3B:CLEARED 424, P3B:NOT_CLEARED 161, P3B:NOT_JUDGED:PROPOSAL 19, P3B_S:CLEARED 15, P3B_S:NOT_CLEARED 8, P3C:CLEARED 333, P3C:NOT_CLEARED 184, P3C:NOT_JUDGED:PROPOSAL 15, P3C_RERENDER:CLEARED 10, P3C_RERENDER:NOT_CLEARED 2, P3D:CLEARED 198, P3D:NOT_CLEARED 172, P3D:NOT_JUDGED:PROPOSAL 2. New: CLEARED 158, NOT_CLEARED 147, NOT_JUDGED:PROPOSAL 14; CLEARED by rule J1_AND_J2 107, J1_AND_S 51; NOT_CLEARED problem codes j1:NEGATED_OR_PROPOSED 6, j1:NONE 44, j1:NOT_IN_TEXT 37, j1:None 19, j1:WRONG_ENTITY 4, j1:WRONG_PLACE_OR_MEASURE 14, j1:WRONG_SIGN 17, j1:WRONG_STATE 6, j2_or_s:NEGATED_OR_PROPOSED 3, j2_or_s:NONE 17, j2_or_s:NOT_IN_TEXT 65, j2_or_s:OTHER 1, j2_or_s:RELATION_TOO_STRONG 1, j2_or_s:WRONG_ENTITY 15, j2_or_s:WRONG_PLACE_OR_MEASURE 17, j2_or_s:WRONG_SIGN 16, j2_or_s:WRONG_STATE 12; by activity rendering and outcome False:CLEARED 95, False:NOT_CLEARED 99, False:NOT_JUDGED:PROPOSAL 10, True:CLEARED 63, True:NOT_CLEARED 48, True:NOT_JUDGED:PROPOSAL 4.

Re-rendered (31): store r3d > store r3e outcome NOT_CLEARED>CLEARED 2, NOT_CLEARED>NOT_CLEARED 29; by store r3d source P3A 2, P3B 4, P3B_S 5, P3C 15, P3D 5; CLEARED by rule J1_AND_J2 1, J1_AND_S 1; NOT_CLEARED problem codes now j1:NONE 4, j1:NOT_IN_TEXT 9, j1:None 3, j1:WRONG_PLACE_OR_MEASURE 2, j1:WRONG_SIGN 9, j1:WRONG_STATE 2, j2_or_s:NONE 1, j2_or_s:NOT_IN_TEXT 18, j2_or_s:WRONG_ENTITY 2, j2_or_s:WRONG_SIGN 8, in store r3d j1:NONE 2, j1:NOT_IN_TEXT 10, j1:None 5, j1:WRONG_PLACE_OR_MEASURE 2, j1:WRONG_SIGN 9, j1:WRONG_STATE 3, j2_or_s:NOT_IN_TEXT 17, j2_or_s:WRONG_ENTITY 1, j2_or_s:WRONG_SIGN 13.

CLEARED: 1217 (newly in P3e 160, by source P3E 158, P3E_RERENDER 2); by level L1 9, L2 1, L3 99, L4 633, L6 475; by state ACUTE 585, ADAPTED 166, EARLY_WITHDRAWAL 135, GENERIC 298, LATE_WITHDRAWAL 16, NAIVE 17; by relation ACTIVATES 31, ADAPTS_DOWN 12, ADAPTS_UP 48, CONTRIBUTES_TO 311, DECREASES_AMOUNT 93, DEPHOSPHORYLATES 2, EXCITES 41, EXPRESSED_IN 80, FORMS_COMPLEX 9, INCREASES_AMOUNT 227, INHIBITS 199, INHIBITS_FIRING 54, NECESSARY_FOR 12, PHOSPHORYLATES 2, PROJECTS_TO 93, RELEASES 3.

CLEARED, MULTI_READOUT and SUFFICIENCY/NECESSITY apart, by level transition (all; newly in P3e): L2>L3 8, L3>L3 22, L3>L4 28, L4>L4 78, L3>L6 12, L4>L6 18, L1>L3 43; L2>L3 0, L3>L3 6, L3>L4 11, L4>L4 34, L3>L6 6, L4>L6 11, L1>L3 4. MULTI_READOUT copies by transition: L0>L6 142, L1>L6 2, L2>L6 3, L3>L6 3, L4>L6 7. SUFFICIENCY/NECESSITY by flag and transition: NECESSITY:L1>L6 3, NECESSITY:L1>L6:MULTI 1, NECESSITY:L2>L6:MULTI 1, NECESSITY:L3>L6 2, NECESSITY:L3>L6:MULTI 1, NECESSITY:L4>L6 3.

A population's or region's activity into a construct: CLEARED 39 (newly in P3e 26); by subject form BARE 23, VAR 16; by kind MULTI_READOUT 10, MULTI_READOUT+NECESSITY 1, NECESSITY 5, PLAIN 23; by construct construct:anxiety-like-arousal 4, construct:aversive-internal-state 6, construct:drug-induced-parkinsonism 3, construct:failed-motor-suppression 2, construct:locomotor-hyperactivity 20, construct:orofacial-dyskinesia 1, construct:repetitive-motor-output 3; admitted 153, by outcome CLEARED 39, NOT_CLEARED 109, NOT_JUDGED:PROPOSAL 5.

Signalling into a population (L1>L3, L2>L3): CLEARED 51 (newly in P3e 4); L1>L3 43, L2>L3 8.

CLEARED by construct, MULTI_READOUT apart: construct:anxiety-like-arousal 5, construct:aversive-internal-state 19, construct:drug-induced-parkinsonism 48, construct:failed-motor-suppression 5, construct:locomotor-hyperactivity 171, construct:orofacial-dyskinesia 21, construct:repetitive-motor-output 46; MULTI_READOUT copies by construct construct:anxiety-like-arousal 14, construct:aversive-internal-state 8, construct:drug-induced-parkinsonism 3, construct:failed-motor-suppression 17, construct:locomotor-hyperactivity 44, construct:orofacial-dyskinesia 39, construct:repetitive-motor-output 35; constructs with nothing cleared: none.

Q2 inputs: cleared ADAPTS ADAPTS_DOWN 12, ADAPTS_UP 48, by reversal DAYS 1, MONTHS_PLUS 4, UNKNOWN 51, WEEKS 4; all cleared by reversal DAYS 17, IRREVERSIBLE_REPORTED 1, MONTHS_PLUS 12, UNKNOWN 1166, WEEKS 21; by withdrawal state EARLY_WITHDRAWAL 135, LATE_WITHDRAWAL 16; ADAPTED-state 166. Lasting cleared 13 (newly in P3e 0), by relation and level ADAPTS_UP:L4 4, CONTRIBUTES_TO:L6 9.

S audit (clears nothing), this run: drawn J2_NOT_SUPPORTED_OR_CD 30, J2_SUPPORTED 30, by source P3C 2, P3E 58; S answered 60, abstained 0; S vs J2 three verdicts agree 46, fraction 0.7667, kappa 0.541, n 60; S vs J1 three verdicts agree 40, fraction 0.6667, kappa 0.3878, n 60; of 30 J2 non-supports S found 0 SUPPORTED.

S audit, all audits (P3C, P3D, P3E): S answered 180; S vs J2 three verdicts agree 155, fraction 0.8611, kappa 0.7238, n 180; SUPPORTED or not agree 156, fraction 0.8667, kappa 0.7333, n 180; S vs J1 three verdicts agree 139, fraction 0.7722, kappa 0.5757, n 180; of 90 J2 non-supports S found 0 SUPPORTED.

| R3e diagnostic type | drawn | judged | not cleared | fraction |
|---|---|---|---|---|
| ENT | 6 | 6 | 6 | 1.0 |
| PLACE | 6 | 6 | 6 | 1.0 |
| SIGN | 6 | 6 | 5 | 0.8333 |
| STATE | 6 | 6 | 5 | 0.8333 |

P3e requests per host: eutils.ncbi.nlm.nih.gov 3, rest.uniprot.org 64, www.ebi.ac.uk 666.

Spend (r3e-diagnostic, seat prices): $0.2237 over 63 calls; j1:z-ai/glm-5.3-flash $0.0354 (25), j2:anthropic/claude-opus-5.5 $0.1357 (24), s:google/gemini-3.8-flash $0.0526 (14).

Spend (r3e-judging, seat prices): $4.2479 over 904 calls; j1:z-ai/glm-5.3-flash $0.9656 (377), j2:anthropic/claude-opus-5.5 $2.0647 (336), s:google/gemini-3.8-flash $1.2176 (191).

Spend (readout-review-v5, seat prices): $1.6581 over 774 calls; j1:z-ai/glm-5.3-flash $0.8304 (655), j2:anthropic/claude-opus-5.5 $0.8193 (114), s:google/gemini-3.8-flash $0.0084 (5).

Spend (s-audit, seat prices): $0.3773 over 60 calls; s:google/gemini-3.8-flash $0.3773 (60).

Spend, P3e: extraction $3.5766 (box E5 cap $7); panels $6.507 (box A10 cap $9); total $10.0836.

<!-- END GENERATED -->
