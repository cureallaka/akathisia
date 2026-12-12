// Re-run the fixed PubMed sweep for every item with a merged graph (PubMed only, no OpenEvidence asks) and count
// what a second literature turn would show Snow that it has not seen: listed papers that are neither cited in the
// merged graph nor among the papers its first literature turn already judged.
// Output: audit/resweep.json (per item) + a summary on stdout.
import fs from "node:fs";
import { normalize } from "../tools/parse.mjs";
import { sweep, citedSet, graphText, turn3Prompt } from "../tools/sweep.mjs";

const items = JSON.parse(fs.readFileSync("items.json", "utf8"));
const audit = JSON.parse(fs.readFileSync("citations-audit2.json", "utf8"));
const [head, tail] = fs.readFileSync("LITERATURE_PROMPT.txt", "utf8").split("{{PAPERS}}");
const out = fs.existsSync("audit/resweep.json") ? JSON.parse(fs.readFileSync("audit/resweep.json", "utf8")) : {};
const ids = items.map(i => i.id).filter(id => fs.existsSync(`graphs2/${id}.json`));
let k = 0;
for (const id of ids) {
  k++;
  if (out[id]) continue; // resumable
  const it = items.find(i => i.id === id);
  const g = normalize(JSON.parse(fs.readFileSync(`graphs2/${id}.json`, "utf8")));
  const base = normalize(JSON.parse(fs.readFileSync(`graphs/${id}.json`, "utf8")));
  const judged = new Set((g.pass2?.verdicts || []).map(v => String(v.pmid).replace(/^PMID:/i, "")));
  try {
    const res = await sweep({ item: it, g, cited: citedSet(g, audit[id], []), known: graphText(base, []) });
    const fresh = res.candidates.filter(p => !judged.has(p.pmid));
    const { listed } = turn3Prompt({ head, tail }, it.name, res.terms, fresh, 99);
    out[id] = { terms: res.terms, total: res.total, focused: res.focused, uncited: res.uncited, unjudged: fresh.length, listed: listed.length,
      novel_listed: fresh.slice(0, listed.length).filter(p => p.novel.length).length,
      top: fresh.slice(0, listed.length).map(p => ({ pmid: p.pmid, year: p.year, title: p.title.slice(0, 140), novel: p.novel, kind: p.kind })) };
  } catch (e) { out[id] = { error: String(e.message).slice(0, 200) }; }
  fs.writeFileSync("audit/resweep.json", JSON.stringify(out, null, 1));
  if (k % 20 === 0) console.log(`${k}/${ids.length}`);
}
const rows = Object.entries(out).filter(([, r]) => !r.error);
const withNew = rows.filter(([, r]) => r.listed > 0);
console.log(JSON.stringify({ items: rows.length, errors: Object.values(out).filter(r => r.error).length,
  would_get_new_papers: withNew.length, with_3plus: rows.filter(([, r]) => r.listed >= 3).length,
  with_novel_topic_papers: rows.filter(([, r]) => r.novel_listed > 0).length, papers_total: withNew.reduce((s, [, r]) => s + r.listed, 0) }));
