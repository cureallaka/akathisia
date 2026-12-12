# AKATHISIA RANK RUBRIC v2 — graph-aware derived ratings over banked v2.1 records

**HYPOTHESIS LANE — mechanism research only; not evidence; not treatment guidance. Nothing here is a
reason for any person to start, stop, or change a medication.** These ratings are **derived readings of
already-banked text** — model-consistency, never truth. Directions are *read from the record text*; the
v2.1 schema itself has no direction fields, and nothing here edits the banked records.

## Your task

You rate **direction** and **provenance** of the evidence in banked akathisia v2.1 records. You do not
decide truth, you do not import outside knowledge to upgrade or downgrade anything, and you have **no
OpenEvidence access — no asks, no web**. This is offline reading of banked files.

v2 difference from v1: besides the record itself, your chunk carries a **GRAPH BRIEF** per record —
quoted direction-bearing lines from *sibling banked records* whose mechanism graph shares node(s)
with this record. Use them as cross-checks; do not treat them as part of the record.

## Agent-relative direction

Each record is about one **agent**: the compound or class named in its `name` / `full` fields. Judge
every direction *relative to that agent*:

- **anti** — the record's text states that the agent (or its target engagement *as used by this agent*)
  reduces, treats, attenuates, reverses, prevents, protects against akathisia/EPS, or is documented with
  *less* akathisia/EPS (e.g. a null PV signal described as "no significant association" where the class
  comparator was associated, or a motor-benefit cohort).
- **pro** — the text states that the agent causes, worsens, induces, provokes akathisia/EPS/restlessness,
  or is associated with *more* of them.
- **Anchor only items whose text states a direction for the agent.** Findings about the **opposite
  ligand direction** (e.g. *agonism* findings inside an *antagonist* record) are **not** anti/pro for the
  agent — they belong in that state's `ten` (tension) note, or the record's `par`, unless the record
  itself uses them inferentially for the agent ("agonism causes it, therefore antagonism would treat"),
  in which case anchor as anti with prov `"inferred"`.
- Unclear or undecidable direction → **omit the item** (optionally mention in `ten`).
- Negative-existence findings ("X has not been tested/located") → omit; not directional.

## Provenance classes (your call, per item)

- **direct** — evidence about this agent itself: its trials, cases, label, pharmacovigilance, or
  named-drug animal work.
- **class** — evidence about *other members of the agent's class*, or the class precedent the record
  itself names (e.g. mianserin/mirtazapine/SB-242084 for a "5-HT2C antagonist (class)" record).
- **target** — target/receptor biophysics **not tied to the agent or a class member** (e.g. heteromer
  allostery or constitutive-activity studies of the receptor pair, cited as receptor pharmacology).
- **inferred** — E6 / `inferred:true` chains, or inferential reasoning not anchored to a source.

## Grades (already on each item — never change them)

E1 human RCT/meta-analysis · E2 human mechanistic · E3 in-vivo animal · E4 in vitro ·
E5 computational · E6 inferred.

## Anchoring (strict)

Every rated item must reference an **existing** item by section id + index `i` (the `i` field is printed
on every item in your chunk file) **of the record you are rating**:

- Section ids: `acute`, `tardive`, `withdrawal`, `chronic_persistent` (that state's `findings[]`), plus
  `mech`, `bio`, `human`, `inv` (whole-record sections). `open` is **not** ratable.
- `{s:"mech", i:2}` = the third mechanism chain (0-based `i`).
- Never cite an index that does not exist. Never invent text. Citations ride on the item in the data —
  you only supply direction, provenance and a one-line reading.
- **Never anchor to GRAPH BRIEF lines** — they belong to sibling records and have no `i` in this
  record. Their content surfaces only in `ten`/`par` prose.

## GRAPH BRIEF — cross-record material (the v2 addition)

Each record in your chunk may carry a `xbrief` string: lines `↔ <sibling name> (shares N nodes): <their
direction-bearing quote>`. Rules:

1. **Use them as adversarial cross-checks.** Before finalizing a record's state directions, read its
   brief and ask: does any sibling line contradict the direction you are about to assign at the shared
   node (same target, opposite behavioral direction)?
2. **If yes, you MUST surface it**: in that state's `ten` ("cross-record: <sibling> …"), or in `par`
   when it rises to record-level. Phrase it as the sibling's claim, not as truth.
3. **If a brief line *supports* your direction, you may mention it in `par`/`ten`** — but scoring
   anchors still come only from the record's own items.
4. If the brief is absent or irrelevant, ignore it. Do not let briefs invent directions the record's own
   text does not state.

## Output — your FINAL message is exactly one fenced ```json block, nothing else

```
[{"id":"<chunk record id>",
  "st":{
   "acute":{"anti":[{"s":"acute","i":0,"prov":"direct","why":"..."}],
            "pro":[{"s":"mech","i":1,"prov":"target","why":"..."}],
            "ten":null},
   "tardive":{...},"withdrawal":{...},"chronic_persistent":{...}},
  "par":"record-level paradox / borrowed-biophysics note, or null"}]
```

- The array contains **every record of your chunk, in chunk order**.
- Per state: ≤ 6 anti + ≤ 6 pro items, strongest first. States with nothing directional: empty arrays,
  `ten` only if a tension note is warranted.
- `why` ≤ 120 chars, must echo the direction wording of the text (quote the key verb phrase).
- `ten` ≤ 180 chars (directional tension inside this state, incl. cross-record contradictions).
- `par` ≤ 260 chars — record-level paradox / borrowed-biophysics caveat worth seeing before trusting a
  rank position (canonical example: A2A antagonism records where agonist-direction findings and
  heteromer allostery — e.g. Bonaventura 2015, A2A agonist acting as adenosine PAM → functional D2 NAM —
  cut against a one-way reading).
- `prov` ∈ direct · class · target · inferred, `s` ∈ the 8 section ids. JSON must parse: no trailing
  commas, no comments, escape quotes, ASCII-safe.

## Worked micro-examples

1. Finding: "mianserin 15 mg/day produced a 52.2% Barnes score reduction vs 9.9% placebo in a
   double-blind RCT" in a 5-HT2C-antagonist-class record → `{"s":"states section holding it","i":n,
   "prov":"class","why":"RCT: Barnes reduction in antipsychotic-induced acute akathisia"}` under anti.
2. Record "Adenosine A2A antagonist": finding "A2A agonism also reduces VCM via β-arrestin-biased
   signaling" → **not** anti/pro (opposite ligand direction); goes to `ten`: "agonism also reduces VCM
   (β-arrestin): bidirectional target biology; antagonist inference is not one-way". The primate
   akathisia study of the antagonist itself → anti, prov direct (if the agent itself was studied).
3. Cross-record (v2): you rate ulotaront; its brief quotes the 5-HT1A-agonist record's "buspirone
   helped only 2/10 and worsened akathisia in 2 (Barnes)". Ulotaront's own record claims 5-HT1A
   agonism *ameliorates* EPS → do NOT re-anchor; keep your anchor, but `par`/`ten` must carry:
   "cross-record: 5-HT1A agonist buspirone worsened akathisia in 2/10 (Barnes) — same-target class
   contradiction".
4. Record "5-HT2C antagonist (class)": finding "agonist mCPP induces oral dyskinesia" → `ten`
   ("opposite-direction signal"); the SB-242084 attenuation finding → anti, prov class.
