# Claim-support check — withdrawal and chronic-persistent claims (2026-10-16)

*HYPOTHESIS LANE — source verification of LLM-written research records; not evidence, not treatment guidance.*

**Question.** The 241 akathisia records (OpenEvidence answers) cite papers that an earlier pass confirmed
*exist*. Nobody had checked whether a cited paper *says* what the record claims. This run checks that, from
the PubMed abstract, for every claim the records file under the program's priority states: **withdrawal**
(after stopping) and **chronic / persistent** (over three months).

**No OpenEvidence asks, no paid API calls, no web access.** Abstracts come from `pathways/cite-cache.json`
(cached text capped at 2,000 characters per abstract), citation ids as repaired by `citations-akathisia-v2.json`.
Banked records are not modified; this folder and the page `claim-support.html` are derived views.

## Files
| File | What |
|---|---|
| `JUDGE.md` | the seat instructions, verbatim as given to every seat |
| `packets.json` | all 800 claims in scope (168 state findings, 312 mechanism chains, 320 condition-inventory entries) with each citation's checkability; rebuilt byte-identical by `claim-support.mjs packets` |
| `batches/t1-*.json` | 162 state-finding claim × abstract pairs (4 batches) |
| `batches/t2m-*.json` | 517 mechanism-chain claim × abstract pairs (7 batches) |
| `seats/A/`, `seats/B/`, `seats/C/` | raw seat outputs, unedited (seat C assembled from slice outputs in pair order — see Method) |
| `seats/SEATS.json`, `seats/ABSTENTIONS.json` | who the seats were; the batch a seat could not judge |
| `claim-support.json` | the merge: per pair, per claim, summaries |
| `REPORT.md` | results |

Tool: `pathways/tools/claim-support.mjs` (`packets` · `batches` · `merge`). Test: `pathways/tools/test-claim-support.mjs`
(in `check-project.mjs`) — packets and every judge input re-derive exactly from the banked records and cache; each
seat file covers its batch once with the fixed vocabulary; the merge and page payload re-derive byte for byte.

## Method
- **Unit**: one claim × one cited paper with an abstract. Labels (FDA), papers with no PubMed abstract and
  unresolved citations are listed on the page as not checkable; they were not sent.
- **Seats**: state findings were judged by seat A (Claude Sonnet 5.5) and seat B (Claude Opus 5.5) — Claude Code
  subagents, one fresh context per batch, identical instructions, told not to open other outputs or use the web.
  Mechanism chains were judged by seat A and seat C (GLM 5.3 Flash, DeepSeek Harness subagents) — different
  model families, so their 92% agreement is cross-family evidence; the A–B agreement (80% on the shared state
  batches) is same-family and weaker.
- **Seat C harness**: each batch was split into 8–19-pair slices; one fresh GLM subagent judged each slice from
  `JUDGE.md` and its slice alone, and the slice outputs were concatenated into the batch file in pair order,
  unedited. Slices are mechanical copies of the banked batch files; no batch file was modified. Several slice
  agents ran out of budget and were relaunched fresh (recorded here; none of their partial output was used, except
  the first `t1-01` attempt below).
- **First t1-01 attempt**: the first seat-C agent judged 40 of 41 pairs but wrote JSON with trailing commas and
  three quotes that failed a verbatim check (one had no overlap with its abstract). The 37 verdicts that passed
  every check were kept verbatim; the 3 quote failures and the 1 missed pair were re-judged by a fresh 4-pair
  slice. Every quote in every seat output (A, B, C) was then verified verbatim against its cached abstract.
- **Abstention**: seat B was stopped by a safety classifier partway through `t1-01` and wrote nothing. Per the
  program rule it is recorded as an abstention and was not retried or reworded. The unchanged batch file was given
  to seat C (another model family) as the fill the abstention record and root-README decision 7 call for; seat B's
  abstention stands in `ABSTENTIONS.json` and is shown as "abstained" on the page.
- **Reading**: per pair, the lower of the seats' answers; per claim, its best-supported paper. Flags count when
  every seat that read the pair raised them.
