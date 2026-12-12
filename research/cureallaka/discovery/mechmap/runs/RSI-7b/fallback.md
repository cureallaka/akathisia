# RSI-7b fallback record — what remains unresolved, and why

The round took the brief's fallback (c) (HANDOFF-2026-10-14c §1): the W4 targets are unmet, so `store/rsi6` is
corrected by the R-SUBTYPE-PAREN quarantine only (`removals-t1.json`), nothing else is removed this cycle, and this
record names the residual for the next registration. The holdout was evaluated once (frozen at `47c968f`, evaluated at
`e4b22bd`); no second attempt is permitted.

## What option (a) achieved

All three full-set catch targets (named 91/91, subset 11/11, OTHER 17/17) and the holdout's FN = 0. The hyphen-compound
reading catches the named miss that blocked 14b (`S-6dcc20f456d5670f`, 'nigral-striatal dopamine neurons'). The word
lists cleared the tuning set's abbreviation, subregion, species, side, preparation, compartment, phrasing and
label-source-gap flags almost entirely; what survives is below.

## What remains unresolved, by class

The classes below are the residual's audit-reason classes over the 33 kept-class statements still flagged (22 tuning /
11 holdout). "Why" is the rule that keeps the test from unflagging them.


### marker or subset word — 19 statement(s) (17 tuning / 2 holdout)

Why: the surviving word names a cell class, activity-defined subset or marker - the no-subtype rule (W1) forbids listing it, so the test cannot unflag without naming the subtype
Words: gabaergic x4, receptor x4, expressing x3, dopamine x2, da x2, or x2, tans x2, chis x2, interneurons x2, d2r x2.
Statements: S-24640d0c31f49740, S-2d3ecd0029fc6cc5, S-2da48c15e88c9b48:c1, S-2da48c15e88c9b48:c2, S-52cd3d0e610b41ac, S-52d7600e5febb3f5, S-810459e0c2c6b03f, S-886bf82ae276d39f, S-9383ba2888240305, S-a97108140e82cb30, S-ac68eef576e052f3:c1, S-ac68eef576e052f3:c2 ….

### abbreviation — 7 statement(s) (2 tuning / 5 holdout)

Why: a region acronym outside the registered lists (the lists were authored against the tuning set only, C1)
Words: 5 x2, ht x2, ppn x1, and x1, direct x1, indirect x1, pathway x1, isolated x1, nerve x1, synaptosomes x1.
Statements: S-269625fd0db4722e, S-33da90416757e3eb, S-a91d9575fc46aeb3, S-adbeef7739996a6c, S-b3239c07fea24c99, S-e1790b92c8c1b890, S-fbd781c8d2ebce53.

### preparation — 2 statement(s) (0 tuning / 2 holdout)

Why: a preparation word outside the lists (the holdout's fragments were not visible at authoring)
Words: co x2, cultured x2.
Statements: S-43da33118e6cfbac, S-58f6ca76c0ebb1bc.

### adjective form — 1 statement(s) (1 tuning / 0 holdout)

Why: the surviving words are outside the registered lists (blinded at authoring, C1).
Words: mesencephalic x1.
Statements: S-bb62f95f59cde1c0.

### function or marker phrasing — 1 statement(s) (0 tuning / 1 holdout)

Why: a phrasing word outside the lists
Words: most x1.
Statements: S-af9104fd0d453c97.

### spelling — 1 statement(s) (1 tuning / 0 holdout)

Why: a spelling variant outside the lists
Words: 3 x1.
Statements: S-800352025186579e.

### subregion — 1 statement(s) (0 tuning / 1 holdout)

Why: a subregion short form or positional qualifier the lists do not carry (blinded at authoring, C1)
Words: d2r x1.
Statements: S-5161139eaf5ff2fe.

### the label is narrower than the mention; no subtype in the mention — 1 statement(s) (1 tuning / 0 holdout)

Why: the surviving words are outside the registered lists (blinded at authoring, C1).
Words: projection x1.
Statements: S-b8935d0e86d5563e.


## Notes for the next registration

1. **The label-source gap is a store defect, not a word-class problem.** `entities.jsonl` holds `UBERON:0000955` with
   `label: null` and r3-slice has no brain region, so 'brain'/'brains' needed tissue list terms. A registration that
   repairs the label (or adds the region to the slice) removes the class at the source; the tissue terms then become
   unnecessary and can be retired.
2. **The marker/subset residue is closed to word lists by design.** W1's no-subtype rule forbids naming cell classes,
   activity-defined subsets or their markers; 'GABAergic', 'D2R', 'TANs', 'ChIs', 'iMSNs', 'interneurons', 'enkephalin',
   'dopamine/D1/D2' therefore stay flagged. Unflagging them needs a maintainer ruling amending W1 (for example a
   phenotype-redundancy rule judged per resolution, not a word list), not a wider list.
3. **The conjunction limit (brief correction C2) has a sketched general form.** The audit separates 'medial and lateral
   striatum' -> striatum (FP) from 'dorsal and ventral striatum' -> accumbens (OTHER) by the resolved id's breadth; the
   shipped scoped rule (same-class list terms around the conjunction) clears S-bf36715f ('dorsolateral and ventromedial
   GPe') without touching the OTHER cases. A head-noun reading ('and' covered when the mention's head noun is a name of
   the resolved id) is the general form that would not need the class scoping; it is unregistered and needs its own
   registration and holdout.
4. **The holdout's preparation/fragment residue ('co', 'cultured', 'isolated', 'nerve', 'terminals') is the C1 trade
   made visible**: the lists were authored blind to these statements. 'terminals' is TP-protected in the tuning set and
   must not be listed without a per-mention-kind or resolution-shape rule.
5. **The subregion-only holdout statement** (S-5161139eaf5ff2fe, listed in the report's generated block) is the direct
   cause of the subregion=0 target failing; its surviving word is 'd2r' - a marker word the no-subtype rule forbids
   listing - under the audit's 'pathway synonym of the label' + 'subregion' reasons. The next registration's design must
   handle it by resolution shape (a pathway-synonym reading), not by listing the marker.
6. **The refined test itself is sound** (self-test PASS; stray flags 0; PAREN matches the audit): the failure is the
   FP-precision gate on blinded data, not a mechanics defect. Re-running the same lists after any store or label change
   requires a new registration and a new holdout.
