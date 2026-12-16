# Open contradictions

> Reviewer notes, not verdicts. Nothing here changes a rating, and nothing here is
> treatment guidance.

`tools/review.mjs` writes a `CONTRADICTION` note into a record's `review_notes` when two
records describe the same lever and rate it opposite ways. Nothing has tracked whether a
note was ever acted on, so a reader opening one record can't tell a live contradiction from
one that a direction rule settled months ago somewhere else.

`tools/open-contradictions.mjs` separates the two. A contradiction counts as settled when
the lever it names is governed by a direction-selection or family rule, the corpus's own way
of handling a sign that flips with state ([DIRECTION-RULES.md](DIRECTION-RULES.md)). The rest
are open, ranked by severity and then by how often the reviewer raised the same one, because
one raised on five separate nights is one the generator keeps walking into.

```
node tools/open-contradictions.mjs                 # the ranked list
node tools/open-contradictions.mjs --severity high
node tools/open-contradictions.mjs --slug vmat2-inhibition
```

**Run on 2026-12-16 over 1,225 records: 151 open (44 high, 85 medium, 22 low), 96 settled.**
The oldest open ones date to the 2026-08-26 and 2026-08-27 runs.

## The five raised most often

| Record | Severity | Raised | What the reviewer says |
|---|---|---|---|
| `vmat2-inhibition` | high | 11 | One record carries both the irreversible reserpine-class arm and the valbenazine/deutetrabenazine RCT evidence under one rating set; several dopamine-suppressing mechanisms get divergent withdrawal and tardive signs with no stated reason; two records emit opposite edge types to it for the same phenotype. |
| `gaba-a-subunit-reconfiguration-reversal` | high | 10 | GABRD appears as both upregulation and downregulation inside one record. |
| `endogenous-adenosine-tone-elevation` | high | 7 | Three records describe raising ambient adenosine and give it three incompatible signatures; the ADK record's A1-first argument and this record's A2A-on-iMSN liability never acknowledge each other. |
| `a2a-cb1-heteromer-striatal-gain-control`, `hrh3-drd2-heteromer-attenuation` | high | 4 each | At least seven records build therapeutic claims on heteromers whose existence at endogenous expression in native human tissue is contested, above the confidence the corpus's own guard rail allows. |
| `gpcr-heteromer-scaffolding-hypothesis-guard-rail` | high | 4 | The guard rail caps heteromer-dependent claims at `unclear`, +1 and confidence ≤0.2, and several records exceed it. |

Two of these sit under seated candidates in `research/akalist`: `vmat2-inhibition` is a seated
entry, and the adenosine conflict sits under the A2A line. Neither has a direction rule, which
is how the corpus settled the same shape of problem for D2 partial agonism.

## Some notes are already stale

A contradiction can also be settled by an edit that leaves no rule behind, and that still
reads as open above. Two of the most-raised ones were checked by hand on 2026-12-16:

- `gaba-a-subunit-reconfiguration-reversal`: the GABRD up/down conflict is **fixed**. The
  record now carries one direction for GABRD.
- `endogenous-adenosine-tone-elevation`: **partly fixed**. `adenosine-kinase-inhibition` is
  gone, so the three-way split is now two-way, but the record still rates raising ambient
  adenosine acute −2 while `adora1-agonism` rates it +1, and neither acknowledges the other.
- The reviewer's edge complaint is **live**: `exercise-and-environmental-enrichment` still
  emits both `synergy` and `opposes_in_phenotype` to `vmat2-inhibition`.

So the count above is an upper bound on what is really open. `tools/check-edges.mjs` settles
the edge half of it mechanically.

## check-edges.mjs

```
node tools/check-edges.mjs            # edge pairs that contradict each other
node tools/check-edges.mjs --check    # exit 1 while any remain
node tools/check-edges.mjs --loops    # mutual upstream_of / downstream_of
```

One record can emit two edges to another with types that cannot both hold, and the brainmap
and every traversal read both. Two edges naming different phenotypes are fine, so only
collisions on the same phenotype, or edges naming no phenotype, are reported.

**Run on 2026-12-16: 108 contradicting pairs across 50 records**, led by
`same_final_common_path + opposes_in_phenotype` (22), `synergy + antagonism` (22) and
`synergy + opposes_in_phenotype` (20). A further 111 pairs are both `upstream_of` and
`downstream_of` each other, listed separately under `--loops`, because a real feedback loop
looks exactly like a mistake and only a reader can tell them apart.

## What these tools can't tell you

They report a note or an edge, not whether the underlying science is right. The fix for both
is to close a contradiction as `review.mjs` raises it, or to write the direction rule.
