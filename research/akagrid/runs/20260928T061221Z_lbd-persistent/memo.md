# LBD over the persistence corpus — memo (params_v1)

**Run.** `jobs/lbd_persistent/lbd.py --run`, registration `params_v1.json` (commit 3b7afca, before
the code), over the T1 corpus (run `20260928T060013Z_persistence-corpus`). Local, no network, $0.
All counts live in `scores.json` and the generated `candidates.md` (`lbd.py --check` → identical).

**Stop-the-line verdict (A_broad): CONTINUE.** Some C-terms have at least three B-paths, so the
method does yield candidates at this corpus size.

**Deviation.** Only *Chemicals and Drugs* B-terms were computed (from PubMed ChemicalList D-UIs).
*Phenomena and Processes* needs MeSH tree numbers, which no allowed host serves (BC-3).

**Reading (model judgement, Claude Opus 5.5; not a verdict).** A_broad's three-path C-terms are
mostly GABA-A/benzodiazepine descriptors. Q6 (benzodiazepine receptor plasticity) sits in the
background, outside A_broad, and shares B-terms with Q3. That is a composition effect of the
corpus, not a discovery. A_strict's C-terms are mostly dopaminergic and cholinergic research
compounds. Generic descriptors (Tablets, Ligands, Carrier Proteins) pass the pre-registered filter.
A C-term marks a co-occurrence gap. It is not evidence, and nothing here bears on treatment.

**Maintainer decision (blank until a human fills it — AGENTS.md rule 9):**
- [ ] Offer `candidates.md` to akapath's intake next round (via `EXPORT.json`), as generator output
- [ ] Re-register with a MeSH tree source (Phenomena and Processes) and a Q6-free background
- [ ] Park the approach
