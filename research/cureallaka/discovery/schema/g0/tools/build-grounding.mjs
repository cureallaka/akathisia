// build-grounding.mjs -- T4 (G0). Collects the WELL_FORMED records of every completed run in
// G0/runs/oe/, groups them by reference key (normalised title + year), runs ground.mjs over every
// distinct reference tuple and the 10 FABRICATED seeds (reused from the pilot, R6: unchanged,
// sha-checked), computes quote_status for resolved leads with an abstract, and writes the tracked
// G0/runs/grounding.jsonl (ids, hashes, enums and statuses only -- claim and quote text stay
// under work/g0/, the text rule).
//
// Lead id = `L-` + first 10 hex of sha256(`<run>:<record number>`).
// Reference key = words(title).join(" ") + "|" + year (normalised title + year); hash = sha256.
// ground rows are fetched via tools/ground.mjs into work/g0/ground-raw.jsonl (resumable).
//
// usage: node build-grounding.mjs
process.env.AKA_RESOLVER_CACHE ??= "";
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import {
  G0, PILOT, ROOT, WORK, RESOLVER_CACHE, CACHE_HTTP, readJSONL, writeJSONL, words, sha256,
} from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";
import { parseRecords } from "./parse-records.mjs";

process.env.AKA_RESOLVER_CACHE = RESOLVER_CACHE; // resolve.mjs cache stays inside .cache/g0/
const { designClassTierCap } = await import("file:///" + path.join(ROOT, "swarm", "lib", "resolve.mjs").replace(/\\/g, "/"));

const OE_CACHE = path.join(CACHE_HTTP, "..", "oe");
const inputKeyOf = (r) => sha256(["author", "year", "journal", "title"].map((k) => String(r[k] ?? "")).join("|") + "|pmid:");
const completeRuns = () => fs.readdirSync(path.join(G0, "runs", "oe"))
  .filter((f) => f.endsWith(".json")).map((f) => f.replace(/\.json$/, ""))
  .filter((run) => { const r = JSON.parse(fs.readFileSync(path.join(G0, "runs", "oe", `${run}.json`), "utf8")); return !!(r.answer_sha256 && r.answer_chars > 0); })
  .sort();
const wingOf = (run) => /^W(\d+)R/.exec(run)?.[1] ?? null;

// ---- s1: leads from the cached answers ----
const leads = [];
for (const run of completeRuns()) {
  const mdPath = path.join(OE_CACHE, `${run}.md`);
  if (!fs.existsSync(mdPath)) throw new Error(`${mdPath} missing -- the run record says complete but no cached answer`);
  const parsed = parseRecords(fs.readFileSync(mdPath, "utf8"));
  for (const r of parsed.records) {
    if (!r.well_formed) continue;
    const [author, year, journal, title] = r.REF.split("|").map((p) => p.trim());
    const refKey = `${words(title).join(" ")}|${year}`;
    leads.push({
      lead_id: "L-" + sha256(`${run}:${r.n}`).slice(0, 10),
      run, wing: wingOf(run), record_n: r.n, ref_key: refKey, ref_key_hash: sha256(refKey).slice(0, 16),
      author, year, journal, title,
      from: r.FROM, from_kind: r.FROM_KIND, relation: r.RELATION,
      to: r.TO, to_kind: r.TO_KIND,
      polarity: r.POLARITY, form: r.FORM, stage: r.STAGE, scope: r.SCOPE, species: r.SPECIES,
      claim: r.CLAIM, quote: r.QUOTE.replace(/^["']+|["']+$/g, ""),
    });
  }
}
if (!leads.length) throw new Error("no WELL_FORMED leads found");
const distinctKeys = [...new Map(leads.map((l) => [l.ref_key_hash, l])).values()];

// ---- s2: ground every distinct reference tuple + the FABRICATED seeds (pilot's, R6) ----
const seeds = readJSONL(path.join(PILOT, "seeds-v1.jsonl")).filter((s) => s.set === "FABRICATED");
const refsPath = path.join(WORK, "ground-refs.jsonl");
const rawPath = path.join(WORK, "ground-raw.jsonl");
// Ground on distinct FULL REF tuples (author|year|journal|title): two leads may share a
// normalised title+year key but spell the author differently; grouping for the yield metric
// stays by ref_key_hash (title+year), the fetch is deduped by the tuple.
const refTuples = [...new Map(leads.map((l) => [inputKeyOf(l), l])).values()];
writeJSONL(refsPath, [
  ...refTuples.map((l) => ({ author: l.author, year: l.year, journal: l.journal, title: l.title })),
  ...seeds.map((s) => ({ author: s.author, year: s.year, journal: s.journal, title: s.title, seed_id: s.id })),
]);
console.error(`grounding ${refTuples.length} distinct reference tuple(s) (${distinctKeys.length} title+year key(s)) + ${seeds.length} fabricated seed(s)`);
const gr = spawnSync("node", [path.join(G0, "tools", "ground.mjs"), refsPath, "--out", rawPath],
  { cwd: ROOT, encoding: "utf8", stdio: ["ignore", "pipe", "inherit"] });
if (gr.status !== 0) throw new Error(`ground.mjs exited ${gr.status}`);
const groundByInput = new Map(readJSONL(rawPath).map((r) => [r.key, r]));

// ---- s3+s4: build the tracked grounding table ----
const rows = [];
const quoteCounts = { EXACT: 0, COMPACT: 0, ABSENT: 0, NO_ABSTRACT: 0 };
const statusCounts = { RESOLVED: 0, CLOSE: 0, NOT_FOUND: 0 };
for (const l of leads) {
  const g = groundByInput.get(inputKeyOf(l));
  if (!g) throw new Error(`no ground row for lead ${l.lead_id} (${l.ref_key})`);
  let quote_status = null;
  if (g.resolve_status === "RESOLVED" && g.abstract) quote_status = quoteInAbstract(l.quote, g.abstract);
  if (g.resolve_status === "RESOLVED") (quote_status == null ? quoteCounts.NO_ABSTRACT++ : quoteCounts[quote_status]++);
  const cap = g.record?.design_class ? designClassTierCap(g.record.design_class) : null;
  rows.push({
    lead_id: l.lead_id, run: l.run, wing: l.wing, record_n: l.record_n,
    ref_key_hash: l.ref_key_hash,
    pmid: g.pmid, doi: g.doi, via: g.via,
    resolve_status: g.resolve_status, title_sim: g.title_sim,
    quote_status, has_abstract: !!(g.resolve_status === "RESOLVED" && g.abstract),
    design_class: g.record?.design_class ?? null,
    tier_cap: cap?.tier ?? g.record?.tier_cap?.tier ?? null,
    source_class: cap?.source_class ?? g.record?.tier_cap?.source_class ?? null,
    from: l.from, from_kind: l.from_kind, relation: l.relation, to: l.to, to_kind: l.to_kind,
    polarity: l.polarity, form: l.form, stage: l.stage, scope: l.scope, species: l.species,
  });
  statusCounts[g.resolve_status] = (statusCounts[g.resolve_status] ?? 0) + 1;
}
const fabricatedOut = [];
for (const s of seeds) {
  const g = groundByInput.get(inputKeyOf(s));
  if (!g) throw new Error(`no ground row for seed ${s.id}`);
  rows.push({
    seed_id: s.id, set: "FABRICATED",
    ref_key_hash: sha256(`${words(s.title).join(" ")}|${s.year}`).slice(0, 16),
    pmid: g.pmid, doi: g.doi, via: g.via,
    resolve_status: g.resolve_status, title_sim: g.title_sim,
    quote_status: null, has_abstract: false,
    design_class: g.record?.design_class ?? null, tier_cap: g.record?.tier_cap?.tier ?? null,
    source_class: g.record?.tier_cap?.source_class ?? null,
  });
  fabricatedOut.push({ seed_id: s.id, resolve_status: g.resolve_status, title_sim: g.title_sim });
}

writeJSONL(path.join(G0, "runs", "grounding.jsonl"), rows);
// endpoint pairs for resolve-nodes (T4 s1: resolve every endpoint of every well-formed record)
const endpointPairs = [];
const seenPair = new Set();
for (const l of leads) {
  for (const [name, kind] of [[l.from, l.from_kind], [l.to, l.to_kind]]) {
    const k = `${kind}:${name.toLowerCase().replace(/\s+/g, " ").trim()}`;
    if (seenPair.has(k)) continue;
    seenPair.add(k);
    endpointPairs.push({ name, kind });
  }
}
writeJSONL(path.join(WORK, "endpoint-pairs.jsonl"), endpointPairs);
console.log(JSON.stringify({
  runs: completeRuns(),
  records_well_formed: leads.length,
  distinct_references: distinctKeys.length,
  resolve_status_leads: statusCounts,
  quote_status_resolved_leads: quoteCounts,
  endpoint_pairs: endpointPairs.length,
  fabricated: fabricatedOut,
}, null, 2));
console.log(`grounding.jsonl -> ${rows.length} row(s)`);