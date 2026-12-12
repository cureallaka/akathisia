// inspect_aggregates.mjs -- WP-1 structural probe over the ALLOWED aggregates only.
// Reads ONLY: data/processed/aggregates/*.json (counts-only) + data/manifest.md.
// Prints top-level keys and one sample record per file. No profiles, ever.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
const ROOT = fileURLToPath(new URL(".", import.meta.url)); // this script's folder (discovery/fingerprint)
const AGG = path.resolve(ROOT, process.env.AKA_CUREALLAKA_DIR ?? "../..",
  "data/processed/aggregates") + path.sep;
const files = ["interventions.json", "exposures.json", "analysis1.json", "dechallenge.json",
  "phenotype_strata.json", "within_user.json", "gates23.json", "interventions_by_class.json"];
for (const f of files) {
  const j = JSON.parse(fs.readFileSync(AGG + f, "utf8"));
  console.log("=== " + f + " ===");
  if (Array.isArray(j)) {
    console.log("array, len=" + j.length);
    if (j.length) console.log("sample:", JSON.stringify(j[0]).slice(0, 700));
  } else {
    console.log("keys:", Object.keys(j).join(", "));
    for (const k of Object.keys(j).slice(0, 3)) {
      const v = j[k];
      const shape = Array.isArray(v) ? "array[" + v.length + "]" : typeof v === "object" && v ? "object(" + Object.keys(v).slice(0, 12).join("|") + ")" : typeof v;
      console.log("  " + k + ": " + shape);
    }
  }
}