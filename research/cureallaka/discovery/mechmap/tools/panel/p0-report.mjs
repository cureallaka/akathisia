// p0-report.mjs -- the P0 completion metrics and the generated block of runs/P0/REPORT.md (HANDOFF-2026-10-04 T7 s2).
// Generated, never typed (rule 8): every number comes from a committed artifact; no wall-clock time.
// "Before anchors" counts come from the C-fact file at the brief's base commit dbf109d; the router-ledger
// delta is measured from the brief's first commit f7bab28 (both read with git show, pinned).
//   node discovery/mechmap/tools/panel/p0-report.mjs          # write runs/P0/metrics.json and the REPORT.md block
//   node discovery/mechmap/tools/panel/p0-report.mjs --check  # exit 1 if either is stale
import fs from "node:fs";
import path from "node:path";
import { execFileSync } from "node:child_process";
import { ROOT, MM, REGISTRY, RUNS, readJSON, readJSONL } from "./lib.mjs";

const BASE = "dbf109d", FIRST = "f7bab28", DAY1_END = "54bdd4b";
const rel = (p) => path.relative(ROOT, p).replace(/\\/g, "/");
const gitShow = (sha, p) => execFileSync("git", ["show", `${sha}:${p}`], { cwd: ROOT, encoding: "utf8", maxBuffer: 64 << 20 });
const r4 = (x) => Math.round(x * 1e4) / 1e4;
const tally = (arr, f) => arr.reduce((o, x) => { const k = f(x); o[k] = (o[k] ?? 0) + 1; return o; }, {});
const sortObj = (o) => Object.fromEntries(Object.entries(o).sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0)));
const CUTS = ["2006-01-01", "2011-01-01", "2016-01-01"];
const runRows = (name) => readJSONL(path.join(RUNS, name, "verdicts.jsonl"));
const panelStats = (rows) => ({
  rows: rows.length, final_states: sortObj(tally(rows, (r) => r.final_state)), arbiter_called: rows.filter((r) => r.arbiter_called).length,
  j1_filtered: rows.filter((r) => r.j1?.filtered).length, j2_filtered: rows.filter((r) => r.j2?.filtered).length,
  quote_invalid_any_seat: rows.filter((r) => r.j1?.quote_invalid || r.j2?.quote_invalid || r.arbiter?.quote_invalid).length,
  unparseable_any_judge: rows.filter((r) => r.j1?.unparseable || r.j2?.unparseable).length,
});
const roleCounts = (facts) => Object.fromEntries(CUTS.map((c) => [c, sortObj(tally(facts, (f) => f.time_slices[c].role))]));

function build() {
  const seats = readJSON(path.join(REGISTRY, "seats-v1.json"));
  const gate = readJSON(path.join(RUNS, "seatcal", "metrics.json"));
  const bridge = readJSON(path.join(REGISTRY, "bridge-v1.json"));
  const mappings = bridge.c_terms.flatMap((ct) => Object.entries(ct.mappings).sort().map(([mk, m]) => ({ c_term: ct.c_term, mapping: mk, construct: m.construct,
    sources: Array.isArray(m.sources) ? m.sources.length : m.sources, review: m.review, unusable: !!m.unusable })));
  const endpoints = bridge.separability_endpoints.map((e) => ({ construct: e.construct, gate: e.for_gate, sources: Array.isArray(e.sources) ? e.sources.length : e.sources }));
  const factsAfter = readJSONL(path.join(REGISTRY, "c-facts-v1.jsonl"));
  const factsBefore = gitShow(BASE, "discovery/mechmap/registry/c-facts-v1.jsonl").split(/\r?\n/).filter((l) => l.trim()).map((l) => JSON.parse(l));
  const anchors = readJSONL(path.join(REGISTRY, "c-anchors-v1.jsonl"));
  const role = new Map(factsAfter.map((f) => [f.fact_id, f.role_full_run]));
  const newd = readJSONL(path.join(REGISTRY, "newdrugs-v1.jsonl"));
  const agg = readJSON(path.join(RUNS, "newdrugs", "aggregates.json")).drugs;
  const universe = readJSON(path.join(REGISTRY, "drug-universe-v1.json"));
  const ctl = readJSON(path.join(REGISTRY, "controls-v1.json")).cause_side;
  const drugs = readJSON(path.join(RUNS, "engagement", "drugs.json")).drugs;
  const aff = readJSONL(path.join(REGISTRY, "affinity-v1.jsonl"));
  const occ = readJSONL(path.join(REGISTRY, "occupancy-sources-v1.jsonl"));
  const eng = readJSON(path.join(REGISTRY, "engagement-sources-v1.json"));
  const seatLedger = readJSON(path.join(RUNS, "ledger.json"));
  // The router's ledger is per UTC day. Day 1 (2026-10-04): from this brief's first commit FIRST to DAY1_END, the
  // last commit before the router's day rolled over; later days: the whole day's file (this session's calls).
  const routerNow = readJSON(path.join(ROOT, "swarm", "ledger.json"));
  const routerFirst = JSON.parse(gitShow(FIRST, "swarm/ledger.json")), routerDay1End = JSON.parse(gitShow(DAY1_END, "swarm/ledger.json"));
  const zero = { requests: 0, costUsd: 0 };
  const diff = (a, b) => Object.fromEntries(Object.keys(a.tiers).sort().map((t) => [t, { requests: a.tiers[t].requests - (b?.tiers[t] ?? zero).requests,
    cost_usd_router_prices: r4(a.tiers[t].costUsd - (b?.tiers[t] ?? zero).costUsd) }]));
  const routerDays = routerNow.day === routerFirst.day ? { [routerNow.day]: diff(routerNow, routerFirst) }
    : { [routerFirst.day]: diff(routerDay1End, routerFirst), [routerNow.day]: diff(routerNow, routerNow.day === routerDay1End.day ? routerDay1End : null) };
  const routerDelta = {};
  for (const day of Object.values(routerDays)) for (const [t, x] of Object.entries(day)) {
    const d = (routerDelta[t] ??= { requests: 0, cost_usd_router_prices: 0 });
    d.requests += x.requests; d.cost_usd_router_prices = r4(d.cost_usd_router_prices + x.cost_usd_router_prices);
  }
  const amendGate = readJSON(path.join(RUNS, "seatcal-a1", "metrics.json"));
  const amendGate2 = readJSON(path.join(RUNS, "seatcal-a2", "metrics.json"));
  const audit = readJSONL(path.join(RUNS, "seatcal", "audit-v1.jsonl"));
  const labelRoute = readJSONL(path.join(REGISTRY, "newdrugs-label-v1.jsonl"));
  const labelSources = readJSONL(path.join(REGISTRY, "label-sources-v1.jsonl"));
  const review = readJSON(path.join(REGISTRY, "review-p0-2026-10-04.json"));
  const lic = readJSON(path.join(REGISTRY, "licences-v1.json")).sources.filter((x) => /INDRA DB|Complex Portal/.test(x.source)).map((x) => ({ source: x.source, verified: x.verified }));
  const regs = Object.fromEntries(["SEATCAL", "SEATCAL-A1", "SEATCAL-A2", "P0PANEL", "P0PANEL-L", "P0"].map((st) => {
    const f = path.join(REGISTRY, `REGISTRATION-${st}.json`);
    if (!fs.existsSync(f)) return [st, { state: st === "P0" ? "NOT REGISTERED: T7 s1 BLOCKED, waiting for G0 v3 discovery/schema/g0/v3/staged/tf.jsonl" : "MISSING" }];
    const r = readJSON(f);
    return [st, { state: "COMMITTED", files: Object.keys(r.files).length, registered_at_head: r.registered_at_head.slice(0, 7) }];
  }));
  const phases = Object.fromEntries(Object.entries(seatLedger.phases).sort().map(([k, p]) => [k, { calls: p.calls, cost_usd_seat_prices: r4(p.costUsd),
    openrouter_reported_usd: r4(p.openrouter_cost_usd ?? 0), void_calls: p.void_calls ?? 0,
    by_seat: Object.fromEntries(Object.entries(p.by_seat).sort().map(([s, x]) => [s, { calls: x.calls, cost_usd: r4(x.costUsd) }])) }]));
  return {
    schema: "mechmap/p0-metrics/v1",
    sources: { gate: "runs/P0/seatcal/metrics.json", gate_amendment_1: "runs/P0/seatcal-a1/metrics.json", review: "registry/review-p0-2026-10-04.json", c_facts_before_anchors: `${BASE}:discovery/mechmap/registry/c-facts-v1.jsonl`, router_ledger_baseline: `${FIRST}:swarm/ledger.json`, router_ledger_day1_end: `${DAY1_END}:swarm/ledger.json` },
    gate: {
      registered_arbiter: seats.seats.arbiter.model, order: gate.order, bars: gate.bars,
      candidates: Object.fromEntries(Object.entries(gate.candidates).map(([m, c]) => [m, c.verdict === "NOT_RUN" ? { verdict: "NOT_RUN" } : {
        TF1: c.TF1, TF2: c.TF2, per_type_caught: c.per_type_caught, final_states: c.final_states, run_status: c.run_status,
        spend_seat_ledger_usd: c.spend_usd.seat_ledger, void_calls: c.spend_usd.void_calls, verdict: c.verdict }])),
      amendment_1: { file: "registry/seatcal-amendment-1.json", metrics: "runs/P0/seatcal-a1/metrics.json", registered_arbiter: amendGate.registered_arbiter,
        candidates: Object.fromEntries(Object.entries(amendGate.candidates).map(([m, c]) => [m, { source: c.source, TF1: c.TF1, TF2: c.TF2,
          per_type_caught: c.per_type_caught, final_states: c.final_states, run_status: c.run_status, spend_seat_ledger_usd: c.spend_usd?.seat_ledger,
          void_calls: c.spend_usd?.void_calls, verdict: c.verdict }])) },
      amendment_2: { file: "registry/seatcal-amendment-2.json", metrics: "runs/P0/seatcal-a2/metrics.json", registered_arbiter: amendGate2.registered_arbiter,
        audit: { items: audit.length, by_set_decision: sortObj(tally(audit, (r) => `${r.set}:${r.decision}`)), by_reason: sortObj(tally(audit.filter((r) => r.decision === "EXCLUDE"), (r) => r.reason)) },
        candidates: Object.fromEntries(Object.entries(amendGate2.candidates).map(([k, c]) => [k, c.verdict === "NOT_RUN" ? { verdict: "NOT_RUN" } : { TF1: c.TF1, TF2: c.TF2,
          per_type: c.per_type, final_states: c.final_states, run_status: c.run_status, spend_seat_ledger_usd: c.spend_usd?.seat_ledger, verdict: c.verdict }])),
        sensitivity: amendGate2.sensitivity_earlier_runs_rescored },
    },
    review: { file: "registry/review-p0-2026-10-04.json", authority: "performed by Claude Opus 5.5, a model, not a human",
      bridge: review.bridge_unusable_rows.map((r) => ({ row: `${r.c_term} ${r.mapping}`, construct: r.construct, decision: r.decision })),
      new_drug_mixed: { decision: review.new_drug_mixed_verdicts.decision, drugs: newd.filter((d) => d.verdict === "MIXED").length },
      cause_side_controls: review.cause_side_controls.map((c) => ({ chembl: c.chembl, label: c.label, decision: c.decision })),
      controls_after_review: review.cause_side_controls_after_review.length,
      j2_substitute_seat: review.j2_substitute_seat.decision, box_H1: "unticked" },
    licences: lic,
    bridge: {
      constructs: mappings.length + endpoints.length,
      constructs_with_sources: [...mappings, ...endpoints].filter((x) => typeof x.sources === "number").length,
      searched_not_found: [...mappings, ...endpoints].filter((x) => x.sources === "SEARCHED_NOT_FOUND").map((x) => x.construct),
      mappings: mappings.length, review_states: sortObj(tally(mappings, (m) => m.review)),
      unusable: mappings.filter((m) => m.unusable).map((m) => `${m.c_term}/${m.mapping}`),
      mapping_rows: mappings, endpoint_rows: endpoints,
      construct_source_panel: panelStats(runRows("bridge-sources")), mapping_review_panel: panelStats(runRows("bridge-review")),
      replacement_panels: { construct_source: panelStats(runRows("bridge-sources-r1")), mapping_review: panelStats(runRows("bridge-review-r1")) },
    },
    anchors: {
      facts: anchors.length, states: sortObj(tally(anchors, (a) => a.panel_state)),
      by_role: sortObj(tally(anchors, (a) => `${role.get(a.fact_id)}:${a.panel_state}`)),
      panel: panelStats(runRows("anchors")),
      per_cutoff_before_anchors: roleCounts(factsBefore), per_cutoff_after_anchors: roleCounts(factsAfter),
      held_out_after: Object.fromEntries(CUTS.map((c) => [c, factsAfter.filter((f) => f.time_slices[c].role === "HELD_OUT").map((f) => f.perturbation.label).sort()])),
    },
    new_drugs: {
      universe: universe.drugs.length, chembl_release: universe.chembl_release,
      no_trial_record: Object.values(agg).filter((a) => a.first_trial === "NO_TRIAL_RECORD").length,
      new_per_cutoff: Object.fromEntries(CUTS.map((c) => [c, newd.filter((d) => d.new_for.includes(c)).length])),
      verdicts: sortObj(tally(newd, (d) => d.verdict)),
      mixed_without_cleared_paper: newd.filter((d) => d.verdict === "MIXED" && !d.evidence.some((e) => e.panel_state === "CLEARED")).length,
      list: newd.map((d) => ({ chembl: d.chembl, label: d.label, first_trial: d.first_trial, new_for: d.new_for, verdict: d.verdict,
        cleared_papers: d.evidence.filter((e) => e.panel_state === "CLEARED").length, papers: d.evidence.length })),
      incidence_panel: panelStats(runRows("incidence")),
      label_route: { file: "registry/newdrugs-label-v1.jsonl", drugs: labelRoute.length, label_verdicts: sortObj(tally(labelRoute, (l) => l.label_verdict)),
        reasons: sortObj(tally(labelRoute, (l) => l.reason)), after_label: sortObj(tally(labelRoute, (l) => l.verdict_after_label)),
        resolved: labelRoute.filter((l) => l.label_verdict !== "UNRESOLVED").map((l) => ({ chembl: l.chembl, label: l.label, label_verdict: l.label_verdict })),
        panel: panelStats(runRows("label-incidence")) },
      all_universe_aggregates: sortObj(tally(Object.values(agg), (a) => a.verdict)),
    },
    controls: { cause_side: ctl.drugs.map((d) => ({ chembl: d.chembl, label: d.label, first_trial: d.first_trial, evidence_pmids: d.evidence_pmids.length })),
      treatment_side_facts: factsAfter.filter((f) => f.role_full_run === "CONTROL_TREAT_NULL").length },
    engagement: {
      drugs: drugs.length, drugs_by_role: sortObj(tally(drugs.flatMap((d) => [...new Set(d.roles.map((r) => r.split(":")[0]))]), (r) => r)),
      affinity_lines: aff.length, drugs_with_affinity: new Set(aff.map((a) => a.chembl)).size,
      occupancy_papers: occ.length, occupancy_cleared: occ.filter((o) => o.panel_state === "CLEARED").length,
      drugs_with_cleared_occupancy_source: new Set(occ.filter((o) => o.panel_state === "CLEARED").map((o) => o.chembl)).size,
      occupancy_panel: panelStats(runRows("occupancy")),
      label_sources: typeof eng.p0_sources?.label_sources === "string" ? eng.p0_sources.label_sources : `${labelSources.length} drugs with a US label (registry/label-sources-v1.jsonl)`,
    },
    spend: { seat_ledger: phases,
      tasks_cap_usd: 35, seatcal_caps_usd: seats.calibration.spend_cap_usd,
      router_ledger_delta_since_first_commit: { days: routerDays, tiers: routerDelta, day1_end_commit: DAY1_END,
        note: "router prices its frontier tier at Astra's $10/$50 and counts every caller of swarm/router.mjs on each UTC day; the seat ledger is the authority for box A2" } },
    registrations: regs,
  };
}

const cell = (v) => (v == null ? "—" : Array.isArray(v) ? (v.length ? v.join(", ") : "—") : typeof v === "object" ? JSON.stringify(v) : String(v));
const table = (head, rows) => [`| ${head.join(" | ")} |`, `|${head.map(() => "---").join("|")}|`, ...rows.map((r) => `| ${r.map(cell).join(" | ")} |`)].join("\n");

function render(m) {
  const g = m.gate, b = m.bridge, a = m.anchors, n = m.new_drugs, e = m.engagement, s = m.spend;
  const out = [];
  out.push("### Arbiter-seat gate (P5)", "", table(["Candidate", "TF1", "TF2", "DIR", "ENT", "REL", "POL", "Final states", "Run", "Spend (seat ledger, USD)", "Verdict"],
    Object.entries(g.candidates).map(([k, c]) => [k, c.TF1, c.TF2, c.per_type_caught?.DIR, c.per_type_caught?.ENT, c.per_type_caught?.REL, c.per_type_caught?.POL,
      c.final_states, c.run_status, c.spend_seat_ledger_usd, c.verdict])), "", `Bars: TF1 ≥ ${g.bars.TF1_pos_faithful_min}, TF2 ≥ ${g.bars.TF2_neg_not_faithful_min}, each type ≥ ${g.bars.per_type_caught_min_of_6} of 6.`, "",
    "Re-run under amendment 1 (served check priced for cache reads and writes; owner, 2026-10-04):"…"",
    table(["Candidate", "Source", "TF1", "TF2", "DIR", "ENT", "REL", "POL", "Final states", "Run", "Spend (seat ledger, USD)", "Verdict"],
      Object.entries(g.amendment_1.candidates).map(([k, c]) => [k, c.source, c.TF1, c.TF2, c.per_type_caught?.DIR, c.per_type_caught?.ENT, c.per_type_caught?.REL, c.per_type_caught?.POL,
        c.final_states, c.run_status, c.spend_seat_ledger_usd, c.verdict])), "", `Amendment 1 result: \`${g.amendment_1.registered_arbiter}\`.`, "",
    `Amendment 2 (maintainer-delegated): audit of all ${g.amendment_2.audit.items} items, ${cell(g.amendment_2.audit.by_set_decision)}; excluded by reason ${cell(g.amendment_2.audit.by_reason)}. Fresh runs on the kept items:`, "",
    table(["Candidate", "TF1", "TF2", "DIR", "ENT", "REL", "POL", "Final states", "Run", "Spend (seat ledger, USD)", "Verdict"],
      Object.entries(g.amendment_2.candidates).map(([k, c]) => [k, c.TF1, c.TF2, c.per_type ? `${c.per_type.DIR.caught}/${c.per_type.DIR.of}` : null, c.per_type ? `${c.per_type.ENT.caught}/${c.per_type.ENT.of}` : null,
        c.per_type ? `${c.per_type.REL.caught}/${c.per_type.REL.of}` : null, c.per_type ? `${c.per_type.POL.caught}/${c.per_type.POL.of}` : null, c.final_states, c.run_status, c.spend_seat_ledger_usd, c.verdict])), "",
    `Sensitivity (earlier complete runs re-scored on the kept items; not used): ${Object.entries(g.amendment_2.sensitivity).map(([k, v]) => `${k} TF1 ${v.TF1}, TF2 ${v.TF2}, ${v.verdict_if_scored}`).join("; ")}.`, "",
    `Registered arbiter: \`${g.registered_arbiter}\` (bars for amendment 2: TF1 ≥ 0.8, TF2 ≥ 0.9, each type ≥ 2/3 of its kept items).`, "");
  out.push("### Bridge (P6)", "", table(["C-term / mapping", "Construct", "Sources", "Review", "Unusable"],
    b.mapping_rows.map((r) => [`${r.c_term} ${r.mapping}`, r.construct, r.sources, r.review, r.unusable ? "yes" : "no"])), "",
    table(["Separability endpoint", "Gate", "Sources"], b.endpoint_rows.map((r) => [r.construct, r.gate, r.sources])), "",
    table(["Panel", "Rows", "Final states", "Arbiter calls", "J2 filtered", "Quote-invalid"], [
      ["construct-source", b.construct_source_panel.rows, b.construct_source_panel.final_states, b.construct_source_panel.arbiter_called, b.construct_source_panel.j2_filtered, b.construct_source_panel.quote_invalid_any_seat],
      ["mapping-review", b.mapping_review_panel.rows, b.mapping_review_panel.final_states, b.mapping_review_panel.arbiter_called, b.mapping_review_panel.j2_filtered, b.mapping_review_panel.quote_invalid_any_seat]]), "");
  out.push("### Anchors and held-out facts (P7)", "", `Anchor lines: ${a.facts} (${cell(a.states)}); by role: ${cell(a.by_role)}.`, "",
    table(["Cutoff", "Before anchors", "After anchors", "Held out after"], Object.keys(a.per_cutoff_after_anchors).map((c) => [c, a.per_cutoff_before_anchors[c], a.per_cutoff_after_anchors[c], a.held_out_after[c]])), "");
  out.push("### New drugs (P8) and cause-side controls (P9)", "", `Universe: ${n.universe} drugs (${n.chembl_release}); no trial record: ${n.no_trial_record}. New per cutoff: ${cell(n.new_per_cutoff)}. Verdicts: ${cell(n.verdicts)}; MIXED with no CLEARED paper: ${n.mixed_without_cleared_paper}.`, "",
    table(["ChEMBL", "Drug", "First trial", "New for", "CLEARED / papers", "Verdict"], n.list.map((d) => [d.chembl, d.label, d.first_trial, d.new_for, `${d.cleared_papers} / ${d.papers}`, d.verdict])), "",
    table(["Cause-side control", "Drug", "First trial", "Evidence PMIDs"], m.controls.cause_side.map((d) => [d.chembl, d.label, d.first_trial, d.evidence_pmids])), "",
    `Treatment-side controls (C facts, CONTROL_TREAT_NULL): ${m.controls.treatment_side_facts}. Incidence panel: ${cell(n.incidence_panel.final_states)}, arbiter calls ${n.incidence_panel.arbiter_called}, J2 filtered ${n.incidence_panel.j2_filtered}.`, "",
    `Label route for MIXED new drugs (box H1, registry/newdrugs-label-a1.json): ${n.label_route.drugs} drugs; label verdicts ${cell(n.label_route.label_verdicts)}; reasons ${cell(n.label_route.reasons)}; after the label route ${cell(n.label_route.after_label)}; resolved: ${n.label_route.resolved.map((r) => `${r.label} ${r.label_verdict}`).join(", ") || "none"}.`, "");
  out.push("### Engagement sources (P11)", "", `Drugs: ${e.drugs} (${cell(e.drugs_by_role)}). Affinity lines: ${e.affinity_lines} for ${e.drugs_with_affinity} drugs. PET/SPECT papers judged: ${e.occupancy_papers}; CLEARED: ${e.occupancy_cleared} for ${e.drugs_with_cleared_occupancy_source} drugs. Label sources: ${e.label_sources}.`, "");
  const P = [["construct-source", b.construct_source_panel], ["mapping-review", b.mapping_review_panel], ["fact-check (anchors)", a.panel],
    ["incidence-check", n.incidence_panel], ["occupancy", e.occupancy_panel], ["construct-source (replacement M4)", b.replacement_panels.construct_source],
    ["mapping-review (replacement M4)", b.replacement_panels.mapping_review], ["label-incidence (box H1)", n.label_route.panel]];
  out.push("### All task panels (J1 GLM 5.3 Flash, J2 Opus 5.5, arbiter on splits)", "", table(["Panel", "Rows", "Final states", "Arbiter calls", "J1 filtered", "J2 filtered", "Quote-invalid (any seat)", "Unparseable (a judge)"],
    P.map(([k, x]) => [k, x.rows, x.final_states, x.arbiter_called, x.j1_filtered, x.j2_filtered, x.quote_invalid_any_seat, x.unparseable_any_judge])), "");
  out.push("### Spend", "", table(["Seat-ledger phase", "Calls", "USD at seat prices", "USD OpenRouter-reported", "Void calls", "By seat"],
    Object.entries(s.seat_ledger).map(([k, p]) => [k, p.calls, p.cost_usd_seat_prices, p.openrouter_reported_usd, p.void_calls, Object.entries(p.by_seat).map(([x, y]) => `${x} ${y.calls} calls $${y.cost_usd}`).join("; ")])), "",
    table(["Router tier (since " + FIRST + ", all UTC days)", "Requests", "USD at router prices"], Object.entries(s.router_ledger_delta_since_first_commit.tiers).map(([t, x]) => [t, x.requests, x.cost_usd_router_prices])), "",
    `Caps (box A2): tasks $${s.tasks_cap_usd}; calibration ${cell(s.seatcal_caps_usd)}.`, "");
  const rv = m.review;
  out.push("### Owner-delegated reviews (" + rv.authority + ")", "",
    table(["Item", "Decision"], [
      ...rv.bridge.map((r) => [`bridge ${r.row} (${r.construct})`, r.decision]),
      [`new drugs with verdict MIXED (${rv.new_drug_mixed.drugs})`, rv.new_drug_mixed.decision],
      ...rv.cause_side_controls.map((c) => [`cause-side control ${c.label} (${c.chembl})`, c.decision]),
      ["J2 substitute seat", rv.j2_substitute_seat], ["box H1 (openFDA terms)", rv.box_H1]]), "",
    `Cause-side controls after review: ${rv.controls_after_review}. Licences: ${m.licences.map((l) => `${l.source} ${l.verified}`).join("; ")}.`, "");
  out.push("### Registrations", "", table(["Stage", "State", "Files", "At"], Object.entries(m.registrations).map(([k, r]) => [k, r.state, r.files, r.registered_at_head])));
  return out.join("\n");
}

const METRICS = path.join(RUNS, "metrics.json"), REPORT = path.join(RUNS, "REPORT.md");
const BEGIN = "<!-- BEGIN GENERATED (tools/panel/p0-report.mjs) -->", END = "<!-- END GENERATED -->";
const m = build();
const metricsText = JSON.stringify(m, null, 2) + "\n";
const block = `${BEGIN}\n${render(m)}\n${END}`;
const old = fs.existsSync(REPORT) ? fs.readFileSync(REPORT, "utf8").replace(/\r\n/g, "\n") : null;
let report;
if (old && old.includes(BEGIN) && old.includes(END)) report = old.slice(0, old.indexOf(BEGIN)) + block + old.slice(old.indexOf(END) + END.length);
else report = `# Mechanism Map P0 — completion run (HANDOFF-2026-10-04)\n\n${block}\n`;
if (process.argv.includes("--check")) {
  const okM = fs.existsSync(METRICS) && fs.readFileSync(METRICS, "utf8").replace(/\r\n/g, "\n") === metricsText;
  const okR = old === report;
  console.log(okM && okR ? "check OK" : `check FAILED:${okM ? "" : " metrics.json stale"}${okR ? "" : " REPORT.md block stale"}`);
  process.exit(okM && okR ? 0 : 1);
}
fs.writeFileSync(METRICS, metricsText);
fs.writeFileSync(REPORT, report);
console.log(JSON.stringify({ wrote: [rel(METRICS), rel(REPORT)], arbiter: m.gate.registered_arbiter, P0: m.registrations.P0.state.slice(0, 15) }));
