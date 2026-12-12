// bridge-r1.mjs -- write the replacement-construct results into registry/bridge-v1.json (maintainer instruction 2026-10-05).
// The P6 rule of collect.mjs bridge, for the mappings in work/items/bridge-review-r1.jsonl: sources = up to 3 CLEARED
// construct-source papers in relevance order, else SEARCHED_NOT_FOUND; review = the mapping-review final state; a mapping
// with no source or not CLEARED by review is marked unusable. The mapping's line keeps its layout (tail replaced in place).
//   node discovery/mechmap/tools/panel/bridge-r1.mjs [--check]
import fs from "node:fs";
import path from "node:path";
import { REGISTRY, ITEMS_DIR, RUNS, readJSONL } from "./lib.mjs";

const CHECK = process.argv.includes("--check");
const file = path.join(REGISTRY, "bridge-v1.json");
let text = fs.readFileSync(file, "utf8").replace(/\r\n/g, "\n");
const rows = (name) => new Map(readJSONL(path.join(RUNS, name, "verdicts.jsonl")).map((r) => [r.item_id, r]));
const src = readJSONL(path.join(ITEMS_DIR, "bridge-sources-r1.jsonl")), rev = readJSONL(path.join(ITEMS_DIR, "bridge-review-r1.jsonl"));
const sv = rows("bridge-sources-r1"), rv = rows("bridge-review-r1");
for (const i of [...src, ...rev]) if (!(sv.has(i.item_id) || rv.has(i.item_id))) { console.error(`no verdict row for ${i.item_id}`); process.exit(1); }
const summary = {};
for (const r of rev) {
  const its = src.filter((i) => i.group === r.construct).sort((a, b) => a.order - b.order);
  const cleared = its.filter((i) => sv.get(i.item_id).final_state === "CLEARED").slice(0, 3).map((i) => String(i.pmid));
  const sources = cleared.length ? cleared : "SEARCHED_NOT_FOUND";
  const review = rv.get(r.item_id).final_state;
  const unusable = sources === "SEARCHED_NOT_FOUND" || review !== "CLEARED";
  const lines = text.split("\n");
  const k = lines.findIndex((l) => l.includes(`"construct": "${r.construct}"`));
  const re = /"sources": .*\}(,?)\s*$/;
  if (k < 0 || !re.test(lines[k])) { console.error(`bridge-v1.json: no line for ${r.construct}`); process.exit(1); }
  lines[k] = lines[k].replace(re, (m0, comma) => `"sources": ${JSON.stringify(sources)}, "review": "${review}"${unusable ? ', "unusable": true' : ""}}${comma}`);
  text = lines.join("\n");
  summary[`${r.c_term}/${r.mapping}`] = { construct: r.construct, judged: its.length, sources, review, unusable };
}
JSON.parse(text);
const out = [[file, text], [path.join(RUNS, "bridge-r1", "summary.json"), JSON.stringify(summary, null, 2) + "\n"]];
if (CHECK) {
  const stale = out.filter(([f, t]) => !fs.existsSync(f) || fs.readFileSync(f, "utf8").replace(/\r\n/g, "\n") !== t).map(([f]) => path.basename(f));
  console.log(stale.length ? `check FAILED: stale ${stale.join(", ")}` : "check OK"); process.exit(stale.length ? 1 : 0);
}
for (const [f, t] of out) { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, t); }
console.log(JSON.stringify(summary));
