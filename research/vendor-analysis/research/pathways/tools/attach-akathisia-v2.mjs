// Attach akathisia schema v2.x records (akathisia/<id>.json, tools/ak2.mjs) into the merged compound
// graphs (graphs2/<id>.json) as the top-level `.akathisia` field, so tools/build-data.mjs carries them
// (with the check-cites audits keyed ak~...) into the pathway viewer. Zero OpenEvidence asks.
// The v1 records were never merged (they live archived in audit/akathisia-archived/); v2.x records live
// here after their ask completes. Idempotent: re-running over unchanged records yields byte-identical
// graphs2 files. graphs2/ is backed up once per day before the first write (it is not under git).
// usage: node tools/attach-akathisia-v2.mjs [--dry]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(PW, ...p);
const DRY = process.argv.includes("--dry");
const DATE = new Date().toISOString().slice(0, 10);
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };

const records = fs.readdirSync(P("akathisia")).filter(f => f.endsWith(".json")).sort();
const attached = [], unchanged = [], missingGraph = [], skippedVersion = [];
let anyWrite = false;

for (const f of records) {
  const id = f.replace(/\.json$/, "");
  let rec;
  try { rec = JSON.parse(fs.readFileSync(P("akathisia", f), "utf8")); } catch { skippedVersion.push(id); continue; }
  if (!String(rec.akathisia_version || "").startsWith("2.")) { skippedVersion.push(id); continue; }
  const gp = P("graphs2", `${id}.json`);
  if (!fs.existsSync(gp)) { missingGraph.push(id); continue; }
  const g = JSON.parse(fs.readFileSync(gp, "utf8"));
  const before = JSON.stringify(g.akathisia ?? null);
  const after = JSON.stringify(rec);
  if (before === after) { unchanged.push(id); continue; }
  if (!anyWrite && !DRY) { // one backup per day, before the first write
    const bak = P(`graphs2-backup-${DATE}`);
    if (!fs.existsSync(bak)) { fs.mkdirSync(bak, { recursive: true }); for (const b of fs.readdirSync(P("graphs2")).filter(x => x.endsWith(".json"))) fs.copyFileSync(P("graphs2", b), path.join(bak, b)); }
    anyWrite = true;
  }
  if (DRY) { attached.push(id); continue; }
  g.akathisia = rec;
  writeAtomic(gp, JSON.stringify(g, null, 1));
  attached.push(id);
}

console.log(`attach-akathisia-v2: ${attached.length} attached${DRY ? " (dry run)" : ""}, ${unchanged.length} already identical, ${missingGraph.length} without a graphs2 record, ${skippedVersion.length} skipped (not v2.x)`);
if (attached.length) console.log(`  attached: ${attached.join(", ")}`);
if (missingGraph.length) console.log(`  no graph (left out): ${missingGraph.join(", ")}`);
