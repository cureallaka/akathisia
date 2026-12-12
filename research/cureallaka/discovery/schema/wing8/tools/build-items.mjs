// build-items.mjs -- T5 s2. Builds the panel item files (gitignored -- they carry claim and
// abstract text):
//   work/panel/items-first.jsonl  : 40 calibration items + 10 SWAPPED seeds + every lead with
//                                   resolve_status RESOLVED and a non-empty abstract,
//                                   deduplicated by (PMID, CLAIM text), whatever its
//                                   quote_status.
//   work/panel/items-repeat.jsonl : the 40 calibration items only (repeat pass, seed 20261003).
// Item shape: {item_id, set, pmid, claim, title, abstract, tier_cap}.
// usage: node build-items.mjs
import fs from "node:fs";
import path from "node:path";
import {
  W8, WORK, CACHE_HTTP, readJSONL, writeJSONL, words, sha256,
} from "./lib.mjs";
import { parseLeads } from "./parse-leads.mjs";

const OE_CACHE = path.join(CACHE_HTTP, "..", "oe");
const RUNS = ["R1", "R2", "R3"];
const inputKeyOf = (r) => sha256(["author", "year", "journal", "title"].map((k) => String(r[k] ?? "")).join("|") + "|pmid:");

// WELL_FORMED lead records of the three runs, keyed by `${run}:${record_n}` (claim + REF tuple)
const leadRecs = new Map();
for (const run of RUNS) {
  const parsed = parseLeads(fs.readFileSync(path.join(OE_CACHE, `${run}.md`), "utf8"));
  for (const r of parsed.records) {
    if (!r.well_formed) continue;
    const [author, year, journal, title] = r.REF.split("|").map((p) => p.trim());
    leadRecs.set(`${run}:${r.n}`, { claim: r.CLAIM, author, year, journal, title });
  }
}

const calib = readJSONL(path.join(W8, "calibration-v1.jsonl"));
const abstracts = new Map(readJSONL(path.join(WORK, "calib-abstracts.jsonl")).map((r) => [String(r.pmid), r]));
const seeds = readJSONL(path.join(W8, "seeds-v1.jsonl")).filter((s) => s.set === "SWAPPED");
const grounding = readJSONL(path.join(W8, "runs", "grounding.jsonl"));
const groundRaw = new Map(readJSONL(path.join(WORK, "ground-raw.jsonl")).map((r) => [r.key, r]));

const items = [];
// ---- calibration ----
for (const c of calib) {
  const a = abstracts.get(String(c.pmid));
  if (!a || !a.record) throw new Error(`calibration pmid ${c.pmid} not resolved`);
  items.push({
    item_id: c.id, set: "calibration", pmid: String(c.pmid), claim: c.claim,
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null,
  });
}
// ---- SWAPPED seeds ----
for (const s of seeds) {
  const a = abstracts.get(String(s.pmid));
  if (!a || !a.record) throw new Error(`swapped seed pmid ${s.pmid} not resolved`);
  items.push({
    item_id: s.id, set: "swapped", pmid: String(s.pmid), claim: s.claim,
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null,
  });
}
// ---- leads: RESOLVED with a non-empty abstract, dedup by (PMID, CLAIM) ----
const seen = new Set();
let leadsKept = 0;
let leadsDropped = 0;
for (const g of grounding) {
  if (!g.lead_id || g.resolve_status !== "RESOLVED" || !g.has_abstract) continue;
  const rec = leadRecs.get(`${g.run}:${g.record_n}`);
  if (!rec) throw new Error(`record not found for lead ${g.lead_id} (${g.run}:${g.record_n})`);
  const dedupKey = `${g.pmid}::${rec.claim}`;
  if (seen.has(dedupKey)) { leadsDropped++; continue; }
  seen.add(dedupKey);
  const gr = groundRaw.get(inputKeyOf(rec));
  if (!gr || !gr.record || !gr.abstract) throw new Error(`ground row/abstract missing for lead ${g.lead_id}`);
  items.push({
    item_id: g.lead_id, set: "lead", pmid: String(g.pmid), claim: rec.claim,
    title: gr.record.title, abstract: gr.abstract, tier_cap: g.tier_cap ?? null,
  });
  leadsKept++;
}

writeJSONL(path.join(WORK, "panel", "items-first.jsonl"), items);
writeJSONL(path.join(WORK, "panel", "items-repeat.jsonl"), items.filter((i) => i.set === "calibration"));
console.log(JSON.stringify({
  calibration: items.filter((i) => i.set === "calibration").length,
  swapped: items.filter((i) => i.set === "swapped").length,
  leads: leadsKept,
  leads_dropped_duplicate: leadsDropped,
  total_first_pass: items.length,
  tier_caps_items: items.reduce((m, i) => { m[i.tier_cap ?? "null"] = (m[i.tier_cap ?? "null"] ?? 0) + 1; return m; }, {}),
}, null, 2));