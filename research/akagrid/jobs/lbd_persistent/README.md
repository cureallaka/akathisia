# lbd_persistent — persistence corpus + literature-based discovery (Lane O, $0)

**Question.** Which mechanisms (B) and compounds (C) does the open literature link, through
shared MeSH terms, to akathisia that persists after the causing drug is stopped (A), which no
generator in the program was asked to find?

**Why now.** The 2026-09-18 index covers the syndrome's name (akathisia/EPS/RLS). Persistence is
discussed under withdrawal, discontinuation, tardive and supersensitivity vocabularies that slice
never reached; the discovery review asked for this widening before the public-data search is
abandoned.

**Method.** (1) `queries_v1.json` pre-registers six named PubMed sub-queries, caps and fallbacks;
esearch counts first, then `jobs/lit_index/fetch_pubmed.py --queries` fetches the union, and
each record is tagged with the sub-queries it matched. (2) A Swanson A–B–C pass over MeSH
co-occurrence, with its parameters and decision rule committed before its first run.

**Cost model.** $0: local CPU and NCBI E-utilities (keyless, ≥ 2.5 s between requests, every
response cached under `out/cache/eutils/`). No Modal, no LLM.

**Stop the line.** Corpus: a sub-query still over its cap after both fallbacks is excluded, not
truncated; a union still over 60,000 is not fetched. LBD: the verdict rule pre-registered with
the A–B–C pass decides; its negative result ends the approach.

**Status.** Pre-registered (T1 s2). Outputs go to `out/lit/pubmed-2026-09-25-persistence/`
(gitignored); run records to `runs/<stamp>_persistence-corpus/`.
