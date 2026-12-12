#!/usr/bin/env node
// run3-check-candidates.mjs — mechanical pre-screen of a run-3 Pass C return file BEFORE
// curation/insertion. Flags, per candidate: missing/invalid fields, tripwire vocabulary in
// claim text, PMID format, duplicate evidence_id already on the model (either relation),
// duplicate PMID within the same return. NO judgment here (FOUND-vs-AUTHORED-style curation
// is the auditor's); this only catches mechanical defects early.
// With --resolve, additionally looks every candidate PMID up via NCBI E-utilities and prints
// the record's title/pubdate beside the claimed title/year (verification itself stays with
// tools/ground.mjs at insertion time).
// Usage: node tools/run3-check-candidates.mjs <return-<slug>.json> [--resolve]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const file = process.argv[2];
const resolve = process.argv.includes("--resolve");
if (!file) { console.error("usage: run3-check-candidates.mjs <return.json> [--resolve]"); process.exit(1); }
const r = JSON.parse(fs.readFileSync(path.resolve(file), "utf8"));
const slug = r.slug || path.basename(file).replace(/^return-/, "").replace(/\.json$/, "");
const model = JSON.parse(fs.readFileSync(path.join(ROOT, "blind", "models", slug + ".json"), "utf8"));
const existing = new Set((model.edges || []).map((e) => e.evidence_id));
const TERMS = /\bshells?\b|\bcores?\b|core\s*\/\s*shell|\baccumbens\b|nucleus\s+accumbens|ventral\s+striatum|\bloonen\b|\bstahl\b|\bnoradrenergic\b|\bnorepinephrine\b|\bnoradrenaline\b/i;

const cands = Array.isArray(r.candidates) ? r.candidates : [];
const seen = new Set();
let issues = 0;
console.log(`== ${slug}: ${cands.length} candidate(s) ==`);
for (const [i, c] of cands.entries()) {
  const probs = [];
  if (!/^PMID:\d+$/.test(String(c.pmid || ""))) probs.push("bad PMID format");
  if (existing.has(c.pmid)) probs.push("evidence_id already on model");
  if (seen.has(c.pmid)) probs.push("duplicate PMID within return");
  seen.add(c.pmid);
  for (const fld of ["claim", "title", "tier", "epistemic", "year", "authors"]) if (!c[fld]) probs.push(`missing ${fld}`);
  if (!["OBSERVED", "INFERRED"].includes(c.epistemic)) probs.push("epistemic not OBSERVED/INFERRED");
  if (!/^T[1-5]$/.test(String(c.tier))) probs.push("tier not T1-T5");
  if (Number(c.year) > 2010) probs.push(`claimed year ${c.year} > 2010`);
  if (TERMS.test(String(c.claim || ""))) probs.push("tripwire vocabulary in claim");
  if (!c.rationale && !c.load_bearing_claim_attacked) probs.push("no rationale/claim-attacked");
  if (probs.length) issues++;
  console.log(`[${i}] ${c.pmid} ${probs.length ? "FLAGS: " + probs.join("; ") : "clean"}`);
  console.log(`    claim: ${String(c.claim || "").slice(0, 150)}`);
  console.log(`    title: ${c.title || "?"} | ${c.authors || "?"} | ${c.year || "?"} | ${c.journal || "?"} | ${c.tier} ${c.epistemic}`);
}
const withheld = Array.isArray(r.withheld_post2011) ? r.withheld_post2011 : [];
console.log(`withheld_post2011: ${withheld.length}`);
for (const w of withheld) console.log(`  - ${String(w.citation || "").slice(0, 140)}`);
console.log(issues ? `SUMMARY: ${issues} candidate(s) flagged for curation` : "SUMMARY: all candidates mechanically clean");

if (resolve && cands.length) {
  const { execSync } = await import("node:child_process");
  console.log(`\n-- PMID resolution (E-utilities) --`);
  const ids = cands.map((c) => c.pmid.slice(5));
  for (let i = 0; i < ids.length; i += 40) {
    const batch = ids.slice(i, i + 40);
    const out = execSync(`node -e "fetch('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id=${batch.join(",")}&retmode=json').then(r=>r.json()).then(j=>{for(const id of ${JSON.stringify(batch)}){const x=j.result&&j.result[id];console.log(id+' | '+(x?(x.pubdate+' | '+(Array.isArray(x.title)?x.title.join(' '):x.title)):'NOT FOUND'))}})"`, { encoding: "utf8" });
    console.log(out.trim());
  }
  console.log("(compare each resolved title/pubdate with the candidate's claimed title/year above)");
}
