#!/usr/bin/env node
// T6 (handoff 2026-09-25): write EXPORT.json, the wing-export/v1 manifest that is
// the ONLY surface other wings may import from akapath next round.
//
//   node tools/export-manifest.mjs           write EXPORT.json
//   node tools/export-manifest.mjs --check   exit 1 if EXPORT.json is stale
//
// Every artifact carries the sha256 of its bytes so a consumer can verify it at
// the pinned sha before using it. Text artifacts are hashed LF-normalised (the bytes
// git stores), like cureallaka's, akasynth's and akagrid's exports. An artifact that does not exist yet is listed
// with "present": false and no hash, rather than silently omitted - a missing
// deliverable should be visible to the wing that expected it.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, argFlag } from './lib/core.mjs';

const OUT = path.join(DIRS.root, 'EXPORT.json');
const CHECK = !!argFlag('check', false);

const ARTIFACTS = [
  { id: 'passc-verdicts-2026-09-23', path: 'runs/falsify-2026-09-23/verdicts.json', schema: 'akapath-passc/1', lane: 'literature',
    consumers: ['cureallaka graph import (next round)'],
    description: 'Pass C falsification verdicts for the top-50-by-composite run: quote-verified contradicting findings, one item per record.' },
  { id: 'passc-verdicts-2026-09-25', path: 'runs/falsify-2026-09-25/verdicts.json', schema: 'akapath-passc/1', lane: 'literature',
    consumers: ['cureallaka graph import (next round)'],
    description: 'Pass C verdicts for the persistent-priority run (withdrawal and chronic both rated at least +2); items still marked pending have no verdict yet.' },
  { id: 'passc-selection-2026-09-25', path: 'runs/falsify-2026-09-25/selection.json', schema: 'akapath-passc-selection/1', lane: 'design',
    consumers: ['cureallaka graph import (next round)', 'any wing checking what was in scope'],
    description: 'The pre-registered target list for the 2026-09-25 run: rule text, excluded runs, pathways tree sha, and every selected record with its composite.' },
  { id: 'biomarker-ledger-2026-09-25', path: 'runs/biomarkers-2026-09-25/ledger.json', schema: 'akapath-biomarker-ledger/1', lane: 'model-recall',
    consumers: ['cureallaka (biomarker candidates, hypothesis lane)', 'akagrid (literature retrieval targets)'],
    description: 'Model-recall biomarker mentions consolidated into analyte clusters with PubMed co-mention counts. Co-mention is not validation; nothing here is an established biomarker.' },
  { id: 'predictions-2026-09-25', path: 'runs/predictions-2026-09-25/predictions.jsonl', schema: 'prediction/v1', lane: 'registry',
    consumers: ['cureallaka oracle (registration next round)', 'cross-family QA panel'],
    description: 'Every testable_predictions string in the corpus as one prediction/v1 line, routed to corpus, literature, experiment or unclassified by deterministic rules.' },
  { id: 'panel-seat-band-2026-09-25', path: 'runs/adjudication-panel-2026-09-25/decisions-opus-seat-band.json', schema: 'akapath-panel-seat/1', lane: 'model-recall',
    consumers: ['cross-family QA panel (needs a second family and an arbiter before anything is applied)'],
    description: 'One model seat over the unreviewed backfill band. NOT applied to the corpus: the maintainer ruling requires at least two model families plus an arbiter.' },
  { id: 'panel-calibration-2026-09-25', path: 'runs/adjudication-panel-2026-09-25/calibration-vs-390.json', schema: 'akapath-panel-calibration/1', lane: 'model-recall',
    consumers: ['cross-family QA panel'],
    description: 'Agreement of this seat against the 390 decisions the Claude panels made in 2026-09-23, computed before the seat judged any unreviewed row.' },
  { id: 'graph-nodes', path: 'graph/nodes.json', schema: 'akapath-graph/1', lane: 'model-recall',
    consumers: ['cureallaka (importers only)'],
    description: 'Brain-map nodes derived from the corpus; derived output, never hand-edited.' },
  { id: 'graph-edges', path: 'graph/edges.json', schema: 'akapath-graph/1', lane: 'model-recall',
    consumers: ['cureallaka (importers only)'],
    description: 'Brain-map edges derived from the corpus, including interaction edges to slugs that do not exist yet.' },
  { id: 'enums', path: 'schema/enums.json', schema: 'akapath-enums/1', lane: 'code',
    consumers: ['any wing needing akapath\'s tier and phenotype vocabulary for a crosswalk'],
    description: 'Evidence tiers and their weights, phenotypes, systems and the rest of the corpus vocabulary.' },
  { id: 'findings', path: 'docs/FINDINGS.md', schema: 'markdown', lane: 'model-recall',
    consumers: ['human readers'],
    description: 'Generated corpus report: falsification summary per run first, then the score-ordered tables. Model recall with verified citations and unverified reasoning.' },
];

const manifest = {
  schema: 'wing-export/v1',
  wing: 'akapath',
  generator: 'tools/export-manifest.mjs',
  check: 'node tools/export-manifest.mjs --check',
  caveat: 'Every corpus record began as model recall with no live retrieval. Citations are verified against PubMed; the reasoning attached to them is not. Pass C verdicts are one model seat, not a panel.',
  artifacts: ARTIFACTS.map((a) => {
    const abs = path.join(DIRS.root, a.path);
    if (!fs.existsSync(abs)) return { ...a, present: false };
    const raw = fs.readFileSync(abs);
    // Hash the bytes git stores: core.autocrlf=true checks text out with CRLF, and a
    // consumer (cureallaka tools/program_check.py) hashes the LF blob at the pin.
    const buf = /\.(json|jsonl|md)$/.test(a.path) ? Buffer.from(raw.toString('utf8').replace(/\r\n/g, '\n'), 'utf8') : raw;
    const out = { ...a, present: true, sha256: crypto.createHash('sha256').update(buf).digest('hex'), bytes: buf.length };
    // `records` where the artifact has a natural row count.
    try {
      if (a.path.endsWith('.jsonl')) out.records = buf.toString('utf8').trim().split('\n').filter((l) => l.trim()).length;
      else if (a.path.endsWith('verdicts.json')) out.records = (JSON.parse(buf.toString('utf8')).items || []).length;
      else if (a.path.endsWith('selection.json')) out.records = (JSON.parse(buf.toString('utf8')).items || []).length;
      else if (a.path.endsWith('ledger.json')) out.records = (JSON.parse(buf.toString('utf8')).clusters || []).length;
      else if (a.path.endsWith('nodes.json') || a.path.endsWith('edges.json')) {
        const j = JSON.parse(buf.toString('utf8'));
        out.records = Array.isArray(j) ? j.length : (j.nodes || j.edges || []).length;
      }
    } catch { /* no natural count */ }
    return out;
  }),
};

const text = JSON.stringify(manifest, null, 2) + '\n';
if (CHECK) {
  const current = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8').replace(/\r\n/g, '\n') : '';
  if (current !== text) { console.error('EXPORT.json is stale - rerun tools/export-manifest.mjs'); process.exit(1); }
  const missing = manifest.artifacts.filter((a) => !a.present).map((a) => a.id);
  console.log(`EXPORT.json fresh: ${manifest.artifacts.length} artifact(s), ${missing.length} not present yet${missing.length ? ` (${missing.join(', ')})` : ''}`);
  process.exit(0);
}
fs.writeFileSync(OUT, text, 'utf8');
const present = manifest.artifacts.filter((a) => a.present).length;
console.log(`wrote EXPORT.json: ${present}/${manifest.artifacts.length} artifact(s) present`);
for (const a of manifest.artifacts) console.log(`  ${a.present ? 'x' : ' '} ${a.id} ${a.path}${a.records !== undefined ? ` (${a.records} rows)` : ''}`);
