# akaprobe — the probe wing

> **HYPOTHESIS LANE. Hypothesis-generation for research. Not treatment guidance.**
> Akathisia carries a documented suicidality association.

The miracle-revive reverse-engineering pipeline: select relief clusters from
cureallaka's four-class aggregates -> compile paste-ready community-claims
probes -> run ONE OpenEvidence back-and-forth per cluster (probe -> challenge ->
discriminators) -> harvest the falsifier set. Corpus-generates, OE-grades.

Read `AGENTS.md` (the eight rules) and `DESIGN.md` (the spec: why, stages,
gates, the challenge protocol, what would kill this) first.

## Pipeline

```
tools/select.mjs    stage 1: four-class aggregate counts -> relief clusters
                    (pre-declared relief lexicon; one cluster per token;
                    SELECTION-QUEUE, never a signal ranking)
tools/compile.mjs   stage 2: cluster record -> paste-ready probe
                    (egress gate: ASCII, <=5,800 chars, zero verbatim patient
                    quotes, all four classes present; --from-run pulls a
                    cluster out of today's selector run)
(shared runner)     stage 3: the back-and-forth, one convo per cluster, via
                    akathisia\<archive>\oe-convos\runner.ps1
tools/harvest.mjs   stage 4: thread -> adjudication.json (candidates,
                    corrections, removals, discriminators, citations as-cited)
loop closure        stage 5 (owner-gated): discriminators.md per probe = the
                    candidate intake fields for cureallaka's next extraction
                    pass. v0 records them; nothing is pushed anywhere.
```

## How to run

```
node tools/test-probe.mjs                          # self-tests first (must pass)
node tools/select.mjs                              # stage 1 (then --check)
node tools/compile.mjs --from-run <token>          # stage 2 for a selector cluster
node tools/compile.mjs --cluster probes/<id>/cluster.json
node tools/harvest.mjs --slug akaprobe-<id> --cluster-id <id> --probe-id probe-<id> [--check]
```

Node >= 18, zero dependencies. Every tool supports `--check` (byte-identical
rerun) except where noted.

## Layout

```
akaprobe/
  AGENTS.md                  the wing contract (eight rules)
  DESIGN.md                  the spec (v0): stages, gates, challenge protocol
  schema/                    cluster / probe / adjudication schemas
  tools/                     select, compile, harvest, lib, self-tests
  probes/<cluster-id>/       cluster.json, probe.txt, probe-record.json,
                             adjudication.json, discriminators.md,
                             (cluster #0 also: adjudication-reference.md)
  runs/select-<date>/        clusters.json + run-record.json (counts-only)
  topics-queue.md            candidate clusters, owner-gated
  EXPORT.json                wing-export manifest (draft)
```

OE conversation folders live in the shared lane
(`akathisia\<archive>\oe-convos\convos\akaprobe-*\`) per that lane's
conventions; this wing's adjudications reference them by slug + article ids.

## Status

- Wing: **v0 built 2026-11-29** (spec + tools + self-tests 27/27).
- Selector run 2026-11-29: 17 clusters queued (propranolol 841 users ... niacin
  28, niacinamide 6), 40 lexicon gaps recorded. Numbers live in
  `runs/select-2026-11-29/clusters.json`; this file never carries live counts
  (akagen's generated-status lesson, adopted).
- **Pilot batch 2026-11-29 (maintainer commission "Build v0" + in-chat
  "…", logged per-thread):** FIVE clusters ran the full probe ->
  challenge -> discriminators protocol (sackett / snow / sackett; 3 turns
  each; no 403s, no dialogs): niacin-flushing (#0, reference + replication
  note), magnesium, iron, niacinamide (negative-contrast test: PASSED - no
  mechanism manufactured for a negative-leaning cluster), cyproheptadine
  (literature-divergence test: the counterpart surfaced the trial literature
  itself, including the NMA null and a newer trial it had to correct itself
  on). Every challenge turn produced the correction event class; every thread
  closes on "no mechanism established; research candidates." Adjudications:
  `probes/*/adjudication.json`. Cluster #0 additionally carries
  `adjudication-reference.md` + a replication note, and
  `probes/niacin-flushing/discriminators.md` is the first loop-closure
  artifact (owner-gated feed-forward).
- Harvester note (dated 2026-11-29): full reference lists are absent from the
  archived raw_text/text_alt renderings (inline [N] markers only); the
  public /ask/<id> page or the oe_article_get payload is the v1 source.
- Episode-level relief pass (latency/reproducibility/habituation at corpus
  scale): NOT built in v0; nulls in the cluster records are data.
