// selftest-resolve.mjs -- end-to-end proof for swarm/lib/resolve.mjs (WP-1 T2.4).
//
// Run from anywhere: node swarm/lib/selftest-resolve.mjs
//
// Checks:
//   1. a known PMID resolves with the exact title (PMID 11229973)
//   2. a fabricated well-formed 9-digit PMID is REFUSED
//   3. PMID 11229973 classifies as REVIEW (title ends "A new hypothesis."; pubtype Review)
//   4. UniProt P28223 (5-HT2A) resolves
//   5. PMID 30292574's journal resolves to Addictive Behaviors (the Pass B labelling error
//      found by the 2026-09-21 program review)
//
// The second run must make ZERO network requests (everything comes from the disk cache at
// swarm/.cache/resolver/, which is gitignored). This run's request count is printed at the
// end; compare across runs.

import { resolveId, networkRequestCount } from "./resolve.mjs";

const EXPECTED_TITLE_11229973 =
  "Does fast dissociation from the dopamine d(2) receptor explain the action of atypical antipsychotics?: A new hypothesis.";
const FABRICATED_PMID = "999999999"; // well-formed shape, does not exist
const UNIPROT_5HT2A = "P28223";
const PMIJ_30292574 = "30292574";

let failures = 0;
const check = (name, cond, detail) => {
  console.log((cond ? "PASS" : "FAIL") + "  " + name + (cond ? "" : "  -- " + detail));
  if (!cond) failures++;
};

// 1. known PMID resolves with the exact title
const r1 = await resolveId("pmid", "11229973");
check("PMID 11229973 resolves", r1.ok === true, r1.reason ?? "not ok");
check("PMID 11229973 exact title", r1.ok && r1.record.title === EXPECTED_TITLE_11229973,
  "got: " + (r1.ok ? JSON.stringify(r1.record.title) : "(no record)"));

// 2. a fabricated 9-digit PMID is refused
const r2 = await resolveId("pmid", FABRICATED_PMID);
check("fabricated PMID " + FABRICATED_PMID + " refused", r2.ok === false, r2.ok ? "unexpectedly resolved" : r2.reason);

// 3. PMID 11229973 classifies as REVIEW
check("PMID 11229973 design_class REVIEW",
  r1.ok && String(r1.record.design_class).startsWith("REVIEW"),
  "got: " + (r1.ok ? r1.record.design_class : "(no record)"));
if (r1.ok) {
  check("PMID 11229973 tier_cap T3 via SECONDARY_REVIEW",
    r1.record.tier_cap && r1.record.tier_cap.tier === "T3" && r1.record.tier_cap.source_class === "SECONDARY_REVIEW",
    "got: " + JSON.stringify(r1.record.tier_cap));
}

// 4. UniProt P28223 resolves
const r4 = await resolveId("uniprot", UNIPROT_5HT2A);
check("UniProt " + UNIPROT_5HT2A + " resolves", r4.ok === true, r4.reason ?? "not ok");
if (r4.ok) {
  check("UniProt " + UNIPROT_5HT2A + " is HTR2A", /5-hydroxytryptamine receptor 2A/i.test(r4.record.protein ?? ""),
    "got: " + r4.record.protein);
}

// 5. PMID 30292574's journal resolves to Addictive Behaviors
const r5 = await resolveId("pmid", PMIJ_30292574);
check("PMID " + PMIJ_30292574 + " resolves", r5.ok === true, r5.reason ?? "not ok");
check("PMID " + PMIJ_30292574 + " journal is Addictive Behaviors",
  r5.ok && (r5.record.journal ?? "").toLowerCase() === "addictive behaviors",
  "got: " + (r5.ok ? JSON.stringify(r5.record.journal) : "(no record)"));

console.log("");
console.log("network requests this run: " + networkRequestCount());
console.log("first run of a fresh cache should be > 0; the immediately following re-run must be 0.");
console.log(failures === 0 ? "selftest: ALL CHECKS PASS" : "selftest: " + failures + " CHECK(S) FAILED");
process.exit(failures === 0 ? 0 : 1);
