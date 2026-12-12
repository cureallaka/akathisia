#!/usr/bin/env node
// The occasional reviewer. One large request over the whole corpus - which is
// exactly the shape this provider rewards: free tokens, scarce requests, 1M context.
//
//   node tools/review.mjs [--apply] [--max-chars 700000]
//
// Without --apply it only writes the report. With --apply it also writes the
// reviewer's structural findings back into the pathway files (review_notes,
// status changes, new interaction edges) - never touching ratings or mechanisms,
// which stay the generators' territory.
import fs from 'node:fs';
import path from 'node:path';
import {
  DIRS, loadPathways, writeJSON, readText, nowISO, newRunId, argFlag,
} from './lib/core.mjs';
import { callModel, extractJSON, MODEL, ledgerStatus } from './lib/llm.mjs';
import { buildCensus, saveCensus } from './lib/census.mjs';
import { validatePathway } from './lib/validate.mjs';
import { applyScores } from './lib/score.mjs';
import { fitToBudget } from './lib/review-text.mjs';

let RUN_ID = newRunId();
const APPLY = !!argFlag('apply', false);
// --from-raw <file>: apply an ALREADY-PAID review reply instead of requesting a
// new one. The raw reply is always saved to runs/raw/, so when a review parsed
// successfully but wasn't applied (or the model retired between print and
// apply), re-requesting would spend a second request on judgement already
// bought. Replay parses the saved reply and runs the normal write/apply path.
const FROM_RAW = (() => { const i = process.argv.indexOf('--from-raw'); return i > -1 ? process.argv[i + 1] : null; })();
// Env override exists so overnight sessions can spend more of the provider's
// context on richer input without editing code. The budget is enforced AFTER
// compaction - see lib/review-text.mjs for why that guarantee matters.
const MAX_CHARS = Number(argFlag('max-chars', process.env.AKAPATH_REVIEW_MAX_CHARS || 700000));

const SYSTEM = `You are the reviewer for a structured corpus of candidate akathisia pathways.
You did not write these records; other agents did, working in parallel on separate slices of
mechanism space and unable to see each other's work in progress. Your job is the thing none of
them could do: look at the whole corpus at once and impose structure on it.

You do FOUR things, in this order of importance:

1. SCAFFOLD IT INTO A BRAIN MAP. Group the pathways into coherent mechanism families, and -
   more importantly - identify CONVERGENCE POINTS where several independent pathways act on
   the same circuit node or final common path. Convergence is the highest-value signal in the
   corpus: three unrelated mechanisms landing on the same striatal node is a much stronger
   lead than any one of them alone, and no single generator could have seen it.

2. FIND CONTRADICTIONS. Ratings that violate the asymmetry table in the rubric (an
   anticholinergic mechanism rated positive for tardive, a VMAT2-depleting mechanism rated
   positive for acute), pathways whose ratings disagree with each other despite describing the
   same mechanism, and evidence tiers that overstate what the cited work could show.

3. FIND SEMANTIC DUPLICATES the slug-level dedup could not catch - two records describing one
   mechanism under different framings.

4. FIND THE GAPS. What is missing, and specifically what would most change the picture if it
   were written. Be concrete: name the pathway and the slug it should have.

Rules:
- You may NOT change phenotype ratings, mechanisms or evidence. Those belong to the generators.
  You report problems; you do not silently fix them.
- Judge honestly. A corpus that looks impressive but contains contradictions is worse than a
  smaller honest one, and telling the operator everything is fine when it is not is the single
  least useful thing you could do.
- Every claim you make must name the slugs it refers to.

Output JSON only.`;

function buildCorpusText(items) {
  const { text, stage } = fitToBudget(items, MAX_CHARS);
  if (stage !== 'full') {
    console.log(`    compaction: stage "${stage}" (${items.length} pathways, ${(text.length / 1000).toFixed(0)}k chars of ${MAX_CHARS.toLocaleString()} budget)`);
  }
  return text;
}

async function main() {
  const items = loadPathways().map((x) => x.data);
  if (!items.length) { console.error('nothing to review - run npm run generate first'); process.exit(1); }

  const rubric = readText(path.join(DIRS.docs, 'PHENOTYPES.md'));
  const corpus = buildCorpusText(items);

  console.log(`\nakapath review  run=${RUN_ID}  ${items.length} pathways, ${(corpus.length / 1000).toFixed(0)}k chars`);
  console.log(`ledger: ${ledgerStatus().used} requests used today\n`);

  const user = `=========================== RATING RUBRIC ===========================
${rubric}

=========================== THE FULL CORPUS (${items.length} pathways) ===========================
${corpus}

=========================== OUTPUT ===========================
{
  "summary": "<4-8 sentences: what this corpus actually shows, what its weakest point is, and whether its structure is trustworthy yet>",
  "clusters": [
    { "id": "<kebab-case>", "name": "<family name>", "slugs": ["..."],
      "shared_logic": "<what unites them mechanistically>",
      "phenotype_profile": "<which phenotypes this family serves and why>" }
  ],
  "convergence_points": [
    { "node": "<circuit locus, target, or final common path>", "slugs": ["..."],
      "why_it_matters": "<what the convergence implies that no single pathway does>",
      "strength": "<strong|moderate|weak>" }
  ],
  "contradictions": [
    { "slugs": ["..."], "issue": "<what is wrong>",
      "rubric_basis": "<which rubric rule or asymmetry-table row it violates>",
      "suggested_fix": "<what the generator should change>", "severity": "<high|medium|low>" }
  ],
  "duplicates": [
    { "slugs": ["...", "..."], "reason": "<why these are one mechanism>",
      "keep": "<slug to keep>", "merge_notes": "<what to carry across>" }
  ],
  "gaps": [
    { "proposed_slug": "<kebab-case>", "name": "<...>", "domain": "<frontier domain id>",
      "why": "<what it would change>", "priority": "<high|medium|low>" }
  ],
  "new_edges": [
    { "from": "<slug>", "to": "<slug>", "type": "<interaction_types enum value>",
      "note": "<...>", "confidence": 0.0 }
  ],
  "per_pathway_notes": [ { "slug": "<slug>", "note": "<one specific, actionable observation>" } ]
}

Return JSON only.`;

  let content;
  if (FROM_RAW) {
    content = fs.readFileSync(FROM_RAW, 'utf8');
    RUN_ID = path.basename(FROM_RAW).replace(/\.review\.txt$/, '');
    console.log(`replaying saved review ${RUN_ID} from ${FROM_RAW} (no model request)`);
  } else {
    const res = await callModel({ system: SYSTEM, user, label: 'review', temperature: 0.4 });
    fs.mkdirSync(DIRS.raw, { recursive: true });
    fs.writeFileSync(path.join(DIRS.raw, `${RUN_ID}.review.txt`), res.content, 'utf8');
    content = res.content;
  }

  let r;
  try { r = extractJSON(content); }
  catch (e) { console.error(`unparseable review (${e.message}); raw at runs/raw/${RUN_ID}.review.txt`); process.exit(1); }

  r.run_id = RUN_ID; r.at = nowISO(); r.model = MODEL; r.pathways_reviewed = items.length;
  writeJSON(path.join(DIRS.graph, 'review.json'), r);

  let applied = 0;
  if (APPLY) applied = applyReview(r);

  fs.writeFileSync(path.join(DIRS.docs, 'BRAINMAP.md'), renderReport(r), 'utf8');
  saveCensus(buildCensus());

  console.log(`clusters            ${(r.clusters || []).length}`);
  console.log(`convergence points  ${(r.convergence_points || []).length}`);
  console.log(`contradictions      ${(r.contradictions || []).length}`);
  console.log(`duplicates          ${(r.duplicates || []).length}`);
  console.log(`gaps                ${(r.gaps || []).length}`);
  console.log(`new edges           ${(r.new_edges || []).length}${APPLY ? ` (${applied} written)` : ' (use --apply to write)'}`);
  for (const c of (r.contradictions || []).filter((x) => x.severity === 'high').slice(0, 5)) {
    console.log(`  ! HIGH  ${(c.slugs || []).join(' + ')}: ${c.issue}`);
  }
  console.log(`\n-> docs/BRAINMAP.md, graph/review.json`);
  console.log(`next: npm run brainmap`);
}

// Only structural additions are written back. Ratings, mechanisms and evidence
// are left exactly as the generators wrote them.
function applyReview(r) {
  let n = 0;
  const load = (slug) => {
    const f = path.join(DIRS.pathways, `${slug}.json`);
    return fs.existsSync(f) ? { f, d: JSON.parse(fs.readFileSync(f, 'utf8')) } : null;
  };
  for (const e of r.new_edges || []) {
    const hit = load(e.from);
    if (!hit) continue;
    hit.d.interactions = hit.d.interactions || [];
    if (hit.d.interactions.some((x) => x.slug === e.to && x.type === e.type)) continue;
    hit.d.interactions.push({ slug: e.to, type: e.type, note: e.note || '', confidence: e.confidence ?? 0.5 });
    if (validatePathway(hit.d).length === 0) { writeJSON(hit.f, hit.d); n++; }
    else hit.d.interactions.pop();
  }
  for (const note of r.per_pathway_notes || []) {
    const hit = load(note.slug);
    if (!hit) continue;
    hit.d.review_notes = [...new Set([...(hit.d.review_notes || []), `[${RUN_ID}] ${note.note}`])];
    if (validatePathway(hit.d).length === 0) { writeJSON(hit.f, hit.d); n++; }
  }
  for (const c of r.contradictions || []) {
    for (const slug of c.slugs || []) {
      const hit = load(slug);
      if (!hit) continue;
      hit.d.status = 'contested';
      hit.d.review_notes = [...new Set([...(hit.d.review_notes || []), `[${RUN_ID}] CONTRADICTION (${c.severity}): ${c.issue} -> ${c.suggested_fix}`])];
      applyScores(hit.d);
      if (validatePathway(hit.d).length === 0) { writeJSON(hit.f, hit.d); n++; }
    }
  }

  // Retire stale flags: a record marked contested by an earlier review that
  // THIS review did not flag has either been repaired by a generator pass or
  // was flagged in error. Either way the flag must clear, or the corpus
  // accumulates permanent quality debt and fix-work-items keep firing forever.
  const stillFlagged = new Set((r.contradictions || []).flatMap((c) => c.slugs || []));
  for (const { file, data } of loadPathways()) {
    if (data.status !== 'contested' || stillFlagged.has(data.slug)) continue;
    data.status = data.status === 'contested' ? 'draft' : data.status;
    data.review_notes = [...new Set([...(data.review_notes || []), `[${RUN_ID}] contest cleared: not re-flagged by latest review`])];
    writeJSON(file, data); n++;
  }

  return n;
}

function renderReport(r) {
  const L = [];
  L.push('# Brain Map — Reviewer Report', '');
  L.push(`Generated ${r.at} by \`${r.model}\` over ${r.pathways_reviewed} pathways. Run \`${r.run_id}\`.`, '');
  L.push('> Structural review only. The reviewer does not change ratings, mechanisms or evidence —', '> it reports what it found so a generator pass can fix it.', '');
  L.push('## Summary', '', r.summary || '_none_', '');

  if (r.convergence_points?.length) {
    L.push('## Convergence points', '', 'Where independent pathways land on the same node. The strongest signal in the corpus, and the thing no single generator could see.', '');
    L.push('> Same-model caveat: every record in this corpus descends from one generator model family, so cross-record convergence partly measures one model agreeing with itself. "Independent" here means independently written records, not independently generated ones — convergence is a lead to investigate, never corroboration.', '');
    for (const c of r.convergence_points) {
      L.push(`### ${c.node}  \`${c.strength || 'unrated'}\``, '', c.why_it_matters || '', '', ...(c.slugs || []).map((s) => `- \`${s}\``), '');
    }
  }
  if (r.clusters?.length) {
    L.push('## Mechanism families', '');
    for (const c of r.clusters) {
      L.push(`### ${c.name}`, '', c.shared_logic || '', '', `**Phenotype profile.** ${c.phenotype_profile || '—'}`, '', ...(c.slugs || []).map((s) => `- \`${s}\``), '');
    }
  }
  if (r.contradictions?.length) {
    L.push('## Contradictions', '', '| Severity | Pathways | Issue | Rubric basis | Suggested fix |', '|---|---|---|---|---|');
    for (const c of r.contradictions) {
      L.push(`| ${c.severity || '?'} | ${(c.slugs || []).map((s) => `\`${s}\``).join('<br>')} | ${(c.issue || '').replace(/\|/g, '/')} | ${(c.rubric_basis || '').replace(/\|/g, '/')} | ${(c.suggested_fix || '').replace(/\|/g, '/')} |`);
    }
    L.push('');
  }
  if (r.duplicates?.length) {
    L.push('## Probable duplicates', '');
    for (const d of r.duplicates) L.push(`- ${(d.slugs || []).map((s) => `\`${s}\``).join(' + ')} → keep \`${d.keep}\`. ${d.reason || ''} ${d.merge_notes ? `_Carry across:_ ${d.merge_notes}` : ''}`);
    L.push('');
  }
  if (r.gaps?.length) {
    L.push('## Gaps worth filling', '', '| Priority | Proposed slug | Domain | Why |', '|---|---|---|---|');
    for (const g of r.gaps) L.push(`| ${g.priority || '?'} | \`${g.proposed_slug}\` | ${g.domain || '—'} | ${(g.why || '').replace(/\|/g, '/')} |`);
    L.push('');
  }
  L.push('---', '', '_Hypothesis-generation for research. Not treatment guidance._');
  return L.join('\n');
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
