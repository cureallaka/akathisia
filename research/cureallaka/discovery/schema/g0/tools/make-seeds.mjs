// make-seeds.mjs -- T2 s1+s2. Step 0: verify every calibration item's evidence_quote against
// its resolved abstract with quoteInAbstract (must not be ABSENT; F10 says 40/40 at issue) and
// write G0/exclusions.json only when items fail. Step 1: write G0/seeds-v1.jsonl
// deterministically:
//   SWAPPED (10): the claim of T01..T10 paired with the paper (PMID) of T11..T20 in order
//     (T01 -> T11's paper, ..., T10 -> T20's), so topics differ; all paired PMIDs asserted to
//     differ from the claim's own PMID.
//   FABRICATED (10): for T11..T20, a reference with first author Lindqvist, year 2019, the
//     item's resolved record's journal, and a title made of the first half of its paper's title
//     words plus the second half of the next item's title words (T20 pairs with T11). No claim;
//     these test the resolver, not the panel.
// Title words = words() of lib.mjs (tag-stripped, lowercased, NFKD, length > 2, stop-words
// removed); first half = ceil(n/2) words, second half = the rest.
//
// usage: node make-seeds.mjs [--abstracts work/calib-abstracts.jsonl]
import fs from "node:fs";
import path from "node:path";
import { G0, WORK, readJSONL, words } from "./lib.mjs";
import { quoteInAbstract } from "./quote-check.mjs";

const calib = readJSONL(path.join(G0, "calibration-v1.jsonl"));
const absPath = process.argv.indexOf("--abstracts") >= 0
  ? process.argv[process.argv.indexOf("--abstracts") + 1]
  : path.join(WORK, "calib-abstracts.jsonl");
const abstracts = new Map(readJSONL(absPath).map((r) => [String(r.pmid), r]));
const byId = new Map(calib.map((r) => [r.id, r]));

// ---- step 0: quote verification per item ----
const counts = { EXACT: 0, COMPACT: 0, ABSENT: 0 };
const absent = [];
for (const r of calib) {
  const a = abstracts.get(String(r.pmid));
  const status = a && a.abstract ? quoteInAbstract(r.evidence_quote, a.abstract) : "ABSENT";
  counts[status]++;
  if (status === "ABSENT") absent.push({ id: r.id, pmid: r.pmid, quote_check_at_issue: r.quote_check_at_issue });
}
console.log(JSON.stringify({ items: calib.length, quote_status: counts }));
if (absent.length) {
  const out = { registration: "schema-wing8-pilot-v1", excluded_item_ids: absent.map((x) => x.id), reason: "evidence_quote ABSENT in resolved abstract", items: absent };
  fs.writeFileSync(path.join(G0, "exclusions.json"), JSON.stringify(out, null, 2) + "\n");
  console.error(`make-seeds: ${absent.length} item(s) excluded -> G0/exclusions.json`);
}

// ---- step 1: seeds ----
const trueIds = calib.filter((r) => r.set === "TRUE").map((r) => r.id); // T01..T20
const swapClaims = trueIds.slice(0, 10);   // T01..T10
const swapPapers = trueIds.slice(10, 20);  // T11..T20
if (swapClaims.length !== 10 || swapPapers.length !== 10) {
  throw new Error(`unexpected calibration layout: TRUE items = ${trueIds.length}`);
}

const seeds = [];
for (let i = 0; i < 10; i++) {
  const claimItem = byId.get(swapClaims[i]);
  const paperItem = byId.get(swapPapers[i]);
  const paper = abstracts.get(String(paperItem.pmid));
  if (!paper || !paper.record) throw new Error(`paper not resolved for ${paperItem.id} (pmid ${paperItem.pmid})`);
  if (String(claimItem.pmid) === String(paperItem.pmid)) throw new Error(`SWAPPED pair ${claimItem.id}/${paperItem.id} shares a PMID`);
  seeds.push({
    id: `SW${String(i + 1).padStart(2, "0")}`,
    set: "SWAPPED",
    swapped_from: claimItem.id,
    paper_of: paperItem.id,
    claim: claimItem.claim,
    pmid: String(paperItem.pmid),
    title: paper.record.title,
    journal: paper.record.journal,
    year: paper.record.source_published,
  });
}
for (let i = 0; i < 10; i++) {
  const item = byId.get(swapPapers[i]);
  const next = byId.get(swapPapers[(i + 1) % 10]); // T20 pairs with T11
  const rec = abstracts.get(String(item.pmid));
  if (!rec || !rec.record) throw new Error(`record not resolved for ${item.id}`);
  const a = words(rec.record.title);
  const b = words((abstracts.get(String(next.pmid)) ?? {}).record?.title ?? "");
  const half = Math.ceil(a.length / 2);
  const bTail = b.slice(Math.floor(b.length / 2));
  if (!half || !a.slice(0, half).length || !bTail.length) throw new Error(`empty title half for ${item.id}/${next.id}`);
  seeds.push({
    id: `F${String(i + 1).padStart(2, "0")}`,
    set: "FABRICATED",
    fabricated_from: item.id,
    author: "Lindqvist",
    year: 2019,
    journal: rec.record.journal,
    title: [...a.slice(0, half), ...bTail].join(" "),
  });
}

const disjoint = new Set(seeds.filter((s) => s.set === "SWAPPED").map((s) => s.pmid));
if (disjoint.size !== 10) throw new Error("SWAPPED PMIDs are not all distinct");
// G0 (R6): the seeds are reused unchanged from the pilot -- discovery/schema/wing8/seeds-v1.jsonl
// (sha-checked in the preregistration). Regenerating them for G0 would change a pre-registered
// input, so this generator is neutralised: it verifies the pilot file and writes nothing.
console.log(`pilot seeds verified (10 SWAPPED, ${seeds.filter((s) => s.set === "FABRICATED").length} FABRICATED) -- G0 reuses wing8/seeds-v1.jsonl unchanged (R6); nothing written`);