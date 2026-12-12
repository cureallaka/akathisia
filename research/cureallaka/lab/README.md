# The Ox arm

> **2026-09-23 — the arm cannot currently run.** `stealth/ox-alpha` is no longer listed
> by OpenRouter (verified 2026-09-23, `GET /api/v1/models`). The harness now requires an
> explicitly chosen model via `LAB_MODEL=<vendor/model>` (`ox.mjs` has NO default, and
> `worker.mjs` exits non-zero before any network call without it) — which as of
> 2026-09-23 means a PAID model, a maintainer decision. **Nothing has been run since the
> fold-in from aka@8f0f42e.** The rest of this README describes the harness as built
> when the free model existed; the price/ceiling rows below are historical.

An experimental second arm of the akathisia project: `stealth/ox-alpha` running the
Discovery Lab passes against `graph/` and the literature, on a stripped working copy
that deliberately does not carry the patient corpus.

Its output is edges and run records that merge back into the main repo. It is not a
replacement for anything; it is a way to spend a free frontier model on the part of
the work that is bounded by reading rather than by data access.

---

## The shape that makes this model worth using

| | value | measured |
|---|---|---|
| price | $0 in / $0 out | 2026-08-26, OpenRouter |
| context | 1,048,576 | |
| max output | 131,072 | |
| latency | ~40 s/call | another project pipeline, n=many |
| observed concurrency | n=4, zero 429s | another project pipeline |
| documented ceiling | 1000/day, 20/min | `/auth/key` |
| `limit_remaining` | **`null`** — the counter is invisible | `/auth/key` |

**The caps are off.** The community reports the documented ceiling does not apply to
`stealth/ox-alpha`, and the limiters are off by design, so
`OX_DAILY_CAP` and `OX_RPM_CAP` default to unlimited. The same call was made for the
same reasons in the another project pipeline.

**The ledger still counts, and it is not a limiter.** `/auth/key` reports
`limit_remaining: null`, so `.lab/usage.json` is the only record anywhere of what a run
actually spent. Without it, `ORCHESTRATION.md` §5's "cost per surviving edge" is
unanswerable, and §3's claim that Ground is the cheap pass is unfalsifiable — it is
checkable only because the count is broken down `byRole`. It also reserves *before* the
call, so a crash still counts, and it is the only thing that would notice if a ceiling
turned out to be real after all. The 429/5xx retry is likewise error handling, not a
limiter: if a ceiling does exist, removing it converts a brief pause into a dead run.

**One design consequence survives the caps coming off**, because it was never really
about the quota: the arbitrage here is the **1M context window**, not concurrency. All
nine local PDFs are 273k characters ≈ 68k tokens and fit in a single request alongside
the entire graph and every design doc. Few enormous requests beat many small ones on
latency, on coherence, and on how much evidence one reasoning pass can hold at once —
twenty chatty subagents would still be the wrong shape at zero cost.

### `max_tokens` must stay large

Ox returns its reasoning in a separate `reasoning` field. Measured on the another project
pipeline: `max_tokens: 24` returned **200 OK with `content: null`** — the reasoning
consumed the whole budget before any content was emitted. A small cap does not
truncate the answer, it **deletes** it, silently, at the cost of a request. Default is
8192. Do not lower it to "save tokens"; tokens are the thing that is free.

Corollary: `content === null` is a **normal turn**, not an error. Every caller handles
it.

---

## How the model reaches evidence

Not web search. Structured biomedical registries, called as tools. All verified live
2026-08-26.

| Tool | Source | Gives |
|---|---|---|
| `search_literature` | Europe PMC → PubMed fallback | pmid + doi + pmcid, abstracts, preprints |
| `fetch_full_text` | Europe PMC OA | full text (abstracts hide negative secondary outcomes) |
| `resolve_id` | PubMed, Crossref, ClinicalTrials.gov v2, ChEMBL, PubChem, UniProt, arXiv | the record, or a refusal |
| `faers_signal` | openFDA FAERS | 2×2 counts, ROR + 95% CI, PRR — **computed in code** |
| `faers_top_drugs` | openFDA FAERS | co-report ranking |
| `read_literature` | local PDFs, pre-extracted | the nine papers in `junk/literature/` |

**None of these costs a request.** That is the point: `ORCHESTRATION.md` §3 wants Pass B
(Ground) to be the cheapest per call because it is the highest-volume and most
mechanical. Here it is free, and the paid budget goes entirely to Passes C and E,
where the reasoning is.

`grounding` in `EPISTEMICS.md` §2 accepts exactly `pmid · doi · arxiv · chembl ·
pubchem_cid · uniprot · nct · patent · url · corpus_ref`. The first seven resolve here.
The last three deliberately do not — see *What this arm cannot do*.

### Why disproportionality is computed in code

An ROR is arithmetic. A model asked to "estimate" one produces a plausible number,
which is the worst possible output because it is indistinguishable from a real one. So
`resolve.mjs` pulls four counts and does the division, with a Woolf 95% CI, and applies
the Evans criterion (a ≥ 3 and CI lower bound > 1).

Sanity check on live data:

```
aripiprazole     a=3088   ROR=43.42  95%CI=[41.69, 45.22]  signal=true
metoclopramide   a=1898   ROR=39.33  95%CI=[37.45, 41.31]  signal=true
atorvastatin     a=  62   ROR= 0.33  95%CI=[ 0.26,  0.42]  signal=false
```

The third line is the one that matters. Atorvastatin is a negative control with no
plausible akathisia mechanism, and it lands *below* 1 — this is `PROJECT_PLAN.md`'s
Gate 3 logic (known-negatives must fail to show up) running against FAERS rather than
the corpus.

FAERS has **no exposure denominator**. An ROR is a reporting ratio, not a risk or a
rate, and it carries notoriety, indication and duplicate-reporting bias. The caveat
travels with every result the tool returns, because `EPISTEMICS.md` §1 only allows T2
for a pharmacovigilance signal on the assumption that it does.

---

## The confinement

The another project pipeline bounds a code worker with three mechanical limits on the principle
that the model is not the thing being trusted. The same principle applies, but the
damage is different: a code worker corrupts a file, a research agent corrupts the
**evidence base**, and a fabricated PMID beside a real one looks identical.

**1. The grounding lock.** `resolve_id` is the only way an identifier enters a
session-scoped `VERIFIED` set. `write_edge` refuses any grounding entry not in it.
A hallucinated PMID is not refused because the prose was unconvincing — it is refused
because nothing ever put it in the map. This is the file lease, applied to citations.

**2. Gate 0 on every write.** Each `write_edge` / `write_node` runs the real
`gate0_schema.py`, and a failing write is **reverted** with the gate's own errors
handed back to the model. Gate 0 stops being a merge blocker and becomes an
interactive linter, at zero request cost. It runs the real gate rather than a
reimplementation, because a second copy of those rules would drift and the drift would
surface as edges that pass locally and fail CI.

**3. `asserted_by` comes from the harness.** Set from the running role, never from a
model argument. `ORCHESTRATION.md` §1 forbids a role reviewing its own assertion, and
that check is worthless if the asserting role is self-reported.

**4. Frontmatter is built in code.** `write_edge` takes structured arguments and
assembles the YAML. `CLAUDE.md` says "copy the template, do not compose frontmatter
from memory" — composing from memory is exactly an LLM's default, and the failure is
quiet: a subtly wrong field name parses fine and silently drops the constraint it
encoded.

**5. The role contract is the prompt.** `agents/roles/<role>.md`, loaded verbatim. The
harness adds operational rules only. A prompt assembled in `worker.mjs` would be an
unversioned parameter affecting reported output, which `CLAUDE.md` constraint 6
forbids.

---

## What this arm cannot do

**No patient corpus.** `data/raw/` and `data/processed/` are not on this machine, on
purpose. `AGENTS.md` in the another project repo records the provider's terms: `stealth/ox-alpha`
is anonymous, `is_moderated: false`, and **the provider retains prompts and
completions**. Routing mental-health disclosures from a semi-closed support group
through an anonymous stealth operator violates `CLAUDE.md`'s data-handling rules. This
is policy, not caution.

**2026-09-21 — governance note.** cureallaka's records show the 11,795-profile working
set was extracted by Ox Alpha under a maintainer decision of 2026-08-25, later identified
as a Zhipu GLM-series model; this arm's policy statement above and that record are in
tension. The reconciliation of facts lives in the canonical repo, at
`../cureallaka/docs/LESSONS.md` under `## 2026-09-21 — Provider route of the working
set`. This paragraph changes no policy: the statement above stands as written.

Consequently `corpus_ref` grounding, `corpus_counts`, and every claim about what
patients report are **refused by the tools**, not merely discouraged. An arm without
the corpus must not be able to assert corpus grounding. `data/manifest.md` *is* carried
— aggregate statistics, no patient text — so the model knows what the corpus could
answer and can write `PREDICTED` edges for the main machine to test later. That
round trip is the cooperation loop in `DISCOVERY_LAB.md` §2.

**No bare `url` grounding.** A url resolves to whatever a server chose to return today.

**Patents are out of scope for this window.** EPO OPS needs registration, and
`EPISTEMICS.md` §4 caps patents at T5 regardless — the worst value per request
available. Two patent landscape runs already exist outside this tree.

---

## Known upstream issues

**`gate0_schema.py`'s UniProt pattern rejects every O/P/Q accession.** It uses
`^[A-NR-Z0-9][A-Z0-9]{5,9}$`, which is the first alternative of the official UniProt
regex with the second one dropped. `[A-NR-Z]` excludes O, P and Q upstream precisely
*because* the official pattern handles them in a separate branch
(`[OPQ][0-9][A-Z0-9]{3}[0-9]`) that gate0 does not carry. Affected:

| accession | protein | |
|---|---|---|
| `P28223` | 5-HT2A | already a node: `graph/receptors/5ht2a.md` |
| `P14416` | D2 | |
| `P08908` | 5-HT1A | |
| `Q13639` | 5-HT4 | |

So no receptor edge in this project can currently be grounded on UniProt.

**Not patched here.** `CLAUDE.md` constraint 6 versions gate rules, and the repo's own
discipline requires a fixture in `evaluation/gates/fixtures/graph_bad/` plus a line in
`expected_bad.txt` or the self-test cannot see the rule. Patching locally would also
mean this arm passes a gate upstream CI fails, which is worse than the bug. `resolve.mjs`
verifies such accessions honestly and `tools.mjs` refuses to *write* them, with the
reason — so the mismatch costs no requests to discover.

**FIXED (schema_version 2, 2026-08-26) — two gaps the first two runs exposed.** Both were
found the same way: the system produced a schema-valid edge that the docs say should be
impossible. Both are now enforced by `gate0_schema.py`, with fixtures in
`evaluation/gates/fixtures/graph_bad/` and lines in `expected_bad.txt`.

*The reasoning step is a link.* `EPISTEMICS.md` §1 says a T1 RCT plus one reasoning step "is no
longer T1", but rule 3's formula is `min()` over `derivation_path` — and the reasoning step is
not an edge, so it contributed nothing to the minimum. Any unevidenced inference silently
inherited its input's tier, defeating `CLAUDE.md` constraint 1 through a gap in its own
enforcement. New field `reasoning_grounding` carries identifiers evidencing *the inference*, as
distinct from `grounding`, which evidences *the observation*; empty means the step is mechanistic
plausibility, which is T5 and becomes the weakest link. `E-000004` retiered T1 → T5.

*`SILENT` polarity.* `SUPPORTS / CONTRADICTS / NULL_RESULT / MIXED` had no way to say "this source
does not bear on this claim" — which is most of what a Skeptic legitimately produces. The Skeptic
run filed a scope limitation as `NULL_RESULT`, so "no one looked" would have propagated as "it was
tried and failed". `SILENT` requires a resolvable identifier, a `scope_note` naming the unaddressed
endpoint, and `epistemic: OBSERVED`; a `derivation_path` may not reference one. `E-000006`
repolarised.

Also enforced: `reasoning_step` may not be the literal string `"null"`. A model filling an optional
field commonly sends those four characters, presence then satisfies the old check, and the field
looks answered while carrying nothing. `tools.mjs` coerces it to null before writing, so both
layers hold.

**`test_gate0.sh` reported every rule as broken because it could not find Python.** It resolved
the interpreter with `command -v python3 || command -v python`. On Windows, `python3` exists as an
App Execution Alias in `WindowsApps/` that is not an interpreter — it prints "Python was not found"
and exits non-zero. Gate 0 therefore never ran, and all 21 expected rules reported as "no longer
fires", which looks exactly like a catastrophic schema regression. Now probes each candidate by
executing it. Same fix applied to `test_gate_privacy.sh`.

**Europe PMC 504s on a descriptive `User-Agent`** and returns 200 for the identical URL
without one (48 s → 504 with, 19 s → 200 without). Worth stating because of how it
failed: a 504 is indistinguishable from "no results" to a caller checking only `ok`,
and the first self-test reported "no hits" for a query with 664 of them.

**EBI is not reliable enough to be a single point of failure.** It served nginx 503s
for minutes on 2026-08-26 while NCBI stayed up. `searchLiterature` therefore tries
Europe PMC, falls back to PubMed, and on total failure returns an explicit refusal
telling the model this is a **tool failure, not a finding** — because a Skeptic that
concludes "no contradicting literature exists" because a host was down has produced
exactly the false-confidence output this project exists to prevent.

---

## Running it

```bash
node lab/selftest.mjs                                                    # 20 checks, 0 Ox requests
node lab/worker.mjs --role grounder --task lab/tasks/<t>.json --steps 12
node lab/worker.mjs --role skeptic  --task lab/tasks/<t>.json --dry      # full loop, no writes
python evaluation/gates/gate0_schema.py --graph graph                    # the gate itself
```

Each run creates a branch `lab/<role>/<task-id>`, writes a record to `agents/runs/`,
and prints the diff command. Nothing merges itself.

`--dry` runs the whole model loop and writes nothing. It still spends requests.

### Roles

`ORCHESTRATION.md` lists twelve. Four have written contracts — grounder, scientist,
skeptic, statistician — and `worker.mjs` refuses to run a role whose contract does not
exist rather than improvising one. Writing the remaining contracts is the cheapest way
to widen this arm, and it costs no requests.

### Concurrency

Start at **3–4 parallel**, not twenty. Two workers may run together when their declared
node/edge sets do not intersect — scheduling is arithmetic, not a model decision.
Ox supports `response_format` but **not** JSON-schema enforcement and **not** `seed`,
so nothing it emits may be relied on for safety.
