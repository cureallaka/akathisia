// selftest.mjs -- offline self-test for the G0 tools (T1 s7). No network calls: R5's decision
// logic runs on canned HTTP responses pre-seeded into the sha256-keyed cache (test-only URLs)
// and a pre-seeded resolver cache; metrics.mjs shells out to annotation/qa_panel/kappa.py,
// which is stdlib-only and offline. Sections: (1) parse-records on the G0 fixture answer
// (3 good records, 2 malformed, a GAPS section); (2) R5's decision logic on canned responses
// (0, 1 and 2 matches, a connection, an existing graph alias, the AKATHISIA fixpoint);
// (3) the pre-registered combination rule on all 16 two-judge verdict pairs plus the arbiter
// branches; (4) mulberry32 determinism; (5) quoteInAbstract hand cases; (6) metrics.mjs on a
// synthetic verdict file. Prints `selftest PASS` or the failing case, exits 1 on failure.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import {
  G0, WORK, CACHE_HTTP, JUDGE_VERDICTS, mulberry32, shuffle, combine, sanitizeVerdict, sha256,
} from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";
import { parseRecords, summarize } from "./parse-records.mjs";
import { computeMetrics } from "./metrics.mjs";

process.env.AKA_RESOLVER_CACHE ??= path.join(WORK, "selftest", "resolver-cache"); // pre-seeded, offline
const R5 = await import("./resolve-nodes.mjs");

const failures = [];
function check(name, cond, detail) {
  if (!cond) failures.push(`${name}${detail ? " -- " + detail : ""}`);
}

// ---------- (1) parse-records on the G0 fixture ----------
const fixture = fs.readFileSync(path.join(G0, "tools", "fixtures", "answer-g0.md"), "utf8");
const parsed = parseRecords(fixture);
const sum = summarize(parsed);
check("parser.counts", sum.records === 5 && sum.well_formed === 3 && sum.malformed === 2 && sum.gaps === 3,
  JSON.stringify(sum));
const byN = new Map(parsed.records.map((r) => [r.n, r]));
check("parser.good", byN.get(1).well_formed && byN.get(2).well_formed && byN.get(3).well_formed,
  JSON.stringify([...byN.values()].map((r) => [r.n, r.well_formed])));
check("parser.missing-quote", !byN.get(4).well_formed && byN.get(4).problems.includes("missing:QUOTE"),
  JSON.stringify(byN.get(4).problems));
check("parser.bad-enum", !byN.get(5).well_formed && byN.get(5).problems.includes("enum:POLARITY") && byN.get(5).problems.includes("enum:STAGE"),
  JSON.stringify(byN.get(5).problems));
check("parser.citations-stripped", byN.get(1).REF.endsWith("akathisia") && !byN.get(1).REF.includes("[1]"),
  JSON.stringify(byN.get(1).REF));
check("parser.fields", byN.get(2).FROM === "putamen" && byN.get(2).FROM_KIND === "REGION"
  && byN.get(2).RELATION === "CO_OCCURS_WITH" && byN.get(2).TO === "akathisia" && byN.get(2).TO_KIND === "AKATHISIA",
  JSON.stringify(byN.get(2)));
check("parser.gaps", parsed.gaps.length === 3 && parsed.gaps[0] === "no fixture record exists for"
  && parsed.gaps[1] === "pupillometry" && parsed.gaps[2] === "petrosal vein sampling",
  JSON.stringify(parsed.gaps));

// ---------- (2) R5 decision logic on canned responses ----------
const seedHttp = (url, bodyObj) => {
  const key = sha256(url);
  const f = path.join(CACHE_HTTP, key.slice(0, 2), key + ".json");
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, JSON.stringify({ url, status: 200, body: JSON.stringify(bodyObj) }));
};
const ols4Url = (name, ontology) => `https://www.ebi.ac.uk/ols4/api/search?q=${encodeURIComponent(name)}&ontology=${ontology}`;
const obo = (id) => `http://purl.obolibrary.org/obo/${id}`;
const doc = (id, label) => ({ iri: obo(id), label, synonym: [] });

seedHttp(ols4Url("zz test region one", "uberon"), { response: { docs: [doc("UBERON_9999001", "zz test region one")] } });
seedHttp(ols4Url("zz test region two", "uberon"), { response: { docs: [doc("UBERON_9999002", "zz test region two")] } });
seedHttp(ols4Url("zz test region twin", "uberon"), { response: { docs: [doc("UBERON_9999003", "zz test region twin"), doc("UBERON_9999004", "zz test region twin")] } });
seedHttp(ols4Url("zz no match region", "uberon"), { response: { docs: [] } });
seedHttp("https://rest.uniprot.org/uniprotkb/search?query=" + encodeURIComponent("(gene_exact:ZZTESTIN) AND organism_id:9606 AND reviewed:true") + "&fields=accession&size=100&format=json",
  { results: [{ primaryAccession: "P99999" }] });
seedHttp("https://www.ebi.ac.uk/chembl/api/data/molecule/search.json?q=" + encodeURIComponent("ZZTESTCOMPOUND") + "&limit=100",
  { molecules: [{ molecule_chembl_id: "CHEMBL999999", pref_name: "ZZTESTCOMPOUND", molecule_synonyms: [] },
    { molecule_chembl_id: "CHEMBL999998", pref_name: "ZZTESTCOMPOUND HCL", molecule_synonyms: [] }] });

// pre-seeded resolver cache for the two resolveId confirmations (offline)
const resolverDir = path.join(WORK, "selftest", "resolver-cache");
for (const [scheme, value] of [["uniprot", "P99999"], ["chembl", "CHEMBL999999"]]) {
  const f = path.join(resolverDir, scheme, `${value}.json`);
  fs.mkdirSync(path.dirname(f), { recursive: true });
  fs.writeFileSync(f, JSON.stringify({ ok: true, scheme, id: value, record: { selftest: true } }));
}

const synthNodes = [{ id: "receptor/drd2", title: "DRD2 receptor", aliases: ["D2 receptor"] }];
const synthIdx = R5.graphAliasIndex(synthNodes);
const rp = (name, kind) => R5.resolvePair({ name, kind }, synthIdx);

check("r5.akathisia-fixpoint", (await rp("akathisia", "AKATHISIA")).id === "phenotype/akathisia");
{
  const r = await rp("D2 receptor", "PROTEIN");
  check("r5.graph-alias", r.status === "RESOLVED" && r.id === "receptor/drd2" && r.source === "graph", JSON.stringify(r));
}
{
  const r = await rp("zz test region one", "REGION");
  check("r5.one-match", r.status === "RESOLVED" && r.id === "UBERON:9999001", JSON.stringify(r));
}
{
  const r = await rp("zz test region twin", "REGION");
  check("r5.two-matches", r.status === "QUARANTINE_AMBIGUOUS" && r.candidates.length === 2, JSON.stringify(r));
}
{
  const r = await rp("zz no match region", "REGION");
  check("r5.zero-matches", r.status === "QUARANTINE_NO_MATCH", JSON.stringify(r));
}
{
  const r = await rp("ZZTESTIN", "PROTEIN");
  check("r5.uniprot-confirm", r.status === "RESOLVED" && r.id === "uniprot:P99999", JSON.stringify(r));
}
{
  const r = await rp("ZZTESTCOMPOUND", "COMPOUND");
  check("r5.chembl-synonym-filter", r.status === "RESOLVED" && r.id === "chembl:CHEMBL999999", JSON.stringify(r));
}
{
  const r = await rp("zz test region one -> zz test region two", "CONNECTION");
  check("r5.connection", r.status === "RESOLVED" && r.id === "circuit/UBERON:9999001--UBERON:9999002", JSON.stringify(r));
}
{
  const r = await rp("no arrow here", "CONNECTION");
  check("r5.connection-format", r.status === "QUARANTINE_FORMAT", JSON.stringify(r));
}
{
  const r = await rp("zz test region twin -> zz test region one", "CONNECTION");
  check("r5.connection-ambiguous-part", r.status === "QUARANTINE_AMBIGUOUS", JSON.stringify(r));
}

// ---------- (3) combination rule: all 16 judge pairs + arbiter branches ----------
const S = "SUPPORTED", NS = "NOT_SUPPORTED", P = "PARTIAL", CD = "CANNOT_DETERMINE";
const v = (verdict, quote_invalid = false) => ({ verdict, quote_invalid });
const arbVariants = [
  ["SUPPORTED+validquote", v(S)],
  ["SUPPORTED->invalidquote(sanitized)", v(CD, true)],
  ["NOT_SUPPORTED", v(NS)],
  ["PARTIAL", v(P)],
  ["CANNOT_DETERMINE", v(CD)],
];
const expectNoArb = (a, b) =>
  a === S && b === S ? "CLEARED"
    : a !== S && b !== S ? (a === CD && b === CD ? "INSUFFICIENT" : "REJECTED")
      : "INSUFFICIENT"; // split without an arbiter result: defensive branch
for (const a of JUDGE_VERDICTS) {
  for (const b of JUDGE_VERDICTS) {
    const r = combine(v(a), v(b), null, false);
    check(`combine.${a}/${b}.no-arb`, r.final_state === expectNoArb(a, b) && r.arbiter_called === false,
      `got ${r.final_state}`);
    if ((a === S) !== (b === S)) {
      for (const [label, arb] of arbVariants) {
        for (const load of [false, true]) {
          const rr = combine(v(a), v(b), arb, load);
          const expected =
            !load ? (arb.verdict === S ? "CLEARED" : arb.verdict === NS || arb.verdict === P ? "REJECTED" : "INSUFFICIENT")
              : (arb.verdict === S ? "INSUFFICIENT" : "REJECTED");
          check(`combine.${a}/${b}.load=${load}.arb=${label}`, rr.final_state === expected && rr.arbiter_called === true,
            `got ${rr.final_state}`);
        }
      }
    }
  }
}

// ---------- (3b) sanitizeVerdict: quote-invalid conversion ----------
const abs = "D2 receptor availability was reduced in the striatum. Holozyme levels rose.";
const bad = sanitizeVerdict({ verdict: S, quote: "This sentence is nowhere in the abstract at all.", species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "ACUTE" }, abs);
check("sanitize.quote-invalid", bad.verdict === CD && bad.quote_invalid === true, JSON.stringify(bad));
const good = sanitizeVerdict({ verdict: S, quote: "D2 receptor availability was reduced in the striatum." }, abs);
check("sanitize.valid", good.verdict === S && good.quote_invalid === false, JSON.stringify(good));
const junk = sanitizeVerdict("not an object", abs);
check("sanitize.junk", junk.verdict === CD && junk.unparseable === true, JSON.stringify(junk));

// ---------- (4) mulberry32 determinism ----------
const r1seq = Array.from({ length: 8 }, mulberry32(20261003));
const r2seq = Array.from({ length: 8 }, mulberry32(20261003));
check("mulberry32.same-seed", JSON.stringify(r1seq) === JSON.stringify(r2seq));
check("mulberry32.diff-seed", JSON.stringify(Array.from({ length: 8 }, mulberry32(20261004))) !== JSON.stringify(r1seq));
const items = Array.from({ length: 50 }, (_, i) => `i${i}`);
check("shuffle.deterministic", JSON.stringify(shuffle(items, 42)) === JSON.stringify(shuffle(items, 42)));
check("shuffle.seed-sensitive", JSON.stringify(shuffle(items, 42)) !== JSON.stringify(shuffle(items, 43)));
check("shuffle.permutation", JSON.stringify([...shuffle(items, 42)].sort()) === JSON.stringify([...items].sort()));
check("mulberry32.range", r1seq.every((x) => x >= 0 && x < 1));

// ---------- (5) quoteInAbstract: four hand cases ----------
const abstract = "Low-frequency power was higher in the akathisia group than in controls. D2 receptor availability was reduced in the striatum.";
check("quote.exact", quoteInAbstract("low-frequency power was higher in the akathisia group than in CONTROLS.", abstract) === "EXACT");
check("quote.ellipsis", quoteInAbstract("Low-frequency power was higher ... in controls.", abstract) === "EXACT");
check("quote.d2-vs-D(2)", quoteInAbstract("D(2) receptor availability was reduced in the striatum.", abstract) === "COMPACT");
check("quote.absent", quoteInAbstract("Total nonsense that appears nowhere in this text.", abstract) === "ABSENT");

// ---------- (6) metrics on a synthetic verdict set ----------
const dir = path.join(WORK, "selftest");
fs.rmSync(dir, { recursive: true, force: true });
fs.mkdirSync(dir, { recursive: true });
const calib = [
  { id: "T-a", set: "TRUE", pmid: "111", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "T-b", set: "TRUE", pmid: "222", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "F-a", set: "FALSE", pmid: "333", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
  { id: "FL-a", set: "FLIPPED", pmid: "444", expected: { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" } },
];
const seeds = [{ id: "SW-a", set: "SWAPPED", pmid: "555" }];
const grounding = [
  { lead_id: "L1", run: "W1R1", wing: "1", ref_key_hash: "r1", resolve_status: "RESOLVED", has_abstract: true, quote_status: "EXACT", tier_cap: "T2", from: "DRD2", from_kind: "PROTEIN", relation: "ANTAGONIZES", to: "akathisia", to_kind: "AKATHISIA" },
  { lead_id: "L2", run: "W1R1", wing: "1", ref_key_hash: "r2", resolve_status: "RESOLVED", has_abstract: true, quote_status: "ABSENT", tier_cap: "T2", from: "zz test region one", from_kind: "REGION", relation: "CO_OCCURS_WITH", to: "akathisia", to_kind: "AKATHISIA" },
  { lead_id: "L3", run: "W1R1", wing: "1", ref_key_hash: "r3", resolve_status: "NOT_FOUND", has_abstract: false, quote_status: null, tier_cap: null, from: "GABA", from_kind: "COMPOUND", relation: "MODULATES_NEGATIVELY", to: "inner restlessness", to_kind: "SYMPTOM" },
  { lead_id: "L4", run: "W2R1", wing: "2", ref_key_hash: "r4", resolve_status: "RESOLVED", has_abstract: true, quote_status: "EXACT", tier_cap: "T3", from: "DRD2", from_kind: "PROTEIN", relation: "ANTAGONIZES", to: "akathisia", to_kind: "AKATHISIA" },
  { seed_id: "F01", resolve_status: "RESOLVED" },
  { seed_id: "F02", resolve_status: "NOT_FOUND" },
];
const nodesRows = [
  { key: "PROTEIN:drd2", name: "DRD2", kind: "PROTEIN", status: "RESOLVED", id: "receptor/drd2" },
  { key: "AKATHISIA:akathisia", name: "akathisia", kind: "AKATHISIA", status: "RESOLVED", id: "phenotype/akathisia" },
  { key: "REGION:zz test region one", name: "zz test region one", kind: "REGION", status: "RESOLVED", id: "UBERON:9999001" },
  { key: "REGION:zz test region twin", name: "zz test region twin", kind: "REGION", status: "QUARANTINE_AMBIGUOUS" },
  { key: "REGION:zz no match region", name: "zz no match region", kind: "REGION", status: "QUARANTINE_NO_MATCH" },
];
const J = (verdict, labels) => ({ verdict, quote_invalid: false, ...labels });
const verdicts = [
  { item_id: "T-a", pass: "first", set: "calibration", final_state: "CLEARED", j1: J(S, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(S, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "T-b", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "EPS_GENERAL", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "EPS_GENERAL", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "F-a", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: "HUMAN", design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "FL-a", pass: "first", set: "calibration", final_state: "REJECTED", j1: J(NS, { species: null, design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }), j2: J(NS, { species: null, design: "PRIMARY_STUDY", scope: "AKATHISIA", clinical_form: "UNCLASSIFIABLE" }) },
  { item_id: "SW-a", pass: "first", set: "swapped", final_state: "REJECTED", j1: J(NS, {}), j2: J(NS, {}) },
  { item_id: "L1", pass: "first", set: "lead", final_state: "CLEARED", j1: J(S, {}), j2: J(S, {}) },
];
// repeat pass: identical per-seat verdicts (kappa = 1), decides nothing
for (const id of ["T-a", "T-b", "F-a", "FL-a"]) {
  const f = verdicts.find((r) => r.item_id === id && r.pass === "first");
  verdicts.push({ item_id: id, pass: "repeat", set: "calibration", final_state: null, j1: f.j1, j2: f.j2 });
}
const itemsRows = [{ item_id: "L1", set: "lead", wing: "1", run: "W1R1", lead_id: "L1", pmid: "111", from_id: "receptor/drd2", to_id: "phenotype/akathisia", quote_status: "EXACT" }];
fs.writeFileSync(path.join(dir, "calibration.jsonl"), calib.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "seeds.jsonl"), seeds.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "grounding.jsonl"), grounding.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "nodes.jsonl"), nodesRows.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "verdicts.jsonl"), verdicts.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "items-first.jsonl"), itemsRows.map((r) => JSON.stringify(r)).join("\n") + "\n");
fs.writeFileSync(path.join(dir, "ledger.json"), JSON.stringify({ seats: { j1: { requests: 4, inputTokens: 100, outputTokens: 100, costUsd: 1.5 }, j2: { requests: 4, inputTokens: 100, outputTokens: 100, costUsd: 2.0 } }, totalCostUsd: 3.5 }));
fs.mkdirSync(path.join(dir, "oe"), { recursive: true });
fs.writeFileSync(path.join(dir, "oe", "W1R1.json"), JSON.stringify({ run: "W1R1", article_id: "a1", records: 10, well_formed: 8, gaps: 2 }) + "\n");
fs.writeFileSync(path.join(dir, "oe", "W2R1.json"), JSON.stringify({ run: "W2R1", article_id: "a2", records: 8, well_formed: 7, gaps: 1 }) + "\n");
fs.writeFileSync(path.join(dir, "oe", "W1R1x.json"), JSON.stringify({ run: "W1R1x" }) + "\n"); // no article_id: not an ask

const m = computeMetrics({
  calib: path.join(dir, "calibration.jsonl"),
  seeds: path.join(dir, "seeds.jsonl"),
  grounding: path.join(dir, "grounding.jsonl"),
  nodes: path.join(dir, "nodes.jsonl"),
  verdicts: path.join(dir, "verdicts.jsonl"),
  items: path.join(dir, "items-first.jsonl"),
  ledger: path.join(dir, "ledger.json"),
  oeDir: path.join(dir, "oe"),
  prereg: path.join(dir, "absent-prereg.json"),
  exclusions: path.join(dir, "absent-exclusions.json"),
  kappaWork: path.join(dir, "kappa"),
  commit: "selftest",
});
const near = (x, y, eps = 1e-9) => Math.abs(x - y) < eps;
check("metrics.m1", near(m.m1.value, 0.75) && m.m1.distinct_references === 4 && m.m1.resolved === 3 && m.m1.pass, JSON.stringify(m.m1));
check("metrics.m2", near(m.m2.value, 2 / 3) && m.m2.quote_not_absent === 2 && m.m2.resolved_with_abstract === 3 && !m.m2.pass, JSON.stringify(m.m2));
check("metrics.m3", near(m.m3.value, 0.5) && m.m3.cleared === 1 && m.m3.n === 2 && !m.m3.pass, JSON.stringify(m.m3));
check("metrics.m4", m.m4.value === 1 && m.m4.not_cleared === 3 && m.m4.n === 3 && m.m4.pass, JSON.stringify(m.m4));
check("metrics.m5", near(m.m5.value, 0.75) && m.m5.fabricated_not_resolved === 1 && !m.m5.pass, JSON.stringify(m.m5));
check("metrics.m6.species", near(m.m6.seats.j1.species.accuracy, 0.75) && !m.m6.seats.j1.species.pass, JSON.stringify(m.m6.seats.j1.species));
check("metrics.m6.scope", near(m.m6.seats.j1.scope.accuracy, 0.75) && !m.m6.seats.j1.scope.pass, JSON.stringify(m.m6.seats.j1.scope));
check("metrics.m7.kappa", m.m7.j1.k === 1 && m.m7.j2.k === 1 && m.m7.pass, JSON.stringify([m.m7.j1, m.m7.j2]));
check("metrics.m8", m.m8.pass === null && m.m8.reported_only === true
  && m.m8.per_kind.PROTEIN.resolved === 1 && m.m8.per_kind.PROTEIN.distinct === 1
  && m.m8.per_kind.AKATHISIA.resolved === 1 && m.m8.per_kind.REGION.resolved === 1
  && m.m8.distinct_name_kind_pairs === 3, JSON.stringify(m.m8));
check("metrics.m9", m.m9.oe_asks === 2 && near(m.m9.spend_usd, 3.5) && m.m9.pass, JSON.stringify(m.m9));
check("metrics.per-wing", m.reported.per_wing["1"].records === 10 && m.reported.per_wing["1"].panel_items === 1
  && m.reported.per_wing["1"].cleared === 1 && m.reported.per_wing["1"].stageable === 1
  && m.reported.per_wing["2"].resolved === 1 && m.reported.per_wing["1"].gaps_lines === 2, JSON.stringify(m.reported.per_wing));
check("metrics.quarantine", m.reported.quarantine.QUARANTINE_AMBIGUOUS === 1 && m.reported.quarantine.QUARANTINE_NO_MATCH === 1, JSON.stringify(m.reported.quarantine));
check("metrics.cross-wing", m.reported.cross_wing_node_count === 2, JSON.stringify(m.reported.cross_wing_nodes));
check("metrics.verdict", m.verdict === "FAIL" && JSON.stringify([...m.failing_metrics].sort()) === JSON.stringify(["M2", "M3", "M5", "M6"]),
  JSON.stringify(m.failing_metrics));

// ---------- result ----------
if (failures.length) {
  console.error(`selftest FAIL: ${failures.length} case(s)`);
  for (const f of failures) console.error("  - " + f);
  process.exit(1);
}
console.log("selftest PASS");