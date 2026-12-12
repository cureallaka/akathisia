// one-off: dry-run the PubMed sweep + third-turn prompt for a few items (no OpenEvidence asks)
import fs from "node:fs";
import { extractJson, normalize } from "../tools/parse.mjs";
import { sweep, citedSet, graphText, turn3Prompt } from "../tools/sweep.mjs";
const items = JSON.parse(fs.readFileSync("items.json", "utf8"));
const audit = JSON.parse(fs.readFileSync("citations-audit.json", "utf8"));
const [head, tail] = fs.readFileSync("LITERATURE_PROMPT.txt", "utf8").split("{{PAPERS}}");
for (const id of process.argv.slice(2)) {
  const it = items.find(i => i.id === id);
  const g = normalize(JSON.parse(fs.readFileSync(`graphs/${id}.json`, "utf8")));
  const t2 = fs.existsSync(`audit/${id}.md`) ? extractJson(fs.readFileSync(`audit/${id}.md`, "utf8")) : null;
  const res = await sweep({ item: it, g, cited: citedSet(g, audit[id], [t2]), known: graphText(g, [t2]) });
  const { prompt, listed } = turn3Prompt({ head, tail }, it.name, res.terms, res.candidates, 30);
  console.log(`== ${id} terms=${JSON.stringify(res.terms)} total=${res.total} focused=${res.focused} searched=${res.searched} uncited=${res.uncited} listed=${listed.length} (${listed.filter(l => l.excerpt).length} with excerpt) prompt=${prompt.length}`);
  for (const p of res.candidates.slice(0, 16)) console.log(`   ${p.score.toFixed(1).padStart(5)} ${p.pmid} ${p.year} ${p.kind || ""} [${p.novel.join(",")}] ${p.title.slice(0, 90)}`);
  if (process.env.SHOW) console.log(prompt);
}
