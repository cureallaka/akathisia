// build-items.mjs -- T4 (G0), R6. Panel items = the 40 calibration items and the 10 SWAPPED
// seeds reused unchanged from the pilot (sha-checked), plus every lead with REF RESOLVED, a
// non-empty abstract, QUOTE not ABSENT, and both endpoints resolved (G0/runs/nodes.jsonl),
// deduplicated by (PMID, CLAIM). The claim is the lead's CLAIM. Load-bearing = tier cap T1 or
// T2, or either judge labels scope: OTHER_CONDITION (the tier half is carried here as
// tier_cap; the judge half is applied by panel.mjs at combination time). Text stays under
// work/g0/ (the text rule); tracked files get ids/hashes/enums only.
//
// usage: node build-items.mjs
process.env.AKA_RESOLVER_CACHE ??= "";
import fs from "node:fs";
import path from "node:path";
import {
  G0, PILOT, ROOT, WORK, CACHE_HTTP, readJSONL, writeJSONL, sha256,
} from "./lib.mjs";
import { parseRecords } from "./parse-records.mjs";

process.env.AKA_RESOLVER_CACHE = path.join(ROOT, "discovery", "schema", ".cache", "g0", "resolver");
const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();

const OE_CACHE = path.join(CACHE_HTTP, "..", "oe");
const completeRuns = () => fs.readdirSync(path.join(G0, "runs", "oe"))
  .filter((f) => f.endsWith(".json")).map((f) => f.replace(/\.json$/, ""))
  .filter((run) => { const r = JSON.parse(fs.readFileSync(path.join(G0, "runs", "oe", `${run}.json`), "utf8")); return !!(r.answer_sha256 && r.answer_chars > 0); })
  .sort();
const wingOf = (run) => /^W(\d+)R/.exec(run)?.[1] ?? null;
const inputKeyOf = (r) => sha256(["author", "year", "journal", "title"].map((k) => String(r[k] ?? "")).join("|") + "|pmid:");

// WELL_FORMED records of the completed runs, keyed by `${run}:${record_n}`
const leadRecs = new Map();
for (const run of completeRuns()) {
  const parsed = parseRecords(fs.readFileSync(path.join(OE_CACHE, `${run}.md`), "utf8"));
  for (const r of parsed.records) {
    if (!r.well_formed) continue;
    const [author, year, journal, title] = r.REF.split("|").map((p) => p.trim());
    leadRecs.set(`${run}:${r.n}`, {
      claim: r.CLAIM, author, year, journal, title,
      from: r.FROM, from_kind: r.FROM_KIND, relation: r.RELATION, to: r.TO, to_kind: r.TO_KIND,
      form: r.FORM, stage: r.STAGE, scope: r.SCOPE, species: r.SPECIES, polarity: r.POLARITY,
    });
  }
}

// ---- pilot inputs (R6: unchanged, sha-checked) ----
const calib = readJSONL(path.join(PILOT, "calibration-v1.jsonl"));
const seeds = readJSONL(path.join(PILOT, "seeds-v1.jsonl")).filter((s) => s.set === "SWAPPED");
// calib abstracts: reused from the pilot's cached file when G0 has none yet (byte-identical
// data, zero requests; judgement logged -- conservative, avoids a re-fetch of the same PMIDs)
const abstractsPath = path.join(WORK, "calib-abstracts.jsonl");
const pilotAbstracts = path.join(ROOT, "discovery", "schema", "work", "calib-abstracts.jsonl");
if (!fs.existsSync(abstractsPath) && fs.existsSync(pilotAbstracts)) {
  fs.mkdirSync(WORK, { recursive: true });
  fs.copyFileSync(pilotAbstracts, abstractsPath);
  console.error("calib-abstracts.jsonl seeded from the pilot's cache (no network)");
}
const abstracts = new Map(readJSONL(abstractsPath).map((r) => [String(r.pmid), r]));

const grounding = readJSONL(path.join(G0, "runs", "grounding.jsonl"));
const groundRaw = new Map(readJSONL(path.join(WORK, "ground-raw.jsonl")).map((r) => [r.key, r]));
// endpoint resolution: key `KIND:normalized name` -> row
const nodeRows = new Map(readJSONL(path.join(G0, "runs", "nodes.jsonl")).map((r) => [r.key, r]));
const endpointOf = (kind, name) => nodeRows.get(`${kind}:${norm(name)}`) ?? null;

const items = [];
// ---- calibration (40) + SWAPPED seeds (10) ----
for (const c of calib) {
  const a = abstracts.get(String(c.pmid));
  if (!a || !a.record) throw new Error(`calibration pmid ${c.pmid} not resolved`);
  items.push({
    item_id: c.id, set: "calibration", pmid: String(c.pmid), claim: c.claim,
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null,
  });
}
for (const s of seeds) {
  const a = abstracts.get(String(s.pmid));
  if (!a || !a.record) throw new Error(`swapped seed pmid ${s.pmid} not resolved`);
  items.push({
    item_id: s.id, set: "swapped", pmid: String(s.pmid), claim: s.claim,
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null,
  });
}
// ---- leads: REF RESOLVED, non-empty abstract, QUOTE not ABSENT, both endpoints resolved ----
const seen = new Set();
let leadsKept = 0, leadsDroppedDuplicate = 0;
const dropCounts = { not_resolved: 0, no_abstract: 0, quote_absent: 0, endpoint_unresolved: 0 };
for (const g of grounding) {
  if (!g.lead_id) continue; // FABRICATED seed rows have no lead
  if (g.resolve_status !== "RESOLVED") { dropCounts.not_resolved++; continue; }
  if (!g.has_abstract) { dropCounts.no_abstract++; continue; }
  if (g.quote_status === "ABSENT") { dropCounts.quote_absent++; continue; }
  const rec = leadRecs.get(`${g.run}:${g.record_n}`);
  if (!rec) throw new Error(`record not found for lead ${g.lead_id} (${g.run}:${g.record_n})`);
  const fromNode = endpointOf(rec.from_kind, rec.from);
  const toNode = endpointOf(rec.to_kind, rec.to);
  if (!fromNode || fromNode.status !== "RESOLVED" || !toNode || toNode.status !== "RESOLVED") {
    dropCounts.endpoint_unresolved++;
    continue;
  }
  const dedupKey = `${g.pmid}::${rec.claim}`;
  if (seen.has(dedupKey)) { leadsDroppedDuplicate++; continue; }
  seen.add(dedupKey);
  const gr = groundRaw.get(inputKeyOf(rec));
  if (!gr || !gr.record || !gr.abstract) throw new Error(`ground row/abstract missing for lead ${g.lead_id}`);
  items.push({
    item_id: g.lead_id, set: "lead", pmid: String(g.pmid), claim: rec.claim,
    title: gr.record.title, abstract: gr.abstract, tier_cap: g.tier_cap ?? null,
    wing: g.wing ?? wingOf(g.run), run: g.run, lead_id: g.lead_id,
    from_id: fromNode.id, to_id: toNode.id, relation: rec.relation, polarity: rec.polarity,
    oe_form: rec.form, oe_stage: rec.stage, oe_scope: rec.scope, oe_species: rec.species,
    quote_status: g.quote_status, source_class: g.source_class ?? null,
  });
  leadsKept++;
}

writeJSONL(path.join(WORK, "panel", "items-first.jsonl"), items);
writeJSONL(path.join(WORK, "panel", "items-repeat.jsonl"), items.filter((i) => i.set === "calibration"));
console.log(JSON.stringify({
  calibration: items.filter((i) => i.set === "calibration").length,
  swapped: items.filter((i) => i.set === "swapped").length,
  leads: leadsKept,
  leads_dropped_duplicate: leadsDroppedDuplicate,
  leads_dropped: dropCounts,
  total_first_pass: items.length,
  tier_caps_items: items.reduce((m, i) => { m[i.tier_cap ?? "null"] = (m[i.tier_cap ?? "null"] ?? 0) + 1; return m; }, {}),
}, null, 2));