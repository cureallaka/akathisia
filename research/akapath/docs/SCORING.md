# Scoring

**The model never writes a score.** Agents supply only the raw judgements — a `effect` and a
`confidence` per phenotype, plus evidence tiers. Every number in `scores` is computed by
[`tools/lib/score.mjs`](../tools/lib/score.mjs) from those judgements.

This is deliberate, and it is the main reason the pipeline is orchestrated by code rather than
by autonomous agents. If each agent invented its own composite, scores from different agents,
different runs, or different days would not be comparable, and the folder would slowly become
a pile of numbers that cannot be sorted. Because the formula lives in one file, re-scoring the
entire corpus after a rubric change is `npm run score`, and every score carries an `explain`
string showing its own arithmetic.

---

## Inputs

For each phenotype `p ∈ {acute, tardive, withdrawal, chronic}`:

- `effect_p` — integer in `[-3, +5]`, defined in [PHENOTYPES.md](PHENOTYPES.md)
- `confidence_p` — float in `[0, 1]`, how sure the agent is of *that rating*

Plus, across the whole pathway, the strongest `evidence_tier` present in `evidence[]`.

Each `evidence[]` entry may also carry a `direction`: `supports`, `refutes` or `mixed`
(absence is allowed and scores as `supports`). Since `score/1.2.0` the direction decides
which side of the ledger an entry counts on — `refutes` entries can no longer lift a
pathway (see Step 3b).

---

## Step 1 — breadth_score (0–100)

This is the part that encodes your core requirement: **a mechanism that helps across all four
phenotypes should beat a mechanism that helps spectacularly in one.**

```
POS         = Σ max(0, effect_p)                      # 0 … 20
NEG         = Σ max(0, −effect_p)                     # 0 … 12
breadth     = count of phenotypes where effect_p ≥ +2  # 0 … 4

breadthMult = 1 + 0.18 × (breadth − 1)                # 1.00 … 1.54
flatBonus   = 6   if breadth == 4 and min(effect_p) ≥ +2, else 0
harmPenalty = 3.0 × NEG  +  4 if any effect_p ≤ −3

raw           = POS × breadthMult + flatBonus − harmPenalty
breadth_score = clamp(0, 100, 100 × raw / 36.8)
```

Three properties worth stating, because they are the design:

**Breadth is multiplied, not added.** A pathway rated `+3/+3/+3/+3` beats one rated `+5/+5/0/0`
even though the second contains the stronger individual claims — `12 × 1.54 + 6 = 24.5` against
`10 × 1.18 = 11.8`. The flat-restorative profile wins by more than 2×, which is exactly the
behaviour you asked for.

**One `−3` outweighs several `+3`s.** Harm is penalised at `3.0×` plus a flat `4` for any
contraindication. An anticholinergic mechanism rated `+4` acute / `−3` tardive / `0` withdrawal /
`−1` chronic lands at `4 × 1.0 + 0 − (3.0 × 4 + 4) = −12 → 0`. It is not deleted from the corpus,
it is just correctly ranked as unsafe to apply blindly across phenotypes. Its acute usefulness
is still fully visible in `phenotype_ratings`, which is where a reader looking specifically at
acute akathisia will find it.

**`0` is not free.** A neutral rating contributes nothing to `POS` and nothing to breadth, so
padding a pathway with zeros cannot inflate it.

---

## Step 2 — confidence (0–1)

```
confidence = Σ(|effect_p| × confidence_p) / Σ|effect_p|
```

Magnitude-weighted, so confidence in the ratings that actually drive the score matters more
than confidence in a `0`. If every effect is `0`, confidence is reported as `0`.

---

## Step 3 — evidence_strength (0–1)

The **maximum** tier across the *supports side* of `evidence[]` — entries whose `direction`
is `supports`, `mixed`, or absent — not the mean. One RCT is not diluted by ten
mechanistic hand-waves alongside it, and since `score/1.2.0` a `refutes` entry is not
counted here at all.

| Tier | Weight |
|---|---|
| `rct_human_akathisia` | 1.00 |
| `rct_human_adjacent` | 0.85 |
| `open_label_human_akathisia` | 0.70 |
| `case_series_human` | 0.55 |
| `case_report_human` | 0.40 |
| `animal_akathisia_model` | 0.35 |
| `animal_adjacent` | 0.25 |
| `in_vitro` | 0.15 |
| `mechanistic_inference` | 0.05 |

**A tier above `mechanistic_inference` must be supported by at least one citation that
verified against PubMed.** An entry with no verified citation — every PMIDs null
(declared inference), unchecked, or checked-and-failed — decays to `mechanistic_inference`
weight for the strength calculation: the claim stays visible on the record, but an RCT that
nobody can verify contributes exactly as much as reasoning alone. An entry whose citations
are *all* known-bad (`not_found`, `title_mismatch`, or the human-adjudication state
`rejected`, added with `score/1.2.0`) is excluded outright. Model recall, however
confident, does not count as literature.

### Step 3b — contradiction_strength (since score/1.2.0)

`evidence_strength` is the *supporting* ledger; `contradiction_strength` is the opposing
one. It is the **maximum** `entryTierWeight` over `evidence[]` entries with
`direction === "refutes"` that survive the same alive/verified rules: an unverified
refutation decays to `mechanistic_inference` (0.05) exactly like an unverified support,
and an entry whose citations are all known-bad or `rejected` counts on neither side.
`contradiction_strength` is published alongside `best_contradiction_tier`, mirroring
`best_evidence_tier`.

The falsification pass (Pass C) writes verified refuting entries at human tiers, so a
contradiction cancels readiness and crushes discovery value — it can only lower:

```text
a verified refutes entry raises contradiction_strength, never evidence_strength
```

Two worked examples (flat `+3/+3/+3/+3`, so `composite` = 66.5 in both):

| Evidence on the record | evidence_strength | contradiction_strength | translational | discovery |
|---|---|---|---|---|
| (a) one verified `refutes` RCT, nothing else (was: evid 1.0, transl 66.5 under 1.1.0) | 0 | 1.00 | **0** | 0 |
| (b) verified `supports` case-series (0.55) + verified `refutes` RCT (1.0) (was: evid 0.55, transl 36.6, disc 29.9) | 0.55 | 1.00 | **0** | 0 |

A `mixed` entry keeps the pre-1.2.0 behaviour: it still counts toward
`evidence_strength`. Only `direction: "refutes"` moved sides.

### Design class — what kind of paper the citation actually is

Existence and title similarity (above) do not tell you what KIND of paper a PMID resolves
to. A hypothesis essay can carry a `rct_human_adjacent` tier: that is exactly what the
2026-09-21 audit found on the corpus's then top-ranked translational record
(`multi-arm-affinity-ranked-unmasking-sequence`, PMID 11229973 — a Review).

So every verified citation also carries two derived fields, written by the tooling
(`tools/verify.mjs` at verification time; `tools/pubtype-audit.mjs` retroactively) and
never by an agent:

- `publication_types` — the paper's MEDLINE PublicationType list from E-utilities.
- `design_class` — a **ceiling** derived from that list, expressed in the existing
  `evidence_tiers` vocabulary plus `unresolved` (`schema/enums.json: design_classes` —
  deliberately not a second scale). A ceiling states the strongest tier the publication
  types *can* support; it never asserts the paper supports the claim made of it. The rule
  that motivated the field: a paper whose only publication type is Review, Editorial,
  Comment or Letter cannot support a trial-adjacent label. Most primary research is
  indexed only as `Journal Article`, which carries no design information — those come
  back `unresolved` and can never trigger an overstatement.

**Verification flags, it does not rewrite.** When a citation's claimed tier exceeds its
`design_class` ceiling, `npm run verify` prints the overclaim and the tier stays as the
agent wrote it — tiers are agent-authored judgements, corrected through a deliberate pass
(the audit tool's `--apply-corrections` weakens the entry `tier` to the best rung at or
below the ceiling that introduces no new claim about population, species or preparation,
followed by `npm run score`). The 2026-09-21 audit found **5/20 verified citations
overstated** (25%; the true rate is bounded below by 5/20 and above by 13/20 because 8
more are `unresolved`) and corrected 4 evidence entries; see
`runs/PUBTYPE-AUDIT-2026-09-21.md` and its corrections sidecar. Publication types
classify design, not topic — an `rct_human_akathisia` claim additionally requires the
paper to be about akathisia, which only a human read can confirm. `npm run doctor`
self-tests the mapping against the worked examples above.

---

## Step 4 — the four published scores

```
composite               = breadth_score × (0.60 + 0.40 × confidence)
translational_readiness = composite × max(0, evidence_strength − contradiction_strength)
discovery_value         = composite × (1 − evidence_strength) × (1 − contradiction_strength)
```

**`composite` is the headline and deliberately does not discount for weak evidence** — and
since `score/1.2.0` it is also untouched by contradiction: it is model belief; the
contradiction ledger acts through the two evidence lenses below. This is an
*experimental* pathway generator: if evidence multiplied into the headline, VMAT2 inhibition
would sit at the top forever and every novel mechanism would sink below it, which is precisely
the search this repository exists to avoid.

Instead the evidence axis splits the ranking into two lenses:

- **`translational_readiness`** — high breadth *and* real human evidence. What is already
  supportable today. Sort by this to answer "what does the literature already back?"
- **`discovery_value`** — high breadth, thin evidence. Mechanistically compelling and
  under-tested. Sort by this to answer "what should someone actually go and test?" This is the
  column the project is for.

A pathway can rank first on one and last on the other. That is informative, not a bug.

---

## Worked examples

| Profile | A | T | W | C | breadth | breadth_score | note |
|---|---|---|---|---|---|---|---|
| Flat restorative | +3 | +3 | +3 | +3 | 4 | **66.5** | `12×1.54 + 6` — the target profile |
| Narrow but strong | +5 | +5 | 0 | 0 | 2 | 32.1 | under half the flat-restorative score despite `+5`s |
| Broad and mild | +2 | +2 | +2 | +2 | 4 | **49.8** | still beats narrow-and-strong |
| Anticholinergic | +4 | −3 | 0 | −1 | 1 | **0.0** | harm-dominated; acute use still visible per-phenotype |
| Withdrawal-specific | 0 | 0 | +5 | +1 | 1 | 16.3 | correctly ranked as a specialist tool |
| Unknown everywhere | 0 | 0 | 0 | 0 | 0 | 0.0 | zeros never inflate |

---

## Re-scoring

Scores are stored in each pathway file but are **derived data** — the source of truth is
`phenotype_ratings` and `evidence`. After any change to this document or to `score.mjs`:

```bash
npm run score
```

That rewrites `scores` and `scores.explain` in every file in `pathways/`, bumps
`provenance.scored_with`, and leaves all agent-authored fields untouched.
