# Mechanism Map RSI-10 — report

Cycle RSI-10 (`../../HANDOFF-2026-10-19d.md`, `../../registry/rsi-v1.json`): the scope rulings of the maintainer's sheet
item C (delegated by D-068, ruled by D-069), admitted through wrappers at no cost to the R3 store's quarantine. Every
number is in the generated block below (`../../tools/rsi10_report.py`); this prose and the card type none (COMMON RULES).

**What was done.** `../../tools/rsi10_rules.py` reproduces each blocked audit's counts under the audit's own rule, then
measures the rulings C1, C2, C4, C6 and C7 row by row against it. `rsi10_pairs.py` lists every new mention -> id pair,
which the orchestrator checked blind (D-085, rules G1–G3). `rsi10_store.py` reruns the unchanged R3 chain with the
rulings wrapped outermost into the inert `../../store/rsi10/` (RSI10_CANDIDATE), store/rsi9's lines kept byte for byte,
and `rsi10_metrics.py` measures it, with S10's verdict on every pair behind a new statement. No model call, no network.

**What it found.** Every admitted ruling adds statements, most of them through C4's genotype entities, then C6's
combinations. No admitted pair is WRONG; C6-004 is UNSURE, admitted and flagged. No earlier line changed (M3), and
store/v3 corroborates none of the new statements (M2). C1 admits the fewest: many of its compartment rows are variables
with no other place, and they borrow none (D-089). P5's drop rule holds rows whose places lie outside r3-slice-v1, which
gives them no names: false positives, kept held this cycle (D-089). One statement, S-2174779a187b0f31, sits behind two
site rows, a finding in the base chain (D-091).

**What is left.** The orchestrator adopted store/rsi10 (D-091) after its blind comparison; its non-authoring rsi10-check
(D-093) makes the store the cycle baseline from the tag on. `../../registry/targets.json` carries the admitted targets'
realised yields (basis CYCLE) and C3's audit yield, verdict REJECTED (D-074); C5 stays REJECTED (D-069). No engine loads
store/rsi10: wiring it in, the tag and P5's place names are the orchestrator's calls.

## API card (for a later cycle: scope rulings through wrappers)

Tools in `../../tools/`: `rsi10_rules` (the ruling functions and the audit reproduction), `rsi10_pairs` (the pair list),
`rsi10_selftest`, `rsi10_store` (`RSI10Mixin`, the store), `rsi10_metrics` (M1–M6 and the hand-written `VERDICTS`),
`rsi10_yields` (targets.json) and `rsi10_report` (this report's block). Each has a `--check`, except the self-test,
which prints PASS or FAIL.

**Rulings** (D-069 under D-068's delegation; each sheet-C target's `ruling` record in targets.json carries its rule
text). C1, as amended by D-073, D-076 and D-077: the blocked-2 audit's place classes exactly; a cell line or a culture
sets context.system and context.preparation, a compartment sets context.compartment from the audit's code list (several
joined ' + '), and neither gets a region; a cell population in a region needs one CL id and one UBERON id (D-085 G2).
C2, as amended by D-073 and D-077: a form whose members each resolve to one store protein or family id is ONE entity,
COMPLEX only with a complex word, otherwise GROUP, never split into member edges; the family id goes on a GROUP only;
alternatives stay out (D-085 G3). C4: one GENOTYPE entity per gene with LOSS_OF_FUNCTION, genetic-loss words only, a
cell-type qualifier kept as a note. C6: a co-administered combination is ONE COMBINATION entity; mentions with the word
'combination' stay out (D-073). C7, as amended by D-076 and D-077: the FamPlex family only when the name matches the
family's own and every non-member candidate is alias-only by its cached primary gene name, with no fetch; a long form
only when it grounds to the same family. D-085 G1 holds a C1 compartment or cell-line row whose mention has a word
outside the compartment words, the line's name or description and a fixed generic list. D-089: P5's false-positive drop
holds stay held, and a C1 variable borrows no place. C3 is REJECTED (D-074) and C5 REJECTED (D-069).

**Id grammar** (P2; B14, accepted by D-086). Only `cx:` holds several members: COMPLEX `cx:<sorted member ids joined
by +>`, GROUP `cx:GROUP:`, COMBINATION `cx:COMBINATION:`, GENOTYPE `cx:GENOTYPE:<gene id>+LOSS_OF_FUNCTION`. Every such
entity line carries its shape in both kind and shape, and a cx: id is a physical complex only when its shape is COMPLEX.
A C7 family keeps `fam:FPLX:<X>`; a C6 racemate takes the listed compound's own chembl id. The block counts the new ids
by shape and lists every new id that disagrees with this grammar.

**Admission and holds** (`rsi10_store`). An entity is admitted only where the chain raised UNRESOLVED_<role> or
AMBIGUOUS_<role> on a table row with the same row, role and mention, and a place only where it raised
UNRESOLVED_<role>_PLACE. G1, G3 and C4_NOTE_CONFLICT hold rows before the build; P5 (SUBTYPE_PAREN, SUBTYPE_DROPPED)
runs on every record an RSI-10 fix touched; P4 lists, never adds, a record already in store/rsi9. A held row stays in
the manifest with its rule, never in the store.

**Precision** (P7). S10's verdicts (`rsi10_metrics.VERDICTS`) were written blind to the orchestrator's. C6-004 is
UNSURE, admitted and flagged: the orchestrator's blind list reads it OK, and the disagreement leaves it UNSURE (D-091);
targets.json carries the flag on REGISTERED_CLASS:MIXTURE. A WRONG pair would stop adoption and be fixed by a general
rule only.

**Base-chain finding** (D-091, D-093). S-2174779a187b0f31 (pair C7-001) has two site rows behind one statement: the
unchanged R3 chain gives the paper's two site rows one stmt_id, so admitted rows exceed new statements. It belongs to a
later cycle, not to this cycle's code.

**Non-authoring check** (rsi10-check, D-093). Its items 1–3 and 6 MATCH: the rulings on what was admitted, the M3 prefix
and P4, the new entities, and the firewall grep. Its admitted-rows item is explained by S-2174779a187b0f31.
`validate.py --projection`, the mode for tracked records, finds no error; the default mode's M10 and M15 need quote text
the store does not carry. The block reruns validate.py's check in both modes.

**Guard scoping** (D-035, interim, as in RSI-6). Importing `rsi10_rules` imports `rsi6_rules`, which installs
`rsi4_guard` with no URL; `rsi5_guard`'s closed list applies inside `rsi6_rules.rsi5_scope()` around every RSI-10 step,
and `rsi6_rules.chain_scope()` lifts it for the unchanged R3 chain alone. `rsi10_yields` and `rsi10_report` run no chain
and install `rsi5_guard` for the whole process.

**Outputs.** store/rsi10 is INERT: no engine loads it, and wiring it in is a registration decision. `rsi10_report`
rewrites only the block; it stops with an error when the title, prose or card types a number, or when the card lacks a sentence it
must carry.

<!-- BEGIN GENERATED (tools/rsi10_report.py) -->

Inputs (sha256 of LF bytes, first 16): `runs/RSI-10/metrics.json` c3dde163ec025577; `runs/RSI-10/new-pairs.json` 92c5f7deb9fac7bc; `runs/RSI-10/pairs-t1.json` 4bef9b1d2b686165; `store/rsi10/manifest.json` ef11550157070496; `store/rsi10/statements-b.jsonl` 879b309b88afd7f1; `store/rsi10/entities.jsonl` 39dcb8215c50c290; `registry/targets.json` 5f4d8c2c5775f4e9. `py -B discovery/mechmap/tools/rsi10_store.py --check` rebuilds store/rsi10 offline; `py -B discovery/mechmap/tools/rsi10_metrics.py --check` rebuilds metrics.json and new-pairs.json; `py -B discovery/mechmap/tools/rsi10_yields.py --check` rebuilds targets.json; `py -B discovery/mechmap/tools/rsi10_report.py --check` rebuilds this block. Rules rsi10-rules/v1.3, pair list rsi10-pairs/v1.0, store rsi10-store/v1.0, metrics rsi10-metrics/v1.0; store label RSI10_CANDIDATE, inert True.

**M1, admission** (store/rsi10's new statements against the manifest's admission record; a statement counts once, under its ruling):

| Ruling | Targets (registry/targets.json) | Verdict | Pairs | Rows admitted | New statements |
|---|---|---|---|---|---|
| C1 | PLACE_CLASS:NON_ANATOMICAL | ADMIT_NARROWED | 1 | 1 | 1 |
| C2 | COMPLEX_FORM | ADMIT_NARROWED | 3 | 6 | 6 |
| C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN, REGISTERED_CLASS:LOSS_OF_FUNCTION | ADMIT_NARROWED | 8 | 26 | 26 |
| C6 | REGISTERED_CLASS:MIXTURE | ADMIT_NARROWED | 9 | 11 | 11 |
| C7 | AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | ADMIT_NARROWED | 3 | 4 | 3 |

- new statements 47, all RSI10_CANDIDATE; admission-table rows 245: admitted 48, held 184, P4-listed 13 (13 statements); unexplained new statements 0; the manifest's stmt ids equal the store's: True
- statements behind two or more admitted rows (1): S-2174779a187b0f31 (pair C7-001; rows `P3C/36070693/5/SUBJECT#ENTITY`, `P3C/36070693/6/SUBJECT#ENTITY`)
- given rulings: D-089 (B16 c): the 7 SUBTYPE_DROPPED holds whose places lie outside r3-slice-v1 stay held this cycle; D-089 (B16 d): a C1 variable whose only place is its compartment borrows no other place, so C1 admits 1 row

**Held** (store/rsi10/manifest.json `held_by_rule`; a held row stays in the manifest, never in the store):

| Rule | Pairs | Rows | Rows by ruling |
|---|---|---|---|
| AMBIGUOUS_OBJECT | 1 | 1 | C2 1 |
| C1_VARIABLE_NEEDS_PLACE | 14 | 32 | C1 32 |
| C4_NOTE_CONFLICT | 1 | 2 | C4 2 |
| G2_NOT_ONE_ID | 2 | 2 | C1 2 |
| G3_ALTERNATIVE | 1 | 2 | C2 2 |
| NO_SITE | 3 | 6 | C7 6 |
| STATE_WITHOUT_REGIMEN | 1 | 1 | C2 1 |
| SUBTYPE_DROPPED | 25 | 59 | C1 36, C2 6, C4 4, C6 5, C7 8 |
| UNRESOLVED_OBJECT | 11 | 19 | C1 1, C2 5, C4 10, C6 1, C7 2 |
| UNRESOLVED_OBJECT_PLACE | 7 | 11 | C1 1, C4 3, C6 3, C7 4 |
| UNRESOLVED_SUBJECT_PLACE | 1 | 1 | C2 1 |
| VALIDATION_M05 | 16 | 35 | C1 10, C2 24, C6 1 |
| VARIABLE_WITHOUT_PLACE | 7 | 13 | C2 6, C4 1, C7 6 |

- P4-listed, not added (P4): pairs 7, rows 13, by reason P4_QUOTE 13

**M2, database corroboration** (tools/rsi1_store.py m2(), unchanged: (subject, object, sign) against store/v3 R1 records; a cx: id has no store/v3 entity, so it grades EXACT or NONE only):

| Statements | Count | Grades | Exact share | Exact or family share |
|---|---|---|---|---|
| rsi10_new | 47 | NONE 47 | 0.0 | 0.0 |
| C1 | 1 | NONE 1 | 0.0 | 0.0 |
| C2 | 6 | NONE 6 | 0.0 | 0.0 |
| C4 | 26 | NONE 26 | 0.0 | 0.0 |
| C6 | 11 | NONE 11 | 0.0 | 0.0 |
| C7 | 3 | NONE 3 | 0.0 | 0.0 |

**M3, regressions** against store/rsi9 (P3): 0; entities.jsonl: store/rsi9 lines 797 (as pinned True), store/rsi10 lines 830, prefix lines compared 797, differing 0; statements-b.jsonl: store/rsi9 lines 2125 (as pinned True), store/rsi10 lines 2172, prefix lines compared 2125, differing 0; protected stores store/rsi9, store/rsi8b, store/rsi6: git status entries 0; py -B tools/rsi9_labels.py --check, py -B tools/rsi8b_store.py --check, py -B tools/rsi6_store.py --check: results in the brief's LOG (S10).

**M4, cost**: model calls 0, requests 0, network none, spend $0; points from the loop ledger, not this file.

**M5, precision list** (`runs/RSI-10/new-pairs.json`; every pair of runs/RSI-10/pairs-t1.json behind a store/rsi10 RSI10_CANDIDATE statement, with the statements it admits (ids and store labels only)):

- pairs 24 (C1 1, C2 3, C4 8, C6 9, C7 3); statements 47 (store 47); verdicts OK 23, UNSURE 1; by ruling C1 OK 1; C2 OK 3; C4 OK 8; C6 OK 8, UNSURE 1; C7 OK 3; WRONG admitted 0; flags set on judged pairs F1 3, F2 8; statement notes 3; errors 0
- admitted and flagged: C6-004 (C6, REGISTERED_CLASS:MIXTURE) UNSURE, S10's reason: "Slash form; text does not show co-given rather than sequential."
- statement notes (S10's findings, not verdicts): C2-021 S-15d81eff7afd9980: "Ventral striatum resolved to nucleus accumbens by the base resolver."; C4-013 S-4d5895611906eeb5: "Object construct comes from the base readout register; no drug given."; C7-001 S-2174779a187b0f31: "Rows 5 and 6 of P3C:36070693 (two sites) share this stmt_id; S414 kept."

| Pair | Ruling | Target | Verdict | Statement | Subject | Relation, sign | Object | Context |
|---|---|---|---|---|---|---|---|---|
| C1-024 | C1 | PLACE_CLASS:NON_ANATOMICAL | OK | S-41283a3ff1b9a420 | uniprot:Q9Y233 PDE10A | EXPRESSED_IN 0 | CL:1001474 medium spiny neuron | compartment membrane + spine + postsynaptic |
| C2-004 | C2 | COMPLEX_FORM | OK | S-042361f93751e6ce | var:cx:uniprot:P21554+uniprot:P29274/UBERON:0005382/expression COMPLEX{CNR1, ADORA2A} expression in dorsal striatum | EXPRESSED_IN 0 | CL:4023026 direct pathway medium spiny neuron | region UBERON:0005382 dorsal striatum |
| C2-004 | C2 | COMPLEX_FORM | OK | S-8a8a50e0ca03b9fe | var:cx:uniprot:P21554+uniprot:P29274/UBERON:0005382/expression COMPLEX{CNR1, ADORA2A} expression in dorsal striatum | EXPRESSED_IN 0 | CL:4023029 indirect pathway medium spiny neuron | region UBERON:0005382 dorsal striatum |
| C2-020 | C2 | COMPLEX_FORM | OK | S-a80ba8d41817cbe0 | chembl:CHEMBL113 CAFFEINE | INCREASES_AMOUNT +1 | var:cx:GROUP:uniprot:P14416+uniprot:P35462/UBERON:0002435/level GROUP{DRD2, DRD3} level in striatum | region UBERON:0002435 striatum; system HUMAN |
| C2-021 | C2 | COMPLEX_FORM | OK | S-15d81eff7afd9980 | chembl:CHEMBL113 CAFFEINE | INCREASES_AMOUNT +1 | cx:GROUP:uniprot:P14416+uniprot:P35462 GROUP{DRD2, DRD3} | region UBERON:0001882 nucleus accumbens; system HUMAN |
| C2-021 | C2 | COMPLEX_FORM | OK | S-af87cedca4f57c45 | chembl:CHEMBL113 CAFFEINE | INCREASES_AMOUNT +1 | cx:GROUP:uniprot:P14416+uniprot:P35462 GROUP{DRD2, DRD3} | region UBERON:0001874 putamen; system HUMAN |
| C2-021 | C2 | COMPLEX_FORM | OK | S-dca5e279ad193cef | chembl:CHEMBL113 CAFFEINE | INCREASES_AMOUNT +1 | cx:GROUP:uniprot:P14416+uniprot:P35462 GROUP{DRD2, DRD3} | region UBERON:0001873 caudate nucleus; system HUMAN |
| C4-003 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-84ed66a66bc8e76b | cx:GENOTYPE:uniprot:P14416+LOSS_OF_FUNCTION GENOTYPE{DRD2 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P01210/CL:4023029/expression PENK expression in indirect pathway medium spiny neuron | cell_population CL:4023029 indirect pathway medium spiny neuron; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-0a80f97131863755 | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | ACTIVATES +1 | var:uniprot:Q01959/UBERON:0002435/activity SLC6A3 activity in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-159c00e2fcd20b4c | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P14416/UBERON:0002435/expression DRD2 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-4601765fd23b07b0 | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:Q01959/UBERON:0002435/expression SLC6A3 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-480b88caf5a5695d | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P01213/UBERON:0002435/expression PDYN expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-91a3fdeb3343cd42 | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | DECREASES_AMOUNT -1 | var:uniprot:P07101/UBERON:0002435/expression TH expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-db5246042d33a695 | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P21728/UBERON:0002435/expression DRD1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-005 | C4 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | OK | S-de2e33b8f28b407d | cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION GENOTYPE{DRD3 loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P01210/UBERON:0002435/expression PENK expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-006 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-e510ece792d84d66 | cx:GENOTYPE:uniprot:Q9Y233+LOSS_OF_FUNCTION GENOTYPE{PDE10A loss of function} | INHIBITS_FIRING -1 | var:CL:1001474/CL:1001474/firing_rate medium spiny neuron firing rate in medium spiny neuron | cell_population CL:1001474 medium spiny neuron |
| C4-007 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-7eac543f7ea0b64e | cx:GENOTYPE:uniprot:P38405+LOSS_OF_FUNCTION GENOTYPE{GNAL loss of function} | ACTIVATES +1 | var:CL:1001474/UBERON:0002435/activity medium spiny neuron activity in striatum | region UBERON:0002435 striatum |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-0439bc9e5f6798d1 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P30542/UBERON:0002435/expression ADORA1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-04d5874aaa8e6d33 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:chebi:16015/UBERON:0002435/level L-glutamic acid level in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-179ec0b590767dca | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | DECREASES_AMOUNT -1 | var:uniprot:P01210/UBERON:0002435/expression PENK expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-30ad590ae42d92f9 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:Q05329/UBERON:0002435/expression GAD2 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-43253308337c8252 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | DECREASES_AMOUNT -1 | var:uniprot:Q7LC44/UBERON:0002435/expression ARC expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-77fb37297163d9ca | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P07101/UBERON:0002435/level TH level in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-7bc74003068655c6 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:Q99259/UBERON:0002435/expression GAD1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-80045a7b6bb0b353 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | DECREASES_AMOUNT -1 | var:uniprot:P20366/UBERON:0002435/expression TAC1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-84a0126f12fc95f7 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | DECREASES_AMOUNT -1 | var:uniprot:P18146/UBERON:0002435/expression EGR1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-a917f63a7e8a1907 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P14416/UBERON:0002435/expression DRD2 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-cb948350e9ca590c | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | DECREASES_AMOUNT -1 | var:chebi:18243/UBERON:0002435/level dopamine level in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-008 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-de14aed01ac19486 | cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION GENOTYPE{ADORA2A loss of function} | INCREASES_AMOUNT +1 | var:uniprot:P21728/UBERON:0002435/expression DRD1 expression in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C4-010 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-0d3c74e9de1e5d44 | cx:GENOTYPE:uniprot:P35372+LOSS_OF_FUNCTION GENOTYPE{OPRM1 loss of function} | INCREASES_AMOUNT +1 | uniprot:P14416 DRD2 | region UBERON:0005383 caudate-putamen |
| C4-010 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-18062bd6726f1835 | cx:GENOTYPE:uniprot:P35372+LOSS_OF_FUNCTION GENOTYPE{OPRM1 loss of function} | INCREASES_AMOUNT +1 | uniprot:P21728 DRD1 | - |
| C4-011 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-6d70db10c0282830 | cx:GENOTYPE:uniprot:O75916+LOSS_OF_FUNCTION GENOTYPE{RGS9 loss of function} | CONTRIBUTES_TO +1 | construct:locomotor-hyperactivity locomotor hyperactivity | system IN_VIVO |
| C4-013 | C4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | OK | S-4d5895611906eeb5 | cx:GENOTYPE:uniprot:P38405+LOSS_OF_FUNCTION GENOTYPE{GNAL loss of function} | CONTRIBUTES_TO +1 | construct:drug-induced-parkinsonism drug induced parkinsonism | cell_population CL:4023026 direct pathway medium spiny neuron; system IN_VIVO |
| C6-001 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-98f52b9e85669ba8 | chembl:CHEMBL286080 SKF-38393 | CONTRIBUTES_TO +1 | construct:repetitive-motor-output repetitive motor output | system IN_VIVO |
| C6-004 | C6 | REGISTERED_CLASS:MIXTURE | UNSURE | S-9044065825af089a | cx:COMBINATION:chembl:CHEMBL370805+chembl:CHEMBL42 COMBINATION{COCAINE, CLOZAPINE} | CONTRIBUTES_TO +1 | construct:locomotor-hyperactivity locomotor hyperactivity | system IN_VIVO |
| C6-006 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-513cf270e36c72d7 | cx:COMBINATION:chembl:CHEMBL370805+chembl:CHEMBL8809 COMBINATION{COCAINE, RACLOPRIDE} | INCREASES_AMOUNT +1 | var:chebi:18243/UBERON:0012171/release dopamine release in shell of nucleus accumbens | region UBERON:0012171 shell of nucleus accumbens; system IN_VIVO |
| C6-007 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-92dea384cfa93c0a | cx:COMBINATION:chembl:CHEMBL331372+chembl:CHEMBL68738 COMBINATION{CGS-21680, N6-CYCLOPENTYLADENOSINE} | INCREASES_AMOUNT +1 | var:uniprot:P01210/UBERON:0002435/expression PENK expression in striatum | region UBERON:0002435 striatum |
| C6-008 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-7b2ed52a193f5633 | cx:COMBINATION:chembl:CHEMBL26+chembl:CHEMBL62 COMBINATION{SULPIRIDE, SCH-23390} | INHIBITS -1 | construct:repetitive-motor-output repetitive motor output | system IN_VIVO |
| C6-008 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-c14b796b2a257e89 | cx:COMBINATION:chembl:CHEMBL26+chembl:CHEMBL62 COMBINATION{SULPIRIDE, SCH-23390} | INHIBITS -1 | construct:repetitive-motor-output repetitive motor output | system IN_VIVO |
| C6-009 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-22a5105666a855ea | cx:COMBINATION:chembl:CHEMBL43048+chembl:CHEMBL545 COMBINATION{MIDOMAFETAMINE, ALCOHOL} | INCREASES_AMOUNT +1 | var:chebi:18243/UBERON:0001882/release dopamine release in nucleus accumbens | region UBERON:0001882 nucleus accumbens; system IN_VIVO |
| C6-009 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-bf8d15b6edc20684 | cx:COMBINATION:chembl:CHEMBL43048+chembl:CHEMBL545 COMBINATION{MIDOMAFETAMINE, ALCOHOL} | INHIBITS -1 | construct:aversive-internal-state aversive internal state | system IN_VIVO |
| C6-011 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-d934cb39b866607f | cx:COMBINATION:chembl:CHEMBL14460+chembl:CHEMBL240773 COMBINATION{SB-243213, QUINPIROLE} | EXCITES +1 | var:CL:0000540/UBERON:0001906/firing_rate neuron firing rate in subthalamic nucleus | region UBERON:0001906 subthalamic nucleus; system IN_VIVO |
| C6-012 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-45fda2bd53de5c4d | cx:COMBINATION:chembl:CHEMBL62+chembl:CHEMBL8809 COMBINATION{SCH-23390, RACLOPRIDE} | CONTRIBUTES_TO +1 | construct:repetitive-motor-output repetitive motor output | system IN_VIVO |
| C6-014 | C6 | REGISTERED_CLASS:MIXTURE | OK | S-cb8338e3202ae486 | cx:COMBINATION:chembl:CHEMBL240773+chembl:CHEMBL286080 COMBINATION{QUINPIROLE, SKF-38393} | CONTRIBUTES_TO +1 | construct:locomotor-hyperactivity locomotor hyperactivity | system IN_VIVO |
| C7-001 | C7 | AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | OK | S-2174779a187b0f31 | fam:FPLX:ERK ERK | PHOSPHORYLATES +1 | uniprot:O43526 KCNQ2 | site S414 |
| C7-003 | C7 | AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | OK | S-454ce310581106d7 | chembl:CHEMBL370805 COCAINE | ACTIVATES +1 | var:fam:FPLX:ERK/UBERON:0002435/activity ERK activity in striatum | region UBERON:0002435 striatum; system IN_VIVO |
| C7-004 | C7 | AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | OK | S-e8a4b4f555821a55 | chembl:CHEMBL370805 COCAINE | ACTIVATES +1 | var:fam:FPLX:RAP1/UBERON:0001882/activity RAP1 activity in nucleus accumbens | region UBERON:0001882 nucleus accumbens; system IN_VIVO |

**New entities** (`store/rsi10/entities.jsonl` lines after store/rsi9's 797; P2 id grammar, D-086): lines 33, by kind COMBINATION 8, COMPLEX 1, FAMILY 1, GENOTYPE 7, GROUP 1, PROTEIN 2, VARIABLE 13; cx: ids 17, by shape COMBINATION 8, COMPLEX 1, GENOTYPE 7, GROUP 1; cx: ids whose shape is missing or disagrees with the id's tag or kind 0; labels holding a raw UBERON/CL id 0.

| Id | Kind | Shape | Label | Members |
|---|---|---|---|---|
| cx:COMBINATION:chembl:CHEMBL14460+chembl:CHEMBL240773 | COMBINATION | COMBINATION | COMBINATION{SB-243213, QUINPIROLE} | 2 |
| cx:COMBINATION:chembl:CHEMBL240773+chembl:CHEMBL286080 | COMBINATION | COMBINATION | COMBINATION{QUINPIROLE, SKF-38393} | 2 |
| cx:COMBINATION:chembl:CHEMBL26+chembl:CHEMBL62 | COMBINATION | COMBINATION | COMBINATION{SULPIRIDE, SCH-23390} | 2 |
| cx:COMBINATION:chembl:CHEMBL331372+chembl:CHEMBL68738 | COMBINATION | COMBINATION | COMBINATION{CGS-21680, N6-CYCLOPENTYLADENOSINE} | 2 |
| cx:COMBINATION:chembl:CHEMBL370805+chembl:CHEMBL42 | COMBINATION | COMBINATION | COMBINATION{COCAINE, CLOZAPINE} | 2 |
| cx:COMBINATION:chembl:CHEMBL370805+chembl:CHEMBL8809 | COMBINATION | COMBINATION | COMBINATION{COCAINE, RACLOPRIDE} | 2 |
| cx:COMBINATION:chembl:CHEMBL43048+chembl:CHEMBL545 | COMBINATION | COMBINATION | COMBINATION{MIDOMAFETAMINE, ALCOHOL} | 2 |
| cx:COMBINATION:chembl:CHEMBL62+chembl:CHEMBL8809 | COMBINATION | COMBINATION | COMBINATION{SCH-23390, RACLOPRIDE} | 2 |
| cx:GENOTYPE:uniprot:O75916+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{RGS9 loss of function} | 1 |
| cx:GENOTYPE:uniprot:P14416+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{DRD2 loss of function} | 1 |
| cx:GENOTYPE:uniprot:P29274+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{ADORA2A loss of function} | 1 |
| cx:GENOTYPE:uniprot:P35372+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{OPRM1 loss of function} | 1 |
| cx:GENOTYPE:uniprot:P35462+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{DRD3 loss of function} | 1 |
| cx:GENOTYPE:uniprot:P38405+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{GNAL loss of function} | 1 |
| cx:GENOTYPE:uniprot:Q9Y233+LOSS_OF_FUNCTION | GENOTYPE | GENOTYPE | GENOTYPE{PDE10A loss of function} | 1 |
| cx:GROUP:uniprot:P14416+uniprot:P35462 | GROUP | GROUP | GROUP{DRD2, DRD3} | 2 |
| cx:uniprot:P21554+uniprot:P29274 | COMPLEX | COMPLEX | COMPLEX{CNR1, ADORA2A} | 2 |
| fam:FPLX:RAP1 | FAMILY | - | RAP1 | 0 |
| uniprot:Q05329 | PROTEIN | - | GAD2 | 0 |
| uniprot:Q99259 | PROTEIN | - | GAD1 | 0 |
- VARIABLE lines 13: var:CL:1001474|CL:1001474|firing_rate (medium spiny neuron firing rate in medium spiny neuron); var:chebi:18243|UBERON:0012171|release (dopamine release in shell of nucleus accumbens); var:cx:GROUP:uniprot:P14416+uniprot:P35462|UBERON:0002435|level (GROUP{DRD2, DRD3} level in striatum); var:cx:uniprot:P21554+uniprot:P29274|UBERON:0005382|expression (COMPLEX{CNR1, ADORA2A} expression in dorsal striatum); var:fam:FPLX:ERK|UBERON:0002435|activity (ERK activity in striatum); var:fam:FPLX:RAP1|UBERON:0001882|activity (RAP1 activity in nucleus accumbens); var:uniprot:P01210|CL:4023029|expression (PENK expression in indirect pathway medium spiny neuron); var:uniprot:P07101|UBERON:0002435|expression (TH expression in striatum); var:uniprot:P07101|UBERON:0002435|level (TH level in striatum); var:uniprot:P30542|UBERON:0002435|expression (ADORA1 expression in striatum); var:uniprot:Q01959|UBERON:0002435|activity (SLC6A3 activity in striatum); var:uniprot:Q05329|UBERON:0002435|expression (GAD2 expression in striatum); var:uniprot:Q99259|UBERON:0002435|expression (GAD1 expression in striatum)

**M6, connectivity** (tools/rsi4_pairs.py connectivity (P7), unchanged; reported, not a gate):

| Against | Earlier -> later statements | New | Both ends known | Share | New entities | Degree 2+ | Components | Largest component | Merges | New pairs | 2+ PMIDs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| store/rsi9 | 2125 -> 2172 | 47 | 3 | 0.0638 | 21 | 6 | 4 -> 4 | 359 -> 380 (+21) | 0 | 40 | 0 |

**validate.py over store/rsi10** (D-093's validate item; `tools/validate.py` check(), rerun in-process): the new statements (47) in the default mode, errors 94 (M10 47, M15 47), in projection mode 0 (none); the whole file (2172 lines) in projection mode 0 (none), as `py -B discovery/mechmap/tools/validate.py --projection discovery/mechmap/store/rsi10/statements-b.jsonl` prints it. M10: quote missing on a non-database statement; M15: stmt_id does not match the content hash.

**Target yields** (`registry/targets.json`, 46 targets, 28 with a yield, in list order: sorted by expected_rows):

| # | Target | Rows | Basis | Cycle | n | Hits | rows_est | expected_rows | Ruling | Blocked on |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | R1_COVERAGE_DRUGS | 139 | CYCLE | - | 139 | 187 | 187 | 187.0 | - | - |
| 1 | DRUG_VIA_CHEBI_ONLY | 427 | CYCLE | - | 427 | 63 | 63 | 63.0 | - | - |
| 2 | RESOLVED_NOT_ROUTED | 112 | AUDIT | - | 112 | 55 | 55 | 55 | C3 REJECTED | […]) |
| 3 | NO_REGISTERED_NAME | 1875 | CYCLE | - | 1875 | 29 | 29 | 29.0 | - | maintainer box |
| 4 | REGISTERED_CLASS:LOSS_OF_FUNCTION | 44 | CYCLE | RSI-10 | 44 | 19 | 19 | 19 | C4 ADMIT_NARROWED | maintainer ratification |
| 5 | REGISTERED_CLASS:RADIOLIGAND | 40 | AUDIT | - | 40 | 26 | 13 | 13 | C5 REJECTED | maintainer ratification |
| 6 | REGISTERED_CLASS:MIXTURE | 71 | CYCLE | RSI-10 | 71 | 11 | 11 | 11 | C6 ADMIT_NARROWED | maintainer ratification |
| 7 | VARIABLE_WITHOUT_PLACE | 231 | CYCLE | RSI-6 | 231 | 10 | 10 | 10 | - | none |
| 8 | PLACE_NOT_IN_SLICE | 178 | AUDIT | - | 176 | 7 | 7 | 7.08 | - | maintainer box |
| 9 | REGISTERED_CLASS:GENOTYPE_OR_STRAIN | 65 | CYCLE | RSI-10 | 65 | 7 | 7 | 7 | C4 ADMIT_NARROWED | maintainer ratification |
| 10 | COMPLEX_FORM | 94 | CYCLE | RSI-10 | 94 | 6 | 6 | 6 | C2 ADMIT_NARROWED | maintainer ratification |
| 11 | R1_COMPLEX_GROUP_TARGETS | 15 | CYCLE | RSI-6 | 15 | 5 | 5 | 5 | - | […] (resolve.py's registered rule quarantines them; HANDOFF-2026-10-13e §8 keeps it) |
| 12 | SITE_UNPARSED | 16 | CYCLE | RSI-6 | 16 | 5 | 5 | 5 | - | none |
| 13 | NAME_GUARD | 10 | AUDIT | - | 10 | - | 5 | 5 | - | none |
| 14 | REGISTERED_CLASS:RADIOLIGAND_SITE | 46 | AUDIT | - | 46 | 8 | 3 | 3 | C5 REJECTED | maintainer ratification |
| 15 | AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER | 41 | CYCLE | RSI-10 | 41 | 3 | 3 | 3 | C7 ADMIT_NARROWED | maintainer ratification |
| 16 | PLACE_AMBIGUOUS | 3 | CYCLE | RSI-6 | 3 | 2 | 2 | 2 | - | none |
| 17 | PLACE_CLASS:NON_ANATOMICAL | 83 | CYCLE | RSI-10 | 83 | 1 | 1 | 1 | C1 ADMIT_NARROWED | maintainer ratification |
| 18 | PLACE_RESOLVES_ON_REPLAY | 1 | CYCLE | RSI-6 | 1 | 1 | 1 | 1 | - | none |
| 19 | NON_ENTITY_PHRASE | 395 | AUDIT | - | 395 | 0 | 0 | 0.0 | - | none |
| 20 | CODE_FORM_NOT_FOUND | 361 | SAMPLE | - | 10 | 0 | 0 | 0.0 | - | maintainer box |
| 21 | STEREO_OR_ISOMER_FORM | 107 | SAMPLE | - | 5 | 0 | 0 | 0.0 | - | maintainer box |
| 22 | AMBIGUOUS_DISTINCT_IDS | 53 | AUDIT | - | 53 | 0 | 0 | 0 | - | maintainer ratification |
| 23 | RSI1_FIX_CLASS_LEFTOVERS | 30 | AUDIT | - | 36 | 11 | 0 | 0 | - | none |
| 24 | R1_COVERAGE_PROTEINS | 35 | MIXED (SIGNOR AUDIT; ChEMBL SAMPLE; UniProt AUDIT) | - | 35 | 0 | 0 | 0 | - | - |
| 25 | STORE_SUBTYPE_PAREN | 1 | CYCLE | RSI-8b | 1 | 1 | 1 | - | - | - |
| 26 | STORE_SUBTYPE_DROP | 119 | CYCLE | RSI-8b | 119 | 119 | 119 | - | - | - |
| 27 | GRANULARITY_SUBREGION | 56 | AUDIT | - | 657 | 56 | 56 | - | - | the next registration's slice design (region granularity of the registered slice), not a cycle |

- REGISTERED_CLASS:LOSS_OF_FUNCTION (CYCLE, C4): hits 19 = expected_rows 19, from rows admitted 19 and pairs admitted 7; pair-list rows 32 (the pair list expected 16 new); verdicts OK 7; held C4_NOTE_CONFLICT 2, SUBTYPE_DROPPED 4, UNRESOLVED_OBJECT 3, UNRESOLVED_OBJECT_PLACE 3; P4-listed rows 1; the AUDIT it supersedes: n 44, hits 37, rows_est 16
- REGISTERED_CLASS:MIXTURE (CYCLE, C6): hits 11 = expected_rows 11, from rows admitted 11 and pairs admitted 9; pair-list rows 28 (the pair list expected 11 new); verdicts OK 8, UNSURE 1; held SUBTYPE_DROPPED 5, UNRESOLVED_OBJECT 1, UNRESOLVED_OBJECT_PLACE 3, VALIDATION_M05 1; P4-listed rows 7; flagged C6-004 UNSURE; the AUDIT it supersedes: n 71, hits 28, rows_est 11
- REGISTERED_CLASS:GENOTYPE_OR_STRAIN (CYCLE, C4): hits 7 = expected_rows 7, from rows admitted 7 and pairs admitted 1; pair-list rows 15 (the pair list expected 8 new); verdicts OK 1; held UNRESOLVED_OBJECT 7, VARIABLE_WITHOUT_PLACE 1; P4-listed rows 0; the AUDIT it supersedes: n 65, hits 15, rows_est 8
- COMPLEX_FORM (CYCLE, C2): hits 6 = expected_rows 6, from rows admitted 6 and pairs admitted 3; pair-list rows 54 (the pair list expected 41 new); verdicts OK 3; held AMBIGUOUS_OBJECT 1, G3_ALTERNATIVE 2, STATE_WITHOUT_REGIMEN 1, SUBTYPE_DROPPED 6, UNRESOLVED_OBJECT 5, UNRESOLVED_SUBJECT_PLACE 1, VALIDATION_M05 24, VARIABLE_WITHOUT_PLACE 6; P4-listed rows 2; the AUDIT it supersedes: n 94, hits 54, rows_est 41
- AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER (CYCLE, C7): hits 3 = expected_rows 3, from rows admitted 4 and pairs admitted 3; pair-list rows 33 (the pair list expected 10 new); verdicts OK 3; held NO_SITE 6, SUBTYPE_DROPPED 8, UNRESOLVED_OBJECT 2, UNRESOLVED_OBJECT_PLACE 4, VARIABLE_WITHOUT_PLACE 6; P4-listed rows 3; the AUDIT it supersedes: n 41, hits 33, rows_est 10
- PLACE_CLASS:NON_ANATOMICAL (CYCLE, C1): hits 1 = expected_rows 1, from rows admitted 1 and pairs admitted 1; pair-list rows 83 (the pair list expected low 57, high 67 new); verdicts OK 1; held C1_VARIABLE_NEEDS_PLACE 32, G2_NOT_ONE_ID 2, SUBTYPE_DROPPED 36, UNRESOLVED_OBJECT 1, UNRESOLVED_OBJECT_PLACE 1, VALIDATION_M05 10; P4-listed rows 0; the AUDIT it supersedes: n 83, hits 83, rows_est low 57, high 67
- RESOLVED_NOT_ROUTED (AUDIT, C3, verdict REJECTED, ruled by D-074): n 112, hits = rows_est 55 = expected_rows 55, strict 40, without wrong-sense ids 46, other end unknown 24; the list's own kind (LISTED_CLASS): ids 2, rows 6, rows_est 4, strict 0; audit sha256 b3507385bf8447c6; the BOUND it supersedes: n 112, hits 112, rows_est 103
- ruling records (sheet item C, `ruling`): C1 PLACE_CLASS:NON_ANATOMICAL ADMIT_NARROWED (D-069 as amended by D-073, D-076 (b) and D-077 (c)); C2 COMPLEX_FORM ADMIT_NARROWED (D-069 as amended by D-073 and D-077 (b)); C3 RESOLVED_NOT_ROUTED REJECTED (D-069); C4 REGISTERED_CLASS:GENOTYPE_OR_STRAIN ADMIT_NARROWED (D-069); C4 REGISTERED_CLASS:LOSS_OF_FUNCTION ADMIT_NARROWED (D-069); C5 REGISTERED_CLASS:RADIOLIGAND REJECTED (D-069); C5 REGISTERED_CLASS:RADIOLIGAND_SITE REJECTED (D-069); C6 REGISTERED_CLASS:MIXTURE ADMIT_NARROWED (D-069); C7 AMBIGUOUS_FAMILY_NAME_WITH_NON_MEMBER ADMIT_NARROWED (D-069 as amended by D-076 (a) and D-077 (a))
- entries without a yield: 18 (unmeasured, not zero; rank order)

**Checks** (each rebuilds or compares offline; their results for this cycle are in the brief's LOG): `py -B discovery/mechmap/tools/rsi10_rules.py --check`; `py -B discovery/mechmap/tools/rsi10_pairs.py --check`; `py -B discovery/mechmap/tools/rsi10_selftest.py`; `py -B discovery/mechmap/tools/rsi10_store.py --check`; `py -B discovery/mechmap/tools/rsi10_metrics.py --check`; `py -B discovery/mechmap/tools/rsi10_yields.py --check`; `py -B discovery/mechmap/tools/rsi10_report.py --check`.

<!-- END GENERATED -->
