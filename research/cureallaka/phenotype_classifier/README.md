# Temporal phenotype classifier — v2 (spec §6.2 labels over schema-v0.5 anchors)

Implements spec §6 as far as the structured anchors allow, and no further.
Deterministic rules only (`classify.py`); no learned model (LESSONS §1);
**zero phenomenology inputs — Gate 7 is satisfied by construction** (the
module never reads symptoms, notes, or any free text). The single
discriminating variable is author-stated direction of symptom change on
dechallenge/rechallenge of a *causative-linked* agent (constraint 3;
treatment response is never a feature — the spec's circularity rule).

## v1 → v2: what changed and why it took an unlock

v1 released `UNCLASSIFIABLE` for **every** user, and correctly so: spec §6.2's
label rules each need anchors schema v0.4 did not carry as structured fields —
onset latency to exposure (ACUTE's ≤4-week test), exposure duration before
onset (TARDIVE's "prolonged" test), post-cessation course (WITHDRAWAL's
"time-limited" and CHRONIC's "beyond the window" tests). Pass 3 is mechanical:
a missing anchor means UNCLASSIFIABLE. The anchors existed in the corpus as
prose and had been deliberately left unstructured.

Getting them was a constraint-6 unlock, not a patch: prompt v0.5.4 → v0.6.0,
schema v0.5's three fields on `causative_agents` (`onset_context`,
`onset_latency_class`, `course_after_stopping`), an isolated validation pass,
a gate review against source, and a full re-extraction of both corpora. That
completed 2026-08-27. **All 11,795 users now carry a v0.6.0 profile**, 4,255
of them with anchors (the rest state no causative agent, so anchors do not
apply).

## Released labels (7,798 named users, complete working set)

| label | users | share | spec §6.5 expected | |
|---|---:|---:|---|---|
| UNCLASSIFIABLE | 6,855 | 87.9% | 55–80% | **above** |
| CHRONIC | 682 | 8.7% | — | |
| ACUTE | 190 | 2.4% | 10–25% | **below** |
| WITHDRAWAL | 57 | 0.7% | 3–10% | **below** |
| TARDIVE | 9 | 0.1% | — | |
| TARDIVE+CHRONIC | 5 | 0.1% | — | |
| *CHRONIC + TARDIVE combined* | *696* | *8.9%* | *5–15%* | **inside** |

Read honestly: **one band is hit, two are missed, and the misses are in the
direction the spec itself predicts.** §6.5's "Known distortions" note says
forum populations are enriched for tardive/chronic and depleted of acute —
acute resolves and the patient stops posting. Chronic+tardive landing inside
its band while acute sits well below is that distortion, measured.

The excess abstention has a separate and more mundane cause, visible in the
pattern layer below: the binding constraint is not the new temporal anchors at
all. **75.9% of named users have no causative-linked dechallenge with a stated
direction** — no direction, no label, whatever the anchors say. The anchors
unlocked the labels; they did not unlock the users who never narrated a
dechallenge.

## The pattern layer beneath the labels

Emitted for every user, anchored or not, so an UNCLASSIFIABLE user still says
*why* it is unclassifiable.

| pattern | rule | users (of 7,798 named) |
|---|---|---:|
| NO_ANCHOR | no causative-linked dechallenge with a stated direction | 5,922 (75.9%) |
| REMOVAL_WORSENED_PATTERN | removal→worsened and/or reinstatement→improved | 669 (8.6%) |
| ACUTE_PATTERN | removal→improved and/or reinstatement→worsened | 650 (8.3%) |
| CONFLICTING | causative dechallenge directions disagree | 371 (4.8%) |
| PERSISTENT_PATTERN | full stop, direction unchanged | 186 (2.4%) |

Platform split matches every prior observation: Reddit skews acute-pattern
(427 vs 223), Facebook skews removal-worsened (372 vs 297) — the
withdrawal-heavy community.

## What the labels do to the gate landscape

`pipeline/aggregate/phenotype_strata.py` re-runs Gates 2 and 3 *inside* each
label. Positive share among outcome-stated named users; cells below 25 stated
users suppressed rather than shown small.

| intervention | ACUTE | UNCLASSIFIABLE | CHRONIC |
|---|---:|---:|---:|
| propranolol | **0.63** (st=30) | 0.53 (st=461) | 0.46 (st=136) |
| beta blocker (family) | **0.65** (st=31) | 0.54 (st=486) | 0.47 (st=142) |
| benzodiazepine (family) | **0.91** (st=35) | 0.72 (st=380) | 0.72 (st=116) |
| diphenhydramine | **0.80** (st=25) | 0.67 (st=196) | 0.71 (st=38) |
| mirtazapine | — | 0.51 (st=150) | 0.36 (st=52) |
| anticholinergic (family) | — | 0.55 (st=196) | 0.42 (st=38) |
| vitamin b6 (family) | — | 0.49 (st=95) | 0.50 (st=36) |

**Propranolol — the known first-line acute treatment — recovers its highest
positive share in exactly the ACUTE stratum and its lowest in CHRONIC, and the
beta-blocker family tracks it.** No unstratified cut of this corpus can show
that: pooled, propranolol sits at 0.53 and looks unremarkable. This is the
single clearest sign the phenotype labels carry real signal rather than
extraction noise.

It is also, and this needs saying plainly, **a hypothesis about indication,
not evidence of effect** (constraint 1). Propranolol is *prescribed* for acute
akathisia, so a channel that measures prescribing rather than response
produces the same picture. Distinguishing those needs within-user comparison
machinery this pipeline does not have.

### Gate 3, per stratum

Gate 3 asks whether anticholinergics — which treat drug-induced parkinsonism,
not akathisia — outrank a true first-line agent. If they do, the pipeline is
measuring prescribing.

Numbers below include a family-map fix made 2026-08-27: `anticholinergic_class`
(the reserved key for an unnamed anticholinergic, produced 7 times by the
extractor) was in no family, making this the only drug-class family of the 13
not claiming its own `_class` key. Worth stating plainly that the fix moves
Gate 3 the *unhelpful* way — it adds 3 stated reports to the known-negative arm
and none to propranolol.

| stratum | verdict | propranolol | anticholinergic |
|---|---|---:|---:|
| UNCLASSIFIABLE | **FAIL** | 0.53 (st=461) | 0.55 (st=196) |
| CHRONIC | **PASS** | 0.46 (st=136) | 0.42 (st=38) |
| ACUTE | INSUFFICIENT | 0.63 (st=30) | (st=10) |
| WITHDRAWAL / TARDIVE / TARDIVE+CHRONIC | INSUFFICIENT | — | — |

**Gate 3 passes inside a phenotype stratum for the first time** — CHRONIC,
where the anticholinergic indication does not apply and its positive share
duly drops to 0.42. It still fails in the pooled UNCLASSIFIABLE stratum, which
is where the pooled verdict comes from and where the prescribing-channel
confound is thickest.

The stratum that would settle it is ACUTE, and it is 15 stated reports short:
the anticholinergic family has 10 outcome-stated ACUTE users against the floor
of 25.

### That gap was investigated on 2026-08-27 and does not close

The question was whether those 15 reports are *missing* (a counting problem,
fixable) or *absent* (a corpus limit). Three checks, in the order that could
have saved the later ones:

**1. Counting losses in the cell: none.** A ceiling audit probed raw names —
generic, brand, BAN, and the group's spaced obfuscation forms — for every
anticholinergic mention by an ACUTE-labelled user. Ceiling **14 users / 10
stated, identical to what is already counted.** Cogentin, Artane, Akineton and
even `benztropin oral` were all already normalized correctly. Nothing is being
dropped.

**2. Users blocked from the ACUTE label: 55, every one correctly.** Of 650
ACUTE_PATTERN users only 190 are labelled ACUTE, and 55 of the other 460 do
report an anticholinergic — more than enough to clear the floor three times
over. Every one is blocked by a rule that must not move:

| blocking clause | users | of which report an anticholinergic |
|---|---:|---:|
| `onset_context` never `on_initiation_or_increase` (141 `not_stated`, 127 genuinely another phenotype) | 249 | 23 |
| latency not within 4 weeks (129 `not_stated`, 9 one-to-six-months) | 111 | 19 |
| another clause fired first → CHRONIC | 83 | 11 |
| multiple agents implying different phenotypes | 11 | 1 |
| another clause fired first → WITHDRAWAL | 6 | 1 |

The `not_stated` rows are constraint 8 working exactly as specified, and the
"genuinely another phenotype" rows are the classifier being *right*. Relaxing
either to reach a floor would be assuming the answer to the question the gate
asks.

**3. Anchor recall — the only legitimate lever — is ~11/12.** The v0.6.0 gate
verified anchor *precision*; it never measured *recall*, so a latency stated in
the source but not taken by the extractor would have gone unnoticed and could
legitimately grow the cell. A 12-user random sample (seed 20260827) of
ACUTE_PATTERN + anticholinergic + `not_stated`-latency users was hand-read
[…]: *exposure duration*, *time since stopping*, or
*within-episode escalation* — all temporal, none of them latency from the
anchoring event. One case turned on a partner's history rather than the
subject's.

Extrapolated, the recoverable remainder is **1–3 reports against a gap of 15**,
and collecting them would cost a constraint-6 unlock plus a full re-extraction.

**Verdict: ACUTE Gate 3 is INSUFFICIENT on this corpus, permanently, and that
is the finding.** Not a TODO. The cell is at its ceiling; the missing reports
were never written down. Reopening it needs a larger or different corpus, not
more processing of this one — and `phenotype_strata.py` now prints the
shortfall alongside every INSUFFICIENT verdict so the distance is visible
rather than assumed.

*One prompt defect did surface and is worth the next unlock cycle:* single-dose
exposures (a single antiemetic dose followed at once by severe akathisia) bound
latency at or below the dosing interval, and the extractor does not take them.
Real, identifiable, and narrow — expected yield is the 1–3 reports above, so it
should be scoped as a correctness fix, not as a way to finish this cell.

## Reading rules

- HYPOTHESIS lane throughout. Ranking is the sanctioned gate exception
  (constraint 7), run internally; none of it ships and none of it promotes.
- A between-stratum difference is a **question**, never a finding.
- ACUTE (n=190) and WITHDRAWAL (n=57) are far below constraint 7's 500-named-
  user bar. They are gate inputs, not reportable subgroups.
- Every share above has four-class denominators behind it in
  `data/processed/aggregates/phenotype_strata.json`; no share is ever reported
  without them.

Per-user output: `data/processed/phenotype/user_patterns.json` (gitignored).
Each row carries the label, the pattern, its evidence, and the extractor that
produced the profile — the working set has been two-extractor since
2026-08-26.
