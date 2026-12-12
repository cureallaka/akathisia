---
id: receptor/5ht2a
type: receptor
schema_version: 1
title: 5-HT2A receptor
aliases: [HTR2A, serotonin 2A receptor]
status: active
external_ids:
  uniprot: P28223
created: 2026-08-18
last_review: 2026-08-18
reviewed_by: []
---

## Summary

Gq-coupled serotonin receptor. Present in the graph as a node because several agents with claimed
anti-akathisia activity share affinity for it.

**Standing confound, flagged here so it is not rediscovered every pass:** the agents supporting a
5-HT2A story are mostly non-selective. An edge inferring "5-HT2A antagonism relieves the phenotype"
from a set of drugs that each hit 5-HT2A *and* several other targets must set `non_selective: true`
and carry a `confound_note` naming the selective probe that would resolve it (Skeptic contract,
attack surface 3).

## Open questions

- Has any highly selective 5-HT2A agent been tested against this phenotype? If not, that is the
  discriminating experiment.
