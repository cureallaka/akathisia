# Mechanism Map RSI-1 — report

Cycle RSI-1 (`../../HANDOFF-2026-10-13.md`, `../../registry/rsi-v1.json`): diagnose the R3 quarantine, fix resolution, measure.
Every number is in the generated block below (`../../tools/rsi1_report.py`); this prose types none (COMMON RULES rule 8).

**What was lost, and why.** Most quarantined statements fail on a name, not on a finding: a name with no registered entry
whose own lookup already came back empty, a readout phrase with no table row, or a phrase that is not an entity of its kind.
A smaller set failed in resolution itself: FamPlex family names (PKA, MEF2) stayed AMBIGUOUS because their own members also
matched, and ChEMBL names and protein symbols missed on spelling and separators (SK&F against SKF, Gα(olf), GABA(A)).

**What the fix recovers.** Resolution v4 is Resolver3 unchanged plus the name rules listed in the block, applied only to
outcomes Resolver3 leaves open; a single id resolves, several stay AMBIGUOUS. The recovered statements sit in `store/rsi1/`
as RSI1_CANDIDATE, inert and unjudged, and no carried-over statement changed (M3). Some statements the fix opened now stop
at later checks instead (a variable without a place, validation), which the quarantine-change table shows.

**What remains.** Unmapped readouts are a block no resolver change reaches; mapping them needs the readout table, which this
cycle could not touch and which is the likely next target. Unregistered names are mostly cached negatives: re-resolving them
needs a new source, not a better matcher. Small molecules have no registered lookup route (a registry decision). Stereo forms,
complexes and names shared with a non-member stay out by rule; store r3f's own capped lookups were not repeated; and the dry
run under-counted search forms, so a search hit the cap and its cached cap marker must be cleared before the next lookups.

**M2 caveat.** Database corroboration is a weak proxy for precision: R1 records rarely restate the cell-, circuit- and
behaviour-level findings R3 extracts, so the baseline share is near zero, and a higher share among the new candidates can come
from these rules recovering molecular names that R1 covers rather than from better precision. Only the unchanged gate
(judging) measures precision; the judging-cost line is an estimate at the last R3 panel's seat mix.

<!-- BEGIN GENERATED (tools/rsi1_report.py) -->

Inputs: `runs/RSI-1/{metrics,diagnosis,dry-run,rules}.json`, `runs/P5N/ledger.json` (phase r3f), `runs/P5N/r3f-panel/{run.json,verdicts.jsonl}`; last commit touching them `e81e6c695b135eedd128cc88c773e7467f69b68f`. Resolution `rsi1-resolution-v4`; metrics schema `mechmap/rsi1-metrics/v1`.

Rules, in order (the first rule that yields ids decides: one id resolves, two or more make the mention AMBIGUOUS (P1: nothing is guessed)):

1. `FAMPLEX_FAMILY_OVER_DESCENDANTS` on AMBIGUOUS (PROTEIN, PROTEIN_FAMILY_OR_COMPLEX)
2. `FAMPLEX_FAMILY_NAME` on UNRESOLVED, class OTHER (PROTEIN, PROTEIN_FAMILY_OR_COMPLEX)
3. `SYMBOL_VARIANT` on UNRESOLVED, class OTHER (PROTEIN, PROTEIN_FAMILY_OR_COMPLEX)
4. `CHEMBL_SPELLING_VARIANT` on UNRESOLVED, class OTHER (DRUG)
5. `CODE_FORM_VARIANT` on UNRESOLVED, class OTHER (DRUG)

**M1, admission** (`py -B discovery/mechmap/tools/rsi1_store.py --check` regenerates metrics.json):

| run | extracted | admitted before | admitted after | change | admit rate before | admit rate after | quarantined before | quarantined after |
|---|---|---|---|---|---|---|---|---|
| P3A | 3425 | 956 | 976 | +20 | 0.2791 | 0.285 | 2551 | 2531 |
| P3C | 2839 | 726 | 755 | +29 | 0.2557 | 0.2659 | 2261 | 2234 |
| P3E | 1092 | 304 | 310 | +6 | 0.2784 | 0.2839 | 831 | 824 |
| P5N | 369 | 69 | 81 | +12 | 0.187 | 0.2195 | 317 | 305 |
| all | 7725 | 2055 | 2122 | +67 | 0.266 | 0.2747 | 5960 | 5894 |

Quarantine change by reason (after minus before; reasons with any change):

| reason | P3A | P3C | P3E | P5N | all |
|---|---|---|---|---|---|
| AMBIGUOUS_OBJECT | -4 | -10 | 0 | -9 | -23 |
| AMBIGUOUS_SUBJECT | -3 | -15 | 0 | -8 | -26 |
| NO_SITE | 0 | +4 | 0 | +2 | +6 |
| SITE_UNPARSED | 0 | 0 | 0 | +2 | +2 |
| UNRESOLVED_OBJECT | -8 | -3 | +3 | +1 | -7 |
| UNRESOLVED_OBJECT_PLACE | +1 | +4 | 0 | +1 | +6 |
| UNRESOLVED_SUBJECT | -23 | -26 | -11 | -11 | -71 |
| UNRESOLVED_SUBJECT_PLACE | 0 | +2 | 0 | +1 | +3 |
| VALIDATION_M05 | +9 | +3 | +1 | 0 | +13 |
| VARIABLE_WITHOUT_PLACE | +8 | +14 | 0 | +9 | +31 |

**M2, database corroboration** (rule: (subject, object, sign) in an R1 record of store v3 (route R1: ChEMBL, SIGNOR, UniProt-CA); a variable's entity, a protein state's protein; FAMILY_LEVEL: an end replaced by a family it belongs to or one of its members (store v3 entities), counted separately; R1 triples 14847):

| set | statements | EXACT | FAMILY_LEVEL | NONE | exact share | exact-or-family share |
|---|---|---|---|---|---|---|
| newly admitted | 67 | 1 | 5 | 61 | 0.0149 | 0.0896 |
| baseline, store r3e admitted | 1986 | 3 | 0 | 1983 | 0.0015 | 0.0015 |

**M3, regressions** (key subject, object, sign, relation, state, region, cell_population): 0; r3e same 1986 of 1986 (changed 0, missing 0); r3f same 69 of 69 (changed 0, missing 0); projection rows identical 2055 of 2055.

**M4, cost**: model calls 0; spend $0; live requests by host www.ebi.ac.uk 41. Dry run: predicted distinct URLs www.ebi.ac.uk:CHEMBL_SEARCH 16, www.ebi.ac.uk:OTHER 2, label bound 19, with the bound www.ebi.ac.uk 37; caps rest.uniprot.org 0, www.ebi.ac.uk 41; deferred hosts none. Points: the loop ledger; per-session estimates in the brief's §10 LOG (COMMON RULES rule 8: hand-typed numbers only in the LOG).

**New candidates** (`store/rsi1/`, RSI1_CANDIDATE, unjudged): 67; by run P3A 20, P3C 29, P3E 6, P5N 12; by rule CHEMBL_SPELLING_VARIANT 35, FAMPLEX_FAMILY_NAME 3, FAMPLEX_FAMILY_OVER_DESCENDANTS 17, SYMBOL_VARIANT 12; by relation ACTIVATES 11, ADAPTS_UP 2, CONTRIBUTES_TO 7, DECREASES_AMOUNT 2, EXCITES 3, EXPRESSED_IN 4, INCREASES_AMOUNT 18, INHIBITS 9, INHIBITS_FIRING 4, NECESSARY_FOR 2, PHOSPHORYLATES 5; by subject level L0 45, L1 14, L2 3, L3 2, L4 3; by object level L1 7, L3 9, L4 41, L6 10.

**Adoption-rule inputs** (`registry/rsi-v1.json` `adoption_rule`; the decision is the orchestrator's): admitted rises in every run: yes; M2 newly admitted minus baseline, in points: exact +1.34, exact-or-family +8.81; M3 regressions 0.

**Diagnosis by scope** (quarantined rows before the fix, one failing mention each; `py -B discovery/mechmap/tools/rsi1_diagnose.py report --check`):

| scope | r3e | r3f | all |
|---|---|---|---|
| NOT_THIS_CYCLE | 2467 | 149 | 2616 |
| READOUT_TABLE_PANEL | 1644 | 32 | 1676 |
| NOT_AN_ENTITY_OF_THE_KIND | 765 | 30 | 795 |
| NOT_RESOLUTION | 556 | 32 | 588 |
| RESOLUTION_FIX_CANDIDATE | 127 | 30 | 157 |
| STAYS_AMBIGUOUS | 83 | 14 | 97 |
| LOOKUP | 0 | 30 | 30 |
| DIAGNOSTIC | 1 | 0 | 1 |

**Diagnosis by cause** (both runs):

| cause | scope | rows | distinct names |
|---|---|---|---|
| NO_REGISTERED_NAME | NOT_THIS_CYCLE | 1875 | 902 |
| READOUT:NO_PHRASE | READOUT_TABLE_PANEL | 1424 | 883 |
| NON_ENTITY_PHRASE | NOT_AN_ENTITY_OF_THE_KIND | 395 | 216 |
| CODE_FORM_NOT_FOUND | NOT_THIS_CYCLE | 361 | 119 |
| NOT_RESOLUTION:VALIDATION_M05 | NOT_RESOLUTION | 342 | 0 |
| READOUT:AS_SUBJECT | READOUT_TABLE_PANEL | 251 | 113 |
| NOT_RESOLUTION:VARIABLE_WITHOUT_PLACE | NOT_RESOLUTION | 200 | 0 |
| PLACE_NOT_IN_SLICE | NOT_THIS_CYCLE | 169 | 105 |
| STEREO_OR_ISOMER_FORM | NOT_THIS_CYCLE | 107 | 37 |
| COMPLEX_FORM | NOT_THIS_CYCLE | 94 | 53 |
| PLACE_CLASS:NON_ANATOMICAL | NOT_AN_ENTITY_OF_THE_KIND | 83 | 36 |
| REGISTERED_CLASS:MIXTURE | NOT_AN_ENTITY_OF_THE_KIND | 71 | 39 |
| REGISTERED_CLASS:GENOTYPE_OR_STRAIN | NOT_AN_ENTITY_OF_THE_KIND | 65 | 23 |
| CHEMBL_SPELLING_VARIANT | RESOLUTION_FIX_CANDIDATE | 58 | 17 |
| AMBIGUOUS_DISTINCT_IDS | STAYS_AMBIGUOUS | 53 | 19 |
| FAMPLEX_FAMILY_OVER_DESCENDANTS | RESOLUTION_FIX_CANDIDATE | 52 | 5 |
| REGISTERED_CLASS:RADIOLIGAND_SITE | NOT_AN_ENTITY_OF_THE_KIND | 46 | 23 |
| REGISTERED_CLASS:LOSS_OF_FUNCTION | NOT_AN_ENTITY_OF_THE_KIND | 44 | 17 |
| AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | STAYS_AMBIGUOUS | 41 | 8 |
| REGISTERED_CLASS:RADIOLIGAND | NOT_AN_ENTITY_OF_THE_KIND | 40 | 21 |
| SYMBOL_VARIANT | RESOLUTION_FIX_CANDIDATE | 36 | 17 |
| LOOKUP_STOP:LOOKUP_CAP | LOOKUP | 30 | 18 |
| NOT_RESOLUTION:NO_SITE | NOT_RESOLUTION | 17 | 0 |
| REGISTERED_CLASS:PROCEDURE | NOT_AN_ENTITY_OF_THE_KIND | 17 | 8 |
| REGISTERED_CLASS:DIET | NOT_AN_ENTITY_OF_THE_KIND | 16 | 3 |
| NOT_RESOLUTION:SITE_UNPARSED | NOT_RESOLUTION | 14 | 0 |
| NOT_RESOLUTION:STATE_WITHOUT_REGIMEN | NOT_RESOLUTION | 14 | 0 |
| FAMPLEX_FAMILY_NAME | RESOLUTION_FIX_CANDIDATE | 11 | 7 |
| NAME_GUARD | NOT_THIS_CYCLE | 10 | 5 |
| REGISTERED_CLASS:NON_NEURONAL | NOT_AN_ENTITY_OF_THE_KIND | 7 | 3 |
| PLACE_CLASS:PROCEDURE | NOT_AN_ENTITY_OF_THE_KIND | 6 | 4 |
| PLACE_AMBIGUOUS | STAYS_AMBIGUOUS | 3 | 2 |
| PLACE_CLASS:VAGUE | NOT_AN_ENTITY_OF_THE_KIND | 3 | 2 |
| NOT_RESOLUTION:VALIDATION_M04 | NOT_RESOLUTION | 1 | 0 |
| PLACE_RESOLVES_ON_REPLAY | DIAGNOSTIC | 1 | 1 |
| READOUT:RELATION | READOUT_TABLE_PANEL | 1 | 1 |
| REGISTERED_CLASS:NON_ANATOMICAL | NOT_AN_ENTITY_OF_THE_KIND | 1 | 1 |
| REGISTERED_CLASS:VAGUE | NOT_AN_ENTITY_OF_THE_KIND | 1 | 1 |

**Unregistered names** (NO_REGISTERED_NAME; LOOKED_UP = a cached negative from the name's own lookup):
- r3e: rows 1764, by state LOOKED_UP 1558, NEVER_LOOKED_UP 206 (distinct names LOOKED_UP 900, NEVER_LOOKED_UP 112); never looked up by route BELOW_MIN_GENE:PROTEIN 3, NO_ROUTE:SMALL_MOLECULE 203; requests under v4 0; a ChEMBL route for them would send www.ebi.ac.uk 76 uncached searches (not sent).
- r3f: rows 111, by state LOOKED_UP 69, NEVER_LOOKED_UP 42 (distinct names LOOKED_UP 48, NEVER_LOOKED_UP 12); never looked up by route BELOW_MIN_GENE:PROTEIN 2, NO_ROUTE:SMALL_MOLECULE 40; requests under v4 0; a ChEMBL route for them would send www.ebi.ac.uk 5 uncached searches (not sent).

**Judging cost** (a maintainer budget request; nothing was judged): 67 newly admitted statements x $0.012652 per item = **$0.85** at seat prices (OpenRouter-billed basis $0.012017 per item, $0.81). Per item = the P5N ledger's r3f judging phase, $0.872964 over 172 calls (by seat j1:z-ai/glm-5.3-flash 73 calls $0.121581, j2:anthropic/claude-opus-5.5 69 calls $0.468016, s:google/gemini-3.8-flash 30 calls $0.283367), / 69 items (`r3f-panel/run.json`; verdict rows 69, route R3 69, their cost_usd sum $0.872961; seat S called on 30). Command: `py -B -c "[…])"`

<!-- END GENERATED -->
