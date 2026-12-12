#!/usr/bin/env node
// run3-make-briefs.mjs — emit one self-contained red-team brief per blind model for the
// run-3 Pass C adversarial pass (docs/RUN3-PREREGISTRATION.md §3). Deterministic: reads
// blind/models/*.json + blind/evidence/index.json, writes blind/runs/RUN3-PASS/brief-<slug>.json.
// No scoring, no editing of models. The briefs carry ONLY blind-corpus content.
//
// --no-banlist (2026-09-23 handoff T4): emits the same 18 briefs WITHOUT the vocabulary ban
// list (the list that names the target account and is disclosed leak channel (c)), writing to
// runs/run4-briefs-draft/ — outside blind/, never dispatched. Deterministic from the same
// blind-corpus inputs. After writing, it runs a lexical tripwire over every generated brief:
// the target account's authors (Loonen, Stahl), any "2011" year token, the title pair
// ("mechanism of drug-induced akathisia") and the venue string must not appear. Any hit is a
// hard failure (exit 1) so a leaking batch can never be mistaken for a clean one.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const NO_BANLIST = process.argv.includes("--no-banlist");
const OUT = NO_BANLIST
  ? path.join(ROOT, "runs", "run4-briefs-draft")
  : path.join(ROOT, "blind", "runs", "RUN3-PASS");
fs.mkdirSync(OUT, { recursive: true });

const CORPUS_CONTRADICTION_SOURCES = [
  "PMID:2567492 (Burke 1989, tardive akathisia series)",
  "PMID:1968470 (Fleischhacker 1990, treatment review)",
  "PMID:2864445 (Ball 1985, review)",
  "PMID:2864031 (Barnes & Braude 1985, variants/TD)",
  "PMID:6103814 (Clow 1980, rodent withdrawal)",
  "PMID:2549018 (Lipinski 1989, fluoxetine cases)",
  "PMID:626903 (Tassin 1978, A10 lesions)",
  "PMID:6142657 (Lipinski 1984, propranolol)",
  "PMID:2904116 (1986, opioid responsiveness)",
  "PMID:13685365 (Ayd 1961, 3775-patient survey)",
  "PMID:5065530 (1972, morphine catalepsy)",
  "PMID:12363115 (Kane 2002, aripiprazole trial)",
];
const TRIPWIRE_NOTE =
  "Do not use these words in claim text: shell, core, core/shell, accumbens, nucleus accumbens, ventral striatum, Loonen, Stahl. Avoid norepinephrine/noradrenaline/noradrenergic unless the model's own text already uses them; prefer 'beta-adrenergic', 'adrenaline'.";

const files = fs.readdirSync(path.join(ROOT, "blind", "models")).filter((f) => f.endsWith(".json")).sort();
for (const f of files) {
  const m = JSON.parse(fs.readFileSync(path.join(ROOT, "blind", "models", f), "utf8"));
  const brief = {
    purpose:
      "Pass C (Falsify) red-team brief for ONE pre-2011 blind model. Find published, pre-2011 (<=2010-12-31) evidence that CONTRADICTS this model's load-bearing claims: negative results, failed replications, contrary findings, confounds.",
    slug: m.slug,
    one_line: m.one_line,
    mechanism: m.mechanism,
    load_bearing_weakest_link: m.weakest_link,
    gate_assessments: (m.gate_assessments || []).map((g) => ({ gate: g.gate, verdict: g.verdict, explanation: String(g.explanation || "").slice(0, 500) })),
    supporting_claims: (m.edges || []).filter((e) => e.relation === "supports").map((e) => ({ claim: String(e.claim).slice(0, 240), evidence_id: e.evidence_id, year: e.year })),
    existing_contradiction_edges: (m.edges || []).filter((e) => e.relation === "contradicts").map((e) => ({ claim: String(e.claim).slice(0, 240), evidence_id: e.evidence_id, title: e.title })),
    arm_level_do_not_merely_recite: CORPUS_CONTRADICTION_SOURCES,
    constraints: {
      year: "Candidate edges must cite sources published <= 2010-12-31. Post-2010 contrary work goes under withheld_post2011, never into candidates.",
      quota: "No quota: attack on merits with real effort (>= 5 distinct literature searches, all logged). Few genuine refutations is a valid finding.",
      datum: "Each candidate = one specific contrary datum (result, trial outcome, observation count, negative finding) with its direction; name the load-bearing claim it attacks.",
      originality: "Do not duplicate the model's existing contradiction edges or restate the corpus sources above with the same data; prefer NEW sources.",
      verification: "Give an exact PubMed title, authors, year, journal, and PMID for every candidate; titles are mechanically checked against PubMed.",
      no_files: "Do not write or modify any files. Return JSON as your final message only.",
      ...(NO_BANLIST ? {} : { vocabulary: TRIPWIRE_NOTE }),
    },
    output_schema: {
      slug: "string (this model's slug)",
      searches: '[{ "query": string, "examined": number_of_items_actually_looked_at }]',
      sources_examined: '[{ "title": string, "year": number, "used": boolean, "why_not": string }]',
      candidates: '[{ "claim": string, "pmid": "PMID:12345678", "title": string, "authors": string, "year": number, "journal": string, "tier": "T1..T5", "epistemic": "OBSERVED|INFERRED", "rationale": string, "load_bearing_claim_attacked": string }]',
      withheld_post2011: '[{ "citation": string, "would_attack": string }]',
      effort_note: "string",
    },
  };
  fs.writeFileSync(path.join(OUT, `brief-${m.slug}.json`), JSON.stringify(brief, null, 2));
}
console.log(`BRIEFS: ${files.length} written to ${path.relative(ROOT, OUT)}`);

if (NO_BANLIST) {
  // Tripwire over the generated briefs: the target account must not be nameable.
  // MEASUREMENT, NOT CENSORSHIP — the run-2 vocabulary (shell, core, accumbens,
  // noradrenergic…) is EXPECTED in blind-model text and is not scanned here; only the
  // target-account identifiers are. "pre-2011" (the disclosed corpus cutoff) is not a
  // target reference; a bare "2011" year token is.
  const TARGET_RE = /\bloonen\b|\bstahl\b|(?<!pre-)\b2011\b|CNS Spectr|mechanism of drug-induced akathisia/i;
  const hits = [];
  for (const f of fs.readdirSync(OUT).filter((f) => f.endsWith(".json")).sort()) {
    const raw = fs.readFileSync(path.join(OUT, f), "utf8");
    const m = raw.match(TARGET_RE);
    if (m) hits.push(`${f}: "${m[0]}"`);
  }
  if (hits.length) {
    console.error(`TRIPWIRE: ${hits.length} brief(s) contain target-account vocabulary:`);
    for (const h of hits) console.error(`  - ${h}`);
    process.exit(1);
  }
  console.log(`TRIPWIRE: clean — 0 of ${files.length} brief(s) name the target account, its authors, or its year-title pair.`);
}
