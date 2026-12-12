# swarm/lib — grounding library

`resolve.mjs` — ported 2026-09-21 from aka@5e8afbe `lab/resolve.mjs` (byte-identical to
aka@e3335ab; verified by empty diff). Resolves `pmid`, `doi`, `nct`, `chembl`,
`pubchem_cid`, `uniprot`, `arxiv` against the live registries, remembers every success in a
session VERIFIED set, caches every response under `swarm/.cache/resolver/` (gitignored), and
throttles every host to a 1.1 s minimum gap (COMMON_RULES #4: 1 req/s/host shared with five
sibling work packages). `swarm/lib/selftest-resolve.mjs` proves it end-to-end; its second run
must report zero network requests (cache).

Port changes vs the aka original are listed in the header comment of `resolve.mjs`: email
stripped from the User-Agent (`akathisia-research-program/0.1`), E-utilities calls carry
`tool=akathisia-research-program` and never an email, cache made repo-relative, throttle raised
from 350 ms to 1100 ms, and **the openFDA/FAERS section is deliberately not ported** —
`api.fda.gov` is not on the 2026-09-21 program's allowed-host list.

## Publication-type classification (WP-1 T2.2)

For a PMID, `resolveId("pmid", …)` reads the publication types from esummary
(`pubtype`, `source`, `pubdate`, `title`, `fulljournalname`); when esummary returns none, it
efetches the record XML and reads `PublicationTypeList` (plus MeSH descriptors, which feed the
animal/in-vitro branch). The record carries `publication_types`, `design_class`,
`tier_cap` (`{tier, source_class, rationale}`), and `pubtype_source`.

### design_class precedence

First match wins, top to bottom — most-specific first; where two labels could apply, the
choice is the one that caps tier more conservatively (weaker), so the burden of upgrading
falls on reading the record, not on the absence of a label:

1. `Randomized Controlled Trial` → **RCT**
2. `Meta-Analysis` / `Systematic Review` → **META_ANALYSIS_OR_SYSTEMATIC_REVIEW**
3. `Editorial` / `Comment` / `Letter` → **EDITORIAL_COMMENT_LETTER**
4. `Clinical Trial` (incl. phase/equivalence variants) → **CLINICAL_TRIAL_OTHER**
5. `Observational Study` → **OBSERVATIONAL**
6. `Case Reports` → **CASE_REPORT_OR_SERIES**
7. `Review` → **REVIEW** — with the explicit rule that a title ending
   "A new hypothesis" whose pubtype includes Review is REVIEW (the title's phrasing
   never re-classes it)
8. MeSH check tags `Animals` / `In Vitro` (only when no design label above matched) →
   **ANIMAL_OR_INVITRO**
9. otherwise → **OTHER**

### design_class → tier cap

Reuses **docs/EPISTEMICS.md's existing scales only** — §1 (tier-by-design) and §4
(source-class ceilings). No new scale is invented. Where §1 and §4 disagree, the weaker
(gate-enforceable) §4 ceiling governs and the disagreement is stated:

| design_class | tier cap | source_class | Basis in docs/EPISTEMICS.md |
|---|---|---|---|
| RCT | T1 | PRIMARY_PEER_REVIEWED | §1 T1 "randomised controlled trial" |
| META_ANALYSIS_OR_SYSTEMATIC_REVIEW | T3 | SECONDARY_REVIEW | §4 SECONDARY_REVIEW ceiling T3, *explicitly including meta-analyses of primary work*; §1 also lists "systematic review of RCTs" as T1 — the weaker §4 ceiling governs; cite the primaries instead |
| CLINICAL_TRIAL_OTHER | T2 | PRIMARY_PEER_REVIEWED | §1 T2 controlled interventional design (non-randomised) |
| OBSERVATIONAL | T2 | PRIMARY_PEER_REVIEWED | §1 T2 "controlled observational study, prospective cohort" (MeSH label is broad — read the record) |
| CASE_REPORT_OR_SERIES | T4 | PRIMARY_PEER_REVIEWED | §1: single case report T4, case series T3; un-distinguished class takes the weaker T4 — move to T3 only after reading confirms N>1 |
| REVIEW | T3 | SECONDARY_REVIEW | §1 T3 narrative review; §4 SECONDARY_REVIEW ceiling T3 |
| EDITORIAL_COMMENT_LETTER | T5 | *(none — see gap)* | §1 T5 "expert opinion"; **§4 has no source_class for editorials/comments/letters**, so tier_cap is T5 and source_class is left to the Grounder (the gap is recorded in docs/IMPROVEMENT-2026-09-21.md) |
| ANIMAL_OR_INVITRO | T1 | PRIMARY_PEER_REVIEWED | §1 T1 includes "direct experimental measurement (binding assay, knockout)"; animal/in-vitro-ness belongs in the edge's `model_system` (ANIMAL/CELL), not the source tier |
| OTHER | *(null)* | *(null)* | pubtypes state no design — classify from the record; never default upward |

These caps are **advisory ceilings computed from the registry**, not verdicts: the Grounder
still reads the record and may cap *lower*, never higher (the gate enforces the source_class
ceiling mechanically; the design_class cap is the resolver's contribution from the record).

Cache root: `swarm/.cache/resolver/` by default; set `AKA_RESOLVER_CACHE` to an absolute directory to import
`resolve.mjs` from another wing without writing here (`RESOLVER_CACHE_DIR`; test: `node swarm/lib/test-cache-dir.mjs`).

## Curriculum: Pass-C `experiment_needed` → Pass-A seeds (swarm curriculum v1)

`curriculum.mjs` (added 2026-10-14, brief `swarm/HANDOFF-2026-10-14.md`) reads every
`swarm/runs/C/*.json` verdict file and copies each challenge's `experiment_needed` text
byte-exact into one seed. It dedupes on a lowercased, whitespace-collapsed key, writes
`swarm/curriculum/seeds-v1.json`, and with `--md N` also writes a Pass-A launch sheet. It makes
no network call and no model call, imports `node:` builtins only, and writes only under
`swarm/curriculum/`. It ranks nothing and schedules nothing: a human runs it when new Pass-C
verdicts land. The output is deterministic, and its provenance is the commit that last changed
`swarm/runs/C`, not HEAD. `--check` rebuilds in memory and compares against the bytes git
stores. `swarm/lib/selftest-curriculum.mjs` proves it on in-memory and gitignored
(`swarm/.cache/curriculum-selftest/`) fixtures and must print `PASS`. CLI, schema and rules:
`swarm/curriculum/README.md`.
