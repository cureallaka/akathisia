# Community Vernacular Reference

Working vocabulary for entity normalization, intake design, and the vernacular→mechanism
layer. Two rules govern this file:

1. **A vernacular→mechanism mapping is a hypothesis, never an annotation shortcut.** Every
   right-hand column below is `SPECULATIVE` until it exists as a grounded edge. Descriptor
   frequency in the corpus is forum-frequency rank, which never touches evidence tier
   (CLAUDE.md 1, 5).
2. **No verbatim patient text in this file.** Entries are normalized descriptor *types*
   that recur across many users, not quotes. Anything specific enough to identify a poster
   does not belong here.

---

## 1. Symptom descriptors

The corpus's somatic descriptions are more extreme and more sensorily specific than the
clinical literature's vocabulary ("inner restlessness", "urge to move") captures. Recurring
descriptor families, with the mechanistic questions they raise:

| Descriptor family | Candidate mechanism to test | Status |
|---|---|---|
| Internal burning, often with nail-bed pain | T-type calcium channel (CaV3.2) disinhibition | SPECULATIVE |
| "Wired but exhausted" | NMDA disinhibition + GABAergic collapse | SPECULATIVE |
| Brain zaps | Serotonergic rebound | SPECULATIVE |
| Crawling out of my skin | Noradrenergic surge | SPECULATIVE |
| Pressure/explosive somatic buildup | **Unmapped** — among the most common descriptors | none |
| Terror (distinguished by patients from anxiety) | Unmapped; likely the dysphoria component | none |
| 3am surge / early-morning worsening | Cortisol awakening response | SPECULATIVE |
| Compulsive scrolling / phone use | Unmapped; possible motor-substitution behavior | none |

The unmapped rows matter as much as the mapped ones: a dominant descriptor with no
mechanistic account is exactly the input Pass A should receive, and exactly the place where
a fluent-sounding story is most likely to be invented. Route them phenotype-first.

**Phenotype decomposition note.** Patients distinguish "mental akathisia" from "physical
akathisia" — matching the repo's decision to hold subjective and motor components as
separate nodes (`graph/phenotypes/`). Community usage independently supports the split.

## 2. Community terms of art

| Term | Meaning in corpus | Where it belongs |
|---|---|---|
| **Windows / waves** | Alternating remission and relapse periods | Structured timeline events (`docs/EXTRACTION.md` §4) — not free text |
| **Kindling / kindled** | Worsening sensitivity across repeated exposures | Predisposition + exposure-history field |
| **Polydrugged** | Multiple compounding causative agents | `polydrug_cascade` flag |
| **Cold turkey** | Abrupt cessation | `cessation_method` |
| **Setback** | Wave triggered by an identifiable exposure | `timeline[].preceded_by` |
| **Reinstatement** | Restarting the causative drug to stabilize | Intervention with distinct outcome semantics |

## 3. Drug-name obfuscation

Members leetspeak drug names to evade platform moderation. These strings match nothing in
RxNorm and must be deobfuscated before normalization (`docs/EXTRACTION.md` §7).

Observed patterns: digit-for-letter (`m3ds`, `p1ll`, `m1rt`, `e$c1t`), symbol substitution
(`pr@pran@lol`), internal asterisks (`ben*zo`, `b*ta blockers`). Treat as a rule family
(vowel→digit/symbol, asterisk insertion) plus fuzzy match, not a fixed list — the patterns
mutate with moderation.

## 4. Causative agents the spec underweights

The spec names antipsychotics and SSRIs repeatedly and anti-emetics once. In this corpus
the anti-emetic class is a leading reported cause, frequently as **single-dose ER
exposures**: prochlorperazine (Compazine), metoclopramide (Reglan), droperidol,
promethazine. Two implications: the normalization dictionary must weight them properly,
and single-exposure cases have a different temporal structure than chronic-exposure cases
(latency, dechallenge semantics) that the phenotype rules must not assume away.

Also recurrent as attributed causes, non-psychiatric: fluoroquinolones, isotretinoin,
anesthesia/sedation events, contrast dye, TBI, post-viral onset. These are attributions,
not established causes — they enter as observations with denominators like everything else.

## 5. Predisposition vocabulary

Terms recurring in self-reported predisposition context: hypermobility / Ehlers-Danlos,
POTS and dysautonomia, MCAS / mast-cell language, low ferritin / iron deficiency
(a major community explanatory framework, including iron-infusion narratives),
perimenopause / HRT / luteal-phase timing, long COVID, autism.

Every one of these is subject to the community-clustering artifact the Statistician
contract names: a support group over-represents its members' comorbidities in *any*
analysis run on it. `literature_support: none` + strong `corpus_signal` is the most
interesting state in the graph and the most likely artifact simultaneously.

## 6. Search vocabulary ≠ community vocabulary

Keyword research and corpus language barely overlap, and the gap is directional.

- **Search-heavy, corpus-light:** clinical classification terms (ICD-10, Barnes scale, EPS
  taxonomy), drug-by-drug queries, definitional and pronunciation queries.
- **Corpus-heavy, search-light:** windows/waves, kindling, polydrugged, mental vs physical
  akathisia, procedure safety, food/substance hypervigilance, hormonal triggers, non-drug
  etiologies, caregiver perspective, iron/ferritin, terror, MCAS overlap, 3am surges.

**Product consequence:** intake and search must accept community vocabulary; SEO surfaces
must speak clinical vocabulary; the normalization dictionary spans both. A site built only
on keyword research would be unusable by the people it is for.

## Drug-name obfuscation patterns (measured on the Ox working set, 2026-08-25)

Members deliberately mangle drug names to defeat platform moderation and
search. Step 1 extraction handles these (verbatim form in `name_raw`,
resolved form in `name_normalized`, undecodable forms left null — the prompt
explicitly declines to decode when unsure), and the machine-mined pair list
lives in `data/processed/aggregates/obfuscation_lexicon.json` (gitignored —
the raw spellings are verbatim corpus tokens and stay out of tracked files
per rule 2 above). 151 distinct obfuscated pairs mined; pattern taxonomy
with SYNTHETIC illustrations:

| pattern | distinct pairs | synthetic illustration |
|---|---:|---|
| symbol substitution (`@ $ ! *` for letters) | 76 | `s@mpl3dr!g` |
| digit substitution (0/1/3/4 for o/i-l/e/a) | 66 | `flu0x3t1ne`-style |
| punctuation insert / trailing truncation | 10 | `Zol.oft`-style, `cymb..` |
| letter spacing (defeats substring search) | 9 | `S e r t r a` |
| leet truncation (short stem + digits) | 7 | `m1rt`-style |

Consequences already in force: the verbatim-overlap privacy scan cannot rely
on canonical spellings; NER/keyword scans over raw text undercount without
this lexicon; and `name_raw` is the only field permitted to carry these
forms.
