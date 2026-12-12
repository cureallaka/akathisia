// Split chunk-01.json into two half-chunks (01a, 01b) for room-limited raters.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, "rank", "chunks", ...p);
const chunk = JSON.parse(fs.readFileSync(P("chunk-01.json"), "utf8"));
const half = Math.ceil(chunk.records.length / 2);
for (const [name, recs] of [["chunk-01a.json", chunk.records.slice(0, half)], ["chunk-01b.json", chunk.records.slice(half)]]) {
  fs.writeFileSync(P(name), JSON.stringify({ ...chunk, records: recs }, null, 1));
  console.log(`${name}: ${recs.map(r => r.id).join(" ")}`);
}
