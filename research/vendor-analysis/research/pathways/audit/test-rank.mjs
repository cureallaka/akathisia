// one-off: where does a given PMID land in an item's sweep? (PubMed only, no OpenEvidence asks)
import fs from "node:fs";
import { normalize } from "../tools/parse.mjs";
import { sweep, citedSet, graphText } from "../tools/sweep.mjs";
const [id, pmid] = process.argv.slice(2);
const it = JSON.parse(fs.readFileSync("items.json", "utf8")).find(i => i.id === id);
const g = normalize(JSON.parse(fs.readFileSync(`graphs2/${id}.json`, "utf8")));
const base = normalize(JSON.parse(fs.readFileSync(`graphs/${id}.json`, "utf8")));
const audit = JSON.parse(fs.readFileSync("citations-audit2.json", "utf8"));
const known = graphText(base, []);
console.log("first-pass graph mentions compulsion/OCD:", /obsess|compuls|\bOCD\b/i.test(known));
const res = await sweep({ item: it, g, cited: citedSet(g, audit[id], []), known });
const i = res.candidates.findIndex(p => p.pmid === pmid);
console.log(`searched ${res.searched}, uncited on-topic ${res.uncited}; ${pmid} rank:`, i < 0 ? "not among the top 30 candidates" : i + 1, i >= 0 ? JSON.stringify(res.candidates[i]).slice(0, 300) : "");
