#!/usr/bin/env node
// Write EXPORT.json, the wing-export/v1 manifest: the only surface other program wings may import
// from vendor-analysis. DRAFT (2026-10-21): the wing is not yet registered in cureallaka/PROGRAM.json.
//
//   node research/pathways/tools/export-manifest.mjs           write EXPORT.json
//   node research/pathways/tools/export-manifest.mjs --check   exit 1 if EXPORT.json is stale
//
// EXPORT.json sits at the wing root, one level above research/ (since 2026-10-22 everything else lives
// under research/), so artifact paths are written relative to the wing root.
//
// Every artifact carries the sha256 of its bytes so a consumer can verify it at the pinned sha
// (cureallaka tools/program_check.py hashes the git blob). This repo is byte-safe
// (core.autocrlf=false, no .gitattributes), so the working-tree bytes are the blob bytes and are
// hashed as they are. A listed artifact that is missing gets "present": false and no hash.
// Zero OpenEvidence asks; reads local files only.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'); // research/
const WING = path.dirname(ROOT);                                                      // vendor-analysis/
const OUT = path.join(WING, 'EXPORT.json');
const flags = process.argv.slice(2);
if (flags.some(flag => flag !== '--check')) throw new Error('Usage: node research/pathways/tools/export-manifest.mjs [--check]');
const CHECK = flags.includes('--check');

const ARTIFACTS = [
  { id: 'akathisia-evidence-corpus', path: 'research/akathisia-v2-data.js', schema: 'vendor-akathisia-v2-data/1', lane: 'model-recall',
    consumers: ['akalist (after its anchor pass, through this manifest only; akalist README firewall)'],
    description: 'The live akathisia evidence corpus as built for akathisia-v2.html (window.AKATHISIA_V2, from pathways/akathisia/ by build-akathisia-v2.mjs): one record per compound, schema v2.1 or v2.2 per row, with per-state evidence status (acute, tardive, withdrawal, chronic_persistent), sourced findings and existence-checked citations. Evidence-typed, not role-typed: no verdicts, no ranking. v2.1 and v2.2 file absence findings differently; keep the explicit absence flags.' },
  { id: 'akathisia-v21-batch-2026-10-15', path: 'research/pathways/rank/backup-pre-tolerability-20261015-123315/akathisia-v2-data.js', schema: 'vendor-akathisia-v2-data/1', lane: 'model-recall',
    consumers: ['akalist tools/ingest-vendor-v2.mjs (carry-through cross-check of data/akawors/culprit-register.json)'],
    description: 'Frozen serialization of the historical schema v2.1 batch (generated 2026-10-15T01:10:08.413Z), taken before the tolerability pass. It is the only surviving copy of that batch since the 2026-10-15 handoff snapshot left the disk. Same row format as the live corpus without the per-row ver field.' },
  { id: 'akathisia-schema-v2-registration', path: 'research/pathways/AKATHISIA_SCHEMA_V2_REGISTRATION.md', schema: 'markdown', lane: 'design',
    consumers: ['any wing reading the two records artifacts above'],
    description: 'Pre-registration of the v2 record schema, probe protocol and acceptance criteria (written 2026-10-14, before the first v2 ask), with the v2.1 and v2.2 amendments the two batches were asked under.' },
];

const manifest = {
  schema: 'wing-export/v1',
  wing: 'vendor-analysis',
  generator: 'research/pathways/tools/export-manifest.mjs',
  check: 'node research/pathways/tools/export-manifest.mjs --check',
  status: 'draft (2026-10-21): not yet registered in cureallaka/PROGRAM.json; no consumer may rely on it until a pin exists there',
  caveat: 'HYPOTHESIS LANE: mechanism research only; not evidence, not treatment guidance. Every record is an OpenEvidence answer produced and post-processed by LLM sessions; a checked citation exists, it does not prove the claim attached to it. Model consistency, not truth.',
  withheld: [
    { path: 'research/pathways/rank/mpr/', reason: 'The MPR lane has prior exposure to the sealed mechmap comparator: never import it into cureallaka evaluation cycles or treat its scores as evidence (AGENTS.md).' },
    { path: 'research/akathisia-rank-data.js', reason: 'The accepted v3 rank covers only the historical 119 of 241 records and must be re-sealed against the live corpus before it is current; a rank is not an import surface.' },
    { path: 'research/claim-support-data.js', reason: 'Partial: the 529 condition-inventory pairs are not checked.' },
  ],
  artifacts: ARTIFACTS.map(a => {
    const abs = path.join(WING, a.path);
    if (!fs.existsSync(abs)) return { ...a, present: false };
    const buf = fs.readFileSync(abs);
    const out = { ...a, present: true, sha256: crypto.createHash('sha256').update(buf).digest('hex'), bytes: buf.length };
    // `records` where the artifact has a natural row count: the window.AKATHISIA_V2 data files.
    if (a.path.endsWith('-data.js')) {
      const text = buf.toString('utf8');
      const data = JSON.parse(text.slice(text.indexOf('=') + 1, text.lastIndexOf(';')));
      if (!Array.isArray(data.rows) || data.rows.length !== data.n) throw new Error(`${a.path}: rows (${data.rows?.length}) do not match n (${data.n})`);
      out.records = data.rows.length;
      out.record_schema = data.schema;
      out.generated = data.generated;
    }
    return out;
  }),
};

const serialized = JSON.stringify(manifest, null, 2) + '\n';
if (CHECK) {
  const existing = fs.existsSync(OUT) ? fs.readFileSync(OUT, 'utf8') : null;
  if (existing !== serialized) {
    console.error('EXPORT.json is stale or missing (run node research/pathways/tools/export-manifest.mjs)');
    process.exit(1);
  }
  console.log(`EXPORT.json is current (${manifest.artifacts.length} artifacts)`);
} else {
  fs.writeFileSync(OUT, serialized);
  console.log(`wrote EXPORT.json (${manifest.artifacts.length} artifacts)`);
}
