// G0 v3 copy (discovery/schema/HANDOFF-2026-10-04.md T1 s3, P3 reuse) of cureallaka@39073ee
// discovery/mechmap/tools/panel/build-tf-items.mjs (last changed a7bba33). Adapted: items for every
// staged edge (184) plus the 24 corrupted NEG edges (P2), not only the 48 seat-gate items; the P1
// rendering from v2lib.mjs (clinical_form DISAGREE shown as UNCLASSIFIABLE, amendment 2; a label falls
// back to the graph node's title); paths under work/g0/v3/; an assertion that every staged PMID has
// an F7 abstract (a PMID without one would make its items TF_NO_ABSTRACT, with no model call).
//
// build-tf-items.mjs -- the G0 v3 panel items, rendered as §6 P1-P2 says: EDGE = "<FROM label>
// —<RELATION>→ <TO label>"; relations as their enum; the edge id never appears in a prompt; judges see
// no set membership (the item's `set` field is metadata for metrics and never reaches a prompt).
// Reads V3/calibration-tf-v1.jsonl (no text), the v2 staged edges and nodes, and the F7 abstracts;
// writes the text-bearing items to the gitignored work/g0/v3/panel/ and prints counts and hashes only.
//   items-first.jsonl   every staged edge (set POS, KNOWN or STAGED) + every NEG item
//   items-repeat.jsonl  the 48 POS and NEG items (P4 repeat pass)
import fs from "node:fs";
import path from "node:path";
import { ROOT, readJSONL, writeJSONL, sha256 } from "./lib.mjs";
import { WORK_V3, STAGED_V2, CALIBRATION, loadAbstracts, hasAbstract, makeLabeler, renderSlots, applyCorruption, tfItemId } from "./v2lib.mjs";

export const ITEMS_FIRST = path.join(WORK_V3, "panel", "items-first.jsonl");
export const ITEMS_REPEAT = path.join(WORK_V3, "panel", "items-repeat.jsonl");

export function renderItems(cal, edges, nodes, text, titleOf) {
  const E = new Map(edges.map((e) => [e.edge_id, e]));
  const label = makeLabeler(nodes, titleOf);
  const calByEdge = new Map(cal.filter((r) => r.set === "POS" || r.set === "KNOWN").map((r) => [r.edge_id, r]));
  const item = (e, { item_id, set, type }) => {
    const t = text.get(String(e.pmid));
    const ok = hasAbstract(t);
    return {
      item_id, set, type: type ?? null, edge_id: e.edge_id, pmid: String(e.pmid), load_bearing: !!e.load_bearing,
      has_abstract: ok, title: ok ? t.title : "", abstract: ok ? t.abstract : "",
      slots: renderSlots(e, label),
    };
  };
  const first = [];
  for (const e of edges) {
    const c = calByEdge.get(e.edge_id);
    const id = tfItemId(e.edge_id);
    if (c && c.item_id !== id) throw new Error(`item id mismatch for ${e.edge_id}`);
    first.push(item(e, { item_id: id, set: c ? c.set : "STAGED" }));
  }
  for (const c of cal.filter((r) => r.set === "NEG")) {
    const src = E.get(c.edge_id);
    if (!src) throw new Error(`no staged edge ${c.edge_id}`);
    if (c.item_id !== tfItemId(`${c.edge_id}:${c.type}`)) throw new Error(`item id mismatch for ${c.item_id}`);
    first.push(item(applyCorruption(src, c.corrupted), { item_id: c.item_id, set: "NEG", type: c.type }));
  }
  const ids = new Set(first.map((i) => i.item_id));
  if (ids.size !== first.length) throw new Error("duplicate item ids");
  for (const it of first) for (const [k, v] of Object.entries(it.slots)) if (v == null || v === "") throw new Error(`${it.item_id}: empty slot ${k}`);
  const repeat = first.filter((i) => i.set === "POS" || i.set === "NEG");
  return { first, repeat };
}

async function main() {
  const cal = readJSONL(CALIBRATION);
  const edges = readJSONL(path.join(STAGED_V2, "edges.jsonl"));
  const nodes = readJSONL(path.join(STAGED_V2, "nodes.jsonl"));
  const text = loadAbstracts();
  const missing = [...new Set(edges.map((e) => String(e.pmid)))].filter((p) => !hasAbstract(text.get(p))).sort();
  const { first, repeat } = renderItems(cal, edges, nodes, text);
  writeJSONL(ITEMS_FIRST, first);
  writeJSONL(ITEMS_REPEAT, repeat);
  const by = (rows) => { const o = {}; for (const r of rows) { const k = `${r.set}${r.type ? ":" + r.type : ""}`; o[k] = (o[k] ?? 0) + 1; } return o; };
  const disagreeShown = edges.filter((e) => e.labels?.clinical_form === "DISAGREE").length;
  const fileSha = (f) => sha256(fs.readFileSync(f, "utf8"));
  console.log(JSON.stringify({
    items_first: first.length, items_repeat: repeat.length, first_by_set: by(first), repeat_by_set: by(repeat),
    staged_pmids: new Set(edges.map((e) => String(e.pmid))).size, staged_pmids_without_abstract: missing,
    no_abstract_items: first.filter((i) => !i.has_abstract).length, disagree_rendered_unclassifiable: disagreeShown,
    calibration_sha256: sha256(fs.readFileSync(CALIBRATION, "utf8").replace(/\r\n/g, "\n")),
    items_first_sha256: fileSha(ITEMS_FIRST), items_repeat_sha256: fileSha(ITEMS_REPEAT),
    wrote: [ITEMS_FIRST, ITEMS_REPEAT].map((f) => path.relative(ROOT, f).replace(/\\/g, "/")),
  }));
  if (missing.length) process.exitCode = 1;
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("build-tf-items.mjs")) await main();
