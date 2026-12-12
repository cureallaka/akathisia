// chains.mjs — chain parsing (handoff §5 step 2, F7): the B-phase CHAIN lines
// ("insult → first perturbed node → intermediate → downstream") split into
// steps, each normalized to a family id where confidently matched (registry
// tokens), raw otherwise. Deterministic; no model. The cross-insult view (D4)
// falls out: which downstream nodes every insult class converges on.
import fs from "node:fs";
import path from "node:path";
import { ENGINE, readJSON, writeJSON, latestAsks } from "./ledger.mjs";
import { loadFamilies, tokenSet, jaccard, poolMechanismClaims } from "./families.mjs";

export const CHAIN_SPLIT_RE = /→|->/;
export const parseChain = (text) => String(text || "")
  .split(CHAIN_SPLIT_RE).map((s) => s.replace(/\s+/g, " ").trim()).filter(Boolean);

// Containment match: a step belongs to a family when the family's token
// signature is substantially present in the step (≥0.55 of family tokens,
// family signature ≥3 tokens) or token Jaccard ≥0.35. Conservative; unmatched
// steps stay raw text — normalization never fabricates (AGENTS.md rule 4).
export function familyMatcher(families) {
  const sigs = (families || []).map((f) => {
    const toks = tokenSet([f.name, ...(f.aliases || []), ...(f.targets || []).slice(0, 2)].join(" "));
    return { id: f.id, toks };
  }).filter((s) => s.toks.size >= 2);
  return (stepText) => {
    const st = tokenSet(stepText);
    if (!st.size) return null;
    let best = null, bestScore = 0;
    for (const s of sigs) {
      let inter = 0;
      for (const t of s.toks) if (st.has(t)) inter++;
      const contain = inter / s.toks.size;
      const jac = jaccard(s.toks, st);
      const score = Math.max(contain, jac);
      if ((contain >= 0.55 && s.toks.size >= 3) || jac >= 0.35) {
        if (score > bestScore) { bestScore = score; best = { family_id: s.id, match: Math.round(score * 100) / 100 }; }
      }
    }
    return best;
  };
}

// Node-lexicon matcher (U32): deterministic multi-label node→family rules from
// engine/ledger/chain_node_lexicon.json — one step may bridge two families
// ("CRH–LC loop"), so ALL matching rules fire; step 0 restates the insult and
// is never matched (a chain links an insult to mechanisms, not to itself).
export function lexiconMatcher(rules) {
  const compiled = (rules || []).map((r) => ({ family: r.family, res: r.patterns.map((p) => new RegExp(p, "i")) }));
  return (stepText, stepIndex) => {
    if (stepIndex === 0) return [];
    const hits = [];
    for (const r of compiled) if (r.res.some((re) => re.test(stepText))) hits.push(r.family);
    return [...new Set(hits)];
  };
}

// Build chains from every B-phase (backtrace) mechanism claim of the given
// run dirs. Family id for the claim itself comes from the registry rebuild
// (canonicalize + grouping by resolved family) so chained-flags line up.
export function buildChains(runDirs, familiesDoc) {
  const byAsk = new Map(latestAsks().map((r) => [r.ask_id, r]));
  const pool = poolMechanismClaims(runDirs);
  // claim → family via the same canonicalize path used by build_families
  // (resolved.json is the family authority; rebuild the resolve map here).
  const resolved = readJSON(path.join(ENGINE, "ledger", "families_work", "resolved.json"));
  const pooled = readJSON(path.join(ENGINE, "ledger", "families_work", "consensus.json"));
  const resolveMap = new Map();
  for (const a of resolved.assignments || []) {
    const e = pooled.clusters[a.i - 1];
    if (e && a.family) resolveMap.set(e.name.toLowerCase(), a.family);
  }
  const famBySlug = new Map((familiesDoc.families || []).map((f) => [f.id, f]));
  const match = familyMatcher(familiesDoc.families || []);
  let lexRules = [];
  try { lexRules = readJSON(path.join(ENGINE, "ledger", "chain_node_lexicon.json")).rules || []; } catch { }
  const famIds = new Set((familiesDoc.families || []).map((f) => f.id));
  const lexMatch = lexiconMatcher(lexRules);
  const lexMatchRegistered = (text, si) => lexMatch(text, si).filter((id) => famIds.has(id));
  const chains = [];
  let parsed = 0, stepsTotal = 0, matchedSteps = 0;
  for (const c of pool) {
    if (!c.chain || c.phase !== "B") continue;
    const steps = parseChain(c.chain);
    if (steps.length >= 2) parsed++;
    stepsTotal += steps.length;
    const withFams = steps.map((text, si) => {
      const ids = lexMatchRegistered(text, si);
      if (ids.length) matchedSteps++;
      return { text, family_ids: ids };
    });
    const ownFamily = resolveMap.get(String(c.canonical || "").toLowerCase()) || null;
    const famName = (id) => (famBySlug.get(id)?.name || id);
    const ask = byAsk.get(c.ask_id);
    chains.push({
      chain_id: c.label + "#" + c.ci, ask_id: c.ask_id, run: c.run, cell_id: c.cell_id,
      insult: c.cell_id.replace(/^B:/, "").replace(/@.*$/, ""), state: (c.cell_id.match(/@([a-z]+)$/) || [])[1] || null,
      profile: ask?.profile || null, source_name: c.name, claim_family_id: ownFamily,
      claim_family: ownFamily ? famName(ownFamily) : null,
      raw: c.chain, steps: withFams, family_ids: [...new Set([ownFamily, ...withFams.flatMap((s) => s.family_ids)].filter(Boolean))],
    });
  }
  // cross-insult convergence (D4)
  const byInsult = new Map();
  for (const ch of chains) {
    if (!byInsult.has(ch.insult)) byInsult.set(ch.insult, []);
    byInsult.get(ch.insult).push(ch);
  }
  const crossInsult = [...byInsult.entries()].map(([insult, list]) => {
    const famCount = new Map(), terminal = new Map();
    for (const ch of list) {
      const last = ch.steps[ch.steps.length - 1];
      const t = (last.text || "").slice(0, 90);
      terminal.set(t, (terminal.get(t) || 0) + 1);
      for (const fid of ch.family_ids) famCount.set(fid, (famCount.get(fid) || 0) + 1);
    }
    return {
      insult, chains: list.length,
      families: [...famCount.entries()].sort((a, b) => b[1] - a[1]).slice(0, 8).map(([id, n]) => ({ id, n })),
      terminals: [...terminal.entries()].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([text, n]) => ({ text, n })),
    };
  }).sort((a, b) => b.chains - a.chains);
  return {
    version: "chains/1.0",
    lane: "HYPOTHESIS WING — parsed backtrace chains from model consultations; chains are hypotheses, not established pathways (AGENTS.md rules 1, 5).",
    generated_at_utc: new Date().toISOString(), source_runs: runDirs,
    summary: { chain_claims: chains.length, parsed, unparsed: chains.length - parsed, steps_total: stepsTotal, family_matched_steps: matchedSteps },
    cross_insult: crossInsult, chains,
  };
}
