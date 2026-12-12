// Condition roll-up + treater-vs-pathway-treater classification across the merged compound graphs
// (graphs2/) — ZERO OpenEvidence asks. Companion to tools/eps-rollup.mjs: implements IDEAS.md §3
// ("condition dimension") + §4A ("condition-treater vs pathway-treater sorting") as a deterministic
// build-data aggregation. Label- and condition-text only; a HINT layer, not a verdict.
// Produces BOTH:
//   data/condition-rollup.js    window.PATHWAYS_ROLLUP=...;  (same style as data/terms.js)
//   data/condition-rollup.json  the same object, pretty-printed (input for a later dashboard builder)
// Self-checks run on every invocation; the process exits non-zero if any fails:
//   1. graphs2 file count === 241
//   2. EPS parity vs data/eps-rollup.json bucket_counts[].compounds, mirroring eps-rollup's rule
//   3. Structural: entry ⇄ kinds/when/roles consistency + grade sanity
//   4. Determinism: two builds byte-identical modulo `generated`
// Payload-size policy (to meet the <=450 KB target for the .js): kinds[<kind>] = {g, n} where g is
// the best (lowest-rank) evidence grade of edges touching the matched nodes, or null; at most ONE
// example label per (concept,compound) entry is emitted (highest-priority kind present:
// indication > adverse_effect > clinical_effect > phenotype; matching still accumulates up to 3 per
// kind); `when` is omitted when its count is 0; `kinds`/`labels` are omitted when empty (when-only
// entries carry roles:["W"] + when only). All policies are documented in payload.method.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { CONCEPTS, THEMES } from "./condition-concepts.mjs";

const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."); // pathways/
const writeAtomic = (f, s) => { fs.writeFileSync(f + ".tmp", s); fs.renameSync(f + ".tmp", f); };
const readJson = (f) => JSON.parse(fs.readFileSync(f, "utf8"));

// EXACTLY pathways.html's GRANK (evidence-grade rank; lower = stronger).
const GRANK = { E1: 1, E2: 2, E3: 3, E4: 4, E5: 5, E6: 6, E0: 7, O1: 2, O2: 2, O3: 2, O4: 2, O5: 2 };
const LABEL_KINDS = ["indication", "adverse_effect", "clinical_effect", "phenotype"]; // scanned node kinds
const EPS_IDS = ["akathisia", "tardive", "dyskinesia", "dystonia", "parkinsonism", "bradykinesia",
  "rigidity", "tremor", "rabbit_syndrome", "extrapyramidal", "catalepsy"]; // verbatim-parity buckets
const ROLE_ORDER = ["T", "Tp", "Tv", "A", "P", "W"];
const ROLE_WEIGHT = { T: 6, Tp: 5, Tv: 4, A: 3, P: 2, W: 1 };
const LABELS_ACC_PER_KIND = 3;  // cap matched raw labels accumulated per kind (spec cap)
const LABELS_EMIT_PER_ENTRY = 1; // emitted per entry (size target; highest-priority kind first)
const WHEN_EX_MAX = 3;          // cap example applies_when strings per when-hit
const WHEN_EX_TRUNC = 120;      // truncate each example to ~120 chars
const EXPECTED_GRAPHS = 241;    // astr2959 has no graph — items without a graph are absent from the rollup

const items = readJson(path.join(PW, "items.json"));
const byId = new Map(items.map((it) => [it.id, it]));
const byName = (a, b) => String(a.name).localeCompare(String(b.name), undefined, { sensitivity: "base" });

// Payload concept order: THEMES order, then label (the module's own CONCEPTS order keeps the 11 EPS
// buckets grouped first for verbatim parity with eps-rollup; the payload re-sorts for presentation).
const themeIdx = Object.fromEntries(THEMES.map((t, i) => [t, i]));
const CONCEPTS_ORDERED = [...CONCEPTS].sort((a, b) =>
  (themeIdx[a.theme] - themeIdx[b.theme]) || a.label.localeCompare(b.label, undefined, { sensitivity: "base" }));

// Roles derived mechanically from the stored kinds/when of one (concept, compound) entry.
// T/Tp/Tv come from the best indication/clinical_effect grade rank (human <= 2 / preclinical 3–6 / E0 = 7);
// A from any adverse_effect hit; P only when phenotype is the sole remaining kind side;
// W only when the compound has no kind-filtered label hit at all (when-only).
function deriveRoles(kinds, whenN) {
  const treatRanks = ["indication", "clinical_effect"]
    .map((k) => kinds[k]).filter(Boolean)
    .map((k) => (k.g != null ? GRANK[k.g] : null)).filter((r) => r != null);
  const treatBest = treatRanks.length ? Math.min(...treatRanks) : null;
  const roles = [];
  if (treatBest != null && treatBest <= 2) roles.push("T");
  else if (treatBest != null && treatBest <= 6) roles.push("Tp");
  else if (treatBest === 7) roles.push("Tv");
  if (kinds.adverse_effect) roles.push("A");
  if (!roles.length && kinds.phenotype) roles.push("P");
  if (!Object.keys(kinds).length && whenN > 0) roles.push("W");
  return roles.sort((a, b) => ROLE_ORDER.indexOf(a) - ROLE_ORDER.indexOf(b));
}

function buildPayload(generated, graphs, scan) {
  // Per-(concept, compound) accumulation from the scan results.
  const acc = new Map(); // conceptId -> Map(graphId -> entry)
  for (const c of CONCEPTS) acc.set(c.id, new Map());
  for (const [id, s] of scan.entries()) {
    for (const [ci, h] of s.hits.entries()) {
      const kinds = {};
      const labels = {};
      for (const k of LABEL_KINDS) {
        const kh = h.kinds.get(k);
        if (!kh) continue;
        kinds[k] = { g: kh.bestGrade, n: kh.n };
        labels[k] = kh.labels.slice(0, LABELS_ACC_PER_KIND);
      }
      acc.get(CONCEPTS[ci].id).set(id, { id, kinds, labels, whenN: h.whenN, whenEx: h.whenEx });
    }
  }

  const byConcept = {};
  const perCompound = {};
  for (const c of CONCEPTS_ORDERED) {
    const list = [...acc.get(c.id).values()].map((e) => {
      // emission-shape projection: {id, roles, kinds?, labels?, when?}
      const kinds = Object.keys(e.kinds).length ? e.kinds : undefined;
      // at most LABELS_EMIT_PER_ENTRY labels, from the highest-priority kind that has any
      let labels;
      for (const k of LABEL_KINDS) {
        if (e.labels[k]?.length) { labels = { [k]: e.labels[k].slice(0, LABELS_EMIT_PER_ENTRY) }; break; }
      }
      const when = e.whenN > 0 ? { n: e.whenN, ex: e.whenEx.slice(0, WHEN_EX_MAX) } : undefined;
      const roles = deriveRoles(e.kinds, e.whenN);
      const out = { id: e.id, roles };
      if (kinds) out.kinds = kinds;
      if (labels) out.labels = labels;
      if (when) out.when = when;
      return out;
    }).sort((a, b) => {
      const wa = Math.max(...a.roles.map((r) => ROLE_WEIGHT[r]), 0);
      const wb = Math.max(...b.roles.map((r) => ROLE_WEIGHT[r]), 0);
      return (wb - wa) || byName(byId.get(a.id) || {}, byId.get(b.id) || {});
    });
    const counts = { n: list.length };
    for (const r of ROLE_ORDER) counts[r] = list.filter((e) => e.roles.includes(r)).length;
    byConcept[c.id] = { counts, compounds: list };
    for (const e of list) (perCompound[e.id] ??= { concepts: [] }).concepts.push(c.id);
  }

  return {
    generated,
    banner: "HYPOTHESIS-ADJACENT ROLL-UP — deterministic condition-concept label/condition-text aggregation over graphs2/; hints, not verdicts; zero OpenEvidence asks. Mechanism research only, not evidence, not dosing or medical guidance.",
    source: "pathways/graphs2/*.json (" + graphs.size + " merged graphs; node label text + edge condition.applies_when only — notes not searched). Nodes scanned: kinds " + LABEL_KINDS.join("/") + " (main + overflow.nodes).",
    method: {
      grank: GRANK,
      role_rules: {
        T: "treats (human evidence): indication or clinical_effect hit whose best edge grade ranks <= 2 (E1, E2, O1-O5)",
        Tp: "treats (preclinical/animal only): indication or clinical_effect hit with best grade E3-E6 and no human-graded hit on that concept",
        Tv: "vendor-claim only: the only indication/clinical_effect hits carry E0",
        A: "adverse-side signal: >=1 adverse_effect hit (best grade in kinds.adverse_effect.g)",
        P: "pathway/phenotype only: phenotype hits with no treat-side and no adverse hit (kinds still list every hit kind)",
        W: "when-only: only edge condition.applies_when mentions; no kind-filtered label hit for the concept in this compound",
        note: "Roles are independent flags except P (assigned only when nothing else applies) and W (only when no label hit at all); a compound can hold e.g. T + A. Direction/polarity is NOT in the matcher — anxiolytic and anxiogenic both hit the anxiety concept; polarity rides on node kind + edge sign/grade.",
      },
      label_kinds: [...LABEL_KINDS],
      kinds_rule: "kinds[<kind>] = { g, n }: g = best (lowest-GRANK-rank) evidence.grade among ALL graph edges (main + overflow.edges) whose source or target is a matched node of that kind, or null ('not stated') when none of those nodes is touched by a graded edge; n = number of matched nodes of that kind (main + overflow).",
      labels_rule: "Up to " + LABELS_EMIT_PER_ENTRY + " matched raw node label emitted per (concept,compound) entry, from the highest-priority kind present (" + LABEL_KINDS.join(" > ") + "); matching accumulates up to " + LABELS_ACC_PER_KIND + " per kind but emission is capped to meet the <=450 KB payload target. kinds/labels omitted when empty; when omitted when its count is 0.",
      when_rule: "Edges whose condition.applies_when matches a concept regex are recorded as 'when' hits ONLY when the compound has NO label hit for that concept among kinds " + LABEL_KINDS.join("/") + " (main + overflow nodes) — mirrors eps-rollup's condition-only exposure. count = matching edges; up to " + WHEN_EX_MAX + " unique applies_when examples truncated to " + WHEN_EX_TRUNC + " chars.",
      eps_parity_rule: "Self-check mirrors tools/eps-rollup.mjs bucket_counts[].compounds exactly: a graph counts for an EPS bucket when ANY node (any kind, main + overflow.nodes, label present) matches the bucket regex; edge-condition mentions are NOT part of that count (eps-rollup reports them separately as condition_hits / condition_string_only). The rollup payload itself is kind-filtered and when-inclusive, so its per-bucket totals can legitimately differ; deltas are printed in the build summary.",
    },
    concepts: CONCEPTS_ORDERED.map((c) => ({ id: c.id, label: c.label, theme: c.theme })),
    byConcept,
    perCompound,
  };
}

// ---- single pass over graphs2: kind-filtered rollup scan + eps-rollup mirror scan ----
function scanGraphs() {
  const graphsDir = path.join(PW, "graphs2");
  const files = fs.readdirSync(graphsDir).filter((f) => f.endsWith(".json")).sort();
  const graphs = new Map();
  const scan = new Map();
  const epsMirror = Object.fromEntries(EPS_IDS.map((b) => [b, new Set()])); // eps-rollup rule: any-kind label hits
  const unknownGrades = new Map(); // grade -> count (grades outside GRANK would silently null out)
  const treatUngraded = new Set(); // (compound:concept) whose indication/clinical hits all lack graded edges
  const silentGraphs = [];

  for (const f of files) {
    const id = f.replace(/\.json$/, "");
    const g = readJson(path.join(graphsDir, f));
    graphs.set(id, g);
    const nodes = [...(g.nodes || []), ...(g.overflow?.nodes || [])];
    const edges = [...(g.edges || []), ...(g.overflow?.edges || [])];

    // node id -> best (lowest-rank) evidence.grade of edges touching it; none when no graded edge
    const best = new Map();
    for (const e of edges) {
      const gr = e.evidence?.grade ?? null;
      if (gr != null && !(gr in GRANK)) unknownGrades.set(gr, (unknownGrades.get(gr) || 0) + 1);
      if (gr == null || !(gr in GRANK)) continue;
      const rank = GRANK[gr];
      for (const nid of [e.source, e.target]) {
        if (!nid) continue;
        const cur = best.get(nid);
        if (!cur || rank < cur.rank) best.set(nid, { rank, grade: gr });
      }
    }

    // eps-rollup mirror: label hits over ALL node kinds (parity check only)
    for (const b of EPS_IDS) {
      const re = CONCEPTS.find((c) => c.id === b).re;
      for (const n of nodes) if (n.label && re.test(n.label)) { epsMirror[b].add(id); break; }
    }

    // kind-filtered concept hits + when-only condition hits
    const hits = new Map(); // conceptIdx -> accumulator
    const hitAny = CONCEPTS.map(() => false);
    for (const n of nodes) {
      if (!n.label || !LABEL_KINDS.includes(n.kind)) continue;
      const nb = best.get(n.id) || null;
      for (const [ci, c] of CONCEPTS.entries()) {
        if (!c.re.test(n.label)) continue;
        hitAny[ci] = true;
        const h = hits.get(ci) ?? { kinds: new Map(), whenN: 0, whenEx: [] };
        hits.set(ci, h);
        const kh = h.kinds.get(n.kind) ?? { n: 0, bestRank: null, bestGrade: null, labels: [] };
        h.kinds.set(n.kind, kh);
        kh.n += 1;
        if (nb && (kh.bestRank == null || nb.rank < kh.bestRank)) { kh.bestRank = nb.rank; kh.bestGrade = nb.grade; }
        if (kh.labels.length < LABELS_ACC_PER_KIND) kh.labels.push(n.label);
      }
    }
    for (const e of edges) {
      const cond = e.condition?.applies_when;
      if (!cond || typeof cond !== "string") continue;
      for (const [ci, c] of CONCEPTS.entries()) {
        if (hitAny[ci] || !c.re.test(cond)) continue; // when-only: no kind-filtered label hit
        const h = hits.get(ci) ?? { kinds: new Map(), whenN: 0, whenEx: [] };
        hits.set(ci, h);
        h.whenN += 1;
        const ex = cond.length > WHEN_EX_TRUNC ? cond.slice(0, WHEN_EX_TRUNC) : cond;
        if (!h.whenEx.includes(ex) && h.whenEx.length < WHEN_EX_MAX) h.whenEx.push(ex);
      }
    }
    // treat-side-ungraded bookkeeping (indication/clinical hits with no graded edge -> no T/Tp/Tv)
    for (const [ci, h] of hits.entries()) {
      const treat = ["indication", "clinical_effect"].map((k) => h.kinds.get(k)).filter(Boolean);
      if (treat.length && treat.every((k) => k.bestRank == null)) treatUngraded.add(id + ":" + CONCEPTS[ci].id);
    }
    if (!hits.size) silentGraphs.push(id);
    scan.set(id, { hits });
  }
  return { graphs, scan, epsMirror, unknownGrades, treatUngraded, silentGraphs, fileCount: files.length };
}

// ---- self-checks ----
const failures = [];
const check = (ok, msg) => { if (!ok) failures.push(msg); return ok; };

const { graphs, scan, epsMirror, unknownGrades, treatUngraded, silentGraphs, fileCount } = scanGraphs();

// 1. corpus size
check(fileCount === EXPECTED_GRAPHS, `check1 graphs2 file count ${fileCount} !== ${EXPECTED_GRAPHS}`);

// 2. EPS parity — mirror of eps-rollup's bucket_counts[].compounds rule (any-kind label hits;
//    condition mentions excluded — they are eps-rollup's separate condition_hits).
const epsJson = readJson(path.join(PW, "data", "eps-rollup.json"));
const epsCounts = Object.fromEntries(epsJson.bucket_counts.map((b) => [b.bucket, b.compounds]));
const parityRows = [];
for (const b of EPS_IDS) {
  const mine = epsMirror[b].size;
  const theirs = epsCounts[b];
  parityRows.push({ bucket: b, epsRollup: theirs, mirrorScan: mine, ok: mine === theirs });
  check(mine === theirs, `check2 EPS parity ${b}: mirror scan ${mine} !== eps-rollup bucket_counts.compounds ${theirs}`);
}

// 3. structural: entry ⇄ kinds/when/roles consistency + grade sanity
let entryCount = 0, whenOnlyCount = 0;
for (const [ci, c] of CONCEPTS.entries()) {
  for (const [id, s] of scan.entries()) {
    const h = s.hits.get(ci);
    if (!h) continue;
    entryCount++;
    const kinds = {};
    for (const k of LABEL_KINDS) {
      const kh = h.kinds.get(k);
      if (kh) kinds[k] = { g: kh.bestGrade, n: kh.n };
    }
    const whenN = h.whenN;
    const roles = deriveRoles(kinds, whenN);
    check(Object.keys(kinds).length > 0 || whenN > 0, `check3 ${c.id}/${id}: entry with no kind hit and no when hit`);
    const treatHas = (lo, hi) => ["indication", "clinical_effect"].some((k) => kinds[k]?.g != null && GRANK[kinds[k].g] >= lo && GRANK[kinds[k].g] <= hi);
    if (roles.includes("T")) check(treatHas(1, 2), `check3 ${c.id}/${id}: T without indication/clinical_effect grade rank<=2`);
    if (roles.includes("Tp")) check(!roles.includes("T") && treatHas(3, 6), `check3 ${c.id}/${id}: Tp inconsistent`);
    if (roles.includes("Tv")) check(!roles.includes("T") && !roles.includes("Tp") && treatHas(7, 7), `check3 ${c.id}/${id}: Tv inconsistent`);
    if (roles.includes("A")) check(Boolean(kinds.adverse_effect), `check3 ${c.id}/${id}: A without adverse_effect kind`);
    if (roles.includes("P")) check(!roles.some((r) => ["T", "Tp", "Tv", "A"].includes(r)) && Boolean(kinds.phenotype), `check3 ${c.id}/${id}: P inconsistent`);
    if (roles.includes("W")) check(Object.keys(kinds).length === 0 && whenN > 0, `check3 ${c.id}/${id}: W without when-only condition`);
    if (roles.length === 0) check(Object.keys(kinds).length > 0, `check3 ${c.id}/${id}: empty roles without kinds`);
    for (const k of Object.keys(kinds)) {
      check(kinds[k].g == null || kinds[k].g in GRANK, `check3 ${c.id}/${id}: kind ${k} grade ${kinds[k].g} outside GRANK`);
      check(Number.isInteger(kinds[k].n) && kinds[k].n > 0, `check3 ${c.id}/${id}: kind ${k} count invalid`);
    }
    if (Object.keys(kinds).length === 0) whenOnlyCount++;
  }
}
check(unknownGrades.size === 0, `check3 grades outside GRANK encountered: ${[...unknownGrades.entries()].map(([g, n]) => g + "x" + n).join(", ")}`);

// 4. determinism: two builds byte-identical modulo `generated`
const s1 = JSON.stringify(buildPayload(new Date().toISOString(), graphs, scan));
const s2 = JSON.stringify(buildPayload(new Date().toISOString(), graphs, scan));
const norm = (s) => s.replace(/"generated":"[^"]*"/, '"generated":"<ts>"');
check(norm(s1) === norm(s2), "check4 determinism: builds differ beyond `generated`");

if (failures.length) {
  for (const f of failures) console.error("FAIL " + f);
  process.exit(1);
}

// ---- write payload (the two builds are identical modulo generated; rehydrate the second) ----
const payload = JSON.parse(s2); // same object both builds produced
const js = "window.PATHWAYS_ROLLUP=" + JSON.stringify(payload) + ";\n";
writeAtomic(path.join(PW, "data", "condition-rollup.js"), js);
writeAtomic(path.join(PW, "data", "condition-rollup.json"), JSON.stringify(payload, null, 1));

// ---- summary ----
const covered = new Set();
console.log("Condition roll-up — per concept (n compounds, roles):");
console.log("theme | id | n | T | Tp | Tv | A | P | W");
for (const c of CONCEPTS_ORDERED) {
  const { counts, compounds } = payload.byConcept[c.id];
  for (const e of compounds) covered.add(e.id);
  console.log(`${c.theme} | ${c.id} | ${counts.n} | ${counts.T} | ${counts.Tp} | ${counts.Tv} | ${counts.A} | ${counts.P} | ${counts.W}`);
}
console.log(`Total distinct compounds covered: ${covered.size} of ${graphs.size} graphs${silentGraphs.length ? " (concept-silent: " + silentGraphs.join(", ") + ")" : ""}`);
console.log(`Entries: ${entryCount} (concept,compound) pairs; when-only entries: ${whenOnlyCount}`);
console.log(`Treat-side-ungraded entries (indication/clinical hits carry no graded edge -> no T/Tp/Tv): ${treatUngraded.size}${treatUngraded.size ? " -> " + [...treatUngraded].join(", ") : ""}`);
console.log("EPS parity (mirrored rule: any-kind label hits; eps-rollup condition mentions excluded):");
console.log("bucket | eps-rollup compounds | mirror scan | rollup kind-filtered labels | +when-only");
for (const b of EPS_IDS) {
  const ci = CONCEPTS.findIndex((c) => c.id === b);
  const kindFiltered = [...scan.entries()].filter(([, s]) => s.hits.get(ci)?.kinds.size).map(([id]) => id);
  const withWhen = [...scan.entries()].filter(([, s]) => s.hits.has(ci)).map(([id]) => id);
  const d1 = [...epsMirror[b]].filter((x) => !kindFiltered.includes(x));
  const d2 = withWhen.filter((x) => !epsMirror[b].has(x));
  console.log(`${b} | ${epsCounts[b]} | ${epsMirror[b].size} | ${kindFiltered.length}${d1.length ? " (mirror-only: " + d1.join(",") + ")" : ""} | ${withWhen.length}${d2.length ? " (+when-only: " + d2.join(",") + ")" : ""}`);
}
const jsSize = fs.statSync(path.join(PW, "data", "condition-rollup.js")).size;
const jsonSize = fs.statSync(path.join(PW, "data", "condition-rollup.json")).size;
console.log(`Wrote data/condition-rollup.js (${jsSize} bytes) and data/condition-rollup.json (${jsonSize} bytes)`);
console.log(`Self-checks: ${failures.length === 0 ? "ALL PASS" : "FAILURES"} (graphs=${fileCount}, parity=${parityRows.filter((r) => r.ok).length}/${EPS_IDS.length}, structural=ok, determinism=ok)`);
