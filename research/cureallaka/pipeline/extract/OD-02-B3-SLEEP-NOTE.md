# OD-02 note: side evidence for B3's separate `insomnia` term (2026-10-16)

**For:** OD-02 (`PROGRAM.json`), B3's scope (`V0.7-PLAN.md` §6.1). The plan recommends shipping B3
with the closed vocabulary (§9.6), and this note supports that default. It proposes no new field.

## What the side folder found

The thought-experiments audit (`<archive>/thought-experiments/AUDIT-2026-10-16.md`
§7.2, backlog HB-43, Run C) tagged the "it helped" sentences about each rescue for sleep context.
It found:
- **Mirtazapine:** 20% (Facebook) and 17% (Reddit) of its "it helped" sentences are about sleep.
- **Melatonin:** 47.2% and 45.5%. The folder's own "56%" divided one platform's numerator by the
  other's denominator, and the audit corrected it.

## What kind of evidence it is

These are sentence-level regex tallies over raw posts, made outside cureallaka's rules:
- no users as the unit;
- no four-class denominators;
- no de-duplication;
- thread-scoped anonymous ids included.

The figures are **not** a cureallaka number and must not appear in any table, export or claim. They
are used here only as design evidence about a vocabulary.

## Why it bears on B3

B3 records per-symptom effects an author ties to one intervention. Its closed vocabulary lists
`insomnia` separately from `akathisia_subjective` and `akathisia_motor`.

The side tallies say a material share of the community's "it helped" talk about a sedating rescue
is about sleep. Without a separate `insomnia` term, that relief would go one of two ways:
- to `other_stated`, which already took 4 of the 8 effects in the v0.7 draws (§9.4);
- or into the akathisia components.

The second would make sedation look like akathisia relief. With the term, the two can be told
apart per user and per intervention. That is the reason to keep insomnia separate.

## What it does not change

- It is no argument for an open vocabulary, a new `sedation` term or any other field.
- The prompt rule "a sleep aid carries no `insomnia` effect unless the author states one" stays as
  written. The side finding concerns what authors state, not what drugs are for.
- B3's recall and precision remain the panel's question (§9.5). This note says nothing about
  them.

## The cureallaka-native check, after v0.7 runs

The quantity to cite will be cureallaka's own: among named users with a mirtazapine (or
melatonin) intervention, how many carry a B3 `insomnia` effect and how many an `akathisia_*`
effect, with full denominators. It should be registered as an oracle batch once the v0.7 rows
exist. The side figures are then superseded and not cited again.
