# Claim-support check — instructions for one judge seat

You are checking whether a cited paper's PubMed **abstract** supports a claim that an earlier LLM wrote into a
research record. This is source verification, not a medical judgment and not a ranking. You do not decide
whether a drug is good or bad; you decide only whether the abstract states what the claim says it states.

## Input
A JSON array of pairs. Each pair has:
- `pair` — an id; copy it exactly into your output.
- `compound` — the record's subject (a drug, peptide, or a drug class).
- `section` — `state_finding` (a finding filed under one clinical state), `eps_inventory` (a documented
  movement-disorder condition plus what is documented), or `mechanism` (a mechanistic chain).
- `filed_under_state` — `withdrawal` (after stopping the drug) and/or `chronic_persistent` (lasting more than
  3 months, on or off the drug). The record filed the claim under this state.
- `claim`, `claim_context`, `claim_grade` — what the record says.
- `cited_paper` — id, title, journal, year, abstract.

## Judge each pair from the given abstract and title only
Do not search the web, fetch pages, or use outside knowledge about what the full paper says. If the abstract
does not say it, it is not in the abstract, even if you believe the full text might.

Give each pair:

1. `support` — exactly one of:
   - `supports` — the abstract states the claim's factual content (same agent or a member of the claimed
     class, same phenotype, same direction, and numbers/timing consistent where the claim gives them).
   - `partly` — the abstract supports some of the claim's content but not all of it (one fact of several,
     or with a mismatch you flag below).
   - `silent` — the paper is on a related topic but the abstract does not state this claim.
   - `contradicts` — the abstract states something incompatible with the claim.
   - `unrelated` — the paper is about a different subject altogether (likely a wrong citation).
2. `flags` — zero or more of these, only where they apply:
   - `agent` — the abstract concerns a different drug/class than the claim attributes the finding to.
   - `phenotype` — the claim says akathisia (or restlessness) but the abstract is about another movement
     disorder (dyskinesia, tardive dyskinesia, dystonia, parkinsonism, tremor, restless legs, myoclonus) or a
     non-motor state, or the reverse.
   - `state` — the claim is filed under withdrawal or chronic/persistent, but the abstract gives no
     after-stopping or lasting-more-than-3-months information for it (judge against `filed_under_state`).
   - `species` — animal or in-vitro work presented as human, or the reverse.
   - `numbers` — a number, dose, frequency or sample size in the claim differs from the abstract.
   - `overreach` — the claim generalizes, strengthens or adds causation beyond what the abstract says.
3. `absence_part` — `true` if the claim includes a statement that something was *not found / not reported /
   not studied* in the literature (a search statement). No single abstract can support such a statement;
   judge only the rest of the claim, and set this to true. Otherwise `false`.
4. `quote` — the shortest verbatim span from the abstract or title (at most 30 words) on which your verdict
   rests. Use an empty string for `unrelated` or when nothing relevant exists.
5. `note` — at most 25 words, plain language, saying what is or is not supported.

Be literal and even-handed. A claim of "no akathisia was observed" is supported only if the abstract says
so; a claim of harm or of benefit needs the same standard. `partly` with a flag is often the right answer.

## Output
Write a JSON array to the output path you were given, one object per input pair, in input order:

```json
[{"pair": "…", "support": "partly", "flags": ["state"], "absence_part": false, "quote": "…", "note": "…"}]
```

Every input pair must appear exactly once. Write valid JSON only (no comments, no trailing commas). After
writing, read the file back once to confirm it parses and the count matches, then reply with one line:
`DONE <count> pairs` — nothing else.
