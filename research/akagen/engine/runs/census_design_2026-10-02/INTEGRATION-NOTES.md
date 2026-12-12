# Census pilot design — acceptance + integration notes (2026-10-02)

**Design chain (wing contract):** Astra designed (`astra_design.md`, openai/gpt-6-astra,
16,146 in / 10,155 out, $0.6692, 228.9 s, finish stop — ledgered in
`runs/agent-ledger.json`); the harness session verified and integrated. This file records
what was accepted, what was adapted, and why. HYPOTHESIS WING — design notes only, not
evidence, not treatment guidance.

## Accepted as designed

- `engine/templates/census_target_v1.md` — the ask template, verbatim from the design.
- `prompts/extract_census_target_v1.md` — the extraction contract, verbatim except the two
  adaptations below.
- The **meta JSON suffix** inside `PERTURBATION RATED` (answer-side identity echo of
  perturbation / protein name / census layer). This makes the record self-identifying from
  the ANSWER side; the extraction prompt decodes it, and the harness re-verifies against
  the asked cell after extraction.
- The strictness posture: fail-closed on malformed answers, no in-band error objects,
  verbatim preservation of why/falsifier/summary, citations as-given with the structural
  `inference` marker, species normalized only `"not stated"` -> `"not-stated"`.

## Adapted at the integration seams (adjudicated by the harness session)

1. **QUESTION input removed from the extraction contract.** The design assumed the
   harness passes both the rendered question and the answer to the extractor. The engine's
   extractor (`pipeline/extract.mjs`) passes only the answer — for every schema, and
   changing that plumbing for one schema is a bigger seam than adapting the prompt. The
   QUESTION-side guarantees are preserved elsewhere: the answer-side meta echo carries
   identity out of the answer itself, and `engine/census/check_record_format.mjs`
   re-verifies record-vs-asked-gene, the ten frozen slugs and 40-cell completeness after
   extraction. The prompt now says so explicitly instead of promising an input it does not
   receive.
2. **Rendered length exceeds the 7,000-character target.** The design flagged this itself:
   with the full frozen model snapshot (ten labels + one-line mechanisms + persistence
   properties) and no truncation, the rendered question is longer. Decision: **accept the
   overage** — the model one-liners ARE the conditioning context the rating task needs, and
   truncating a frozen definition to hit a prose budget is a worse trade than a longer ask
   (engine night-r1/r2 asks were comparable or longer). The measured size is recorded at
   plan time (`question_chars` per ask) and reviewed at the probe. No frozen definition was
   cut.

## Repairs outside the design (found during integration)

- `pipeline/agent.mjs` crashed on its first real run since the cost-accounting move
  (`2bb1de3`): its `costOf`/`ledgerTotal`/`formatLedgerTotal` import from
  `pipeline/lib/cost.mjs` was lost. Restored with a comment; verified against the module's
  exports before re-running. The first invocation (job 1) produced no output file; the
  ledgered run is the second one.

## Deferred to the probe (by design)

- Whether a real OpenEvidence answer holds the one-block format under the appended
  consultation suffix (the probe's job, `--cap 1`, before any pilot cell is asked).
- Whether the cheap extractor (gemini-3.8-flash, temperature 0, "JSON only") holds the
  one-object output shape; the fixture selftest plus the probe answer both exercise it.
