// Split chunk-<base> into N thirds (base1, base2, base3) for room-limited raters.
// usage: node tools/rank-splitT.mjs <base>   e.g. 07a or 07b  (source: rank/chunks-v2/chunk-<base>.json)
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const dir = process.argv[3] === "v1" ? "chunks" : "chunks-v2";
const P = (...p) => path.join(PW, "rank", dir, ...p);
const base = process.argv[2];
const chunk = JSON.parse(fs.readFileSync(P(`chunk-${base}.json`), "utf8"));
const third = Math.ceil(chunk.records.length / 3);
const parts = [chunk.records.slice(0, third), chunk.records.slice(third, 2 * third), chunk.records.slice(2 * third)].filter(r => r.length);
parts.forEach((recs, i) => {
  const name = `chunk-${base}${i + 1}.json`;
  fs.writeFileSync(P(name), JSON.stringify({ ...chunk, records: recs, piece: name.replace(/\.json$/, "") }, null, 1));
  console.log(`${name}: ${recs.map(r => r.id).join(" ")}`);
});
