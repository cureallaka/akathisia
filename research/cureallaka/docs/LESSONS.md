# Lessons and Known Failure Modes

Empirical findings from the project's own prior experiments and reviews. These are the
reasons behind design decisions that would otherwise look arbitrary. Nothing here is
hypothetical; each section records something that actually happened or was actually
verified.

---

## 1. The fine-tuning experiment: why the LLM is the parser, not the model

**What was done.** Mistral-7B-v0.3, LoRA via SFTTrainer/Unsloth, 60 steps, lr 2e-4, on
~1,000 raw posts from the Facebook group. Every training line shared one static system
message ("You are an active member of a Facebook support group") and one
static user prompt, with raw scraped posts (structural tokens included) as the assistant
turns.

**What happened.** Complete instruction collapse. Every input — greetings, technical
requests, out-of-distribution adversarial prompts — produced multi-paragraph trauma
narratives in the group's voice. Removing the system message changed nothing; explicitly
forbidding the structural tokens changed nothing. A prompt asking for a post about
"waking up feeling normal" produced a suffering narrative. The model had learned one
rule: *when text begins, continue the group's internal narrative.* It reproduced the
community's social choreography — call-and-response, competitive suffering escalation,
medication-blame loops, despair→hope→relapse cadence — and its folk pharmacology,
without distinguishing iatrogenic signal from attribution error.

**Why it matters here.**

- Sixty steps of SFT on narrow, emotionally dense, single-domain text overwrote
  instruction-following in a 7B model. The corpus is a semantic gravity well **as training
  data**. The correct architecture — the one this repo implements — is LLM-as-extractor
  over the corpus, never LLM-trained-on-the-corpus.
- **The real-names problem is not optional.** The tuned model generated novel text
  attributed to named, real members of a vulnerable population. That risk generalizes
  beyond fine-tuning to any artifact derived from the raw corpus, which is why
  pseudonymization happens at step 0 of extraction (`docs/EXTRACTION.md` §2), not at
  publication time.
- Two smaller artifacts worth remembering: the static prompt across all examples
  prevented any post-type differentiation, and the preprocessing `clean_text` stripped
  all non-ASCII — destroying emoji that carry meaning in this corpus.

## 2. OpenEvidence as a data source: assessed and declined

The original spec (§2.2) lists "OE-generated QA pairs" as a planned literature backbone.
Assessment findings: OE is itself a RAG product over licensed publisher content; its API
is gated/enterprise; using its outputs as fine-tuning data is off-limits, and
redistributing them as RAG documents is a licensing gray zone.

**Decision:** the literature layer builds against PubMed/PMC (open) and independently
licensed sources. OE remains what it has actually been useful as — a manual adversarial
probing tool for stress-testing designs and querying adjacencies — not a bulk data
source. The spec's §2.2 entry stands as history, superseded by this note.

## 3. Tardive-framing bias in the literature layer

Every major model and retrieval product consistently conflates acute and tardive
akathisia, because tardive dominates the published corpus. The statistical association
models learn — akathisia → movement disorder → DA supersensitivity → dopamine agonism
worsens — applies the wrong mechanism to the acute form. The same bias is embedded in the
literature Agent B retrieves from.

**Consequence:** Passes B (Ground) and C (Falsify) include an explicit check for
tardive-framework reasoning applied to an acute-phenotype signal. Constraint 3 (CLAUDE.md)
covers classification of patient data; this item covers the *annotation* side, which
constraint 3 alone does not reach.

## 4. Where agentic pipelines actually fail

Published post-mortems of comparable multi-agent analysis systems attribute ~46% of
failures to data transformation and ~21% to code errors — not to wrong method selection.
Expect the extraction layer (identity linkage, schema fidelity, normalization) to be the
bottleneck and allocate review effort there. The graph and orchestration layers are not
where this project will silently go wrong.

## 5. Tool grounding beats model scale

External validation for the architecture's core bet: in published MCP-based biomedical
systems, a small model with structured tool access outperformed much larger models
without it (a 20B model at 94% vs 41% unaided on the same tasks), and retrieval-grounded
citation accuracy reached human-expert level while ungrounded frontier models hallucinated
the majority of citations. The grounding resolvers (`DISCOVERY_LAB.md` §7 item 4) are
therefore not plumbing to defer — they are the difference between the Grounder role
existing and being an LLM asserting that identifiers resolve.

## 6. The chain-of-custody failure (already encoded, recorded here for completeness)

A mechanism claim for a development-stage peptide traced: review → mini-review authored
by the developing company's managing director → two abandoned patents → no binding study
anywhere. Every link resolved; the claim was still ungrounded. This single case produced
the `source_class` ceilings, the `sponsor_conflict` modifier, and the Grounder's
chain-of-custody check (`docs/EPISTEMICS.md` §4, §7). Recorded so the rule's origin
survives context loss.

## 7. Coverage is a property of a directory, not of a run log

Working set v2's residual — the users Ox Alpha never reached under prompt v0.6.0 —
was first computed by unioning every `status: ok` `user_hash` across all v0.6.0 run
logs and subtracting that from the corpus. Two ways that was wrong, and the second
survived the first correction:

1. **mtime is not the run clock.** The obvious alternative — "any profile file newer
   than the launch" — is off by the UTC/local offset (a time-zone offset on this machine),
   which silently misclassified 131 Facebook users. Run logs carry `run_at_utc`;
   `os.path.getmtime` returns local time. Never compare them without converting.

2. **A run log records that a call succeeded, not where its output landed.** Six
   users were credited as covered because the *isolated validation* runs extracted
   them — into `validation_v060_fb/` and `validation_v060_rd/`, which exist precisely
   so that a validation pass cannot touch the working set. Their working-set profiles
   were still the anchorless v0.5.0 ones. The residual sets shipped six users short,
   and nothing errored: the miscount is invisible unless you check profile *content*
   against the directory you actually care about.

The rule that falls out: **compute coverage from the artifacts in the target
directory, and use run logs only to disambiguate what the artifacts cannot tell you.**
Here, a profile carrying schema-v0.5 anchors is definitive proof of v0.6.0 extraction;
a profile with no `causative_agents` cannot prove anything from content, and only there
does the run log get consulted — filtered to runs whose set file targets that
directory. The recount found exactly seven users, matching the content scan exactly.

Generalises past extraction: any "what is left to do" set derived from logs rather
than from the artifacts inherits every discrepancy between what a process reported and
what it wrote. Prefer the artifacts.

## 8. Status numbers in READMEs must be generated or dated (added 2026-09-21)

The 2026-09-21 independent program review found six artifacts across the program carrying
stale status — and the direction is consistent: they understate progress more often than
they inflate it. Concrete instance in this repo: `pipeline/extract/OX_WORKING_SET.md` kept
the mid-extraction 94.1%/58.4% anchor-bearing figures for weeks after commit `fce001a`
declared working set v2 complete at 11,795/11,795; `CLAUDE.md` marked
`phenotype_classifier/` as *(planned)* while its classifier had already run (fresh
`__pycache__` on disk). A stale number that hides progress still misroutes work — a reader
who trusts the 58% will re-plan extraction that is already done.

Rule: **a status number in a README or doc that is not generated by a command must carry a
date, and a status number that a later commit falsifies must be marked superseded the way
OX_WORKING_SET.md now is — not silently left to mislead.** Generated counts (a command's
output, checked in) beat both. The honest-limit corollary from §7 applies: prefer counting
the artifacts over describing the plan.

## 2026-09-21 — Provider route of the working set

Recorded here because the 2026-09-21 program review found this repo's extraction record and
the sibling's standing policy statement in tension, and only file/commit citations — no new
policy — are added. **What the sibling states, and when:** `aka/lab/README.md` §"What this
arm cannot do" (introduced at `aka@b934911`, 2026-08-26, "lab: document the arm, its limits,
and two upstream bugs"; unchanged at `aka@61fd83d`) states that on the aka machine
`data/raw/` and `data/processed/` are absent on purpose, that the provider's terms recorded
in that arm's AGENTS.md describe `stealth/ox-alpha` as anonymous with `is_moderated: false`
and — the load-bearing clause — that **the provider retains prompts and completions**, and
concludes: "Routing mental-health disclosures from a semi-closed support group through an
anonymous stealth operator violates `CLAUDE.md`'s data-handling rules. This is policy, not
caution." **What this repo records:** `pipeline/extract/OX_WORKING_SET.md` records a maintainer
decision dated 2026-08-25 making the full-corpus Ox Alpha extractions (Facebook 8,257 +
Reddit 3,538, prompts v0.5.0 → v0.6.0) the project's working dataset; its "Provenance —
RESOLVED 2026-08-26" paragraph identifies Ox Alpha as a Zhipu GLM-series model (weights
release announced); `akagrid/AGENTS.md` rule 10 (read at pinned `64b1e71`) states "Extraction
is closed. Working set v2 (11,795 users, prompt v0.6.0) completed 2026-08-27; the extractor
arm is confirmed as `z-ai/glm-5.3-flash`." **The tension is real:** the route the working
set actually took is the one the sibling's policy statement calls a violation — with one
temporal wrinkle: the policy statement (2026-08-26, commit `b934911`) postdates the maintainer
decision (2026-08-25) by one day. **What is known about what left the machine:** per this
repo's step-0 design (`CLAUDE.md` "Pseudonymize at step 0"; `docs/EXTRACTION.md` §2), the
corpus is pseudonymized at parse time — `user_hash` replaces every name, id, profile URL and
avatar before anything downstream sees it — so the documents routed to the provider were
pseudonymized working-set documents, not raw scrapes; per the provider terms as recorded in
`aka/lab/README.md`, what the provider retains is prompts and completions, under
`is_moderated: false`. What no record on either side states: whether any downstream
retention/derivative-model exposure has been revisited since the working set closed.
**Open question only the maintainer can answer:** was the 2026-08-25 decision taken with
`CLAUDE.md`'s data-handling constraint in view — i.e., is the 2026-08-26 aka policy
statement a restatement that was being violated, or a new policy for the sibling arm only?
The answer determines whether the working-set artifacts need an owner-level governance
disposition or whether the two records simply describe different arms. The aka arm's own
2026-09-21 governance note defers to this heading; nothing in either note changes policy.
