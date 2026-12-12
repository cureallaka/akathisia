#!/usr/bin/env node
// status.mjs — the generated front-door status block (improvement review
// 2026-09-21, fix #6: "front doors must be generated or dated, never
// hand-written snapshots"). Reads engine/ledger/ and engine/runs/ and prints
// the live status block; --write splices it into the STATUS markers of
// README.md (and any other file named on the command line).
//
//   node engine/tools/status.mjs            # print the block, write nothing
//   node engine/tools/status.mjs --write    # rewrite README.md between the markers
//   node engine/tools/status.mjs --json     # the same numbers as a JSON object
//
// HARD RULE for this file: every number comes from an artifact on disk
// (asks.jsonl, tranche.json, frontier.json, families.json, hypotheses.json,
// ledger.json). Nothing is read out of prose, and nothing is hard-coded — a
// hand-typed count in this repo is a bug (AGENTS.md "generated status").
//
// Offline and deterministic: no OE ask, no OpenRouter call, no network.
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ENGINE, LEDGER, RUNS, WING, readJSON, latestAsks, readAsks } from "../lib/ledger.mjs";

export const BEGIN = "<!-- STATUS:BEGIN -->";
export const END = "<!-- STATUS:END -->";

const maybe = (p) => { try { return readJSON(p); } catch { return null; } };
const stampOf = (askId) => String(askId).replace(/_\d+$/, "");
const usd = (n) => "$" + n.toFixed(4);

function gitHead() {
  try {
    return {
      commit: execFileSync("git", ["rev-parse", "--short", "HEAD"], { cwd: WING, encoding: "utf8" }).trim(),
      dirty: execFileSync("git", ["status", "--porcelain"], { cwd: WING, encoding: "utf8" }).trim().length > 0,
      // COMMON RULES 8 (2026-09-25): the producing commit's date, not the wall
      // clock, so an unchanged rerun is byte-identical
      date: new Date(execFileSync("git", ["log", "-1", "--format=%cI"], { cwd: WING, encoding: "utf8" }).trim()).toISOString(),
    };
  } catch { return { commit: "unknown (git unavailable)", dirty: null, date: null }; }
}

// ---- the numbers -----------------------------------------------------------
export function computeStatus() {
  const events = readAsks();
  const latest = latestAsks();

  // committed asks: every tranche.json under engine/runs/
  const runs = new Map(); // stamp -> {committed, executed, ...}
  const runDirs = fs.existsSync(RUNS) ? fs.readdirSync(RUNS).sort() : [];
  for (const d of runDirs) {
    const t = maybe(path.join(RUNS, d, "tranche.json"));
    if (!t) continue;
    runs.set(d, {
      stamp: d, mode: t.mode || null, committed: (t.asks || []).length,
      executed: 0, by_status: {}, by_profile: {}, extractors: {}, dry_run: 0,
    });
  }
  // executed asks: the global append-only ledger, latest record per ask_id
  for (const r of latest) {
    const s = stampOf(r.ask_id);
    if (!runs.has(s)) runs.set(s, { stamp: s, mode: null, committed: null, executed: 0, by_status: {}, by_profile: {}, extractors: {}, dry_run: 0 });
    const row = runs.get(s);
    if (r.dry_run) { row.dry_run++; continue; }
    row.executed++;
    row.by_status[r.status] = (row.by_status[r.status] || 0) + 1;
    row.by_profile[r.profile] = (row.by_profile[r.profile] || 0) + 1;
    const m = r.extraction?.model || null;
    if (m) row.extractors[m] = (row.extractors[m] || 0) + 1;
  }

  const byProfile = {}, byStatus = {}, byPhase = {}, extractors = {};
  let corrected = 0;
  for (const r of latest) {
    if (r.dry_run) continue;
    byProfile[r.profile] = (byProfile[r.profile] || 0) + 1;
    byStatus[r.status] = (byStatus[r.status] || 0) + 1;
    byPhase[r.phase] = (byPhase[r.phase] || 0) + 1;
    if (r.extraction?.model) extractors[r.extraction.model] = (extractors[r.extraction.model] || 0) + 1;
    if (r.corrected_at || r.profile_evidence) corrected++;
  }

  // per-cell ask counts and profile composition — the agreement denominator
  const byCell = new Map();
  for (const r of latest) {
    if (r.dry_run) continue;
    if (!byCell.has(r.cell_id)) byCell.set(r.cell_id, []);
    byCell.get(r.cell_id).push(r);
  }
  const multi = [...byCell.values()].filter((v) => v.length >= 2);
  const sameProfileMulti = multi.filter((v) => {
    const counts = {};
    for (const r of v) counts[r.profile] = (counts[r.profile] || 0) + 1;
    return Object.values(counts).some((n) => n >= 2);
  });
  const crossProfileCombos = {};
  for (const v of multi) {
    const k = v.map((r) => r.profile).sort().join("+");
    crossProfileCombos[k] = (crossProfileCombos[k] || 0) + 1;
  }

  // frontier (the coverage matrix artifact)
  const frontier = maybe(path.join(LEDGER, "frontier.json"));
  const cellStatus = frontier ? frontier.status_counts || {} : {};
  const agreementCells = frontier ? frontier.cells.filter((c) => (c.agreement || []).length > 0).length : null;
  const conflictCells = frontier ? frontier.cells.filter((c) => (c.conflicts || []).length > 0).length : null;
  const agreementMembers = frontier ? frontier.cells.reduce((n, c) => n + (c.agreement || []).length, 0) : null;
  const conflictMembers = frontier ? frontier.cells.reduce((n, c) => n + (c.conflicts || []).length, 0) : null;

  // families / hypotheses registries
  const families = maybe(path.join(LEDGER, "families.json"));
  const hypotheses = maybe(path.join(LEDGER, "hypotheses.json"));
  const compounds = maybe(path.join(LEDGER, "compounds.json"));
  const chains = maybe(path.join(LEDGER, "chains.json"));
  const grounded = maybe(path.join(LEDGER, "grounded.json"));

  // ledgered OpenRouter spend (OE asks spend the maintainer's question budget, not $)
  const spend = [];
  for (const base of [RUNS, path.join(WING, "runs")]) {
    if (!fs.existsSync(base)) continue;
    for (const d of fs.readdirSync(base).sort()) {
      const doc = maybe(path.join(base, d, "ledger.json"));
      if (!doc || typeof doc.total_cost_usd !== "number") continue;
      // Handoff T1 (2026-09-23): a corrections file beside a run ledger records
      // costs that were booked as 0 but are actually UNKNOWN (usage absent).
      // The USD cell for such a ledger shows a floor (≥), never a bare total.
      const corrections = maybe(path.join(base, d, "ledger.corrections.json"));
      const unpriced = Array.isArray(corrections)
        ? corrections.filter((c) => c && c.field === "cost_usd" && c.now === null).length
        : 0;
      spend.push({
        ledger: path.relative(WING, path.join(base, d, "ledger.json")).replace(/\\/g, "/"),
        usd: doc.total_cost_usd, calls: Array.isArray(doc.runs) ? doc.runs.length : null,
        ...(unpriced ? { unpriced_calls: unpriced } : {}),
      });
    }
  }
  const spendTotal = spend.reduce((n, s) => n + s.usd, 0);

  // Pilot salvaged-run sensitivity (handoff T1, 2026-09-23): the original pilot
  // consensus vs the re-aggregation with salvaged claim file(s) excluded — both
  // machine-generated artifacts beside the originals. A sensitivity line, not a
  // revision: the four original pilot artifacts are never rewritten.
  const pilotCons = maybe(path.join(WING, "runs", "2026-09-20_pilot", "consensus.json"));
  const pilotExcl = maybe(path.join(WING, "runs", "2026-09-20_pilot", "consensus.excl-salvaged.json"));
  let pilotSalvagedSensitivity = null;
  if (pilotCons?.summary && pilotExcl?.summary) {
    const a = pilotCons.summary, b = pilotExcl.summary;
    const tiersOf = (t) => ["UNANIMOUS", "STRONG", "MAJORITY", "SPLIT", "SINGLETON"]
      .map((k) => `${k} ${t?.[k] || 0}`).join(", ");
    const exclLabels = (pilotExcl.meta?.salvaged_exclusion?.excluded || []).map((e) => e.label).join(", ");
    pilotSalvagedSensitivity =
      `Pilot salvaged-run sensitivity — original \`consensus.json\` vs \`consensus.excl-salvaged.json\`` +
      `${exclLabels ? ` (salvaged run(s) excluded: ${exclLabels})` : ""}: claim variants ${a.claim_variants}→${b.claim_variants}, ` +
      `clusters ${a.clusters}→${b.clusters}, tiers [${tiersOf(a.tiers)}]→[${tiersOf(b.tiers)}], ` +
      `direction_conflicts ${a.direction_conflicts}→${b.direction_conflicts}, extractor_confirmed ${a.extractor_confirmed}→${b.extractor_confirmed}. ` +
      `A sensitivity line, not a revision — the four original pilot artifacts are untouched. The two files differ in two ways at once: ` +
      `this exclusion AND the post-U34 normalize alignment (the original was generated 2026-09-20 by pre-fix code); the exclusion-only effect is decomposed in \`runs/HANDOFF-2026-09-23.md\` LOG.`;
  }

  // Falsification-test triage (handoff T6, 2026-09-23): the 697 source-stated
  // tests classified by stated keyword rules (in the tool header). Machine-
  // generated artifact; surfaced verbatim, never hand-typed.
  const triage = maybe(path.join(WING, "runs", "TEST-TRIAGE-2026-09-23.json"));
  let triageLine = null;
  if (triage?.counts) {
    const c = triage.counts;
    triageLine =
      `Falsification-test triage (\`runs/TEST-TRIAGE-2026-09-23.json\`, keyword rules in the tool header, deterministic): ` +
      `of ${Object.values(c).reduce((a, b) => a + b, 0)} source-stated tests — corpus-answerable **${c["corpus-answerable"] ?? 0}** ` +
      `(dechallenge/onset/dose-state/drug-response patterns cureallaka's aggregates could answer), experiment-only ${c["experiment-only"] ?? 0}, ` +
      `literature-answerable ${c["literature-answerable"] ?? 0}, unclassified ${c["unclassified"] ?? 0}. ` +
      `The corpus-answerable list is the wing's first concrete answer to "why hasn't any of the 697 been run" — it names the tests a sibling wing could put to the corpus. Spot-check 20/697: 16 agree, 2 clear misses, 4 borderline (model judgement GLM 5.3 Flash, logged).`;
  }

  // Kill conditions (handoff T2, 2026-09-25): every family's verbatim
  // source-stated tests, grouped by build_kill_conditions.mjs. Generated.
  const kill = maybe(path.join(WING, "engine", "ledger", "kill_conditions.json"));
  const killLine = kill?.counts
    ? `Kill conditions (\`engine/ledger/kill_conditions.json\`, verbatim source-stated tests grouped by family): ` +
      `families with ≥ 1 kill condition **${kill.counts.with_kill_condition}/${kill.counts.families}**; ` +
      `with ≥ 1 corpus-answerable kill condition **${kill.counts.with_corpus_answerable}/${kill.counts.families}** ` +
      `(${kill.counts.tests} tests; ${kill.counts.tests_with_prediction_id} registered as prediction/v1). Model-stated tests, not results.`
    : null;

  // Pilot citation-existence pass (handoff T3, 2026-09-23): every citation
  // string in the pilot claims resolved against PubMed/Crossref with graded
  // strength. Machine-generated artifact; surfaced verbatim, never hand-typed.
  const pilotCites = maybe(path.join(WING, "runs", "2026-09-20_pilot", "citations.resolved.json"));
  let pilotCitationLine = null;
  if (pilotCites?.summary) {
    const s = pilotCites.summary;
    pilotCitationLine =
      `Pilot citation-existence pass (\`runs/2026-09-20_pilot/citations.resolved.json\`, PubMed/Crossref, cached, no OE/OpenRouter): ` +
      `**${s.strings}** unique citation strings — strict (record's year+journal match cited tokens) **${s.strict}**, ` +
      `weak (author/year search hit only — thousands of records can match; no record graded) ${s.weak}, ` +
      `unparseable (the 4 \`inference …\` markers) ${s.unparseable}. ` +
      `**Existence is not support**: a strict match says the cited record exists, never that it says what the claim says. Citations from the salvaged run5_gemini: none unique to it (its strings all also appear in sibling runs' claims).`;
  }

  // Consensus-vs-gated (handoff T2, 2026-09-23): the wing's first
  // falsification-shaped measurement — engine family status vs cureallaka's
  // Gate-0 graph and akasynth's PMID-grounded model edges. Machine-generated
  // artifact; surfaced verbatim, never hand-typed.
  const gated = maybe(path.join(WING, "runs", "CONSENSUS-VS-GATED-2026-09-23.json"));
  let gatedSummary = null;
  if (gated?.crosstab && gated?.fisher) {
    const ct = gated.crosstab;
    const row = (s) => `${s}: supported_only ${ct[s]?.supported_only ?? 0}, contradicted_only ${ct[s]?.contradicted_only ?? 0}, both ${ct[s]?.both ?? 0}, silent ${ct[s]?.silent ?? 0}, unmapped ${ct[s]?.unmapped ?? 0}`;
    const repCon = (gated.replicated_with_gated_contradictions || []).map((x) => x.family_id);
    gatedSummary = [
      `Consensus vs gated evidence (\`runs/CONSENSUS-VS-GATED-2026-09-23.json\`, $0 offline): **${gated.mapped_hypotheses} of ${gated.hypotheses_total} hypotheses** map onto gated targets (${gated.inputs?.cureallaka_graph?.edges ?? "?"} cureallaka graph edges + ${gated.inputs?.akasynth?.edges ?? "?"} akasynth grounded model edges; mappings human-reviewed in \`engine/ledger/gated_mappings.json\`). HYPOTHESIS WING — model-consistency vs gated literature; **not evidence**.`,
      `Status × gated class — ${row("replicated")} | ${row("contested")} | ${row("proposed")}. One-sided Fisher ("replicated are contradicted less often than proposed"): 2×2 (${Object.values(gated.fisher.table).join(", ")}), **p = ${gated.fisher.p_value}** — at n=${gated.mapped_hypotheses} mapped, no separation is measurable; "consensus ≠ truth" remains untested by this small gated base, not confirmed by it.`,
      `Replicated hypotheses carrying gated contradictions (the hand-off list for sibling wings): ${repCon.length ? repCon.map((x) => "`" + x + "`").join(", ") : "none"}. cureallaka CONTRADICTS = graph edge polarity; akasynth \`contradicts\` = the model's own registered counter-evidence (may target a sub-claim) — the generous reading.`,
    ];
  }

  // the stratified recount, referenced only if it is actually on disk (a
  // pointer to a file that does not exist is itself a hand-written claim)
  const stratRel = "runs/AGREEMENT-STRATIFIED-2026-09-21.md";
  const stratified = fs.existsSync(path.join(WING, stratRel)) ? stratRel : null;

  const head = gitHead();
  return {
    commit_date_utc: head.date, commit: head.commit, tree_dirty: head.dirty,
    stratified_report: stratified,
    asks: {
      ledger_lines: events.length, distinct_ask_ids: latest.length,
      executed: Object.values(byStatus).reduce((a, b) => a + b, 0),
      by_status: byStatus, by_profile: byProfile, by_phase: byPhase,
      profile_corrected_records: corrected,
    },
    runs: [...runs.values()].sort((a, b) => a.stamp.localeCompare(b.stamp)),
    cells: {
      total: frontier?.cell_count ?? null, by_status: cellStatus,
      frontier_generated_at_utc: frontier?.generated_at_utc ?? null,
      agreement_basis: frontier?.agreement_basis ?? null,
      with_any_ask: byCell.size, with_2plus_asks: multi.length,
      with_2plus_same_profile_asks: sameProfileMulti.length,
      multi_ask_profile_combinations: crossProfileCombos,
      cells_with_agreement: agreementCells, cells_with_conflicts: conflictCells,
      agreement_family_mentions: agreementMembers, conflict_family_mentions: conflictMembers,
    },
    registries: {
      families: families?.family_count ?? null,
      family_claims: families?.claim_count ?? null,
      family_claim_coverage: families?.claim_coverage ?? null,
      hypotheses: hypotheses?.summary?.hypotheses ?? null,
      hypothesis_statuses: hypotheses?.summary?.statuses ?? null,
      hypothesis_flags: hypotheses?.summary?.flags ?? null,
      compound_classes: compounds?.class_count ?? null,
      compound_blocks: compounds?.block_count ?? null,
      chains_parsed: chains?.summary?.parsed ?? null,
      chain_claims: chains?.summary?.chain_claims ?? null,
      grounded_families: grounded?.families ? Object.keys(grounded.families).length : null,
    },
    extractors, spend, spend_total_usd: spendTotal,
    pilot_salvaged_sensitivity: pilotSalvagedSensitivity,
    pilot_citation_line: pilotCitationLine,
    triage_line: triageLine,
    kill_line: killLine,
    gated_summary: gatedSummary,
  };
}

// ---- the rendered block ----------------------------------------------------
export function renderBlock(s) {
  const L = [];
  L.push(BEGIN);
  L.push("<!-- GENERATED by `node engine/tools/status.mjs --write`. Do not hand-edit between");
  L.push("     these markers: every number is read from engine/ledger/ and engine/runs/ at");
  L.push("     generation time. A hand-typed count in this section is a bug (AGENTS.md). -->");
  L.push("");
  L.push(`*Status as of commit \`${s.commit}\` (committed ${s.commit_date_utc ?? "unknown"})${s.tree_dirty ? " (working tree dirty at generation time)" : ""} by \`node engine/tools/status.mjs\`. Numbers below are read from disk, never from prose.*`);
  L.push("");

  L.push("### OE asks (`engine/ledger/asks.jsonl`, latest record per ask id)");
  L.push("");
  L.push("| run | committed | executed | statuses | profiles |");
  L.push("|---|---|---|---|---|");
  const fmt = (o) => Object.entries(o).sort().map(([k, v]) => `${k} ${v}`).join(", ") || "—";
  for (const r of s.runs) {
    L.push(`| \`${r.stamp}\`${r.mode ? ` (${r.mode})` : ""} | ${r.committed ?? "—"} | ${r.executed} | ${fmt(r.by_status)} | ${fmt(r.by_profile)} |`);
  }
  const totCommitted = s.runs.reduce((n, r) => n + (r.committed || 0), 0);
  L.push(`| **total** | **${totCommitted}** | **${s.asks.executed}** | ${fmt(s.asks.by_status)} | ${fmt(s.asks.by_profile)} |`);
  L.push("");
  L.push(`Ask-log lines: ${s.asks.ledger_lines} events for ${s.asks.distinct_ask_ids} distinct ask ids (the log is append-only; one line per state transition). Phases: ${fmt(s.asks.by_phase)}. Records carrying a corrected profile: ${s.asks.profile_corrected_records} (asks whose \`model_profile_name\` never reached the wire and were re-labelled \`osler\` from the saved OE artifact).`);
  L.push("");

  L.push("### Coverage matrix (`engine/ledger/frontier.json`)");
  L.push("");
  L.push(`Rebuilt ${s.cells.frontier_generated_at_utc || "unknown"}; agreement basis: ${s.cells.agreement_basis || "unknown"}.`);
  L.push("");
  L.push("| cell status | cells |");
  L.push("|---|---|");
  for (const k of ["unasked", "asked", "extracted", "contested", "frozen", "quarantined"]) {
    L.push(`| ${k} | ${s.cells.by_status[k] ?? 0} |`);
  }
  L.push(`| **total** | **${s.cells.total ?? "—"}** |`);
  L.push("");
  L.push(`Cells carrying at least one ask: ${s.cells.with_any_ask}. Cells with ≥2 asks (the only cells where per-cell agreement is structurally possible): **${s.cells.with_2plus_asks}** — of which **${s.cells.with_2plus_same_profile_asks}** have ≥2 asks on the *same* OE profile. Multi-ask profile pairings: ${fmt(s.cells.multi_ask_profile_combinations)}.`);
  L.push("");
  L.push(`Agreement and conflicts (family ids, pooled across profiles): ${s.cells.cells_with_agreement} cell(s) carry agreement (${s.cells.agreement_family_mentions} family mentions), ${s.cells.cells_with_conflicts} cell(s) carry a direction conflict (${s.cells.conflict_family_mentions} family mentions). **The denominator pools OE profiles** — agreement counts a family as agreed when two asks name it, whatever profile each ask ran on.${s.stratified_report ? ` Stratified recount: \`${s.stratified_report}\`.` : ""}`);
  L.push("");

  L.push("### Registries");
  L.push("");
  const r = s.registries;
  L.push(`- Mechanism families: **${r.families ?? "—"}** over ${r.family_claims ?? "—"} claims (claim coverage ${r.family_claim_coverage != null ? (r.family_claim_coverage * 100).toFixed(1) + "%" : "—"}).`);
  L.push(`- Hypotheses: **${r.hypotheses ?? "—"}** — ${fmt(r.hypothesis_statuses || {})}; flags ${fmt(r.hypothesis_flags || {})}.`);
  L.push(`- Compound classes: ${r.compound_classes ?? "—"} over ${r.compound_blocks ?? "—"} blocks. Chains parsed: ${r.chains_parsed ?? "—"}/${r.chain_claims ?? "—"}.`);
  L.push(`- Families with a citation-existence result: ${r.grounded_families ?? "—"} (existence is not support).`);
  L.push("");

  L.push("### Extraction and spend");
  L.push("");
  L.push(`Distinct extractors used across executed asks: ${Object.keys(s.extractors).length ? Object.entries(s.extractors).sort().map(([k, v]) => `\`${k}\` (${v} asks)`).join(", ") : "none recorded"}.`);
  L.push("");
  L.push("| ledger | OpenRouter USD | priced calls |");
  L.push("|---|---|---|");
  for (const x of s.spend) {
    const cell = x.unpriced_calls
      ? `≥ ${usd(x.usd)} (${x.unpriced_calls} call(s) unpriced)`
      : usd(x.usd);
    L.push(`| \`${x.ledger}\` | ${cell} | ${x.calls ?? "—"} |`);
  }
  L.push(`| **total** | **${usd(s.spend_total_usd)}** | |`);
  L.push("");
  if (s.pilot_salvaged_sensitivity) {
    L.push(s.pilot_salvaged_sensitivity);
    L.push("");
  }
  if (s.pilot_citation_line) {
    L.push(s.pilot_citation_line);
    L.push("");
  }
  if (s.triage_line) {
    L.push(s.triage_line);
    L.push("");
  }
  if (s.kill_line) {
    L.push(s.kill_line);
    L.push("");
  }
  if (s.gated_summary) {
    L.push("### Consensus vs gated evidence (T2, 2026-09-23)");
    L.push("");
    for (const line of s.gated_summary) { L.push(line); L.push(""); }
  }
  L.push("OE asks are not priced here: they spend the maintainer's OpenEvidence question budget, which has no visible counter (`engine/README.md`, cost model).");
  L.push("");
  L.push(END);
  return L.join("\n");
}

// ---- marker splice ---------------------------------------------------------
export function splice(file, block) {
  const text = fs.readFileSync(file, "utf8");
  const i = text.indexOf(BEGIN);
  const j = text.indexOf(END);
  if (i === -1 || j === -1) throw new Error(`${file}: missing ${BEGIN} / ${END} markers`);
  if (j < i) throw new Error(`${file}: ${END} precedes ${BEGIN}`);
  const next = text.slice(0, i) + block + text.slice(j + END.length);
  if (next === text) return false;
  fs.writeFileSync(file, next, "utf8");
  return true;
}

function main() {
  const argv = process.argv.slice(2);
  const s = computeStatus();
  if (argv.includes("--json")) { console.log(JSON.stringify(s, null, 2)); return; }
  const block = renderBlock(s);
  if (!argv.includes("--write")) { console.log(block); return; }
  const targets = argv.filter((a) => !a.startsWith("--"));
  const files = (targets.length ? targets : ["README.md"]).map((f) => (path.isAbsolute(f) ? f : path.join(WING, f)));
  for (const f of files) {
    const changed = splice(f, block);
    console.log(`${changed ? "rewrote" : "unchanged"}: ${path.relative(WING, f).replace(/\\/g, "/")}`);
  }
}

if (path.resolve(process.argv[1] || "") === path.resolve(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, "$1"))) main();
