// Citation-check every record in a directory: condition graphs (conditions/), akathisia v2 records
// (akathisia/), or any JSON whose claims carry `citations` arrays. Zero OpenEvidence asks. Same statuses and
// cache as resolve-cites.mjs (shared core: cite-core.mjs, shared cite-cache.json — run serially with the
// other checkers, never concurrently).
// Keys: an edge's citations are keyed by its edge id (so viewers can mark failed edges like compound graphs);
// everything else by its JSON path, with array members named by their id/state/condition when present.
// usage: node tools/check-cites.mjs --dir conditions --out citations-conditions.json [--refs "conditions/raw/{id}.citations.json"] [--prefix ""]
// Data folder from PATHWAYS_ROOT (tools/pathways-root.mjs; unset, pathways/ as before).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { makeCore, OK, terms, oeRefs } from "./cite-core.mjs";
import { citeOf } from "./parse.mjs";
import { citationSites } from "./cite-keys.mjs";
import { ROOT } from "./pathways-root.mjs";
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const DIR = arg("dir"), OUT = arg("out"), REFS = (arg("refs", "") || "").split(",").filter(Boolean), PREFIX = arg("prefix", "");
const ONLY = arg("only") ? new Set(arg("only").split(",")) : null;
if (!DIR || !OUT) { console.error("usage: --dir <records dir> --out <audit json> [--refs pattern{id}] [--prefix ak~]"); process.exit(2); }

const core = makeCore(path.join(ROOT, "cite-cache.json"));
const files = fs.readdirSync(path.join(ROOT, DIR)).filter(f => f.endsWith(".json") && !f.endsWith(".meta.json") && !f.startsWith("_")).sort()
  .filter(f => !ONLY || ONLY.has(f.replace(/\.json$/, "")));
const uses = [];
for (const f of files) {
  const item = f.replace(/\.json$/, "");
  let r; try { r = JSON.parse(fs.readFileSync(path.join(ROOT, DIR, f), "utf8")); } catch { continue; }
  const name = r.condition?.name || r.compound?.name || (typeof r.compound === "string" ? r.compound : null) || item;
  const nodes = new Map([...(r.nodes || []), ...(r.overflow?.nodes || [])].map(n => [n.id, n]));
  const graphTerms = terms(name, ...[...nodes.values()].map(n => n.label));
  const oe = oeRefs(REFS.map(p => path.join(ROOT, p.replaceAll("{id}", item))));
  const found = citationSites(r, PREFIX).flatMap(s => s.citations.map(raw => ({ key: s.key, c: citeOf(raw), edge: s.edge }))).filter(u => u.c.id || u.c.title);
  for (const u of found) uses.push({ item, name, key: u.key, c: u.c, oe, graphTerms,
    edgeTerms: u.edge ? terms(name, nodes.get(u.edge.source)?.label, nodes.get(u.edge.target)?.label) : terms(name) });
}
console.log(`${uses.length} citation uses in ${files.length} records under ${DIR}`);
await core.prefetch(uses.map(u => u.c));

const audits = {}, perItem = {}, tally = {};
let n = 0;
for (const u of uses) {
  const row = await core.check(u);
  ((audits[u.item] ||= {})[u.key] ||= []).push(row);
  const p = (perItem[u.item] ||= { name: u.name, uses: 0, ok: 0, failed: 0, retrieved: 0, by_status: {} });
  p.uses++; p.by_status[row.status] = (p.by_status[row.status] || 0) + 1;
  if (OK.has(row.status)) p.ok++; else p.failed++;
  if (row.retrieved) { p.retrieved++; tally.retrieved = (tally.retrieved || 0) + 1; }
  tally[row.status] = (tally[row.status] || 0) + 1;
  if (++n % 100 === 0) { core.save(); console.log(`  ${n}/${uses.length}`); }
}
core.save();
const outFile = path.join(ROOT, OUT);
fs.writeFileSync(outFile + ".tmp", JSON.stringify({ generated: new Date().toISOString(), source: `${DIR} (${files.length} records)`, tally, per_item: perItem, audits }, null, 1));
fs.renameSync(outFile + ".tmp", outFile);
console.log("citation status:", JSON.stringify(tally));
for (const [id, p] of Object.entries(perItem)) console.log(`  ${id}: ${p.uses} uses, ${p.ok} ok, ${p.failed} failed, ${p.retrieved} in OE refs  ${JSON.stringify(p.by_status)}`);
console.log(`-> ${OUT}`);
