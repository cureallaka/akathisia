# Mechanism Map P5s: engine v6 (shortest paths per stratum, the VIA table, a necessity lane), one exploratory run on store r3e (EXPLORATORY)

## What the map connects, and through which populations and regions (prose; every number is in the generated block)

Engine v6 keeps engine v5's path rules and changes how paths are filed: each stratum lists its shortest paths and is
counted when enumeration ends within the step bound, the VIA table names the populations and regions on signed paths by
reachability, and necessity and sufficiency findings have lanes of their own. No start is capped any more, so
haloperidol's c-Fos rise in indirect-pathway neurons now appears: it is the shortest path of its stratum into the aversive
internal state, in the BRIDGED lane, because c-Fos is read as those neurons' activity through the marker bridge.
In the HEADLINE lane (no bridge, no multi-readout copy, no necessity finding) signed paths pass through cell populations
only: neurons and dopaminergic neurons into the aversive internal state, and those two with direct-pathway medium spiny
neurons into locomotor hyperactivity. Medium spiny neurons as a class reach locomotor hyperactivity only through
necessity findings. Indirect-pathway neurons lie on signed paths only with a bridge (the marker bridge in every shortest
exemplar): into the aversive internal state, anxiety-like arousal, drug-induced parkinsonism and locomotor hyperactivity,
and, with multi-readout copies or necessity findings too, into failed motor suppression, orofacial dyskinesia and
repetitive motor output.
No circuit-level node lies on a signed HEADLINE path: every signed path through a region rests on a bridge, mostly the
marker bridge, else the amount bridge from a receptor's density in a region, often with a necessity finding too. Paths
through both cells and circuits without a bridge exist, all unsigned: their population-to-region step is a projection,
which carries no sign. No signed path is FULL. Late withdrawal reaches constructs only through bridges, one shortcut
excepted. Judging stopped at the box's cap with the end of the queue unjudged.

Caveats. EXPLORATORY: no nulls, no time slice and no gate queries; nothing here is V-B, V-C or V-D, and nothing is ranked.
A bridge is an assumption, not a statement; a necessity finding is read as a contribution. The regions column lists the
places of circuit-level nodes, a receptor's amount measured in a region among them, not only regions' activity. A count
past the step bound is not a count, and no count is a frequency. VIA rows reachable only by walks, or past the bound, are
counted, not listed. P5u's caveats on R3's reading and on multi-readout copies hold. Nothing here is evidence in people.

<!-- BEGIN GENERATED (engine/v6/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. A stratum is (question, state, start, construct, class, net sign, lane); a lane is a set of flags (BRIDGED, MULTI_READOUT, NECESSITY, SUFFICIENCY), HEADLINE none. Each stratum lists at most 25 paths, shortest first; its count is exact when enumeration ends within 100,000 steps, else 'more than' that bound.

## Pass 1 and the queue

Candidate strata: 1764; listed candidate paths: 34578. GATED usable 35882, reachable 15577, queued 300; by route {"R1-SIGNOR": 1884, "R2": 13693}; queued by walk hops {"4": 300}.

## On-demand judging (box A12)

Queued 300, judged 219, not judged 81 {}; by final state {"CLEARED": 92, "INSUFFICIENT": 2, "REJECTED": 125}; arbiter calls 16; carried from P5Y, P5Z, P5V, P5U: {"CLEARED": 414, "INSUFFICIENT": 30, "REJECTED": 635}; CLEARED usable in pass 2: 1446.

## Spend

At seat prices: $2.500296 of the $3 cap.

## Strata

Strata 1339; count status {"EXACT": 1273, "MORE_THAN_BOUND": 66}; listings cut short by the bound 0; paths filed under another stratum after merging 0.

| question | state | class | sign | lane | strata | exact | more than bound | paths in exact | listed | listed through population | listed through region activity |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 20 | 20 | 0 | 4159 | 500 | 500 | 500 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 2652 | 714 | 714 | 714 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 687 | 309 | 309 | 309 |
| Q1 | ACUTE | FULL | UNSIGNED | HEADLINE | 20 | 20 | 0 | 16313 | 500 | 500 | 500 |
| Q1 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 30 | 30 | 0 | 2640 | 714 | 714 | 714 |
| Q1 | ACUTE | FULL | UNSIGNED | NECESSITY | 20 | 20 | 0 | 14629 | 500 | 500 | 500 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 62 | 58 | 4 | 127608 | 1219 | 675 | 535 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 62 | 62 | 0 | 33239 | 1080 | 15 | 1074 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 16 | 16 | 0 | 25005 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 38 | 34 | 4 | 71669 | 807 | 410 | 397 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 25 | 25 | 0 | 17147 | 410 | 42 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 990 | 702 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 11430 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | NECESSITY | 35 | 35 | 0 | 27324 | 804 | 274 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 33 | 27 | 6 | 118971 | 696 | 279 | 555 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 42 | 42 | 0 | 85046 | 841 | 157 | 841 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 3892 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 32 | 28 | 4 | 67115 | 663 | 190 | 562 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 29 | 29 | 0 | 9159 | 276 | 186 | 179 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 44 | 44 | 0 | 868 | 310 | 155 | 158 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 28 | 28 | 0 | 14309 | 366 | 249 | 169 |
| Q1 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 24 | 24 | 0 | 24 | 24 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 15 | 15 | 0 | 15 | 15 | 0 | 0 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 10 | 10 | 0 | 1532 | 250 | 250 | 250 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 1761 | 488 | 488 | 488 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+NECESSITY | 10 | 10 | 0 | 153 | 153 | 153 | 153 |
| Q2 | ADAPTED | FULL | UNSIGNED | HEADLINE | 10 | 10 | 0 | 10487 | 250 | 250 | 250 |
| Q2 | ADAPTED | FULL | UNSIGNED | MULTI_READOUT | 30 | 30 | 0 | 1749 | 488 | 488 | 488 |
| Q2 | ADAPTED | FULL | UNSIGNED | NECESSITY | 10 | 10 | 0 | 1633 | 250 | 250 | 250 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 36 | 36 | 0 | 4840 | 720 | 608 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 2 | 2 | 0 | 2 | 2 | 0 | 2 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 18 | 16 | 2 | 29835 | 450 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+NECESSITY | 36 | 36 | 0 | 1343 | 510 | 464 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 16 | 16 | 0 | 9744 | 400 | 40 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 990 | 702 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 11430 | 400 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | NECESSITY | 32 | 32 | 0 | 16263 | 800 | 234 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 14 | 14 | 0 | 967 | 256 | 256 | 122 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 214 | 197 | 197 | 197 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 3892 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 24 | 24 | 0 | 371 | 160 | 160 | 84 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 10 | 10 | 0 | 5184 | 124 | 41 | 32 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 38 | 38 | 0 | 750 | 192 | 40 | 40 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | NECESSITY | 24 | 24 | 0 | 8955 | 230 | 111 | 30 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | HEADLINE | 9 | 9 | 0 | 9 | 9 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 4 | 4 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 8 | 8 | 0 | 7273 | 107 | 21 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 8 | 8 | 0 | 284 | 58 | 14 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 0 | 2 | 2 | 2 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 2 | 2 | 0 | 121 | 40 | 40 | 40 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 122 | 75 | 75 | 75 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 0 | 38 | 30 | 30 | 30 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | HEADLINE | 2 | 2 | 0 | 16 | 16 | 16 | 15 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | MULTI_READOUT | 3 | 3 | 0 | 17 | 17 | 17 | 17 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | UNSIGNED | NECESSITY | 2 | 2 | 0 | 12 | 12 | 12 | 11 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 11 | 11 | 0 | 11 | 11 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | SIGNED | MULTI_READOUT | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED | 4 | 4 | 0 | 60 | 60 | 60 | 60 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 0 | 120 | 120 | 120 | 120 |
| Q2 | LATE_WITHDRAWAL | FULL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 0 | 20 | 20 | 20 | 20 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 20 | 20 | 0 | 8448 | 258 | 24 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 10 | 0 | 10 | 0 | 250 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 16 | 16 | 16 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 1 | 1 | 0 | 60 | 25 | 25 | 25 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 56 | 41 | 41 | 41 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 6 | 6 | 0 | 20 | 20 | 20 | 20 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 2 | 2 | 0 | 139 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 79 | 35 | 35 | 35 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 2 | 2 | 0 | 55 | 26 | 26 | 26 |
| Q3 | ACUTE | FULL | UNSIGNED | HEADLINE | 2 | 2 | 0 | 296 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | MULTI_READOUT | 3 | 3 | 0 | 77 | 35 | 35 | 35 |
| Q3 | ACUTE | FULL | UNSIGNED | NECESSITY | 2 | 2 | 0 | 234 | 50 | 50 | 50 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 9 | 9 | 0 | 3457 | 153 | 91 | 62 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 9 | 9 | 0 | 850 | 153 | 0 | 153 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 129 | 51 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 5 | 5 | 0 | 2043 | 101 | 50 | 51 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 0 | 166 | 50 | 12 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 104 | 90 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 2 | 2 | 0 | 2362 | 50 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | NECESSITY | 4 | 4 | 0 | 395 | 58 | 24 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 4 | 4 | 0 | 2870 | 52 | 0 | 52 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 1290 | 78 | 0 | 78 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 0 | 1382 | 54 | 0 | 54 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 2 | 2 | 0 | 2 | 2 | 0 | 0 |

## The VIA table

Rows 1571 (construct, node at L3 or L4, lane, sign at the node, net sign; each with one shortest exemplar); by node type {"POPULATION_ACTIVITY": 298, "REGION_ACTIVITY": 446, "VAR": 827}; exemplar searches 693; rows found by reachability with no simple exemplar within the step bound (walks that revisit a node, or the bound reached), not listed: {"Q1|ACUTE|chembl:CHEMBL1112|": 30, "Q1|ACUTE|chembl:CHEMBL12713|": 28, "Q1|ACUTE|chembl:CHEMBL178803|": 28, "Q1|ACUTE|chembl:CHEMBL2105760|": 30, "Q1|ACUTE|chembl:CHEMBL42|": 28, "Q1|ACUTE|chembl:CHEMBL54|": 26, "Q1|ACUTE|chembl:CHEMBL71|": 28, "Q1|ACUTE|chembl:CHEMBL8809|": 29, "Q2|ADAPTED|chembl:CHEMBL1112|": 24, "Q2|ADAPTED|chembl:CHEMBL12713|": 28, "Q2|ADAPTED|chembl:CHEMBL178803|": 28, "Q2|ADAPTED|chembl:CHEMBL2105760|": 28, "Q2|ADAPTED|chembl:CHEMBL42|": 28, "Q2|ADAPTED|chembl:CHEMBL54|": 29, "Q2|ADAPTED|chembl:CHEMBL71|": 28, "Q2|ADAPTED|chembl:CHEMBL8809|": 32, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL1112|": 8, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL54|": 34, "Q2|LATE_WITHDRAWAL|chembl:CHEMBL54|": 29, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001881|level|S-a42ddcc34408ac70:p3": 8, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001882|level|S-a42ddcc34408ac70:p2": 22, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001883|level|S-a42ddcc34408ac70:p4": 8, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0005383|level|S-a42ddcc34408ac70:p1": 8, "Q3|ACUTE|chembl:CHEMBL331372|": 1, "Q3|ACUTE|uniprot:P29274|": 15}.

| question | state | lane | level | rows |
|---|---|---|---|---|
| Q1 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 38 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L3 | 20 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 349 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L3 | 47 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L4 | 99 |
| Q1 | ACUTE | BRIDGED | L3 | 132 |
| Q1 | ACUTE | BRIDGED | L4 | 325 |
| Q1 | ACUTE | HEADLINE | L3 | 29 |
| Q1 | ACUTE | NECESSITY | L3 | 26 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 50 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT | L4 | 4 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L3 | 23 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L4 | 33 |
| Q2 | ADAPTED | BRIDGED | L3 | 40 |
| Q2 | ADAPTED | BRIDGED | L4 | 34 |
| Q2 | ADAPTED | HEADLINE | L3 | 15 |
| Q2 | ADAPTED | NECESSITY | L3 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L3 | 4 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L4 | 15 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED | L3 | 6 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED | L4 | 21 |
| Q2 | EARLY_WITHDRAWAL | HEADLINE | L3 | 2 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 21 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+NECESSITY | L3 | 10 |
| Q2 | LATE_WITHDRAWAL | BRIDGED+NECESSITY | L4 | 16 |
| Q2 | LATE_WITHDRAWAL | BRIDGED | L3 | 15 |
| Q2 | LATE_WITHDRAWAL | BRIDGED | L4 | 24 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 5 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 51 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L3 | 5 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L4 | 16 |
| Q3 | ACUTE | BRIDGED | L3 | 12 |
| Q3 | ACUTE | BRIDGED | L4 | 48 |
| Q3 | ACUTE | HEADLINE | L3 | 2 |
| Q3 | ACUTE | NECESSITY | L3 | 2 |

### Per construct: populations and regions on SIGNED paths (HEADLINE lane first; signs: at the node / net)

| construct | lane | populations (signs) | regions (signs) | starting drugs |
|---|---|---|---|---|
| construct:anxiety-like-arousal | BRIDGED | CL:4023029 (+1/+1) | none | 2 |
| construct:aversive-internal-state | HEADLINE | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1) | none | 5 |
| construct:aversive-internal-state | BRIDGED | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |
| construct:drug-induced-parkinsonism | BRIDGED | CL:4023029 (+1/+1) | UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/+1, +1/-1, -1/+1, -1/-1); UBERON:0002476 (+1/+1, +1/-1, -1/+1, -1/-1) | 13 |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | CL:4023029 (+1/+1) | UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0010011 (-1/+1) | 13 |
| construct:failed-motor-suppression | BRIDGED+NECESSITY | CL:4023029 (+1/-1) | none | 2 |
| construct:locomotor-hyperactivity | HEADLINE | CL:0000540 (+1/+1); CL:0000700 (+1/+1, -1/-1); CL:4023026 (+1/+1, -1/-1) | none | 12 |
| construct:locomotor-hyperactivity | BRIDGED | CL:0000700 (-1/-1); CL:4023026 (+1/+1, +1/-1, -1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000451 (+1/+1, +1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, +1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | CL:4023029 (+1/+1) | UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0010011 (-1/+1) | 13 |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:1001474 (+1/-1, -1/+1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | NECESSITY | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1); CL:1001474 (+1/-1, -1/+1) | none | 12 |
| construct:orofacial-dyskinesia | BRIDGED+MULTI_READOUT | CL:4023029 (+1/-1) | none | 2 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | CL:4023029 (+1/-1) | UBERON:0001906 (+1/+1, -1/-1); UBERON:0002435 (+1/+1, -1/-1); UBERON:0002476 (+1/-1, -1/+1) | 13 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT+NECESSITY | none | UBERON:0000451 (+1/+1, -1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, -1/+1, -1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0002435 (+1/+1, +1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |
| construct:repetitive-motor-output | BRIDGED+NECESSITY | CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/-1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1, +1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |

## Late withdrawal

Strata 81; VIA rows 86; missing starts [].

| start | origin (adaptation) | class | sign | lane | strata |
|---|---|---|---|---|---|
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED | 4 |
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| chembl:CHEMBL54 | none | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED | 1 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| chembl:CHEMBL54 | none | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 2 |
| chembl:CHEMBL85 | none | SHORTCUT | SIGNED | HEADLINE | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0001881|level | S-a42ddcc34408ac70:p3 | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0001882|level | S-a42ddcc34408ac70:p2 | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0001883|level | S-a42ddcc34408ac70:p4 | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED | 1 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | FULL | UNSIGNED | BRIDGED+NECESSITY | 1 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED | 4 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 2 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | SIGNED | BRIDGED+NECESSITY | 4 |
| var:uniprot:P14416|UBERON:0005383|level | S-a42ddcc34408ac70:p1 | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 |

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
| Q1 | ACUTE | FULL | L4>L6 | 3237 |
| Q1 | ACUTE | PARTIAL | L0>L3 | 744 |
| Q1 | ACUTE | PARTIAL | L0>L4 | 356 |
| Q1 | ACUTE | PARTIAL | L1>L3 | 259 |
| Q1 | ACUTE | PARTIAL | L1>L6 | 30 |
| Q1 | ACUTE | PARTIAL | L2>L4 | 3928 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 2953 |
| Q1 | ACUTE | PARTIAL | L3>L6 | 1738 |
| Q1 | ACUTE | PARTIAL | L4>L6 | 4614 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 39 |
| Q2 | ADAPTED | FULL | L4>L6 | 1879 |
| Q2 | ADAPTED | PARTIAL | L0>L4 | 934 |
| Q2 | ADAPTED | PARTIAL | L1>L3 | 351 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 30 |
| Q2 | ADAPTED | PARTIAL | L2>L4 | 408 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 3172 |
| Q2 | ADAPTED | PARTIAL | L3>L6 | 1654 |
| Q2 | ADAPTED | PARTIAL | L4>L6 | 507 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 13 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L3 | 70 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L4 | 391 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L4 | 2 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L6 | 234 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3>L6 | 39 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4>L6 | 188 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | FULL | L4>L6 | 200 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L0>L4 | 200 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L4 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L6 | 489 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3>L6 | 40 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4>L6 | 86 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | FULL | L4>L6 | 246 |
| Q3 | ACUTE | PARTIAL | L0>L4 | 17 |
| Q3 | ACUTE | PARTIAL | L2>L4 | 500 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 263 |
| Q3 | ACUTE | PARTIAL | L3>L6 | 188 |
| Q3 | ACUTE | PARTIAL | L4>L6 | 456 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

## Traced statements

F4 (one statement of each group: S-6d1cc60d30c8f75c, S-a97108140e82cb30; S-47568158940fe732, S-2671a4565a6c5803:c2): in 1 stratum listings and 2 VIA rows.

| question | state | start | construct | class | sign | lane | rank | hops | count |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | PARTIAL | +1 | BRIDGED | 1 | 2 | 1147 |

| question | state | start | construct | node | lane | sign at node | net sign |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:CL:4023029|CL:4023029|activity | BRIDGED | +1 | +1 |
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:uniprot:P01100|CL:4023029|expression | BRIDGED | +1 | +1 |

## Storage

| output | where | tracked | bytes | rows | sha256 matches |
|---|---|---|---|---|---|
| gap-register.jsonl | runs/P5S/gap-register.jsonl | True | 273335 | 1220 | True |
| paths.jsonl | work/p5s/paths.jsonl | False | 128111493 | 22315 | True |
| strata-q1-acute.jsonl | runs/P5S/strata-q1-acute.jsonl | True | 10308983 | 681 | True |
| strata-q2-adapted.jsonl | runs/P5S/strata-q2-adapted.jsonl | True | 5841714 | 449 | True |
| strata-q2-early-withdrawal.jsonl | runs/P5S/strata-q2-early-withdrawal.jsonl | True | 369094 | 55 | True |
| strata-q2-late-withdrawal.jsonl | runs/P5S/strata-q2-late-withdrawal.jsonl | True | 664270 | 81 | True |
| strata-q3-acute.jsonl | runs/P5S/strata-q3-acute.jsonl | True | 1031142 | 73 | True |
| summary.json | runs/P5S/summary.json | True | 88836 | None | True |
| via.jsonl | runs/P5S/via.jsonl | True | 693153 | 1571 | True |

<!-- END GENERATED -->
