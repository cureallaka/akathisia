# Claim-support check — results (2026-10-16)

*HYPOTHESIS LANE — source verification only; not evidence, not treatment guidance.* Method and files: `README.md`.
Numbers below are from `claim-support.json`; the page is `claim-support.html`.

## 1. State findings — withdrawal and chronic / persistent (two seats)

168 findings in 90 of the 241 records (140 schema v2.1, 28 v2.2) cite 194 sources: 162 with a PubMed
abstract, 24 PubMed entries without an abstract, 3 drug labels and 5 unresolved citations. 41 findings have
no checkable source at all. The 168 findings cite only **117 distinct sources**. The most reused, a 2021 narrative
review of akathisia pathophysiology (PMID 34337722), is cited under 19 different compounds. A 1989 tardive-akathisia
case series (PMID 2567492) is cited under 9.

**Seats.** All 162 claim × abstract pairs were read by two seats. On 121 pairs the seats were A + B (Claude
Sonnet 5.5 and Claude Opus 5.5 — one model family). The 41 pairs of the batch seat B abstained on were filled
as the run README planned, by seat C (GLM 5.3 Flash — a different family) reading the unchanged batch file, so
every pair now has two readings. A and B agreed on **97 of 121 (80%)**; A and C on **24 of 41 (59%)** — C was
the more permissive reader on every disagreement, and all of them sat between neighbouring levels. Same-family
agreement is the weaker evidence; the cross-family fill is the stronger.

**Per claim** (best-supported source; per source, the lower seat):

| Filed under | Claims | Stated in abstract | Partly stated | Not in abstract | Disagrees | Unrelated | Not checkable |
|---|---|---|---|---|---|---|---|
| Withdrawal | 86 | 9 | 34 | 16 | 0 | 0 | 27 |
| Chronic / persistent | 82 | 16 | 44 | 8 | 0 | 0 | 14 |

**What the numbers mean.**
1. **Most of these claims are absence statements.** 109 of the 127 checkable claims (86%) include a "nothing
   was found" statement, usually followed by background on the general syndrome. No abstract can confirm the
   absence part, so the seats judged the rest. A claim scored "stated in abstract" therefore usually means
   its *background* sentence checks out, not that the compound has evidence.
2. **Compound-specific positive evidence is nearly absent.** 15 checkable claims assert something positive
   without an absence part (18 under seat A alone; the cross-family fill read three of them lower). 3 are fully
   stated in their abstract (dhed, flec, fphenibut), 12 partly. Two of the three borrow their evidence: fphenibut's
   comes from gabapentinoid class evidence and flec's case is dystonia. Across the 241-compound vendor catalog,
   these records hold essentially no abstract-confirmed, compound-specific evidence on withdrawal-emergent or
   persistent akathisia.
3. **Time course often unsupported.** For 18 claims, every checked source lacks after-stopping or
   over-three-month information for the state the claim was filed under, per every seat that read it.
4. **Movement-disorder substitution.** 12 claims rest on at least one source that both seats flagged as being
   about a different movement disorder. Typically a tardive-dyskinesia or behavioural-supersensitivity paper is
   cited for a persistent-akathisia point.
5. **One wrong citation.** selank / withdrawal cites PMID 27464742, a mouse study of a different peptide (HLDF-6).
   Both seats marked it unrelated. The finding's other source partly supports it. The banked record is
   unchanged; the page shows the verdict.
6. **Record status vs source.** Of the 27 claims in states the records mark `documented`, 4 are fully stated
   in an abstract, 15 partly, 4 not at all and 4 are not checkable.
7. **No contradictions.** No source was read as contradicting its claim.

## 2. Mechanism chains (two seats, cross-family)

312 chains carry the two priority states; 298 are judged (14 have no checkable source). 517 claim × abstract
pairs, each read by seat A (Claude Sonnet 5.5) and seat C (GLM 5.3 Flash) — different model families, identical
written instructions. Same answer on **475 of 517 (92%)**. 39 of the 42 splits were between neighbouring levels
(mostly supports vs partly, silent vs partly); 3 were wider: seat A read an NRP-2945 citation (PMID 41045442, a
2026 pediatric-seizure review) as unrelated where seat C read it silent, and the two CBT-101 creatine pairs split
in opposite directions, each seat finding a different pair contradicting.

**Per claim** (best-supported source; per source, the lower seat; a chain can carry both states, so rows overlap):

| Tagged | Chains | Stated in abstract | Partly stated | Not in abstract | Disagrees | Unrelated | Not checkable |
|---|---|---|---|---|---|---|---|
| Withdrawal | 74 | 8 | 51 | 8 | 0 | 0 | 7 |
| Chronic / persistent | 274 | 15 | 229 | 19 | 1 | 0 | 10 |

**What the numbers mean.**
1. **Chains are inferential by construction.** 189 of the 298 judged chains (63%) carry an explicit "untested /
   no source demonstrates" hedge that no single abstract can confirm; the seats judged the rest. 107 chains
   assert positive content without such a hedge.
2. **Compound-specific support is thin.** 20 chains have a source that states their factual content in full —
   and 13 of those still carry the "untested" hedge. 254 chains are partly stated: typically the abstract supports
   one segment of a multi-link chain (often general tardive-syndrome, plasticity or oxidative-stress background)
   while the compound-specific link rests on the record's own hedged inference. 23 chains sit under sources that
   never state the claim at all.
3. **Five chains carry a contradicting source.** Both seats independently read the same pair as contradicting on
   three: **CBT-101** (creatine enhances NMDA-receptor function, opposite to the claimed damping), **9-MBC**
   (neurite outgrowth is DAT-independent, opposite to the claimed DAT-mediated entry), **vorinostat** (H4-deacetylation
   inhibitors look useful in dyskinesia models, opposite to the claim's HAT-inhibitor direction). Single-seat
   contradicts: **semax** (the cited abstract shows immune-response gene *enhancement*, not the claimed suppression —
   the only chain whose best level is "disagrees") and **5-AMQ** (NNMT overexpression raises the SIRT3/complex-I arm
   the claim wants an inhibitor to lower). Banked records are unchanged; the page shows the verdicts.
4. **Wrong-citation candidates.** The 2021 akathisia-incidence meta-analysis (PMID 31065941) is cited under 8
   mechanism chains for specific mechanism content (D2 occupancy, neuroinflammation, GABA tone, mGlu3, cytokines…);
   **both seats read it silent on all 8** — it is an incidence table, not a pathophysiology source. A 2026
   pediatric-seizure review is cited for an NRP-2945 GABA-tone chain it does not mention (seat A: unrelated, seat C:
   silent). The reused 2021 akathisia review (PMID 34337722) fares better: where a chain's factual content is the
   general dopaminergic/noradrenergic account, seats read it as genuine background support.
5. **Flags** (pairs where any seat raised them): no after-stopping / >3-month data 306 · goes beyond the abstract
   133 · different movement disorder 70 · different drug 66 · animal vs human 39 · numbers differ 3. For 25 chains,
   every seat flagged every checked source for lacking state-matching time-course data (§1 had 18 such claims).

## 3. Limits
- Abstract only — and the citation cache stores at most 2,000 characters per abstract; a few pairs were judged on
  truncated text (the seats noted the cut). "Not in abstract" is not "false": the full text may carry it.
- Same-family agreement (A–B) is weaker evidence than the cross-family readings (A–C). Seat C reads more
  permissively than both Claude seats (59% raw agreement on the filled state batch, 92% on the mechanisms); the
  merge takes the lower reading, so two-seat levels are conservative.
- Seat B's `t1-01` abstention stands as recorded (never retried or reworded); those 41 pairs carry the cross-family
  fill instead of seat B.
- The scope is the two priority states only. Acute and tardive claims are not checked, and the 529
  condition-inventory pairs are not checked.
- Judging `state` and `phenotype` needs the claim's own framing, so a claim that hedges ("persistent
  dyskinesia rather than akathisia") can still be flagged. Read the seat notes on the page.
