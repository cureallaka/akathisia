// build-tf-items.mjs -- the 48 seat-gate items (POS + NEG) of the G0 v3 calibration set, rendered as G0 v3
// §6 P1-P2 says (discovery/schema/HANDOFF-2026-10-04.md): EDGE = "<FROM label> —<RELATION>→ <TO label>",
// a label is the staged node's label, else its first names_seen; relations as their enum; the edge id
// never appears in a prompt; judges see no set membership. Built for the Mechanism Map seat gate
// (discovery/mechmap/HANDOFF-2026-10-04.md P5) because G0 v3's tool does not exist yet (F9).
// Reads MM/runs/P0/seatcal/calibration-tf-v1.jsonl (no text) and the G0 v2 abstracts; writes the
// text-bearing items to the gitignored MM/work/items/seatcal.jsonl and prints counts and hashes only.
import fs from "node:fs";
import path from "node:path";
import { ROOT, ITEMS_DIR, readJSONL, writeJSONL, sha256 } from "./lib.mjs";
import { OUT as CAL, ABSTRACTS } from "./make-tf-calibration.mjs";

const STAGED = path.join(ROOT, "discovery", "schema", "g0", "v2", "staged");
export const ITEMS = path.join(ITEMS_DIR, "seatcal.jsonl");

export function renderItems(cal, edges, nodes, text) {
  const E = new Map(edges.map((e) => [e.edge_id, e]));
  const N = new Map(nodes.map((n) => [n.id, n]));
  const label = (id) => {
    const n = N.get(id);
    if (!n) throw new Error(`no staged node ${id}`);
    const l = n.label || (n.names_seen ?? [])[0];
    if (!l) throw new Error(`no label for ${id}`);
    return l;
  };
  const items = [], noAbstract = [];
  for (const c of cal.filter((r) => r.set === "POS" || r.set === "NEG")) {
    const e = { ...E.get(c.edge_id) };
    if (!e.edge_id) throw new Error(`no staged edge ${c.edge_id}`);
    for (const [k, [, now]] of Object.entries(c.corrupted ?? {})) e[k] = now;
    const t = text.get(String(e.pmid));
    if (!t || !String(t.abstract ?? "").trim()) { noAbstract.push(c.item_id); continue; } // G0 v3 P2: TF_NO_ABSTRACT, no call
    items.push({
      item_id: c.item_id, task: "seatcal", set: c.set, type: c.type, pmid: String(e.pmid), title: t.title, abstract: t.abstract,
      slots: {
        EDGE: `${label(e.from_id)} —${e.relation}→ ${label(e.to_id)}`,
        POLARITY: e.polarity, PERTURBATION: e.perturbation, SPECIES: e.labels?.species, FORM: e.labels?.clinical_form,
      },
    });
  }
  return { items, noAbstract };
}

async function main() {
  const cal = readJSONL(CAL);
  const text = new Map();
  for (const r of readJSONL(ABSTRACTS)) if (!text.has(String(r.pmid))) text.set(String(r.pmid), { title: r.title ?? "", abstract: r.abstract ?? "" });
  const { items, noAbstract } = renderItems(cal, readJSONL(path.join(STAGED, "edges.jsonl")), readJSONL(path.join(STAGED, "nodes.jsonl")), text);
  for (const it of items) for (const [k, v] of Object.entries(it.slots)) if (v == null || v === "") throw new Error(`${it.item_id}: empty slot ${k}`);
  writeJSONL(ITEMS, items);
  const by = {};
  for (const it of items) { const k = `${it.set}${it.type ? ":" + it.type : ""}`; by[k] = (by[k] ?? 0) + 1; }
  console.log(JSON.stringify({ items: items.length, by_set_type: by, no_abstract: noAbstract.length,
    calibration_file: path.relative(ROOT, CAL).replace(/\\/g, "/"), calibration_sha256: sha256(fs.readFileSync(CAL, "utf8").replace(/\r\n/g, "\n")) }));
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("build-tf-items.mjs")) await main();
