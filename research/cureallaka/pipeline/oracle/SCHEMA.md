Copied from docs/HANDOFF-2026-09-25.md Appendix A (verbatim).

### A.2 `corpus-query/v1` — a counts-only question to the working set

Evaluated **only** by `cureallaka/pipeline/oracle/`. Any wing may author one (as a file, or inside
a `prediction/v1` record). One query = one JSON object:

```json
{
  "schema": "corpus-query/v1",
  "query_id": "Q-akagen-T-0042",
  "title": "short human title",
  "source": {"wing": "akagen", "ref": "runs/TEST-TRIAGE-2026-09-23.json#corpus_answerable[41]", "sha": "e39316f"},
  "hypothesis_under_test": "one sentence; verbatim from the source where one exists",
  "population": {"cohort": [ <predicate>, ... ]},
  "measure": { <measure> },
  "contrast": null,
  "prediction": {
    "statistic": "share_positive",
    "comparator": {"type": "value", "value": 0.5},
    "expected_direction": "greater",
    "test": "binomial_exact",
    "alpha": 0.05,
    "min_n": 25
  }
}
```

**Population.** Always **named users only** (`identity_scope == "durable"`, constraint 7);
thread-scoped identities are counted on a separate `anon` line and never count toward any floor.
`cohort` is a list of predicates, ANDed; `[]` = all named users.

**Predicates** (each an object; `key` and `family` are mutually exclusive; `family` means
membership in cureallaka `pipeline/aggregate/class_map.FAMILIES[family]`; every list field means
"value is one of"):

| Predicate | Form | True for a user when |
|---|---|---|
| platform | `{"platform": ["facebook"]}` | platform in list |
| label | `{"label": ["CHRONIC"]}` | classifier `released_label` in list |
| pattern | `{"pattern": ["PERSISTENT_PATTERN"]}` | classifier `pattern` in list |
| causative | `{"causative.any": {"key"/"family": …, "status_current": [...], "course": [...], "cessation_method": [...], "onset_context": [...], "latency": [...]}}` | ≥ 1 causative anchor matches **all** given subfields |
| intervention | `{"intervention.any": {"key"/"family": …, "status_at_time": [...], "four": [...], "confounded": true/false}}` | ≥ 1 intervention entry matches all given subfields |
| exposure | `{"exposure.any": {"key"/"family": …, "response": [...]}}` | ≥ 1 exposure entry matches |
| dechallenge | `{"dechallenge.any": {"key"/"family": …, "type": [...], "direction": [...], "causative_linked": true/false}}` | ≥ 1 dechallenge entry matches |
| cohort family | `{"cohort_family": ["benzodiazepine (withdrawal cohort)"]}` | user in cureallaka `analysis2.COHORTS[...]` (by causative keys) |
| buckets | `{"symptom_bucket": "sensory sensitivity"}` / `{"predisposition_bucket": "restless legs"}` | bucket present (names from cureallaka `analysis2.SYMPTOM_BUCKETS` / `atlas.features.PREDISPOSITION_BUCKETS`) |
| timeline | `{"timeline": {"waves_min": 1, "windows_min": 1, "horizon_months_min": 12}}` | every given minimum met |
| completeness | `{"completeness_min": 4}` | number of non-empty content arrays (0–7) ≥ value |
| negation | `{"not": <predicate>}` | inner predicate false |

Enum vocabularies are cureallaka's (`pipeline/atlas/features.py`): `status_current` ongoing /
tapering / stopped / unknown; `course` resolved_within_4_weeks / resolved_1_to_6_months /
persisted_over_6_months / ongoing_at_last_report / not_stated; `cessation_method` cold_turkey /
taper / not_stated; `onset_context` on_initiation_or_increase / during_ongoing_use /
on_or_after_discontinuation / not_stated; `latency` within_days / within_4_weeks / one_to_6_months
/ over_6_months / not_stated; intervention `status_at_time` ongoing / tapering / stopped /
unknown / not_stated; `four` positive / negative / neutral / indeterminate; exposure `response`
improved / worsened / tolerated / unclear / not_stated; dechallenge `type` stop / taper /
dose_reduction / switch / reinstatement / not_stated, `direction` improved / worsened / unchanged /
mixed / not_stated.

**Measures** (one per query):

| `kind` | Fields | Per-user rule | Counts returned |
|---|---|---|---|
| `cohort_size` | — | — | `users`, `by_platform`, `anon_users` |
| `four_class` | `key`/`family` (or `"key": "*"` = every key, pooled), `status_at_time` (optional list), `exclude_confounded` (bool, default false) | the user's matching entries' four-classes → `collapse()` (all equal → that class; else `indeterminate` + conflicting). With `"*"` the unit is one (user, key) pair. | `positive`, `negative`, `neutral`, `indeterminate`, `conflicting`, `users` (or `pairs`), `anon_users` |
| `exposure_response` | `key`/`family`/`"*"`, `count_mode` (`collapse` default \| `any`) | collapse priority: both improved and worsened → `conflicting`; else worsened; else improved; else tolerated; else unclear; else not_stated. `any`: a user counts once in every response class they reported. | `improved`, `worsened`, `tolerated`, `unclear`, `not_stated`, `conflicting`, `users` |
| `dechallenge_direction` | `key`/`family`/`"*"`, `type` (list), `causative_linked` (bool or omitted), `count_mode` | collapse priority: both improved and worsened → `conflicting`; else worsened; else improved; else mixed; else unchanged; else not_stated | `improved`, `worsened`, `unchanged`, `mixed`, `not_stated`, `conflicting`, `users` |
| `prevalence` | `feature` (a predicate) | — | `numerator`, `denominator` (cohort users) |
| `anchor_course` | — | the user's most persistent stated `course` among stopped anchors (persisted_over_6_months > ongoing_at_last_report > resolved_1_to_6_months > resolved_within_4_weeks) | count per course class, `users` |
| `within_user` | `a`, `b` (each `{key}` or `{family}`), `status_at_time` (optional) | users with both sides; each side collapsed; positive = +1, neutral = 0, negative = −1, indeterminate dropped (counted) | `n_both`, `a_better`, `b_better`, `ties`, `dropped_indeterminate` |

**Statistics** (the `prediction.statistic` value and its denominator `n`):
`share_positive` = positive / (positive + negative) · `share_worsened` = worsened / (worsened +
improved) · `share_improved` = improved / (improved + worsened) · `prevalence` = numerator /
denominator · `a_better_share` = a_better / (a_better + b_better). Neutral, indeterminate,
tolerated, unclear and conflicting never enter a statistic but are always reported.

**Contrast** (optional), one of:
- `{"cohort_b": [ <predicate>, ... ]}` — the same measure for the query's cohort (A) and cohort B;
  the test compares A with B.
- `{"measure_b": { <measure of the same kind> }}` — two measures in the **same** cohort (e.g.
  relief from family X versus family Y among benzodiazepine-withdrawal users). Users may appear in
  both arms, so the result reports `overlap_users` and marks the Fisher test `approximate: true`;
  when a paired answer is wanted, use the `within_user` measure instead.

**Comparator:** `{"type": "value", "value": 0.5}` · `{"type": "cohort_b"}` / `{"type":
"measure_b"}` (with the matching contrast) · `{"type": "query", "query_id": "<id in the same
batch>"}` (that query's statistic, treated as a fixed number — record that this ignores its
sampling error; **not allowed inside `prediction/v1.corpus_query`**, whose query ids do not exist
yet).

**`expected_direction`:** `greater` · `less` · `not_greater` · `not_less` · `none`.

**`test`:** `binomial_exact` (one arm vs a value or query comparator; one-sided in the expected
direction) · `fisher_exact` (A vs B, 2 × 2 of statistic numerator vs the rest of its denominator;
two-sided) · `sign_test` (`within_user`; two-sided, cureallaka's `within_user.sign_test`) · `none`.

**What `prediction` must contain:** with `test: "none"` only `test` is required (`statistic` is
optional; when given it is computed and reported; `min_n` still decides `INSUFFICIENT`). Measures
without a statistic (`cohort_size`, `anchor_course`) always use `test: "none"`. Every other test
requires `statistic`, `comparator`, `expected_direction`, `alpha` (default 0.05) and `min_n`
(default 25).

**Verdicts** (`corpus-result/v1.verdict`):
- `INSUFFICIENT` — any compared denominator `n` < `min_n` (default 25). Counts still reported.
- `NOT_EVALUABLE` — a key, family, bucket, label or pattern not present in the data, or a
  measure/predicate combination the engine cannot compute; `reason` says which.
- `DESCRIPTIVE` — `test: none`.
- `SUPPORTED` — p < alpha and the observed direction is the expected one (`greater`/`less`).
- `CONTRADICTED` — p < alpha in the opposite direction; for `not_greater`/`not_less`, p < alpha in
  the direction the prediction excludes.
- `CONSISTENT` — for `not_greater`/`not_less`: not significant (absence of evidence, stated as such).
- `INCONCLUSIVE` — otherwise.

**Power lane:** `POWERED_BOUNDED` when every compared denominator ≥ 500 named users, else
`UNDERPOWERED` (constraint 7). Results are HYPOTHESIS-LANE regardless of lane or verdict: never a
graph edge, never public, never a ranking, never an effect size.

**Batches.** Queries live in `cureallaka/pipeline/oracle/queries/<batch-id>/<query_id>.json` with
a `batch.json`: `{"schema": "corpus-query-batch/v1", "batch": "<batch-id>", "registered_by":
"<Agent-Model>", "operationalized_by": "<who judged the mapping, if any>", "batch_rule": null |
{"all": [{"query_id": "…", "verdict_in": ["SUPPORTED"]}, {"query_id": "…", "verdict_not_in":
["CONTRADICTED"]}]}}`. A batch is committed before it is run (COMMON RULES 9).

### A.3 `corpus-result/v1`

```json
{
  "schema": "corpus-result/v1",
  "query_id": "Q-cure-PG-G4",
  "query_sha256": "<sha256 of the query file bytes>",
  "evaluated_at_commit": "<cureallaka HEAD at run time>",
  "data": {"profiles_loaded": 11795, "named_users": 7798, "extractor_precedence": ["z-ai_glm-5.3-flash", "stealth_ox-alpha"],
           "features_params_version": "atlas-features/1.0.0", "features_vocabulary_hash": "<16 hex>", "labels_meta_commit": "<sha>"},
  "cohort_users": {"a": 689, "b": null},
  "counts": {"a": { }, "b": null, "anon": { }},
  "statistic": {"kind": "share_worsened", "a": 0.0, "n_a": 0, "b": null, "n_b": null, "comparator_value": 0.5},
  "test": {"kind": "binomial_exact", "p": 0.0, "alpha": 0.05},
  "verdict": "SUPPORTED",
  "reason": null,
  "power_lane": "UNDERPOWERED",
  "lane": "HYPOTHESIS"
}
```
(Commit shas, sha256 values and `features_vocabulary_hash` are hexadecimal by design. Whether a
file leaks a user hash is checked against the real hash set — cureallaka's
`tools/check_no_user_hashes.py` — never by a hex-pattern grep.)
