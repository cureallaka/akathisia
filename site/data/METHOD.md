# Verified records: method

Worker W2, brief `docs/briefs/W2-verified-records.md`. Compiled 2026-11-21 (US Eastern dates
throughout; `checked` is the local date the source was read).

These files feed `js/verified-data.js` through `node tools/derive-verified.js`. The build refuses
to write the site file if any record lacks a primary-source `url`, an ISO `checked` date or a
`verified` note. A record that could not be checked against its primary source is left out, never
approximated.

Only public pages and keyless public APIs were used. Nothing was posted and no account was made.

## Compounds (`compounds.json`): ClinicalTrials.gov

### Searches (API v2, no key, 2026-11-21)
| Query | Studies returned |
|---|---|
| `https://clinicaltrials.gov/api/v2/studies?query.cond=akathisia&pageSize=200&countTotal=true` | 10 |
| `https://clinicaltrials.gov/api/v2/studies?query.cond="Akathisia, Drug-Induced"&pageSize=200` | 3 |
| `https://clinicaltrials.gov/api/v2/studies?query.outc=akathisia&pageSize=200&countTotal=true` (all pages) | 309 |
| `https://clinicaltrials.gov/api/v2/studies?query.term=akathisia&pageSize=200&countTotal=true` (all pages) | 322 |

The union is 322 unique studies (every condition and outcome hit is also a full-text hit). Each
kept study was then read in full with `https://clinicaltrials.gov/api/v2/studies/<NCT>`.

### Inclusion rule
A study is kept when **both** hold:
1. Akathisia is named in the registry record's **conditions** list or condition **keywords**, or
   a **primary outcome** measure names akathisia or the Barnes Akathisia (Rating) Scale
   (BARS/BAS), either in the measure title or as the named instrument in its description.
2. The tested intervention is a drug (registry type DRUG, BIOLOGICAL or DIETARY_SUPPLEMENT; one
   study, NCT02007928, lists its antipsychotics under type OTHER and is kept for that reason).

Not counted as "akathisia is a primary outcome": composite extrapyramidal scales that merely
contain an akathisia item (ESRS, ESRS-A, DIEPSS), side-effect checklists (UKU), and adverse-event
lists that mention akathisia among many events.

### Counts
- 322 unique studies found; 64 met rule 1; **60 kept**.
- Dropped at rule 2 (not a compound): NCT00065286 (observational, no intervention: akathisia
  in people with schizophrenia and intellectual disability), NCT00431574 (dosing-schedule
  procedure), NCT06976983 (transcranial static magnetic stimulation device, Huntington's disease),
  NCT07715994 (computer-assisted EPS assessment tool).
- The other 258 mention akathisia only in secondary outcomes, eligibility criteria, descriptions,
  or as an item of a composite scale or adverse-event list in a primary outcome. Examples checked
  by hand and dropped: NCT01829048, NCT01142596, NCT04200352, NCT02443740 (ESRS/DIEPSS items);
  NCT01701284 (UKU); NCT05643170 (questionnaire item); NCT02342548, NCT01838876, NCT03840057,
  NCT06759558, NCT00102479 (adverse-event or EPS lists); NCT00538629 (observational, EPS item).

### Fields
- `name`: a short label written from the registry's listed interventions (placebo and
  background comparators left out); `codes`: only code names or brand names that the record
  itself lists for that intervention (e.g. CVL-231 for emraclidine). One exception (W9,
  2026-11-21): NCT00475306 lists metoclopramide first, but there metoclopramide is the
  anti-emetic under test (and the cause of the akathisia) and diphenhydramine is the drug tested
  to prevent it, so the label names diphenhydramine first; the old label read as if metoclopramide
  treated akathisia.
- `phase`, `status`, `condition`, `sponsor` (lead sponsor), `start` (start date, as precise as
  the registry gives it) and `nct` are copied from the record. `url` is the public study page.
- `mechanism` is filled only where the registry record itself states it (3 records); otherwise
  `null`. No mechanism was added from memory.
- `focus` (decided by reading the title, summary and arms):
  - `akathisia-treatment` (9): the intervention is tested to treat or prevent akathisia, or a
    drug-induced movement disorder with akathisia as a listed condition or primary outcome.
  - `akathisia-safety-endpoint` (50): akathisia is a primary safety or tolerability outcome of a
    drug given for something else (mostly antipsychotic and new-mechanism psychiatric drugs).
  - `other` (1): NCT01860781, keyword-only (a paliperidone palmitate switch study whose
    keywords name chronic akathisia as one patient group; primary outcome is CGI).
- `basis` lists which part of the record matched; `primaryOutcome` quotes up to three matching
  primary-outcome titles; `hasResults` says whether results are posted on the registry.

Registry status is the sponsor's report: 7 studies are "Unknown" (not updated for years) and
the site should say so rather than imply they are ongoing. `node tools/derive-verified.js
--recheck` re-reads all 60 records and reports any status drift (0 on 2026-11-21).

The optional second group (agents documented as having lower akathisia liability, with a PMID)
was not compiled in this pass.

## Patents (`patents.json`)

### Searches (Google Patents, 2026-11-21)
Run through Google Patents' own query endpoint (`https://patents.google.com/xhr/query?url=...`,
the JSON behind its search page), 100 results per page:
| Query (`url=` value) | Results |
|---|---|
| `q=TI=(akathisia)&dups=language` (title, all countries, every language version) | 12 |
| `q=AB=(akathisia)&country=US,EP,WO` (abstract) | 14 |
| `q=CL=(akathisia)&country=US,EP,WO` (claims field) | 190 |

After these searches Google Patents began answering 503 ("automated queries") to every request
from this machine, including the patent pages themselves; WebFetch got the same. No attempt was
made to get round that. Number, title, assignee and priority, filing and publication dates
therefore come from the search results above (Google Patents data) and were then checked
against the patent office documents:
- **US**: the USPTO full-text image PDF,
  `https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/<number>`, front page plus
  the claims pages, read with the Windows built-in OCR engine. Every claim quoted was read in
  that OCR text; front-page dates were compared with the Google data (all matched).
- **EP**: the EPO publication server XML,
  `https://data.epo.org/publication-server/rest/v1.0/publication-dates/<yyyymmdd>/patents/<EPnnnnnnn>NW<kind>/document.xml`,
  which carries the bibliographic data and the English claims.
- **WO**: not verifiable here. WIPO Patentscope serves a picture CAPTCHA to scripts (not
  attempted) and Google was blocked, so no WO publication is listed on its own. Where a US or
  EP family member was verifiable it is listed instead (McLean, Richardson/NYS OMH, Auspex).

### Inclusion rule
US or EP publication (granted patent or published application) where akathisia is named:
1. in the title, or
2. in a claim, either alone or in a list of **no more than 10** conditions or side effects that
   the claimed product or method treats, prevents, or is said not to cause / to reduce.

Long Markush-style lists (more than 10 items, e.g. "Parkinson's disease, ... akathisia, ...
Alzheimer's disease, ... stroke") are excluded: there akathisia is one item among many unrelated
conditions and the patent is not "about" akathisia. Mentions only in the description are
excluded. The 10-item cut is a judgement call made to keep the list meaningful; it is applied
mechanically and the borderline exclusions are named below.

`claimBasis` says how strong the link is: `title and independent claim` (2), `independent
claim` (5), `dependent claim` (14). `relevance` is one plain sentence written from the claims;
`claimQuote` is a short verbatim extract of the claim language (OCR, lightly normalised for
hyphenation).

### Status
`status` is document level only: "Granted" for B documents (and pre-2001 US "A" grants),
"Published application" for A1/A2. Whether a granted patent is still in force, or whether an
application was later granted or abandoned, was **not** verified: Google Patents (503) and the
EPO Register (403) refused automated requests, and USPTO Patent Center needs an interactive
session. Each record carries this in `statusNote`. Many of the older grants have certainly run
their course, but no expiry was computed: that would be an approximation.

**Update, 2026-11-21 (W9).** Google Patents answered again, so each of the 21 patent pages was
fetched once (plain requests, 3 s apart) and its legal status copied into a new `legalStatus`
field: `{ status, source: "Google Patents", url, read, expiration?, expirationKind?
("anticipated" | "adjusted"), lapsed? (effective date of the "Lapsed due to failure to pay
maintenance fee" event), grantedAs?, granted?, grantedStatus? }`, and summarised in
`statusNote`. These are Google's statuses, which Google itself calls "an assumption and not a
legal conclusion"; they were not confirmed in an official register (the EPO Register answered 403
again; USPTO Patent Center still needs an interactive session), so `status` stays document level.
Result: 5 active (US9486453B2, US9186359B2, US11026951B2, US10213394B1, EP3265085B1); 3
applications later granted, the grants active (US20090105277A1 as US7851478B2, adjusted
expiration 2026-11-26; US20220296585A1 as US12599598B2; US20240066030A1 as US12090155B2); 3
expired at the end of their term (US6994670B2, EP1573440B1, EP1047436B1); 4 lapsed for unpaid
maintenance fees (US6365618B1, US5670539A, US8629105B2, US5399565A); 4 applications abandoned
(US20230201193A1, US20200179336A1, US20060292128A1, US20060069124A1); 1 withdrawn (EP0958819A1);
1 pending (US20250144090A1).

### Corrections (W9, 2026-11-21)
Names and titles came from Google Patents search metadata, which title-cases names and cut one
title short. Re-read on the USPTO PDF front pages (fields 54 and 73) and corrected:
- US6365618B1 title: the metadata stopped at "psychosis,"; the front page reads "Administration
  of carvedilol to mitigate tardive movement disorders, psychosis, mania, and depression".
- Assignee casing: "Glytech LLC" (US9486453B2, US20230201193A1, US20250144090A1; was "Glytech
  Llc"), "The McLean Hospital Corporation" (US6994670B2; EP1573440B1, which the EPO XML prints in
  capitals, takes the same casing), "Contera Pharma ApS" (US9186359B2), "Eli Lilly and Company"
  (US5399565A). US8629105B2's assignee already matched.
- US10213394B1 assignee: the USPTO front page prints "Felelõsségû"; õ and û are not Hungarian
  letters (the USPTO typesetting substitutes them for ő and ű). The record now reads "Osmotica
  Kereskedelmi és Szolgáltató Korlátolt Felelősségű Társaság": the last three words are the
  Hungarian legal form "korlátolt felelősségű társaság" (Kft.), and the EPO B1 publication of
  EP1834638 (2015-08-12) names the same Budapest company "OSMOTICA KERESKEDELMI ÉS SZOLGÁLTATÓ
  KFT". No Hungarian company-register extract was read.
Each corrected record says what changed at the end of its `verified` note.

### Counts
- Candidates screened: 4 title-only hits outside US/EP/WO, 14 abstract hits, 190 claims-field
  hits (the claims field also matches description text, so many hits do not claim akathisia).
- Fetched from the office: 29 US PDFs (27 read, 2 would not open) and 13 EP XML documents.
- **Kept: 21** (17 US, 4 EP).

### Dropped after checking, and why
- More than 10 items in the claim list: US7572802B2 (Schering; 14 conditions in claim 1),
  US5496836A (famotidine; 30+ motor symptoms), US20140242063A1 (Valeant tetrabenazine; 15
  adverse effects), US20090285888A1 (long movement-disorder list), US20100099762A1 (12+ side
  effects), US20250262185A1 (Sumitomo; long adverse-event list), EP2838517B1 (about 20 movement
  disorders), EP2200610B1 (pimavanserin plus cholinesterase inhibitor; 12 extrapyramidal
  disorders).
- Akathisia not in the claims (description or abstract only): US20250302825A1 (Glytech),
  US5919823A (Richardson divisional), US20180243307A1 (Sinopia trapidil; abstract only in the
  pages read).
- Bibliographic error on the official document: US20190008845A1. The USPTO front page carries
  the title "Program randomization for cyber-attack resilient control in programmable logic
  controllers" and inventor A. M. Canedo, with applicant S. Anavi-Goffer, while its claims cover
  akathisia and dyskinesias. Left out until the record can be checked by a person.
- EP documents with no claims of their own (Euro-PCT A1/A2 publications that refer back to the
  WO text): EP3638234A1, EP3558281A1, EP3678664A1, EP4580615A1, EP4601634A1, EP4618973A1,
  EP2464340A2.
- PDF would not open after download (not retried): US20120208773A1, US20140030249A1 (both
  Valeant tetrabenazine; their sibling US20140242063A1 fails the 10-item rule anyway).
- Outside US/EP: JP2608813B2 and JPH04352723A (Otsuka, "Akathisia treatment"), RU2756614C1,
  CN121687376A (title hits).
- WO only, not verifiable here: WO1996021437A1 (US member US5670539A kept), WO2003073212A2
  (US/EP members kept), WO2021252741A1 and WO2023240186A1 (US member kept), WO2013004249A1,
  WO2012163365A1, WO2017176652A2, WO1999034799A1, WO1999034800A1 and the other WO hits.
- Not opened: the remaining claims-field hits whose Google snippet showed akathisia only in the
  description or inside long disease lists (e.g. US11040029B2, US12011674B2, the GPR52, mGluR,
  CRF1 and 5-HT6 compound families).

## Court cases (`cases.json`)

### Sources and what happened to the planned ones
- **CourtListener**: its REST API now refuses anonymous requests (v4 search: 401
  "Authentication credentials were not provided"; v3: 403 "Anonymous users don't have
  permission"), and its website search sits behind a CloudFront block for scripts (403), as does
  Justia (Cloudflare challenge) and FindLaw. WebFetch got 403 from both. Nothing was tried
  beyond that; no account or token was used.
- **Discovery** therefore used web search (WebSearch, US results), including searches limited
  to courtlistener.com so the result titles named opinions:
  `akathisia opinion`; `akathisia court decision defendant murder OR involuntary intoxication OR
  insanity medication`; `akathisia wrongful death failure to warn antidepressant antipsychotic
  summary judgment`; plus open searches for `"akathisia" Zoloft OR Paxil suicide Daubert expert
  Healy` and the Dolin appeal.
- **Verification** read the opinion text itself from:
  - the **Caselaw Access Project** static archive (Harvard Law School Library; the published
    reporters, CC0): `https://static.case.law/<reporter>/<volume>/CasesMetadata.json` to find
    the case by first page, then `.../cases/<file>.json` for the full text (`url` points to the
    same text as HTML, `.../html/<file>.html`);
  - **GovInfo** (official U.S. Courts opinion PDFs published by the GPO), e.g.
    `https://www.govinfo.gov/content/pkg/USCOURTS-ilnd-1_12-cv-06403/pdf/USCOURTS-ilnd-1_12-cv-06403-6.pdf`.
  For each kept case: court, decision date, docket and citation come from that record; the
  number of akathisia mentions was counted in the text; the outcome is taken from the order or
  disposition paragraph; the summary was written from the opening paragraph, the akathisia
  passages and the disposition.

### Inclusion rule
A decision is kept when akathisia matters to what the court decided or to the claim or defence
it was ruling on (a causation theory, a warning claim, a defence theory, or a side effect the
court weighed), and the opinion text itself mentions akathisia. Decisions that never mention
akathisia are left out even when the litigation was about it; their outcome is recorded under
`related` of the case they belong to.

`summary` and `outcome` describe only what the opinion says. Nothing characterises the parties
beyond the record.

### Counts
- Candidate decisions examined in full text: 44 (35 in the Caselaw Access Project, 8 GovInfo
  opinions in the Dolin district docket and the Seventh Circuit's Dolin opinion). One further
  citation tried (377 F. Supp. 2d 1024, thought to be Witczak v. Pfizer) was not that case.
- **Kept: 11** (8 product-liability decisions on SSRIs, 2 criminal, 1 involuntary medication).

### Checked and left out
- Opinion does not mention akathisia: Estates of Tobin v. SmithKline Beecham, 164 F. Supp. 2d
  1278 (D. Wyo. 2001) (post-trial ruling; the earlier expert ruling is unpublished and was not
  found in an open source); Dolin v. GlaxoSmithKline, 901 F.3d 803 (7th Cir. 2018) (kept as
  `related`); Motus v. Pfizer, 358 F.3d 659 (9th Cir. 2004) (kept as `related`); Mason v.
  SmithKline Beecham, 596 F.3d 387 (7th Cir. 2010); Colacicco v. Apotex, 432 F. Supp. 2d 514
  (E.D. Pa. 2006); Giles v. Wyeth, 500 F. Supp. 2d 1063 (S.D. Ill. 2007); Dietz v. SmithKline
  Beecham, 598 F.3d 812 (11th Cir. 2010); Sell v. United States, 539 U.S. 166 (2003); United
  States v. Weston, 255 F.3d 873 (D.C. Cir. 2001); Bennett v. Madakasira, 821 So. 2d 794 (Miss.
  2002); Mazella v. Beals, 27 N.Y.3d 694 (2016); Potter v. Eli Lilly, 926 S.W.2d 449 (Ky.
  1996); five Ninth, Third and Fourth Circuit forced-medication appeals (Ruiz-Gaxiola,
  Hernandez-Vasquez, Grape, Evans, Watson); Dolin district rulings Dkt. 73, 348, 451, 539, 560
  and 707.
- Akathisia mentioned only in passing (a side-effect list, a quotation, or the complaint) and
  not part of what was decided: Riggins v. Nevada, 504 U.S. 127 (1992) (one sentence quoting
  Harper); Rennie v. Klein, 653 F.2d 836 (3d Cir. 1981); Myers v. Alaska Psychiatric Institute,
  138 P.3d 238 (Alaska 2006); United States v. Onuoha, 820 F.3d 1049 (9th Cir. 2016); Ackermann
  v. Wyeth, 526 F.3d 203 (5th Cir. 2008); Laisure-Radke v. Par Pharmaceutical, 426 F. Supp. 2d
  1163 (W.D. Wash. 2006); Rimbert v. Eli Lilly, 577 F. Supp. 2d 1174 (D.N.M. 2008) (negligence
  per se ruling); Dolin v. SmithKline Beecham, 62 F. Supp. 3d 705 (N.D. Ill. 2014) (complaint
  theory only; the ruling is on brand-name liability); Dolin Dkt. 341 (2015, one mention).
- Vacated: United States v. Charters, 829 F.2d 479 (4th Cir. 1987) discusses akathisia but the
  panel opinion was vacated on rehearing en banc; not listed.
- Found by search but not verified in an open primary source (so not listed): People v. Hari
  (Cal. Ct. App.), State v. Butler (La. Ct. App.), People v. Mark W., Brennan v. Cass County
  Health, Forsyth v. Eli Lilly (D. Haw. 1998, unpublished).

`State v. Pittman` is the weakest inclusion: akathisia appears only in the court's account of
the defence's SSRI evidence. It is kept because the brief names criminal-responsibility
defences and the decision ruled on that evidence; its `relevance` says exactly this.

## Papers (`papers.json`): PubMed

Worker W12, brief `docs/briefs/W12-verified-literature.md`. Compiled 2026-11-22.

A supplement to the 62 PubMed records in `js/lit-data.js` (the cureallaka grounding set, which
stays untouched). No PMID is in both: `tools/derive-verified.js` reads `js/lit-data.js` and refuses
an overlap. Every field was copied from the PubMed record, not written from memory.

### Searches (NCBI E-utilities, no key, 2026-11-22)
`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=5000&term=<query>`,
at most 3 requests a second, `tool=akathisia-ai-verify`, no email or key sent.

| | Query | PubMed count |
|---|---|---|
| Q1 | `akathisia[ti] OR "Akathisia, Drug-Induced"[majr]` | 1,116 |
| Q2 | `akathisia[tiab] AND (meta-analysis[pt] OR systematic review[pt])` | 151 |
| Q3 | `akathisia[tiab] AND (retracted publication[pt] OR retraction of publication[pt] OR expression of concern[pt])` | 2 |

Q2 catches reviews whose title doesn't name akathisia (23 of its 151 are also in Q1). Q3 is the
retraction check. The union is 1,246 PMIDs.

Two traps found while building Q1:
- `akathisia[majr]` does **not** search the akathisia heading: PubMed maps it to "Psychomotor
  Agitation" (4,574 records). The MeSH heading must be written out: `"Akathisia, Drug-Induced"[majr]`
  (850 records).
- Indexers have applied "Akathisia, Drug-Induced" as a major topic to papers that are not about
  akathisia: emergence agitation after sevoflurane or desflurane anaesthesia in children, tardive
  dyskinesia studies, amphetamine or opioid hyperactivity in rodents, levodopa dyskinesia. So the
  MeSH heading is recorded (`basis: "mesh-major"`) but never counts as proof on its own.

Records were then read in full:
- `efetch.fcgi` (POST, `db=pubmed&retmode=xml`, 200 PMIDs a call): title, authors, journal, issue
  date, DOI, PMCID, language, publication types, MeSH headings, abstract, and the
  CommentsCorrections links (RetractionIn, ExpressionOfConcernIn, ErratumIn, UpdateIn/UpdateOf).
  1,245 article records came back; the 1,246th PMID, 30137828, is a PubMed Book record
  ("Akathisia.", book accession NBK519543, publication type Study Guide), not a journal article.
- `esummary.fcgi` (`version=2.0`, one POST of the 150 kept PMIDs) as a cross-check of title,
  journal, year, DOI, author count and publication types. 0 differences.
- Europe PMC REST search
  `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC:MED AND (EXT_ID:<pmid> OR ...)&resultType=lite&format=json&pageSize=1000`
  (100 PMIDs a call) for `citedByCount`, used to rank narrative reviews and stored as
  `epmcCitedBy` (a snapshot on the checked date; it grows).

### Inclusion rules
1. **About akathisia.** Akathisia (also the old spelling "akathesia") is in the title. Or, when
   the title doesn't name it, the abstract names akathisia, or the Barnes Akathisia Rating Scale,
   in its aims, hypothesis or outcome measures **and** reports an akathisia result or conclusion.
   A mention as background or as an example ("adverse events (e.g., activation, akathisia)") is not
   enough. The MeSH major topic alone is not enough (see above).
2. **A peer-reviewed journal article in PubMed**, English-language record with an English title.
   Not a letter, comment, editorial, erratum, news item, meeting abstract or book chapter.
3. **No single-patient or two-patient case reports.** Case series of three or more patients
   (counted in the abstract) are eligible.
4. **A trial of a drug given for another condition, where akathisia is one adverse effect among
   several, is out** unless akathisia is in the title. Those trials belong to the compounds list
   (ClinicalTrials.gov), where akathisia as a safety endpoint is already recorded.
5. **Not retracted, no expression of concern**: PubMed publication types and the
   RetractionIn / ExpressionOfConcernIn links were checked for every candidate. Errata are noted.
6. **Updated reviews**: only the latest version (the one PubMed links with UpdateOf and no UpdateIn).
7. **Not already in `js/lit-data.js`.**

### Selection: breadth over volume
Inside the eligible pool:
- every systematic review and meta-analysis that meets rule 1;
- every trial of a drug tested to treat or prevent akathisia (randomized, controlled or
  uncontrolled), and the emergency-department and anaesthesia trials on infusion rate,
  premedication and antiemetic-induced akathisia;
- measurement: scale development and validation papers and the research diagnostic criteria;
- epidemiology and clinical features: incidence, prevalence and risk-factor studies with akathisia
  in the title, across settings (inpatients, clozapine, community samples, first-episode cohorts,
  Parkinson's disease, cancer chemotherapy);
- named topics: antidepressants, suicidality, violence and forensic reports, withdrawal and tardive
  akathisia, mechanism (iron, genetics, sleep, imaging, challenge studies, animal models);
- narrative reviews: in each decade, the most cited in Europe PMC with akathisia in the title, plus
  reviews that fill a topic (history of the concept, SSRIs, animal models, tardive nosology) and the
  Canadian treatment guideline (29685069);
- every eligible paper published 2024-2026.

That gave 164 records; 14 were then trimmed as redundant with a kept record (list below), to stay
near the brief's 150. **Kept: 150.**

### Fields
- `pmid`, `doi`, `pmcid`: from the PubMed ArticleIdList (`doi` 133 of 150, `pmcid` 21; `null` when
  PubMed has none). `url` is `https://pubmed.ncbi.nlm.nih.gov/<pmid>/`.
- `title`: PubMed's ArticleTitle, verbatim (with its final full stop).
- `authors`: the first three as PubMed lists them (surname and initials), then "et al." when there
  are more; `authorCount` is the full count. Names are verbatim, including two misspellings in
  PubMed itself, left as PubMed has them so the field matches the record: 1869866 lists "Longragan C"
  (the same author is "Loneragan C" in 8104097 and other records) and 15495022 lists "Bacalcthuk J"
  ("Bacaltchuk J" in 11869614).
- `journal`, `journalAbbrev`: the journal title and ISO abbreviation from the record.
- `year`: the year of the journal issue (PubDate; for the few records with only a MedlineDate, its
  first year). An article published online earlier keeps its issue year.
- `pubmedTypes`: PubMed's own publication types (without "Journal Article").
- `type`, one of:

  | type | meaning | n |
  |---|---|---|
  | meta-analysis | pooled quantitative analysis (PubMed Meta-Analysis or Network Meta-Analysis, or "meta-analysis" in the title) | 16 |
  | systematic review | systematic search without pooling, including Cochrane reviews | 8 |
  | guideline | recommendations from a graded evidence review | 1 |
  | RCT | randomized controlled trial | 29 |
  | RCT secondary analysis | an analysis inside a randomized trial's cohort; PubMed indexes these as RCTs | 4 |
  | controlled trial | compared with placebo or another treatment, randomization not stated | 10 |
  | uncontrolled trial | open-label or single-blind, no concurrent comparison group | 10 |
  | cohort | patients followed over time, prospective or retrospective | 8 |
  | case-control | patients with akathisia compared with controls | 5 |
  | cross-sectional | one-time survey or prevalence study | 18 |
  | observational | observational, design not stated in the abstract | 1 |
  | case series | three or more patients described | 6 |
  | measurement study | development or validation of a rating instrument | 5 |
  | experimental | laboratory or animal experiment | 1 |
  | review | narrative review | 24 |
  | clinical report | no abstract in PubMed; design can't be told beyond the title | 4 |

  PubMed's publication types decide it where they settle the design. Otherwise the type was read
  from the abstract, and the `verified` note says so and lists PubMed's types. Records without an
  abstract are typed from the title.
- `topics`, one or more of (assigned by reading the title and abstract):

  | topic | covers | n |
  |---|---|---|
  | treatment | treating akathisia once present | 59 |
  | prevention | preventing it (premedication, infusion rate) | 12 |
  | measurement | rating scales, diagnostic criteria, instrumental measures, under-recognition | 11 |
  | epidemiology | incidence, prevalence, risk factors | 37 |
  | phenomenology | clinical features, subjective experience, differential diagnosis | 24 |
  | mechanism | pathophysiology: iron, genetics, sleep, imaging, challenge studies, animal models | 24 |
  | antipsychotic | caused by antipsychotics or other dopamine blockers given as antipsychotics | 88 |
  | antidepressant | caused by antidepressants (SSRIs, tricyclics) | 11 |
  | antiemetic | caused by antiemetics (metoclopramide, prochlorperazine, droperidol) | 20 |
  | suicidality | suicidal ideation or behaviour | 9 |
  | legal | violence, aggression, forensic questions | 4 |
  | withdrawal | akathisia on withdrawing a drug | 4 |
  | tardive | tardive or chronic akathisia | 11 |
  | pediatric | children or adolescents as the study population | 3 |

- `basis`: why the record counts as about akathisia: `title`, `mesh-major`, `abstract` (rule 1).
  title + MeSH 96, title only 41, abstract only 7, MeSH + abstract 6.
- `epmcCitedBy`: Europe PMC citation count on 2026-11-22.
- `checked`, `verified`: date and a note on how the record was read and why it is included.

### Counts
- 1,246 PMIDs found; 1,245 journal-article records (1 PubMed Book record left out).
- 38 already in `js/lit-data.js`, skipped. 31 of them meet the inclusion rules: 30 with
  akathisia in the title that are not case reports, 2864031, 2877708, 2884889, 2567492, 2574607 (Barnes 1989, the rating
  scale), 2576321, 1980375, 1681561, 1349458, 1534178, 9316669, 7481574, 7559375, 9748542, 10448449,
  12404546, 12570226, 15505135, 16497273, 17502777, 17805218, 19289334, 19378382, 24286228,
  29796037, 32444336, 37075639, 38451521, 38869177, 42349828, and the five-patient case series
  2549018 (Lipinski 1989, fluoxetine). Of the other 7, 6 are single-patient reports or a case
  conference (1979500, 9517914, 17187000, 17974927, 34566725, 42019954) and 18344731, a systematic
  review of extrapyramidal effects without akathisia in the title, was not assessed. The other 24
  `lit-data` PMIDs did not come up in the searches (akathisia is not in their title or MeSH major
  topics): mostly neuroscience papers cited for mechanism.
- Of the remaining 1,207: 297 letters, comments, editorials, errata or retracted records; 71 not in
  English; 251 tagged Case Reports (5 of these are case series of three or more patients and were
  kept); 588 screened.
- All 588 were screened by title. The abstract was read for every record kept, for every record
  without akathisia in the title that might be about it, and for the borderline cases below.
- Of the 588: **145 kept** (plus the 5 case series: **150**). Not kept: 119 of the Q2-only reviews
  (akathisia only as background or as one adverse effect; 7 Q2-only records were kept), 161
  records found only through the MeSH heading that fail rule 1 (32 on anaesthetic emergence
  agitation, 22 with dyskinesia in the title, the rest mostly other agitation, hyperactivity and
  movement-disorder papers, plus the abstract-rule drops listed below), and 163 records with
  akathisia in the title that were not selected under the breadth rules above: smaller or less
  cited observational studies and reviews, single cases not tagged Case Reports (15 by their
  title), and the items listed below. Re-running Q1 and filtering out the PMIDs in `papers.json`
  and `js/lit-data.js` gives the next candidates.
- Kept by type, topic and year band: see the tables above; by year 3 before 1980, 25 in 1980-89,
  38 in 1990-99, 34 in 2000-09, 23 in 2010-19, 16 in 2020-23, 11 in 2024-26.

### Dropped after reading, and why
- Abstract does not make akathisia a subject (rule 1): 9394873 (no akathisia in the abstract;
  MeSH only), 8027412 (akathisia only as an example), 41074960 (background), 29454493 (tardive
  syndromes; no akathisia in the abstract), 20513652 (only "BARS data were limited"), 19000340
  ("information on akathisia was limited"), 27395403 (akathisia in the aim, no akathisia result),
  3346196, 7929020, 29061415, 1603294, 7884018, 10470391, 29358037, 20135898, 17242588, 12691483
  (no akathisia in the abstract), 12046640, 32871538, 8724326, 9359953, 12801428 (background or a
  one-line definition).
- Akathisia one of several outcomes in trials of a drug given for something else (rule 4):
  18204344, 27835715, 25056368, 26299293, 26116494.
- Superseded versions of an updated Cochrane review (rule 6): 12137709 and 14974032 (the 2006
  version, 17054182, is kept).
- Meeting abstract: 43010308 (CNS Spectrums 29(5):498-499: two pages laid out as a structured
  abstract with reference superscripts; judged a congress abstract, not a full paper).
- No abstract and a two- or three-page item whose kind can't be told: 27405006, 42460733, 32362371.
- Title not in English: 39581752 (PubMed lists the language as English, but the title is Czech).
- Duplicate report: 6718636 (Psychopharmacology Bulletin 1984, same title as the full paper in
  Archives of General Psychiatry, 6497564, which is kept).
- Retracted (Q3), neither eligible anyway: 41601611 (case report, retracted 2026), 27227402 (ECT
  meta-analysis, retracted 2016). No kept record has a retraction or an expression of concern;
  `node tools/derive-verified.js --recheck` re-reads the 150 summaries and flags any new one.
- Trimmed as redundant with a kept record: 2906947, 8105819, 9642972, 7838916, 16078203, 18044412,
  26488676, 8794604, 34337722, 15602112, 12782915, 36603355, 18779773, 10593450.

### Doubtful or worth knowing
- 23226054 and 27138119 are forensic case series from one expert-witness practice; the causal
  claims (antidepressants, CYP450 variants, homicide and suicide) are the authors'. Kept as case
  series under the `legal` topic, which has little else.
- 2574191 is tagged `pediatric` for "older adolescents and young adults"; 16648965 for "adolescent
  patients" (mean age 19.6). Pediatric work where akathisia is the subject is scarce in PubMed;
  reviews of antipsychotics in youth mention it only in passing.
- 6497564 and 10499947 are incidence studies that PubMed indexes as Controlled Clinical Trial;
  PubMed's type was kept. 9088885 is indexed as Clinical Trial but describes a prospective
  naturalistic study, so it is typed `cohort`.
- 7952993 is typed `observational`: the abstract gives no design.
- 4795181, 234073, 29498 and 2564626 have no abstract in PubMed; they are typed `clinical report`.

## Grounding set (`grounding.json`): the 62 papers in `js/lit-data.js`, re-read in PubMed

Worker W20, brief `docs/briefs/W20-papers-and-counts.md`. Compiled 2026-11-22.

`js/lit-data.js` is the cureallaka grounding set: the papers the hypothesis graph cites. 61 came
from the grounding pass's evidence index (`akathisia-site/_handoff/cache/akasynth/evidence-index.json`,
resolved against PubMed on 2026-09-22); Barnes 1989 (2574607) was added by hand later with its
corrected PMID (PROGRESS.md, S2-R56). That file has no checked date, DOI, design or topics per
record, so the literature page couldn't show them next to the 150 survey papers. Each of the 62 was
re-read so that every paper on the site shows its source and the date it was checked.
`js/lit-data.js` itself is unchanged (`tools/derive-data.js` owns it); the literature page shows
the PubMed fields below instead.

### How each record was read (2026-11-22, no key)
- E-utilities `efetch.fcgi` (POST, `db=pubmed&retmode=xml`, the 62 PMIDs in one call,
  `tool=akathisia-ai-verify`): title, authors, journal, issue year, DOI, PMCID, publication
  types, MeSH headings, abstract and the CommentsCorrections links. 62 journal-article records came
  back.
- `esummary.fcgi` (`version=2.0`) as a cross-check of title, year, DOI, author count and
  publication types: 0 differences.
- Europe PMC REST search (`SRC:MED AND (EXT_ID:<pmid> OR ...)`, `resultType=lite`) for
  `citedByCount`, stored as `epmcCitedBy`: 62 of 62.
- No record has a retraction, an expression of concern, an erratum or an update link, and none is
  typed Retracted Publication. 9 have CommentIn links. `node tools/derive-verified.js --recheck`
  re-reads all 212 papers.
- Compared with `js/lit-data.js`: one record differs. 2574607 (Barnes 1989, the hand-added one) is
  "1989 Jan", "The British Journal of Psychiatry", "Barnes TRE" there; PubMed has 1989 May (vol 154,
  pp 672-6), "The British journal of psychiatry : the journal of mental science" and "Barnes TR".
  The other 61 match (titles, journals, years, first authors); 6 differ only in a leading zero of
  the day.

### Fields
The same as `papers.json` ("Papers" above): `pmid`, `doi` (53 of 62), `pmcid` (9), `title`,
`authors` (first three, then "et al."), `authorCount`, `journal`, `journalAbbrev`, `year`,
`pubmedTypes`, `type`, `topics`, `epmcCitedBy`, `url`, `checked`, `verified`. There is no `basis`.
Instead:
- `scope: "background"` on 23 records whose subject is not akathisia: it is not in the title, not
  in the abstract, and not a MeSH major topic (none of them came up in the survey's search Q1). They
  are neuroscience and pharmacology papers the grounding pass cites for a mechanism hypothesis
  (accumbens anatomy, interoception, receptor occupancy, iron and dopamine in rats, a tetrabenazine
  trial in Huntington's disease, an addiction review). Their only topic is `mechanism`. The page
  marks them "Background, not about akathisia".
- The other 39 are about akathisia by the survey's rule 1: in the title (36); MeSH major topic
  with "chronic restlessness" in the title (17974927); or named in the abstract's aims or outcomes
  with an akathisia result (18344731, a systematic review with akathisia NNTH; 32246399, a review
  whose main conclusion is about akathisia risk).
- `claimedBy` is not stored here; `tools/derive-verified.js` copies it from `js/lit-data.js` into
  `js/papers-data.js`, with each hypothesis's name from `js/models-data.js`.

### Design and topics
W12's vocabularies and rules (see "Papers"), with one addition: **`case report`**, a single-patient
report (the grounding set keeps them; the survey leaves them out). PubMed's publication types decide
the design where they settle it; otherwise it was read from the abstract, and the `verified` note
says which and lists PubMed's types. As in the survey, PubMed's Controlled Clinical Trial and
Randomized Controlled Trial are kept even where the study is not a treatment trial: 10762522
(CSF ferritin in restless legs syndrome against healthy controls) stays `controlled trial`, and
17653532 and 23728612 (PET receptor occupancy in healthy volunteers) stay `RCT`. All three are
background papers.

| type | n | | type | n |
|---|---|---|---|---|
| meta-analysis | 7 | | cross-sectional | 1 |
| systematic review | 2 | | observational | 1 |
| RCT | 10 | | measurement study | 1 |
| controlled trial | 2 | | case series | 2 |
| uncontrolled trial | 4 | | case report | 6 |
| experimental | 8 | | review | 18 |

Read from the abstract (PubMed's types don't settle it): 2574607 measurement study (scale and
inter-rater reliability); 2549018 case series (five patients; PubMed: Case Reports); 1980375
uncontrolled trial (single-blind, ten patients, no comparison group); 12404546 systematic review
("an extensive systematic search", no pooling); 29796037 RCT ("a comparative, double-blind,
randomized trial"); 2567492 case series (retrospective analysis of 52 patients); 1681561 and 2576321
uncontrolled trial (pilot treatment data, no comparison group stated); 15748841 uncontrolled trial
(open deep brain stimulation, six patients); 2864031 cross-sectional (82 outpatients assessed once);
8866769 observational (summarises PET studies, design not stated); 18703671, 11470560, 2966886,
9748542, 1534178, 11509198, 8552109, 18083778 experimental (rat, post-mortem tissue, cell, human
challenge or reflex-physiology experiments). 42349828 is a meta-analysis by its title ("A systematic
review and meta-analysis"; PubMed lists only Review), following the survey's rule for "meta-analysis" in the title.

Topics (assigned from title and abstract): mechanism 35 (23 of them background), antipsychotic 31,
treatment 20, epidemiology 8, phenomenology 7, tardive 5, measurement 2, antidepressant 2, legal 1,
suicidality 1.

`grounding.json` was built by a one-off script from the PubMed and Europe PMC responses plus the
design and topic table above; `tools/derive-verified.js` refuses the file if any PMID of
`js/lit-data.js` lacks a record, if a record names a PMID outside it or one also in `papers.json`,
or if any record lacks a PubMed `url`, an ISO `checked` date or a `verified` note.

## Recheck, 2026-12-05 (sweep worker W4s2)

Every record was re-read at its source two weeks after it was compiled, with the same keyless public
sources; only public ids and URLs were sent.
- **Papers (212).** E-utilities `efetch.fcgi` (XML) and `esummary.fcgi` (`version=2.0`), POST, 200 PMIDs a
  call: title, journal, ISO abbreviation, issue year, first three authors, author count, DOI, PMCID and
  publication types unchanged for all 212; no RetractionIn, ExpressionOfConcernIn, ErratumIn or UpdateIn link
  and no Retracted Publication type. Crossref (`https://api.crossref.org/works/<doi>`, the 186 DOIs): every DOI
  registered (doi.org handle API) and none with an `updated-by` entry (retraction, correction or expression of
  concern, from the publisher or from Retraction Watch). 42309205 is still ahead of print.
- **Trials (60).** API v2 full records: status, phase, enrolment, start date, sponsor, conditions, title,
  interventions, primary outcomes and the results flag unchanged. NCT07734493 posted an update on 2026-12-02,
  so its `lastUpdate` changed too (its `verified` note says so). All 60 records carry `checked` 2026-12-05
  (the other 59 were moved by W4s3 from the same recheck; their last-update dates are unchanged, so their
  registry records have not changed since 2026-11-21, and their `verified` notes are unchanged because
  nothing in them was corrected).
- **Patents (21).** The Google Patents pages (3 s apart) and the 4 EPO XML documents: number, title, assignee,
  dates and Google's legal status unchanged, except that Google spells US5399565A's title "therof" where the
  record has "thereof" (not changed: the USPTO front page was not re-read). US7851478B2 (the grant of
  US20090105277A1) passed its adjusted expiration date, 2026-11-26; Google still gives "Active". The EPO
  Register and Espacenet answered with a script challenge, EPO OPS refused anonymous access and the USPTO Open
  Data Portal API needs a key, so legal status is still Google's.
- **Court decisions (11).** The Caselaw Access Project case JSON and the GovInfo MODS metadata: name, decision
  date, citation, court and docket unchanged.
- Every outbound link the pages render resolves: no 404 and no dead host. doi.org redirected every DOI to
  its publisher (78 of the 186 publisher pages answer scripts with 403). PubMed answers scripts with a cookie
  page (HTTP 203), so the PMIDs were confirmed through E-utilities; the CourtListener search link answers 403
  to scripts and was not opened in a browser.
