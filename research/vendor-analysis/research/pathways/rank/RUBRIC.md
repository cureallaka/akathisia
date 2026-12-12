# AKATHISIA RANK RUBRIC v1 — derived ratings over banked v2.1 records

**HYPOTHESIS LANE — mechanism research only; not evidence; not treatment guidance. Nothing here is a
reason for any person to start, stop, or change a medication.** These ratings are **derived readings of
already-banked text** — model-consistency, never truth. Directions are *read from the record text*; the
v2.1 schema itself has no direction fields, and nothing here edits the banked records.

## Your task

You rate **direction** and **provenance** of the evidence in banked akathisia v2.1 records. You do not
decide truth, you do not import outside knowledge to upgrade or downgrade anything, and you have **no
OpenEvidence access — no asks, no web**. This is offline reading of banked files.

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
on every item in your chunk file):

- Section ids: `acute`, `tardive`, `withdrawal`, `chronic_persistent` (that state's `findings[]`), plus
  `mech`, `bio`, `human`, `inv` (whole-record sections). `open` is **not** ratable.
- `{s:"mech", i:2}` = the third mechanism chain (0-based `i`).
- Never cite an index that does not exist. Never invent text. Citations ride on the item in the data —
  you only supply direction, provenance and a one-line reading.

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
- `why` ≤ 160 chars, must echo the direction wording of the text (quote the key verb phrase).
- `ten` ≤ 220 chars (directional tension inside this state, e.g. bidirectional target biology).
- `par` ≤ 300 chars — record-level paradox / borrowed-biophysics caveat worth seeing before trusting a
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
3. Record "5-HT2C antagonist (class)": finding "agonist mCPP induces oral dyskinesia" → `ten`
   ("opposite-direction signal"); the SB-242084 attenuation finding → anti, prov class.
