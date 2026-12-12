// build-items-v2.mjs -- G0 v2 panel items. Same admission rules as v1 (R6): REF RESOLVED, a
// non-empty abstract, QUOTE not ABSENT, both endpoints resolved -- but endpoints come from the v2
// resolution (G0/v2/runs/nodes.jsonl), and every item carries ENTITY (the lead's FROM name) for
// the v2 perturbation label. Items are deduplicated by (PMID, CLAIM) as in v1; edge-level dedupe
// happens at staging. Calibration: the pilot's 40 easy items and 10 SWAPPED seeds (unchanged) plus
// the 22 hard items (G0/v2/calibration-hard-v1.jsonl).
// Repeat pass: all 62 calibration items plus a seeded 10% sample of lead items.
// Text stays under work/g0/v2/ (the text rule).
//
// usage: node build-items-v2.mjs
import fs from "node:fs";
import path from "node:path";
import { G0, PILOT, WORK, CACHE_HTTP, readJSONL, writeJSONL, sha256, shuffle } from "./lib.mjs";
import { V2, WORK_V2, SHUFFLE_SEEDS_V2, REPEAT_LEAD_FRACTION } from "./v2lib.mjs";
import { parseRecords } from "./parse-records.mjs";

const norm = (s) => String(s ?? "").toLowerCase().replace(/\s+/g, " ").trim();
const OE_CACHE = path.join(CACHE_HTTP, "..", "oe");
const completeRuns = () => fs.readdirSync(path.join(G0, "runs", "oe"))
  .filter((f) => f.endsWith(".json")).map((f) => f.replace(/\.json$/, ""))
  .filter((run) => { const r = JSON.parse(fs.readFileSync(path.join(G0, "runs", "oe", `${run}.json`), "utf8")); return !!(r.answer_sha256 && r.answer_chars > 0); })
  .sort();
const wingOf = (run) => /^W(\d+)R/.exec(run)?.[1] ?? null;
const inputKeyOf = (r) => sha256(["author", "year", "journal", "title"].map((k) => String(r[k] ?? "")).join("|") + "|pmid:");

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

const abstracts = new Map(readJSONL(path.join(WORK, "calib-abstracts.jsonl")).map((r) => [String(r.pmid), r]));
const v1Items = readJSONL(path.join(WORK, "panel", "items-first.jsonl"));
const leadAbstractByPmid = new Map();
for (const it of v1Items) if (it.abstract && !leadAbstractByPmid.has(it.pmid)) leadAbstractByPmid.set(it.pmid, it);

const grounding = readJSONL(path.join(G0, "runs", "grounding.jsonl"));
const groundRaw = new Map(readJSONL(path.join(WORK, "ground-raw.jsonl")).map((r) => [r.key, r]));
const nodeRows = new Map(readJSONL(path.join(V2, "runs", "nodes.jsonl")).map((r) => [r.key, r]));
const endpointOf = (kind, name) => nodeRows.get(`${kind}:${norm(name)}`) ?? null;

const items = [];
for (const c of readJSONL(path.join(PILOT, "calibration-v1.jsonl"))) {
  const a = abstracts.get(String(c.pmid));
  if (!a?.record) throw new Error(`calibration pmid ${c.pmid} not resolved`);
  items.push({ item_id: c.id, set: "calibration", pmid: String(c.pmid), claim: c.claim, entity: "(none)",
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null });
}
for (const h of readJSONL(path.join(V2, "calibration-hard-v1.jsonl"))) {
  const a = leadAbstractByPmid.get(String(h.pmid));
  if (!a) throw new Error(`hard item ${h.id}: pmid ${h.pmid} has no cached abstract`);
  items.push({ item_id: h.id, set: h.set === "HARD_NEGATIVE" ? "hard_negative" : "hard_positive", pmid: String(h.pmid),
    claim: h.claim, entity: h.entity, title: a.title, abstract: a.abstract, tier_cap: a.tier_cap ?? null });
}
for (const s of readJSONL(path.join(PILOT, "seeds-v1.jsonl")).filter((s) => s.set === "SWAPPED")) {
  const a = abstracts.get(String(s.pmid));
  if (!a?.record) throw new Error(`swapped seed pmid ${s.pmid} not resolved`);
  items.push({ item_id: s.id, set: "swapped", pmid: String(s.pmid), claim: s.claim, entity: "(none)",
    title: a.record.title, abstract: a.abstract, tier_cap: a.record.tier_cap?.tier ?? null });
}

const seen = new Set();
const drops = { not_resolved: 0, no_abstract: 0, quote_absent: 0, endpoint_unresolved: 0, duplicate_pmid_claim: 0 };
let leadsKept = 0;
for (const g of grounding) {
  if (!g.lead_id) continue;
  if (g.resolve_status !== "RESOLVED") { drops.not_resolved++; continue; }
  if (!g.has_abstract) { drops.no_abstract++; continue; }
  if (g.quote_status === "ABSENT") { drops.quote_absent++; continue; }
  const rec = leadRecs.get(`${g.run}:${g.record_n}`);
  if (!rec) throw new Error(`record not found for lead ${g.lead_id}`);
  const fromNode = endpointOf(rec.from_kind, rec.from);
  const toNode = endpointOf(rec.to_kind, rec.to);
  if (fromNode?.status !== "RESOLVED" || toNode?.status !== "RESOLVED") { drops.endpoint_unresolved++; continue; }
  const dedupKey = `${g.pmid}::${rec.claim}`;
  if (seen.has(dedupKey)) { drops.duplicate_pmid_claim++; continue; }
  seen.add(dedupKey);
  const gr = groundRaw.get(inputKeyOf(rec));
  if (!gr?.record || !gr.abstract) throw new Error(`ground row/abstract missing for lead ${g.lead_id}`);
  items.push({
    item_id: g.lead_id, set: "lead", pmid: String(g.pmid), claim: rec.claim, entity: rec.from,
    title: gr.record.title, abstract: gr.abstract, tier_cap: g.tier_cap ?? null,
    wing: g.wing ?? wingOf(g.run), run: g.run, lead_id: g.lead_id,
    from_id: fromNode.id, to_id: toNode.id, from_kind: rec.from_kind, to_kind: rec.to_kind,
    from_perturbation_hint: fromNode.perturbation_hint ?? null,
    relation: rec.relation, polarity: rec.polarity,
    oe_form: rec.form, oe_stage: rec.stage, oe_scope: rec.scope, oe_species: rec.species,
    quote_status: g.quote_status, design_class: g.design_class ?? null,
  });
  leadsKept++;
}

const leads = items.filter((i) => i.set === "lead");
const nRepeatLeads = Math.ceil(leads.length * REPEAT_LEAD_FRACTION);
const repeatLeads = shuffle(leads.slice().sort((a, b) => a.item_id.localeCompare(b.item_id)), SHUFFLE_SEEDS_V2.repeat).slice(0, nRepeatLeads);
const repeat = items.filter((i) => ["calibration", "hard_negative", "hard_positive"].includes(i.set)).concat(repeatLeads);

writeJSONL(path.join(WORK_V2, "panel", "items-first.jsonl"), items);
writeJSONL(path.join(WORK_V2, "panel", "items-repeat.jsonl"), repeat);
const count = (s) => items.filter((i) => i.set === s).length;
console.log(JSON.stringify({
  calibration: count("calibration"), hard_negative: count("hard_negative"), hard_positive: count("hard_positive"),
  swapped: count("swapped"), leads: leadsKept, leads_dropped: drops,
  first_pass_items: items.length, repeat_pass_items: repeat.length, repeat_leads: nRepeatLeads,
}, null, 2));
