#!/usr/bin/env node
// abstracts.mjs — fetch PubMed abstracts (efetch, rettype=abstract) for a list of PMIDs
// or DOIs (--doi <doi> ... resolves via esearch <doi>[doi]) and save them under
// evidence/abstracts/<pmid>.txt (or blind/evidence/abstracts/ with --blind).
// Usage: node tools/abstracts.mjs [--blind] [pmid ... | --doi 10.xxxx/yyy ...]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const BLIND = process.argv.includes("--blind");
const EVID = BLIND ? path.join(ROOT, "blind", "evidence") : path.join(ROOT, "evidence");
const OUTDIR = path.join(EVID, "abstracts");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const doiArgs = [];
const args = process.argv.slice(2);
for (let i = 0; i < args.length; i++) {
  if (args[i] === "--doi") { doiArgs.push(args[++i]); continue; }
}
let pmids = args.filter((a) => /^\d+$/.test(a));
for (const doi of doiArgs) {
  try {
    const res = await fetch(`https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=${encodeURIComponent(doi)}[doi]&retmax=3&retmode=json`);
    const j = await res.json();
    const ids = (j.esearchresult && j.esearchresult.idlist) || [];
    if (ids.length) { pmids.push(ids[0]); console.log(`DOI ${doi} -> PMID:${ids[0]}`); }
    else console.log(`DOI ${doi} -> NOT IN PUBMED`);
  } catch (e) { console.error(`DOI ${doi} ERR ${e.message}`); }
  await sleep(400);
}
if (!pmids.length) {
  const idxPath = path.join(EVID, "index.json");
  if (fs.existsSync(idxPath)) {
    const idx = JSON.parse(fs.readFileSync(idxPath, "utf8"));
    pmids = Object.keys(idx).filter((id) => /^PMID:\d+$/.test(id)).map((id) => id.slice(5));
  }
}
if (!pmids.length) {
  console.log("ABSTRACTS: no PMIDs to fetch.");
  process.exit(0);
}
fs.mkdirSync(OUTDIR, { recursive: true });
let fetched = 0, skipped = 0, missing = 0;
for (const pmid of pmids) {
  const out = path.join(OUTDIR, `${pmid}.txt`);
  if (fs.existsSync(out) && fs.statSync(out).size > 200) { skipped++; continue; }
  try {
    const url = `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=${pmid}&rettype=abstract&retmode=text`;
    const res = await fetch(url);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const text = await res.text();
    if (text.trim().length < 40) { missing++; console.log(`MISS ${pmid} (no abstract text)`); }
    else {
      fs.writeFileSync(out, `PMID:${pmid}\n\n${text}`, "utf8");
      fetched++;
      console.log(`OK   ${pmid} (${text.length} chars)`);
    }
  } catch (e) {
    console.error(`ERR  ${pmid}: ${e.message}`);
  }
  await sleep(400);
}
console.log(`\nABSTRACTS[${BLIND ? "blind" : "main"}]: fetched=${fetched} cached=${skipped} missing=${missing} -> ${path.relative(ROOT, OUTDIR)}`);
