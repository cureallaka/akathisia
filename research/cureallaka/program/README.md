# Output-directed supervised loop

Run from the repository root:

```sh
python -B tools/final_review_results.py
python -B tools/program_panel_loop.py --once
python -B tools/program_panel_loop.py --check
```

`--once` recovers exact hash-matching literature context, prepares final-claim
reviews, checks independent review receipts, builds the successor engine input,
updates three output registers, and regenerates the counts-only export and
[STATUS.md](STATUS.md). An unchanged rerun writes nothing. `--check` writes nothing
and fails on drift. No model call or external job is launched.
The standard `tools/check_outputs.py` CI gate also rejects a status snapshot
whose tracked source/contract dependencies changed; it needs no private cache.
The v2 wrapper preserves `program_loop.py` and the scientific validation modules
at their preregistered hashes, and adds the actual execution, usage and budget
result to all three output registers. Use the wrapper for current outputs;
the frozen v1 entry point remains a historical replay of its earlier metadata.

The outputs under `product/build/internal/program/` are:

- `theory.json`: accepted final claims and pinned, exported experiment records;
  rival discrimination, protocol feasibility and independent milestones remain explicit gates.
- `sources.json`: local source coverage, corpus power lanes and external cohort
  access/field-fitness gaps. It does not claim access to a candidate cohort.
- `translation.json`: molecule/target records with separate access, preparation
  and phenotype fields. Development phase never fills those fields.
- `engine-input.json`: only final-reviewed claims that also pass existing engine
  route/scope rules. Association context and counter-evidence remain separate.
  Unbound global family definitions and implicit amount/marker proxy bridges
  cannot create traversals; proxy inferences need a separate path-level review.
- `claim-audit.json`, `review-preparation.json`, `status.json`: input-bound
  decisions, missing evidence and output-directed work with completion rules.

Full source text, review inputs and raw model responses stay under gitignored
`discovery/mechmap/work/final-claims-v1/` and `discovery/mechmap/work/final-review-v1/live/`.
Only status/counts/hashes cross the
program boundary through `exports/program-output-status-v1.json` in `EXPORT.json`.
The source graph and old registered engine runs are not rewritten or revalidated.
Report hash fields use eight-hex-digit groups separated by hyphens, declared as
`sha256-hex-groups-of-8`; remove the separators to recover standard hex. This
keeps random numeric runs in provenance hashes distinct from identity strings.
Private review inputs, receipts and registration bindings use standard hex.

## Final-review contract

For new engine consumers use
`discovery/mechmap/validation/engine_adapter.py:reviewed_graph`, with registrations
loaded by `review_registry.load_registrations`. The adapter alone is an in-memory
library; production uses the committed-registration loader in `program_loop.py`.

The canonical IDs, labels, context, state, regimen, evidence hashes, prompt and
actual engine interpretation all bind the review. Changed meanings need new
reviews. Earlier-version receipts may remain in the log; incompatible reviews
of the same current item fail closed. Original extraction aliases never replace
canonical meanings. A gate clearance is a source-entailment decision, not a
finding that the claim is true or clinically useful.

`program/reviews/registrations.json` indexes registrations by canonical hash,
full Git commit and a path under `program/reviews/registrations/`. A live document
has schema `final-claim-review-registration/v1`, status `REGISTERED`, a positive
owner-authorized `spend_cap_usd`, `prompt_sha256`, `items` (statement ID → review
item hash), and `seats` (seat → exact model/family/provider). It may declare
`excluded_reviewer_families` to prohibit judging one's own extraction.
The registration must be committed before the captured response creation time.
This change supplies no authorization to spend an earlier run's remaining budget.

Each receipt carries statement/claim/prompt/item/registration hashes and exactly
two `judgements`. Each judgement includes its seat, served model/family/provider,
verdict, exact source quote, request ID, and the canonical hash plus captured
OpenRouter-style `response` (`id`, `created`, `model`, `provider`, one completed
choice). The assessor checks the parsed answer against the receipt. Both judges
must support the exact final claim. Splits, filters, truncations and missing
provenance remain insufficient; no extractor acts as an arbiter.

## Verification

```sh
python -B tools/test_final_claims.py
python -B tools/test_review_registry.py
python -B tools/test_program_loop.py
python -B discovery/mechmap/validation/prepare.py --check
```

The synthetic tests cover admission/revocation in the actual Graph8 adapter,
review provenance, propagation into all three outputs and no-op rebuilds. They
do not measure a model judge's biological accuracy. The new prompt needs its own
registered independent calibration and review run; historical panel accuracy
cannot be transferred to it. This is a supervised engineering loop, not evidence
that autonomous scientific self-improvement has been achieved.

## FINAL-REVIEW-V1 preregistration

The independent panel protocol is generated at
`program/reviews/registrations/FINAL-REVIEW-V1.json`. Its committed snapshot is
indexed separately in `program/reviews/preregistrations.json`; it is not an
active spending registration. The panel uses provider-pinned Anthropic and Google
seats, excludes the OpenAI extractor family, and keeps split decisions insufficient.

Literal fictional controls test entity, direction, sign, site, state, subtype,
measure and polarity handling. They are explicitly excluded from scientific
outputs, and their performance is not a biological-accuracy estimate. The pilot
includes the repaired claims plus a seeded paper-balanced baseline. Acceptance
thresholds, stop rules, retries, individual input hashes and request-message
hashes are frozen before any model call. No target admission rate is imposed.

`program/reviews/materializations-v1.json` is an overlay over the unchanged RSI-8
store. It records the official ontology definition, exact source-text recoveries,
any explicit new PMID abstract binding, and regimen recovery against existing
hashes using the original blank-to-null rule. Original record/entity hashes are
checked before applying a repair. An unavailable source retains its original
hash in diagnostic items. Metadata alone can be replayed in CI; full local checks
also verify the private text cache.

```sh
python -B discovery/mechmap/validation/resolve_blockers.py --check
python -B tools/preregister_final_review.py --check
python -B tools/test_final_review_preregistration.py
python -B tools/program_panel_loop.py --check
```

The calibration is **NOT_EVALUABLE**, not a measured zero accuracy. No receipt
was admitted and all 2,098 claims still need independent review.

[The execution report](reviews/FINAL-REVIEW-V1-results.json) separates measured
cost (unavailable), the $0.293964 unreconciled reservation, and the $50 cap. A
reservation is not a charge. No actual-usage full-panel estimate can be computed
from rejected requests, so the earlier $49.69/$115.62/$214.51 scenarios and $720
conservative full-panel cap remain provisional. Full-panel execution is not authorized.

Resolve the provider-side HTTP 402 rejection before another attempt.
Preserve the interrupted run and commit a successor activation using the same
frozen protocol before execution; do not erase its ledger or rerun this stopped
registration. The $50 authorization persists; no prompt or threshold adjustment
is justified by a provider-side rejection.

The runner reserves each request before sending, retains uncertain cost against
the cap, permits one identical transport/parse/truncation retry, checks served
identities and exact quotes, and prevents the pilot after a failed calibration.
Synthetic controls and a repair-enriched pilot do not establish biological
accuracy, cohort access, treatment efficacy, or acute/tardive suitability.
