# QUERIES.md — WP-1 network request log

Rules (from the WP-1 brief, binding): ≤1 request/second per host; ≤250 requests total;
`tool=akathisia-research-program` on every E-utilities call; no email address sent; every
response body (including failures) cached under `akafp/cache/`; every query logged here.
Failures are tool failures — recorded, not findings; move on.

Authoritative per-request log: `cache/_log.tsv` (same format as the review's).

## Run 1 — ChEMBL human-target join (task 2)

Executed 2026-09-25. **120 requests total (cap 250), all to `www.ebi.ac.uk` (ChEMBL web
services), 120 ok / 0 failed** — the 2026-09-25 review's EBI outage window did not recur.
No other host touched; no E-utilities call was needed, so the `tool=` parameter rule never
engaged; no email address sent anywhere; User-Agent used only where required (none for
ChEMBL — pattern from resolve.mjs's measured `ua:false`). Every response (including the
intermediate ones) cached under `cache/` and logged in `cache/_log.tsv` (120 rows + header).

- Endpoint plan (as executed): `molecule.json?pref_name__iexact=<drug>&only=molecule_chembl_id,pref_name&limit=3`
  → `activity.json?molecule_chembl_id=<id>&target_organism=Homo%20sapiens&only=target_chembl_id,pchembl_value&limit=1000&page=N`
  (N=1..3; pages 2-3 only where total_count>1000 — mirtazapine's 2010 records)
  → `target.json?target_chembl_id__in=<batch of ≤40>&only=target_chembl_id,pref_name,target_type,target_components&limit=50`.
- Throttle 1100 ms/request; retries with exponential backoff for 5xx/429/abort only;
  retries consumed 0 extra requests this run (no 5xx encountered).
- **Tool bug, recorded**: run 2 keyed target-batch caches positionally (`tgt-0-40` …), so
  drugs after the first reused the first drug's cached batch — ~22 duplicate requests before
  the fix; caches deleted and re-fetched content-keyed in run 3. Runs 1 (a crash after 2
  requests, return-shape bug, fixed) and 4 (mirtazapine pages 2-3) are also in the log.
- Result: 16/16 ChEMBL-resolvable drugs joined (cannabis is not a ChEMBL molecule [PUBLIC
  Q9-Q24]); anchors per drug in `chembl_targets.json`; findings in FINDINGS.md §2.
- Budget after run: 120/250 used; 130 remaining, unused.