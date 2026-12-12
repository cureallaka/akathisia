// one-off: check apply-patches against the revision shapes Snow actually produced
import { applyPatches } from "../tools/apply-patches.mjs";
const base = { nodes: [{ id: "a", layer: 0 }, { id: "b", layer: 2 }], edges: [{ id: "e1", source: "a", target: "b", type: "agonist", sign: 1, evidence: { grade: "E6", citations: [{ id: "PMID:1", title: "x" }], inferred: true } }] };
const p = { _turn: "t2", revise: [
  { target: "e1", field: "evidence.citations", to: "add PMID:39406391 (in-silico predicts MAO-B)" },
  { target: "e1", field: "evidence.citations (append)", to: [{ id: "PMID:2", title: "y" }] },
  { target: "e1", field: "evidence.citations", to: "add {id:'PMID:33714970', title:'Combined nicotinamide N-methyltransferase inhibition'}" },
  { target: "e1", field: "evidence", to: "Downgrade to a documented ATTEMPT" },
  { target: "e1", field: "evidence", to: { grade: "E4" } },
  { target: "e1", field: "evidence.citations[0].id", to: "PMID:999" },
] };
const m = applyPatches(base, [p]); const e = m.edges[0];
console.log(JSON.stringify(e.evidence, null, 1));
console.log(e._rev.map(r => `${r.field} applied=${r.applied}`).join("\n"));
const p2 = { _turn: "t3", revise: [{ target: "e1", field: "evidence.citations", to: "[{\"id\": \"PMID:5\", \"title\": \"replaced\"}]" }] };
console.log(JSON.stringify(applyPatches(base, [p2]).edges[0].evidence.citations));
