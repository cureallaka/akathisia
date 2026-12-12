// Re-parses every raw/<id>.md into graphs/<id>.json with the current parser (e.g. after a parser fix).
// Leaves state.json alone so it is safe while batch.mjs runs; build-data.mjs treats any graph file as ready.
// usage: node reparse.mjs [--only id,id]
import fs from "node:fs";
import path from "node:path";
import { parseFile } from "./parse.mjs";
import { ROOT } from "./pathways-root.mjs";

const i = process.argv.indexOf("--only");
const ONLY = i > 0 ? process.argv[i + 1].split(",") : null;
const ids = fs.readdirSync(path.join(ROOT, "raw"))
  .filter(f => f.endsWith(".md")).map(f => f.slice(0, -3))
  .filter(id => !ONLY || ONLY.includes(id));
const tally = { ok: 0, failed: [] };
for (const id of ids) {
  try {
    const { g, errs, warns } = parseFile(path.join(ROOT, "raw", `${id}.md`));
    fs.writeFileSync(path.join(ROOT, "graphs", `${id}.json`), JSON.stringify(g, null, 1));
    tally.ok++;
    if (errs.length || g._truncated) console.log(`${id}: ${g.nodes?.length} nodes / ${g.edges?.length} edges, ${errs.length} errors${g._truncated ? ", TRUNCATED" : ""}`);
  } catch (e) {
    tally.failed.push(id);
    console.log(`${id}: PARSE FAILED ${e.message}`);
  }
}
console.log(`reparsed ${tally.ok}/${ids.length}` + (tally.failed.length ? `; failed: ${tally.failed.join(" ")}` : ""));
