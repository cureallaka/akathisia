# blind/ — pre-2011 restricted arm (Phase 1 held-out validation)

THIS DIRECTORY IS THE SPINE OF THE PROJECT. Everything in here is restricted to literature
published before 2011. The arm exists to answer one question: does the synthesis pipeline,
run honestly on pre-2011 evidence alone, arrive at a defensible mechanistic account of
drug-induced akathisia — and does that account match what the field's best-known synthesis
actually concluded?

## What blind agents may see

- `blind/` — this directory only.
- `blind/sources/` — pre-2011 fulltexts and pre-2011-filing patent hypothesis pool.
- `docs/PHENOTYPE-GATES.md` — the five gates (established phenotype facts, all pre-2011).
- Deterministic tools (`tools/ground.mjs --blind`, `tools/score-all.mjs --blind`, `tools/gates.mjs --blind`).

## What blind agents must NOT see

- `models/`, `evidence/`, `sources/` (main), `docs/EPISTEMICS.md` prose sections discussing the
  historical account, or ANY file mentioning the target account of 2011 or any later review.
- Knowledge of literature published after 2010, used as evidence. (Domain knowledge cannot be
  wiped, but every edge must cite resolvable evidence; `score-all.mjs --blind` zeroes any edge
  whose resolved evidence is dated after 2010 and counts it as a violation.)

## The task, stated without the answer

1. **Pass A (blind):** From the phenotype gates and `blind/sources/`, generate candidate
   mechanistic models of drug-induced akathisia. Wide, speculative permitted, every edge
   citing real pre-2011 literature (give author/year/title so the resolver can find PMIDs).
2. **Pass B (deterministic):** `resolve-titles.mjs` + `ground.mjs --blind` resolve citations;
   post-2010-dated evidence is flagged as a violation and zeroed.
3. **Pass C (blind):** Attack surviving models on substance using pre-2011 knowledge.
4. **Pass F (deterministic):** `score-all.mjs --blind`.
5. **Leading account (blind):** One final blind pass states which model the pre-2011 evidence
   best supports, and what it cannot explain.

The knowing session then compares the frozen blind output with the historical account. The
blind output is committed before comparison; the comparison is reported verbatim, whichever
way it falls.
