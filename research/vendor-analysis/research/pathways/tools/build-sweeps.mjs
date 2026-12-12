// Builds the sweep-mined topics view (IDEAS.md §3 "[M] Sweep-mined topics"): a per-compound digest of
// what its located PubMed literature says (the abstract excerpts that name the compound), plus a
// cross-compound topic index over a curated regex concept list, plus a graph-absence cross-check
// (which topics recur in the located literature but never surface in the extracted pathway graphs).
//   → pathways/data/sweeps.js   window.SWEEPS = {...}   (viewer: ../sweeps.html, hash-routed #topics / #compounds)
// ZERO OpenEvidence asks, ZERO network fetches: every byte comes from disk.
//
// ============================================================================================
// CANONICAL SELECTION RULE (found by reading how existing tooling consumes audit/sweeps/)
// ----------------------------------------------------------------------------------------
// <id>.json           round-1 PubMed sweep, written by tools/pass2.mjs (line 94) as {…res, nextId,
//                     listed, prompt}; pass2.mjs re-reads exactly this file's `prompt` to fire the
//                     t3 literature turn (line 140) — the ONLY on-disk sweep consumption anywhere in
//                     tools/ (grepped for 'sweeps' / 'audit/sweeps': pass2.mjs, redo.mjs only).
// <id>.redo.json      round-2 corrected sweep, written by tools/redo.mjs (line 62, turn t6) for the
//                     ~95 items whose first literature round was faulty (README: "the first round's
//                     PubMed search was faulty; 24% of listed papers off-topic"). Its candidates
//                     deliberately drop every paper already cited or already judged in round 1
//                     (redo.mjs buildPrompt: `res.candidates.filter(p => !judged.has(p.pmid))`).
//                     redo.mjs never reads the file back — it sends the in-memory prompt.
// <id>.superseded.json  displaced faulty round-1 sweeps (cbt101, ma5, sana; kept purely for
//                     provenance after the sweep-terms.json corrections of 2026-10-03). NOT canonical.
//
// RULE ADOPTED: canonical sweep records = every `audit/sweeps/*.json` EXCEPT `*.superseded.json`
// → <id>.json (round 1) and <id>.redo.json (round 2 redo) when present. Where a compound has both,
// the two rounds are carried as SEPARATE sweep records in the digest and are never merged into one
// candidate list: the redo candidates are a filtered subset of a later sweep (already-judged papers
// removed), so concatenating them would misrepresent what either round actually located. Round 2 is
// labeled "redo (corrected terms)" everywhere it is shown. The three superseded files are counted
// and named in the payload's notes so their exclusion is auditable.
// ============================================================================================
//
// Topic matching is STRING-LEVEL and MODEL-FREE: the curated regexes below (same shape and policy as
// tools/condition-concepts.mjs — {id,label,theme,regex}, case-insensitive, direction-agnostic) are
// tested against the stored candidate EXCERPT text only (the compound-naming abstract sentences,
// exactly as PubMed delivered them). Titles are not searched for topics: a title-only record (no
// excerpt) contributes to the digest but not to the topic index. Both polarities match on purpose
// ("anxiolytic" and "anxiogenic", "hepatotoxicity" and "hepatoprotection") — the excerpt text itself
// carries the direction, and nothing here rewrites it.
//
// Graph-coverage cross-check (per topic, computed at build time):
//   - topics that map to curated condition-rollup concepts (CONCEPT_MAP below): covered iff any
//     mapped concept has hits in data/condition-rollup.json (byConcept.<id>.counts.n > 0, built by
//     tools/build-condition-rollup.mjs over the indication / adverse_effect / clinical_effect /
//     phenotype node labels of ALL 241 merged graphs, overflow included); compound count = number
//     of distinct compounds across those concepts' hit lists.
//   - all other topics: a case-insensitive string scan of data/terms.js (window.PATHWAYS_TERMS —
//     the lowercased labels of every indication / adverse_effect / clinical_effect / phenotype node
//     in all merged graphs, overflow nodes included, written by tools/build-data.mjs line 119).
//   Covered = at least one match; compound count = number of matching compounds.
//   WHAT THIS SCAN IS NOT: it does NOT read mechanism/target-layer node labels or edge notes —
//   both sources cover only the condition/effect/phenotype vocabulary the roll-up is defined over.
//   "Absent from the graphs" therefore means: no curated concept hit AND no label match in that
//   vocabulary — a topic could still appear in a graph's mechanism-layer nodes. The methods note in
//   sweeps.html states this verbatim.
//
// Deterministic by construction: fixed iteration orders, sorted output, no timestamp, no Math.random.
// Two consecutive runs are byte-identical (self-checked at the bottom of main()).
// usage: node tools/build-sweeps.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(ROOT, ...p);
const read = f => fs.readFileSync(P(f), "utf8");
const readJson = f => JSON.parse(read(f));

// ---------------------------------------------------------------------------
// Curated sweep-excerpt topic list — mirrors tools/condition-concepts.mjs
// ({id,label,theme,regex}; every regex commented with example corpus labels from
// audit/sweeps/ excerpts). Independent flags; overlaps by design ("tardive
// dyskinesia" hits both dyskinesia_tardive and eps_motor). 40 topics.
// ---------------------------------------------------------------------------
export const THEMES = [
  "Mood & anxiety",
  "Cognition & neurodegeneration",
  "EPS & motor",
  "Sleep & arousal",
  "Addiction & reinforcement",
  "Receptor & transmitter systems",
  "Cell & molecular",
  "Metabolic & endocrine",
  "Somatic & safety",
];

export const TOPICS = [
  // ---- Mood & anxiety ----
  { id: "depression_mood", label: "Depression & mood", theme: "Mood & anxiety",
    // "did not significantly reduce anxiety symptoms … trends toward reduction in depression scale scores";
    // "depressive-like behavior"; "anhedonia". Lookbehinds keep physiologic "respiratory/CNS depression"
    // out of the mood concept (same guard as the roll-up's major_depression); "antidepressant" alone
    // is not a hit — excerpt text saying "depression/depressive/anhedonia" is.
    regex: /(?<!respiratory )(?<!CNS )\bdepress(?!ant)|\bMDD\b|anhedoni/i },
  { id: "anxiety", label: "Anxiety", theme: "Mood & anxiety",
    // "anxiolytic drug"; "anxiety symptoms in opioid-dependent individuals"; "anxiogenic effect".
    regex: /\banxi/i },
  { id: "psychosis_schizophrenia", label: "Psychosis & schizophrenia", theme: "Mood & anxiety",
    // "schizophrenia-like symptoms"; "psychosis (reversible)"; "hallucinations"; "antipsychotic-".
    regex: /psychos|psychotic|schizophren|hallucinat|antipsychotic/i },
  { id: "mania_bipolar", label: "Mania & bipolar", theme: "Mood & anxiety",
    // "mania / activation"; "hypomania"; "bipolar depression augmentation".
    regex: /\bmani(?:a|c)\b|hypoman|bipolar/i },

  // ---- Cognition & neurodegeneration ----
  { id: "cognition_memory", label: "Cognition & memory", theme: "Cognition & neurodegeneration",
    // "enhances cognition"; "memory impairment"; "learning & memory"; "amnesic effect".
    regex: /\bcognit|\bmemory|learning|amnes/i },
  { id: "alzheimers_dementia", label: "Alzheimer's & dementia", theme: "Cognition & neurodegeneration",
    // "Alzheimer's disease / cognitive impairment (candidate indication)"; "vascular dementia".
    regex: /alzheimer|dementia/i },
  { id: "neuroprotection", label: "Neuroprotection", theme: "Cognition & neurodegeneration",
    // "dopaminergic neuroprotection"; "neuroprotective effect"; "neuroprotection / anti-apoptosis".
    regex: /neuroprotect/i },
  { id: "stroke_cerebral", label: "Stroke & cerebral ischemia", theme: "Cognition & neurodegeneration",
    // "ischemic stroke recovery"; "MCAO/reperfusion"; "cerebrovascular insufficiency".
    regex: /stroke|cerebral ischem|cerebrovascul|\bMCAO\b/i },
  { id: "adhd", label: "ADHD & attention", theme: "Cognition & neurodegeneration",
    // "ADHD (investigational)"; "attention-deficit / hyperactivity disorder".
    regex: /\bADHD\b|attention[- ]deficit/i },

  // ---- EPS & motor (the akathisia program's home turf) ----
  { id: "parkinsons_disease", label: "Parkinson's disease", theme: "EPS & motor",
    // "Parkinson's disease (investigational)"; "parkinsonism"; "anti-parkinsonian potential".
    // Maps to both rollup concepts `parkinsonism` (EPS sign) and `parkinsons_disease` (indication),
    // exactly as the roll-up's two same-regex concepts do.
    regex: /parkinson/i },
  { id: "eps_motor", label: "EPS & motor signs", theme: "EPS & motor",
    // "EPS-like motor effect (catalepsy)"; "dystonia-like motor perturbation"; "tremorgenic effect";
    // "dyskinesia"; "bradykinesia"; "rigidity / cogwheel". Parkinson(-ism) is its own topic above,
    // so this matcher stays on the other EPS signs.
    regex: /dyskines|extrapyramidal|dystoni|\btremor|cataleps|bradykines|\brigidity/i },
  { id: "akathisia", label: "Akathisia", theme: "EPS & motor",
    // "akathisia / motor restlessness"; "inner restlessness (akathisia)". Small but project-critical.
    regex: /akathisi/i },
  { id: "dyskinesia_tardive", label: "Dyskinesia & tardive", theme: "EPS & motor",
    // "L-DOPA-induced dyskinesia"; "tardive dyskinesia"; "tardive (adverse)".
    regex: /dyskinesi|tardive/i },

  // ---- Sleep & arousal ----
  { id: "sleep_circadian", label: "Sleep & circadian", theme: "Sleep & arousal",
    // "sleep-onset latency"; "insomnia / sleep disruption"; "circadian phase advance"; "somnolence".
    regex: /\bsleep|insomni|somnolen|circadian|\bWASO\b/i },
  { id: "orexin", label: "Orexin / hypocretin", theme: "Sleep & arousal",
    // "orexin receptor antagonism"; "HCRTR2"; "hypocretin neurons".
    regex: /orexin|hcrtr|hypocretin/i },

  // ---- Addiction & reinforcement ----
  { id: "abuse_dependence", label: "Abuse, dependence & withdrawal", theme: "Addiction & reinforcement",
    // "opioid-dependent individuals"; "marijuana dependence"; "withdrawal syndrome"; "abuse liability";
    // "craving"; "relapse"; "self-administration". (Curated roll-up concept: addiction_sud.)
    regex: /withdrawal|dependence|addict|craving|abuse|relapse|substance use|use disorder|self-administration|reinstate/i },
  { id: "reward", label: "Reward & motivation", theme: "Addiction & reinforcement",
    // "reward / motivation (food, alcohol, drugs)"; "conditioned place preference"; "reinforcement".
    // Deliberately separate from abuse_dependence: the curated roll-up's addiction_sud avoids bare
    // /reward/ (it would sweep every motivational phenotype), so this topic is unmapped and runs on
    // the terms.js label scan only.
    regex: /\breward|motivation|reinforc/i },

  // ---- Receptor & transmitter systems ----
  { id: "serotonin_5ht", label: "Serotonin (5-HT) system", theme: "Receptor & transmitter systems",
    // "5-HT1A receptor"; "serotonin syndrome"; "SSRI"; "serotonergic".
    regex: /serotonin|5-HT|\bSSRI\b|serotonerg/i },
  { id: "dopamine", label: "Dopamine system", theme: "Receptor & transmitter systems",
    // "dopaminergic neuroprotection"; "DRD2"; "dopamine release"; "dopamine-receptor hypersensitivity".
    regex: /dopamin/i },
  { id: "gaba_benzodiazepine", label: "GABA & benzodiazepine", theme: "Receptor & transmitter systems",
    // "α5 GABA(A)Rs"; "benzodiazepine-like withdrawal"; "GABAergic tone".
    regex: /\bGABA\b|benzodiazepin|gaberg/i },
  { id: "glutamate_nmda", label: "Glutamate / NMDA", theme: "Receptor & transmitter systems",
    // "NMDA receptor"; "AMPA/kainate"; "mGluR5"; "glutamatergic"; "excitotoxicity".
    regex: /glutamat|\bNMDA\b|\bAMPA\b|kainate|\bmGlu\b|excitotox/i },
  { id: "cholinergic", label: "Cholinergic system", theme: "Receptor & transmitter systems",
    // "nicotinic acetylcholine receptors"; "muscarinic"; "cholinomimetic-induced tremor".
    regex: /cholinerg|acetylcholin|nicotinic|muscarinic/i },
  { id: "noradrenergic", label: "Noradrenaline & adrenergic", theme: "Receptor & transmitter systems",
    // "plasma levels of noradrenalin … reduced"; "α2-adrenergic"; "norepinephrine".
    regex: /noradrena|norepineph|\badrenerg/i },
  { id: "opioid", label: "Opioid system", theme: "Receptor & transmitter systems",
    // "opioid-dependent individuals"; "kappa-opioid receptor (KOR)"; "morphine analgesia".
    regex: /opioid|\bmorphine\b|\bKOR\b|\bMOR\b|\bDOR\b/i },
  { id: "cannabinoid", label: "Cannabinoid system", theme: "Receptor & transmitter systems",
    // "cannabinoid CB1 receptors"; "THC withdrawal"; "endocannabinoid".
    regex: /cannabinoid|\bTHC\b|\bCBD\b|endocannabinoid/i },

  // ---- Cell & molecular ----
  { id: "neuroinflammation", label: "Neuroinflammation & glia", theme: "Cell & molecular",
    // "neuroinflammation (reduced)"; "microglial activation"; "astrocyte dysregulation".
    // Maps to the curated roll-up concept `inflammation`, whose matcher deliberately includes
    // "neuroinflamm…" — same mapping decision here.
    regex: /neuroinflam|microgli|astrocyt/i },
  { id: "inflammation_cytokine", label: "Inflammation & cytokines", theme: "Cell & molecular",
    // "attenuation of ER stress, inflammation, and apoptosis"; "IL-6"; "TNF-α"; "anti-inflammatory".
    regex: /inflammat|anti-inflammatory|cytokin|interleukin|\bTNF\b|\bIL-?6\b|\bCRP\b/i },
  { id: "mitochondria", label: "Mitochondria", theme: "Cell & molecular",
    // "mitochondrial dysfunction"; "mitochondrial biogenesis"; "mitochondrially targeted peptide".
    regex: /mitochondri/i },
  { id: "oxidative_stress", label: "Oxidative stress & ROS", theme: "Cell & molecular",
    // "Nrf2-associated antioxidant defenses"; "oxidative stress"; "ROS/NLRP3/caspase-1".
    regex: /oxidat|antioxid|\bROS\b/i },
  { id: "apoptosis", label: "Apoptosis & caspases", theme: "Cell & molecular",
    // "Caspase-3-mediated apoptosis"; "anti-apoptotic"; "caspase-1".
    regex: /apopto|caspase/i },
  { id: "bdnf_trk", label: "BDNF / Trk & neurotrophins", theme: "Cell & molecular",
    // "BDNF"; "TrkB signaling"; "neurotrophic factor"; "NGF"; "GDNF".
    regex: /\bBDNF\b|neurotroph|\bNGF\b|\bTrk\b|\bGDNF\b/i },

  // ---- Metabolic & endocrine ----
  { id: "metabolism_obesity", label: "Metabolism & body weight", theme: "Metabolic & endocrine",
    // "body weight gain"; "improved insulin sensitivity / glucose tolerance"; "lipid profile";
    // "triglycerides"; "metabolic syndrome". Bare "metabol-" is NOT a stem here: a compound's own
    // hepatic metabolism (CYP) is a different subject that must not flag this topic.
    regex: /obesit|adipos|\bweight|body[- ]weight|\bBMI\b|\bglucose\b|insulin|glycemi|hyperglycem|hypoglycem|lipid|cholesterol|triglycerid|metabolic syndrome/i },
  { id: "neuroendocrine_hormones", label: "Hormones & HPA axis", theme: "Metabolic & endocrine",
    // "plasma levels of noradrenalin and cortisol … reduced"; "HPA axis"; "elevated prolactin";
    // "testosterone"; "melatonin"; "growth hormone"; "thyroid".
    regex: /cortisol|corticoster|prolactin|testosteron|estrogen|melatonin|thyroid|growth hormone|\bACTH\b|\bCRF\b|\bHPA\b|\bgonad/i },

  // ---- Somatic & safety ----
  { id: "cardiovascular_qt", label: "Cardiovascular & QT", theme: "Somatic & safety",
    // "human heart rate and the evoked cardiac response"; "QT prolongation"; "arrhythmia";
    // "cardiotoxicity"; "blood pressure"; "myocardial infarction". Direction-agnostic on purpose.
    regex: /cardio|\bheart\b|\bQT\b|arrhythmi|hypertens|hypotens|blood pressure|myocard|vascular|vasodilat/i },
  { id: "hepatotoxicity_liver", label: "Hepatotoxicity & liver", theme: "Somatic & safety",
    // "hepatotoxicity risk"; "liver injury"; "hepatic steatosis"; "transaminase elevation";
    // "hepatoprotection". Both polarities match — excerpt text carries direction.
    regex: /hepatotox|liver|hepatic|transaminas/i },
  { id: "nephrotoxicity_kidney", label: "Kidney & nephrotoxicity", theme: "Somatic & safety",
    // "cyclophosphamide-induced renal dysfunction"; "nephrotoxicity"; "kidney injury".
    regex: /renal|kidney|nephro/i },
  { id: "pain_analgesia", label: "Pain & analgesia", theme: "Somatic & safety",
    // "antinociception"; "pain behavior"; "allodynia"; "hyperalgesia"; "headache".
    regex: /\bpain|analges|antinocicept|nocicept|allodyni|hyperalgesi|headache/i },
  { id: "seizure_epilepsy", label: "Seizure & epilepsy", theme: "Somatic & safety",
    // "seizure suppression (anticonvulsant)"; "proconvulsant"; "epileptiform"; "status epilepticus".
    regex: /seizure|epilep|convuls|anticonvuls|epileptiform|ictogen/i },
  { id: "gut_microbiome", label: "Gut & microbiome", theme: "Somatic & safety",
    // "gut microbiota dysbiosis (microbiota-gut-brain axis)"; "ulcerative colitis";
    // "intestinal permeability"; "enteric".
    regex: /microbiota|microbiome|intestinal|colitis|\bgut\b|\bIBD\b|enteric/i },
  { id: "cancer_tumor", label: "Tumor & cancer", theme: "Somatic & safety",
    // "tumor growth & metastasis promotion"; "antitumor"; "carcinoma"; "antiproliferative".
    regex: /tumor|cancer|carcinom|antiproliferat|oncolog|neoplas/i },
];

// Topic → curated data/condition-rollup.json concept ids (39 concepts; see tools/condition-concepts.mjs).
// null ⇒ the topic runs on the data/terms.js label scan only (no curated concept covers it).
export const CONCEPT_MAP = {
  depression_mood: ["major_depression"],
  anxiety: ["anxiety"],
  psychosis_schizophrenia: ["schizophrenia_psychosis"],
  mania_bipolar: ["mania_bipolar"],
  cognition_memory: ["alzheimers_cognition"],
  alzheimers_dementia: ["alzheimers_cognition"],
  neuroprotection: ["neuroprotection"],
  stroke_cerebral: ["stroke"],
  adhd: ["adhd"],
  parkinsons_disease: ["parkinsonism", "parkinsons_disease"],
  eps_motor: ["extrapyramidal", "dyskinesia", "dystonia", "tremor", "catalepsy", "bradykinesia", "rigidity"],
  akathisia: ["akathisia"],
  dyskinesia_tardive: ["dyskinesia", "tardive"],
  sleep_circadian: ["insomnia_sleep"],
  orexin: null,
  abuse_dependence: ["addiction_sud"],
  reward: null,
  serotonin_5ht: null,
  dopamine: null,
  gaba_benzodiazepine: null,
  glutamate_nmda: null,
  cholinergic: null,
  noradrenergic: null,
  opioid: null,
  cannabinoid: null,
  neuroinflammation: ["inflammation"],
  inflammation_cytokine: ["inflammation"],
  mitochondria: null,
  oxidative_stress: null,
  apoptosis: null,
  bdnf_trk: null,
  metabolism_obesity: ["obesity_weight", "diabetes_glycemic"],
  neuroendocrine_hormones: null,
  cardiovascular_qt: ["cardiotoxicity", "hypotension_bp"],
  hepatotoxicity_liver: ["hepatotoxicity"],
  nephrotoxicity_kidney: null,
  pain_analgesia: ["pain_analgesia"],
  seizure_epilepsy: ["seizure_epilepsy"],
  gut_microbiome: null,
  cancer_tumor: null,
};

// ---------------------------------------------------------------------------
function buildOnce(items, rollup, terms) {
  const byId = new Map(items.map(it => [it.id, it]));
  const files = fs.readdirSync(P("audit", "sweeps")).filter(f => f.endsWith(".json")).sort();
  const sup = files.filter(f => f.endsWith(".superseded.json"));
  const canonical = files.filter(f => !f.endsWith(".superseded.json"));
  const notes = { superseded: sup, noSweepItems: [] };

  // ---- per-compound digest ----
  const compounds = [];
  const allCandidates = []; // {stem, file, round, idx, cand} for topic mining (deterministic order)
  const seenStems = new Set();
  for (const f of canonical) {
    const m = /^(.+?)(\.redo)?\.json$/.exec(f);
    const stem = m[1], round = m[2] ? 2 : 1;
    let j;
    try { j = readJson(path.join("audit", "sweeps", f)); }
    catch (e) { throw new Error(`unreadable sweep file ${f}: ${e.message}`); }
    seenStems.add(stem);
    let c = compounds.find(x => x.id === stem);
    if (!c) {
      const it = byId.get(stem);
      c = { id: stem, name: it ? it.name : stem, kind: it ? it.kind : null,
        families: it ? it.families || [] : [], vendors: it ? it.vendors || [] : [], sweeps: [] };
      compounds.push(c);
    }
    const cands = (Array.isArray(j.candidates) ? j.candidates : []).map(p => ({
      pmid: String(p.pmid ?? ""), title: String(p.title ?? ""), year: String(p.year ?? ""),
      journal: String(p.journal ?? ""), kind: p.kind ?? null,
      excerpt: String(p.excerpt ?? ""), novel: Array.isArray(p.novel) ? p.novel : [],
      score: typeof p.score === "number" ? p.score : null,
    }));
    cands.forEach((p, idx) => allCandidates.push({ stem, file: f, round, idx, p }));
    c.sweeps.push({
      file: f, round, terms: Array.isArray(j.terms) ? j.terms.map(String) : [],
      total: +j.total || 0, focused: !!j.focused, searched: +j.searched || 0,
      uncited: +j.uncited || 0, listedN: Array.isArray(j.listed) ? j.listed.length : 0,
      listedPmids: (Array.isArray(j.listed) ? j.listed : []).map(l => String(l?.pmid ?? "")),
      candidates: cands,
    });
  }
  compounds.sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0));
  for (const c of compounds) c.sweeps.sort((a, b) => a.round - b.round || (a.file < b.file ? -1 : 1));
  for (const it of items) if (!seenStems.has(it.id)) notes.noSweepItems.push(it.id);

  // ---- topic index (excerpt-level, string regex) ----
  const topics = [];
  const absent = [];
  for (const t of TOPICS) {
    const re = t.regex;
    const hitsByCompound = {};
    const examples = [];
    let hits = 0;
    for (const rec of allCandidates) {
      if (!rec.p.excerpt || !re.test(rec.p.excerpt)) continue;
      hits++;
      hitsByCompound[rec.stem] = (hitsByCompound[rec.stem] || 0) + 1;
      if (examples.length < 2) examples.push({ c: rec.stem, pmid: rec.p.pmid, title: rec.p.title, year: rec.p.year, journal: rec.p.journal, excerpt: rec.p.excerpt, file: rec.file });
      else { // second example prefers a DIFFERENT compound than the first, still deterministic
        if (examples.length === 2 && examples[1].c !== examples[0].c) continue;
        if (rec.stem !== examples[0].c && rec.stem !== (examples[1] ? examples[1].c : "")) {
          examples[1] = { c: rec.stem, pmid: rec.p.pmid, title: rec.p.title, year: rec.p.year, journal: rec.p.journal, excerpt: rec.p.excerpt, file: rec.file };
        }
      }
    }
    // ensure example 2 differs in compound from example 1 when any second compound exists
    if (examples.length === 2 && examples[0].c === examples[1].c) {
      const alt = allCandidates.find(r => r.p.excerpt && re.test(r.p.excerpt) && r.stem !== examples[0].c);
      if (alt) examples[1] = { c: alt.stem, pmid: alt.p.pmid, title: alt.p.title, year: alt.p.year, journal: alt.p.journal, excerpt: alt.p.excerpt, file: alt.file };
    }
    const cids = Object.keys(hitsByCompound).sort();
    // ---- graph-coverage cross-check ----
    let graph;
    const mapIds = CONCEPT_MAP[t.id] || null;
    if (mapIds) {
      const set = new Set(); let n = 0;
      for (const cid of mapIds) {
        const bc = rollup.byConcept[cid];
        if (!bc) throw new Error(`CONCEPT_MAP: topic ${t.id} maps to unknown rollup concept ${cid}`);
        n += bc.counts?.n || 0;
        for (const cp of bc.compounds || []) set.add(cp.id);
      }
      graph = { covered: n > 0, n: set.size, source: "rollup concepts: " + mapIds.join(", ") };
    } else {
      const hitsC = Object.keys(terms).filter(k => re.test(terms[k])).sort();
      graph = { covered: hitsC.length > 0, n: hitsC.length, source: "terms.js label scan (all merged graphs)" };
    }
    if (!graph.covered) absent.push(t.id);
    topics.push({
      id: t.id, label: t.label, theme: t.theme, regex: String(t.regex),
      concepts: mapIds, nCompounds: cids.length, hits,
      compounds: cids, hitsByCompound,
      graph, examples,
    });
  }
  for (const t of topics) if (t.nCompounds === 0) throw new Error(`topic ${t.id} matched no excerpt — curation error`);

  // ---- counts ----
  const candCount = allCandidates.length;
  const exCount = allCandidates.filter(r => r.p.excerpt && r.p.excerpt.trim()).length;
  const counts = {
    itemsTotal: items.length,
    compounds: compounds.length,
    sweeps: canonical.length,
    redoSweeps: canonical.filter(f => f.endsWith(".redo.json")).length,
    candidates: candCount,
    excerpts: exCount,
    titleOnly: candCount - exCount,
    topics: topics.length,
    topicsAbsent: absent.length,
  };
  return { counts, compounds, topics, absent, notes };
}

function main() {
  const items = readJson("items.json");
  if (!Array.isArray(items) || !items.length) throw new Error("items.json missing or empty");
  const rollup = readJson(path.join("data", "condition-rollup.json"));
  const termsSrc = read(path.join("data", "terms.js"));
  if (!/^window\.PATHWAYS_TERMS=/.test(termsSrc)) throw new Error("data/terms.js has no window.PATHWAYS_TERMS assignment");
  const terms = JSON.parse(termsSrc.replace(/^window\.PATHWAYS_TERMS=/, "").replace(/;\s*$/, ""));
  if (!rollup.byConcept || !rollup.concepts) throw new Error("condition-rollup.json lacks byConcept/concepts");

  // determinism self-check: two full builds from disk must be byte-identical
  const one = JSON.stringify(buildOnce(items, rollup, terms));
  const two = JSON.stringify(buildOnce(items, rollup, terms));
  if (one !== two) throw new Error("build is not deterministic within a process");

  const payload = JSON.parse(one);
  const out = { counts: payload.counts, notes: payload.notes, compounds: payload.compounds, topics: payload.topics, absent: payload.absent };
  const js = "window.SWEEPS=" + JSON.stringify(out) + ";\n";
  fs.mkdirSync(P("data"), { recursive: true });
  fs.writeFileSync(P("data", "sweeps.js.tmp"), js);
  fs.renameSync(P("data", "sweeps.js.tmp"), P("data", "sweeps.js"));
  const c = payload.counts;
  console.log(`sweeps.js: ${c.compounds} compounds, ${c.sweeps} canonical sweeps (${c.redoSweeps} redo), ${c.candidates} candidates, ${c.excerpts} excerpts, ${c.topics} topics, ${c.topicsAbsent} graph-absent; ${(js.length / 1048576).toFixed(1)} MB`);
  if (payload.notes.superseded.length) console.log(`superseded (excluded, provenance only): ${payload.notes.superseded.join(", ")}`);
  if (payload.notes.noSweepItems.length) console.log(`items without any sweep file: ${payload.notes.noSweepItems.join(", ")}`);
  console.log("topics:", payload.topics.map(t => `${t.id}=${t.nCompounds}cpd${t.graph.covered ? "" : " ABSENT"}`).join(", "));
}

main();
