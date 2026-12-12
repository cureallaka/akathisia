# Mechanism Map pilot — synthesis (2026-10-08, EXPLORATORY)

Written by the orchestration session (Claude Opus 5.5) from the pilot's own registered outputs: the stores, the
gate files and the engine runs P5X to P5R. Every claim below points to a run file. Nothing here is evidence of a
mechanism in people, nothing is ranked, and nothing is a V-B, V-C or V-D result. The sealed comparator has not been
opened.

## 1. What the pilot was

- **Literature only.** A drug-to-akathisia-construct map, read from the published literature, on one slice: drugs that
  block or partly activate the D2 receptor, the striatal neurons they act on, those neurons' circuits, and A2A
  signalling, across acute use, chronic use and withdrawal.
- **Sources:**
  - curated sources (ChEMBL mechanisms, UniProt reactions), traversed directly;
  - curated and machine-read sources (SIGNOR, INDRA), each statement judged before use;
  - model reading of PubMed titles and abstracts (R3), each statement cleared by two judges from two model families,
    or by J1 and a substitute seat where J2's content filter abstained.
- **The engine** chains cleared statements by level: drug → target → signalling → cell population → circuit →
  construct. It reports every path with the assumptions ("bridges") it needed.

## 2. What was built

| Item | Count | Where |
|---|---|---|
| Papers read by the R3 extractor (abstracts) | 1,066 (P3a 390, P3c 431, P3e 245) | `runs/P3A`, `P3C`, `P3E` |
| Statements extracted / admitted / cleared (store r3e) | 7,356 / 1,986 / 1,217 | `runs/P3E/REPORT.md` |
| Gated R1-SIGNOR and R2 statements judged on demand, cleared | 591 cleared (P5Y to P5R) | `runs/P5R/REPORT.md` |
| Second-judge abstentions handled by the substitute seat | S agrees with J2 on 156 of 180 audited items (kappa 0.73), never supporting one J2 did not; where they differ, S is the stricter | `runs/P3E/REPORT.md` |
| Spend at seat prices | $101.07 of the $120 pilot | §7 |

## 3. What the map connects, per construct

SIGNED paths, by the assumptions they need (`runs/P5R/REPORT.md`, "Per construct" and "SIGNED paths through both a cell
population and a region"). HEADLINE means no bridge, no finding read as several constructs, and no necessity finding.

| Construct (bridge to akathisia features) | HEADLINE: through which cells | Only with assumptions |
|---|---|---|
| Aversive internal state (subjective restlessness) | neurons in general, dopaminergic neurons | indirect- and direct-pathway MSNs, many striatal regions (marker bridge) |
| Locomotor hyperactivity (objective restless movement) | neurons, dopaminergic neurons, direct-pathway MSNs | MSNs → lateral globus pallidus → subthalamic nucleus (transmitter sign), and necessity findings |
| Drug-induced parkinsonism (separability endpoint) | none | MSNs and indirect-pathway MSNs → lateral globus pallidus → subthalamic nucleus |
| Failed motor suppression, repetitive motor output | none | the same circuit, through findings read as several constructs |
| Anxiety-like arousal, orofacial dyskinesia | none | indirect-pathway MSNs only, bridged |

## 4. Three chains, as the engine found them

1. **Haloperidol → indirect-pathway neurons → aversive internal state.** Haloperidol raises c-Fos in indirect-pathway MSNs
   (`S-6d1cc60d30c8f75c`). Reading c-Fos as activity is a bridge. Those neurons' activity contributes to the aversive
   internal state (`S-0cec4fdf42bd0e94`). This is the classic hypothesis for the subjective side of akathisia, and the map
   reaches it only through the marker bridge.
2. **Haloperidol → striatum → pallidum → subthalamic nucleus → parkinsonism.** The path starts from haloperidol's c-Fos
   rise in the striatum, taken as activity. It then runs through the striatum's inhibition of the lateral globus
   pallidus, the pallidum's inhibition of the subthalamic nucleus, and on to parkinsonism (`S-428322f526913c80`,
   `S-fef782546989d942`, `S-7c58568f6b6fc86d`, `S-39071d8d76f3914a`). This is the textbook indirect pathway, reached
   with two bridges.
3. **Lasting D2 rise after haloperidol withdrawal → motor constructs.** The one cleared lasting adaptation (D2 receptor
   level raised for months after withdrawal in the caudate-putamen, nucleus accumbens, islands of Calleja and
   olfactory tubercle, `S-a42ddcc34408ac70`) reaches failed motor
   suppression and locomotor hyperactivity. It gets there only through the amount bridge and the transmitter-signed
   projection, and some paths also use findings read as several constructs.

**A warning from the HEADLINE lane.** Some unbridged paths chain cleared signalling statements from unrelated tissues.
For example, aripiprazole runs through the 5-HT2A receptor and prolactin to the D2 receptor and on to direct-pathway
MSNs. Each step is cleared, but the chain mixes pituitary and striatal biology. Until a context rule exists (§6), a
HEADLINE path is a candidate to read, not a mechanism.

## 5. Persistence after withdrawal

- In the abstracts read, one cleared adaptation reports a lasting change: the D2 receptor rise after haloperidol
  withdrawal.
- Months-long persistence is otherwise reported only at the behaviour level: nine cleared drug-to-construct statements
  (store r3d).
- No cleared statement reports a signalling- or cell-level change that outlasts the drug. That absence is the pilot's
  clearest discriminating measurement: what in indirect-pathway neurons, or downstream of them, stays changed months
  after a D2 blocker is stopped?
- Only 13 of the 66 papers behind P3c's cleared adaptation and withdrawal statements have free full text in PubMed
  Central, so more abstract reading is unlikely to answer it.

## 6. What the pilot learned, and what it lacks

**Method lessons, each found in this pilot's data:**
- Name and place resolution, not reading, lost most findings. A drug list that missed four of its own query drugs, then
  place lists, "brain" and population-in-region forms, each hid the findings that mattered most.
- Findings about the same place use different variables: drug papers report markers and amounts, circuit papers
  activity. The engine needs explicit, flagged bridges between them.
- The second judge's content filter abstains on 24–39% of items; a gated substitute seat recovers them, and audits so
  far find it stricter than the second judge, never looser.
- Machine-read (R2) statements clear at about a third, even when judged against their own evidence sentence.

**Still missing:**
- a population-to-region step signed by a cleared finding rather than by a transmitter class;
- signed projections from dopaminergic and cortical neurons;
- a route from the substantia nigra pars reticulata to any construct;
- a context rule, so that signalling steps chain only within one tissue or cell type;
- a dopamine-tone variable, so that partial agonists get a sign;
- any lasting change below the receptor level.

## 7. Spend at seat prices

| Phase | $ |
|---|---|
| P0 (registration, seat calibration) | 12.19 |
| P2, P2b, P2c, P2d (stores, routes, gate calibration) | 9.80 |
| P3a (first R3 reading) | 11.31 |
| P3b (names, readouts, substitute seat) | 11.93 |
| P3c (second reading) | 20.90 |
| P3d (places, multi-construct readouts) | 6.46 |
| P3e (third reading) | 10.08 |
| P5x, P5y, P5z, P5v, P5u, P5s, P5r (engine runs and on-demand judging) | 18.40 |
| **Total** | **101.07 of 120** |

## 8. Options for the next phase (the maintainer's decision)

| Option | What it answers | Rough cost |
|---|---|---|
| A. Context rule for signalling steps, then one engine run | whether the HEADLINE chains survive biological context | about $3, within the pilot |
| B. Registered validation run (P5) on this slice, then the comparator unsealed by a separate session | whether the map's paths match the sealed external comparator | about $10–20 |
| C. A second slice: SSRIs (serotonin acting on midbrain dopamine) | whether the method generalises beyond D2 blockers | about $20–30 |
| D. Full-text reading of the open-access withdrawal papers | lasting changes below the receptor level | about $5, but only 13 papers |
| E. Judge the whole reachable gated pool | completeness of curated and machine-read links | about $180; not recommended |
