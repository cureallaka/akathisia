// pubclass.mjs -- PubMed publication types -> design class, source class and tier ceiling, through
// swarm/lib/resolve.mjs classifyPubTypes + designClassTierCap (the one resolver; imported, never
// edited). HANDOFF-2026-10-05 P10. No network: both functions are pure.
//
// usage: node pubclass.mjs <in.json> <out.json>
//   in:  {"<pmid>": {"pubtypes": [...], "title": "...", "mesh": [...]}, ...}
//   out: {"<pmid>": {"design_class": "...", "source_class": "..."|null, "tier": "T1".."T5"|null}, ...}
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
process.env.AKA_RESOLVER_CACHE ??= path.resolve(HERE, "..", "work", "cache", "resolver");
const ROOT = path.resolve(HERE, "..", "..", "..");
const { classifyPubTypes, designClassTierCap } = await import(pathToFileURL(path.join(ROOT, "swarm", "lib", "resolve.mjs")).href);

const [inPath, outPath] = process.argv.slice(2);
if (!inPath || !outPath) { console.error("usage: node pubclass.mjs <in.json> <out.json>"); process.exit(2); }
const input = JSON.parse(fs.readFileSync(inPath, "utf8"));
const out = {};
for (const pmid of Object.keys(input).sort((a, b) => Number(a) - Number(b))) {
  const r = input[pmid];
  const dc = classifyPubTypes(r.pubtypes ?? [], r.title ?? null, r.mesh ?? []);
  const cap = designClassTierCap(dc);
  out[pmid] = { design_class: String(dc).split("|")[0], source_class: cap.source_class ?? null, tier: cap.tier ?? null };
}
fs.writeFileSync(outPath, JSON.stringify(out) + "\n");
console.log(`pubclass: ${Object.keys(out).length} records`);
