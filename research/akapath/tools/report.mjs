#!/usr/bin/env node
// Deterministic corpus report - no LLM request, costs nothing. Writes docs/FINDINGS.md.
// 2026-09-23 (T4): leads with evidence and falsification instead of model belief.
// Order: Corpus health -> Pass C falsification summary+table -> Most translationally
// ready -> Highest discovery value -> Model-belief breadth (composite) -> the rest.
// Top-N tables carry a Pass C column; identical top-N slug sequences are printed once
// with a note, computed - never hardcoded.
import { execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, ENUMS } from './lib/core.mjs';
import { citationAudit, auditLine } from './lib/cite-audit.mjs';
import { listFalsifyRuns } from './lib/falsify-run.mjs';

const items = loadPathways().map((x) => x.data);
if (!items.length) { console.error('no pathways yet'); process.exit(1); }

const audit = citationAudit(items);

const PH = ENUMS.phenotypes;
const by = (k) => [...items].sort((a, b) => (b.scores?.[k] ?? 0) - (a.scores?.[k] ?? 0));

// --- Pass C falsification data (every runs/falsify-*/, oldest run first) ---
const TIER_W = ENUMS.evidence_tier_weights;
const readMaybe = (p) => (fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, 'utf8')) : null);
const countLine = (c) => `entered ${c.entered} · refuted ${c.REFUTED || 0} · weakened ${c.WEAKENED || 0} · survived ${c.SURVIVED_SEARCHED || 0} · insufficient ${c.INSUFFICIENT || 0} · pending ${c.pending}`;
let falsify = null;
try {
  const runs = [];
  const bySlug = new Map(); // a later run's verdict wins for the Pass C column
  const combined = { entered: 0, pending: 0 };
  for (const r of listFalsifyRuns()) {
    const v = readMaybe(r.VERDICTS) || { items: [] };
    const sel = readMaybe(r.SELECTION);
    const done = (v.items || []).filter((it) => it.status === 'done');
    const rows = [];
    const counts = { entered: done.length };
    for (const it of done) {
      let best = null;
      for (const f of it.findings || []) {
        const w = TIER_W[f.proposed_tier] ?? 0;
        if (!best || w > (TIER_W[best.proposed_tier] ?? 0)) best = f;
      }
      const row = {
        slug: it.slug,
        verdict: it.verdict,
        short: it.verdict === 'SURVIVED_SEARCHED' ? 'SURVIVED' : it.verdict,
        pmid: best ? best.pmid : null,
        tier: best ? (best.proposed_tier || null) : null,
      };
      rows.push(row);
      bySlug.set(it.slug, row);
      counts[it.verdict] = (counts[it.verdict] || 0) + 1;
      combined[it.verdict] = (combined[it.verdict] || 0) + 1;
    }
    const doneSlugs = new Set(done.map((it) => it.slug));
    counts.pending = sel
      ? (sel.items || []).filter((x) => !doneSlugs.has(x.slug)).length
      : (v.items || []).length - done.length;
    combined.entered += counts.entered;
    combined.pending += counts.pending;
    runs.push({ run: r.run, rel: r.REL, rows, adjudicator: v.adjudicator || null, rule: sel?.rule_id || null, line: countLine(counts) });
  }
  falsify = runs.length ? { runs, bySlug, entered: combined.entered, line: countLine(combined) } : null;
} catch { falsify = null; }
const passC = (slug) => falsify?.bySlug.get(slug)?.short || '—';

const auditRow = `**Citation audit (lifetime):** ${auditLine(audit)}. The per-run "hallucination rate" is not reported: cite-repair exists to eliminate failed PMIDs, so a live ratio over what remains can only ever read 0%. The audit trail is the honest number.`;

// Same-model caveat (WP-4 T5.3): every record surface carries it. Section-level
// rather than per-row, so the caveat is visible wherever a reader lands without
// being repeated 15 times per table.
const RECALL_CAVEAT = '_Model recall: citations verified against PubMed, the reasoning is not._';

const table = (rows, key) => [
  `| # | Pathway | ${PH.map((p) => p[0].toUpperCase()).join(' | ')} | ${key} | Evidence | Pass C |`,
  `|---|---|${PH.map(() => '---').join('|')}|---|---|---|`,
  ...rows.slice(0, 15).map((p, i) => {
    const e = PH.map((ph) => { const v = p.phenotype_ratings?.[ph]?.effect ?? 0; return v > 0 ? `+${v}` : `${v}`; });
    return `| ${i + 1} | \`${p.slug}\`<br><sub>${(p.one_line || '').slice(0, 95)}</sub> | ${e.join(' | ')} | **${p.scores?.[key] ?? 0}** | ${p.scores?.best_evidence_tier || '—'} | ${passC(p.slug)} |`;
  }),
  '',
  RECALL_CAVEAT,
].join('\n');

const slugSeq = (rows) => rows.slice(0, 15).map((p) => p.slug).join('\n');

const bySystem = {};
for (const p of items) bySystem[p.system] = (bySystem[p.system] || 0) + 1;
const flat = items.filter((p) => PH.every((ph) => (p.phenotype_ratings?.[ph]?.effect ?? 0) >= 2));
const harmful = items.filter((p) => PH.some((ph) => (p.phenotype_ratings?.[ph]?.effect ?? 0) < 0));

// --- top-N sections with same-order folding (computed, not hardcoded) ---
const trans = by('translational_readiness');
const disc = by('discovery_value');
const comp = by('composite');
const sections = [];
sections.push({ name: 'translational', heading: '## Most translationally ready — broad and already supported', rows: trans, key: 'translational_readiness', intro: null });
sections.push({ name: 'discovery', heading: '## Highest discovery value — compelling and untested', rows: disc, key: 'discovery_value', intro: 'The column this project exists for: high breadth, thin evidence. These are the ones worth\nactually testing.' });
sections.push({
  name: 'composite', heading: '## Model-belief breadth (composite) — how strongly the generators rate a mechanism across phenotypes; not evidence',
  rows: comp, key: 'composite', intro: null,
});
// Fold: a section whose top-15 slug sequence equals an EARLIER section's prints
// only a one-sentence note pointing at the earlier table.
const printed = [];
const bodyBlocks = [];
for (const s of sections) {
  const twin = printed.find((p) => slugSeq(p.rows) === slugSeq(s.rows));
  if (twin) {
    bodyBlocks.push(`${s.heading}\n\n_Top-15 is the same ${s.rows.slice(0, 15).length} records in the same order as "${twin.heading.replace(/^## /, '')}" (computed from scores, not assumed) - one table printed above._\n`);
  } else {
    printed.push(s);
    bodyBlocks.push(`${s.heading}\n\n${s.intro ? s.intro + '\n\n' : ''}${table(s.rows, s.key)}\n`);
  }
}

const falsifyBlock = falsify ? [
  `## Falsification (Pass C)`,
  '',
  ...falsify.runs.map((r) => `- **${r.run}**${r.rule ? ` (rule ${r.rule})` : ''}: **${r.line}**${r.adjudicator ? ` — ${r.adjudicator}` : ''}; verdicts and per-record query logs in \`${r.rel}/\`.`),
  `- **All runs combined**: **${falsify.line}**.`,
  '',
  'Skeptic contract v1; every finding quote-verified against the cached PubMed abstract.',
  '',
  `| # | Run | Pathway | Verdict | Strongest contradicting evidence |`,
  `|---|---|---|---|---|`,
  ...falsify.runs.flatMap((r) => r.rows.map((f) => ({ run: r.run, ...f }))).map((f, i) =>
    `| ${i + 1} | ${f.run} | \`${f.slug}\` | **${f.short}** | ${f.pmid ? `[${f.pmid}](https://pubmed.ncbi.nlm.nih.gov/${f.pmid}/)${f.tier ? ` (${f.tier})` : ''}` : '—'} |`),
  '',
  `Survived-searched is **not** support: it means the failure-phrased searches found no contradiction. Several top records are protocols whose claims the literature has never tested (INSUFFICIENT).`,
  '',
].join('\n') : '_Pass C falsification data not found (runs/falsify-*/verdicts.json)._';

// The HEAD commit date, not the wall clock: an unchanged rerun is byte-identical.
const headDate = execSync('git log -1 --format=%cI', { cwd: DIRS.root, encoding: 'utf8' }).trim();

const md = `# Findings

_Generated from ${items.length} pathway records at the commit of ${headDate}. Regenerate with \`npm run report\`._

> Hypothesis-generation for research. Not treatment guidance. Every mechanism here originates
> as model recall with no live literature retrieval; citations are checked against PubMed but
> the reasoning is not. Treat this as a map of what to investigate, not of what is true.

## Corpus health

| Metric | Value |
|---|---|
| Pathways | ${items.length} |
| Flat-restorative (helps all four phenotypes at ≥ +2) | ${flat.length} |
| Carrying a worsening rating in ≥ 1 phenotype | ${harmful.length} |
| Citations with live verified PMIDs | ${audit.verifiedLive} |
| Declared inference, no PMID claimed | ${audit.noPmid} |
| Backfilled citations (pending promotion review, not scored) | ${audit.backfilled} |
| Mechanism systems covered | ${Object.keys(bySystem).length} / ${ENUMS.systems.length} |

${auditRow}

${falsifyBlock}
${bodyBlocks.join('\n')}
## Flat-restorative pathways

Helping all four phenotypes at ≥ +2 with no worsening — the profile the scoring is built to surface.

${flat.length ? flat.map((p) => `- \`${p.slug}\` — ${p.one_line}`).join('\n') : '_None yet._'}

${RECALL_CAVEAT}

## Phenotype-specific leaders

${PH.map((ph) => {
  const top = [...items].sort((a, b) => (b.phenotype_ratings?.[ph]?.effect ?? 0) - (a.phenotype_ratings?.[ph]?.effect ?? 0)).slice(0, 5);
  return `**${ph}**\n${top.map((p) => `- \`${p.slug}\` (${(p.phenotype_ratings?.[ph]?.effect ?? 0) > 0 ? '+' : ''}${p.phenotype_ratings?.[ph]?.effect ?? 0}) — ${p.phenotype_ratings?.[ph]?.rationale || ''}`).join('\n')}`;
}).join('\n\n')}

${RECALL_CAVEAT}

## Coverage by system

${Object.entries(bySystem).sort((a, b) => b[1] - a[1]).map(([s, n]) => `- ${s}: ${n}`).join('\n')}
`;

fs.writeFileSync(path.join(DIRS.docs, 'FINDINGS.md'), md, 'utf8');
console.log(`wrote docs/FINDINGS.md — ${items.length} pathways, ${flat.length} flat-restorative | audit: ${audit.everClaimed} ever claimed a PMID, ${audit.failedInitial} failed initial verify (${audit.repaired} repaired, ${audit.retracted} retracted), ${audit.verifiedLive} live verified${falsify ? ` | pass C: ${falsify.line}` : ''}`);
