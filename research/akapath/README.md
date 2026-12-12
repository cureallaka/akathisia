# akapath

An autonomous generator for **experimental akathisia alleviation pathways**. Many agents run in
parallel, each sweeping one slice of mechanism space, writing structured JSON records into
`pathways/`. Every record is rated against four distinct akathisia phenotypes, scored by
deterministic code, citation-checked against PubMed, and cross-linked into a browsable brain map.

> **Research hypothesis-generation. Not medical advice.** Nothing here is a recommendation to
> start, stop or change a medication. Every mechanism originates as model recall with no live
> literature retrieval — citations are verified, reasoning is not. Read
> [the grounding section](AGENTS.md#grounding-read-this-before-trusting-anything) before
> trusting any output.

---

## Quick start

```bash
npm run doctor
```

Must be green before anything else. It self-tests the scorer against the worked examples in
`docs/SCORING.md`, self-tests the validator against known-bad records, checks that the Pass C
harness resolves its run directories, and checks that the configured model is available on the
configured provider (`AKAPATH_MODEL` on `AKAPATH_PROVIDER`) and that PubMed is reachable. Both
checks are read-only: no model call is made. No dependencies to install — everything is stdlib
Node ≥ 20.

```bash
npm run generate -- --priority 1 --per-domain 8
```

Then:

```bash
npm run verify      # PubMed citation check + rescore  (free, no LLM request)
npm run review      # one big pass: clusters, contradictions, gaps
npm run brainmap    # graph/brainmap.html
npm run report      # docs/FINDINGS.md
```

---

## What makes this different from "ask a model for a list"

**Four phenotypes, four ratings, one mechanism.** Acute, tardive, withdrawal and chronic
akathisia respond to opposite things — anticholinergics help the first and classically worsen the
second. Every pathway is rated against all four separately, so that asymmetry survives instead of
averaging to a meaningless zero. The rubric is [`docs/PHENOTYPES.md`](docs/PHENOTYPES.md).

**Breadth beats intensity, by construction.** A mechanism helping all four phenotypes at `+3`
outranks one helping two at `+5` — `66.5` against `32.1`. A single `-3` costs more than several
`+3`s earn. That is the ranking behaviour the project exists to produce, and it is enforced
arithmetically in [`docs/SCORING.md`](docs/SCORING.md), not left to a model's discretion.

**The model never writes a score.** Agents supply raw judgements; `tools/lib/score.mjs` computes
every number. This is what makes records from different agents and different days comparable, and
it means a rubric change is `npm run score`, not a regeneration.

**Two rankings, not one.** `translational_readiness` = broad *and* already evidenced.
`discovery_value` = broad and *un*-evidenced. Evidence deliberately does not discount the headline
`composite`, because if it did, VMAT2 inhibition would sit on top forever and every novel
mechanism would sink beneath it — which is exactly the search this project exists to avoid.

**Citations are mechanically verified.** Generators have no web access, so fabricated PMIDs are
the likeliest way this corpus rots. `npm run verify` checks every one against PubMed E-utilities
and excludes failures from `evidence_strength`. A hallucinated RCT cannot lift a ranking, and the
measured hallucination rate is printed every run.

**Citations are design-audited too** (2026-09-21). Existence is not design: a hypothesis essay
can carry a trial-adjacent tier. Every verified citation now also carries its MEDLINE
publication types and a derived `design_class` ceiling — a Review, Editorial, Comment or Letter
cannot support a trial-adjacent label, and papers indexed only as `Journal Article` resolve
`unresolved` rather than asserting a design they never stated. The first audit found **5 of the
20 verified citations overstated** (true rate bounded 5/20–13/20; 8 unresolved) and 4 evidence
entries were corrected through the scorer: the then-top translational record fell from
translational_readiness **39.9 (rank #1) to 2.3 (rank #13)**. See
`runs/PUBTYPE-AUDIT-2026-09-21.md` and `docs/SCORING.md`, "Design class".

**Backfilled candidates are measured, not trusted** (2026-09-21). The 1,571 akagrid
dense-retrieval attachments remain unscored pending human promotion; a seeded n=40 audit of
their precision reads **22.5% strict** (9/40 "supports", Wilson 95% CI [12.3%, 37.5%], 27.5%
lenient) — the retriever reproduces the experimental paradigm and loses the molecule. The
adjudication was made by a language model of the same family as the corpus's generators, so
`runs/BACKFILL-PRECISION-2026-09-21.md` is a promotion *sheet* for a human, not a promotion.
**Promotions: zero.**

**Agents always see the folder.** A compact census of everything already written is injected into
every generator prompt, so workers enrich existing records instead of duplicating them. There is
no separate dedup pass because there is nothing to deduplicate.

---

## Citation backfill with OpenEvidence (`npm run cite-oe`)

`cite-backfill` fed claim prose to a title-oriented PubMed matcher and was measured useless
(0/16 recall at k=8; its 0.65 gate rejected the true paper 10/10 — see
`runs/cite-recall-control-results.json`). It is kept as the honest record of that negative
result. `cite-oe` is the replacement retrieval pass: one OpenEvidence ask per **pathway** (the
highest-tier unsupported entry — the only one that can move a score), gated twice before
anything is written:

- **Gate 1 — existence (mechanical):** the returned PMID must exist in PubMed and OE's title
  must match the real title via the same 0.5 containment check `verify.mjs` applies to
  agent-emitted PMIDs; Crossref must have validated the citation. Failures are dropped.
- **Gate 2 — relevance (structural):** deliberately **no** lexical bar. OE returned the paper
  in answer to a question built from this exact claim — that retrieval judgement is the
  relevance evidence. Auditability replaces token overlap: the exact question and the OE
  article id are written into `source_note` so a human can reconstruct any attachment.

Attachments are written with `verification.state: "backfilled"`, which does **not** count
toward `evidence_strength` until promoted; `provenance.grounding` stays
`parametric_recall` (the record itself was still generated from recall) and the enrichment is
marked in `provenance.enriched_by`. `--promotion-preview` computes — without writing — what
would change if every backfilled citation were verified, so promotion stays a one-flag human
decision. Its measured recall against the corpus's own verified citations is
`runs/cite-oe-control-results.json` (3/10, against PubMed's 0/10 @k8 and 1/10 @k50 on the
identical controls): a better retriever, not an oracle. OE asks relay through one logged-in
browser tab and are serialised by hand; the script never fans them out.

---

## Layout

```
docs/PHENOTYPES.md     the rating rubric — an INPUT, not an output. Human-owned.
docs/SCORING.md        the composite formula, with worked examples doctor tests against
docs/BRAINMAP.md       reviewer output: clusters, convergence points, contradictions, gaps
docs/FINDINGS.md       deterministic corpus report
schema/                JSON schema + controlled vocabularies
frontier/domains.json  25 disjoint mechanism slices — the parallel work assignment
pathways/              one JSON per pathway. The corpus.
docs/BIOMARKERS.md     generated ledger of the corpus's biomarker mentions (co-mention ≠ validation)
graph/                 nodes.json, edges.json, brainmap.html
runs/                  run records, request ledger, raw model replies
census.json            what every agent sees before writing
EXPORT.json            wing-export/v1: the only files another wing should import from here
```

`EXPORT.json` is the import surface. It lists each shareable artifact with the sha256 of its bytes,
so a consumer can verify what it read; regenerate and check it with `node tools/export-manifest.mjs`.

---

## How the parallelism works

`frontier/domains.json` splits mechanism space into 25 disjoint slices — dopamine receptor,
presynaptic dopamine, adenosinergic, GABAergic, mitochondrial, neuroinflammatory,
pharmacokinetic/deprescribing, and so on. One worker per domain, `--concurrency` at a time.

Because the slices are disjoint *and* every worker sees the same census, collisions are rare. When
one happens anyway, three things catch it: an atomic lock file (`wx` create) makes claiming a slug
race-free, an alias-normalised collision check downgrades a duplicate create into an enrichment,
and the reviewer catches semantic duplicates that survived both.

One domain sweep is **one request** returning 6–14 complete records. The whole frontier costs
~25 requests. That shape is deliberate — see below.

---

## Budget model

The default is `z-ai/glm-5.3-flash` on OpenRouter (`AKAPATH_PROVIDER=openrouter`,
`OPENROUTER_API_KEY`), which is **metered but cheap** — roughly $0.02 per domain sweep, $0.05 per
whole-corpus review — with a 1,310,720-token context. `stealth/ox-alpha`, the free per-token model
this section used to describe, is gone; `AGENTS.md` "Budget" is the authority on provider choice.
Two counters exist: `runs/ledger.json` (gitignored, daily-reset) is the throttle and reserves
*before* each call; `runs/spend-ledger.jsonl` (tracked, append-only) records one line per
*completed* call — tokens and the provider-reported cost when the provider sends one, `null`
never `0` otherwise. Spend before 2026-09-23 is not recoverable from disk: the run records
carry request counts only, no per-call tokens or cost.

This inverts the intuitive design. Many chatty agents would burn the day in an hour; the arbitrage
is the 1M context window — few requests, each enormous. Keep `max_tokens` high: a small cap does
not truncate the answer, it **deletes** it (the reasoning field eats the budget and the call
returns `200 OK` with `content: null`, costing a request and returning nothing).

The model is a shared free pool, so `429 upstream_provider_shared_pool` is routine and is **not an
error**. The client refunds the ledger slot and waits it out, printing `[paused]` with a running
total. Let it sit — pool saturation is a wait, not a failure.

| Variable | Default | Purpose |
|---|---|---|
| `AKAPATH_MODEL` | `z-ai/glm-5.3-flash` | Model id. Namespaced for OpenRouter; B.AI serves the same model under the bare id `glm-5.3-flash` |
| `AKAPATH_PROVIDER` | `openrouter` | Gateway; `bai` also selectable |
| `AKAPATH_RPD` / `AKAPATH_RPM` | `1000` / `18` | Ledger limits |
| `AKAPATH_CONCURRENCY` | `3` | Parallel domain workers |
| `AKAPATH_MAX_TOKENS` | `100000` | Per-call output budget |
| `AKAPATH_MAX_WAIT_MIN` | `0` (forever) | Give up after this long rate-limited |

---

## Containment

Generation is a **script**, not an autonomous agent: it calls the model for judgement and writes
files itself, only ever under `pathways/`. The longest-running, least-supervised part of the
project therefore has no filesystem autonomy at all — the "DeepSeek Harness escaped its workspace"
failure mode does not apply to it. The harness is used for the reviewer pass, under its own
`workspace-write` sandbox. Full detail in [AGENTS.md](AGENTS.md#containment).

---

## Adding to the map later

Pathways are enriched, not rewritten. Point a run at a domain again and workers will emit patches
against existing records — a new intervention, an interaction edge, a corrected rating — which
merge additively and bump `provenance.revision`. Nothing an earlier run wrote is silently lost.

To widen the search, add a slice to `frontier/domains.json`. To change how ratings are weighed,
edit `docs/SCORING.md` and `tools/lib/score.mjs` together, then `npm run doctor && npm run score`.
