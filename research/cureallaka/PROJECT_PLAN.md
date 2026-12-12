# Akathisia Treatment Discovery — Tooling & Project Plan

*Drafted 2026-08-18, revised same day after scope check: full rigorous build (4–7 months) is
out of coverage; priority is a fast, real v0 with a public-facing website. Rigorous hardening
moves to Track B, paced separately.*

---

## 1. Recommendation, in one paragraph

Two tracks, not one. **Track A (days, do this first):** an LLM-extraction pipeline (no training,
no annotation bottleneck) over a bounded high-signal subset of your data, feeding a minimal but
real website. **Track B (add-on, unpaced):** the rigorous version from the original spec —
fine-tuned NER/relation models, the full temporal phenotype classifier, gates 1/4/5/6/7 — layered
in later, whenever there's bandwidth, without blocking v0. Build both in **Claude Code**, locally
(see §2 for why); use Cowork for adjacent research/writing work. Details below; §7 and §8 are new
and answer your actual questions this round.

---

## 2. Claude Code vs. Cowork, for this specific project

Both run on the same underlying agent architecture — Anthropic's own docs confirm Cowork "uses
the same agentic architecture that powers Claude Code." The difference that matters here is
*where the compute runs and what it can touch*, not raw capability.

| | Claude Code | Cowork — cloud session (e.g. this conversation) | Cowork — local session |
|---|---|---|---|
| Where compute runs | Your machine | Ephemeral, isolated Anthropic-hosted VM | Your machine |
| File access | Direct, permission-gated access to whatever you point it at | Only folders you explicitly grant, through a bridge | Direct, like Code |
| Moving files back to your disk | N/A — it's already your filesystem | Read: generous (100s of MB). **Write-back capped at 20MB/file, 100MB/call** in this session's bridge | N/A |
| Persistence | Lives in your repo + git history | Session state is cloud-side; local changes only exist once explicitly committed back | Lives in your repo + git history |
| Best fit here | The extraction pipeline, the website, anything touching raw data | Research, drafting, file wrangling, status checks from any device | Similar role to Code, GUI instead of terminal |
| Anthropic's own guidance | Permission-gated by default; Plan Mode for read-only passes | Explicitly recommends *against* granting it access to sensitive personal-health data | Not addressed in what I found — treat like Code |

Two reasons this still tips toward Code, specific to this project: your raw files (177MB
Facebook, 90MB Reddit) are already bigger than the bridge can write back, and the data is
patient mental-health disclosures — Anthropic's own Cowork safety guidance says not to route
that through cloud sessions casually. Use Cowork for the parts that don't need raw data.

**Sources:** [Claude Cowork vs Claude Code — DataCamp](https://www.datacamp.com/blog/claude-cowork-vs-claude-code) · [Cowork overview — Anthropic docs](https://claude.com/docs/cowork/overview) · [Use Claude Cowork safely — Anthropic support](https://support.claude.com/en/articles/13364135-use-claude-cowork-safely)

---

## 3. On "harness" plurality — Kimi, Codex, MCP-combination

Skip multi-harness combination for now — real concept, no payoff yet at this stage, and it
actively works against the "fast" goal by adding coordination overhead. Your spec's own Agent
A/B/C-over-MCP design is the legitimate multi-agent-via-MCP use case here; that's a product
decision already made, separate from which coding tool builds it. Full reasoning and sources
in the version of this doc from earlier today — unchanged by this revision.

---

## 4. Repo structure

```
cure/
├── README.md
├── CLAUDE.md
├── PROJECT_PLAN.md
├── docs/                          # PUBLIC-SAFE docs only — see §8 before anything goes in here
│   ├── akathisia_project_full_spec.md
│   └── METHODOLOGY.md             # new — plain-language writeup of how extraction + tiering work
├── private/                       # gitignored, local-only, never public
│   └── openevidence_raw/
├── data/
│   ├── raw/                       # gitignored — untouched scrapes
│   ├── processed/                 # cleaned, normalized, deduplicated
│   └── manifest.md
├── literature/
├── evidence_tiers/
│   └── tiers.csv                  # T1–T5 reference table — public, it's just citations
├── pipeline/
│   ├── extract/                   # Track A: LLM-extraction prompts + scripts
│   ├── aggregate/                 # signal table builder, denominators, confounder tags
│   └── trained_models/            # Track B: NER/relation/phenotype models, once built
├── signals_public/                # versioned AGGREGATE exports only — no verbatim text, no IDs
├── website/
│   ├── backend/
│   └── frontend/
├── evaluation/
│   └── gates/                     # gate 2 & 3 scripts now; 1/4/5/6/7 added in Track B
└── deferred/
    ├── patents/
    └── legal/
```

---

## 5. Before writing any code

  repo to a plain local path (`<work>`) before starting, it causes real git/build friction.
- `git init`; `.gitignore` for `data/raw/**`, `private/**`, and anything binary/huge.
- Decide the extraction model now (§7 has a concrete recommendation + cost estimate) — this
  replaces the "decide compute plan for training" line from the original version of this doc,
  since Track A doesn't need GPU training to start.

---

## 6. Migrating what's already in the folder


---

## 7. Track A — Fast path to a real v0 (days, not months)

> **Unit-of-analysis note (2026-08-19).** The schema below is *post-level* and predates
> `docs/EXTRACTION.md`, which reconciles this section with the spec (§6.1): the unit that
> gets aggregated and released is the **user profile**; per-post rows are the
> within-document intermediate that the chunked pass emits and the merge pass folds into
> profiles, retained as a claim ledger for indexing and QA (`docs/EXTRACTION.md` §5).
> Build extraction against `docs/EXTRACTION.md`; read this section for the Track A
> framing, the gates, and the cost logic.

The lever that makes "days" realistic: skip training custom NER/relation-extraction models
(that's the multi-week annotation bottleneck). Use a capable LLM directly as the extractor,
with a schema that encodes your spec's hard constraints, run over a **bounded subset first**,
not the whole corpus. Same epistemic discipline, different infrastructure.

### What doesn't change
Denominators, tier-vs-frequency separation, confounder tagging, and "don't guess acute/tardive"
still apply — they're enforced through the extraction prompt/schema instead of through trained-
model validation. The website must say "early-stage automated extraction, not clinical
guidance" prominently — *more* important here than in the hardened version, precisely because
you're skipping the human validation gates for now.

### Extraction schema (starting point — iterate against real posts on day 1)

```json
{
  "post_id": "string",
  "extractable": true,
  "interventions": [
    {
      "name_raw": "mag glycinate",
      "name_normalized": "magnesium glycinate",
      "dose": "400mg | not_stated",
      "outcome_class": "resolved | significantly_improved | partially_improved | no_effect | worsened | intolerable_side_effect | unclear_mixed",
      "causative_agent": "aripiprazole | not_stated",
      "causative_agent_status": "ongoing | tapering | stopped | not_stated",
      "acute_tardive_signal": "improved_on_dechallenge | worsened_on_dechallenge | not_stated",
      "confounded_by_dechallenge": false,
      "conditional_note": "e.g. helped only after propranolol added, or null"
    }
  ]
}
```
Instruction to the model alongside this schema: extract only what's explicitly stated; every
"not_stated" field must actually be unstated in the text, never inferred from tone or sentiment;
if the post has no extractable intervention, return `"extractable": false` and stop.

### Which gates apply now vs. later
Gates 2 and 3 from your spec are cheap, fast, and don't need the annotation infrastructure —
run them as soon as you have an aggregated table:
- **Gate 2 (known-positive):** does propranolol, mirtazapine, benzodiazepines, and B6 rank
  among the top candidates?
- **Gate 3 (known-negative, the sharp one):** do anticholinergics *fail* to show up as
  effective? If they rank high, the extraction is measuring what patients were prescribed, not
  what worked — fix the prompt before doing anything else.

Gates 1, 4, 5, 6, 7 (annotation benchmark, phenotype adjudication, negative-control exposure,
external concordance, ablation) need the slower infrastructure — those are Track B.

### Rough day-by-day
| Day | What | 
|---|---|
| 0 (half day) | Repo setup, data loading/parsing, pick the high-signal subset — reuse the ~5% keyword-dense-post scan your own `akathisia_ml_project.md` already describes (~500 posts + their comment threads) |
| 1 | Build and hand-check the extraction prompt/schema against ~30–50 posts before running it at scale |
| 2 | Run batch extraction over the subset; build the aggregation script (group by normalized intervention, compute denominators, tag confounders) in parallel |
| 4–5 | Minimal website: search/browse table (intervention, counts by outcome class, tier, one-line mechanism note), disclaimer banner, methodology page; deploy |
| 6–7 (buffer) | Polish, decide whether to scale extraction to the full corpus, write the GitHub README |

### Cost, roughly
Structured extraction is a good fit for a cheap/fast model, not your best reasoning model —
save the frontier model for spot-checks. Using Claude Haiku 4.5 through the **Batch API**
(async, 50% off: $0.50/MTok in, $2.50/MTok out) — rough order of magnitude, not a quote:
- **Subset pass (~500 posts + comment threads, ~5–8K text units):** roughly **$5–15**
- **Full corpus (both platforms, ~50–100K text units):** roughly **$50–150**

Website hosting and your own iteration time aren't included, but the extraction step itself is
not the budget-limiting factor here — your time steering/reviewing it is.

**Source:** [Claude Platform pricing docs](https://platform.claude.com/docs/en/about-claude/pricing)

---

## 8. What the GitHub repo is actually about

**Proposed description:** *"Open pipeline that extracts and evidence-tiers patient-reported
akathisia treatment signals from online communities, cross-referenced against the published
literature. Ships methodology and aggregate findings — not raw patient data."*
Name ideas: `akathisia-signals`, `akathisia-treatment-atlas`, or just keep `cure` — no strong
opinion, pick what you'd want to see cited.

**Goes in the public repo:**
- `pipeline/` — extraction prompts/scripts, aggregation logic (code only, no data)
- `website/` — frontend + backend
- `evidence_tiers/tiers.csv` — static literature-derived reference table (it's citations, fine to publish)
- `docs/METHODOLOGY.md` — plain-language explanation of how extraction and tiering work, and the
  hard constraints from `CLAUDE.md` (this is good for credibility — it's the difference between
  "here's a rigorous open pipeline" and "here's an unaccountable black box scoring drugs")
- `signals_public/` — versioned exports of **aggregates only**: intervention name, tier,
  positive/negative/indeterminate counts. Never verbatim post text, never usernames/IDs/URLs.

**Never goes in the public repo (or arguably any git history at all):**
- `data/raw/` — the actual scraped posts/comments
- Anything with author names, IDs, or URLs attached
- Verbatim quotes on the *website* either, even pseudonymized — paraphrase or use aggregate
  stats instead. Forum text is often re-identifiable even without a name attached.

**Before flipping anything public — website or repo — a short checklist, not a blocker to
starting the build:**
1. Confirm whether a Facebook support group is a public or closed/private Facebook group.
   Scraping-and-republishing-in-aggregate is a materially different question for each, and it's
   the one thing here that's genuinely a "you, not me" call — I'd rather flag it than guess.
2. Start the GitHub repo **private**. Costs nothing, trivial to flip public once (1) is settled
   and the quote-scrubbing above is actually in place, not just planned.
3. This is the same principle your own spec already applies to the eventual public MCP server
   (§11.3) — serve structured aggregates, not raw patient text. Nothing new to design, just
   apply it from day one instead of at Phase 4.

**Case observations lane (added 2026-08-21, maintainer sign-off).** Alongside the aggregate
tables, the website carries a "notable observations" section surfacing qualitatively
rich n=1–5 findings as explicitly hypothesis-generating case reports. Constraint 7
governs the aggregate tables' signal framing, not this lane — but the lane has its own
rules, and they are not softer:

- **Eligibility is structural, never outcome-driven.** An observation qualifies through
  features of its evidence shape, not because its outcome is exciting: (a) a
  dechallenge/rechallenge-anchored response inside one user's timeline; (b) independent
  replication — 2–5 users in *different threads* (five users in one thread after one
  advocate's suggestion is one observation chain, not five); (c) a well-documented
  timeline (`qualifies_trajectory`); (d) window/wave anomalies. Selecting "the stories
  that sound most compelling" is the confirmation-bias engine `DISCOVERY_LAB.md` §6
  warns about, applied to the public surface. Criteria are versioned (constraint 6);
  selection runs criteria-first, then human review.
- **Framing:** every entry is labelled "hypothesis-generating observation, n=X", is
  displayed *with* the full four-class aggregate table for that intervention beside it
  (a promising n=3 sits next to "41 tried / 12 no effect / 9 worsened"), is never
  ranked, and carries T4 like everything corpus-derived. Anonymous thread-scoped
  identities are eligible for single-observation entries; no longitudinal claims from
  them.
- **Privacy — the sharp edge.** n≤5 entries are the most re-identifying content the
  site could carry. Structured fields only (intervention, dose if stated, timeline
  shape, dechallenge direction, outcome class) — no narrative retelling, no
  biographical detail (age, location, occupation, family, named clinicians or
  facilities), no verbatim text. The privacy gate is a precondition; a human
  re-identification read of every entry is the sign-off, because a faithful paraphrase
  of an n=1 story can still be re-identifying.
- **Graph mechanics:** each entry is an `observations/` node with `corpus_ref`
  grounding, flagged `case_observation: true` with the criteria version that admitted
  it. The lane is a filtered view over `graph/`, not editorial content beside it.

**Three audiences, one graph.** The public build serves three distinct consumers, not two:
patients (community vocabulary in, phenotype-aware intake, evidence tags that always show
denominators), researchers/clinicians (filterable views, exportable aggregates, denominator
reporting throughout), and machines (the public MCP server exposing the same filtered
aggregates programmatically). Intake and search speak community vocabulary, SEO surfaces
speak clinical vocabulary — the gap between the two is measured and directional
(`docs/VERNACULAR.md` §6).

I'm not a lawyer and this isn't legal advice — just flagging where the actual risk sits so it
doesn't get skipped in the rush to ship something fast.

---

## 9. Track B — hardening (add-on, whenever there's bandwidth)

Everything from the original phased plan still applies, it just doesn't gate v0:

| Phase | Scope | 
|---|---|
| Fine-tuned NER/relation/outcome models | Replace prompt-based extraction with trained models on an annotated gold set, once you know (from v0) which entities/edge cases actually matter |
| Full temporal phenotype classifier | 3-pass annotation + adjudication + κ reporting, per spec §6 |
| Gates 1, 4, 5, 7 | Annotation benchmark, phenotype adjudication, negative-control exposure, ablation |
| Reddit + full-corpus integration | Once v0's approach is validated on the subset |
| Gate 6 + real public launch | External concordance check before calling it more than "early-stage" |

No timeline attached on purpose — this is genuinely pace-it-yourself work, not something to
commit hours you don't have to.

---

## 10. Risks worth keeping in view

1. **The extraction prompt is doing the epistemic work the annotation pipeline would otherwise
   do.** Spend real time on it in Day 1 (§7) — this is the one place cutting corners actually
   costs you credibility later, not just speed now.
2. **Parameter-versioning discipline (spec §4.1) is cheap to build in at Day 0, expensive to
   retrofit.** Git commits + a versioned params file gets you this for free if set up now.
3. **The privacy check in §8 is a "you" decision, not a "how fast can the agent work" one.**
   Everything else in this plan can move at whatever speed you want; that one can't be rushed
   past.
4. **Expect failures in data transformation, not method selection.** Published post-mortems
   of comparable multi-agent systems put ~46% of failures in data transformation and ~21%
   in code (`docs/LESSONS.md` §4) — allocate review effort to the extraction layer, not to
   the graph or orchestration.

---

## 11. Immediate next actions

Done as of 2026-08-19: repo is a synced clone with CI green (Gate 0 + privacy gate); raw
scrapes live under `data/raw/` and are documented in `data/manifest.md`; the extraction
architecture is settled in `docs/EXTRACTION.md` (user-level — see the §7 note); the first
full-corpus parse is measured and recorded in the manifest.

1. **Settle the two blocking decisions** (both yours, not the pipeline's). One remains:
   whether the source Facebook group is public or closed (§8) — it gates shipping, not
   extraction. The second is **settled (signed off 2026-08-21)**: constraint 7 counts
   distinct named users with outcome-stated reports, anonymous identities never count
   toward the threshold, and the `UNDERPOWERED` lane is approved as the below-threshold
   reporting state — see the revised constraint 7 wording in `CLAUDE.md`.
2. Build step 0 (`docs/EXTRACTION.md` §2) — no LLM, no cost; emits pseudonymized user docs.
3. Hand-check the profile prompt on ~20 users before any batch run; version it (constraint 6).
4. Batch-extract profiles over the Track A subset; build aggregation with denominators.
5. Run Gates 2 & 3 the moment the aggregate table exists — fastest real signal on whether
   the whole approach works.
6. Build the grounding resolvers before any Lab pass runs (`DISCOVERY_LAB.md` §7 item 4).
7. v0 website after Gates 2/3 behave; privacy gate plus a human read before anything ships.

---

## 12. Ranked build targets (feasibility × impact)

From the Aug-18 design sessions: ten candidate projects, ordered by (probability of
successful personal execution) × (impact if completed). Targets 1–3 are the core — 1 is
the foundation everything else consumes, 2 is the highest-impact finding, 3 is the most
immediately useful to patients. Nothing here reorders the evidence rules: corpus-derived
signals are T4 regardless of volume (CLAUDE.md 5, 9).

1. **Structured longitudinal case extraction** — `docs/EXTRACTION.md`. Unlocks everything
   below. ~A weekend plus $15–40 of API cost.
2. **Recovery trajectory clustering** — first empirical prognosis data for protracted
   akathisia (survival analysis / time-series clustering over profile timelines).
3. **Window/wave quantitative characterization** — a phenomenon discussed in thousands of
   posts and zero publications; `timeline[].state` in the profile schema exists for this.
4. **Drug-stratified symptom phenotyping** — is "akathisia" one condition or several
   sharing a name?
5. **Patient-reported intervention effectiveness ranking** — with denominators, always.
   Context: the published RCT base totals 15 trials / 492 participants (19 / 661 in the
   2026 update; spec §1) — the corpus is larger than the trial literature, which makes it
   the primary *observational* evidence base without ever out-tiering a trial.
6. **Vernacular-to-mechanism ontology** — `docs/VERNACULAR.md` §1 is the seed; every
   mapping stays SPECULATIVE until grounded as an edge.
7. **Pharmacovigilance signal amplification** — corpus → FAERS cross-reference, run as
   claim-ledger existence queries (`docs/EXTRACTION.md` §5); fluoroquinolones are the
   obvious first candidate for an underreported signal.
8. **Cross-platform corpus expansion** — r/Akathisia as an independent second population
   for replication, not pooled (different demographics, different drug mix).
9. **Automated literature monitoring** — the watch queries of `docs/BACKLOG.md` §6, once
   the grounding resolvers exist. Infrastructure, not a finding.
10. **Open anonymized research registry** — requires the privacy gate plus human review far
    beyond it, and consent/IRB thinking; deliberately last.
