// Extracts the vendor a pipeline mechanism-class cards (vendor-map.html const P entries with a
// non-empty st field — 30 cards) into pathways/data/pipeline.js for pipeline.html.
// Same eval-grab technique as build-manifest.mjs. Family colors replicate the map's own mapping
// (CATS.forEach((c,i)=>c.col=PAL[i]) with the light-theme variant darkened 25% via deepen()).
// Deterministic: no timestamps — two consecutive runs produce byte-identical output.
import fs from "node:fs";
const src = fs.readFileSync(new URL("../../vendor-map.html", import.meta.url), "utf8");
// multi-line arrays terminated by "\n];" (P, VENDORS, CATS — as in build-manifest.mjs)
const grab = name => { const a = src.indexOf(`const ${name}=[`); const b = src.indexOf("\n];", a); return eval(src.slice(a + name.length + 7, b + 2)); };
// single-line array terminated by "];" (PAL)
const grabInline = name => { const a = src.indexOf(`const ${name}=[`); const b = src.indexOf("];", a); return eval(src.slice(a + name.length + 7, b + 1)); };
const P = grab("P"), VENDORS = grab("VENDORS"), CATS = grab("CATS"), PAL = grabInline("PAL");

const deepen = (h, k) => "#" + [1, 3, 5].map(i => Math.round(parseInt(h.slice(i, i + 2), 16) * (1 - k)).toString(16).padStart(2, "0")).join("");
const famColor = c => ({ d: c, l: deepen(c, 0.25) });
const families = Object.fromEntries(CATS.map((c, i) => [c.id, { n: c.n, s: c.s, col: famColor(PAL[i % PAL.length]) }]));
const vendors = Object.fromEntries(VENDORS.map(v => [v.id, { n: v.n, col: { d: v.c.d, l: v.c.l } }]));

const items = P.filter(p => p.st).map(p => ({
  id: p.id, name: p.n, stage: p.st, status: p.s,
  vendorDesigned: !!p.dg, unverified: !!p.fl,
  vendors: p.v.split(" ").map(v => vendors[v] ? vendors[v].n : v),
  vendorIds: p.v.split(" "),
  families: p.c.split(" ").map(c => {
    if (!families[c]) throw new Error("unknown family id: " + c + " (item " + p.id + ")");
    return { id: c, n: families[c].n, s: families[c].s, col: families[c].col };
  }),
  note: p.m,
}));

// stage vocabulary: the distinct st values in the data's own first-appearance order
const stages = [...new Set(items.map(i => i.stage))];
if (items.some(i => !i.stage || typeof i.stage !== "string")) throw new Error("pipeline item without a usable stage");
if (new Set(items.map(i => i.id)).size !== items.length) throw new Error("duplicate pipeline item ids");

const out = {
  source: "Extracted from vendor-map.html const P (entries with a non-empty st field — the vendor a pipeline mechanism-class cards) by pathways/tools/build-pipeline.mjs. Stage names, the stage order (first appearance in the map data), the card order within each stage, statuses and map notes are the vendor-map data's own, carried as-is. Family colors replicate the map's palette (PAL by CATS index; light-theme variant darkened 25% exactly like the map's deepen()). Stages are vendor-stated R&D stages, not clinical or regulatory status.",
  stages, items, families, vendors,
};
fs.writeFileSync(new URL("../data/pipeline.js", import.meta.url), "window.PIPELINE=" + JSON.stringify(out) + ";\n");
const perStage = stages.map(s => s + " " + items.filter(i => i.stage === s).length).join(", ");
console.log(items.length + " pipeline cards; " + stages.length + " stages: " + perStage);
console.log("multi-family cards: " + items.filter(i => i.families.length > 1).map(i => i.id + "(" + i.families.map(f => f.id).join("+") + ")").join(", ") || "none");
console.log("vendor-designed: " + items.filter(i => i.vendorDesigned).map(i => i.id).join(", "));
