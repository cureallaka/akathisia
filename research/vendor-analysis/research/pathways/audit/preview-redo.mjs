// one-off: print the redo prompt for an item without asking (PubMed only)
import fs from "node:fs";
import { normalize } from "../tools/parse.mjs";
import { sweep, citedSet, graphText, turn3Prompt } from "../tools/sweep.mjs";
const [HEAD, TAIL] = fs.readFileSync("LITERATURE_REDO_PROMPT.txt", "utf8").split("{{PAPERS}}");
const items = JSON.parse(fs.readFileSync("items.json", "utf8"));
for (const id of process.argv.slice(2)) {
  const it = items.find(i => i.id === id), g = normalize(JSON.parse(fs.readFileSync(`graphs2/${id}.json`, "utf8")));
  const judged = new Set((g.pass2?.verdicts || []).map(v => String(v.pmid).replace(/^PMID:/i, "")));
  const res = await sweep({ item: it, g, cited: citedSet(g, JSON.parse(fs.readFileSync("citations-audit2.json", "utf8"))[id], []), known: graphText(normalize(JSON.parse(fs.readFileSync(`graphs/${id}.json`, "utf8"))), []) });
  const { prompt, listed } = turn3Prompt({ head: HEAD, tail: TAIL }, it.name, res.terms, res.candidates.filter(p => !judged.has(p.pmid)), 99);
  console.log(`== ${id}: ${listed.length} papers, ${prompt.length} chars; OCD trial listed: ${prompt.includes("31575326")}`);
}
