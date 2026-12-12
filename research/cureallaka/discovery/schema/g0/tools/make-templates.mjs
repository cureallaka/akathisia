// make-templates.mjs -- T1 s2 (R2): writes G0/templates/W<n>-v1.txt for n in {1..7, 9}, each
// = Appendix A of discovery/schema/HANDOFF-2026-10-03.md with {{WING_SCOPE}} replaced by the
// wing's paragraph from Appendix B, verbatim. Asserts each is < 5,800 characters.
//
// usage: node make-templates.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, ROOT } from "./lib.mjs";

// ---- Appendix A (verbatim, lines 407-437 of HANDOFF-2026-10-03.md; trailing newline added) ----
const APPENDIX_A = `I am building a map of the biology of drug-induced akathisia (acute, tardive, withdrawal-emergent, and persistent after the causative drug is stopped). This question covers one part of that map. {{WING_SCOPE}}

TASK: list published findings that connect entities of this kind to akathisia, or to each other in the context of akathisia or of the drugs that cause it, one finding per record. Include null results and findings that count against a connection, not only positive ones. Animal, cell and related-condition findings are welcome when labelled as such. Prefer primary studies; include a review or meta-analysis only when it reports a pooled result.

STRICT RULES
1. Every record cites one real paper: first author, year, journal, exact title. Do not give PMIDs or DOIs.
2. QUOTE is one sentence copied verbatim from that paper's ABSTRACT that states the finding. If you cannot quote the abstract, leave the record out.
3. One finding per record. At most 30 records. Fewer is fine; never pad.
4. FROM and TO each name exactly one entity: a protein or gene (official human gene symbol where one exists), a cell type, a brain region, a connection between two regions written as "REGION A -> REGION B", a biological process, a drug or compound, a symptom or sign, or akathisia itself. Never a list or a class of several entities.
5. Use only the allowed values listed for each field.

FORMAT each record exactly like this, with a blank line between records and nothing else inside the list:

RECORD 1
FROM: <entity>
FROM_KIND: PROTEIN | CELL_TYPE | REGION | CONNECTION | PROCESS | COMPOUND | SYMPTOM | AKATHISIA
RELATION: AGONIZES | ANTAGONIZES | BINDS | MODULATES_POSITIVELY | MODULATES_NEGATIVELY | INHIBITS_TRANSPORT | UPREGULATES | DOWNREGULATES | EXPRESSED_IN | PROJECTS_TO | CAUSES | CONTRIBUTES_TO | EXACERBATES | PREVENTS | TREATS | FAILS_TO_TREAT | INDUCES | PREDISPOSES_TO | CO_OCCURS_WITH
TO: <entity>
TO_KIND: <one of the FROM_KIND values>
CLAIM: <one sentence: what the paper found>
POLARITY: SUPPORTS | NULL_RESULT | CONTRADICTS
FORM: ACUTE | TARDIVE | WITHDRAWAL_EMERGENT | PERSISTENT_POST_WITHDRAWAL | CHRONIC_UNSPECIFIED | UNCLASSIFIABLE | MIXED
STAGE: INDUCTION | MAINTENANCE | PERSISTENCE | NOT_STATED
SCOPE: AKATHISIA | EPS_GENERAL | OTHER_CONDITION
SPECIES: HUMAN | ANIMAL | IN_VITRO
REF: <first author> | <year> | <journal> | <exact title>
QUOTE: "<one verbatim sentence from the abstract>"

POLARITY: SUPPORTS = the paper reports the connection stated by FROM, RELATION and TO; NULL_RESULT = the paper looked for it and found none; CONTRADICTS = the paper reports evidence against it. STAGE: INDUCTION = how akathisia starts; MAINTENANCE = what keeps it going while the drug continues; PERSISTENCE = what keeps it going after the drug is stopped; NOT_STATED if the paper does not say. SCOPE: AKATHISIA if the finding is about akathisia itself; EPS_GENERAL if it is about extrapyramidal side effects in aggregate without separating akathisia; OTHER_CONDITION if it is about a different condition (for example restless legs syndrome or Parkinson disease).

After the records, add a section headed GAPS: connections of this kind that, as far as you can tell, have never been studied in any form of akathisia, one per line. GAPS lines are not records and need no reference.
`;

// ---- Appendix B (verbatim scope paragraphs, lines 442-449 of HANDOFF-2026-10-03.md) ----
const SCOPES = {
  W1: "This part covers MOLECULES: receptors, transporters, ion channels, enzymes, and intracellular signalling or iron-handling proteins, and how they change or act in akathisia.",
  W2: "This part covers CELL TYPES: specific populations of neurons and glia (for example striatal projection neurons of the direct and indirect pathways, striatal interneurons, midbrain dopamine neurons, noradrenergic and serotonergic brainstem neurons, and glial cells), and what changes in them.",
  W3: "This part covers BRAIN REGIONS AND CONNECTIONS: regions and the projections or loops between them (for example cortico-basal ganglia-thalamic loops, midbrain-to-striatum projections, brainstem monoamine projections, and cerebellar connections).",
  W4: "This part covers WHOLE SYSTEMS: neurotransmitter systems and body-wide systems considered as a whole (for example the dopamine, noradrenaline, serotonin, acetylcholine, adenosine, opioid, glutamate and GABA systems; iron homeostasis; the stress-hormone axis; immune and inflammatory signalling; sleep and circadian regulation). Name the system's key molecule or process as the entity.",
  W5: "This part covers THE SUBJECTIVE EXPERIENCE of akathisia: inner restlessness, the urge to move, dysphoria, anxiety, irritability, and associations with suicidal thinking or behaviour, and what has been found to modulate these.",
  W6: "This part covers THE OBSERVABLE MOTOR SIGNS of akathisia: shifting weight, rocking, pacing, crossing and uncrossing the legs, inability to sit or stand still, and related movement phenomena, and what has been found to modulate these.",
  W7: "This part covers TIME COURSE AND PERSISTENCE: onset latency, the effects of dose and of dose changes, duration, resolution, and especially akathisia that persists after the causative drug is reduced or stopped, together with any biological process reported to change over that time course.",
  W9: "This part covers DRUGS AND THEIR TARGETS: medicines or compounds reported to cause, worsen, prevent or relieve akathisia, and the molecular target or mechanism through which a paper attributes that effect.",
};

const outDir = path.join(G0, "templates");
fs.mkdirSync(outDir, { recursive: true });
for (const [wing, scope] of Object.entries(SCOPES)) {
  const tpl = APPENDIX_A.replace("{{WING_SCOPE}}", scope);
  if (tpl.includes("{{WING_SCOPE}}")) throw new Error("placeholder not replaced");
  if (tpl.length >= 5800) throw new Error(`${wing} template too long: ${tpl.length} chars (cap 5800)`);
  fs.writeFileSync(path.join(outDir, `${wing}-v1.txt`), tpl);
  console.log(`${wing}-v1.txt ${tpl.length} chars`);
}
console.log(`wrote ${Object.keys(SCOPES).length} template(s) -> ${path.relative(ROOT, outDir)}`);