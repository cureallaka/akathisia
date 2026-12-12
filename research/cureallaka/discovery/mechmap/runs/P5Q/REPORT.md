# Mechanism Map P5q: engine v8 (a tissue-context rule from Human Protein Atlas expression), one exploratory run on store r3e (EXPLORATORY)

## What survives biological context (prose; every number is in the generated block)

Engine v8 keeps engine v7 and adds one filter: every protein, family or complex on a path's signalling steps must be
expressed, in the Human Protein Atlas tissue consensus, in the tissue of the next cell population or region on the path,
or in some brain tissue when none follows. It removes paths; it adds no edge and changes no sign.
- Removed: the aripiprazole chain through the 5-HT2A receptor and prolactin to direct-pathway neurons fails at prolactin
  in the basal ganglia, in every stratum P5r listed it in. The commonest failures are hormones and secreted proteins
  (prolactin, insulin, leptin, POMC, BDNF), retinal and taste transducins, and receptors that bulk basal-ganglia tissue
  barely expresses (the 5-HT1A receptor, GluN3A).
- Kept: every construct keeps, in every lane, the cell populations it had in P5r's VIA table; a few bridged lanes lose
  cortical regions (prefrontal, medial prefrontal, prelimbic) or the accumbens core. That comparison also carries this
  run's new verdicts, so a region new to a lane is a clearance, not the rule.
- The HEADLINE lane still reaches locomotor hyperactivity through direct-pathway neurons, from the D2 receptor directly
  and through long cascades of proteins expressed throughout the brain (ERK, PKA, the glucocorticoid receptor, protein
  phosphatase 2A). The rule cannot tell that such a cascade was measured in another cell.
- The three synthesis chains survive: haloperidol to indirect-pathway neurons and the aversive internal state, the
  indirect pathway to parkinsonism, and the lasting D2 rise after withdrawal. Some of the last chain's P5r paths fail,
  mostly on proteins with no placed node after them (prolactin, leptin, transducins, a kidney-type cation transporter).
- The queue dropped P5r's leftovers that lay only on excluded paths; the rest were judged before the cap stopped it.

Caveats. EXPLORATORY: no nulls, no time slice, no gate queries; nothing is V-B, V-C or V-D; nothing is ranked. Tissue
expression is a bulk-tissue average, not proof that a protein is in the cell type a path passes through: a protein made
by a small population (the serotonin transporter of raphe neurons, excluded in pass 1) can fail a regional average, and a
protein found everywhere passes wherever its finding was made. UNKNOWN_EXPRESSION passes. P5r's caveats hold: a
transmitter class gives a usual sign, a bridge is an assumption, a necessity finding is read as a contribution, a count
past the step bound is not a count and no count is a frequency. Nothing here is evidence in people.

<!-- BEGIN GENERATED (engine/v8/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. A stratum is (question, state, start, construct, class, net sign, lane); a lane is a set of flags (BRIDGED, MULTI_READOUT, NECESSITY, SUFFICIENCY), HEADLINE none. Each stratum lists at most 25 paths, shortest first; its count is exact when enumeration ends within 100,000 steps, else 'more than' that bound.

## Pass 1 and the queue

Candidate strata: 1891; listed candidate paths: 34837. GATED usable 35461, reachable 15156, queued 300; by route {"R1-SIGNOR": 1869, "R2": 13287}; queued by walk hops {"4": 300}. The queue starts with P5R's 98 queued, unjudged statements (98 still GATED, 54 on a candidate path the context rule keeps, 44 dropped), then GATED statements on kept candidate paths (1929); queued by part {"LEFTOVER_P5R": 54, "REACHABILITY": 246}.

## On-demand judging (box A14)

Queued 300, judged 223, not judged 77 {}; by final state {"CLEARED": 104, "INSUFFICIENT": 3, "REJECTED": 116}; arbiter calls 22; carried from P5Y, P5Z, P5V, P5U, P5S, P5R: {"CLEARED": 591, "INSUFFICIENT": 34, "REJECTED": 875}; CLEARED usable in pass 2: 1635. By queue part {"LEFTOVER_P5R": {"CLEARED": 28, "INSUFFICIENT": 1, "REJECTED": 25}, "REACHABILITY": {"CLEARED": 76, "INSUFFICIENT": 2, "REJECTED": 91}}.

## Spend

At seat prices: $2.687299 of the $3 cap.

## Strata

Strata 1334; count status {"EXACT": 1246, "MORE_THAN_BOUND": 88}; listings cut short by the bound 0; paths filed under another stratum after merging 0.

| question | state | class | sign | lane | strata | exact | more than bound | paths in exact | listed | listed through population | listed through region activity |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | SIGNED | BRIDGED | 32 | 32 | 0 | 15466 | 756 | 756 | 756 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 40 | 40 | 0 | 3158 | 780 | 780 | 780 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 16 | 16 | 0 | 10166 | 400 | 400 | 400 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 20 | 20 | 0 | 13796 | 500 | 500 | 500 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 5830 | 750 | 750 | 750 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 8740 | 424 | 424 | 424 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 62 | 50 | 12 | 65064 | 1222 | 597 | 591 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 62 | 62 | 0 | 49234 | 1199 | 48 | 1193 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 16 | 14 | 2 | 6221 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 38 | 28 | 10 | 28750 | 808 | 418 | 401 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 25 | 25 | 0 | 19184 | 410 | 19 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 1830 | 702 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 14084 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | NECESSITY | 19 | 19 | 0 | 27093 | 404 | 300 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 33 | 25 | 8 | 127590 | 700 | 273 | 588 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 42 | 40 | 2 | 82597 | 848 | 185 | 848 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 2839 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 32 | 26 | 6 | 56500 | 677 | 235 | 576 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 19 | 19 | 0 | 9457 | 204 | 109 | 105 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 26 | 26 | 0 | 936 | 246 | 91 | 94 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 14 | 14 | 0 | 11282 | 193 | 179 | 91 |
| Q1 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 24 | 24 | 0 | 24 | 24 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 15 | 15 | 0 | 15 | 15 | 0 | 0 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED | 16 | 16 | 0 | 6592 | 400 | 400 | 400 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED+MULTI_READOUT | 40 | 40 | 0 | 1312 | 412 | 412 | 412 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 10 | 10 | 0 | 4396 | 250 | 250 | 250 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 2400 | 398 | 398 | 398 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+NECESSITY | 10 | 10 | 0 | 1858 | 250 | 250 | 250 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 38 | 38 | 0 | 5383 | 820 | 655 | 18 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 36 | 36 | 0 | 27 | 27 | 25 | 27 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 20 | 18 | 2 | 36014 | 500 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+NECESSITY | 36 | 36 | 0 | 1038 | 485 | 485 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 16 | 16 | 0 | 10836 | 400 | 10 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 1830 | 702 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 14084 | 400 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | NECESSITY | 16 | 16 | 0 | 9509 | 400 | 231 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 14 | 14 | 0 | 173 | 158 | 158 | 150 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 145 | 142 | 142 | 142 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 2839 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 18 | 18 | 0 | 78 | 78 | 78 | 74 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 4 | 4 | 0 | 5239 | 100 | 4 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 8 | 8 | 0 | 842 | 152 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | NECESSITY | 4 | 4 | 0 | 4053 | 100 | 73 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | HEADLINE | 9 | 9 | 0 | 9 | 9 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 4 | 4 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 8 | 8 | 0 | 7854 | 107 | 31 | 10 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 0 | 21 | 21 | 21 | 21 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 8 | 8 | 0 | 14 | 14 | 14 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 0 | 2 | 2 | 2 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 2 | 2 | 0 | 111 | 38 | 38 | 38 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 105 | 62 | 62 | 62 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 3 | 3 | 0 | 41 | 30 | 30 | 30 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | HEADLINE | 2 | 2 | 0 | 12 | 12 | 12 | 11 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | MULTI_READOUT | 3 | 3 | 0 | 13 | 13 | 13 | 13 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | NECESSITY | 2 | 2 | 0 | 9 | 9 | 9 | 8 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 11 | 11 | 0 | 11 | 11 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | MULTI_READOUT | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED | 8 | 8 | 0 | 8 | 8 | 8 | 8 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED+MULTI_READOUT | 24 | 24 | 0 | 12 | 12 | 12 | 12 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED | 4 | 4 | 0 | 52 | 52 | 52 | 52 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 0 | 108 | 108 | 108 | 108 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 0 | 20 | 20 | 20 | 20 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 20 | 20 | 0 | 9328 | 258 | 30 | 6 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 12 | 12 | 12 | 12 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 10 | 0 | 10 | 0 | 250 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 16 | 16 | 16 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 1 | 1 | 0 | 52 | 25 | 25 | 25 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 44 | 33 | 33 | 33 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 | 1 | 0 | 20 | 20 | 20 | 20 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED | 4 | 4 | 0 | 379 | 100 | 100 | 100 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 117 | 76 | 76 | 76 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 2 | 2 | 0 | 197 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 2 | 2 | 0 | 192 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 121 | 51 | 51 | 51 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 2 | 2 | 0 | 169 | 27 | 27 | 27 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 15 | 15 | 0 | 5385 | 254 | 166 | 129 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 15 | 0 | 1679 | 177 | 24 | 177 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 1028 | 100 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 9 | 9 | 0 | 3051 | 157 | 106 | 56 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 0 | 170 | 50 | 4 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 108 | 94 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 2 | 2 | 0 | 3603 | 50 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | NECESSITY | 2 | 2 | 0 | 490 | 50 | 14 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 6 | 6 | 0 | 5498 | 92 | 40 | 92 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 9 | 9 | 0 | 2687 | 102 | 24 | 102 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 6 | 6 | 0 | 2534 | 79 | 25 | 79 |
| Q3 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 2 | 2 | 0 | 2 | 2 | 0 | 0 |

## The VIA table

Rows 2169 (construct, node at L3 or L4, lane, sign at the node, net sign; each with one shortest exemplar); by node type {"POPULATION_ACTIVITY": 531, "REGION_ACTIVITY": 684, "VAR": 954}; exemplar searches 1037; rows found by reachability with no simple exemplar within the step bound (walks that revisit a node, or the bound reached), not listed: {"Q1|ACUTE|chembl:CHEMBL1112|": 8, "Q1|ACUTE|chembl:CHEMBL12713|": 18, "Q1|ACUTE|chembl:CHEMBL178803|": 18, "Q1|ACUTE|chembl:CHEMBL2105760|": 8, "Q1|ACUTE|chembl:CHEMBL42|": 24, "Q1|ACUTE|chembl:CHEMBL54|": 18, "Q1|ACUTE|chembl:CHEMBL71|": 18, "Q1|ACUTE|chembl:CHEMBL8809|": 18, "Q2|ADAPTED|chembl:CHEMBL1112|": 10, "Q2|ADAPTED|chembl:CHEMBL12713|": 22, "Q2|ADAPTED|chembl:CHEMBL178803|": 22, "Q2|ADAPTED|chembl:CHEMBL2105760|": 12, "Q2|ADAPTED|chembl:CHEMBL26|": 2, "Q2|ADAPTED|chembl:CHEMBL42|": 22, "Q2|ADAPTED|chembl:CHEMBL54|": 35, "Q2|ADAPTED|chembl:CHEMBL71|": 22, "Q2|ADAPTED|chembl:CHEMBL8809|": 25, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL1112|": 35, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL54|": 69, "Q2|LATE_WITHDRAWAL|chembl:CHEMBL54|": 57, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001881|level|S-a42ddcc34408ac70:p3": 35, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001882|level|S-a42ddcc34408ac70:p2": 40, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001883|level|S-a42ddcc34408ac70:p4": 35, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0005383|level|S-a42ddcc34408ac70:p1": 35, "Q3|ACUTE|chembl:CHEMBL331372|": 9, "Q3|ACUTE|uniprot:P29274|": 14}.

| question | state | lane | level | rows |
|---|---|---|---|---|
| Q1 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 42 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L3 | 75 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 373 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L3 | 66 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L4 | 107 |
| Q1 | ACUTE | BRIDGED | L3 | 185 |
| Q1 | ACUTE | BRIDGED | L4 | 343 |
| Q1 | ACUTE | HEADLINE | L3 | 29 |
| Q1 | ACUTE | NECESSITY | L3 | 26 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 52 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT | L3 | 40 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT | L4 | 113 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L3 | 23 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L4 | 28 |
| Q2 | ADAPTED | BRIDGED | L3 | 58 |
| Q2 | ADAPTED | BRIDGED | L4 | 68 |
| Q2 | ADAPTED | HEADLINE | L3 | 15 |
| Q2 | ADAPTED | NECESSITY | L3 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT | L3 | 6 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT | L4 | 37 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L3 | 4 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L4 | 14 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED | L3 | 8 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED | L4 | 25 |
| Q2 | EARLY_WITHDRAWAL | HEADLINE | L3 | 2 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 21 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+MULTI_READOUT | L3 | 15 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+MULTI_READOUT | L4 | 64 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+NECESSITY | L3 | 10 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+NECESSITY | L4 | 16 |
| Q2 | LATE_WITHDRAWAL | BRIDGED | L3 | 20 |
| Q2 | LATE_WITHDRAWAL | BRIDGED | L4 | 34 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 8 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT | L3 | 12 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 73 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L3 | 10 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L4 | 18 |
| Q3 | ACUTE | BRIDGED | L3 | 30 |
| Q3 | ACUTE | BRIDGED | L4 | 63 |
| Q3 | ACUTE | HEADLINE | L3 | 2 |
| Q3 | ACUTE | NECESSITY | L3 | 2 |

### Per construct: populations and regions on SIGNED paths (HEADLINE lane first; signs: at the node / net)

| construct | lane | populations (signs) | regions (signs) | starting drugs |
|---|---|---|---|---|
| construct:anxiety-like-arousal | BRIDGED | CL:4023029 (+1/+1) | none | 2 |
| construct:aversive-internal-state | HEADLINE | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1) | none | 5 |
| construct:aversive-internal-state | BRIDGED | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000955 (+1/+1, +1/-1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 16 |
| construct:drug-induced-parkinsonism | BRIDGED | CL:1001474 (+1/+1, +1/-1, -1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000955 (+1/+1, +1/-1); UBERON:0001882 (-1/+1, -1/-1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/+1, +1/-1, -1/+1, -1/-1); UBERON:0002476 (+1/+1, +1/-1, -1/+1, -1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 14 |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000955 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1); UBERON:0010011 (-1/+1) | 18 |
| construct:failed-motor-suppression | BRIDGED+NECESSITY | CL:4023029 (+1/-1) | none | 2 |
| construct:locomotor-hyperactivity | HEADLINE | CL:0000540 (+1/+1); CL:0000700 (+1/+1, -1/-1); CL:4023026 (+1/+1, -1/-1) | none | 12 |
| construct:locomotor-hyperactivity | BRIDGED | CL:0000700 (-1/-1); CL:1001474 (+1/-1, -1/+1); CL:4023026 (+1/+1, +1/-1, -1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000451 (+1/+1, -1/-1); UBERON:0000955 (+1/+1, +1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, -1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 19 |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000955 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1); UBERON:0010011 (-1/+1) | 18 |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/-1) | UBERON:0000955 (+1/+1, +1/-1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | NECESSITY | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1); CL:1001474 (+1/-1, -1/+1) | none | 12 |
| construct:orofacial-dyskinesia | BRIDGED+MULTI_READOUT | CL:4023029 (+1/-1) | none | 2 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | CL:1001474 (+1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000955 (+1/-1); UBERON:0001873 (+1/-1); UBERON:0001881 (+1/-1); UBERON:0001882 (+1/-1); UBERON:0001883 (+1/-1); UBERON:0001906 (+1/+1, -1/-1); UBERON:0002435 (+1/+1, -1/-1); UBERON:0002476 (+1/-1, -1/+1); UBERON:0005382 (+1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT+NECESSITY | none | UBERON:0000451 (+1/+1, -1/-1); UBERON:0000955 (+1/+1, +1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, -1/+1, -1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0002435 (+1/+1, +1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 16 |
| construct:repetitive-motor-output | BRIDGED+NECESSITY | CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/-1) | UBERON:0000955 (+1/+1, +1/-1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 16 |

## Late withdrawal

Strata 114; VIA rows 180; missing starts [].

| start | origin (adaptation) | class | sign | lane | strata |
|---|---|---|---|---|---|
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED | 4 |
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 6 |
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED | 1 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| chembl:CHEMBL85 | none | SHORTCUT | SIGNED | HEADLINE | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | SIGNED | BRIDGED | 2 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | SIGNED | BRIDGED | 2 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | SIGNED | BRIDGED | 2 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | SIGNED | BRIDGED | 2 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |

## Gap register

Rows by kind {"ADAPTATION_REVERSAL_UNKNOWN": 22, "COUNTER_INTO_CONSTRUCT": 59, "LEVEL": 92, "MISSING_LEVEL": 19, "SKIPPED_TRANSITION": 40, "UNMAPPED_READOUT": 988}.

| question | state | missing transition (furthest level by full steps) | starts |
|---|---|---|---|
| Q1 | ACUTE | L0>L1 | 11 |
| Q1 | ACUTE | L4>L5 | 10 |
| Q2 | ADAPTED | L0>L1 | 11 |
| Q2 | ADAPTED | L4>L5 | 10 |
| Q2 | EARLY_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L0>L1 | 21 |
| Q2 | LATE_WITHDRAWAL | L4>L5 | 4 |
| Q3 | ACUTE | L0>L1 | 3 |
| Q3 | ACUTE | L4>L5 | 1 |

| question | state | class | skipped transition | listed paths |
|---|---|---|---|---|
| Q1 | ACUTE | FULL | L4>L6 | 3610 |
| Q1 | ACUTE | PARTIAL | L0>L3 | 730 |
| Q1 | ACUTE | PARTIAL | L0>L4 | 542 |
| Q1 | ACUTE | PARTIAL | L1>L3 | 208 |
| Q1 | ACUTE | PARTIAL | L1>L6 | 30 |
| Q1 | ACUTE | PARTIAL | L2>L4 | 3971 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 2514 |
| Q1 | ACUTE | PARTIAL | L3>L6 | 1650 |
| Q1 | ACUTE | PARTIAL | L4>L6 | 4670 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 39 |
| Q2 | ADAPTED | FULL | L4>L6 | 1710 |
| Q2 | ADAPTED | PARTIAL | L0>L4 | 814 |
| Q2 | ADAPTED | PARTIAL | L1>L3 | 394 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 30 |
| Q2 | ADAPTED | PARTIAL | L2>L4 | 408 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 2784 |
| Q2 | ADAPTED | PARTIAL | L3>L6 | 1482 |
| Q2 | ADAPTED | PARTIAL | L4>L6 | 413 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 13 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L3 | 66 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L4 | 346 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L4 | 2 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L6 | 180 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3>L6 | 39 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4>L6 | 193 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | FULL | L4>L6 | 200 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L0>L4 | 204 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L4 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L6 | 483 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3>L6 | 40 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4>L6 | 96 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | FULL | L4>L6 | 354 |
| Q3 | ACUTE | PARTIAL | L0>L4 | 339 |
| Q3 | ACUTE | PARTIAL | L2>L4 | 502 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 354 |
| Q3 | ACUTE | PARTIAL | L3>L6 | 224 |
| Q3 | ACUTE | PARTIAL | L4>L6 | 641 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

## Traced statements

F4 (one statement of each group: S-6d1cc60d30c8f75c, S-a97108140e82cb30; S-47568158940fe732, S-2671a4565a6c5803:c2): in 1 stratum listings and 2 VIA rows.

| question | state | start | construct | class | sign | lane | rank | hops | count |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | PARTIAL | +1 | BRIDGED | 1 | 2 | 896 |

| question | state | start | construct | node | lane | sign at node | net sign |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:CL:4023029|CL:4023029|activity | BRIDGED | +1 | +1 |
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:uniprot:P01100|CL:4023029|expression | BRIDGED | +1 | +1 |

## Transmitter classes

P5R's classes, reused (OLS4 hierarchicalAncestors, cl release 2026-06-08; every CL id that is the subject of a PROJECTS_TO statement in the store). A class gives a projection's usual sign (GABAergic -1, glutamatergic +1); BOTH and NEITHER leave it UNKNOWN.

| CL id | label | class | sign | PROJECTS_TO statements | usable edges (P5R pass 1) |
|---|---|---|---|---|---|
| CL:0000540 | neuron | NEITHER | UNKNOWN | 12 | 8 |
| CL:0000598 | pyramidal neuron | NEITHER | UNKNOWN | 1 | 0 |
| CL:0000617 | GABAergic neuron | GABAERGIC | -1 | 1 | 1 |
| CL:0000700 | dopaminergic neuron | NEITHER | UNKNOWN | 6 | 6 |
| CL:0010012 | cerebral cortex neuron | NEITHER | UNKNOWN | 4 | 4 |
| CL:1001474 | medium spiny neuron | GABAERGIC | -1 | 7 | 5 |
| CL:4023026 | direct pathway medium spiny neuron | GABAERGIC | -1 | 3 | 2 |
| CL:4023029 | indirect pathway medium spiny neuron | GABAERGIC | -1 | 5 | 3 |

## The TRANSMITTER_SIGN step

Pass 1: transmitter-signed statements 11; counted paths with the step in SIGNED strata (exact strata only, paths the rule keeps) 244006.

| question | state | sign | lane | strata | paths (exact strata) | strata past bound | listed |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | SIGNED | BRIDGED | 53 | 68069 | 36 | 827 |
| Q1 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 74 | 72031 | 9 | 1177 |
| Q1 | ACUTE | SIGNED | BRIDGED+NECESSITY | 23 | 1 | 22 | 410 |
| Q1 | ACUTE | UNSIGNED | BRIDGED | 46 | 134481 | 28 | 578 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 69 | 103259 | 12 | 851 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 41 | 74147 | 13 | 545 |
| Q2 | ADAPTED | SIGNED | BRIDGED | 23 | 30786 | 19 | 414 |
| Q2 | ADAPTED | SIGNED | BRIDGED+MULTI_READOUT | 65 | 32362 | 0 | 772 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED | 21 | 30923 | 8 | 322 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+MULTI_READOUT | 61 | 51084 | 0 | 778 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+NECESSITY | 21 | 41831 | 0 | 331 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED | 2 | 0 | 2 | 9 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 7 | 23 | 0 | 23 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED | 3 | 130 | 0 | 22 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 7 | 89 | 0 | 41 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 3 | 43 | 0 | 33 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED | 5 | 0 | 5 | 13 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 24 | 0 | 24 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED | 5 | 572 | 0 | 38 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 15 | 168 | 0 | 140 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 5 | 48 | 0 | 44 |
| Q3 | ACUTE | SIGNED | BRIDGED | 6 | 25118 | 2 | 150 |
| Q3 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 12 | 15592 | 0 | 224 |
| Q3 | ACUTE | SIGNED | BRIDGED+NECESSITY | 4 | 0 | 4 | 53 |
| Q3 | ACUTE | UNSIGNED | BRIDGED | 5 | 28445 | 0 | 82 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 15598 | 0 | 124 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 5 | 456 | 1 | 74 |

Pass 2: transmitter-signed statements 11 {"GABAERGIC": 11}; listed or exemplar paths with the step 7073.

| question | state | sign | lane | strata | paths (exact strata) | strata past bound | listed |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | SIGNED | BRIDGED | 55 | 15521 | 12 | 786 |
| Q1 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 65 | 3233 | 0 | 813 |
| Q1 | ACUTE | SIGNED | BRIDGED+NECESSITY | 24 | 10168 | 6 | 411 |
| Q1 | ACUTE | UNSIGNED | BRIDGED | 46 | 13977 | 8 | 588 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 69 | 5997 | 2 | 851 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 45 | 8938 | 5 | 516 |
| Q2 | ADAPTED | SIGNED | BRIDGED | 27 | 6800 | 0 | 418 |
| Q2 | ADAPTED | SIGNED | BRIDGED+MULTI_READOUT | 61 | 1337 | 0 | 437 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED | 20 | 4561 | 0 | 400 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+MULTI_READOUT | 60 | 2545 | 0 | 540 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+NECESSITY | 20 | 1932 | 0 | 324 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED | 2 | 14 | 0 | 10 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 21 | 0 | 21 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED | 2 | 100 | 0 | 35 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 87 | 0 | 47 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 2 | 39 | 0 | 29 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED | 5 | 16 | 0 | 14 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 24 | 0 | 24 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED | 5 | 104 | 0 | 77 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 15 | 152 | 0 | 141 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 5 | 40 | 0 | 40 |
| Q3 | ACUTE | SIGNED | BRIDGED | 8 | 474 | 0 | 162 |
| Q3 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 12 | 141 | 0 | 100 |
| Q3 | ACUTE | SIGNED | BRIDGED+NECESSITY | 4 | 252 | 0 | 55 |
| Q3 | ACUTE | UNSIGNED | BRIDGED | 4 | 232 | 0 | 90 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 145 | 0 | 75 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 3 | 199 | 0 | 52 |

| population | class | to (region activity) | steps on listed or exemplar paths |
|---|---|---|---|
| CL:1001474 | GABAERGIC | var:UBERON:0001966|UBERON:0001966|activity | 815 |
| CL:1001474 | GABAERGIC | var:UBERON:0002476|UBERON:0002476|activity | 5918 |
| CL:4023026 | GABAERGIC | var:UBERON:0001966|UBERON:0001966|activity | 296 |
| CL:4023029 | GABAERGIC | var:UBERON:0002476|UBERON:0002476|activity | 44 |

## SIGNED paths through both a cell population and a region

Listed SIGNED paths (at most 25 per stratum) whose nodes include a population variable and a region's activity, by construct and lane (HEADLINE first).

| construct | lane | strata | listed paths | with TRANSMITTER_SIGN | populations | regions | starting drugs | question|state |
|---|---|---|---|---|---|---|---|---|
| construct:drug-induced-parkinsonism | BRIDGED | 34 | 522 | 519 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 11 | Q1|ACUTE, Q3|ACUTE |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | 52 | 306 | 303 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476, UBERON:0010011 | 14 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED | 61 | 874 | 871 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 16 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | 52 | 306 | 303 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476, UBERON:0010011 | 14 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | 28 | 466 | 466 | CL:1001474, CL:4023029 | UBERON:0002476 | 11 | Q1|ACUTE, Q3|ACUTE |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | 60 | 792 | 789 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 15 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |

## The context rule: the expression record

Human Protein Atlas rna_tissue_consensus.tsv.zip (rna_tissue_consensus.tsv): sha256 b001903da23f802c8dfbd1b6b3a8c20b831fedd4932f4bb721b06622d83ae60b, 5293680 bytes, Last-Modified Thu, 06 Nov 2025 03:00:57 GMT, 1026292 rows, 51 tissues, 20151 gene names (10 given to more than one gene). Licence as read on https://www.proteinatlas.org/about/licence: Creative Commons Attribution 4.0 International License (the registry says CC BY-SA 3.0; brief correction C2); only per-node flags and the sha256 are kept. EXPRESSED: nTPM at least 1.0 and at least 0.01 of the gene's highest tissue; ANY_BRAIN: EXPRESSED in one of amygdala, basal ganglia, cerebellum, cerebral cortex, hippocampal formation, hypothalamus, midbrain, spinal cord.

Gene mapping: 8646 proteins, by source {"HPA_AMBIGUOUS": 5, "NO_HPA_ROW": 77, "STORE_LABEL": 7152, "UNIPROT": 1412}; UniProt queried for 1490 {"batches_ok": 15}. Tested nodes 9050 {"COMPLEX": 9, "FAMILY": 395, "PROTEIN": 8646}.

| target | EXPRESSED | NOT_EXPRESSED | UNKNOWN_EXPRESSION |
|---|---|---|---|
| ANY_BRAIN | 7061 | 1907 | 82 |
| amygdala | 6343 | 2625 | 82 |
| basal ganglia | 6483 | 2485 | 82 |
| cerebellum | 5978 | 2990 | 82 |
| cerebral cortex | 6638 | 2330 | 82 |
| hippocampal formation | 6397 | 2571 | 82 |
| hypothalamus | 6444 | 2524 | 82 |
| midbrain | 6372 | 2596 | 82 |

Place table: 71 places, by tissue {"ANY_BRAIN": 37, "amygdala": 2, "basal ganglia": 18, "cerebellum": 1, "cerebral cortex": 6, "midbrain": 7}, by rule {"ANY_BRAIN_DEFAULT": 37, "CELL_CLASS": 5, "NAMED": 29}.

| place | label | tissue | how |
|---|---|---|---|
| CL:0000099 | interneuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000108 | cholinergic neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000233 | platelet | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000540 | neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000542 | lymphocyte | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000598 | pyramidal neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000617 | GABAergic neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0000700 | dopaminergic neuron | midbrain | CELL_CLASS |
| CL:0000850 | serotonergic neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0010012 | cerebral cortex neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:0020010 | arkypallidal neuron | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| CL:1001474 | medium spiny neuron | basal ganglia | CELL_CLASS |
| CL:4023026 | direct pathway medium spiny neuron | basal ganglia | CELL_CLASS |
| CL:4023029 | indirect pathway medium spiny neuron | basal ganglia | CELL_CLASS |
| CL:4072007 | A10 dopaminergic neuron | midbrain | CELL_CLASS |
| UBERON:0000349 | limbic system | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0000451 | prefrontal cortex | cerebral cortex | NAMED |
| UBERON:0000955 | None | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0000956 | cerebral cortex | cerebral cortex | NAMED |
| UBERON:0001384 | primary motor cortex | cerebral cortex | NAMED |
| UBERON:0001870 | frontal cortex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001873 | caudate nucleus | basal ganglia | NAMED |
| UBERON:0001874 | putamen | basal ganglia | NAMED |
| UBERON:0001876 | amygdala | amygdala | NAMED |
| UBERON:0001881 | island of Calleja | basal ganglia | NAMED |
| UBERON:0001882 | nucleus accumbens | basal ganglia | NAMED |
| UBERON:0001883 | olfactory tubercle | basal ganglia | NAMED |
| UBERON:0001890 | forebrain | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001891 | midbrain | midbrain | NAMED |
| UBERON:0001897 | dorsal plus ventral thalamus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001900 | ventral thalamus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001906 | subthalamic nucleus | basal ganglia | NAMED |
| UBERON:0001907 | zona incerta | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001910 | medial forebrain bundle | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001920 | paraventricular nucleus of thalamus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001930 | paraventricular nucleus of hypothalamus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001941 | lateral habenular nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001942 | medial habenular nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001945 | superior colliculus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001950 | neocortex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0001965 | substantia nigra pars compacta | midbrain | NAMED |
| UBERON:0001966 | substantia nigra pars reticulata | midbrain | NAMED |
| UBERON:0002034 | suprachiasmatic nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002037 | cerebellum | cerebellum | NAMED |
| UBERON:0002038 | substantia nigra | midbrain | NAMED |
| UBERON:0002043 | dorsal raphe nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002127 | inferior olivary complex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002129 | cerebellar cortex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002130 | cerebellar nuclear complex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002142 | pedunculopontine tegmental nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002148 | locus ceruleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002151 | pontine nuclear group | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002435 | striatum | basal ganglia | NAMED |
| UBERON:0002476 | lateral globus pallidus | basal ganglia | NAMED |
| UBERON:0002477 | medial globus pallidus | basal ganglia | NAMED |
| UBERON:0002667 | lateral septal nucleus | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0002691 | ventral tegmental area | midbrain | NAMED |
| UBERON:0002778 | ventral pallidum | basal ganglia | NAMED |
| UBERON:0003027 | cingulate cortex | cerebral cortex | NAMED |
| UBERON:0004684 | raphe nuclei | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0005382 | dorsal striatum | basal ganglia | NAMED |
| UBERON:0005383 | caudate-putamen | basal ganglia | NAMED |
| UBERON:0006107 | basolateral amygdaloid nuclear complex | amygdala | NAMED |
| UBERON:0010011 | collection of basal ganglia | basal ganglia | NAMED |
| UBERON:0012170 | core of nucleus accumbens | basal ganglia | NAMED |
| UBERON:0012171 | shell of nucleus accumbens | basal ganglia | NAMED |
| UBERON:0016634 | premotor cortex | cerebral cortex | NAMED |
| UBERON:0022352 | medial orbital frontal cortex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:0035975 | intergeniculate leaflet of the lateral geniculate complex | ANY_BRAIN | ANY_BRAIN_DEFAULT |
| UBERON:4450000 | medial prefrontal cortex | cerebral cortex | NAMED |
| UBERON:8440032 | prelimbic area | ANY_BRAIN | ANY_BRAIN_DEFAULT |

## Paths kept and excluded by the context rule

Counts of v2 merge groups (paths) in engine v7's strata (the rule off), each checked by the rule; exact where engine v7's enumeration ends within the step bound; 'emptied': exact strata the rule leaves with no path; past the bound, the excluded paths seen before it are a lower bound.

Pass 1 totals {"excluded_exact": 455554, "excluded_seen_past_bound": 5426749, "kept_exact": 923354, "strata": 1978, "strata_emptied": 59, "strata_exact": 1071, "strata_more_than_bound": 907, "unfiltered_exact": 1378908}.

| question | state | class | sign | lane | strata | strata exact | unfiltered exact | kept exact | excluded exact | strata emptied | strata more than bound | excluded seen past bound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | SIGNED | BRIDGED | 32 | 12 | 58411 | 41952 | 16459 | 0 | 20 | 128179 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 44 | 63067 | 45570 | 17497 | 0 | 4 | 15395 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 16 | 0 | 0 | 0 | 0 | 0 | 16 | 110992 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 20 | 7 | 90853 | 64975 | 25878 | 0 | 13 | 92722 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 24 | 63625 | 45156 | 18469 | 0 | 6 | 39929 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 20 | 11 | 64002 | 41526 | 22476 | 0 | 9 | 63451 |
| Q1 | ACUTE | FULL | UNSIGNED | HEADLINE | 20 | 20 | 69374 | 27465 | 41909 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 30 | 30 | 3736 | 1040 | 2696 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | UNSIGNED | NECESSITY | 20 | 20 | 64010 | 26145 | 37865 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 62 | 14 | 22 | 22 | 0 | 0 | 48 | 453677 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 62 | 46 | 75077 | 57931 | 17146 | 0 | 16 | 60676 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 32 | 12 | 4060 | 3948 | 112 | 0 | 20 | 87247 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 38 | 6 | 8 | 8 | 0 | 0 | 32 | 295937 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 54 | 6 | 7 | 7 | 0 | 0 | 48 | 511171 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 32 | 0 | 0 | 0 | 0 | 0 | 32 | 71128 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 32 | 0 | 0 | 0 | 0 | 0 | 32 | 180686 |
| Q1 | ACUTE | PARTIAL | SIGNED | NECESSITY | 35 | 3 | 4 | 4 | 0 | 0 | 32 | 208988 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 54 | 30 | 2024 | 1569 | 455 | 0 | 24 | 193044 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 50 | 36 | 100310 | 61621 | 38689 | 0 | 14 | 72374 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 16 | 11 | 6191 | 4266 | 1925 | 1 | 5 | 25405 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 40 | 21 | 71446 | 55485 | 15961 | 0 | 19 | 141103 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 40 | 28 | 39990 | 17047 | 22943 | 0 | 12 | 150536 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 42 | 34 | 580 | 484 | 96 | 0 | 8 | 15246 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 16 | 2 | 7010 | 6074 | 936 | 0 | 14 | 84521 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 38 | 30 | 41115 | 17170 | 23945 | 8 | 8 | 64857 |
| Q1 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 15 | 15 | 15 | 15 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED | 16 | 0 | 0 | 0 | 0 | 0 | 16 | 92044 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 44838 | 32290 | 12548 | 8 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 10 | 6 | 42916 | 31219 | 11697 | 0 | 4 | 35245 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 81020 | 51330 | 29690 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+NECESSITY | 10 | 10 | 63820 | 41984 | 21836 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | HEADLINE | 10 | 10 | 7070 | 6426 | 644 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | MULTI_READOUT | 30 | 30 | 780 | 780 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | NECESSITY | 10 | 10 | 382 | 382 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 40 | 0 | 0 | 0 | 0 | 0 | 40 | 242043 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 52 | 52 | 605 | 74 | 531 | 12 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 40 | 12 | 4640 | 4512 | 128 | 0 | 28 | 127175 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+NECESSITY | 40 | 2 | 0 | 0 | 0 | 0 | 38 | 226338 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 32 | 4 | 22780 | 19268 | 3512 | 0 | 28 | 120365 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | 32 | 0 | 0 | 0 | 0 | 0 | 32 | 71128 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 32 | 0 | 0 | 0 | 0 | 0 | 32 | 180686 |
| Q2 | ADAPTED | PARTIAL | SIGNED | NECESSITY | 32 | 0 | 0 | 0 | 0 | 0 | 32 | 179795 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 25 | 17 | 2331 | 1940 | 391 | 0 | 8 | 31628 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 33 | 33 | 958 | 427 | 531 | 2 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 18 | 13 | 21592 | 17158 | 4434 | 1 | 5 | 26526 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 27 | 19 | 2340 | 1223 | 1117 | 1 | 8 | 16193 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 28 | 20 | 4033 | 3560 | 473 | 0 | 8 | 43914 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 24 | 16 | 486 | 390 | 96 | 0 | 8 | 15246 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 16 | 2 | 7010 | 6074 | 936 | 0 | 14 | 84521 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | NECESSITY | 30 | 22 | 5029 | 3596 | 1433 | 8 | 8 | 55170 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | HEADLINE | 9 | 9 | 9 | 9 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | MULTI_READOUT | 4 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 12 | 2 | 3934 | 1610 | 2324 | 0 | 10 | 38664 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 13 | 13 | 47 | 23 | 24 | 2 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 12 | 2 | 6936 | 6048 | 888 | 0 | 10 | 66309 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 12 | 4 | 6386 | 1460 | 4926 | 0 | 8 | 21704 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 5 | 5 | 3727 | 3319 | 408 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 7 | 7 | 215 | 191 | 24 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 3 | 2 | 3003 | 2543 | 460 | 0 | 1 | 1716 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 5 | 5 | 1853 | 1627 | 226 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | HEADLINE | 2 | 2 | 12 | 12 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | MULTI_READOUT | 3 | 3 | 13 | 13 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | NECESSITY | 2 | 2 | 9 | 9 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 11 | 11 | 11 | 11 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | MULTI_READOUT | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED | 8 | 0 | 0 | 0 | 0 | 0 | 8 | 12492 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED+MULTI_READOUT | 24 | 24 | 512 | 12 | 500 | 12 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED | 4 | 4 | 40532 | 33320 | 7212 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 2164 | 1520 | 644 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 1512 | 772 | 740 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 122981 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 20 | 12 | 8 | 1 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 172551 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 20 | 0 | 0 | 0 | 0 | 0 | 20 | 8859 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 14 | 14 | 39664 | 32772 | 6892 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 76 | 68 | 8 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 5 | 0 | 0 | 0 | 0 | 0 | 5 | 7023 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 6 | 6 | 38032 | 31488 | 6544 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED | 4 | 2 | 20936 | 13884 | 7052 | 0 | 2 | 5428 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 22572 | 15310 | 7262 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 5325 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 3 | 1 | 2 | 2 | 0 | 0 | 2 | 9850 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 2 | 1644 | 1428 | 216 | 0 | 1 | 4897 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 3 | 2 | 226 | 153 | 73 | 0 | 1 | 5735 |
| Q3 | ACUTE | FULL | UNSIGNED | HEADLINE | 2 | 1 | 362 | 217 | 145 | 0 | 1 | 10726 |
| Q3 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 3 | 3 | 378 | 221 | 157 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | UNSIGNED | NECESSITY | 2 | 1 | 187 | 110 | 77 | 0 | 1 | 10654 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 15 | 5 | 15915 | 11237 | 4678 | 0 | 10 | 79101 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 13 | 20847 | 16511 | 4336 | 0 | 2 | 3532 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 8 | 2 | 457 | 443 | 14 | 0 | 6 | 15032 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 9 | 1 | 1 | 1 | 0 | 0 | 8 | 56759 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 6 | 0 | 0 | 0 | 0 | 0 | 6 | 61771 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 20030 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 8779 |
| Q3 | ACUTE | PARTIAL | SIGNED | NECESSITY | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 18969 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 11 | 9 | 3009 | 1593 | 1416 | 0 | 2 | 6785 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 12 | 9 | 376 | 305 | 71 | 0 | 3 | 6771 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 | 2 | 711 | 692 | 19 | 1 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 8 | 6 | 2712 | 1341 | 1371 | 0 | 2 | 6982 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 5 | 4 | 436 | 194 | 242 | 1 | 1 | 10614 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 2 | 2 | 606 | 404 | 202 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 2 | 1 | 31 | 30 | 1 | 0 | 1 | 825 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 3 | 2 | 1227 | 287 | 940 | 1 | 1 | 10604 |
| Q3 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |

Pass 2 totals {"excluded_exact": 444234, "excluded_seen_past_bound": 408732, "kept_exact": 575041, "strata": 1410, "strata_emptied": 77, "strata_exact": 1307, "strata_more_than_bound": 103, "unfiltered_exact": 1019275}; nodes missing from the expression record 0, places missing from the place table (read as ANY_BRAIN) 0.

| question | state | class | sign | lane | strata | strata exact | unfiltered exact | kept exact | excluded exact | strata emptied | strata more than bound | excluded seen past bound |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | SIGNED | BRIDGED | 32 | 32 | 26696 | 15466 | 11230 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 4286 | 3158 | 1128 | 8 | 0 | 0 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 16 | 16 | 19508 | 10166 | 9342 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 20 | 20 | 22714 | 13796 | 8918 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 8268 | 5830 | 2438 | 0 | 0 | 0 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 20 | 20 | 15601 | 8740 | 6861 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 62 | 46 | 67242 | 36095 | 31147 | 0 | 16 | 67408 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 62 | 62 | 65521 | 49234 | 16287 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 16 | 14 | 11480 | 6221 | 5259 | 0 | 2 | 9149 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 38 | 26 | 24079 | 10094 | 13985 | 0 | 12 | 47325 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 25 | 25 | 34307 | 19184 | 15123 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 3276 | 1830 | 1446 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 29880 | 14084 | 15796 | 0 | 12 | 40248 |
| Q1 | ACUTE | PARTIAL | SIGNED | NECESSITY | 35 | 35 | 77813 | 27093 | 50720 | 16 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 33 | 20 | 93456 | 62085 | 31371 | 0 | 13 | 77277 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 42 | 40 | 116110 | 82597 | 33513 | 0 | 2 | 6908 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 6134 | 2839 | 3295 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 32 | 26 | 79577 | 56500 | 23077 | 0 | 6 | 31331 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 19 | 19 | 16951 | 9457 | 7494 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 26 | 26 | 1482 | 936 | 546 | 0 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 19288 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 18 | 18 | 37747 | 11282 | 26465 | 4 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 24 | 24 | 24 | 24 | 0 | 0 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 15 | 15 | 15 | 15 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED | 16 | 16 | 12110 | 6592 | 5518 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 1754 | 1312 | 442 | 8 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 10 | 10 | 8059 | 4396 | 3663 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 3404 | 2400 | 1004 | 0 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+NECESSITY | 10 | 10 | 2610 | 1858 | 752 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 40 | 40 | 12278 | 5383 | 6895 | 2 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 69 | 27 | 42 | 12 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 20 | 16 | 30907 | 17112 | 13795 | 0 | 4 | 16403 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+NECESSITY | 40 | 40 | 3863 | 1038 | 2825 | 4 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 16 | 16 | 19873 | 10836 | 9037 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 3276 | 1830 | 1446 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 29880 | 14084 | 15796 | 0 | 12 | 40248 |
| Q2 | ADAPTED | PARTIAL | SIGNED | NECESSITY | 32 | 32 | 33366 | 9509 | 23857 | 16 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 14 | 14 | 1153 | 173 | 980 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 187 | 145 | 42 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 6134 | 2839 | 3295 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 18 | 18 | 617 | 78 | 539 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 4 | 4 | 9768 | 5239 | 4529 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 8 | 8 | 1388 | 842 | 546 | 0 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 19288 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | NECESSITY | 8 | 8 | 17054 | 4053 | 13001 | 4 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | HEADLINE | 9 | 9 | 9 | 9 | 0 | 0 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | MULTI_READOUT | 4 | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 8 | 6 | 2009 | 1128 | 881 | 0 | 2 | 4003 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 21 | 21 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 0 | 0 | 0 | 0 | 0 | 4 | 11668 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 8 | 8 | 616 | 14 | 602 | 1 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 2 | 2 | 111 | 111 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 105 | 105 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 3 | 3 | 41 | 41 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | HEADLINE | 2 | 2 | 12 | 12 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | MULTI_READOUT | 3 | 3 | 13 | 13 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | NECESSITY | 2 | 2 | 9 | 9 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 11 | 11 | 11 | 11 | 0 | 0 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | MULTI_READOUT | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED | 8 | 8 | 8 | 8 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | SIGNED | BRIDGED+MULTI_READOUT | 24 | 24 | 12 | 12 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED | 4 | 4 | 52 | 52 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 108 | 108 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 20 | 20 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 20 | 20 | 16444 | 9328 | 7116 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 12 | 12 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 10 | 0 | 0 | 0 | 0 | 0 | 10 | 18188 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 20 | 20 | 16 | 16 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 1 | 1 | 52 | 52 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 44 | 44 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 | 1 | 20 | 20 | 0 | 0 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED | 4 | 4 | 723 | 379 | 344 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 183 | 117 | 66 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 2 | 2 | 409 | 197 | 212 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 2 | 2 | 324 | 192 | 132 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 187 | 121 | 66 | 0 | 0 | 0 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 2 | 2 | 283 | 169 | 114 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 15 | 15 | 7980 | 5385 | 2595 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 15 | 2098 | 1679 | 419 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 1599 | 1028 | 571 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 9 | 9 | 4976 | 3051 | 1925 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 298 | 170 | 128 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 4 | 4 | 182 | 108 | 74 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 2 | 2 | 5615 | 3603 | 2012 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | NECESSITY | 4 | 4 | 1240 | 490 | 750 | 2 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 6 | 6 | 7020 | 5498 | 1522 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 9 | 9 | 3226 | 2687 | 539 | 0 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 6 | 6 | 3255 | 2534 | 721 | 0 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 3 | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 2 | 2 | 2 | 2 | 0 | 0 | 0 | 0 |

## Excluded nodes by tissue

Pass 2, exact strata: 107 (node, tissue) pairs; an excluded path counts once for each pair it fails on.

| tissue | pairs | path failures |
|---|---|---|
| ANY_BRAIN | 35 | 152908 |
| basal ganglia | 60 | 361621 |
| cerebral cortex | 12 | 8522 |

| node | symbol | kind | tissue | excluded paths | by lane |
|---|---|---|---|---|---|
| uniprot:P01236 | PRL | PROTEIN | ANY_BRAIN | 54960 | {"BRIDGED": 2894, "BRIDGED+MULTI_READOUT+NECESSITY": 6386, "BRIDGED+NECESSITY": 154, "HEADLINE": 9076, "MULTI_READOUT": 2284, "MULTI_READOUT+NECESSITY": 24460, "NECESSITY": 9706} |
| uniprot:P01236 | PRL | PROTEIN | basal ganglia | 53991 | {"BRIDGED": 16809, "BRIDGED+MULTI_READOUT": 6865, "BRIDGED+MULTI_READOUT+NECESSITY": 1818, "BRIDGED+NECESSITY": 10284, "HEADLINE": 537, "NECESSITY": 17678} |
| uniprot:Q8TCU5 | GRIN3A | PROTEIN | basal ganglia | 47656 | {"BRIDGED": 15454, "BRIDGED+MULTI_READOUT": 2692, "BRIDGED+MULTI_READOUT+NECESSITY": 2835, "BRIDGED+NECESSITY": 8323, "HEADLINE": 582, "NECESSITY": 17770} |
| uniprot:P23560 | BDNF | PROTEIN | basal ganglia | 34877 | {"BRIDGED": 10815, "BRIDGED+MULTI_READOUT": 3635, "BRIDGED+NECESSITY": 6654, "HEADLINE": 325, "NECESSITY": 13448} |
| uniprot:A8MTJ3 | GNAT3 | PROTEIN | basal ganglia | 34693 | {"BRIDGED": 11616, "BRIDGED+MULTI_READOUT": 6942, "BRIDGED+MULTI_READOUT+NECESSITY": 660, "BRIDGED+NECESSITY": 6883, "NECESSITY": 8592} |
| uniprot:P08908 | HTR1A | PROTEIN | basal ganglia | 34160 | {"BRIDGED": 8991, "BRIDGED+MULTI_READOUT": 9576, "BRIDGED+MULTI_READOUT+NECESSITY": 606, "BRIDGED+NECESSITY": 5645, "HEADLINE": 966, "NECESSITY": 8376} |
| uniprot:Q9Y5S8 | NOX1 | PROTEIN | ANY_BRAIN | 32404 | {"BRIDGED+NECESSITY": 1238, "NECESSITY": 31166} |
| uniprot:P11488 | GNAT1 | PROTEIN | basal ganglia | 30242 | {"BRIDGED": 10080, "BRIDGED+MULTI_READOUT": 6500, "BRIDGED+MULTI_READOUT+NECESSITY": 660, "BRIDGED+NECESSITY": 5852, "NECESSITY": 7150} |
| uniprot:P19087 | GNAT2 | PROTEIN | basal ganglia | 30242 | {"BRIDGED": 10080, "BRIDGED+MULTI_READOUT": 6500, "BRIDGED+MULTI_READOUT+NECESSITY": 660, "BRIDGED+NECESSITY": 5852, "NECESSITY": 7150} |
| uniprot:O15244 | SLC22A2 | PROTEIN | basal ganglia | 19481 | {"BRIDGED": 6499, "BRIDGED+MULTI_READOUT": 66, "BRIDGED+MULTI_READOUT+NECESSITY": 1387, "BRIDGED+NECESSITY": 3412, "HEADLINE": 285, "NECESSITY": 7832} |
| uniprot:P41159 | LEP | PROTEIN | basal ganglia | 19481 | {"BRIDGED": 6499, "BRIDGED+MULTI_READOUT": 66, "BRIDGED+MULTI_READOUT+NECESSITY": 1387, "BRIDGED+NECESSITY": 3412, "HEADLINE": 285, "NECESSITY": 7832} |
| uniprot:P01308 | INS | PROTEIN | basal ganglia | 14702 | {"BRIDGED": 5369, "BRIDGED+MULTI_READOUT": 3058, "BRIDGED+MULTI_READOUT+NECESSITY": 11, "BRIDGED+NECESSITY": 3305, "HEADLINE": 428, "NECESSITY": 2531} |
| uniprot:A8MTJ3 | GNAT3 | PROTEIN | ANY_BRAIN | 12328 | {"BRIDGED": 1890, "BRIDGED+MULTI_READOUT+NECESSITY": 778, "BRIDGED+NECESSITY": 56, "HEADLINE": 5754, "MULTI_READOUT+NECESSITY": 2166, "NECESSITY": 1684} |
| uniprot:P11488 | GNAT1 | PROTEIN | ANY_BRAIN | 10245 | {"BRIDGED": 1494, "BRIDGED+MULTI_READOUT+NECESSITY": 731, "BRIDGED+NECESSITY": 44, "HEADLINE": 4602, "MULTI_READOUT+NECESSITY": 2018, "NECESSITY": 1356} |
| uniprot:P19087 | GNAT2 | PROTEIN | ANY_BRAIN | 10245 | {"BRIDGED": 1494, "BRIDGED+MULTI_READOUT+NECESSITY": 731, "BRIDGED+NECESSITY": 44, "HEADLINE": 4602, "MULTI_READOUT+NECESSITY": 2018, "NECESSITY": 1356} |
| uniprot:O15244 | SLC22A2 | PROTEIN | ANY_BRAIN | 9986 | {"BRIDGED": 1895, "BRIDGED+MULTI_READOUT+NECESSITY": 325, "HEADLINE": 5999, "MULTI_READOUT": 570, "MULTI_READOUT+NECESSITY": 912, "NECESSITY": 285} |
| uniprot:P41159 | LEP | PROTEIN | ANY_BRAIN | 9986 | {"BRIDGED": 1895, "BRIDGED+MULTI_READOUT+NECESSITY": 325, "HEADLINE": 5999, "MULTI_READOUT": 570, "MULTI_READOUT+NECESSITY": 912, "NECESSITY": 285} |
| uniprot:P01308 | INS | PROTEIN | ANY_BRAIN | 7688 | {"BRIDGED": 521, "BRIDGED+MULTI_READOUT+NECESSITY": 596, "BRIDGED+NECESSITY": 18, "HEADLINE": 1695, "MULTI_READOUT": 858, "MULTI_READOUT+NECESSITY": 3061, "NECESSITY": 939} |
| uniprot:Q5T6X5 | GPRC6A | PROTEIN | basal ganglia | 6796 | {"BRIDGED": 2190, "BRIDGED+MULTI_READOUT": 1704, "BRIDGED+MULTI_READOUT+NECESSITY": 220, "BRIDGED+NECESSITY": 1272, "NECESSITY": 1410} |
| uniprot:Q96PN6 | ADCY10 | PROTEIN | basal ganglia | 6796 | {"BRIDGED": 2190, "BRIDGED+MULTI_READOUT": 1704, "BRIDGED+MULTI_READOUT+NECESSITY": 220, "BRIDGED+NECESSITY": 1272, "NECESSITY": 1410} |
| uniprot:P01189 | POMC | PROTEIN | basal ganglia | 5822 | {"BRIDGED": 1878, "BRIDGED+MULTI_READOUT": 2064, "BRIDGED+MULTI_READOUT+NECESSITY": 24, "BRIDGED+NECESSITY": 1194, "HEADLINE": 8, "NECESSITY": 654} |
| uniprot:P01375 | TNF | PROTEIN | basal ganglia | 4978 | {"BRIDGED": 1613, "BRIDGED+MULTI_READOUT": 2336, "BRIDGED+NECESSITY": 1029} |
| uniprot:P05019 | IGF1 | PROTEIN | basal ganglia | 4351 | {"BRIDGED": 1492, "BRIDGED+MULTI_READOUT": 2000, "BRIDGED+NECESSITY": 859} |
| uniprot:P48736 | PIK3CG | PROTEIN | basal ganglia | 4265 | {"BRIDGED": 1462, "BRIDGED+MULTI_READOUT": 1960, "BRIDGED+NECESSITY": 843} |
| uniprot:P01236 | PRL | PROTEIN | cerebral cortex | 1816 | {"BRIDGED+MULTI_READOUT+NECESSITY": 1816} |

## Populations and regions on SIGNED paths: P5R and this run

Per construct and lane: how many populations and regions P5R's VIA table had and this run's has, and those P5R had that the rule removed (or this run adds).

| construct | lane | populations P5R / now | populations lost | regions P5R / now | regions lost | new |
|---|---|---|---|---|---|---|
| construct:anxiety-like-arousal | BRIDGED | 1 / 1 | none | 0 / 0 | none | none |
| construct:aversive-internal-state | HEADLINE | 2 / 2 | none | 0 / 0 | none | none |
| construct:aversive-internal-state | BRIDGED | 4 / 4 | none | 11 / 11 | UBERON:0000451 | UBERON:0000955 |
| construct:drug-induced-parkinsonism | BRIDGED | 2 / 2 | none | 6 / 8 | none | UBERON:0000955, UBERON:0001882 |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | 2 / 2 | none | 13 / 11 | UBERON:0012170, UBERON:4450000, UBERON:8440032 | UBERON:0000955 |
| construct:failed-motor-suppression | BRIDGED+NECESSITY | 1 / 1 | none | 0 / 0 | none | none |
| construct:locomotor-hyperactivity | HEADLINE | 3 / 3 | none | 0 / 0 | none | none |
| construct:locomotor-hyperactivity | BRIDGED | 4 / 4 | none | 13 / 14 | none | UBERON:0000955 |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | 2 / 2 | none | 13 / 11 | UBERON:0012170, UBERON:4450000, UBERON:8440032 | UBERON:0000955 |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | 4 / 4 | none | 12 / 12 | UBERON:0000451 | UBERON:0000955 |
| construct:locomotor-hyperactivity | NECESSITY | 3 / 3 | none | 0 / 0 | none | none |
| construct:orofacial-dyskinesia | BRIDGED+MULTI_READOUT | 1 / 1 | none | 0 / 0 | none | none |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | 2 / 2 | none | 12 / 12 | UBERON:4450000 | UBERON:0000955 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT+NECESSITY | 0 / 0 | none | 11 / 12 | none | UBERON:0000955 |
| construct:repetitive-motor-output | BRIDGED+NECESSITY | 2 / 2 | none | 11 / 11 | UBERON:0000451 | UBERON:0000955 |

## The synthesis chains and the F5 chain

PILOT-SYNTHESIS-2026-10-08.md §4's three chains (by their stmt_ids) and the brief's F5 chain (by its node sequence): P5R's listed and exemplar records carrying each, checked by the rule, and this run's records carrying each.

| chain | P5R records | kept by the rule | excluded | fails on (node|tissue: paths) | records now | now by question|state|construct|lane |
|---|---|---|---|---|---|---|
| F5_aripiprazole_5HT2A_prolactin_D2_dMSN | 4 | 0 | 4 | uniprot:P01236|basal ganglia (4) | 0 | none |
| S4_1_haloperidol_iMSN_aversive_state | 1 | 1 | 0 | none | 1 | Q1|ACUTE|construct:aversive-internal-state|BRIDGED (1) |
| S4_2_haloperidol_indirect_pathway_parkinsonism | 1 | 1 | 0 | none | 1 | Q1|ACUTE|construct:drug-induced-parkinsonism|BRIDGED (1) |
| S4_3_lasting_D2_rise_after_withdrawal | 819 | 720 | 99 | uniprot:A8MTJ3|ANY_BRAIN (7), uniprot:O15244|ANY_BRAIN (26), uniprot:P01236|ANY_BRAIN (42), uniprot:P01236|basal ganglia (2), uniprot:P11488|ANY_BRAIN (6), uniprot:P19087|ANY_BRAIN (6), uniprot:P41159|ANY_BRAIN (10) | 819 | Q2|LATE_WITHDRAWAL|construct:aversive-internal-state|BRIDGED (8), Q2|LATE_WITHDRAWAL|construct:aversive-internal-state|BRIDGED+NECESSITY (40), Q2|LATE_WITHDRAWAL|construct:failed-motor-suppression|BRIDGED+MULTI_READOUT (48), Q2|LATE_WITHDRAWAL|construct:locomotor-hyperactivity|BRIDGED (335), Q2|LATE_WITHDRAWAL|construct:locomotor-hyperactivity|BRIDGED+MULTI_READOUT (48), Q2|LATE_WITHDRAWAL|construct:locomotor-hyperactivity|BRIDGED+NECESSITY (8), Q2|LATE_WITHDRAWAL|construct:repetitive-motor-output|BRIDGED+MULTI_READOUT (69), Q2|LATE_WITHDRAWAL|construct:repetitive-motor-output|BRIDGED+MULTI_READOUT+NECESSITY (255), Q2|LATE_WITHDRAWAL|construct:repetitive-motor-output|BRIDGED+NECESSITY (8) |

## Storage

| output | where | tracked | bytes | rows | sha256 matches |
|---|---|---|---|---|---|
| context.jsonl | runs/P5Q/context.jsonl | True | 1184314 | 1410 | True |
| gap-register.jsonl | runs/P5Q/gap-register.jsonl | True | 272615 | 1220 | True |
| paths.jsonl | work/p5q/paths.jsonl | False | 130821222 | 21769 | True |
| strata-q1-acute.jsonl | runs/P5Q/strata-q1-acute.jsonl | True | 10593912 | 641 | True |
| strata-q2-adapted.jsonl | runs/P5Q/strata-q2-adapted.jsonl | True | 5511324 | 415 | True |
| strata-q2-early-withdrawal.jsonl | runs/P5Q/strata-q2-early-withdrawal.jsonl | True | 351635 | 66 | True |
| strata-q2-late-withdrawal.jsonl | runs/P5Q/strata-q2-late-withdrawal.jsonl | True | 722147 | 114 | True |
| strata-q3-acute.jsonl | runs/P5Q/strata-q3-acute.jsonl | True | 1448659 | 98 | True |
| summary.json | runs/P5Q/summary.json | True | 143782 | None | True |
| via.jsonl | runs/P5Q/via.jsonl | True | 963635 | 2169 | True |

<!-- END GENERATED -->
