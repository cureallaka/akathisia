# Mechanism Map P5r: engine v7 (a transmitter sign for a population's projection), the 81 unjudged statements, one exploratory run on store r3e (EXPLORATORY)

## Which populations and regions reach each construct, and in which lanes (prose; every number is in the generated block)

Engine v7 keeps engine v6 and adds one bridge: a projection from a population whose Cell Ontology ancestors include
GABAergic neuron takes sign minus one. The transmitter-signed projections come from medium spiny neurons (as a class,
direct-pathway and indirect-pathway) and from neurons named only as GABAergic; dopaminergic, cortical and unspecified
neurons have neither class, so their projections stay unsigned. The sign is a bridge, so every path it signs is BRIDGED:
no signed HEADLINE path passes through a region, and the HEADLINE lane's populations and regions are those P5s found.
Signed paths through both a population and a region's activity run through medium spiny or indirect-pathway neurons into
the lateral globus pallidus, some going on to the subthalamic nucleus, and nearly all take the transmitter-signed step:
- drug-induced parkinsonism, in the BRIDGED lane only;
- locomotor hyperactivity, in the BRIDGED lane, with multi-readout copies, and with necessity findings; its HEADLINE paths
  still pass through neurons, dopaminergic neurons and direct-pathway neurons only;
- failed motor suppression and repetitive motor output, only with multi-readout copies (the first also through the
  basal ganglia as a whole).
The aversive internal state keeps its HEADLINE paths through neurons and dopaminergic neurons; with bridges it reaches
direct- and indirect-pathway neurons and many regions, but no listed signed path passes through both a population and a
region's activity. Anxiety-like arousal and orofacial dyskinesia are reached through indirect-pathway neurons only,
bridged, with no region. Projections into the substantia nigra pars reticulata are signed too, but no listed signed path
through both layers passes through it. All of P5s's leftover statements were judged; the queue stopped at the cap after
them, with its end unjudged. Signed FULL paths (every level from drug to construct) now exist, all of them bridged.

Caveats. EXPLORATORY: no nulls, no time slice, no gate queries; nothing is V-B, V-C or V-D; nothing is ranked. A transmitter
class gives a projection's usual sign, not a measured one: co-transmitters, the target's own state and local circuitry are
ignored. A bridge is an assumption, not a statement; a necessity finding is read as a contribution. The both-layers table
counts listed paths only, a count past the step bound is not a count, and no count is a frequency. P5s's and P5u's caveats
hold. Nothing here is evidence in people.

<!-- BEGIN GENERATED (engine/v7/report.py) -->
All tables: label EXPLORATORY. No nulls, no time slice, no gate queries; never V-B, V-C or V-D; nothing ranked. A stratum is (question, state, start, construct, class, net sign, lane); a lane is a set of flags (BRIDGED, MULTI_READOUT, NECESSITY, SUFFICIENCY), HEADLINE none. Each stratum lists at most 25 paths, shortest first; its count is exact when enumeration ends within 100,000 steps, else 'more than' that bound.

## Pass 1 and the queue

Candidate strata: 1978; listed candidate paths: 38210. GATED usable 35663, reachable 15358, queued 300; by route {"R1-SIGNOR": 1879, "R2": 13479}; queued by walk hops {"4": 300}. The queue starts with P5S's 81 queued, unjudged statements (81 still GATED, 81 reachable); queued by part {"LEFTOVER_P5S": 81, "REACHABILITY": 219}.

## On-demand judging (box A13)

Queued 300, judged 202, not judged 98 {}; by final state {"CLEARED": 85, "INSUFFICIENT": 2, "REJECTED": 115}; arbiter calls 20; carried from P5Y, P5Z, P5V, P5U, P5S: {"CLEARED": 506, "INSUFFICIENT": 32, "REJECTED": 760}; CLEARED usable in pass 2: 1531. By queue part {"LEFTOVER_P5S": {"CLEARED": 30, "INSUFFICIENT": 1, "REJECTED": 50}, "REACHABILITY": {"CLEARED": 55, "INSUFFICIENT": 1, "REJECTED": 65}}.

## Spend

At seat prices: $2.423569 of the $2.5 cap.

## Strata

Strata 1377; count status {"EXACT": 1285, "MORE_THAN_BOUND": 92}; listings cut short by the bound 0; paths filed under another stratum after merging 0.

| question | state | class | sign | lane | strata | exact | more than bound | paths in exact | listed | listed through population | listed through region activity |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | FULL | SIGNED | BRIDGED | 32 | 32 | 0 | 19024 | 748 | 748 | 748 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 0 | 3132 | 844 | 844 | 844 |
| Q1 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 16 | 16 | 0 | 13992 | 400 | 400 | 400 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED | 20 | 20 | 0 | 16527 | 500 | 500 | 500 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 6132 | 750 | 750 | 750 |
| Q1 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 11745 | 424 | 424 | 424 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED | 62 | 50 | 12 | 80891 | 1222 | 690 | 550 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 62 | 62 | 0 | 49155 | 1131 | 42 | 1125 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 16 | 14 | 2 | 8306 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 38 | 26 | 12 | 15757 | 808 | 419 | 398 |
| Q1 | ACUTE | PARTIAL | SIGNED | HEADLINE | 25 | 25 | 0 | 25253 | 410 | 33 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 1636 | 702 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 19228 | 400 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | SIGNED | NECESSITY | 35 | 35 | 0 | 48052 | 804 | 305 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 33 | 25 | 8 | 146870 | 700 | 297 | 559 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 42 | 40 | 2 | 91538 | 848 | 179 | 848 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 5454 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 32 | 26 | 6 | 61815 | 677 | 228 | 576 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | HEADLINE | 19 | 19 | 0 | 12912 | 204 | 112 | 104 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT | 26 | 26 | 0 | 972 | 246 | 91 | 94 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q1 | ACUTE | PARTIAL | UNSIGNED | NECESSITY | 18 | 18 | 0 | 24381 | 293 | 176 | 91 |
| Q1 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 24 | 24 | 0 | 24 | 24 | 0 | 0 |
| Q1 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 15 | 15 | 0 | 15 | 15 | 0 | 0 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED | 16 | 16 | 0 | 9686 | 400 | 400 | 400 |
| Q2 | ADAPTED | FULL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 0 | 1470 | 480 | 480 | 480 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED | 10 | 10 | 0 | 6691 | 250 | 250 | 250 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 2904 | 558 | 558 | 558 |
| Q2 | ADAPTED | FULL | UNSIGNED | BRIDGED+NECESSITY | 10 | 10 | 0 | 2218 | 250 | 250 | 250 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED | 36 | 36 | 0 | 7858 | 804 | 699 | 17 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 48 | 48 | 0 | 69 | 69 | 67 | 69 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 18 | 14 | 4 | 22517 | 450 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | BRIDGED+NECESSITY | 36 | 36 | 0 | 2125 | 551 | 505 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | HEADLINE | 16 | 16 | 0 | 14741 | 400 | 22 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT | 32 | 32 | 0 | 1636 | 702 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 16 | 4 | 12 | 19228 | 400 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | SIGNED | NECESSITY | 32 | 32 | 0 | 22930 | 800 | 232 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED | 14 | 14 | 0 | 865 | 260 | 260 | 127 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 30 | 30 | 0 | 187 | 178 | 178 | 178 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 5454 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 18 | 18 | 0 | 473 | 186 | 186 | 110 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | HEADLINE | 4 | 4 | 0 | 7521 | 100 | 13 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT | 8 | 8 | 0 | 878 | 152 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | ADAPTED | PARTIAL | UNSIGNED | NECESSITY | 8 | 8 | 0 | 12195 | 200 | 81 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | HEADLINE | 9 | 9 | 0 | 9 | 9 | 0 | 0 |
| Q2 | ADAPTED | SHORTCUT | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 4 | 4 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 8 | 8 | 0 | 10906 | 107 | 30 | 9 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 12 | 12 | 0 | 21 | 21 | 21 | 21 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 0 | 4 | 0 | 100 | 0 | 0 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 8 | 8 | 0 | 382 | 58 | 14 | 0 |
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
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED | 20 | 20 | 0 | 12612 | 258 | 29 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 12 | 12 | 12 | 12 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 10 | 0 | 10 | 0 | 250 | 0 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | SIGNED | BRIDGED+NECESSITY | 20 | 20 | 0 | 16 | 16 | 16 | 0 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED | 1 | 1 | 0 | 52 | 25 | 25 | 25 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 44 | 33 | 33 | 33 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 1 | 1 | 0 | 20 | 20 | 20 | 20 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | SIGNED | HEADLINE | 1 | 1 | 0 | 1 | 1 | 0 | 0 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED | 4 | 4 | 0 | 402 | 100 | 100 | 100 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 93 | 62 | 62 | 62 |
| Q3 | ACUTE | FULL | SIGNED | BRIDGED+NECESSITY | 2 | 2 | 0 | 240 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED | 2 | 2 | 0 | 172 | 50 | 50 | 50 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 3 | 0 | 97 | 37 | 37 | 37 |
| Q3 | ACUTE | FULL | UNSIGNED | BRIDGED+NECESSITY | 2 | 2 | 0 | 145 | 27 | 27 | 27 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED | 9 | 9 | 0 | 4322 | 153 | 90 | 63 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT | 9 | 9 | 0 | 1066 | 153 | 0 | 153 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+MULTI_READOUT+NECESSITY | 4 | 4 | 0 | 151 | 51 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | BRIDGED+NECESSITY | 5 | 5 | 0 | 2564 | 101 | 50 | 51 |
| Q3 | ACUTE | PARTIAL | SIGNED | HEADLINE | 2 | 2 | 0 | 204 | 50 | 12 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT | 4 | 4 | 0 | 130 | 100 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | MULTI_READOUT+NECESSITY | 2 | 2 | 0 | 3076 | 50 | 0 | 0 |
| Q3 | ACUTE | PARTIAL | SIGNED | NECESSITY | 4 | 4 | 0 | 681 | 60 | 25 | 0 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED | 4 | 4 | 0 | 3586 | 52 | 0 | 52 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 6 | 0 | 1630 | 78 | 0 | 78 |
| Q3 | ACUTE | PARTIAL | UNSIGNED | BRIDGED+NECESSITY | 4 | 4 | 0 | 1720 | 54 | 0 | 54 |
| Q3 | ACUTE | SHORTCUT | SIGNED | HEADLINE | 3 | 3 | 0 | 3 | 3 | 0 | 0 |
| Q3 | ACUTE | SHORTCUT | SIGNED | MULTI_READOUT | 2 | 2 | 0 | 2 | 2 | 0 | 0 |

## The VIA table

Rows 2191 (construct, node at L3 or L4, lane, sign at the node, net sign; each with one shortest exemplar); by node type {"POPULATION_ACTIVITY": 531, "REGION_ACTIVITY": 698, "VAR": 962}; exemplar searches 1470; rows found by reachability with no simple exemplar within the step bound (walks that revisit a node, or the bound reached), not listed: {"Q1|ACUTE|chembl:CHEMBL1112|": 38, "Q1|ACUTE|chembl:CHEMBL12713|": 40, "Q1|ACUTE|chembl:CHEMBL178803|": 40, "Q1|ACUTE|chembl:CHEMBL2105760|": 38, "Q1|ACUTE|chembl:CHEMBL42|": 40, "Q1|ACUTE|chembl:CHEMBL54|": 40, "Q1|ACUTE|chembl:CHEMBL71|": 40, "Q1|ACUTE|chembl:CHEMBL8809|": 41, "Q2|ADAPTED|chembl:CHEMBL1112|": 34, "Q2|ADAPTED|chembl:CHEMBL12713|": 42, "Q2|ADAPTED|chembl:CHEMBL178803|": 42, "Q2|ADAPTED|chembl:CHEMBL2028019|": 6, "Q2|ADAPTED|chembl:CHEMBL2105760|": 38, "Q2|ADAPTED|chembl:CHEMBL42|": 42, "Q2|ADAPTED|chembl:CHEMBL54|": 54, "Q2|ADAPTED|chembl:CHEMBL71|": 42, "Q2|ADAPTED|chembl:CHEMBL8809|": 46, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL1112|": 35, "Q2|EARLY_WITHDRAWAL|chembl:CHEMBL54|": 77, "Q2|LATE_WITHDRAWAL|chembl:CHEMBL54|": 66, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001881|level|S-a42ddcc34408ac70:p3": 35, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001882|level|S-a42ddcc34408ac70:p2": 51, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0001883|level|S-a42ddcc34408ac70:p4": 35, "Q2|LATE_WITHDRAWAL|var:uniprot:P14416|UBERON:0005383|level|S-a42ddcc34408ac70:p1": 35, "Q3|ACUTE|chembl:CHEMBL331372|": 1, "Q3|ACUTE|uniprot:P29274|": 24}.

| question | state | lane | level | rows |
|---|---|---|---|---|
| Q1 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 38 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L3 | 83 |
| Q1 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 379 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L3 | 66 |
| Q1 | ACUTE | BRIDGED+NECESSITY | L4 | 99 |
| Q1 | ACUTE | BRIDGED | L3 | 185 |
| Q1 | ACUTE | BRIDGED | L4 | 331 |
| Q1 | ACUTE | HEADLINE | L3 | 29 |
| Q1 | ACUTE | NECESSITY | L3 | 26 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 50 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT | L3 | 54 |
| Q2 | ADAPTED | BRIDGED+MULTI_READOUT | L4 | 189 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L3 | 23 |
| Q2 | ADAPTED | BRIDGED+NECESSITY | L4 | 33 |
| Q2 | ADAPTED | BRIDGED | L3 | 58 |
| Q2 | ADAPTED | BRIDGED | L4 | 70 |
| Q2 | ADAPTED | HEADLINE | L3 | 15 |
| Q2 | ADAPTED | NECESSITY | L3 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 16 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT | L3 | 6 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+MULTI_READOUT | L4 | 37 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L3 | 4 |
| Q2 | EARLY_WITHDRAWAL | BRIDGED+NECESSITY | L4 | 15 |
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
| Q3 | ACUTE | BRIDGED+MULTI_READOUT+NECESSITY | L4 | 5 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT | L3 | 6 |
| Q3 | ACUTE | BRIDGED+MULTI_READOUT | L4 | 51 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L3 | 6 |
| Q3 | ACUTE | BRIDGED+NECESSITY | L4 | 16 |
| Q3 | ACUTE | BRIDGED | L3 | 18 |
| Q3 | ACUTE | BRIDGED | L4 | 48 |
| Q3 | ACUTE | HEADLINE | L3 | 2 |
| Q3 | ACUTE | NECESSITY | L3 | 2 |

### Per construct: populations and regions on SIGNED paths (HEADLINE lane first; signs: at the node / net)

| construct | lane | populations (signs) | regions (signs) | starting drugs |
|---|---|---|---|---|
| construct:anxiety-like-arousal | BRIDGED | CL:4023029 (+1/+1) | none | 2 |
| construct:aversive-internal-state | HEADLINE | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1) | none | 5 |
| construct:aversive-internal-state | BRIDGED | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |
| construct:drug-induced-parkinsonism | BRIDGED | CL:1001474 (+1/+1, +1/-1, -1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/+1, +1/-1, -1/+1, -1/-1); UBERON:0002476 (+1/+1, +1/-1, -1/+1, -1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 13 |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/+1, +1/-1) | UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0010011 (-1/+1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:failed-motor-suppression | BRIDGED+NECESSITY | CL:4023029 (+1/-1) | none | 2 |
| construct:locomotor-hyperactivity | HEADLINE | CL:0000540 (+1/+1); CL:0000700 (+1/+1, -1/-1); CL:4023026 (+1/+1, -1/-1) | none | 12 |
| construct:locomotor-hyperactivity | BRIDGED | CL:0000700 (-1/-1); CL:1001474 (+1/-1, -1/+1); CL:4023026 (+1/+1, +1/-1, -1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0000451 (+1/+1, +1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, +1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/+1, +1/-1) | UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0001906 (+1/-1, -1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0010011 (-1/+1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | CL:0000540 (-1/-1); CL:0000700 (-1/-1); CL:1001474 (+1/-1, -1/+1); CL:4023029 (+1/-1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/-1, -1/+1); UBERON:0002476 (+1/+1, -1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:locomotor-hyperactivity | NECESSITY | CL:0000540 (+1/+1, -1/-1); CL:0000700 (+1/+1, -1/-1); CL:1001474 (+1/-1, -1/+1) | none | 12 |
| construct:orofacial-dyskinesia | BRIDGED+MULTI_READOUT | CL:4023029 (+1/-1) | none | 2 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | CL:1001474 (+1/+1, -1/-1); CL:4023029 (+1/+1, +1/-1) | UBERON:0001873 (+1/-1); UBERON:0001881 (+1/-1); UBERON:0001882 (+1/-1); UBERON:0001883 (+1/-1); UBERON:0001906 (+1/+1, -1/-1); UBERON:0002435 (+1/+1, -1/-1); UBERON:0002476 (+1/-1, -1/+1); UBERON:0005382 (+1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 18 |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT+NECESSITY | none | UBERON:0000451 (+1/+1, -1/-1); UBERON:0001873 (+1/+1, +1/-1); UBERON:0001881 (+1/+1, +1/-1); UBERON:0001882 (+1/+1, -1/+1, -1/-1); UBERON:0001883 (+1/+1, +1/-1); UBERON:0002435 (+1/+1, +1/-1); UBERON:0005382 (+1/+1, +1/-1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |
| construct:repetitive-motor-output | BRIDGED+NECESSITY | CL:4023026 (+1/+1, -1/-1); CL:4023029 (+1/-1) | UBERON:0000451 (+1/+1); UBERON:0001873 (+1/+1); UBERON:0001881 (+1/+1); UBERON:0001882 (+1/+1); UBERON:0001883 (+1/+1); UBERON:0002435 (+1/+1, +1/-1); UBERON:0005382 (+1/+1); UBERON:0005383 (+1/+1, +1/-1); UBERON:0012170 (-1/+1, -1/-1); UBERON:4450000 (-1/+1, -1/-1); UBERON:8440032 (-1/+1, -1/-1) | 15 |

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
| Q1 | ACUTE | FULL | L4>L6 | 3666 |
| Q1 | ACUTE | PARTIAL | L0>L3 | 723 |
| Q1 | ACUTE | PARTIAL | L0>L4 | 373 |
| Q1 | ACUTE | PARTIAL | L1>L3 | 207 |
| Q1 | ACUTE | PARTIAL | L1>L6 | 30 |
| Q1 | ACUTE | PARTIAL | L2>L4 | 3878 |
| Q1 | ACUTE | PARTIAL | L2>L6 | 2932 |
| Q1 | ACUTE | PARTIAL | L3>L6 | 1755 |
| Q1 | ACUTE | PARTIAL | L4>L6 | 4509 |
| Q1 | ACUTE | SHORTCUT | L0>L6 | 39 |
| Q2 | ADAPTED | FULL | L4>L6 | 1938 |
| Q2 | ADAPTED | PARTIAL | L0>L4 | 930 |
| Q2 | ADAPTED | PARTIAL | L1>L3 | 362 |
| Q2 | ADAPTED | PARTIAL | L1>L6 | 30 |
| Q2 | ADAPTED | PARTIAL | L2>L4 | 408 |
| Q2 | ADAPTED | PARTIAL | L2>L6 | 3187 |
| Q2 | ADAPTED | PARTIAL | L3>L6 | 1752 |
| Q2 | ADAPTED | PARTIAL | L4>L6 | 507 |
| Q2 | ADAPTED | SHORTCUT | L0>L6 | 13 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L3 | 66 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L0>L4 | 390 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L4 | 2 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L2>L6 | 225 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L3>L6 | 39 |
| Q2 | EARLY_WITHDRAWAL | PARTIAL | L4>L6 | 192 |
| Q2 | EARLY_WITHDRAWAL | SHORTCUT | L0>L6 | 14 |
| Q2 | LATE_WITHDRAWAL | FULL | L4>L6 | 200 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L0>L4 | 204 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L4 | 5 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L2>L6 | 484 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L3>L6 | 40 |
| Q2 | LATE_WITHDRAWAL | PARTIAL | L4>L6 | 95 |
| Q2 | LATE_WITHDRAWAL | SHORTCUT | L0>L6 | 1 |
| Q3 | ACUTE | FULL | L4>L6 | 326 |
| Q3 | ACUTE | PARTIAL | L0>L4 | 17 |
| Q3 | ACUTE | PARTIAL | L2>L4 | 501 |
| Q3 | ACUTE | PARTIAL | L2>L6 | 274 |
| Q3 | ACUTE | PARTIAL | L3>L6 | 188 |
| Q3 | ACUTE | PARTIAL | L4>L6 | 457 |
| Q3 | ACUTE | SHORTCUT | L0>L6 | 5 |

## Traced statements

F4 (one statement of each group: S-6d1cc60d30c8f75c, S-a97108140e82cb30; S-47568158940fe732, S-2671a4565a6c5803:c2): in 1 stratum listings and 2 VIA rows.

| question | state | start | construct | class | sign | lane | rank | hops | count |
|---|---|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | PARTIAL | +1 | BRIDGED | 1 | 2 | 1627 |

| question | state | start | construct | node | lane | sign at node | net sign |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:CL:4023029|CL:4023029|activity | BRIDGED | +1 | +1 |
| Q1 | ACUTE | chembl:CHEMBL54 | construct:aversive-internal-state | var:uniprot:P01100|CL:4023029|expression | BRIDGED | +1 | +1 |

## Transmitter classes

OLS4 hierarchicalAncestors, cl release 2026-06-08; every CL id that is the subject of a PROJECTS_TO statement in the store. A class gives a projection's usual sign (GABAergic -1, glutamatergic +1); BOTH and NEITHER leave it UNKNOWN.

| CL id | label | class | sign | PROJECTS_TO statements | usable edges (pass 1) |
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

Pass 1: transmitter-signed statements 11; counted paths with the step in SIGNED strata (paths the step turns from UNSIGNED to SIGNED; exact strata only) 229272.

| question | state | sign | lane | strata | paths (exact strata) | strata past bound | listed |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | SIGNED | BRIDGED | 53 | 58867 | 38 | 827 |
| Q1 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 74 | 63965 | 11 | 1233 |
| Q1 | ACUTE | SIGNED | BRIDGED+NECESSITY | 23 | 1 | 22 | 409 |
| Q1 | ACUTE | UNSIGNED | BRIDGED | 46 | 90576 | 33 | 576 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 69 | 63611 | 20 | 845 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 41 | 65652 | 19 | 564 |
| Q2 | ADAPTED | SIGNED | BRIDGED | 23 | 0 | 23 | 413 |
| Q2 | ADAPTED | SIGNED | BRIDGED+MULTI_READOUT | 85 | 45687 | 0 | 1075 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED | 21 | 42984 | 8 | 329 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+MULTI_READOUT | 63 | 81641 | 0 | 948 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+NECESSITY | 21 | 64814 | 0 | 383 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED | 2 | 0 | 2 | 8 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 9 | 47 | 0 | 47 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED | 3 | 154 | 0 | 22 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 7 | 113 | 0 | 44 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 3 | 77 | 0 | 35 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED | 9 | 0 | 9 | 204 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 28 | 540 | 0 | 244 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED | 5 | 1128 | 0 | 42 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 15 | 684 | 0 | 168 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 5 | 556 | 0 | 70 |
| Q3 | ACUTE | SIGNED | BRIDGED | 6 | 37167 | 2 | 150 |
| Q3 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 12 | 22998 | 0 | 224 |
| Q3 | ACUTE | SIGNED | BRIDGED+NECESSITY | 4 | 0 | 4 | 52 |
| Q3 | ACUTE | UNSIGNED | BRIDGED | 5 | 659 | 2 | 74 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 1986 | 1 | 121 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 5 | 640 | 1 | 75 |

Pass 2: transmitter-signed statements 11 {"GABAERGIC": 11}; listed or exemplar paths with the step 7223.

| question | state | sign | lane | strata | paths (exact strata) | strata past bound | listed |
|---|---|---|---|---|---|---|---|
| Q1 | ACUTE | SIGNED | BRIDGED | 54 | 19077 | 12 | 774 |
| Q1 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 72 | 3213 | 0 | 871 |
| Q1 | ACUTE | SIGNED | BRIDGED+NECESSITY | 23 | 13993 | 6 | 409 |
| Q1 | ACUTE | UNSIGNED | BRIDGED | 46 | 16700 | 8 | 583 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 69 | 6305 | 2 | 845 |
| Q1 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 45 | 11947 | 5 | 512 |
| Q2 | ADAPTED | SIGNED | BRIDGED | 27 | 10044 | 0 | 417 |
| Q2 | ADAPTED | SIGNED | BRIDGED+MULTI_READOUT | 81 | 1537 | 0 | 547 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED | 20 | 6870 | 0 | 377 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+MULTI_READOUT | 60 | 3091 | 0 | 736 |
| Q2 | ADAPTED | UNSIGNED | BRIDGED+NECESSITY | 20 | 2348 | 0 | 360 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED | 2 | 14 | 0 | 9 |
| Q2 | EARLY_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 6 | 21 | 0 | 21 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED | 2 | 100 | 0 | 35 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 6 | 87 | 0 | 47 |
| Q2 | EARLY_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 2 | 39 | 0 | 29 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED | 5 | 16 | 0 | 13 |
| Q2 | LATE_WITHDRAWAL | SIGNED | BRIDGED+MULTI_READOUT | 15 | 24 | 0 | 24 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED | 5 | 104 | 0 | 77 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+MULTI_READOUT | 15 | 152 | 0 | 141 |
| Q2 | LATE_WITHDRAWAL | UNSIGNED | BRIDGED+NECESSITY | 5 | 40 | 0 | 40 |
| Q3 | ACUTE | SIGNED | BRIDGED | 4 | 402 | 0 | 100 |
| Q3 | ACUTE | SIGNED | BRIDGED+MULTI_READOUT | 6 | 93 | 0 | 62 |
| Q3 | ACUTE | SIGNED | BRIDGED+NECESSITY | 2 | 240 | 0 | 50 |
| Q3 | ACUTE | UNSIGNED | BRIDGED | 2 | 172 | 0 | 50 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+MULTI_READOUT | 3 | 97 | 0 | 37 |
| Q3 | ACUTE | UNSIGNED | BRIDGED+NECESSITY | 2 | 145 | 0 | 27 |

| population | class | to (region activity) | steps on listed or exemplar paths |
|---|---|---|---|
| CL:1001474 | GABAERGIC | var:UBERON:0001966|UBERON:0001966|activity | 717 |
| CL:1001474 | GABAERGIC | var:UBERON:0002476|UBERON:0002476|activity | 6125 |
| CL:4023026 | GABAERGIC | var:UBERON:0001966|UBERON:0001966|activity | 337 |
| CL:4023029 | GABAERGIC | var:UBERON:0002476|UBERON:0002476|activity | 44 |

## SIGNED paths through both a cell population and a region

Listed SIGNED paths (at most 25 per stratum) whose nodes include a population variable and a region's activity, by construct and lane (HEADLINE first).

| construct | lane | strata | listed paths | with TRANSMITTER_SIGN | populations | regions | starting drugs | question|state |
|---|---|---|---|---|---|---|---|---|
| construct:drug-induced-parkinsonism | BRIDGED | 32 | 471 | 468 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 10 | Q1|ACUTE, Q3|ACUTE |
| construct:failed-motor-suppression | BRIDGED+MULTI_READOUT | 61 | 381 | 378 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476, UBERON:0010011 | 15 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED | 59 | 848 | 845 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 15 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED+MULTI_READOUT | 61 | 381 | 378 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476, UBERON:0010011 | 15 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |
| construct:locomotor-hyperactivity | BRIDGED+NECESSITY | 25 | 459 | 459 | CL:1001474, CL:4023029 | UBERON:0002476 | 10 | Q1|ACUTE, Q3|ACUTE |
| construct:repetitive-motor-output | BRIDGED+MULTI_READOUT | 61 | 772 | 769 | CL:1001474, CL:4023029 | UBERON:0001906, UBERON:0002476 | 15 | Q1|ACUTE, Q2|ADAPTED, Q2|EARLY_WITHDRAWAL, Q2|LATE_WITHDRAWAL, Q3|ACUTE |

## Storage

| output | where | tracked | bytes | rows | sha256 matches |
|---|---|---|---|---|---|
| gap-register.jsonl | runs/P5R/gap-register.jsonl | True | 272379 | 1220 | True |
| paths.jsonl | work/p5r/paths.jsonl | False | 134791260 | 22898 | True |
| strata-q1-acute.jsonl | runs/P5R/strata-q1-acute.jsonl | True | 10605295 | 669 | True |
| strata-q2-adapted.jsonl | runs/P5R/strata-q2-adapted.jsonl | True | 6059032 | 451 | True |
| strata-q2-early-withdrawal.jsonl | runs/P5R/strata-q2-early-withdrawal.jsonl | True | 381178 | 66 | True |
| strata-q2-late-withdrawal.jsonl | runs/P5R/strata-q2-late-withdrawal.jsonl | True | 703659 | 114 | True |
| strata-q3-acute.jsonl | runs/P5R/strata-q3-acute.jsonl | True | 1155698 | 77 | True |
| summary.json | runs/P5R/summary.json | True | 113571 | None | True |
| via.jsonl | runs/P5R/via.jsonl | True | 974732 | 2191 | True |

<!-- END GENERATED -->
