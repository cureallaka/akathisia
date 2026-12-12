// report_tables.mjs — report v2's first screen (handoff §5.6, F8): the
// morning read the maintainer was missing. Tables recomputed from the persistent
// artifacts (families/hypotheses/compounds/chains + the frontier), so the
// report stands alone. Per-cell detail lives in report_cells.md. HYPOTHESIS
// WING: every number is a model-consistency measure, never evidence (rule 5).
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON } from "./ledger.mjs";

const load = (p) => { try { return readJSON(p); } catch { return null; } };

export function buildFirstScreen(runDir, tranche, records) {
  const fam = load(path.join(ENGINE, "ledger", "families.json"));
  const hyp = load(path.join(ENGINE, "ledger", "hypotheses.json"));
  const comp = load(path.join(ENGINE, "ledger", "compounds.json"));
  const chains = load(path.join(ENGINE, "ledger", "chains.json"));
  const s = [];
  s.push("## Morning read (first screen)");
  s.push("");
  // frontier statuses recomputed from the persisted frontier (family-id basis,
  // refreshed by build_families) — no live recompute here: the report must
  // stand alone from the artifacts on disk.
  const frontier = load(path.join(ENGINE, "ledger", "frontier.json"));
  const counts = {};
  for (const c of frontier?.cells || []) counts[c.status] = (counts[c.status] || 0) + 1;
  s.push(`- frontier statuses (family-id basis, persisted by build_families): ${JSON.stringify(counts)}`);
  const frozen = (frontier?.cells || []).filter((c) => c.status === "frozen" || c.status === "contested");
  s.push(`- frozen/contested cells: ${frozen.length ? frozen.map((c) => c.cell_id + (c.status === "contested" ? " [conflict]" : "")).join("; ") : "none — no cell has a second consultation yet"}`);
  // D5 negative-control read (r2 review: softened — two control cells cannot
  // establish a base rate for any family; the honest statement is a bounding
  // observation over a tiny sample, quoted per family with its own n).
  try {
    const famDocAll = load(path.join(ENGINE, "ledger", "families.json"));
    const inControl = (famDocAll?.families || []).filter((f) => (f.cells || []).some((c) => c.startsWith("N:")));
    if (inControl.length) {
      const perFamily = inControl.map((f) => {
        const nControl = (f.cells || []).filter((c) => c.startsWith("N:")).length;
        return `${f.name.slice(0, 50)} ${nControl}/${f.n_consultations} consults (${Math.round(1000 * nControl / Math.max(1, f.n_consultations)) / 10}%)`;
      });
      s.push(`- negative-control observation (D5, TWO control asks total — NOT a base rate; with n≤2 no family under ~20 consultations has a meaningful rate): ${perFamily.slice(0, 6).join("; ")}`);
    } else s.push("- negative-control observation (D5): no registry family appeared in the control cells");
  } catch { }
  // families table
  const hypById = new Map((hyp?.hypotheses || []).map((h) => [h.id, h]));
  const fams = (fam?.families || []).slice(0, 20);
  s.push("");
  s.push(`### Families (top ${fams.length} of ${fam?.family_count ?? "?"} registry-wide; observed in night r1: ${(fam?.families || []).filter((f) => f.runs.includes("2026-09-20_night_r1")).length})`);
  s.push("");
  s.push("| family | consults | status | direction | explains |");
  s.push("|---|---|---|---|---|");
  for (const f of fams) {
    const h = hypById.get(f.id);
    s.push(`| ${f.name} | ${f.n_consultations} | ${h?.status ?? "?"}${h?.stale ? " (stale)" : ""} | ${f.direction}${f.direction_conflict ? " (CONFLICT)" : ""} | ${f.explains.join(", ") || "—"} |`);
  }
  s.push("");
  s.push(`- flags: chained ${(hyp?.summary?.flags?.chained ?? 0)}, mapped ${(hyp?.summary?.flags?.mapped ?? 0)} · statuses ${JSON.stringify(hyp?.summary?.statuses || {})}`);
  // contested table
  const contested = (hyp?.hypotheses || []).filter((h) => h.status === "contested").slice(0, 10);
  if (contested.length) {
    s.push("");
    s.push(`### Contested directions (top ${contested.length} of ${(hyp?.hypotheses || []).filter((h) => h.status === "contested").length})`);
    s.push("");
    for (const h of contested) s.push(`- ${h.name} — ${h.contested_evidence} (${h.n_consultations} consultations)`);
  }
  // compound table
  if (comp?.compounds?.length) {
    s.push("");
    s.push(`### Compound registry (top 12 of ${comp.class_count} canonical classes)`);
    s.push("");
    s.push("| class | fit | blocks | consults | seeds served |");
    s.push("|---|---|---|---|---|");
    for (const c of comp.compounds.slice(0, 12)) {
      s.push(`| ${c.canonical.slice(0, 70)} | ${c.direction_fit ?? "?"} | ${c.n_blocks} | ${c.n_consultations} | ${c.seeds_served.length} |`);
    }
  }
  // cross-insult chain table
  if (chains?.cross_insult?.length) {
    s.push("");
    s.push("### Cross-insult chain convergence (D4)");
    s.push("");
    for (const ci of chains.cross_insult) {
      s.push(`- ${ci.insult}: ${ci.chains} chain(s) — top families: ${ci.families.slice(0, 4).map((f) => f.id.replace(/^fam_/, "") + "×" + f.n).join(", ") || "none matched"}`);
      s.push(`  terminals: ${ci.terminals.slice(0, 2).map((t) => `"${t.text.slice(0, 70)}"`).join(" | ")}`);
    }
  }
  // cost + anomalies
  const retried = records.filter((r) => (r.extraction?.attempts || 0) > 1);
  const fallbacks = records.filter((r) => r.extraction?.parse_ok && String(r.extraction?.model || "").includes("deepseek"));
  s.push("");
  s.push(`- extraction decisions: ${retried.length || fallbacks.length ? [retried.map((r) => r.ask_id + " attempt " + r.extraction.attempts).join(", "), fallbacks.map((r) => r.ask_id + " fell back to " + r.extraction.model)].filter(Boolean).join("; ") : "all first-attempt gemini"}`);
  if (fs.existsSync(path.join(runDir, "abort.log"))) s.push("- ABORT events recorded this run (see abort.log)");
  if (tranche.seed_exclusions?.length) s.push(`- seeding: ${tranche.seed_exclusions.length} intervention-shaped census entries excluded`);
  s.push("");
  return s.join("\n");
}
