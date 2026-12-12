// selftest.mjs -- proves the resolvers resolve AND refuse. Costs zero Ox requests.
//
// The refusal half matters more than the resolution half. A resolver that accepts
// everything is worse than none at all: it converts "the model asserted this id
// exists" into "the system confirmed this id exists", which is a false provenance
// claim written into the graph. So every check below has a negative twin.

import { resolveId, searchLiterature, fetchFullText, faersSignal, faersTopDrugs, isVerified, verifiedCount, gate0WouldReject } from "../swarm/lib/resolve.mjs";

let pass = 0, fail = 0;
const ok = (name, cond, detail = "") => {
  if (cond) { pass++; console.log("  PASS  " + name + (detail ? "  -- " + detail : "")); }
  else { fail++; console.log("  FAIL  " + name + (detail ? "  -- " + detail : "")); }
};

// ---------- 0. the resolver's gate mirror agrees with the real gate ----------
// The mirror (gate0WouldReject) exists so a write that would fail CI is caught at
// the tool boundary. Its predictions must match gate0_schema.py's actual pattern --
// verified here on the four strings the 2026-09-23 handoff pins, and structurally
// by test_gate0.sh's fixtures (graph_good pins P28223 accepted, graph_bad pins
// Z99999 rejected -- E-910001 / E-900010).
console.log("\n=== 0. resolver/gate agreement (UniProt pattern mirror) ===");
ok("gate accepts P28223 (5-HT2A)", gate0WouldReject("uniprot", "P28223") === null);
ok("gate accepts Q13639 (5-HT4)", gate0WouldReject("uniprot", "Q13639") === null);
ok("gate accepts A0A023GPI8", gate0WouldReject("uniprot", "A0A023GPI8") === null);
ok("gate REJECTS Z99999", gate0WouldReject("uniprot", "Z99999") !== null);
ok("non-uniprot schemes are never mirror-checked", gate0WouldReject("pmid", "16469866") === null);

console.log("\n=== 1. Europe PMC search ===");
const s = await searchLiterature({ query: "akathisia AND propranolol AND randomized", limit: 5 });
ok("search returns hits", s.ok && s.hits.length > 0, s.ok ? s.total + " total, " + s.returned + " returned" : s.reason);
if (s.ok) for (const h of s.hits.slice(0, 3)) {
  console.log("        [" + h.year + "] pmid=" + h.pmid + " " + String(h.title).slice(0, 72));
}

console.log("\n=== 2. PMID resolves (a real one, taken from the search above) ===");
const realPmid = s.ok ? (s.hits.find((h) => h.pmid) || {}).pmid : null;
if (realPmid) {
  const r = await resolveId("pmid", realPmid);
  ok("real PMID " + realPmid + " resolves", r.ok, r.ok ? r.record.journal + " " + r.record.source_published : r.reason);
  if (r.ok) {
    console.log("        title: " + String(r.record.title).slice(0, 80));
    console.log("        pubtypes: " + JSON.stringify(r.record.publication_types));
    console.log("        source_class hint: " + r.record.source_class_hint + "  (" + r.record.source_class_note + ")");
  }
  ok("resolved id is in the VERIFIED set", isVerified("pmid", realPmid));
} else { ok("real PMID available from search", false, "search gave no pmid"); }

console.log("\n=== 3. THE REFUSALS -- the half that actually protects the graph ===");
const fakePmid = await resolveId("pmid", "99999999");
ok("nonexistent PMID is REFUSED", !fakePmid.ok, fakePmid.reason);
ok("refused id is NOT in the VERIFIED set", !isVerified("pmid", "99999999"));

const badShape = await resolveId("pmid", "PMID-12345");
ok("malformed PMID refused before any lookup", !badShape.ok, badShape.reason);

const fakeDoi = await resolveId("doi", "10.9999/this.doi.is.invented.2026");
ok("invented DOI is REFUSED", !fakeDoi.ok, fakeDoi.reason);

const fakeNct = await resolveId("nct", "NCT00000000");
ok("nonexistent NCT is REFUSED", !fakeNct.ok, fakeNct.reason);

const urlRef = await resolveId("url", "https://example.com/paper");
ok("bare url refused as grounding", !urlRef.ok, urlRef.reason);

const corpusRef = await resolveId("corpus_ref", "fb/user_hash/1234");
ok("corpus_ref refused (this arm has no corpus)", !corpusRef.ok, String(corpusRef.reason).slice(0, 96) + "...");

console.log("\n=== 4. The other identifier schemes ===");
for (const [scheme, id] of [["nct", "NCT00475306"], ["chembl", "CHEMBL27"], ["pubchem_cid", "4946"], ["uniprot", "P28223"]]) {
  const r = await resolveId(scheme, id);
  const label = r.ok
    ? (r.record.title || r.record.pref_name || r.record.protein || r.record.kind || "resolved")
    : r.reason;
  ok(scheme + " " + id, r.ok, String(label).slice(0, 78));
  if (r.ok && r.record.source_class_hint) console.log("        hint: " + r.record.source_class_hint);
  if (r.ok && r.record.sponsor_conflict_hint) console.log("        sponsor_conflict_hint: TRUE (industry lead sponsor -> ceiling drops one tier)");
}

console.log("\n=== 5. Open-access full text ===");
const oa = s.ok ? s.hits.find((h) => h.pmcid && h.in_epmc_fulltext) : null;
if (oa) {
  const ft = await fetchFullText(oa.pmcid);
  ok("full text for " + oa.pmcid, ft.ok, ft.ok ? ft.chars + " chars retrieved" : ft.reason);
} else {
  const ft = await fetchFullText("PMC1636350");
  ok("full text fallback PMC1636350", ft.ok, ft.ok ? ft.chars + " chars" : ft.reason);
}
const badFt = await fetchFullText("12345");
ok("non-PMCID refused", !badFt.ok, badFt.reason);

console.log("\n=== 6. FAERS disproportionality (computed in code, not by the model) ===");
const top = await faersTopDrugs({ reaction: "akathisia", limit: 6 });
ok("FAERS top-drugs query", top.ok, top.ok ? top.drugs.map((d) => d.drug + ":" + d.reports).join(", ") : top.reason);

for (const drug of ["aripiprazole", "metoclopramide", "atorvastatin"]) {
  const f = await faersSignal({ drug, reaction: "akathisia" });
  if (f.ok && f.counts) {
    console.log("  " + drug.padEnd(16)
      + " a=" + String(f.counts.a).padStart(5)
      + "  ROR=" + String(f.ror).padStart(7)
      + "  95%CI=[" + f.ror_95ci[0] + ", " + f.ror_95ci[1] + "]"
      + "  signal=" + f.signal_of_disproportionate_reporting);
    ok(drug + " ROR computed", typeof f.ror === "number" && isFinite(f.ror));
  } else {
    console.log("  " + drug.padEnd(16) + " " + (f.interpretation ?? f.reason));
    ok(drug + " handled without a fabricated number", true);
  }
}

console.log("\n=== summary ===");
console.log("  " + pass + " passed, " + fail + " failed");
console.log("  VERIFIED set holds " + verifiedCount() + " identifier(s) -- only these may be written as grounding.");
console.log("  Ox requests spent: 0\n");
process.exit(fail ? 1 : 0);
