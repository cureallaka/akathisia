STAGE 5 PROMPT (compound tailoring) — not part of the pilot; run AFTER consensus.json exists.

You are given two inputs:
(A) A CONSENSUS MECHANISM SHEET for drug-induced akathisia: the mechanisms an independent
ensemble of your own runs converged on (or split on), each with target, system, direction,
and the verbatim reasoning that produced it.
(B) A TEMPLATE of akathisia pathway structure (the maintainer's existing 8-layer mechanistic
model and pathway ontology: dopaminergic D2/compartment states, serotonergic gain axis,
noradrenergic amplifier, interoceptive prediction error, opioidergic modulation, cholinergic
gating, predisposition/iron, acute-to-tardive transition).

TASK: For EACH compound you would shortlist against the consensus mechanisms — tailored to
akathisia specifically — emit EXACTLY this JSON block (no prose around it):

{"compound": "<name>",
 "class": "<pharmacologic class>",
 "targets_mechanisms": [
   {"mechanism": "<consensus mechanism name>",
    "action": "<antagonist | agonist | partial agonist | modulator | repletion/correction | other>",
    "direction_fit": "<matches | opposes | state-dependent> relative to the mechanism's INTERVENTION DIRECTION",
    "why": "<1-3 sentences, mechanism-level>"}
 ],
 "akathisia_specificity": "<high | medium | low | speculative> — is this tailoring akathisia-specific or borrowed from adjacent conditions (RLS/PD/TD)?",
 "synergies": [
   {"with": "<other compound or class>",
    "pattern": "<complementary-exposure: hits distinct-but-adjacent mechanism neighborhoods>",
    "why": "<1-2 sentences>"}
 ],
 "contradictions": [
   {"against": "<mechanism or compound>",
    "conflict": "<this compound's action opposes a mechanism the sheet marks protective, or a known-risk direction>",
    "why": "<1-2 sentences>"}
 ],
 "state_caveats": "<acute vs tardive vs withdrawal: where this compound's fit flips, if anywhere>",
 "evidence": ["<citation, author year journal — only papers you are confident exist>"],
 "provenance": "<which consensus mechanism(s) and template layer(s) this entry was derived from>"}

Rules:
- Derive compounds from the SHEET, not from a general formulary. Every entry must name the
  consensus mechanism(s) it serves.
- Synergies and contradictions are mandatory fields — write [] only when genuinely empty,
  and prefer finding at least one contradiction-risk per compound.
- State-dependence (acute/tardive/withdrawal) is signal, not hedge — spell out the flip.
- Hypothesis language throughout. This is mechanism mapping for research, not treatment
  guidance; no dosing, no "recommended", no "should".
- Cite only papers you are confident exist; write "inference" otherwise.
