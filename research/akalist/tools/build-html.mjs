#!/usr/bin/env node
// Generates viewer/index.html from data/register-v2.1.json + data/scores.json.
// Static, dependency-free, no server needed. Ranking view (vector x protection)
// is client-side over embedded scores; the static no-JS fallback is pre-sorted
// under the default view (first vector, protection capped). Every displayed
// number comes from data/scores.json - nothing is recomputed or invented here.
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const reg = JSON.parse(readFileSync(join(root, "data", "register-v2.1.json"), "utf8"));
const scores = JSON.parse(readFileSync(join(root, "data", "scores.json"), "utf8"));
const params = JSON.parse(readFileSync(join(root, "data", "params.json"), "utf8"));

const esc = (s) => String(s ?? "")
  .replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

const entries = reg.entries;
const seated = entries.filter((e) => !e.excluded_from_scoring);
const folded = entries.filter((e) => e.excluded_from_scoring);

// culprit-register substrate: loaded ONCE here (the file is produced only by
// tools/ingest-vendor-v2.mjs - the builder never recomputes its contents).
// Both the worsening-mirror section (substrate cross-links) and the culprit
// section consume it. Missing file = placeholder section; corrupt file = the
// build fails loud (the viewer must never render a stale substrate).
let culprit = null;
let culpritLoadError = null;
try {
  culprit = JSON.parse(readFileSync(join(root, "data", "akawors", "culprit-register.json"), "utf8"));
  if (culprit.schema !== "akawors-culprit/v0") throw new Error(`unexpected schema ${String(culprit.schema)}`);
} catch (e) {
  if (e && e.code === "ENOENT") culprit = null;
  else culpritLoadError = e;
}
// declared mirror joins reversed: help-register entry id -> ingested substrate record id
const substrateByEntry = new Map(
  (culprit?.records ?? [])
    .filter((r) => r.source?.kind === "vendor-akathisia-v2-batch" && r.mirror_join)
    .map((r) => [r.mirror_join, r.id])
);

const vectors = Object.keys(scores.vectors);
const defaultVector = vectors[0];

// Human labels for the pre-registered vectors (keys stay the param keys).
const vectorLabel = {
  v0_tardive_heavy: "Tardive-weighted (v0)",
  flat: "Flat",
  acute_weighted: "Acute-weighted",
};
const vecLabel = (v) => vectorLabel[v] ?? v;

// ---- JSON embed helper -----------------------------------------------------
// Data values get JSON.stringify; template literals around them get esc()'d.
// Never mix the two on the same value.
const j = (v) => JSON.stringify(v).replaceAll("<", "\\u003c");

// ---- relationship helpers (declared links only; the engine never infers) ---
const discountFor = (type) => {
  if (type === "complementary-two-tool") return null; // expressed by NOT discounting
  const d = params.axis_discounts[type];
  return d === undefined ? null : d;
};
const linkGlyph = { "same-axis-same-direction": "\u21c4", "same-axis-opposite-direction": "\u21c4", "partial-overlap": "\u2229", "complementary-two-tool": "\u21c4" };
const linkShort = { "same-axis-same-direction": "same-dir", "same-axis-opposite-direction": "opposite", "partial-overlap": "overlap", "complementary-two-tool": "two-tool" };
const linkByType = (type) =>
  type === "partial-overlap" ? "lk-overlap" : type === "complementary-two-tool" ? "lk-two-tool" : type === "same-axis-opposite-direction" ? "lk-opposite" : "lk-same";
const makeLink = (id, label) => `<a class="xref" href="#e-${esc(id)}">${esc(label ?? id)}</a>`;

// Cross-reference maps (hand-maintained, unambiguous mentions only; anything
// ambiguous stays plain text - no invented links).
const XREFS = {
  instruments: {
    "dual-driver-photometry-rig": ["mu-agonism-sd1", "kor-antagonism", "a2a-antagonism"],
  },
  sequence: {
    1: ["vmat2-inhibition"],
    3: ["mu-agonism-sd1", "kor-antagonism"],
    4: ["5ht2c-neutral-antagonism"],
    5: ["kor-antagonism", "mu-agonism-sd1"],
  },
  triggers: [
    { ids: ["kor-antagonism"], re: /ventral-shell KOR readout/ },
    { ids: ["a2a-antagonism"], re: /A2A-antagonist dataset/ },
    { ids: ["iron-stratifier"], re: /ferritin-direction/ },
    { ids: ["m4-substitution"], re: /KarXT randomized/ },
    { ids: ["maintenance-microglial"], re: /minocycline augmentation/ },
  ],
};

// ---- stage-cell rendering -------------------------------------------------
const cellClass = (sign) =>
  sign === "+" ? "pos" : sign === "-" ? "neg" : sign === "0" ? "neu" : "cond";
const signGlyph = (sign) =>
  sign === "+" ? "+" : sign === "-" ? "\u2212" : sign === "0" ? "\u00b7" : sign === "+cond" ? "+\u2217" : sign === "-cond" ? "\u2212\u2217" : String(sign);
const srSign = (sign) =>
  sign === "+" ? "favorable"
  : sign === "-" ? "unfavorable"
  : sign === "0" ? "no sign assigned"
  : sign === "+cond" ? "conditionally favorable"
  : sign === "-cond" ? "conditionally unfavorable"
  : String(sign);
const cellTd = (e, c) => {
  const cell = e.stage_cells[c];
  const k = cellClass(cell.sign);
  return `<td class="cell c-${c.toLowerCase()} ${k}" title="${esc(cell.note)}">`
    + `<span class="glyph" aria-hidden="true">${signGlyph(cell.sign)}</span>`
    + `<span class="sr">${esc(srSign(cell.sign))}: ${esc(cell.note)}</span></td>`;
};

// ---- embedded score payload (JSON-safe) -----------------------------------
// NOTE: embedded via j() at the script site now; this legacy var is kept only
// to document that every displayed number comes from data/scores.json.
const payload = JSON.stringify(scores).replaceAll("<", "\\u003c");

// ---- default-view sort order (mirrors the engine: first vector, capped) ---
const defaultRows = scores.vectors[defaultVector].rows;
const defaultRank = new Map(defaultRows.map((r) => [r.id, r]));
const sortedSeated = [...seated].sort(
  (a, b) => (defaultRank.get(a.id)?.rank_protected ?? 99) - (defaultRank.get(b.id)?.rank_protected ?? 99)
);

// ---- rank-stability (from the engine's audit_sensitivity, verbatim) --------
const audit = scores.audit_sensitivity?.per_entry ?? {};
const stableFor = (id) => audit[id] ?? null;
const stabilityChip = (id) => {
  const a = stableFor(id);
  if (!a) return "";
  const span = a.vector_span;
  const cls = span <= 2 ? "st-stable" : span <= 6 ? "st-mid" : "st-wild";
  const label = span <= 2 ? "stable" : span <= 6 ? "vector-sensitive" : "vector-unstable";
  return `<span class="stability ${cls}" title="Rank span ${span} across the three pre-registered vectors (raw ranks ${esc(a.ranks_no_protection.join(", "))}; capped ${esc(a.ranks_protected.join(", "))}). ${esc(label)}: a wide span means the ranking is an artifact of the weighting choice - not a stable property of the entry."><span class="st-word">span ${esc(String(span))}</span></span>`;
};

// ---- worsening mirror (culprit-register seed; extracted, never rescored) ----
// (declared before matrixRows: notesRow's template literal calls worsenNotes
//  at build time, and worsenNotes reads stageLabel/evClass/dirGlyph.)
const stageLabel = { A: "acute drug-present", W: "withdrawal-emergent", C: "chronic-persistent", T: "tardive", any: "any state", "dyskinesia-adjacent": "dyskinesia-adjacent (NOT akathisia)" };
const evClass = (c) => {
  const k = String(c);
  if (k === "rct") return "kind-data";
  if (k === "faers-signal") return "kind-data";
  if (k === "corpus-observation") return "kind-unselected";
  if (k === "corpus-hypothesis") return "kind-methodology";
  if (k === "mechanism-inference") return "kind-methodology";
  return "kind-unselected";
};
const dirGlyph = (d) => d === "worsens" ? "\u2212\u2212" : d === "may-worsen" ? "\u2212?" : "~\u2212";
const dirWord = (d) => d === "worsens" ? "worsens" : d === "may-worsen" ? "may worsen" : "worsens in a stated state";
// state order for the culprit substrate's per-state columns (Sachdev axis)
const STATE_ORDER = ["acute", "tardive", "withdrawal", "chronic_persistent"];
function worsenNotes(e) {
  if (!e.worsening_mirror || e.worsening_mirror.status !== "seeded") return "";
  const claims = e.worsening_mirror.claims ?? [];
  if (!claims.length) return "";
  const items = claims.map((c) => {
    const flags = (c.confound_flags ?? []).map((f) => `<span class="cflag">${esc(f)}</span>`).join(" ");
    const stage = esc(stageLabel[c.target_stage] ?? c.target_stage);
    const state = c.state_condition ? ` <span class="small">[state: ${esc(c.state_condition)}]</span>` : "";
    return `<div class="wclaim"><span class="wdir">${dirGlyph(c.direction)}</span> <b>${stage}</b>${state} <span class="kind ${evClass(c.evidence_class)}">${esc(c.evidence_class)}</span>${flags ? " " + flags : ""}<br>${esc(c.statement)}<br><span class="small provref">${esc(c.provenance)}</span></div>`;
  }).join("");
  return dtdd("worsening mirror", `<span class="small">culprit-register seed &mdash; does not feed this score</span>${items}`);
}

// ---- matrix rows ------------------------------------------------------------
const dtdd = (label, valueHtml) =>
  `<div class="nrow"><dt>${esc(label)}</dt><dd>${valueHtml}</dd></div>`;

const entryRow = (e) => {
  const d = defaultRank.get(e.id);
  const score0 = d ? d.score : null;
  const a = stableFor(e.id);
  const lift = a ? a.max_protection_lift : 0;
  const condCells = ["A", "W", "C", "T"].filter((c) => e.stage_cells[c].sign.endsWith("cond"));
  const mirrorClaims = (e.worsening_mirror?.status === "seeded" ? (e.worsening_mirror.claims ?? []) : []);
  const hasWorsens = mirrorClaims.some((c) => c.direction === "worsens");
  const hasMay = mirrorClaims.some((c) => c.direction === "may-worsen");
  const hasState = mirrorClaims.some((c) => c.direction === "state-contingent-worsens");
  const linkChips = (e.correlated_with ?? []).map((l) => {
    const foldedIds = new Set(folded.map((f) => f.id));
    const isFolded = foldedIds.has(l.id);
    const disc = discountFor(l.type);
    const active = !isFolded && disc !== null && disc < 1;
    const discTxt = !active ? (isFolded ? "no discount while folded" : "no discount") : `\u2212${Math.round((1 - disc) * 100)}%`;
    return `<a class="lkchip ${linkByType(l.type)}" href="#e-${esc(l.id)}" title="${esc(l.note ?? "")} declared link \u00b7 axis discount: ${discTxt}">${linkGlyph[l.type] ?? "\u21c4"} ${esc(l.id)} \u00b7 ${linkShort[l.type] ?? esc(l.type)}${active ? ` <span class="lkdisc">${discTxt}</span>` : ""}</a>`;
  }).join(" ");
  const axisWhy = d && d.axisD < 1
    ? ` <span class="axwhy" title="axisD &lt; 1: declared same-axis/overlap links apply the pre-registered discount (schema/criteria.md &sect;1.3) - see the declared links column.">axisD &lt; 1: declared-link discount</span>`
    : "";
  const condWhy = condCells.length
    ? ` <span class="condwhy" title="conditional signs score at their sign value &times; ${esc(String(params.conditional_sign_penalty))} (pre-registered penalty, schema/criteria.md &sect;1.2); the flag must stay visible in any output.">cond \u00d7${esc(String(params.conditional_sign_penalty))}: ${esc(condCells.join(""))}</span>`
    : "";
  const orphan = e.protection?.model_orphan ? ` <span class="orphan" title="the entry's channel has no proxy instrument that could inherit protection">model-orphaned</span>` : "";
  return `<tr class="entry" id="e-${esc(e.id)}" data-id="${esc(e.id)}" data-pole="${esc(e.pole ?? "")}" data-cond="${condCells.length ? "1" : ""}" data-orphan="${e.protection?.model_orphan ? "1" : ""}" data-prot="${esc(e.protection?.status ?? "none")}" data-exists="${esc(e.data_ledger.exists ?? "")}" data-prov="${esc((e.data_ledger.provenance ?? []).join(","))}" data-proxy="${esc(e.proxy.distance ?? "")}" data-span="${a ? a.vector_span : ""}" data-worsens="${hasWorsens ? "1" : ""}" data-mayworsen="${hasMay ? "1" : ""}" data-stateworsen="${hasState ? "1" : ""}">
<th class="c-rank" scope="row"><span class="rk-badge" data-rk>${d ? String(d.rank_protected) : "\u2014"}</span>${stabilityChip(e.id)}
  <button type="button" class="rowtoggle" hidden aria-expanded="false" aria-controls="notes-${esc(e.id)}" aria-label="Toggle details for ${esc(e.name)}"><span aria-hidden="true">\u25be</span></button></th>
<td class="c-score" data-s="${score0 === null ? "" : score0.toFixed(3)}">${score0 === null ? "\u2014" : esc(score0.toFixed(3))}</td>
<td class="c-entry"><b>${esc(e.name)}</b><br><span class="probe">${esc(e.probe ?? "")}</span><br><span class="micro"><span class="mchip">${esc(e.pole ?? "")}</span><span class="mchip">${esc(e.axis.name)}</span>${orphan}</span></td>
<td class="c-mech"><span class="mechtxt">${esc(e.mechanism)}</span></td>
${["A", "W", "C", "T"].map((c) => cellTd(e, c)).join("")}
<td class="c-pole">${esc(e.pole ?? "")}</td>
<td class="c-axis">${esc(e.axis.name)} <span class="axsign">${esc(e.axis.within_axis_sign ?? "")}</span></td>
<td class="c-links">${linkChips || '<span class="mut">none declared</span>'}</td>
<td class="c-proxy"><b>${esc(e.proxy.distance)}</b><br><span class="small">${esc(e.proxy.borrowed_endophenotype ?? "")}</span></td>
<td class="c-ledger">${(e.data_ledger.provenance ?? []).map((p) => `<span class="chip">${esc(p)}</span>`).join("")}<br><span class="small">${esc(e.data_ledger.exists ?? "")} / ${esc(e.data_ledger.construct_match ?? "")}</span></td>
<td class="c-exp">${esc(e.experiment?.name ?? "")}${e.experiment?.floor ? `<br><span class="floor">floor: ${esc(e.experiment.floor)}</span>` : ""}${e.experiment?.gate ? `<br><span class="gate">gate: ${esc(e.experiment.gate)}</span>` : ""}</td>
<td class="c-liab">${esc(e.liability ?? "")}</td>
<td class="c-kill">${esc(e.kill_condition ?? "")}</td>
<td class="c-prot">${esc(e.protection?.status ?? "")}${e.protection?.model_orphan ? '<br><span class="orphan">model-orphaned</span>' : ""}</td>
</tr>`;
};

const notesRow = (e) => {
  const links = (e.correlated_with ?? [])
    .map((l) => `<a class="chip link" href="#e-${esc(l.id)}" title="${esc(l.note ?? "")}">${esc(l.id)} \u00b7 ${esc(l.type)}</a>`)
    .join(" ");
  const provChips = (e.data_ledger.provenance ?? []).map((p) => `<span class="chip">${esc(p)}</span>`).join(" ");
  const cellNotes = ["A", "W", "C", "T"].map((c) => {
    const cell = e.stage_cells[c];
    return dtdd(`cell ${c} \u00b7 ${srSign(cell.sign)}`, esc(cell.note));
  }).join("");
  const a = stableFor(e.id);
  const rankNote = a
    ? dtdd("ranks per vector", `<span class="rankpervec">v0: <b>${a.ranks_no_protection[0]}</b> \u00b7 flat: <b>${a.ranks_no_protection[1]}</b> \u00b7 acute: <b>${a.ranks_no_protection[2]}</b> <span class="mut">(raw; capped ${a.ranks_protected.join("/")})</span> \u00b7 span <b>${a.vector_span}</b>${a.max_protection_lift ? ` \u00b7 protection lifts \u2264 ${a.max_protection_lift} rank` : ""}</span>`)
    : "";
  return `<tr class="notes-row" id="notes-${esc(e.id)}" data-id="${esc(e.id)}"><td colspan="16">
<dl class="notes">
${dtdd("mechanism", esc(e.mechanism))}
${rankNote}
${cellNotes}
${dtdd("pole", esc(e.pole ?? ""))}
${dtdd("axis", `${esc(e.axis.name)} \u00b7 within-axis sign: <b>${esc(e.axis.within_axis_sign ?? "")}</b>${e.axis.resolution ? ` \u00b7 ${esc(e.axis.resolution)}` : ""}`)}
${links ? dtdd("declared links", links) : ""}
${dtdd("proxy", `<b>${esc(e.proxy.distance)}</b> \u2014 ${esc(e.proxy.borrowed_endophenotype ?? "")}`)}
${e.mode_rule ? dtdd("mode rule", esc(e.mode_rule)) : ""}
${dtdd("data ledger", `exists: <b>${esc(e.data_ledger.exists ?? "")}</b> \u00b7 construct match: <b>${esc(e.data_ledger.construct_match ?? "")}</b> \u00b7 provenance: ${provChips}${e.data_ledger.audit_note ? `<br><span class="small">${esc(e.data_ledger.audit_note)}</span>` : ""}`)}
${dtdd("experiment", `${esc(e.experiment?.name ?? "")}${e.experiment?.floor ? `<br><span class="floor">floor: ${esc(e.experiment.floor)}</span>` : ""}${e.experiment?.gate ? `<br><span class="gate">gate: ${esc(e.experiment.gate)}</span>` : ""}`)}
${dtdd("liability", esc(e.liability ?? ""))}
${worsenNotes(e)}
${dtdd("kill condition", `<span class="killline">${esc(e.kill_condition ?? "")}</span>`)}
${dtdd("protection", `${esc(e.protection?.status ?? "")} \u2014 ${esc(e.protection?.reason ?? "")}${e.protection?.model_orphan ? ' <span class="orphan">model-orphaned</span>' : ""}`)}
${(e.provenance_turns?.length ?? e.provenance_article_ids?.length) ? dtdd("provenance", `turns ${esc((e.provenance_turns ?? []).join(", "))}${e.provenance_article_ids?.length ? ` \u00b7 articles ${esc(e.provenance_article_ids.join(", "))}` : ""}`) : ""}
${(e.audit_notes?.length ?? 0) ? dtdd("audit notes", e.audit_notes.map((a) => esc(a)).join("<br>")) : ""}
${dtdd("score breakdown", `<span class="factors" data-factors>cov <b class="f-cov">\u2014</b> \u00b7 proxy <b class="f-px">\u2014</b> \u00b7 exists <b class="f-ex">\u2014</b> \u00b7 match <b class="f-mt">\u2014</b> \u00b7 provenance <b class="f-pv">\u2014</b> \u00b7 axisD <b class="f-ax">\u2014</b> \u2192 <b class="f-sc">\u2014</b></span>`)}
</dl>
</td></tr>`;
};

const matrixRows = sortedSeated.map((e) => entryRow(e) + "\n" + notesRow(e)).join("\n");

const worsened = entries.filter((e) => e.worsening_mirror?.status === "seeded" && (e.worsening_mirror.claims ?? []).length > 0);
const worsenCount = worsened.reduce((n, e) => n + e.worsening_mirror.claims.length, 0);
// Declared DISPLAY order for the mirror rows (register construction order, not
// a ranking - the mirror feeds no score and this order claims no precedence).
const WORSEN_ROW_ORDER = ["vmat2-inhibition", "kor-antagonism", "a2a-antagonism", "5ht2c-neutral-antagonism", "m4-substitution", "alpha2delta1-nmda", "iron-stratifier"];
const worsenOrdered = [...worsened].sort(
  (a, b) => WORSEN_ROW_ORDER.indexOf(a.id) - WORSEN_ROW_ORDER.indexOf(b.id)
);
const worsenRows = worsenOrdered
  .map((e) => {
    const claims = e.worsening_mirror.claims;
    const dirRank = (d) => (d === "worsens" ? 0 : d === "state-contingent-worsens" ? 1 : 2);
    const primary = [...claims]
      .filter((c) => ["A", "W", "C", "T"].includes(c.target_stage))
      .sort((a, b) => dirRank(a.direction) - dirRank(b.direction))[0];
    const stageOut = primary ? `<span class="wstage">${esc(stageLabel[primary.target_stage] ?? primary.target_stage)}</span>` : '<span class="mut">dyskinesia-adjacent only</span>';
    const worst = [...claims].sort((a, b) => dirRank(a.direction) - dirRank(b.direction))[0];
    const evOut = [...new Set(claims.map((c) => c.evidence_class))].map((k) => `<span class="kind ${evClass(k)}">${esc(k)}</span>`).join(" ");
    const flagOut = [...new Set(claims.flatMap((c) => c.confound_flags ?? []))].map((f) => `<span class="cflag" title="standing confound from the program's audit history">${esc(f)}</span>`).join(" ") || '<span class="mut">none stated</span>';
    const substrateId = substrateByEntry.get(e.id);
    const substrateLink = substrateId ? `<br><a class="xref" href="#culprit" title="ingested class-level substrate row (evidence-typed, verdict-free): ${esc(substrateId)}">substrate: ${esc(substrateId)}</a>` : "";
    const claimsHtml = claims.map((c) => {
      const flags = (c.confound_flags ?? []).map((f) => `<span class="cflag">${esc(f)}</span>`).join(" ");
      const stage = esc(stageLabel[c.target_stage] ?? c.target_stage);
      const state = c.state_condition ? `<br><span class="small">state condition: ${esc(c.state_condition)}</span>` : "";
      return `<div class="wclaim"><span class="wdir" title="${esc(dirWord(c.direction))}">${dirGlyph(c.direction)}</span> <b>${stage}</b>${state} <span class="kind ${evClass(c.evidence_class)}">${esc(c.evidence_class)}</span>${flags ? " " + flags : ""}<br>${esc(c.statement)}<br><span class="small provref">${esc(c.provenance)}</span></div>`;
    }).join("\n");
    return `<tr><th scope="row">${makeLink(e.id, e.name.split(" (")[0])}</th><td data-nclaims="${claims.length}" style="text-align:center">${claims.length}</td><td>${stageOut}</td><td><span class="wdir" title="${esc(dirWord(worst.direction))}">${dirGlyph(worst.direction)}</span> <span class="small">${esc(dirWord(worst.direction))}</span></td><td>${evOut}</td><td>${flagOut}</td><td class="small"><button type="button" class="wtoggle" data-claims="${esc(e.id)}" aria-expanded="false" aria-controls="wclaims-${esc(e.id)}">Show ${claims.length} claim${claims.length === 1 ? "" : "s"}</button><div class="wclaims" id="wclaims-${esc(e.id)}" data-for="${esc(e.id)}">${claimsHtml}</div>${substrateLink}</td></tr>`;
  })
  .join("\n");

// summary strip: computed counts by direction (grouping only - no rank, no score)
const mirrorCounts = { worsens: 0, "may-worsen": 0, "state-contingent-worsens": 0 };
for (const e of worsened) for (const c of e.worsening_mirror.claims) mirrorCounts[c.direction] = (mirrorCounts[c.direction] ?? 0) + 1;
const worsenSection = worsened.length ? `<h2 id="worsens">Worsening mirror <span class="small">(${worsenCount} claims across ${worsened.length} entries &mdash; the culprit-register seed)</span></h2>
<p class="legend">One row per entry &mdash; the mirror's stage-signed liability claims grouped, every claim's full text one toggle away. This section is <b>not</b> a ranking and feeds no help-register score: raw worsened-shares are unrankable in this corpus (exposure-lane ceiling, W&asymp;0.88&ndash;1.0 even for sugar; relief-majority is non-specific), and the class-level cause attribution is confounded (ondansetron matched metoclopramide's worsening profile &mdash; indication, not D2). A dedicated worsening register (akawors) built on within-person re-trigger contrasts is specified separately; this table is its class-level seed. <span class="wdir">&minus;&minus;</span> worsens &middot; <span class="wdir">&minus;?</span> may worsen &middot; <span class="wdir">~&minus;</span> worsens only in a stated state. Row order is the register's own construction order, declared &mdash; not a ranking.</p>
<p class="legend">Direction census (computed, not ranked): ${mirrorCounts.worsens} &times; <span class="wdir">&minus;&minus;</span> worsens &middot; ${mirrorCounts["may-worsen"]} &times; <span class="wdir">&minus;?</span> may worsen &middot; ${mirrorCounts["state-contingent-worsens"]} &times; <span class="wdir">~&minus;</span> state-contingent &middot; entries carry at most ${Math.max(...worsened.map((e) => e.worsening_mirror.claims.length))} claims each; the register's other ${seated.length + folded.length - worsened.length} entries carry none (the mirror is additive &mdash; no claim, no liability restated).</p>
<div class="scrollx"><table>
<caption class="sr">Worsening-mirror claims extracted from the help register, one grouped row per entry</caption>
<thead><tr><th scope="col" style="width:150px">Entry</th><th scope="col" style="width:52px" title="claims this entry carries">Claims</th><th scope="col" style="width:150px" title="the claim landing in a real state cell (A/W/C/T); entries whose claims are all dyskinesia-adjacent show that instead">Primary stage</th><th scope="col" style="width:130px" title="the strongest direction the entry carries (worsens &gt; state-contingent &gt; may worsen)">Worst direction</th><th scope="col" style="width:170px">Evidence classes</th><th scope="col" style="width:170px">Confound flags</th><th scope="col">All claims (full text)</th></tr></thead>
<tbody>${worsenRows}</tbody></table></div>` : "";

// ---- culprit-register substrate (ingested; evidence-typed; no verdicts) ----
// The register file is loaded once at the top of this script (culprit /
// culpritLoadError). It is produced ONLY by tools/ingest-vendor-v2.mjs
// (deterministic, gated, no-invention); the builder never recomputes its
// contents. Missing file = placeholder section; corrupt file = the build
// fails loud (the viewer must never render a stale substrate).
const esClass = (s) => s === "documented" ? "es-doc" : s === "insufficient" ? "es-insuf" : s === "studied_not_found" ? "es-snf" : s === "conflicting" ? "es-conf" : "es-ns";
const esWord = { documented: "doc", insufficient: "insuf", studied_not_found: "not fnd", conflicting: "conflict", not_studied: "not stud" };
let culpritSection = "";
try {
  if (culpritLoadError) throw culpritLoadError;
  if (!culprit) throw Object.assign(new Error("not ingested yet"), { code: "ENOENT" });
  const cRecs = culprit.records ?? [];
  const vendorRows = cRecs.filter((r) => r.source?.kind === "vendor-akathisia-v2-batch");
  const otherRows = cRecs.filter((r) => r.source?.kind !== "vendor-akathisia-v2-batch");
  const stCell = (st) => `<td class="${esClass(st.evidence_status)}" title="${esc(st.evidence_status)} &middot; n=${esc(String(st.n))} findings"><span class="es ${esClass(st.evidence_status)}">${esc(esWord[st.evidence_status] ?? st.evidence_status)}</span></td>`;
  const vendorTrs = vendorRows.map((r) => {
    const mirror = r.mirror_join ? `<a class="xref" href="#e-${esc(r.mirror_join)}" title="${esc(r.mirror_join_why ?? "")}">${esc(r.mirror_join)}</a>` : "";
    const flags = (r.confound_flags ?? []).map((f) => `<span class="cflag">${esc(f)}</span>`).join(" ");
    return `<tr class="culrow${r.mirror_join ? " mirrorjoin" : ""}"><th scope="row">${esc(r.id)}</th><td class="small">${esc(r.name)}${mirror ? `<br>${mirror}` : ""}</td>${STATE_ORDER.map((s) => stCell(r.states[s])).join("")}<td>${flags || '<span class="mut">&mdash;</span>'}</td><td class="small"><span class="provref">${esc(r.source.oe_article_id ?? "")}</span></td></tr>`;
  }).join("\n");
  const otherTrs = otherRows.map((r) => {
    const flags = (r.confound_flags ?? []).map((f) => `<span class="cflag">${esc(f)}</span>`).join(" ");
    const lanes = r.exposure_lane ? `<div class="small" style="margin-top:4px">W_base <b class="culW">${esc(String(r.exposure_lane.W_base))}</b> &middot; metoclopramide W <b class="culW">${esc(String(r.exposure_lane.D2_antiemetic?.metoclopramide_W ?? "?"))}</b> &middot; SSRI W <b class="culW">${esc(String(r.exposure_lane.ssri_class?.W ?? "?"))}</b> &middot; antipsychotic W <b class="culW">${esc(String(r.exposure_lane.antipsychotic_class?.W ?? "?"))}</b></div>` : "";
    return `<tr class="culrow"><th scope="row">${esc(r.id)}</th><td class="small">${esc(r.name)}${lanes}</td>${STATE_ORDER.map((s) => stCell(r.states[s])).join("")}<td>${flags || '<span class="mut">&mdash;</span>'}</td><td class="small"><span class="provref">${esc(r.source.ref ?? "")}</span></td></tr>`;
  }).join("\n");
  const srcRows = (culprit.sources ?? []).map((s) => `<tr><th scope="row">${esc(s.id)}</th><td class="small">${esc(s.path_or_pointer)}</td><td class="small">${esc(s.note ?? "")}</td></tr>`).join("\n");
  const g = culprit.gates ?? {};
  const hist = culprit.counts?.state_status_histogram ?? {};
  culpritSection = `<h2 id="culprit">Culprit-register substrate <span class="small">(${esc(String(culprit.counts?.vendor_records_ingested ?? vendorRows.length))} ingested class-level records &mdash; ${esc(String(culprit.counts?.appended_source_rows ?? otherRows.length))} appended source row(s); status: ${esc(String(culprit.status ?? ""))})</span></h2>
<p class="legend">Built by <b>ingestion, not generation</b> (tools/ingest-vendor-v2.mjs; deterministic; every state value byte-matches its source record). The upstream vendor akathisia-v2.1 batch carries <b>no role or direction enums</b> (the 2026-10-14 amendment removed them), so this substrate is <b>evidence-typed, not role-typed</b>: per state it records what is documented &mdash; <span class="es es-doc">doc</span> documented &middot; <span class="es es-insuf">insuf</span> insufficient &middot; <span class="es es-snf">not fnd</span> studied-not-found &middot; <span class="es es-conf">conflict</span> conflicting &middot; <span class="es es-ns">not stud</span> not studied &mdash; and it asserts <b>no verdict</b> that a compound causes or worsens akathisia. Signs live only in the worsening mirror above (the seed) and in the re-trigger spec's lexicon; this substrate never manufactures new ones. Status histogram across the ${esc(String(culprit.counts?.vendor_records_ingested ?? 0))} vendor rows &times; 4 states: documented ${esc(String(hist.documented ?? 0))} &middot; insufficient ${esc(String(hist.insufficient ?? 0))} &middot; studied-not-found ${esc(String(hist.studied_not_found ?? 0))} &middot; conflicting ${esc(String(hist.conflicting ?? 0))} &middot; not-studied ${esc(String(hist.not_studied ?? 0))}. Calibration gate: <b>${esc(String(g.calibration ?? "pending"))}</b> &mdash; no corpus-scale use until data/anchors.json passes. Sources:</p>
<div class="scrollx"><table>
<caption class="sr">Culprit-register ingestion sources and gates</caption>
<thead><tr><th scope="col" style="width:200px">Source</th><th scope="col" style="width:330px">Pointer</th><th scope="col">Note</th></tr></thead>
<tbody>${srcRows}</tbody></table></div>
<div class="scrollx" style="margin-top:10px"><table class="culprit">
<caption class="sr">Culprit-register substrate: per-compound evidence status across the four Sachdev states</caption>
<thead><tr><th scope="col" style="width:90px">Id</th><th scope="col" style="width:250px">Compound</th><th class="eshead" scope="col" title="Acute drug-present">Acute</th><th class="eshead" scope="col" title="Tardive">Tardive</th><th class="eshead" scope="col" title="Withdrawal-emergent">Wdrwl</th><th class="eshead" scope="col" title="Chronic-persistent">Chronic</th><th scope="col" style="width:170px">Confound flags</th><th scope="col" style="width:210px">Record provenance</th></tr></thead>
<tbody>${otherTrs}
${vendorTrs}</tbody></table></div>`;
} catch (e) {
  if (e.code !== "ENOENT") {
    // A present-but-broken culprit register is a fail-loud condition, not a
    // silent skip: the viewer must never render a stale or corrupt substrate.
    throw new Error(`[build-html] culprit-register.json failed to load: ${e.message}`);
  }
  culpritSection = `<h2 id="culprit">Culprit-register substrate</h2><p class="legend">Not yet ingested &mdash; data/akawors/culprit-register.json does not exist. The vendor akathisia-v2.1 119-record batch ingests via <span class="provref">node tools/ingest-vendor-v2.mjs</span>, behind the same calibration gate as everything else.</p>`;
}

// ---- folded records ---------------------------------------------------------
const foldedCards = folded
  .map((e) => `<article class="foldcard" id="e-${esc(e.id)}">
  <h3>${esc(e.name)} <span class="foldtag">FOLDED into <a href="#e-${esc(e.folded_into ?? "")}">${esc(e.folded_into ?? "?")}</a></span></h3>
  <p class="small"><b>Why folded:</b> ${esc(e.protection?.reason ?? "")} Not scored; kept for provenance.</p>
  <p class="probe">${esc(e.probe ?? "")}</p>
  <p>${esc(e.mechanism)}</p>
  <div class="fcells">${["A", "W", "C", "T"].map((c) => {
    const cell = e.stage_cells[c];
    return `<div class="fcell ${cellClass(cell.sign)}" title="${esc(cell.note)}"><span class="fl">${c}</span><span class="glyph" aria-hidden="true">${signGlyph(cell.sign)}</span><span class="sr">${esc(srSign(cell.sign))}: ${esc(cell.note)}</span></div>`;
  }).join("")}</div>
  <p class="small"><b>Kill / revival:</b> ${esc(e.kill_condition ?? "")}</p>
  <p class="small"><b>Liability:</b> ${esc(e.liability ?? "")}</p>
</article>`)
  .join("\n");

// ---- relationship strip (declared links, both directions) -------------------
const seenPairs = new Set();
const pairCards = [];
for (const e of seated) {
  for (const l of e.correlated_with ?? []) {
    const key = [e.id, l.id].sort().join("|");
    if (seenPairs.has(key)) continue;
    seenPairs.add(key);
    const other = seated.find((x) => x.id === l.id) ?? folded.find((x) => x.id === l.id);
    const back = (other?.correlated_with ?? []).find((x) => x.id === e.id);
    const reciprocal = back ? "" : ` <span class="onesided" title="the engine's lint flags one-sided declared links (tools/score.mjs reciprocity lint)">one-sided declaration</span>`;
    const otherFolded = folded.some((f) => f.id === l.id);
    const disc = discountFor(l.type);
    const active = !otherFolded && disc !== null && disc < 1;
    pairCards.push(`<div class="paircard" data-a="${esc(e.id)}" data-b="${esc(l.id)}">
  <span class="pk">${linkGlyph[l.type] ?? "\u21c4"} ${esc(linkShort[l.type] ?? l.type)}${active ? ` <span class="lkdisc">\u2212${Math.round((1 - disc) * 100)}%</span>` : ""}</span>
  ${makeLink(e.id, e.name.split(" (")[0])} <span class="mut">\u2194</span> ${makeLink(l.id, other ? other.name.split(" (")[0] : l.id)}${reciprocal}
  <span class="small">${esc(l.note ?? "")}${otherFolded ? " <b>partner folded - discount dormant.</b>" : ""}</span>
</div>`);
  }
}
const relationshipStrip = pairCards.length
  ? `<p class="legend">Declared links only (the engine never infers them). Overlap pairs carry the pre-registered ${esc(String(params.axis_discounts["partial-overlap"]))}\u00d7 discount; opposite-direction pairs are complementary and carry none. Click a pair to spotlight both rows.</p><div class="pairstrip">${pairCards.join("\n")}</div>`
  : "";


const gapRows = (reg.declared_gaps ?? [])
  .map((g) => `<tr><th scope="row"><b>${esc(g.id)}</b></th><td><span class="gapstatus">${esc(g.status)}</span></td><td class="small">${esc(g.specification)}</td></tr>`)
  .join("\n");

const instrRows = (reg.instruments ?? [])
  .map((i) => {
    const xrefs = (XREFS.instruments[i.id] ?? []).map((id) => makeLink(id, id)).join(" ");
    return `<tr><th scope="row"><b>${esc(i.id)}</b></th><td><span class="instrstatus">${esc(i.status)}</span></td><td class="small">${esc(i.note ?? "")}${xrefs ? `<br><span class="small">sets sign assignments feeding: ${xrefs}</span>` : ""}</td></tr>`;
  })
  .join("\n");

const seqRows = (reg.experiment_sequence ?? [])
  .map((s) => {
    const xrefs = (XREFS.sequence[s.slot] ?? []).map((id) => makeLink(id, id)).join(" ");
    return `<tr><td class="seqslot">${esc(String(s.slot))}</td><th scope="row"><b>${esc(s.name)}</b>${xrefs ? `<br><span class="small">gates: ${xrefs}</span>` : ""}</th><td class="small">${esc(s.gate ?? "")}</td></tr>`;
  })
  .join("\n");

const kindClass = (kind) => {
  const k = String(kind).toLowerCase();
  if (k.includes("invalid")) return "kind-invalid";
  if (k.includes("methodology") || k.includes("withdrawn")) return "kind-methodology";
  if (k.includes("unavailable") || k.includes("data artifact")) return "kind-data";
  if (k.includes("falsified")) return "kind-falsified";
  return "kind-unselected";
};
const kindsEpistemics = reg.epistemics_header ?? "";

const killRows = (reg.kill_ledger ?? [])
  .map((k) => `<tr><th scope="row"><b>${esc(k.object)}</b></th><td><span class="kind ${kindClass(k.kind)}" title="${esc(kindsEpistemics)}">${esc(k.kind)}</span></td><td class="small">${esc(k.cause)}</td></tr>`)
  .join("\n");

const flagRows = (reg.flags ?? [])
  .map((f) => `<tr><td><span class="sev sev-${esc(f.severity)}">${esc(f.severity)}</span></td><th scope="row">${esc(f.responsibility)}</th><td class="small">${esc(f.statement)}</td></tr>`)
  .join("\n");

const missAgent = (reg.misses?.agent_side ?? []).map((m) => `<li>${esc(m)}</li>`).join("");
const missAsst = (reg.misses?.assistant_side ?? []).map((m) => `<li>${esc(m)}</li>`).join("");
const triggers = (reg.update_triggers ?? []).map((t) => {
  let html = esc(t);
  for (const x of XREFS.triggers) {
    if (x.re.test(t)) {
      for (const id of x.ids) {
        // link the first plain mention of the entry's slug inside the escaped text
        html = html.replace(id, makeLink(id, id));
      }
    }
  }
  return `<li>${html}</li>`;
}).join("");
const openQs = (reg.open_questions ?? []).map((q) => `<li>${esc(q)}</li>`).join("");

const vectorRadios = vectors
  .map((v, i) => `<label class="segopt"><input type="radio" name="vec" value="${esc(v)}" ${i === 0 ? "checked" : ""}><span>${esc(vecLabel(v))}</span></label>`)
  .join("");

const protRadios =
  `<label class="segopt"><input type="radio" name="prot" value="prot" checked><span>capped</span></label>` +
  `<label class="segopt"><input type="radio" name="prot" value="raw"><span>raw</span></label>`;

// filter chips (progressive enhancement: no-JS hides the whole bar)
const filters = [
  { key: "worsens", label: "worsens (explicit)", title: "the entry's worsening mirror carries at least one claim with direction = worsens (the liability column made queryable; feeds no score)" },
  { key: "mayworsen", label: "may worsen", title: "the worsening mirror carries at least one may-worsen claim" },
  { key: "stateworsen", label: "state-contingent", title: "the worsening mirror carries at least one state-contingent-worsens claim (the two-state ledger-line rule)" },
  { key: "subjective", label: "subjective pole", title: "pole is subjective (the valence channel)" },
  { key: "cond", label: "conditional cells", title: "at least one stage cell carries a conditional (+cond/\u2212cond) sign" },
  { key: "orphan", label: "model-orphaned", title: "protection.model_orphan - no proxy instrument could inherit protection" },
  { key: "protected", label: "protected / gated", title: "protection status is not 'none'" },
  { key: "thin", label: "thin data", title: "data ledger exists = partial or no (the two-column ledger discounts these)" },
  { key: "rct", label: "RCT in ledger", title: "data ledger provenance includes an RCT" },
];
const filterChips = filters.map((f) =>
  `<button type="button" class="fchip" data-filter="${esc(f.key)}" title="${esc(f.title)}" aria-pressed="false">${esc(f.label)}<span class="fcount" data-fcount="${esc(f.key)}"></span></button>`
).join("") + `<button type="button" class="fchip freset" data-filter="reset" hidden>reset</button>`;

const counts = {
  seated: seated.length,
  folded: folded.length,
  gaps: (reg.declared_gaps ?? []).length,
  instruments: (reg.instruments ?? []).length,
  sequence: (reg.experiment_sequence ?? []).length,
  kills: (reg.kill_ledger ?? []).length,
  flags: (reg.flags ?? []).length,
};

const oeUrl = String(reg.provenance?.oe_url ?? "");
const provLine = oeUrl
  ? `<a href="${esc(oeUrl)}" rel="noopener">${esc(oeUrl)}</a>`
  : "";
const provMeta = [
  provLine,
  `${esc(String(reg.provenance?.turns ?? ""))} turns`,
  `model ${esc(String(reg.provenance?.model_profile ?? ""))}`,
  `closed ${esc(String(reg.provenance?.closed ?? ""))}`,
].filter(Boolean).join(" \u00b7 ");

const html = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>akalist \u2014 register ${esc(String(reg.schema ?? ""))} \u2014 akathisia master list</title>
<script>try { var t = localStorage.getItem("akalist-theme"); if (t === "light" || (!t && window.matchMedia && matchMedia("(prefers-color-scheme: light)").matches)) document.documentElement.setAttribute("data-theme", "light"); } catch (e) {}</script>
<style>
  :root { --bg:#14161b; --card:#1d2026; --card2:#23262d; --ink:#e8e6e0; --mut:#a3a199; --pos:#4cc38a; --posbg:#15291e; --neg:#f26d5f; --negbg:#2c1917; --neu:#808078; --cond:#e0a458; --condline:#8a6a2a; --condbg:#2b2413; --line:#34383f; --accent:#c23a30; --accent-soft:#3a2320; --thbg:#262a31; --caveat-ink:#e6b866; --caveat-bg:#2b2413; --caveat-line:#5a4a1e; --epist-ink:#a9b7c9; --epist-bg:#20283a; --epist-line:#39465c; --chip-bg:#232a36; --chip-line:#3a4657; --chiplink-bg:#2a2440; --chiplink-line:#4b3f73; --kind-unsel:#a9b7c9; --kind-unsel-line:#5b6a7d; --kind-bad:#f26d5f; --kind-bad-line:#8a3a32; --kind-meth:#b39ef2; --kind-meth-line:#6b52b8; --kind-data:#6db2f7; --kind-data-line:#2f5f96; --foldtag-bg:#6b52b8; --navh:46px; color-scheme: dark; }
  :root[data-theme="light"] { --bg:#f7f7f5; --card:#fff; --card2:#f4f4f1; --ink:#1c1c1c; --mut:#5f5f5f; --pos:#1a7f37; --posbg:#e8f5ee; --neg:#b42318; --negbg:#fdecea; --neu:#9a9a9a; --cond:#b45309; --condline:#b45309; --condbg:#fdf3e3; --line:#e3e3e0; --accent:#b42318; --accent-soft:#f6e4e2; --thbg:#efefec; --caveat-ink:#7a4b12; --caveat-bg:#fdf3e3; --caveat-line:#ecd9b0; --epist-ink:#4a5568; --epist-bg:#eef2f7; --epist-line:#d3dce6; --chip-bg:#eef2f7; --chip-line:#d3dce6; --chiplink-bg:#f5f0fa; --chiplink-line:#d9cdf0; --kind-unsel:#4a5568; --kind-unsel-line:#4a5568; --kind-bad:#b42318; --kind-bad-line:#b42318; --kind-meth:#6941c6; --kind-meth-line:#6941c6; --kind-data:#175cd3; --kind-data-line:#175cd3; --foldtag-bg:#6941c6; color-scheme: light; }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
  body { font-family: ui-sans-serif, system-ui, "Segoe UI", sans-serif; margin: 0; background: var(--bg); color: var(--ink); font-size: 14px; line-height: 1.45; overflow-wrap: anywhere; }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
  .skip { position: absolute; left: -999px; top: 0; background: var(--accent); color: #fff; padding: 8px 14px; z-index: 100; border-radius: 0 0 6px 0; }
  .skip:focus { left: 0; }
  .wrap { max-width: 1560px; margin: 0 auto; padding: 0 20px 40px; }
  a { color: var(--kind-data); }
  a:hover { color: var(--ink); }

  /* top bar */
  .topbar { position: sticky; top: 0; z-index: 50; background: var(--bg); border-bottom: 2px solid var(--accent); }
  .topbar-in { max-width: 1560px; margin: 0 auto; padding: 6px 20px; display: flex; align-items: center; gap: 14px; min-height: 44px; flex-wrap: wrap; }
  .topbar .banner { background: var(--accent); color: #fff; font-weight: 700; padding: 2px 10px; border-radius: 3px; font-size: 11px; letter-spacing: .5px; white-space: nowrap; }
  .topbar nav { display: flex; gap: 2px; overflow-x: auto; flex: 1; scrollbar-width: none; }
  .topbar nav::-webkit-scrollbar { display: none; }
  .topbar nav a { color: var(--mut); text-decoration: none; font-size: 12.5px; padding: 4px 9px; border-radius: 6px; white-space: nowrap; }
  .topbar nav a:hover { color: var(--ink); background: var(--card2); }
  .themebtn { border: 1px solid var(--line); background: var(--card); color: var(--ink); font: inherit; font-size: 12.5px; padding: 4px 12px; border-radius: 8px; cursor: pointer; white-space: nowrap; }
  .themebtn:hover { border-color: var(--mut); }

  header.top { padding: 18px 0 4px; }
  h1 { font-size: 21px; margin: 8px 0 4px; }
  .wdir { font-weight: 700; color: var(--neg); }
  .wstage { font-weight: 600; }
  .cflag { display: inline-block; font-size: 10px; padding: 0 6px; border-radius: 9px; border: 1px solid var(--condline); color: var(--cond); background: var(--condbg); margin: 1px; cursor: help; }
  .wclaim { border-left: 2px solid var(--negbg); padding: 4px 0 4px 10px; margin: 4px 0; }
  .wclaim + .wclaim { border-top: 1px dashed var(--line); }
  .wclaims .wclaim { display: none; }
  .wclaims.open .wclaim { display: block; }
  .wtoggle { border: 1px solid var(--line); background: var(--bg); color: var(--mut); font: inherit; font-size: 11px; padding: 2px 9px; border-radius: 10px; cursor: pointer; }
  .wtoggle:hover { color: var(--ink); border-color: var(--mut); }
  .wtoggle[aria-expanded="true"] { background: var(--accent-soft); border-color: var(--accent); color: var(--ink); }
  .provref { color: var(--mut); font-family: ui-monospace, monospace; font-size: 11px; }
  /* culprit-register substrate (ingested, gated, evidence-typed) */
  table.culprit { table-layout: auto; font-size: 12px; }
  table.culprit th, table.culprit td { word-break: break-word; }
  tr.culrow.mirrorjoin > th:first-child { box-shadow: inset 3px 0 0 var(--accent); }
  .es { display: inline-block; font-size: 10px; padding: 0 5px; border-radius: 8px; border: 1px solid; white-space: nowrap; }
  .es-doc { color: var(--kind-data); border-color: var(--kind-data-line); }
  .es-insuf { color: var(--cond); border-color: var(--condline); background: var(--condbg); }
  .es-snf { color: var(--neu); border-color: var(--line); }
  .es-conf { color: var(--kind-meth); border-color: var(--kind-meth-line); }
  .es-ns { color: var(--mut); border-color: var(--line); opacity: .65; }
  .eshead { font-size: 10px; color: var(--mut); text-transform: uppercase; letter-spacing: .3px; }
  .culW { font-variant-numeric: tabular-nums; font-weight: 700; }
  h2 { font-size: 16px; margin: 30px 0 10px; border-bottom: 1px solid var(--line); padding-bottom: 4px; scroll-margin-top: calc(var(--navh) + 10px); }
  h3 { font-size: 14px; margin: 12px 0 6px; }
  .caveat { color: var(--caveat-ink); background: var(--caveat-bg); border: 1px solid var(--caveat-line); padding: 8px 12px; border-radius: 6px; font-size: 13px; margin: 10px 0; }
  .epist { color: var(--epist-ink); background: var(--epist-bg); border: 1px solid var(--epist-line); padding: 8px 12px; border-radius: 6px; font-size: 13px; margin: 10px 0; }
  .facts { display: flex; flex-wrap: wrap; gap: 6px; margin: 12px 0 0; padding: 0; list-style: none; }
  .facts li { font-size: 12px; color: var(--mut); background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 1px 10px; }
  .facts li b { color: var(--ink); }

  /* controls */
  .controls { background: var(--card); border: 1px solid var(--line); padding: 10px 12px; border-radius: 8px; margin: 14px 0; display: flex; flex-wrap: wrap; gap: 10px 22px; align-items: center; }
  .ctl { display: flex; align-items: center; gap: 8px; }
  .ctl > .ctl-label { font-size: 12px; font-weight: 700; color: var(--mut); letter-spacing: .3px; text-transform: uppercase; }
  .seg { display: inline-flex; border: 1px solid var(--line); border-radius: 8px; overflow: hidden; background: var(--bg); }
  .segopt { position: relative; }
  .segopt input { position: absolute; opacity: 0; pointer-events: none; }
  .segopt span { display: inline-block; padding: 4px 12px; font-size: 12.5px; cursor: pointer; border-right: 1px solid var(--line); color: var(--mut); user-select: none; }
  .segopt:last-child span { border-right: 0; }
  .segopt input:checked + span { background: var(--accent-soft); color: var(--ink); font-weight: 600; }
  .segopt input:focus-visible + span { outline: 2px solid var(--accent); outline-offset: -2px; }
  .legend { font-size: 12px; color: var(--mut); margin: 4px 0 0; }
  .legend .glyph { font-weight: 700; }

  /* tables, shared */
  .scrollx { overflow-x: auto; border: 1px solid var(--line); border-radius: 8px; background: var(--card); }
  table { border-collapse: separate; border-spacing: 0; width: 100%; background: var(--card); font-size: 13px; }
  th, td { border-bottom: 1px solid var(--line); border-right: 1px solid var(--line); padding: 7px 9px; text-align: left; vertical-align: top; }
  tr > *:last-child { border-right: 0; }
  thead tr:last-child th { border-bottom: 2px solid var(--line); }
  tbody tr:last-child > * { border-bottom: 0; }
  th { background: var(--thbg); font-size: 12px; }
  tbody th { background: var(--card); font-weight: 600; }
  .small { color: var(--mut); font-size: 12px; }
  .chip { display: inline-block; background: var(--chip-bg); border: 1px solid var(--chip-line); border-radius: 10px; padding: 0 7px; font-size: 11px; margin: 1px; color: var(--ink); text-decoration: none; }
  a.chip:hover { border-color: var(--mut); }
  .chip.link { background: var(--chiplink-bg); border-color: var(--chiplink-line); }

  /* candidate matrix */
  table.matrix { table-layout: fixed; min-width: 2210px; font-size: 12.5px; }
  table.matrix col.c-rank { width: 78px; }
  table.matrix col.c-score { width: 68px; }
  table.matrix col.c-entry { width: 200px; }
  table.matrix col.c-mech { width: 280px; }
  table.matrix col.cellcol { width: 38px; }
  table.matrix col.c-pole { width: 68px; }
  table.matrix col.c-axis { width: 175px; }
  table.matrix col.c-links { width: 210px; }
  table.matrix col.c-proxy { width: 190px; }
  table.matrix col.c-ledger { width: 175px; }
  table.matrix col.c-exp { width: 280px; }
  table.matrix col.c-liab { width: 225px; }
  table.matrix col.c-kill { width: 225px; }
  table.matrix col.c-prot { width: 120px; }
  table.matrix th, table.matrix td { word-break: break-word; }
  .h-rank, .c-rank { position: sticky; left: 0; z-index: 3; }
  .h-score, .c-score { position: sticky; left: 54px; z-index: 3; }
  .h-entry, .c-entry { position: sticky; left: 122px; z-index: 3; }
  .h-rank, .h-score, .h-entry { z-index: 4; }
  .c-rank, .c-score, .c-entry, .h-rank, .h-score, .h-entry { background: var(--card); box-shadow: 1px 0 0 var(--line); }
  tr.entry:hover .c-rank, tr.entry:hover .c-score, tr.entry:hover .c-entry { background: var(--card2); }
  .c-rank { text-align: center; white-space: nowrap; }
  .rk-badge { display: inline-flex; align-items: center; justify-content: center; min-width: 26px; height: 26px; padding: 0 4px; border-radius: 13px; background: var(--chip-bg); border: 1px solid var(--chip-line); font-weight: 700; font-size: 12.5px; }
  .rk-badge.top { background: var(--accent-soft); border-color: var(--accent); color: var(--accent); }
  .rk-badge.protlift { border-style: dashed; }
  /* rank-stability chip */
  .stability { display: block; margin: 4px auto 0; font-size: 10px; font-weight: 700; border-radius: 9px; padding: 1px 6px; border: 1px solid var(--chip-line); background: var(--chip-bg); color: var(--mut); cursor: help; white-space: nowrap; text-align: center; }
  .stability .st-word { font-weight: 600; }
  .st-stable { color: var(--pos); border-color: var(--pos); }
  .st-mid { color: var(--cond); border-color: var(--condline); }
  .st-wild { color: var(--kind-bad); border-color: var(--kind-bad-line); }
  /* clickable sort headers */
  th.sortable { cursor: pointer; user-select: none; white-space: nowrap; }
  th.sortable:hover { color: var(--ink); }
  th.sortable .arr { display: inline-block; width: 1em; color: var(--mut); font-size: 10px; }
  th.sortable[aria-sort="ascending"] .arr, th.sortable[aria-sort="descending"] .arr { color: var(--accent); font-weight: 700; }
  th.sortable:focus-visible { outline: 2px solid var(--accent); outline-offset: -2px; }
  /* filter chips */
  .fchip { border: 1px solid var(--line); background: var(--bg); color: var(--mut); font: inherit; font-size: 12px; padding: 3px 10px; border-radius: 12px; cursor: pointer; }
  .fchip:hover { border-color: var(--mut); color: var(--ink); }
  .fchip[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); color: var(--ink); font-weight: 600; }
  .fchip .fcount { color: var(--mut); font-size: 10.5px; margin-left: 3px; }
  .fchip.freset { border-style: dashed; }
  .fchip:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
  /* declared-link chips */
  .lkchip { display: inline-block; font-size: 11px; border-radius: 10px; padding: 0 7px; margin: 1px; border: 1px solid var(--chip-line); background: var(--chip-bg); color: var(--ink); text-decoration: none; }
  .lkchip:hover { border-color: var(--mut); }
  .lkchip.lk-overlap { background: var(--chiplink-bg); border-color: var(--chiplink-line); }
  .lkchip.lk-two-tool { background: var(--epist-bg); border-color: var(--epist-line); }
  .lkchip.lk-opposite { background: var(--posbg); border-color: var(--pos); }
  .lkdisc { color: var(--cond); font-weight: 700; font-size: 10px; }
  .mut { color: var(--mut); }
  .axwhy, .condwhy { color: var(--cond); font-size: 11px; cursor: help; }
  /* relationship strip */
  .pairstrip { display: grid; grid-template-columns: repeat(auto-fill, minmax(330px, 1fr)); gap: 8px; margin: 10px 0 16px; }
  .paircard { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 8px 10px; display: flex; flex-wrap: wrap; gap: 4px 8px; align-items: baseline; font-size: 12.5px; cursor: pointer; }
  .paircard:hover { border-color: var(--mut); }
  .paircard .pk { font-weight: 700; font-size: 11px; color: var(--mut); }
  .paircard.on { border-color: var(--accent); box-shadow: 0 0 0 1px var(--accent); }
  .onesided { color: var(--kind-bad); font-size: 10.5px; font-weight: 700; }
  tr.entry.hl .c-rank, tr.entry.hl .c-score, tr.entry.hl .c-entry { background: var(--accent-soft); }
  tr.entry.hl { outline: 2px solid var(--accent); outline-offset: -2px; }
  /* cross-reference links */
  a.xref { font-size: 11px; background: var(--chip-bg); border: 1px solid var(--chip-line); border-radius: 9px; padding: 0 7px; text-decoration: none; color: var(--ink); display: inline-block; margin: 1px 2px 1px 0; }
  a.xref:hover { border-color: var(--mut); }
  /* entry micro-chips */
  .micro { display: inline-flex; flex-wrap: wrap; gap: 3px; margin-top: 2px; }
  .mchip { font-size: 10px; color: var(--mut); background: var(--card2); border: 1px solid var(--line); border-radius: 8px; padding: 0 6px; }
  /* aria-live status line */
  .viewstatus { font-size: 12px; color: var(--mut); margin: 6px 0 0; min-height: 1.2em; }
  /* back-to-matrix floating button */
  .backtop { position: fixed; right: 18px; bottom: 18px; z-index: 40; border: 1px solid var(--line); background: var(--card); color: var(--ink); font: inherit; font-size: 12px; padding: 6px 12px; border-radius: 18px; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.25); }
  .backtop:hover { border-color: var(--accent); color: var(--accent); }
  .backtop:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
  .c-score { font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
  .score-neg { color: var(--neg); font-weight: 700; }
  .rowtoggle { margin-top: 4px; border: 1px solid var(--line); background: var(--bg); color: var(--mut); border-radius: 6px; font-size: 10px; line-height: 1; padding: 3px 6px; cursor: pointer; display: block; margin-left: auto; margin-right: auto; }
  .rowtoggle:hover { color: var(--ink); border-color: var(--mut); }
  .rowtoggle[aria-expanded="true"] span { display: inline-block; transform: rotate(180deg); }
  td.cell, th.cellhead { text-align: center; }
  td.cell { font-weight: 700; padding: 7px 2px; }
  .glyph { font-size: 13px; }
  .pos { color: var(--pos); background: var(--posbg); }
  .neg { color: var(--neg); background: var(--negbg); }
  .neu { color: var(--neu); }
  .cond { color: var(--cond); background: var(--condbg); box-shadow: inset 0 -2px 0 var(--condline); }
  .axsign { color: var(--kind-meth); font-size: 11px; font-weight: 700; }
  .orphan { color: var(--neg); font-weight: 700; }
  .floor { color: var(--cond); }
  .gate { color: var(--kind-data); }
  .probe { color: var(--mut); font-size: 12px; }

  /* notes (detail) rows */
  tr.notes-row > td { background: var(--card2); border-right: 0; padding: 10px 14px; }
  dl.notes { margin: 0; }
  dl.notes .nrow { display: grid; grid-template-columns: 130px 1fr; gap: 10px; padding: 3px 0; }
  dl.notes dt { color: var(--mut); font-size: 11.5px; font-weight: 700; padding-top: 1px; }
  dl.notes dd { margin: 0; font-size: 12.5px; }
  .rankpervec b { font-variant-numeric: tabular-nums; }
  .killline { color: var(--neg); }
  .factors b { font-variant-numeric: tabular-nums; }

  /* folded + misc */
  .foldcard { background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; margin: 10px 0; max-width: 760px; }
  .foldcard h3 { margin-top: 0; }
  .foldtag { background: var(--foldtag-bg); color: #fff; font-size: 10px; padding: 2px 7px; border-radius: 8px; font-weight: 600; vertical-align: 2px; }
  .foldtag a { color: #fff; }
  .fcells { display: flex; gap: 6px; margin: 8px 0; }
  .fcell { border: 1px solid var(--line); border-radius: 6px; padding: 4px 10px; text-align: center; font-weight: 700; }
  .fcell .fl { display: block; font-size: 10px; color: var(--mut); font-weight: 600; }
  .gapstatus, .instrstatus { display: inline-block; font-size: 11px; padding: 1px 8px; border-radius: 10px; border: 1px solid var(--chip-line); background: var(--chip-bg); font-weight: 600; }
  .seqslot { font-variant-numeric: tabular-nums; font-weight: 700; color: var(--mut); }
  .kind { display: inline-block; font-size: 11px; padding: 0 7px; border-radius: 10px; border: 1px solid; white-space: nowrap; }
  .kind-unselected { color: var(--kind-unsel); border-color: var(--kind-unsel-line); }
  .kind-invalid, .kind-falsified { color: var(--kind-bad); border-color: var(--kind-bad-line); }
  .kind-methodology { color: var(--kind-meth); border-color: var(--kind-meth-line); }
  .kind-data { color: var(--kind-data); border-color: var(--kind-data-line); }
  .sev { display: inline-block; font-size: 11px; padding: 0 7px; border-radius: 10px; border: 1px solid; font-weight: 700; white-space: nowrap; }
  .sev-critical { color: var(--neg); border-color: var(--kind-bad-line); background: var(--negbg); }
  .sev-major { color: var(--cond); border-color: var(--condline); background: var(--condbg); }
  details { margin: 12px 0; background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 10px 14px; }
  summary { cursor: pointer; font-weight: 600; }
  ul.plain li, ol.triggers li { margin: 6px 0; }
  footer { margin-top: 34px; color: var(--mut); font-size: 12px; border-top: 1px solid var(--line); padding-top: 10px; }
  tr.entry, h2 { scroll-margin-top: calc(var(--navh) + 10px); }
  :focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }

  /* mobile: matrix becomes cards; the detail row is the superset, scan columns hide */
  @media (max-width: 860px) {
    .wrap { padding: 0 12px 32px; }
    .topbar-in { padding: 6px 12px; }
    h1 { font-size: 18px; }
    .controls { flex-direction: column; align-items: stretch; gap: 8px; }
    .ctl { flex-wrap: wrap; }
    .seg { flex-wrap: wrap; background: transparent; border: 0; border-radius: 0; overflow: visible; display: flex; gap: 4px; }
    .segopt span { border: 1px solid var(--line); border-radius: 8px; margin: 0; background: var(--bg); }
    .segopt input:checked + span { border-color: var(--accent); }
    table.matrix { min-width: 0; table-layout: auto; }
    table.matrix thead { display: none; }
    table.matrix col { width: auto !important; }
    table.matrix, table.matrix tbody { display: block; background: transparent; }
    tr.entry { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; background: var(--card); border: 1px solid var(--line); border-radius: 10px; margin: 10px 0; padding: 10px 12px; }
    tr.entry > * { border: 0; box-shadow: none; padding: 0; }
    .c-rank { position: static; order: 1; }
    .c-score { position: static; order: 2; margin-left: auto; }
    .rowtoggle { margin: 0; order: 3; }
    .c-entry { position: static; order: 4; flex-basis: 100%; }
    .stability { margin: 0; order: 5; }
    .c-mech, .c-pole, .c-axis, .c-proxy, .c-ledger, .c-exp, .c-liab, .c-kill, .c-prot, .c-links { display: none; }
    td.cell { order: 6; flex: 1 1 0; border: 1px solid var(--line); border-radius: 6px; padding: 6px 2px; }
    td.cell.neu { border-color: transparent; }
    tr.notes-row { display: block; margin: -4px 0 10px; background: var(--card2); border: 1px solid var(--line); border-top: 0; border-radius: 0 0 10px 10px; padding: 4px 12px 8px; }
    tr.notes-row > td { border: 0; padding: 0; }
    dl.notes .nrow { grid-template-columns: 1fr; gap: 1px; padding: 5px 0; border-bottom: 1px dashed var(--line); }
    dl.notes .nrow:last-child { border-bottom: 0; }
    dl.notes dt { padding-top: 3px; }
  }
  @media print {
    .topbar, .controls, .legend, .rowtoggle, .skip, .fchip, .backtop, .pairstrip, .viewstatus, .wtoggle { display: none !important; }
    .wclaims .wclaim { display: block !important; }
    body { background: #fff; color: #000; font-size: 11px; }
    .scrollx { overflow: visible; border: 0; }
    table.matrix { min-width: 0; }
    tr.notes-row { display: table-row !important; }
    .c-rank, .c-score, .c-entry { position: static; }
    tr.entry[hidden], tr.notes-row[hidden] { display: table-row !important; }
  }
</style>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="topbar-in">
  <span class="banner">HYPOTHESIS LANE &mdash; NOT TREATMENT GUIDANCE</span>
  <nav aria-label="Section navigation">
    <a href="#matrix">Matrix</a><a href="#worsens">Worsening</a><a href="#culprit">Culprit substrate</a><a href="#folded">Folded</a><a href="#links">Links</a><a href="#gaps">Gaps</a><a href="#instruments">Instruments</a><a href="#sequence">Sequence</a><a href="#kills">Kill ledger</a><a href="#flags">Flags</a><a href="#misses">Misses</a><a href="#triggers">Triggers</a><a href="#open">Open questions</a>
  </nav>
  <button type="button" class="themebtn" id="themebtn" aria-pressed="false">Light mode</button>
</div></div>
<button type="button" class="backtop" id="backtop" hidden title="Scroll back to the candidate matrix">&#8593; matrix</button>

<main id="main"><div class="wrap">
<header class="top">
  <h1>akalist &mdash; akathisia master-list register (${esc(String(reg.schema ?? ""))})</h1>
  <div class="small">${provMeta}</div>
  <ul class="facts">
    <li><b>${counts.seated}</b> seated entries</li>
    <li><b>${counts.folded}</b> folded</li>
    <li><b>${counts.gaps}</b> declared gaps</li>
    <li><b>${counts.instruments}</b> instruments</li>
    <li><b>${counts.sequence}</b>-step experiment sequence</li>
    <li><b>${counts.kills}</b> kill-ledger deaths</li>
    <li><b>${counts.flags}</b> audit flags</li>
    <li>scores: <b>${esc(scores.params_status ?? "")}</b></li>
  </ul>
</header>

<div class="caveat"><b>Headline:</b> ${esc(reg.headline ?? "")}</div>
<div class="epist"><b>Epistemics:</b> ${esc(reg.epistemics_header ?? "")}</div>

<section aria-label="Rank view controls">
<div class="controls">
  <div class="ctl"><span class="ctl-label" id="lbl-vec">Rank view</span>
    <div class="seg" role="radiogroup" aria-labelledby="lbl-vec">${vectorRadios}</div></div>
  <div class="ctl"><span class="ctl-label" id="lbl-prot">Protection</span>
    <div class="seg" role="radiogroup" aria-labelledby="lbl-prot">${protRadios}</div></div>
</div>
<p class="legend">Vectors are the pre-registered stage-cell weighting scenarios (schema/criteria.md &sect;1.2); &ldquo;capped&rdquo; applies the one-rank protection leash (&sect;1.4). Stage cells: <span class="glyph pos">+</span> favorable &middot; <span class="glyph neg">&minus;</span> unfavorable &middot; <span class="glyph neu">&middot;</span> unassigned &middot; <span class="glyph cond">+&#8727;/&minus;&#8727;</span> conditional (scored at sign value with a visible flag) &middot; with JS: sort via the Score/Entry headers, filter via the chip bar, open a row for full notes and the score breakdown; without JS everything above is already on the page &middot; scores are ${esc(scores.params_status ?? "")}.</p>
</section>

<h2 id="matrix">Candidate matrix</h2>
<p class="legend" style="margin-top:6px">Filters (JS): <span class="mut">narrow the rows; every filter is a claim from the register's own fields, not a re-ranking.</span></p>
<div class="controls" id="filterbar">
  <div class="ctl"><span class="ctl-label" id="lbl-filters">Filters</span>
    <div class="seg" role="group" aria-labelledby="lbl-filters" style="display:flex;flex-wrap:wrap;gap:4px;border:0">${filterChips}</div></div>
</div>
<div class="scrollx">
<table class="matrix">
<caption class="sr">Candidate matrix: ${counts.seated} seated entries with stage cells, data ledger, experiments, and ranks under the selected weighting vector</caption>
<colgroup>
  <col class="c-rank"><col class="c-score"><col class="c-entry"><col class="c-mech">
  <col class="cellcol"><col class="cellcol"><col class="cellcol"><col class="cellcol">
  <col class="c-pole"><col class="c-axis"><col class="c-links"><col class="c-proxy"><col class="c-ledger">
  <col class="c-exp"><col class="c-liab"><col class="c-kill"><col class="c-prot">
</colgroup>
<thead><tr>
  <th class="h-rank" scope="col">Rank</th>
  <th class="h-score sortable" scope="col" data-sort="score" tabindex="0" role="button" aria-label="Sort by score">Score <span class="arr" aria-hidden="true">\u25b5</span></th>
  <th class="h-entry sortable" scope="col" data-sort="name" tabindex="0" role="button" aria-label="Sort by entry name">Entry <span class="arr" aria-hidden="true">\u25b5</span></th>
  <th scope="col">Mechanism</th>
  <th class="cellhead" scope="col" title="Acute drug-present">A</th><th class="cellhead" scope="col" title="Withdrawal-emergent">W</th><th class="cellhead" scope="col" title="Chronic-persistent">C</th><th class="cellhead" scope="col" title="Tardive">T</th>
  <th scope="col">Pole</th><th scope="col">Axis (sign)</th><th scope="col">Declared links</th><th scope="col">Proxy</th><th scope="col">Data ledger</th><th scope="col">Experiment</th><th scope="col">Liability</th><th scope="col">Kill condition</th><th scope="col">Protection</th>
</tr></thead>
<tbody id="matrixbody">
${matrixRows}
</tbody>
</table>
</div>
<p class="viewstatus" id="viewstatus" aria-live="polite"></p>
<p class="legend">The <b>stability</b> chip under each rank is the entry's rank span across the three pre-registered vectors: 1&ndash;2 = <span class="stability st-stable">span 2</span> stable, 3&ndash;6 = <span class="stability st-mid">span 6</span> vector-sensitive, 7&ndash;11 = <span class="stability st-wild">span 11</span> vector-unstable &mdash; a wide span means the ranking is an artifact of the weighting choice, not a property of the entry. Conditional cells (<span class="glyph cond">+&#8727;</span>/<span class="glyph cond">&minus;&#8727;</span>) score at their sign value &times; ${esc(String(params.conditional_sign_penalty))} (pre-registered penalty; the flag must stay visible, &sect;1.2). Declared links apply the pre-registered axis discounts (&sect;1.3): same-axis/same-direction &times;${esc(String(params.axis_discounts["same-axis-same-direction"]))}, partial-overlap &times;${esc(String(params.axis_discounts["partial-overlap"]))}, opposite-direction &amp; two-tool pairs carry <em>no</em> discount (and no discount applies while a partner stays folded).</p>

${worsenSection}

${culpritSection}

${folded.length ? `<h2 id="folded">Folded records (not scored)</h2>
${foldedCards}` : ""}

${pairCards.length ? `<h2 id="links">Declared links (relationship map)</h2>
${relationshipStrip}` : ""}

<h2 id="gaps">Declared gaps</h2>
<div class="scrollx"><table>
<caption class="sr">Declared gaps with status and specification</caption>
<thead><tr><th scope="col" style="width:240px">Gap</th><th scope="col" style="width:240px">Status</th><th scope="col">Specification</th></tr></thead>
<tbody>${gapRows}</tbody></table></div>

<h2 id="instruments">Instruments</h2>
<div class="scrollx"><table>
<caption class="sr">Instruments with status and notes</caption>
<thead><tr><th scope="col" style="width:260px">Instrument</th><th scope="col" style="width:280px">Status</th><th scope="col">Note</th></tr></thead>
<tbody>${instrRows}</tbody></table></div>

<h2 id="sequence">Experiment sequence (information-per-cost order)</h2>
<div class="scrollx"><table>
<caption class="sr">Experiment sequence in information-per-cost order</caption>
<thead><tr><th scope="col" style="width:44px">#</th><th scope="col" style="width:420px">Experiment</th><th scope="col">Gate</th></tr></thead>
<tbody>${seqRows}</tbody></table></div>

<h2 id="kills">Kill ledger</h2>
<div class="scrollx"><table>
<caption class="sr">Kill ledger: objects, kind of death, and cause. Four failure kinds, never interchangeable.</caption>
<thead><tr><th scope="col" style="width:320px">Object</th><th scope="col" style="width:230px">Kind of death</th><th scope="col">Cause</th></tr></thead>
<tbody>${killRows}</tbody></table></div>

<h2 id="flags">Flags</h2>
<div class="scrollx"><table>
<caption class="sr">Audit flags by severity and responsibility</caption>
<thead><tr><th scope="col" style="width:110px">Severity</th><th scope="col" style="width:240px">Responsibility</th><th scope="col">Statement</th></tr></thead>
<tbody>${flagRows}</tbody></table></div>

<details id="misses"><summary>Misses ledger (what each side got wrong, and when it was caught)</summary>
<h3>Agent side</h3><ul class="plain">${missAgent}</ul>
<h3>Assistant side</h3><ul class="plain">${missAsst}</ul>
</details>

<h2 id="triggers">Update triggers</h2>
<ol class="triggers">${triggers}</ol>

<h2 id="open">Open questions</h2>
<ul class="plain">${openQs}</ul>

<footer>Generated by akalist tools/build-html.mjs &middot; ${esc(String(reg.schema ?? ""))} &middot; ${esc(reg.status ?? "")} &middot; scores: ${esc(scores.params_status ?? "")} &middot; ${esc(scores.generated_by ?? "")}</footer>
</div></main>
<noscript><style>.rowtoggle{display:none!important}#filterbar{display:none!important}.viewstatus{display:none!important}.wtoggle{display:none!important}.wclaims .wclaim{display:block!important}</style></noscript>
<script>
(function () {
  "use strict";
  var scores = ${j(scores)};
  var vecLabels = ${j(Object.fromEntries(vectors.map((v) => [v, vecLabel(v)])))};
  var tbody = document.getElementById("matrixbody");
  var entryRows = Array.prototype.slice.call(tbody.querySelectorAll("tr.entry"));
  function notesOf(tr) {
    var id = tr.getAttribute("data-id");
    return tbody.querySelector('tr.notes-row[data-id="' + id + '"]');
  }
  // collapse detail rows; reveal toggles (no-JS keeps everything open)
  entryRows.forEach(function (tr) {
    var n = notesOf(tr);
    var btn = tr.querySelector(".rowtoggle");
    if (btn) btn.hidden = false;
    function setOpen(open) {
      tr._open = open;
      if (n) n.hidden = !open;
      if (btn) btn.setAttribute("aria-expanded", open ? "true" : "false");
    }
    if (btn) {
      btn.addEventListener("click", function (ev) { ev.stopPropagation(); setOpen(n.hidden); });
      // the whole rank cell toggles too (bigger hit target)
      var rankCell = tr.querySelector(".c-rank");
      if (rankCell) {
        rankCell.style.cursor = "pointer";
        rankCell.addEventListener("click", function (ev) {
          if (ev.target.closest("a")) return;
          setOpen(n.hidden);
        });
      }
    }
    tr._setOpen = setOpen;
    setOpen(false); // JS present -> start collapsed; no-JS keeps everything open
  });

  function fmt(n, dp) { return Number(n).toFixed(dp); }
  function setFactors(notesTr, r) {
    if (!notesTr || !r) return;
    var q = function (c) { return notesTr.querySelector(".f-" + c); };
    if (q("cov")) q("cov").textContent = fmt(r.coverage, 2);
    if (q("px")) q("px").textContent = fmt(r.proxyW, 2);
    if (q("ex")) q("ex").textContent = fmt(r.existsW, 2);
    if (q("mt")) q("mt").textContent = fmt(r.matchW, 2);
    if (q("pv")) q("pv").textContent = fmt(r.provW, 2);
    if (q("ax")) q("ax").textContent = fmt(r.axisD, 2);
    if (q("sc")) q("sc").textContent = fmt(r.score, 3);
  }

  // ---------- view state: vector + protection + sort + filters, in the hash ----
  var state = { vec: null, prot: null, sort: null, dir: null, f: [] };
  function parseHash() {
    var h = location.hash.slice(1), parts = h.split(";"), sect = parts.shift() || "";
    state.vec = state.prot = state.sort = state.dir = null; state.f = [];
    parts.forEach(function (p) {
      var kv = p.split("=");
      if (kv.length !== 2) return;
      if (kv[0] === "v") state.vec = kv[1];
      else if (kv[0] === "p") state.prot = kv[1];
      else if (kv[0] === "s") state.sort = kv[1];
      else if (kv[0] === "d") state.dir = kv[1];
      else if (kv[0] === "f") state.f = kv[1].split(",").filter(Boolean);
    });
    return sect;
  }
  function writeHash(sect) {
    var parts = [sect || "matrix"];
    if (state.vec) parts.push("v=" + state.vec);
    if (state.prot) parts.push("p=" + state.prot);
    if (state.sort) parts.push("s=" + state.sort + ";d=" + (state.dir || "asc"));
    if (state.f.length) parts.push("f=" + state.f.join(","));
    var h = "#" + parts.join(";");
    if (location.hash !== h) history.replaceState(null, "", h);
  }

  // ---------- filters ----------
  var FILTERS = {
    worsens: function (tr) { return tr.getAttribute("data-worsens") === "1"; },
    mayworsen: function (tr) { return tr.getAttribute("data-mayworsen") === "1"; },
    stateworsen: function (tr) { return tr.getAttribute("data-stateworsen") === "1"; },
    subjective: function (tr) { return tr.getAttribute("data-pole") === "subjective"; },
    cond: function (tr) { return tr.getAttribute("data-cond") === "1"; },
    orphan: function (tr) { return tr.getAttribute("data-orphan") === "1"; },
    protected: function (tr) { return tr.getAttribute("data-prot") !== "none"; },
    thin: function (tr) { return tr.getAttribute("data-exists") === "partial" || tr.getAttribute("data-exists") === "no"; },
    rct: function (tr) { return (tr.getAttribute("data-prov") || "").indexOf("rct") !== -1; }
  };
  var activeFilters = {};
  function applyFilters() {
    var n = 0;
    entryRows.forEach(function (tr) {
      var nrow = notesOf(tr);
      var show = true;
      for (var k in activeFilters) {
        if (activeFilters[k] && FILTERS[k] && !FILTERS[k](tr)) { show = false; break; }
      }
      tr.hidden = !show;
      if (nrow) nrow.hidden = !show || !tr._open;
      if (show) n++;
    });
    var rst = document.querySelector(".fchip.freset");
    if (rst) rst.hidden = Object.keys(activeFilters).every(function (k) { return !activeFilters[k]; });
    return n;
  }
  function fillCounts() {
    Object.keys(FILTERS).forEach(function (k) {
      var el = document.querySelector('[data-fcount="' + k + '"]');
      if (el) el.textContent = "(" + entryRows.filter(FILTERS[k]).length + ")";
    });
  }
  fillCounts();
  document.querySelectorAll(".fchip[data-filter]").forEach(function (chip) {
    chip.addEventListener("click", function () {
      var k = chip.getAttribute("data-filter");
      if (k === "reset") {
        activeFilters = {};
        document.querySelectorAll(".fchip[data-filter]").forEach(function (c) { if (!c.classList.contains("freset")) c.setAttribute("aria-pressed", "false"); });
      } else {
        activeFilters[k] = !activeFilters[k];
        chip.setAttribute("aria-pressed", activeFilters[k] ? "true" : "false");
      }
      interactive = true;
      applyFilters(); render(); writeHash("matrix");
    });
  });

  // ---------- sorting (reorders DOM pairs; never rewrites scores) ----------
  var proxyOrder = { Near: 0, "Near-Mod": 1, Moderate: 2, "Mod-Far": 3, Far: 4, "Far-minus": 5 };
  function sortValue(tr, key) {
    var id = tr.getAttribute("data-id");
    var r = currentRows[id];
    if (key === "score") return r ? r.score : -Infinity;
    if (key === "name") return (tr.querySelector(".c-entry b") || {}).textContent || "";
    if (key === "proxy") { var pv = tr.getAttribute("data-proxy"); return proxyOrder[pv] !== undefined ? proxyOrder[pv] : 99; }
    if (key === "exists") { var ex = tr.getAttribute("data-exists"); return ex === "yes" ? 2 : ex === "partial" ? 1 : 0; }
    if (key === "provenance") { var pv2 = tr.getAttribute("data-prov"); return pv2.indexOf("rct") !== -1 ? 3 : pv2.indexOf("open_label_switch") !== -1 ? 2 : pv2.indexOf("naturalistic") !== -1 || pv2.indexOf("preclinical") !== -1 ? 1 : 0; }
    if (key === "protection") return tr.getAttribute("data-prot") === "none" ? 0 : 1;
    if (key === "span") { var sp = tr.getAttribute("data-span"); return sp === "" ? -1 : Number(sp); }
    return 0;
  }
  var currentSort = null, currentDir = "asc";
  function applySort() {
    if (!currentSort) return;
    var pairs = entryRows.map(function (tr) { return { tr: tr, n: notesOf(tr), v: sortValue(tr, currentSort) }; });
    pairs.sort(function (a, b) {
      var va = a.v, vb = b.v;
      var cmp;
      if (typeof va === "string" || typeof vb === "string") cmp = String(va).localeCompare(String(vb));
      else cmp = (va - vb) || 0;
      if (currentDir === "desc") cmp = -cmp;
      if (cmp === 0) { // stable tiebreak: the default capped rank
        var ra = currentRows[a.tr.getAttribute("data-id")], rb = currentRows[b.tr.getAttribute("data-id")];
        cmp = (ra ? ra.rank_protected : 999) - (rb ? rb.rank_protected : 999);
      }
      return cmp;
    });
    pairs.forEach(function (p) {
      tbody.appendChild(p.tr);
      if (p.n) tbody.appendChild(p.n);
      var r = currentRows[p.tr.getAttribute("data-id")];
      if (!r) return;
      var badge = p.tr.querySelector("[data-rk]");
      var scoreTd = p.tr.querySelector(".c-score");
      var noProt = r.rank_no_protection, prot = r.rank_protected;
      if (badge) {
        badge.textContent = String(r[curKey]);
        badge.className = "rk-badge" + (r[curKey] <= 3 ? " top" : "") + (prot < noProt ? " protlift" : "");
        badge.title = "raw " + noProt + " \u00b7 capped " + prot;
      }
      if (scoreTd) {
        scoreTd.textContent = fmt(r.score, 3);
        scoreTd.setAttribute("data-s", fmt(r.score, 3));
        scoreTd.classList.toggle("score-neg", r.score < 0);
        scoreTd.title = "coverage " + fmt(r.coverage, 2) + " \u00d7 proxy " + fmt(r.proxyW, 2)
          + " \u00d7 exists " + fmt(r.existsW, 2) + " \u00d7 match " + fmt(r.matchW, 2)
          + " \u00d7 provenance " + fmt(r.provW, 2) + " \u00d7 axisD " + fmt(r.axisD, 2);
      }
      setFactors(p.n, r);
    });
    document.querySelectorAll("th.sortable").forEach(function (th) {
      if (th.getAttribute("data-sort") === currentSort) th.setAttribute("aria-sort", currentDir === "asc" ? "ascending" : "descending");
      else th.removeAttribute("aria-sort");
    });
  }
  document.querySelectorAll("th.sortable").forEach(function (th) {
    var go = function () {
      var k = th.getAttribute("data-sort");
      if (currentSort === k) currentDir = currentDir === "asc" ? "desc" : "asc";
      else { currentSort = k; currentDir = (k === "score" || k === "span") ? "desc" : "asc"; }
      interactive = true;
      render(); writeHash("matrix");
    };
    th.addEventListener("click", go);
    th.addEventListener("keydown", function (ev) { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); go(); } });
  });

  // ---------- render (rank badges, scores, order, status line) ----------
  var currentRows = {};
  var statusEl = document.getElementById("viewstatus");
  var interactive = false;
  var curKey = "rank_protected"; // shared with applySort's badge refresh
  function render(skipScroll) {
    var vecEl = document.querySelector('input[name="vec"]:checked');
    var protEl = document.querySelector('input[name="prot"]:checked');
    if (!vecEl || !protEl) return;
    var vec = vecEl.value;
    curKey = protEl.value === "raw" ? "rank_no_protection" : "rank_protected";
    var block = scores.vectors[vec];
    if (!block) return;
    currentRows = {};
    block.rows.forEach(function (r) { currentRows[r.id] = r; });
    // order: explicit sort, else default rank order (move pairs together)
    if (currentSort) { applySort(); }
    else {
      var pairs = entryRows.map(function (tr) { return { tr: tr, n: notesOf(tr), r: currentRows[tr.getAttribute("data-id")] }; });
      pairs.sort(function (a, b) { return ((a.r && a.r[curKey]) || 999) - ((b.r && b.r[curKey]) || 999); });
      pairs.forEach(function (p) {
        tbody.appendChild(p.tr);
        if (p.n) tbody.appendChild(p.n);
        var r = p.r;
        if (!r) return;
        var badge = p.tr.querySelector("[data-rk]");
        var scoreTd = p.tr.querySelector(".c-score");
        var noProt = r.rank_no_protection, prot = r.rank_protected;
        if (badge) {
          badge.textContent = String(r[curKey]);
          badge.className = "rk-badge" + (r[curKey] <= 3 ? " top" : "") + (prot < noProt ? " protlift" : "");
          badge.title = "raw " + noProt + " \u00b7 capped " + prot;
        }
        if (scoreTd) {
          scoreTd.textContent = fmt(r.score, 3);
          scoreTd.setAttribute("data-s", fmt(r.score, 3));
          scoreTd.classList.toggle("score-neg", r.score < 0);
          scoreTd.title = "coverage " + fmt(r.coverage, 2) + " \u00d7 proxy " + fmt(r.proxyW, 2)
            + " \u00d7 exists " + fmt(r.existsW, 2) + " \u00d7 match " + fmt(r.matchW, 2)
            + " \u00d7 provenance " + fmt(r.provW, 2) + " \u00d7 axisD " + fmt(r.axisD, 2);
        }
        setFactors(p.n, r);
      });
      document.querySelectorAll("th.sortable").forEach(function (th) { th.removeAttribute("aria-sort"); });
    }
    var nShown = applyFilters();
    if (statusEl) {
      var bits = [];
      bits.push("view: " + (vecLabels[vec] || vec) + " / " + (protEl.value === "raw" ? "raw" : "capped"));
      if (currentSort) bits.push("sorted by " + currentSort + " " + currentDir);
      if (nShown !== entryRows.length) bits.push("filtered: " + nShown + " of " + entryRows.length + " entries");
      statusEl.textContent = bits.join(" \u00b7 ");
    }
    try { localStorage.setItem("akalist-view", JSON.stringify({ vec: vec, prot: protEl.value, sort: currentSort, dir: currentDir, f: Object.keys(activeFilters).filter(function (k) { return activeFilters[k]; }) })); } catch (e) {}
  }

  // ---------- restore state (hash first, then localStorage) ----------
  var sect = parseHash();
  var restored = false;
  try {
    var saved = JSON.parse(localStorage.getItem("akalist-view") || "null");
    if (saved) {
      if (!state.vec && saved.vec) state.vec = saved.vec;
      if (!state.prot && saved.prot) state.prot = saved.prot;
      if (!state.sort && saved.sort) { state.sort = saved.sort; state.dir = saved.dir || "asc"; }
      if (!state.f.length && saved.f) state.f = saved.f;
      restored = true;
    }
  } catch (e) {}
  if (state.vec) { var v = document.querySelector('input[name="vec"][value="' + state.vec + '"]'); if (v) v.checked = true; }
  if (state.prot) { var p = document.querySelector('input[name="prot"][value="' + state.prot + '"]'); if (p) p.checked = true; }
  if (state.sort) { currentSort = state.sort; currentDir = state.dir === "desc" ? "desc" : "asc"; }
  if (state.f.length) {
    state.f.forEach(function (k) { if (FILTERS[k]) { activeFilters[k] = true; var c = document.querySelector('.fchip[data-filter="' + k + '"]'); if (c) c.setAttribute("aria-pressed", "true"); } });
  }
  document.querySelectorAll('input[name="vec"], input[name="prot"]').forEach(function (el) {
    el.addEventListener("change", function () { interactive = true; render(); writeHash("matrix"); });
  });
  render();

  // ---------- relationship strip spotlight ----------
  document.querySelectorAll(".paircard").forEach(function (card) {
    card.addEventListener("click", function () {
      var a = card.getAttribute("data-a"), b = card.getAttribute("data-b");
      var on = !card.classList.contains("on");
      document.querySelectorAll(".paircard.on").forEach(function (c) { c.classList.remove("on"); });
      document.querySelectorAll("tr.entry.hl").forEach(function (r) { r.classList.remove("hl"); });
      if (on) {
        card.classList.add("on");
        [a, b].forEach(function (id) { var tr = document.getElementById("e-" + id); if (tr) tr.classList.add("hl"); });
      }
    });
  });

  // ---------- worsening-mirror claim toggles (grouped rows; no-JS shows all) ----------
  document.querySelectorAll(".wtoggle[data-claims]").forEach(function (btn) {
    var panel = document.getElementById("wclaims-" + btn.getAttribute("data-claims"));
    if (!panel) return;
    btn.addEventListener("click", function () {
      var open = !panel.classList.contains("open");
      panel.classList.toggle("open", open);
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      var n = panel.querySelectorAll(".wclaim").length;
      btn.textContent = (open ? "Hide " : "Show ") + n + " claim" + (n === 1 ? "" : "s");
    });
  });

  // ---------- scrollspy + back-to-matrix ----------
  var backBtn = document.getElementById("backtop");
  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".topbar nav a"));
  var spyTargets = navLinks.map(function (a) {
    var id = a.getAttribute("href").slice(1);
    return { a: a, el: document.getElementById(id) };
  }).filter(function (t) { return t.el; });
  function spy() {
    var y = window.scrollY + 80, cur = null;
    spyTargets.forEach(function (t) { if (t.el.offsetTop <= y) cur = t; });
    navLinks.forEach(function (a) { if (a === (cur && cur.a)) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current"); });
    if (backBtn) backBtn.hidden = window.scrollY < 900;
  }
  if ("IntersectionObserver" in window) {
    var vis = new Map();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { vis.set(en.target.id, en.isIntersecting ? en.intersectionRatio : 0); });
      var best = null, bv = 0;
      vis.forEach(function (v, id) { if (v > bv) { bv = v; best = id; } });
      navLinks.forEach(function (a) {
        if (a.getAttribute("href") === "#" + best) a.setAttribute("aria-current", "true");
        else a.removeAttribute("aria-current");
      });
      if (backBtn) backBtn.hidden = window.scrollY < 900;
    }, { rootMargin: "-46px 0px -60% 0px", threshold: [0, 0.05, 0.2, 0.5] });
    spyTargets.forEach(function (t) { io.observe(t.el); });
    window.addEventListener("scroll", function () { if (backBtn) backBtn.hidden = window.scrollY < 900; }, { passive: true });
  } else {
    window.addEventListener("scroll", spy, { passive: true });
  }
  if (backBtn) backBtn.addEventListener("click", function () { location.hash = "#matrix"; document.getElementById("matrix").scrollIntoView(); });

  // ---------- theme ----------
  var rootEl = document.documentElement;
  var btn = document.getElementById("themebtn");
  function applyTheme(t, persist) {
    if (t === "light") rootEl.setAttribute("data-theme", "light"); else rootEl.removeAttribute("data-theme");
    if (btn) { btn.textContent = t === "light" ? "Dark mode" : "Light mode"; btn.setAttribute("aria-pressed", t === "light" ? "true" : "false"); }
    if (persist) { try { localStorage.setItem("akalist-theme", t); } catch (e) {} }
  }
  if (btn) {
    applyTheme(rootEl.getAttribute("data-theme") === "light" ? "light" : "dark", false);
    btn.addEventListener("click", function () {
      applyTheme(rootEl.getAttribute("data-theme") === "light" ? "dark" : "light", true);
    });
  }
})();
</script>
</body>
</html>
`;

mkdirSync(join(root, "viewer"), { recursive: true });
const outPath = join(root, "viewer", "index.html");
writeFileSync(outPath, html, "utf8");
console.log(`[build-html] wrote ${outPath} (${html.length} bytes)`);
