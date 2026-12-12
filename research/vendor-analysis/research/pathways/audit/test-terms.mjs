// one-off: compare old vs new sweep terms, and dry-run the new sweep (PubMed only, no OpenEvidence asks)
import fs from "node:fs";
import { normalize } from "../tools/parse.mjs";
import { sweep, sweepTerms, citedSet, graphText, turn3Prompt } from "../tools/sweep.mjs";
const items = JSON.parse(fs.readFileSync("items.json", "utf8"));
const S2 = JSON.parse(fs.readFileSync("pass2-state.json", "utf8"));
const audit = JSON.parse(fs.readFileSync("citations-audit2.json", "utf8"));
const [head, tail] = fs.readFileSync("LITERATURE_PROMPT.txt", "utf8").split("{{PAPERS}}");
const dry = process.argv.includes("--dry");
for (const id of process.argv.slice(2).filter(a => !a.startsWith("--"))) {
  const it = items.find(i => i.id === id);
  const g = normalize(JSON.parse(fs.readFileSync(`graphs2/${id}.json`, "utf8")));
  console.log(`== ${id}\n  old: ${(S2[id]?.sweep?.terms || []).join(" / ")}\n  new: ${sweepTerms(it, g).join(" / ")}`);
  if (!dry) continue;
  // the merged graph already holds every citation from all passes, so "uncited" means new to the item
  // novelty against the FIRST-pass graph: a class-level node added later must not hide compound-specific papers
  const base = normalize(JSON.parse(fs.readFileSync(`graphs/${id}.json`, "utf8")));
  const res = await sweep({ item: it, g, cited: citedSet(g, audit[id], []), known: graphText(base, []) });
  const { listed } = turn3Prompt({ head, tail }, it.name, res.terms, res.candidates, 99);
  const top = res.candidates.slice(0, listed.length);
  console.log(`  ${res.total} hits${res.focused ? " (focused)" : ""}, ${res.uncited} uncited on-topic, ${listed.length} would be listed`);
  for (const p of top) console.log(`    ${p.pmid} ${p.year} [${p.novel.join(",")}] ${p.title.slice(0, 95)}`);
}
