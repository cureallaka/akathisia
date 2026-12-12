// Temporary: survey akapath corpus structure to quantify how many pathways
// reach the Pass B model and how big the real prompts are. Delete after use.
import fs from "node:fs";
import path from "node:path";

const dir = path.resolve(process.cwd(), "..", "akapath", "pathways");
const files = fs.readdirSync(dir).filter(f => f.endsWith(".json"));

let withIds = 0, withoutIds = 0, parseFail = 0;
let totalEvidence = 0, totalWithIds = 0;
let bytesWithIds = 0;
const sizes = [];
let exampleWithIds = null;

for (const f of files) {
  let pw;
  try { pw = JSON.parse(fs.readFileSync(path.join(dir, f), "utf8")); }
  catch { parseFail++; continue; }
  const ev = pw.evidence || [];
  totalEvidence += ev.length;
  const hit = ev.filter(e => e.citations?.some(c => c.pmid || c.doi || c.nct));
  totalWithIds += hit.length;
  if (hit.length) {
    withIds++;
    const b = Buffer.byteLength(JSON.stringify(ev, null, 2));
    bytesWithIds += b;
    sizes.push(b);
    if (!exampleWithIds) exampleWithIds = f.replace(/\.json$/, "");
  } else withoutIds++;
}

sizes.sort((a, b) => a - b);
const sum = sizes.reduce((a, b) => a + b, 0);
const pct = p => sizes.length ? sizes[Math.floor((sizes.length - 1) * p)] : 0;

console.log("total pathway files      :", files.length);
console.log("parse failures           :", parseFail);
console.log("pathways WITH >=1 id     :", withIds, "  <-- these call the Pass B model");
console.log("pathways WITHOUT any id  :", withoutIds, "  <-- short-circuit, $0, no API call");
console.log();
console.log("evidence entries total   :", totalEvidence);
console.log("evidence entries w/ ids  :", totalWithIds);
console.log();
console.log("evidence-JSON bytes for id-bearing pathways:");
console.log("  total :", (sum / 1e6).toFixed(2), "MB");
console.log("  mean  :", Math.round(sum / (sizes.length || 1)));
console.log("  p50   :", pct(0.5), " p90:", pct(0.9), " p99:", pct(0.99), " max:", sizes[sizes.length - 1]);
console.log();
console.log("example slug with ids (for probe):", exampleWithIds);
