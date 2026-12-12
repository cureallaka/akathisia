// Split chunk-NN.json into two half-chunks (NNa, NNb) for room-limited raters.
// usage: node tools/rank-splitN.mjs <NN>
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, "rank", "chunks", ...p);
const n = process.argv[2].padStart(2, "0");
const chunk = JSON.parse(fs.readFileSync(P(`chunk-${n}.json`), "utf8"));
const half = Math.ceil(chunk.records.length / 2);
for (const [name, recs] of [[`chunk-${n}a.json`, chunk.records.slice(0, half)], [`chunk-${n}b.json`, chunk.records.slice(half)]]) {
  fs.writeFileSync(P(name), JSON.stringify({ ...chunk, records: recs }, null, 1));
  console.log(`${name}: ${recs.map(r => r.id).join(" ")}`);
}
