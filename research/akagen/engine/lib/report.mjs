// report.mjs — builds runs/<stamp>/report.md (brief §5, §7 acceptance): per
// cell — mechanisms named, components covered, direction conflicts, what the
// answer could not discriminate, the OE article ids. No treatment language
// anywhere (AGENTS.md rules 1, 5). Mechanical assembly only.
//
// Schema honesty (bug caught in review 2026-09-20): mechanism claims carry
// key_evidence/components; COMPOUND claims (§4.4) carry evidence and have NO
// COMPONENTS field by design. Both consumers below branch on claim shape.
// Treatment-language lexicon: SOFT framings (low-dose, taper, adjunct,
// repletion, route-of-administration) are listed in a flags section for maintainer
// review — naming compound classes is Phase C's job, but action framings must
// be visible, not silently certified away; HARD recommendation syntax fails
// check.mjs.
import fs from "node:fs";
import path from "node:path";
import {
  BANNER, readJSON, loadExplananda, loadInsults, loadSeeds, loadAkagenClusters,
} from "./ledger.mjs";
import { applyLedger, buildCells, bandOf } from "./frontier.mjs";
import { buildFirstScreen } from "./report_tables.mjs";
import { cellDirName, norm } from "./extractor.mjs";

const ALL_COMPONENTS = ["subjective", "motor", "autonomic", "temporal"];

// SOFT: action framings that must surface for maintainer review (never auto-pass).
export const TREATMENT_SOFT_RE =
  /\blow[- ]dose\b|\bhigh[- ]dose\b|\btaper|\badjunct\b|\b(?:repletion|replete)\b|\bdose (?:reduction|reduc)|\b(?:oral|IV|intramuscular|sublingual|transdermal|subcutaneous) (?:iron|administration|route)/i;
// SOFT, C-phase-scoped (F6/§5.3): inside compound blocks repletion/oral-iron
// words ARE the mechanism being mapped, not action framing — 17 of the night's
// 22 soft flags were "repletion" on C cells. The C scope keeps low/high-dose,
// taper, adjunct and dose-reduction flaggable (still owner-review material)
// and drops the repletion/route patterns.
export const TREATMENT_SOFT_RE_C =
  /\blow[- ]dose\b|\bhigh[- ]dose\b|\btaper|\badjunct\b|\bdose (?:reduction|reduc)/i;
// HARD: recommendation syntax — must never appear in an akagen artifact.
// "should" is gated on ACTION VERBS only: measured false positive on night_r1
// ask 43 — "D2 blockade should be hypokinetic, yet akathisia is hyperkinetic"
// is mechanistic prediction (epistemic should), not guidance. Prescriptive
// uses bind an action verb: should take/start/stop/switch/.../be discontinued.
export const TREATMENT_HARD_RE =
  /\bshould (?:take|start|stop|switch|add|consider|receive|avoid|resume|hold|be (?:taken|administered|discontinued|stopped|started|switched|added|avoided|prescribed|reduced|increased|tapered))|\brecommend(?:ed|s|ation)s?\b|\bfirst[- ]line (?:treatment|therapy|agent|option)\b|\bstart (?:taking|treatment with)\b|\bdiscontinue\b|\bprescri(?:bed|ption|be)\b/i;

const flaggableText = (c) => [c.name, c.compound, c.target, c.mechanism_served, c.state_caveats, c.contradiction_risk, c.why_verbatim].filter(Boolean).join(" | ");
// Hard-gate scope (r2 review #2): recommendation syntax in AKAGEN-STRUCTURED
// fields (extractor block headings/labels) fails check.mjs. VERBATIM SOURCE
// PROSE (why_verbatim; compound blocks' mechanism_served/state_caveats/
// contradiction_risk per the U6 verbatim contract) is provenance — rule 4
// forbids editing it — so a quote like "propranolol as first-line therapy"
// inside a source answer surfaces as a SOFT owner-review flag, not a failure.
const hardFlaggableText = (c) => [c.name, c.compound, c.target, c.test].filter(Boolean).join(" | ");
export { flaggableText, hardFlaggableText }; // check.mjs re-derives treatment flags from the claim JSONs (review round 2, finding A)
const softHits = (text) => String(text || "").match(new RegExp(TREATMENT_SOFT_RE.source, "gi")) || [];

function cellBlock(runDir, ask, rec) {
  const lines = [`### ${ask.cell_id}`, "", `- ask: ${rec.status}${rec.dry_run ? " (DRY RUN)" : ""} | profile: ${rec.profile} | latency: ${rec.latency_s ?? "?"}s | article: ${rec.article_id ?? "none (dry run)"}`, `- why_now: ${ask.why_now}`];
  const claims = rec.extraction?.claims || [];
  const isC = ask.phase === "C";
  if (rec.extraction?.parse_ok) {
    const items = claims.map((c) => `  - ${c.compound || c.name} — ${c.direction || c.direction_fit || "?"}${(c.components || []).length ? " [components: " + c.components.join(", ") + "]" : ""}${c.state ? " [state: " + c.state + "]" : ""}`);
    if (items.length) { lines.push(`- ${isC ? "compound-target hypotheses" : "mechanisms named"} (${claims.length}):`); lines.push(...items); }
    if (isC) {
      lines.push(`- component coverage: not applicable — compound blocks carry no COMPONENTS field (§4.4 block spec); each block names the seed mechanism it serves`);
    } else {
      const comps = [...new Set(claims.flatMap((c) => c.components || []))];
      const missing = ALL_COMPONENTS.filter((x) => !comps.includes(x));
      lines.push(`- components covered: ${comps.join(", ") || "none stated"}; not addressed by any block: ${missing.join(", ") || "none"}`);
    }
    const byId = new Map();
    for (const c of claims) {
      const id = c.slug || norm(c.name || c.compound);
      if (!id) continue;
      if (!byId.has(id)) byId.set(id, new Set());
      byId.get(id).add(c.direction || c.direction_fit);
    }
    const conflicts = [...byId.entries()].filter(([, d]) => d.size > 1);
    lines.push(`- direction conflicts (both kept, never averaged): ${conflicts.length ? conflicts.map(([k]) => k).join(", ") : "none"}`);
    // evidence field follows the claim schema: mechanism=key_evidence, compound=evidence
    const undisc = claims.filter((c) => {
      const ev = c.key_evidence || c.evidence || [];
      return !ev.length || ev.every((e) => /inference/i.test(e));
    });
    lines.push(`- what the answer could not discriminate: ${undisc.length} of ${claims.length} block(s) rest on "inference" or no citation${claims.length ? "" : " (no blocks extracted)"}`);
  } else {
    lines.push(`- extraction: ${rec.extraction?.skipped ? "skipped (" + rec.extraction.skipped + ")" : "PARSE FAILED — " + (rec.extraction?.error || "no parseable claims")}`);
  }
  lines.push("");
  return {
    text: lines.join("\n"),
    flags: claims.map((c) => ({ cell: ask.cell_id, claim: c.compound || c.name, samples: softHits(flaggableText(c)) })).filter((f) => f.samples.length),
    hard: claims.filter((c) => TREATMENT_HARD_RE.test(hardFlaggableText(c))).map((c) => ({ cell: ask.cell_id, claim: c.compound || c.name })),
  };
}

export function writeReport(runDir, tranche, records, { dryRun }) {
  const s = [];
  const softFlags = [];
  const hardFlags = [];
  s.push("# akagen engine run report — " + (tranche.stamp || path.basename(runDir)));
  s.push("");
  s.push("**" + BANNER + "**");
  s.push("");
  if (dryRun) s.push("> **DRY RUN.** No OpenEvidence ask was made. Answers are placeholders marked DRY RUN; extraction and aggregation were skipped (proven separately on real pilot answers). Timings below prove pacing mechanics, not OE latency.");
  s.push("");
  s.push(`- mode: ${tranche.mode} | cap: ${tranche.cap} | profile: <account> | generated: ${new Date().toISOString()}`);
  s.push(`- asks in tranche: ${tranche.asks.length}; records this run: ${records.length}`);
  const byStatus = {};
  for (const r of records) byStatus[r.status] = (byStatus[r.status] || 0) + 1;
  s.push(`- statuses: ${JSON.stringify(byStatus)}`);
  const lat = records.map((r) => r.latency_s).filter((x) => typeof x === "number" && x > 0);
  if (lat.length) s.push(`- ask latency seconds: min ${Math.min(...lat)}, max ${Math.max(...lat)}`);
  const healthPath = path.join(runDir, "health.jsonl");
  if (fs.existsSync(healthPath)) {
    const n = fs.readFileSync(healthPath, "utf8").split("\n").filter((x) => x.trim()).length;
    s.push(`- oe_health checks recorded: ${n} (see health.jsonl)`);
  } else {
    s.push(`- oe_health checks recorded: none persisted (pre-U22 run; pre-run health was checked live)`);
  }
  s.push("");
  s.push("## Per cell");
  s.push("");
  s.push(`Per-cell detail (mechanisms named, components, conflicts, evidence): report_cells.md (${tranche.asks.length} cell(s)).`);
  s.push("");
  const cellLines = [];
  for (const ask of tranche.asks) {
    const rec = records.find((r) => r.ask_id === ask.ask_id);
    const { text, flags, hard } = cellBlock(runDir, ask, rec || { status: "not-run-this-invocation", profile: ask.profile, extraction: {} });
    cellLines.push(text);
    softFlags.push(...flags);
    hardFlags.push(...hard);
  }
  if (!dryRun) {
    // Report v2 first screen (F8): families, contested, compounds, chains,
    // frozen cells, cost, anomalies — recomputed from the persistent
    // artifacts. The per-cell dump goes to report_cells.md (§5.6).
    try { s.push(buildFirstScreen(runDir, tranche, records)); } catch (e) {
      s.push(`(first screen unavailable: ${String(e && e.message || e).slice(0, 120)})`);
    }
  }
  // per-cell dump to its own file (F8: the report's first screen fits a page)
  fs.mkdirSync(runDir, { recursive: true });
  fs.writeFileSync(path.join(runDir, "report_cells.md"),
    `# Per-cell detail — ${tranche.stamp || path.basename(runDir)}\n\n**${BANNER}**\n\n` + cellLines.join("\n") + "\n");
  s.push("## Treatment-language review (maintainer)");
  s.push("");
  s.push("Phase C names compound classes by design (§4.4); the lexicon below lists ACTION framings (low-dose, taper, adjunct, repletion, route) that appeared inside quoted answer content. These are flags for owner review, not deletions — provenance stays verbatim (AGENTS.md rule 4). Hard recommendation syntax, if any, fails check.mjs.");
  s.push("");
  if (softFlags.length) {
    for (const f of softFlags) s.push(`- FLAG [${f.samples.join(", ")}] in ${f.cell} — "${(f.claim || "").slice(0, 120)}"`);
  } else {
    s.push("- no action-framing strings detected in claim content");
  }
  if (hardFlags.length) {
    s.push("");
    s.push("**TREATMENT-LANGUAGE REVIEW REQUIRED — recommendation-syntax strings detected:**");
    for (const f of hardFlags) s.push(`- ${f.cell}: ${(f.claim || "").slice(0, 200)}`);
  }
  s.push("");
  let cost = null;
  try { cost = readJSON(path.join(runDir, "ledger.json")).total_cost_usd; } catch {}
  if (cost != null) s.push(`- extraction cost (OpenRouter, this run): $${cost}`);
  s.push("");
  s.push("Nothing in this report is evidence, treatment guidance, or a recommendation to any person. Scores and agreement are model-consistency measures (AGENTS.md rule 5).");
  const out = path.join(runDir, "report.md");
  fs.writeFileSync(out, s.join("\n") + "\n");
  return out;
}
