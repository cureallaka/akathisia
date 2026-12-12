# Widened-corpus held-out check — memo (T4, box A1)

**Verdict: PROCEED** under the rule pre-registered in `record.json`. Per-PMID recall@10 and the coverage-inclusive form (gold PMIDs missing from the corpus count as misses) both clear 0.74. The numbers are in `scores.json` (`decision`, `primary`, `coverage_inclusive`) and the spend is in the linked smoke and embed records.
Two gold PMIDs from the old slice are not in the persistence corpus (fetched `--no-akapath`). The new index `pubmed-2026-09-25-persistence_Qwen3-Embedding-0.6B` sits beside the old one on the `akagrid-lit` volume.
- [ ] Maintainer: make the new index the default for akapath/akasynth searches, or keep both (blank until filled, rule 9)
