// Where the citations of a record live, and the key each site gets in a citation audit. Shared by
// check-cites.mjs (writes audits) and the data builders (attach them back), so both sides agree.
// An edge's citations are keyed by its edge id; every other site by its JSON path, with array members
// named by their id/state/condition/marker when present, e.g. "ak~states.withdrawal.findings[0]".
const memberName = (x, k) => x && typeof x === "object" ? (x.id ?? x.state ?? x.condition ?? x.marker ?? k) : k;

export function citationSites(record, prefix = "") {
  const out = [];
  const walk = (v, p, edge) => {
    if (Array.isArray(v)) { v.forEach((x, k) => walk(x, `${p}[${memberName(x, k)}]`, edge)); return; }
    if (!v || typeof v !== "object") return;
    if (/(^|\.)edges\[[^\]]+\]$/.test(p) && v.source && v.target) edge = v;
    for (const [k, x] of Object.entries(v)) {
      if (k === "citations" && Array.isArray(x)) {
        const key = edge && (p.endsWith(`[${edge.id}]`) || /\.evidence$/.test(p)) ? edge.id : prefix + p.replace(/^\./, "");
        out.push({ key, obj: v, citations: x, edge: edge || null });
      } else if (!k.startsWith("_") && k !== "cite_audit") walk(x, `${p}.${k}`, edge);
    }
  };
  walk(record, "", null);
  return out;
}
