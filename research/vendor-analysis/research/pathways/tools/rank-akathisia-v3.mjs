// Offline v3 builder. Importing this module does not read inputs or write outputs.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {
  STATE_KEYS, DOMAINS, MODES, AXES, sha256, stableStringify, canonicalRecordSha256,
  requireValid, exactSet, extractSourceItems, extractGraphItems, validateRecords, resolveRecord,
  aggregateRecords, validateAggregation, tally,
} from './rank-v3-evidence.mjs';
export {canonicalRecordSha256} from './rank-v3-evidence.mjs';

export const DEFAULT_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
export const REPASS = 'pathways/rank/repass-v3-20261015';
export const DEFAULT_BACKUP = '<work>/akathisia-backup-pre-repass-v3-20261015';
export const FROZEN = Object.freeze({
  manifestSha256: '4292e96a1693c5fe7192a65e4945b155339740d6d9d16ee63d7067d187671116',
  contractSha256: '3aa84e2f875eceb09ac28269a3602a109072cad848dd0479c71187968645c7a3',
  assignmentsSha256: '3aa97c0295bcc60970606cb188b707abc9a2c2c17a6640e20784852a1b54b7ba',
  readingIndexSha256: 'f8fd84b57e563fbc8f84d57459ca19e35520ff18cc4289d68473ad3dd2a9c16e',
  backupManifestSha256: 'c5d1d6919772e14a2a031f6d976b777eac0985446cd4dabcf5133f8eafeb3c1d',
  records: 119, items: 2650, graphFiles: 238, capturedBackupFiles: 446, oldSelectedReferences: 775,
});
const bytes = filename => fs.readFileSync(filename);
const parse = value => JSON.parse(String(value).replace(/^\uFEFF/u, ''));
const load = filename => parse(bytes(filename));
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const text = value => typeof value === 'string' && value.trim().length > 0;
const hashString = value => typeof value === 'string' && /^[a-f0-9]{64}$/u.test(value);
const slash = value => value.replaceAll('\\', '/');
function relativePath(value, label) {
  requireValid(text(value) && !value.includes('\\') && !path.isAbsolute(value) && !/^[A-Za-z]:/u.test(value) &&
    value.split('/').every(p => p && p !== '.' && p !== '..'), `${label}: noncanonical or unsafe relative path`);
  return value;
}
function safeFile(base, relative, label) {
  const filename = path.join(base, relativePath(relative, label));
  const realBase = fs.realpathSync(base), realFile = fs.realpathSync(filename);
  const rel = path.relative(realBase, realFile);
  requireValid(rel && !rel.startsWith('..') && !path.isAbsolute(rel) && fs.statSync(filename).isFile(), `${label}: file escapes input directory or is not regular`);
  return filename;
}
function pinnedFile(base, entry, label) {
  requireValid(object(entry) && hashString(entry.sha256), `${label}: path/hash required`);
  const filename = safeFile(base, entry.path, label), content = bytes(filename);
  requireValid(sha256(content) === entry.sha256, `${label}: stale file ${entry.path}`);
  if (entry.bytes !== undefined) requireValid(content.length === entry.bytes, `${label}: wrong byte count`);
  return content;
}
function parseAssignment(content, variable) {
  const source = String(content).replace(/^\uFEFF/u, '');
  const prefix = `window.${variable}=`;
  // Historical generated files are data, NEVER executed using eval/vm/import.
  const match = source.match(new RegExp('^\\s*window\\.' + variable + '\\s*=\\s*([\\s\\S]*?);?\\s*$'));
  requireValid(match, `${variable}: expected a JSON window assignment (${prefix})`);
  return JSON.parse(match[1].replace(/;\s*$/u, ''));
}
function parseRatings(content) {
  const source = String(content).replace(/^\uFEFF/u, '');
  try { return JSON.parse(source); } catch {
    const fenced = source.match(/```(?:json)?\s*([\s\S]*?)```/u);
    requireValid(fenced, 'historical ratings are not JSON or a single JSON code fence');
    return JSON.parse(fenced[1]);
  }
}

export function verifyBackup({backupDir = DEFAULT_BACKUP} = {}) {
  const manifestBytes = bytes(path.join(backupDir, 'BACKUP-MANIFEST.json'));
  requireValid(sha256(manifestBytes) === FROZEN.backupManifestSha256, 'backup manifest fingerprint changed');
  const manifest = parse(manifestBytes);
  requireValid(manifest.files === FROZEN.capturedBackupFiles && manifest.sources?.length === FROZEN.capturedBackupFiles &&
    Array.isArray(manifest.differences) && manifest.differences.length === 0, 'backup coverage/differences invalid');
  const sources = new Map();
  for (const source of manifest.sources) {
    const relative = slash(source.path);
    requireValid(!sources.has(relative) && source.matchesSnapshot === true, `backup duplicate/unverified entry ${relative}`);
    const entry = {...source, path: relative};
    pinnedFile(backupDir, entry, 'verified Desktop backup');
    sources.set(relative, entry);
  }
  return {backupDir, manifestSha256: sha256(manifestBytes), sources};
}

// Separately checks the manifest binding, live raw/graph bytes, reconstructed item text/hash,
// exact disk inventory, assignments and the immutable Desktop backup. No writes occur here.
export function inspectFrozenInputs({root = DEFAULT_ROOT, backupDir = DEFAULT_BACKUP} = {}) {
  root = path.resolve(root);
  const repassDir = path.join(root, REPASS);
  const manifestBytes = bytes(path.join(repassDir, 'input-manifest.json'));
  const contractBytes = bytes(path.join(repassDir, 'CONTRACT.md'));
  const assignmentsBytes = bytes(path.join(repassDir, 'assignments.json'));
  const readingIndexBytes = bytes(path.join(repassDir, 'reading-index.json'));
  requireValid(sha256(readingIndexBytes) === FROZEN.readingIndexSha256, 'original lossless reading index fingerprint changed');
  requireValid(sha256(manifestBytes) === FROZEN.manifestSha256, 'prereview input-manifest fingerprint changed; do not refresh hashes');
  requireValid(sha256(contractBytes) === FROZEN.contractSha256, 'contract fingerprint changed');
  requireValid(sha256(assignmentsBytes) === FROZEN.assignmentsSha256, 'review assignments fingerprint changed');
  const manifest = parse(manifestBytes), assignments = parse(assignmentsBytes), backup = verifyBackup({backupDir});
  requireValid(manifest.version === 3 && manifest.contractSha256 === FROZEN.contractSha256 && manifest.records?.length === FROZEN.records,
    'manifest version/contract/119-record coverage invalid');
  requireValid(manifest.summary?.records === FROZEN.records && manifest.summary.sourceItems === FROZEN.items && manifest.summary.graphFiles === FROZEN.graphFiles,
    'manifest summary differs from frozen 119/2650/238 inventory');
  exactSet(manifest.records.map(r => r.id), [...backup.sources.keys()].filter(p => /^pathways\/akathisia\/[^/]+\.json$/u.test(p)).map(p => path.basename(p, '.json')), 'manifest vs backup raw inventory');
  const rawById = new Map(), reviewInputs = [];
  let itemCount = 0, graphCount = 0;
  for (const input of manifest.records) {
    requireValid(/^[a-z0-9+_-]+$/u.test(input.id) && text(input.name) && Array.isArray(input.families), 'invalid manifest record identity');
    exactSet(Object.keys(input.files), ['akathisia', 'graphs', 'graphs2'], `${input.id} source file set`);
    const graphObjects = {};
    for (const dir of ['akathisia', 'graphs', 'graphs2']) {
      const entry = input.files[dir], expectedPath = `pathways/${dir}/${input.id}.json`;
      requireValid(entry.path === expectedPath && backup.sources.get(expectedPath)?.sha256 === entry.sha256, `${input.id}: manifest not bound to backed-up ${dir}`);
      const content = pinnedFile(root, entry, `full ${dir}`);
      const source = parse(content);
      if (dir === 'akathisia') rawById.set(input.id, source);
      else { graphCount++; graphObjects[dir] = source; }
    }
    requireValid(input.inputSha256 === sha256(JSON.stringify(input.files)), `${input.id}: record files fingerprint invalid`);
    const actualItems = extractSourceItems(rawById.get(input.id));
    requireValid(stableStringify(actualItems) === stableStringify(input.items), `${input.id}: manifest item coverage/text/raw/hash differs from complete raw source`);
    itemCount += actualItems.length;
    reviewInputs.push({...input, graphSources: extractGraphItems(graphObjects, input.id)});
    // Packets are a frozen review input too; changing their contents is not a new review.
    pinnedFile(repassDir, {path: input.packet, sha256: input.packetSha256, bytes: input.packetBytes}, `${input.id} full reading packet`);
  }
  requireValid(itemCount === FROZEN.items && graphCount === FROZEN.graphFiles, 'full 2650-item/238-graph fingerprint coverage failed');
  const readingIndex = parse(readingIndexBytes);
  requireValid(readingIndex.version === 3 && readingIndex.inputManifestSha256 === sha256(manifestBytes) && Array.isArray(readingIndex.records), 'lossless reading index binding invalid');
  exactSet(readingIndex.records.map(r => r.id), manifest.records.map(r => r.id), 'lossless reading view record coverage');
  let readingBytes = 0, readingLines = 0;
  for (const entry of readingIndex.records) {
    const input = manifest.records.find(r => r.id === entry.id);
    requireValid(entry.packet === `reading/${entry.id}.md` && entry.inputSha256 === input.inputSha256 &&
      entry.sourceItems === input.items.length && entry.losslessReconstruction === true && entry.name === input.name &&
      stableStringify(entry.families) === stableStringify(input.families), `${entry.id}: lossless reading view identity/source binding invalid`);
    const content = pinnedFile(repassDir, {path: entry.packet, sha256: entry.sha256, bytes: entry.bytes}, `${entry.id} original lossless reading view`);
    requireValid(String(content).split('\n').length === entry.lines, `${entry.id}: lossless reading line count changed`);
    readingBytes += content.length;
    readingLines += entry.lines;
  }
  requireValid(readingIndex.summary?.records === FROZEN.records && readingIndex.summary.bytes === readingBytes && readingIndex.summary.lines === readingLines,
    'lossless reading summary coverage invalid');
  const capturedNames = manifest.records.map(r => `${r.id}.json`);
  for (const dir of ['akathisia', 'graphs', 'graphs2']) {
    // The frozen handoff is curated, not the complete website (CONTRACT line 8).
    // Unrelated graph records are not captured-input drift; raw akathisia remains exactly119.
    const names = fs.readdirSync(path.join(root, 'pathways', dir)).filter(f => f.endsWith('.json'));
    exactSet(dir === 'akathisia' ? names : names.filter(f => capturedNames.includes(f)), capturedNames, `${dir} captured live file inventory`);
  }
  requireValid(assignments.version === 3 && Array.isArray(assignments.batches), 'invalid assignments');
  exactSet(assignments.batches.map(b => b.id), assignments.batches.map(b => b.id), 'batch identities');
  exactSet(assignments.batches.flatMap(b => b.records), manifest.records.map(r => r.id), 'all assignments');
  const inventory = manifest.records.map(r => ({id: r.id, inputSha256: r.inputSha256,
    items: r.items.map(i => ({key: i.key, sourceSha256: i.sourceSha256})).sort((a, b) => a.key < b.key ? -1 : 1)})).sort((a, b) => a.id < b.id ? -1 : 1);
  return {root, repassDir, manifest, assignments, rawById, reviewInputs, backup,
    inputManifestSha256: sha256(manifestBytes), contractSha256: sha256(contractBytes), assignmentsSha256: sha256(assignmentsBytes),
    readingIndexSha256: sha256(readingIndexBytes),
    fullInventorySha256: sha256(stableStringify(inventory)), coverage: {records: manifest.records.length, items: itemCount,
      rawFiles: manifest.records.length, graphFiles: graphCount, fullPackets: manifest.records.length, losslessReadingViews: readingIndex.records.length}};
}

function validateReferenceList(entries, base, label) {
  requireValid(Array.isArray(entries) && entries.length > 0, `${label}: nonempty accepted file list required`);
  exactSet(entries.map(e => e?.path), entries.map(e => e?.path), `${label} paths`);
  return entries.map(entry => ({...entry, content: pinnedFile(base, entry, label)}));
}
function sameReferenceSet(actual, expected, label) {
  requireValid(Array.isArray(actual), `${label}: file references required`);
  exactSet(actual.map(e => e?.path), expected.map(e => e.path), `${label} paths`);
  const expectedHashes = new Map(expected.map(e => [e.path, e.sha256]));
  for (const reference of actual) requireValid(reference.sha256 === expectedHashes.get(reference.path), `${label}: hash mismatch ${reference.path}`);
}

// The accepted ledger is a semantic-signoff artifact, not merely an arbitrary hashed file:
// it must accept EVERY exact final record, all original review hashes and this contract/input.
export function validateAcceptedLedgers(ledgers, reconciled, inputs) {
  const final = new Map(reconciled.records.map(r => [r.id, r]));
  const accepted = [];
  for (const {path: ledgerPath, value} of ledgers) {
    if (value?.version !== 3 || value?.status !== 'accepted') continue;
    requireValid(value.inputManifestSha256 === inputs.inputManifestSha256 && value.contractSha256 === inputs.contractSha256,
      `${ledgerPath}: accepted reconciliation not bound to frozen inputs/contract`);
    sameReferenceSet(value.reviewFiles, reconciled.reviewFiles, `${ledgerPath} accepted reviews`);
    requireValid(Array.isArray(value.records) && value.records.length > 0, `${ledgerPath}: explicit accepted record decisions required`);
    for (const decision of value.records) {
      const record = final.get(decision?.id);
      requireValid(record && text(decision.reason) && decision.acceptedRecordSha256 === canonicalRecordSha256(record),
        `${ledgerPath}: absent reason, unknown record or changed semantic decision ${decision?.id}`);
      accepted.push({id: decision.id, ledger: ledgerPath, acceptedRecordSha256: decision.acceptedRecordSha256, reason: decision.reason});
    }
  }
  exactSet(accepted.map(d => d.id), inputs.manifest.records.map(r => r.id), 'accepted semantic reconciliation coverage');
  return accepted;
}

export function loadReconciledInputs(inputs) {
  const filename = path.join(inputs.repassDir, 'reconciled.json'), content = bytes(filename), reconciled = parse(content);
  requireValid(reconciled.version === 3 && reconciled.status === 'reconciled' && reconciled.inputManifestSha256 === inputs.inputManifestSha256 &&
    reconciled.contractSha256 === inputs.contractSha256, 'reconciled version/status/frozen bindings invalid');
  const expectedPaths = inputs.assignments.batches.map(b => `reviews/${b.id}.json`).sort();
  requireValid(Array.isArray(reconciled.reviewFiles), 'accepted review file references required');
  exactSet(reconciled.reviewFiles.map(e => e?.path), expectedPaths, 'exact accepted review file set for all assignments');
  exactSet(fs.readdirSync(path.join(inputs.repassDir, 'reviews')).filter(f => f.endsWith('.json')).map(f => `reviews/${f}`), expectedPaths, 'original review directory JSON file set');
  const reviews = validateReferenceList(reconciled.reviewFiles, inputs.repassDir, 'original reviews');
  const originals = [];
  for (const review of reviews) {
    const value = parse(review.content), batch = inputs.assignments.batches.find(b => `reviews/${b.id}.json` === review.path);
    requireValid(value.version === 3 && value.batch === batch.id && value.reviewerRoute === inputs.assignments.reviewerRoute &&
      value.inputManifestSha256 === inputs.inputManifestSha256, `${review.path}: original review identity/input binding invalid`);
    requireValid(Array.isArray(value.records), `${review.path}: original record list required`);
    exactSet(value.records.map(r => r?.id), batch.records, `${review.path} original assigned record coverage`);
    // First-pass clinical mistakes may be corrected, but their preserved source references,
    // quotes, citations, item decisions and enum/state structure must still be well formed.
    validateRecords(value.records, inputs.reviewInputs.filter(r => batch.records.includes(r.id)), {semanticGuard: false, enforceStateContract: false});
    originals.push(...value.records);
  }
  validateRecords(originals, inputs.reviewInputs, {semanticGuard: false, enforceStateContract: false});
  const firstPassContractIssues = [];
  for (const record of originals) {
    try { validateRecords([record], inputs.reviewInputs.filter(i => i.id === record.id), {semanticGuard: false}); }
    catch (error) { firstPassContractIssues.push({id: record.id, issue: error.message}); }
  }
  // Initial-review semantic mistakes remain immutable historical artifacts, not accepted
  // claims. The final corrected records MUST pass the complete state and timing contract.
  validateRecords(reconciled.records, inputs.reviewInputs);
  const reconciliationFiles = validateReferenceList(reconciled.reconciliationFiles, inputs.repassDir, 'accepted reconciliation files');
  if (firstPassContractIssues.length > 0) {
    requireValid(reconciliationFiles.some(f => f.path === 'FIRST-PASS-VALIDATION.md'), 'initial review contract issues require separately hash-accepted FIRST-PASS-VALIDATION.md; final records remain strict');
  }
  if ([...originals, ...reconciled.records].some(r => r.graphItems?.length > 0)) {
    requireValid(reconciliationFiles.some(f => f.path === 'GRAPH-ADDENDUM.md'), 'supplemental graph decisions require separately hash-accepted GRAPH-ADDENDUM.md');
  }
  if ([...originals, ...reconciled.records].some(r => [...r.items, ...(r.graphItems ?? [])].some(i => i.claims.some(c => c.timingSourceKeys?.length > 0)))) {
    requireValid(reconciliationFiles.some(f => f.path === 'TIMING-ADDENDUM.md'), 'one-hop timing provenance requires separately hash-accepted TIMING-ADDENDUM.md');
  }
  const ledgers = [];
  for (const file of reconciliationFiles) {
    requireValid(!file.path.startsWith('reviews/') && !['reconciled.json', 'input-manifest.json', 'CONTRACT.md', 'assignments.json', 'review-audit.json', 'before-after.json'].includes(file.path),
      `reconciliation file is not a separate reconciliation artifact: ${file.path}`);
    if (file.path.endsWith('.json')) ledgers.push({path: file.path, value: parse(file.content)});
  }
  const accepted = validateAcceptedLedgers(ledgers, reconciled, inputs);
  return {reconciled, originals, accepted, firstPassContractIssues, reconciledSha256: sha256(content)};
}

export function historicalBaseline(inputs) {
  const {backup, root, manifest} = inputs;
  const readBackup = relative => {
    const entry = backup.sources.get(relative);
    requireValid(entry, `verified backup missing ${relative}`);
    return pinnedFile(backup.backupDir, entry, 'historical baseline');
  };
  const oldRank = parseAssignment(readBackup('akathisia-rank-data.js'), 'AKATHISIA_RANK');
  const oldV2 = parseAssignment(readBackup('akathisia-v2-data.js'), 'AKATHISIA_V2');
  pinnedFile(root, backup.sources.get('akathisia-v2-data.js'), 'unchanged live v2 metadata');
  exactSet(oldV2.rows.map(r => r.id), manifest.records.map(r => r.id), 'backup v2 row coverage');
  const oldRatings = [];
  for (const [relative, entry] of backup.sources) if (/^pathways\/rank\/ratings-v2\/ratings-[^/]+\.json$/u.test(relative)) {
    pinnedFile(root, entry, 'unchanged original ratings-v2');
    const ratings = parseRatings(readBackup(relative));
    requireValid(Array.isArray(ratings), `backup rating array required ${relative}`);
    oldRatings.push(...ratings);
  }
  exactSet(oldRatings.map(r => r.id), manifest.records.map(r => r.id), 'original ratings-v2 record coverage');
  const expectedRatingFiles = [...backup.sources.keys()].filter(p => /^pathways\/rank\/ratings-v2\/ratings-[^/]+\.json$/u.test(p)).map(p => path.basename(p));
  exactSet(fs.readdirSync(path.join(root, 'pathways/rank/ratings-v2')).filter(f => /^ratings-.*\.json$/u.test(f)), expectedRatingFiles, 'original ratings-v2 file set');
  const sources = new Map(manifest.records.map(r => [r.id, new Set(r.items.map(i => i.key))]));
  const references = [];
  for (const rating of oldRatings) for (const state of STATE_KEYS.filter(s => s !== 'unspecified')) {
    for (const direction of ['anti', 'pro']) for (const anchor of rating.st?.[state]?.[direction] ?? []) {
      const key = `${anchor.s}/${anchor.i}`;
      requireValid(sources.get(rating.id).has(key), `old selected reference not found in complete source ${rating.id}/${key}`);
      references.push({id: rating.id, state, direction, key, sourceId: `${rating.id}/${key}`, provenance: anchor.prov});
    }
  }
  requireValid(references.length === FROZEN.oldSelectedReferences, 'backup old 775 selected references changed');
  for (const state of STATE_KEYS.filter(s => s !== 'unspecified')) {
    const view = oldRank.states?.[state];
    requireValid(view && Array.isArray(view.rows) && Array.isArray(view.nosig), `backup rank missing state ${state}`);
    exactSet([...view.rows, ...view.nosig].map(r => r.id), manifest.records.map(r => r.id), `backup ${state} coverage`);
  }
  return {oldRank, metadata: new Map(oldV2.rows.map(r => [r.id, r])), references,
    rankSha256: backup.sources.get('akathisia-rank-data.js').sha256, against: oldV2.generated};
}

function makeAudits(data, inputs, final, baseline) {
  const allClaims = data.records.flatMap(r => r.claims), allItems = data.records.flatMap(r => r.items);
  const selected = new Set(baseline.references.map(r => r.sourceId));
  const itemCoverage = allItems.map(item => {
    const claims = allClaims.filter(c => c.sourceId === item.id);
    return {id: item.id, sourceType: item.sourceType, oldSelectedReferences: baseline.references.filter(r => r.sourceId === item.id).length,
      claims: claims.length, eligibleClaims: claims.filter(c => c.eligible).length,
      disposition: claims.length === 0 ? 'reviewed_no_claim' : claims.some(c => c.eligible) ? 'eligible' : 'reviewed_excluded'};
  });
  const clusters = data.records.flatMap(record => STATE_KEYS.flatMap(state => AXES.flatMap(axis =>
    record.views[state].all.all.drivers[axis].map(cluster => ({recordId: record.id, ...cluster})))));
  const overlaps = new Map();
  for (const cluster of clusters) {
    if (!overlaps.has(cluster.key)) overlaps.set(cluster.key, []);
    overlaps.get(cluster.key).push({recordId: cluster.recordId, clusterId: cluster.id, studies: cluster.studies, members: cluster.members});
  }
  const originalById = new Map(final.originals.map(r => [r.id, r]));
  const changedRecords = final.reconciled.records.filter(r => canonicalRecordSha256(r) !== canonicalRecordSha256(originalById.get(r.id))).map(r => r.id).sort();
  const counts = {
    records: data.records.length, reviewedItems: allItems.filter(i => i.sourceType === 'raw').length,
    supplementalGraphItems: allItems.filter(i => i.sourceType === 'graph').length, sourceDecisions: allItems.length,
    oldSelectedReferences: baseline.references.length,
    oldSelectedUniqueItems: selected.size, oldSelectedItemsReviewed: itemCoverage.filter(i => selected.has(i.id)).length,
    oldSelectedItemsWithoutClaims: itemCoverage.filter(i => selected.has(i.id) && i.claims === 0).length,
    oldSelectedItemsExcludedFromNumeric: itemCoverage.filter(i => selected.has(i.id) && i.eligibleClaims === 0).length,
    freshItemsReviewed: itemCoverage.filter(i => i.sourceType === 'raw' && !selected.has(i.id)).length,
    freshItemsWithEligibleClaims: itemCoverage.filter(i => i.sourceType === 'raw' && !selected.has(i.id) && i.eligibleClaims > 0).length,
    supplementalGraphItemsWithEligibleClaims: itemCoverage.filter(i => i.sourceType === 'graph' && i.eligibleClaims > 0).length,
    claims: allClaims.length, eligibleClaims: allClaims.filter(c => c.eligible).length,
    claimsWithTimingProvenance: allClaims.filter(c => c.timingSourceKeys?.length > 0).length,
    noClaimItems: itemCoverage.filter(i => i.claims === 0).length,
    dedupGroups: clusters.length, multiRepresentationGroups: clusters.filter(c => c.members.length > 1).length,
    claimStateMemberships: clusters.reduce((n, c) => n + c.members.length, 0),
    recordsWithoutEligibleClaims: data.records.filter(r => !r.claims.some(c => c.eligible)).length,
  };
  const audit = {
    version: 3, generated: data.generated, against: data.against, method: data.method, coverage: data.coverage,
    counts, byPhenotype: tally(allClaims, c => c.phenotype), byKind: tally(allClaims, c => c.kind),
    byDomain: tally(allClaims, c => c.domain), byRelation: tally(allClaims, c => c.relation),
    byDisposition: tally(allClaims, c => c.disposition), originalGradeMetadata: tally(allItems, i => i.originalGrade),
    oldSelectedReferences: baseline.references, items: itemCoverage,
    claims: allClaims.map(c => ({id: c.id, sourceId: c.sourceId, disposition: c.disposition, study: c.study,
      cluster: c.cluster ?? c.study, phenotype: c.phenotype, domain: c.domain, relation: c.relation, kind: c.kind, states: c.states,
      ...(c.timingSourceKeys ? {timingSourceKeys: c.timingSourceKeys, timingSourceIds: c.timingSourceIds} : {})})), 
    dedupGroups: clusters, crossRecordOverlaps: [...overlaps].filter(([, v]) => new Set(v.map(x => x.recordId)).size > 1)
      .map(([key, records]) => ({key, records})).sort((a, b) => a.key < b.key ? -1 : 1),
    reconciliation: {reviewFiles: final.reconciled.reviewFiles, reconciliationFiles: final.reconciled.reconciliationFiles,
      firstPassContractIssues: final.firstPassContractIssues, changedRecords, accepted: final.accepted},
    caveats: ['Counts are claim/study support units, not independent studies, incidence, certainty, benefit magnitude or a clinical ranking.',
      'Cross-row overlaps cannot be summed as independent evidence. Graph hypotheses never score; explicit frozen graph observations require supplemental decisions and reconciliation.',
      'Quote/citation validation proves traceability, not independent verification of the cited publication.'],
  };
  const beforeAfter = {
    version: 3, generated: data.generated, baseline: {path: slash(path.join(inputs.backup.backupDir, 'akathisia-rank-data.js')),
      sha256: baseline.rankSha256, backupManifestSha256: inputs.backup.manifestSha256, verifiedFiles: FROZEN.capturedBackupFiles,
      generated: baseline.oldRank.generated},
    warning: 'Historical weighted scores and v3 cluster counts are DIFFERENT UNITS. No weighted-score invariance or numeric delta is asserted.',
    counts, records: data.records.map(record => ({id: record.id, name: record.name,
      changedInReconciliation: changedRecords.includes(record.id),
      oldSelectedReferences: baseline.references.filter(r => r.id === record.id).length,
      reviewedItems: record.items.filter(i => i.sourceType === 'raw').length,
      supplementalGraphItems: record.items.filter(i => i.sourceType === 'graph').length,
      claims: record.claims.length, eligibleClaims: record.claims.filter(c => c.eligible).length,
      historicalWeightedByState: Object.fromEntries(STATE_KEYS.filter(s => s !== 'unspecified').map(state => {
        const old = [...baseline.oldRank.states[state].rows, ...baseline.oldRank.states[state].nosig].find(r => r.id === record.id);
        return [state, {benefit: old.anti, harm: old.pro, tolerability: old.tolerability,
          benefitDirect: old.anti_d, harmDirect: old.pro_d, tolerabilityDirect: old.tolerability_d,
          status: baseline.metadata.get(record.id).states?.[state]?.status ?? null}];
      })),
      v3Counts: Object.fromEntries(STATE_KEYS.map(state => [state, Object.fromEntries(DOMAINS.map(domain => [domain,
        Object.fromEntries(MODES.map(mode => [mode, Object.fromEntries(AXES.map(axis => [axis, record.views[state][domain][mode][axis]]))]))]))])),
      omissions: record.omissions, duplicates: record.duplicates, cautions: record.cautions, disagreements: record.disagreements,
    })),
  };
  return {audit, beforeAfter};
}

export function buildV3({root = DEFAULT_ROOT, backupDir = DEFAULT_BACKUP, generated = new Date().toISOString()} = {}) {
  requireValid(typeof generated === 'string' && Number.isFinite(Date.parse(generated)), 'invalid generation timestamp');
  const inputs = inspectFrozenInputs({root, backupDir});
  const final = loadReconciledInputs(inputs), baseline = historicalBaseline(inputs);
  const byId = new Map(final.reconciled.records.map(r => [r.id, r]));
  const resolved = inputs.reviewInputs.map(input => {
    const raw = inputs.rawById.get(input.id), metadata = baseline.metadata.get(input.id);
    return resolveRecord(byId.get(input.id), input, {exposure: metadata.exposure, compound: raw.compound,
      statusByState: Object.fromEntries(STATE_KEYS.filter(s => s !== 'unspecified').map(s => [s, raw.states[s].evidence_status ?? null]))},
      {timingRecords: final.reconciled.records, timingInputs: inputs.reviewInputs});
  });
  const aggregate = aggregateRecords(resolved);
  validateAggregation(aggregate);
  const method = {
    unit: 'one deduplicated study/claim cluster per record, phenotype, domain, kind and state',
    identity: 'claim.cluster || claim.study', aggregation: 'identical group/count algorithm for direct and all; direct filters members first',
    eligible: {human: 'akathisia', animal: 'akathisia_like', kinds: ['benefit', 'harm', 'tolerability_null'], relations: ['direct', 'component', 'class']},
    grade: 'preserved source metadata, never a weight', evidenceStatus: 'historical context, never a gate',
    defaultDomain: 'human', defaultMode: 'direct', zero: 'no eligible evidence in this view; unknown, never proof of no risk',
    whitespaceNormalization: 'collapse JavaScript Unicode whitespace runs to a single space and trim; no other normalization',
    inputManifestSha256: inputs.inputManifestSha256, contractSha256: inputs.contractSha256,
    assignmentsSha256: inputs.assignmentsSha256, readingIndexSha256: inputs.readingIndexSha256, fullInventorySha256: inputs.fullInventorySha256,
    reconciledSha256: final.reconciledSha256, reviewFiles: final.reconciled.reviewFiles,
    reconciliationFiles: final.reconciled.reconciliationFiles, backupManifestSha256: inputs.backup.manifestSha256,
  };
  const data = {version: 3, generated, against: baseline.against, rubric: 'rank/repass-v3-20261015/CONTRACT.md', method,
    coverage: {...inputs.coverage, reviewFiles: final.reconciled.reviewFiles.length, originalRecords: final.originals.length,
      acceptedRecords: final.accepted.length, originalItems: final.originals.reduce((n, r) => n + r.items.length, 0),
      supplementalGraphItems: resolved.reduce((n, r) => n + r.items.filter(i => i.sourceType === 'graph').length, 0),
      originalSupplementalGraphItems: final.originals.reduce((n, r) => n + (r.graphItems?.length ?? 0), 0),
      sourceDecisions: resolved.reduce((n, r) => n + r.items.length, 0),
      claims: resolved.reduce((n, r) => n + r.claims.length, 0)},
    stateKeys: [...STATE_KEYS], domains: [...DOMAINS], records: aggregate.records, maxima: aggregate.maxima, problems: [], unrated: []};
  const {audit, beforeAfter} = makeAudits(data, inputs, final, baseline);
  return {data, audit, beforeAfter, reconciledSha256: final.reconciledSha256,
    options: {root: inputs.root, backupDir: inputs.backup.backupDir, generated}};
}

// Only three final outputs. All validation/serialization is complete before any output write.
// Staged same-directory files + per-file atomic renames + rollback on ordinary I/O errors;
// no filesystem can promise a crash-atomic transaction across three separate paths.
export function writeBuild(build, {approvedReconciledSha256} = {}) {
  requireValid(hashString(approvedReconciledSha256) && approvedReconciledSha256 === build.reconciledSha256,
    'explicit approval of the exact reconciled.json SHA256 is required to write');
  // Recheck live/review/ledger/baseline bytes and prevent writing mutated or stale API results.
  const checked = buildV3(build.options);
  requireValid(checked.reconciledSha256 === approvedReconciledSha256 &&
    stableStringify([checked.data, checked.audit, checked.beforeAfter]) === stableStringify([build.data, build.audit, build.beforeAfter]),
    'build changed since validation/approval');
  const outputs = [
    {file: path.join(checked.options.root, 'akathisia-rank-data.js'), content: 'window.AKATHISIA_RANK=' + JSON.stringify(checked.data) + ';\n'},
    {file: path.join(checked.options.root, REPASS, 'review-audit.json'), content: JSON.stringify(checked.audit, null, 2) + '\n'},
    {file: path.join(checked.options.root, REPASS, 'before-after.json'), content: JSON.stringify(checked.beforeAfter, null, 2) + '\n'},
  ];
  const token = `.v3-${process.pid}-${Date.now()}-${Math.random().toString(16).slice(2)}`;
  const staged = [], replaced = [];
  let rollbackFailed = false;
  try {
    for (const output of outputs) {
      const temp = output.file + token + '.tmp';
      staged.push(temp);
      const descriptor = fs.openSync(temp, 'wx');
      try { fs.writeFileSync(descriptor, output.content); fs.fsyncSync(descriptor); } finally { fs.closeSync(descriptor); }
    }
    for (let index = 0; index < outputs.length; index++) {
      const output = outputs[index], rollback = output.file + token + '.rollback';
      const existed = fs.existsSync(output.file);
      if (existed) fs.copyFileSync(output.file, rollback, fs.constants.COPYFILE_EXCL);
      const replacement = {file: output.file, rollback, existed, committed: false};
      replaced.push(replacement);
      fs.renameSync(staged[index], output.file);
      replacement.committed = true;
    }
  } catch (error) {
    const failures = [];
    for (const entry of [...replaced].reverse()) if (entry.committed) {
      try { if (entry.existed) fs.renameSync(entry.rollback, entry.file); else fs.unlinkSync(entry.file); }
      catch (rollbackError) { failures.push(`${entry.file}: ${rollbackError.message}`); }
    }
    if (failures.length) {
      rollbackFailed = true;
      throw new Error(`Output I/O failure: ${error.message}; rollback also failed: ${failures.join('; ')}. Retain .rollback files for recovery.`);
    }
    throw error;
  } finally {
    for (const temp of staged) if (fs.existsSync(temp)) fs.unlinkSync(temp);
    // Preserve any backup whose target is absent; never discard the last original copy.
    for (const entry of replaced) if (!rollbackFailed && fs.existsSync(entry.rollback) && fs.existsSync(entry.file)) fs.unlinkSync(entry.rollback);
  }
  return outputs.map(o => o.file);
}

export function main(args = process.argv.slice(2)) {
  const allowed = new Set(['--check', '--write', '--approve-reconciled', '--root', '--backup', '--generated', '--help']);
  const values = {}, flags = new Set();
  for (let i = 0; i < args.length; i++) {
    const flag = args[i];
    requireValid(allowed.has(flag) && !flags.has(flag), `unknown/duplicate CLI option ${flag}`);
    flags.add(flag);
    if (['--approve-reconciled', '--root', '--backup', '--generated'].includes(flag)) {
      requireValid(text(args[i + 1]) && !args[i + 1].startsWith('--'), `missing value ${flag}`);
      values[flag] = args[++i];
    }
  }
  if (flags.has('--help')) {
    console.log('Usage: node pathways/tools/rank-akathisia-v3.mjs [--check] [--root DIR] [--backup DIR] [--generated ISO]\n' +
      'Write ONLY after reconciliation/hash approval: --write --approve-reconciled SHA256\n' +
      'Default is validation-only. No final build should run before reviews and reconciliation are complete.');
    return;
  }
  requireValid(!(flags.has('--check') && flags.has('--write')), '--check and --write are mutually exclusive');
  const build = buildV3({root: values['--root'] ?? DEFAULT_ROOT, backupDir: values['--backup'] ?? DEFAULT_BACKUP,
    ...(values['--generated'] ? {generated: values['--generated']} : {})});
  if (flags.has('--write')) {
    const files = writeBuild(build, {approvedReconciledSha256: values['--approve-reconciled']});
    console.log('Wrote:', files.join(', '));
  }
  console.log(JSON.stringify({mode: flags.has('--write') ? 'write' : 'check-only', reconciledSha256: build.reconciledSha256,
    coverage: build.data.coverage, counts: build.audit.counts}, null, 2));
  return build;
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  try { main(); } catch (error) { console.error(error.message); process.exitCode = 1; }
}
