// Save one rater's final message as rank/ratings-<suffix>.json after extracting + shape-checking the JSON block.
// usage: node tools/rank-save.mjs <suffix> <messageFile>   (suffix: "01", "01a", "10b", …)
// Full anchor validation happens in tools/rank-akathisia.mjs; this only gates obvious garbage.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };
const suf = process.argv[2], msgFile = process.argv[3];

const chunk = JSON.parse(fs.readFileSync(P("rank", "chunks", `chunk-${suf}.json`), "utf8"));
const raw = fs.readFileSync(msgFile, "utf8");
const m = raw.match(/```json\s*([\s\S]*?)```/) || raw.match(/```\s*([\s\S]*?)```/) || raw.match(/(\[[\s\S]*\])/);
if (!m) { console.error(`chunk ${suf}: no fenced block in message (${raw.length} chars)`); process.exit(1); }
let arr;
try { arr = JSON.parse(m[1]); } catch (e) { console.error(`chunk ${suf}: JSON parse failed: ${e.message}`); process.exit(1); }
if (!Array.isArray(arr)) { console.error(`chunk ${suf}: not an array`); process.exit(1); }
const want = chunk.records.map(r => r.id), got = arr.filter(x => x && typeof x === "object" && x.id).map(x => x.id);
const missing = want.filter(id => !got.includes(id)), extra = got.filter(id => !want.includes(id));
const shapeBad = arr.filter(x => !x || typeof x !== "object" || !x.id || !x.st || typeof x.st !== "object").length;
if (missing.length || extra.length || shapeBad) {
  console.error(`chunk ${suf}: missing [${missing.join(" ")}] extra [${extra.join(" ")}] badShape ${shapeBad}`);
  process.exit(1);
}
writeAtomic(P("rank", `ratings-${suf}.json`), JSON.stringify(arr, null, 1));
const nItems = arr.reduce((a, r) => a + ["acute", "tardive", "withdrawal", "chronic_persistent"]
  .reduce((a, k) => a + ((r.st?.[k]?.anti || []).length + (r.st?.[k]?.pro || []).length), 0), 0);
console.log(`chunk ${suf} saved: ${arr.length} records, ${nItems} directional anchors, par notes ${arr.filter(r => r.par).length}`);
