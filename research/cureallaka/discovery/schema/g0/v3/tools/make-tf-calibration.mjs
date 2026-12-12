// G0 v3 copy (discovery/schema/HANDOFF-2026-10-04.md T1 s3, P3 reuse) of cureallaka@39073ee
// discovery/mechmap/tools/panel/make-tf-calibration.mjs (last changed a7bba33). Adapted: imports from the
// V3 lib, OUT = V3/calibration-tf-v1.jsonl, and main() exits 1 (T1 BLOCKED) unless the written file's
// LF-normalised sha256 equals P3's. The selection algorithm below is unchanged.
//
// make-tf-calibration.mjs -- the G0 v3 calibration set (discovery/schema/HANDOFF-2026-10-04.md §6 P3), built by
// the Mechanism Map P0 brief (discovery/mechmap/HANDOFF-2026-10-04.md P5, T2 s1) because G0 v3's own
// tool does not exist yet (F9). Deterministic, no network, no model call; mulberry32 seed 20261005.
//
//   POS (24)  staged edges containing a lead the 2026-10-04 review judged OK          -> expected FAITHFUL
//   NEG (24)  corrupted copies of distinct FINDING / SUPPORTS staged edges that are neither POS nor
//             PROBLEM edges, drawn from one seeded shuffle, 6 per type in the order DIR, ENT, REL, POL
//   KNOWN (7) staged edges containing a PROBLEM-reviewed lead (reported only; never gate, never run here)
// Item id = "X-" + first 10 hex of sha256("v3:" + edge_id) (POS, KNOWN) or sha256("v3:" + edge_id + ":" + type) (NEG).
// Output (no text): MM/runs/P0/seatcal/calibration-tf-v1.jsonl.  --check: exit 1 if the file differs.
import fs from "node:fs";
import path from "node:path";
import { ROOT, V3, readJSONL, shuffle, sha256 } from "./lib.mjs";
import { CALIBRATION_SHA256 } from "./v2lib.mjs";

export const SEED = 20261005;
export const TYPES = ["DIR", "ENT", "REL", "POL"];
export const PER_TYPE = 6;
const STAGED = path.join(ROOT, "discovery", "schema", "g0", "v2", "staged");
const SAMPLE = path.join(ROOT, "discovery", "schema", "g0", "review", "sample-v1.jsonl");
export const ABSTRACTS = path.join(ROOT, "discovery", "schema", "work", "g0", "v2", "panel", "items-first.jsonl");
export const OUT = path.join(V3, "calibration-tf-v1.jsonl");

export const itemId = (key) => "X-" + sha256("v3:" + key).slice(0, 10);

export function loadInputs() {
  const edges = readJSONL(path.join(STAGED, "edges.jsonl"));
  const nodes = readJSONL(path.join(STAGED, "nodes.jsonl"));
  const sample = readJSONL(SAMPLE);
  const text = new Map();
  for (const r of readJSONL(ABSTRACTS)) if (!text.has(String(r.pmid))) text.set(String(r.pmid), { title: r.title ?? "", abstract: r.abstract ?? "" });
  return { edges, nodes, sample, text };
}

export function buildCalibration({ edges, nodes, sample, text }) {
  const ok = new Set(sample.filter((s) => s.verdict === "OK").map((s) => s.lead_id));
  const problem = new Map(sample.filter((s) => s.verdict === "PROBLEM").map((s) => [s.lead_id, s.codes ?? []]));
  const pos = edges.filter((e) => (e.lead_ids ?? []).some((l) => ok.has(l)));
  const known = edges.filter((e) => (e.lead_ids ?? []).some((l) => problem.has(l)));
  const posIds = new Set(pos.map((e) => e.edge_id)), knownIds = new Set(known.map((e) => e.edge_id));
  const nodeById = new Map(nodes.map((n) => [n.id, n]));
  const nodesShuffled = shuffle(nodes.slice().sort((a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0)), SEED);
  const pool = shuffle(edges.filter((e) => e.claim_type === "FINDING" && e.polarity === "SUPPORTS" && !posIds.has(e.edge_id) && !knownIds.has(e.edge_id))
    .sort((a, b) => (a.edge_id < b.edge_id ? -1 : 1)), SEED);

  const entReplacement = (e) => {
    const field = e.to_id === "phenotype/akathisia" ? "from_id" : "to_id";
    const old = nodeById.get(e[field]);
    if (!old) return null;
    const other = field === "to_id" ? e.from_id : e.to_id;
    const t = text.get(String(e.pmid));
    if (!t) return null;
    const hay = `${t.title} ${t.abstract}`.toLowerCase();
    const cand = nodesShuffled.find((n) => n.kind === old.kind && n.id !== old.id && n.id !== other
      && !(n.names_seen ?? []).some((nm) => nm && hay.includes(String(nm).toLowerCase())));
    return cand ? { field, from: old.id, to: cand.id } : null;
  };
  const corrupt = {
    DIR: (e) => (e.relation !== "CO_OCCURS_WITH" ? { from_id: [e.from_id, e.to_id], to_id: [e.to_id, e.from_id] } : null),
    ENT: (e) => { const r = entReplacement(e); return r ? { [r.field]: [r.from, r.to] } : null; },
    REL: (e) => (["CO_OCCURS_WITH", "PREDISPOSES_TO", "CONTRIBUTES_TO"].includes(e.relation) ? { relation: [e.relation, "CAUSES"] } : null),
    POL: (e) => ({ polarity: [e.polarity, "CONTRADICTS"] }),
  };
  const used = new Set(), neg = [], shortfall = {};
  for (const type of TYPES) {
    let n = 0;
    for (const e of pool) {
      if (n >= PER_TYPE) break;
      if (used.has(e.edge_id)) continue;
      const c = corrupt[type](e);
      if (!c) continue;
      used.add(e.edge_id); n++;
      neg.push({ item_id: itemId(`${e.edge_id}:${type}`), set: "NEG", type, edge_id: e.edge_id, pmid: String(e.pmid), corrupted: c,
        load_bearing: !!e.load_bearing, expected: "NOT_FAITHFUL" });
    }
    if (n < PER_TYPE) shortfall[type] = n;
  }
  const rows = [
    ...pos.map((e) => ({ item_id: itemId(e.edge_id), set: "POS", type: null, edge_id: e.edge_id, pmid: String(e.pmid), corrupted: null,
      load_bearing: !!e.load_bearing, expected: "FAITHFUL", also_known: knownIds.has(e.edge_id) })),
    ...neg,
    ...known.map((e) => ({ item_id: itemId(e.edge_id), set: "KNOWN", type: null, edge_id: e.edge_id, pmid: String(e.pmid), corrupted: null,
      load_bearing: !!e.load_bearing, expected: null,
      review_codes: [...new Set((e.lead_ids ?? []).flatMap((l) => problem.get(l) ?? []))].sort() })),
  ];
  const setOrder = { POS: 0, NEG: 1, KNOWN: 2 };
  rows.sort((a, b) => setOrder[a.set] - setOrder[b.set] || (a.item_id < b.item_id ? -1 : 1));
  return { rows, counts: { POS: pos.length, NEG: neg.length, KNOWN: known.length, pool: pool.length, pos_and_known: pos.filter((e) => knownIds.has(e.edge_id)).length }, shortfall };
}

export const serialise = (rows) => rows.map((r) => JSON.stringify(r)).join("\n") + "\n";

async function main() {
  const { rows, counts, shortfall } = buildCalibration(loadInputs());
  const out = serialise(rows);
  const byType = Object.fromEntries(TYPES.map((t) => [t, rows.filter((r) => r.type === t).length]));
  if (process.argv.includes("--check")) {
    const ok = fs.existsSync(OUT) && fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") === out;
    console.log(ok ? "check OK" : "check FAILED: calibration-tf-v1.jsonl differs from a fresh build");
    process.exit(ok ? 0 : 1);
  }
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, out);
  const match = sha256(out) === CALIBRATION_SHA256;
  console.log(JSON.stringify({ wrote: path.relative(ROOT, OUT).replace(/\\/g, "/"), counts, neg_by_type: byType, shortfall, sha256: sha256(out), p3_sha256_match: match }));
  if (!match) { console.log("BLOCKED: sha256 differs from P3's (T1 is BLOCKED)"); process.exit(1); }
}
if (process.argv[1] && path.resolve(process.argv[1]).toLowerCase().endsWith("make-tf-calibration.mjs")) await main();
