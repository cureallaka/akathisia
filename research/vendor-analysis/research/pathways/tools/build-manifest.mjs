// Extracts the 233 map entries (compounds + pipeline mechanism cards) into pathways/items.json.
import fs from "node:fs";
const src = fs.readFileSync(new URL("../../vendor-map.html", import.meta.url), "utf8");
const grab = name => { const a = src.indexOf(`const ${name}=[`); const b = src.indexOf("\n];", a); return eval(src.slice(a + name.length + 7, b + 2)); };
const P = grab("P"), VENDORS = grab("VENDORS"), CATS = grab("CATS");
const vn = Object.fromEntries(VENDORS.map(v => [v.id, v.n]));
const cn = Object.fromEntries(CATS.map(c => [c.id, c.n]));
const items = P.map(p => ({
  id: p.id, name: p.n,
  kind: p.st ? "mechanism-class" : "compound",
  pipelineStage: p.st || null,
  status: p.s, unverified: !!p.fl, vendorDesigned: !!p.dg,
  vendors: p.v.split(" ").map(v => vn[v]),
  families: p.c.split(" ").map(c => cn[c]),
  mapNote: p.m,
}));
fs.writeFileSync(new URL("../items.json", import.meta.url), JSON.stringify(items, null, 1));
console.log(items.length, "items;", items.filter(i => i.kind === "compound").length, "compounds;", items.filter(i => i.unverified).length, "unverified");
