// Offline v3 evidence units. No legacy weights, status gate, inference upgrades or top-N caps.
import {createHash} from 'node:crypto';

export const STATE_KEYS = Object.freeze(['acute', 'tardive', 'withdrawal', 'chronic_persistent', 'unspecified']);
export const DOMAINS = Object.freeze(['human', 'animal', 'all']);
export const MODES = Object.freeze(['direct', 'all']);
export const AXES = Object.freeze(['benefit', 'harm', 'tolerability']);
export const PHENOTYPES = Object.freeze(['akathisia', 'akathisia_like', 'dyskinesia', 'tardive_dyskinesia', 'parkinsonism_catalepsy', 'dystonia', 'tremor', 'restlessness_other', 'eps_unspecified', 'biomarker', 'receptor_signaling', 'other']);
export const RELATIONS = Object.freeze(['direct', 'component', 'class', 'target', 'opposite', 'inferred', 'background']);
export const CLAIM_DOMAINS = Object.freeze(['human', 'animal', 'assay', 'computational', 'unspecified']);
export const KINDS = Object.freeze(['benefit', 'harm', 'tolerability_null', 'efficacy_null', 'unassessed', 'mechanism', 'context']);
export const OBSERVED_KINDS = Object.freeze(['benefit', 'harm', 'tolerability_null']);
export const SCORING_RELATIONS = Object.freeze(['direct', 'component', 'class']);
export const SECTIONS = Object.freeze({mech: 'mechanisms', bio: 'biomarkers', human: 'human_reports', inv: 'eps_inventory'});
export class V3ValidationError extends Error {
  constructor(message) { super(`V3 validation: ${message}; no output written.`); this.name = 'V3ValidationError'; }
}
export function requireValid(condition, message) { if (!condition) throw new V3ValidationError(message); }
export const sha256 = value => createHash('sha256').update(value).digest('hex');
// Only ordinary whitespace is normalized: never case, punctuation, hyphens or words.
export const normalizeWhitespace = value => String(value).replace(/\s+/gu, ' ').trim();
export function stableStringify(value) {
  if (value === null || typeof value !== 'object') return JSON.stringify(value);
  if (Array.isArray(value)) return '[' + value.map(stableStringify).join(',') + ']';
  return '{' + Object.keys(value).sort().map(k => JSON.stringify(k) + ':' + stableStringify(value[k])).join(',') + '}';
}
export const canonicalRecordSha256 = record => sha256(stableStringify(record));
export const sourceText = item => ['finding', 'chain', 'marker', 'measure', 'rationale', 'condition', 'what_is_documented']
  .filter(k => typeof item[k] === 'string' && item[k]).map(k => item[k]).join(' — ');
export function extractSourceItems(raw) {
  const items = [];
  for (const state of STATE_KEYS.filter(s => s !== 'unspecified')) {
    const findings = raw.states?.[state]?.findings;
    requireValid(Array.isArray(findings), `source states.${state}.findings must be an array`);
    findings.forEach((item, index) => items.push({key: `${state}/${index}`, section: state, index, sourceSha256: sha256(JSON.stringify(item)), text: sourceText(item), raw: item}));
  }
  for (const [section, field] of Object.entries(SECTIONS)) {
    requireValid(Array.isArray(raw[field]), `source ${field} must be an array`);
    raw[field].forEach((item, index) => items.push({key: `${section}/${index}`, section, index, sourceSha256: sha256(JSON.stringify(item)), text: sourceText(item), raw: item}));
  }
  return items;
}
// Optional supplemental observations resolve only to immutable objects in the full graphs.
export function graphLeafText(value) {
  if (typeof value === 'string') return [value];
  if (!value || typeof value !== 'object') return [];
  return Object.values(value).flatMap(graphLeafText);
}
export function graphCitations(value) {
  const result = [], seen = new Set();
  function visit(node) {
    if (!node || typeof node !== 'object') return;
    if (Array.isArray(node)) { node.forEach(visit); return; }
    for (const [key, child] of Object.entries(node)) {
      if (key === 'citations' && Array.isArray(child)) for (const citation of child) {
        const identity = JSON.stringify(citation);
        if (!seen.has(identity)) { seen.add(identity); result.push(citation); }
      }
      visit(child);
    }
  }
  visit(value);
  return result;
}
export function extractGraphItems(graphs, recordId) {
  const result = [];
  for (const dir of ['graphs', 'graphs2']) for (const collection of ['nodes', 'edges']) {
    const entries = graphs[dir]?.[collection] ?? [];
    requireValid(Array.isArray(entries), `${recordId}/${dir}/${collection}: invalid graph collection`);
    const seen = new Set();
    entries.forEach((raw, index) => {
      requireValid(typeof raw.id === 'string' && raw.id.length > 0 && !raw.id.includes('/') && !seen.has(raw.id), `${recordId}/${dir}/${collection}: missing/duplicate graph id`);
      seen.add(raw.id);
      result.push({key: `${dir}/${collection}/${raw.id}`, section: `${dir}/${collection}`, index, graphId: raw.id,
        sourceType: 'graph', path: `pathways/${dir}/${recordId}.json`, sourceSha256: sha256(JSON.stringify(raw)),
        text: graphLeafText(raw).join(' — '), raw, citations: graphCitations(raw),
        originalGrade: raw.evidence?.grade ?? raw.grade ?? null,
        originalInferred: raw.inferred ?? raw.evidence?.inferred ?? null});
    });
  }
  return result;
}
const sourceCitations = item => item.citations ?? item.raw.citations ?? [];
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const nonempty = value => typeof value === 'string' && value.trim().length > 0;
export function exactSet(actual, expected, label) {
  requireValid(Array.isArray(actual) && Array.isArray(expected), `${label}: expected arrays`);
  requireValid(new Set(actual).size === actual.length, `${label}: duplicate entries`);
  requireValid(actual.length === expected.length && actual.every(x => expected.includes(x)), `${label}: missing/extra entries`);
}
export function claimDisposition(claim) {
  if (!OBSERVED_KINDS.includes(claim.kind)) return `excluded_kind:${claim.kind}`;
  if (!((claim.phenotype === 'akathisia' && claim.domain === 'human') ||
    (claim.phenotype === 'akathisia_like' && claim.domain === 'animal'))) return 'excluded_phenotype_domain';
  if (!SCORING_RELATIONS.includes(claim.relation)) return `excluded_relation:${claim.relation}`;
  return 'eligible';
}
export const isEligibleClaim = claim => claimDisposition(claim) === 'eligible';
// Actual observed endpoint is distinct from whether this row may SCORE the observation.
// A named other-agent/target precedent can supply factual timing without becoming this
// compound's adverse event or numeric support.
export const isObservedAkathisiaEndpoint = claim => OBSERVED_KINDS.includes(claim?.kind) &&
  ((claim.phenotype === 'akathisia' && claim.domain === 'human') ||
   (claim.phenotype === 'akathisia_like' && claim.domain === 'animal'));

// Conservative mechanical evidence guard, NOT an automatic clinical classifier. The accepted
// semantic ledger separately binds human reconciliation of every final record. Full raw context
// (not source section/grade/status) supplies timing evidence; quote checks remain strictly exact.
export function validateSemanticEvidence(claim, item, label, {timingItems = [], forceObservedEndpoint = false} = {}) {
  if (!isObservedAkathisiaEndpoint(claim) || (!isEligibleClaim(claim) && !forceObservedEndpoint)) return;
  const text = normalizeWhitespace(item.text);
  requireValid(/akathisia|\bBARS\b|Barnes.{0,30}(?:scale|score)/iu.test(text), `${label}: observed akathisia endpoint absent from source`);
  if (claim.phenotype === 'akathisia_like') {
    requireValid(/akathisia[\s‐‑–—-]*like/iu.test(text), `${label}: animal akathisia-like model must be explicit in source`);
  }
  const timing = normalizeWhitespace([item, ...timingItems].map(source => source.text + ' ' + JSON.stringify(source.raw.context ?? {})).join(' '));
  const patterns = {
    // Drug-induced, an acute section, treatment duration or experimental induction alone
    // are NOT timing support. These guards can veto, but never assign a state themselves.
    acute: /\bacut(?:e|ely)\b|short[\s-]*latency|(?:shortly|soon|immediately).{0,35}(?:initiat|start|escalat)|(?:onset|emerg|develop|began|appeared|occurred|after|within).{0,55}\b(?:hours?|days?|weeks?)\b|\b\d+\s*(?:h|hr)\b/iu,
    tardive: /tardive[\s-]+akathisia|akathisia.{0,45}(?:identified|described|classified).{0,15}tardive|delayed[\s-]+onset.{0,25}akathisia|akathisia.{0,45}delayed[\s-]+onset|paradoxical.{0,50}(?:dose|reduc)/iu,
    withdrawal: /withdrawal[\s-]*(?:emergent[\s-]*)?akathisia|akathisia.{0,35}(?:emerg|onset|develop).{0,80}(?:reduc|stopp|cessation|discontinu)|(?:emerg|onset|develop).{0,50}akathisia.{0,80}(?:reduc|stopp|cessation|discontinu)|akathisia.{0,90}(?:sole|only|presenting)\s+(?:(?:presenting|clinical)\s+)?(?:symptom|manifestation)\s+of\s+(?:(?!\b(?:resolv\w*|improv\w*|alleviat\w*|revers\w*|disappear\w*|reaction)\b).){0,80}\bwithdrawal\b/iu,
    chronic_persistent: /(?:akathisia.{0,90}(?:persist|last|continu|duration|for)|(?:persist|last|continu).{0,60}akathisia).{0,80}(?:(?<![\d.])(?:>\s*3|[4-9]|[1-9]\d+|four|five|six|seven|eight|nine|ten|eleven|twelve)\s*(?:months?|mos?)\b|(?:[1-9]\d*|one|two|three|four|five|six|several)\s*years?\b|(?:over|more than|longer than)\s*(?:3|three)\s*months?)/iu,
  };
  for (const state of claim.states) if (state !== 'unspecified') {
    requireValid(patterns[state].test(timing), `${label}: specific ${state} timing lacks source support (use unspecified or reconcile explicit source evidence)`);
  }
}

export function validateClaim(claim, item, label = item.key, {semanticGuard = true, timingItems = [], enforceStateContract = true, forceObservedEndpoint = false} = {}) {
  requireValid(object(claim), `${label}: claim must be an object`);
  for (const field of ['quote', 'subject', 'timingBasis', 'context', 'study']) {
    requireValid(nonempty(claim[field]), `${label}: nonempty ${field} required`);
  }
  requireValid(claim.study === claim.study.trim(), `${label}: study must be a canonical trimmed label`);
  if (claim.cluster !== undefined) requireValid(nonempty(claim.cluster) && claim.cluster === claim.cluster.trim(), `${label}: invalid canonical cluster override`);
  for (const [field, allowed] of [['phenotype', PHENOTYPES], ['relation', RELATIONS], ['domain', CLAIM_DOMAINS], ['kind', KINDS]]) {
    requireValid(allowed.includes(claim[field]), `${label}: invalid ${field} ${JSON.stringify(claim[field])}`);
  }
  requireValid(normalizeWhitespace(item.text).includes(normalizeWhitespace(claim.quote)), `${label}: quote is not an exact whitespace-normalized source substring`);
  requireValid(Array.isArray(claim.citationIndices), `${label}: citationIndices required`);
  const citations = sourceCitations(item);
  requireValid(Array.isArray(citations), `${label}: original citations are not an array`);
  requireValid(new Set(claim.citationIndices).size === claim.citationIndices.length && claim.citationIndices.every(i => Number.isSafeInteger(i) && i >= 0 && i < citations.length), `${label}: duplicate/invalid citation index`);
  requireValid(Array.isArray(claim.states) && new Set(claim.states).size === claim.states.length && claim.states.every(s => STATE_KEYS.includes(s)), `${label}: invalid/duplicate states`);
  requireValid(!claim.states.includes('unspecified') || claim.states.length === 1, `${label}: unspecified cannot coexist with a specific state`);
  const observedEndpoint = isObservedAkathisiaEndpoint(claim);
  // A preserved initial review can contain a scientifically inconsistent but well-formed
  // state annotation. Only the loader of historical FIRST-PASS artifacts may disable this
  // cross-field check; accepted reconciled records and every resolver remain strict.
  if (enforceStateContract) requireValid(observedEndpoint ? claim.states.length > 0 : claim.states.length === 0, `${label}: invalid phenotype/domain/kind/state combination`);
  if (claim.timingSourceKeys !== undefined) {
    requireValid(Array.isArray(claim.timingSourceKeys) && new Set(claim.timingSourceKeys).size === claim.timingSourceKeys.length &&
      claim.timingSourceKeys.every(key => nonempty(key) && key !== item.key), `${label}: invalid/duplicate/self timingSourceKeys`);
    requireValid(claim.timingSourceKeys.length === 0 || (observedEndpoint && !claim.states.includes('unspecified')), `${label}: timing references require specific observed endpoint states`);
  }
  if (semanticGuard) validateSemanticEvidence(claim, item, label, {timingItems, forceObservedEndpoint});
  return claim;
}

export function validateRecord(record, input, options = {}) {
  requireValid(object(record) && record.id === input.id, `${input.id}: unknown/mismatched record`);
  requireValid(record.inputSha256 === input.inputSha256, `${input.id}: stale record input fingerprint`);
  requireValid(Array.isArray(record.items), `${input.id}: item decisions required`);
  exactSet(record.items.map(i => i?.key), input.items.map(i => i.key), `${input.id} item coverage`);
  requireValid(record.graphItems === undefined || Array.isArray(record.graphItems), `${input.id}: graphItems must be an optional array`);
  const graphDecisions = record.graphItems ?? [];
  exactSet(graphDecisions.map(i => i?.key), graphDecisions.map(i => i?.key), `${input.id} supplemental graph item uniqueness`);
  const originals = new Map([...input.items, ...(input.graphSources ?? [])].map(i => [i.key, i]));
  const graphKeys = new Set((input.graphSources ?? []).map(i => i.key));
  requireValid(graphDecisions.every(i => graphKeys.has(i.key)), `${input.id}: graphItems reference unknown/unfrozen graph object`);
  const allDecisions = [...record.items, ...graphDecisions], decisionMap = new Map(allDecisions.map(i => [i.key, i]));
  // First establish every referenced source/claim/schema; then permit only validated one-hop
  // timing anchors. The source endpoint/quote/citations are NEVER borrowed from another item.
  for (const decision of allDecisions) {
    const item = originals.get(decision.key), label = `${record.id}/${decision.key}`;
    requireValid(decision.sourceSha256 === item.sourceSha256, `${label}: stale item fingerprint`);
    requireValid(nonempty(decision.reason) && Array.isArray(decision.claims), `${label}: explicit reason and claims[] required`);
    decision.claims.forEach((claim, i) => validateClaim(claim, item, `${label}#${i}`, {...options, semanticGuard: false}));
  }
  for (const decision of allDecisions) decision.claims.forEach((claim, index) => {
    const label = `${record.id}/${decision.key}#${index}`, supportedStates = new Set();
    const timingItems = (claim.timingSourceKeys ?? []).map(key => {
      // Explicit cross-record timing is factual provenance for the SAME observed study,
      // never a mechanism/class inheritance rule. The current item's endpoint cannot borrow.
      const cross = key.match(/^corpus\/([^/]+)\/(.+)$/u);
      let anchorDecision, anchorItem;
      if (cross) {
        const anchorRecord = options.timingRecords?.find(r => r.id === cross[1]);
        const anchorInput = options.timingInputs?.find(r => r.id === cross[1]);
        requireValid(anchorRecord && anchorInput && !(cross[1] === record.id && cross[2] === decision.key), `${label}: unknown/self cross-record timing source ${key}`);
        anchorDecision = [...anchorRecord.items, ...(anchorRecord.graphItems ?? [])].find(i => i.key === cross[2]);
        anchorItem = [...anchorInput.items, ...(anchorInput.graphSources ?? [])].find(i => i.key === cross[2]);
      } else { anchorDecision = decisionMap.get(key); anchorItem = originals.get(key); }
      requireValid(anchorDecision && anchorItem && anchorDecision.sourceSha256 === anchorItem.sourceSha256, `${label}: unknown/unreviewed/stale timing source ${key}`);
      const anchors = anchorDecision.claims.filter(anchor => isObservedAkathisiaEndpoint(anchor) && anchor.relation !== 'inferred' &&
        // Conservative overlap clusters may merge DIFFERENT cohorts. They are not permission
        // to transfer a time course. Require the actual canonical study, tested subject and
        // endpoint kind as well as phenotype/domain; reconciliation still checks context.
        anchor.study === claim.study && normalizeWhitespace(anchor.subject) === normalizeWhitespace(claim.subject) &&
        anchor.kind === claim.kind && anchor.phenotype === claim.phenotype &&
        anchor.domain === claim.domain && !(anchor.timingSourceKeys?.length > 0) &&
        anchor.states.some(state => claim.states.includes(state)));
      requireValid(anchors.length > 0, `${label}: timing source ${key} is not an independent same-study/phenotype/domain/state anchor`);
      for (const anchor of anchors) {
        validateClaim(anchor, anchorItem, `${label} timing anchor ${key}`, {...options, semanticGuard: true, forceObservedEndpoint: true, timingItems: []});
        anchor.states.filter(state => claim.states.includes(state)).forEach(state => supportedStates.add(state));
      }
      return anchorItem;
    });
    if (timingItems.length) requireValid(claim.states.every(state => supportedStates.has(state)), `${label}: timing anchors do not cover every claimed state`);
    validateClaim(claim, originals.get(decision.key), label, {...options,
      ...(timingItems.length > 0 ? {semanticGuard: true, forceObservedEndpoint: true} : {}), timingItems});
  });
  requireValid(object(record.graphReview) && nonempty(record.graphReview.graphs) && nonempty(record.graphReview.graphs2), `${record.id}: both complete graph reviews required`);
  for (const key of ['omissions', 'duplicates', 'cautions', 'disagreements']) {
    requireValid(Array.isArray(record[key]) && record[key].every(nonempty), `${record.id}: ${key} must be an explicit string array`);
  }
  return record;
}
export function validateRecords(records, inputs, options = {}) {
  requireValid(Array.isArray(records) && Array.isArray(inputs), 'records/inputs must be arrays');
  exactSet(records.map(r => r?.id), inputs.map(r => r.id), 'record coverage');
  const map = new Map(inputs.map(r => [r.id, r]));
  const timingOptions = {...options, timingRecords: records, timingInputs: inputs};
  records.forEach(r => validateRecord(r, map.get(r.id), timingOptions));
  return records;
}
export function resolveRecord(record, input, metadata = {}, options = {}) {
  validateRecord(record, input, options);
  const decisions = new Map([...record.items, ...(record.graphItems ?? [])].map(i => [i.key, i]));
  const claims = [], items = [];
  const selectedGraphs = (input.graphSources ?? []).filter(i => decisions.has(i.key)).sort((a, b) => a.key < b.key ? -1 : a.key > b.key ? 1 : 0);
  for (const original of [...input.items, ...selectedGraphs]) {
    const decision = decisions.get(original.key), sourceId = `${record.id}/${original.key}`;
    const claimIds = [];
    decision.claims.forEach((claim, index) => {
      const id = `${sourceId}#${index}`;
      claimIds.push(id);
      claims.push({...claim, id, sourceId,
        ...(claim.timingSourceKeys ? {timingSourceIds: claim.timingSourceKeys.map(key => key.startsWith('corpus/') ? key.slice('corpus/'.length) : `${record.id}/${key}`)} : {}),
        selectedCitations: claim.citationIndices.map(i => sourceCitations(original)[i]),
        eligible: isEligibleClaim(claim), disposition: claimDisposition(claim)});
    });
    items.push({id: sourceId, key: original.key, sourceSha256: original.sourceSha256,
      reason: decision.reason, claimIds, text: original.text, raw: original.raw,
      path: original.path ?? input.files?.akathisia?.path ?? null, section: original.section, index: original.index,
      sourceType: original.sourceType ?? 'raw', ...(original.graphId ? {graphId: original.graphId} : {}),
      originalGrade: original.originalGrade ?? original.raw.grade ?? null,
      originalInferred: original.originalInferred ?? original.raw.inferred ?? null,
      originalContext: original.raw.context ?? null, originalCitations: sourceCitations(original),
      originalStates: original.raw.states ?? (STATE_KEYS.includes(original.section) ? [original.section] : [])});
  }
  return {id: record.id, name: input.name, families: input.families, exposure: metadata.exposure ?? null,
    compound: metadata.compound ?? null, statusByState: metadata.statusByState ?? {}, items, claims,
    cautions: record.cautions, omissions: record.omissions, duplicates: record.duplicates,
    disagreements: record.disagreements, graphReview: record.graphReview, reconciliation: record.reconciliation ?? null, sharedCautions: record.sharedCautions ?? []};
}

// cluster overrides study identity for conservatively merged cohorts; phenotype, domain,
// endpoint kind and state always remain separate. Provenance is a FILTER, never a weight.
export function clusterSignature(claim, state) {
  return JSON.stringify([claim.cluster ?? claim.study, claim.phenotype, claim.domain, claim.kind, state]);
}
const sortedUnique = items => [...new Set(items)].sort();
export function aggregateView(claims, {state, domain = 'human', mode = 'direct', recordId = ''}) {
  requireValid(STATE_KEYS.includes(state) && DOMAINS.includes(domain) && MODES.includes(mode), 'invalid aggregate view');
  const eligible = claims.filter(c => isEligibleClaim(c) && c.states.includes(state) &&
    (domain === 'all' || c.domain === domain) && (mode === 'all' || c.relation === 'direct'));
  const groups = new Map();
  for (const claim of eligible) {
    const key = clusterSignature(claim, state);
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(claim);
  }
  const drivers = {benefit: [], harm: [], tolerability: []};
  for (const [key, rawMembers] of [...groups].sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0)) {
    const members = [...rawMembers].sort((a, b) => a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
    // Select a direct representative whenever available (stable across all/direct views).
    const representative = members.find(c => c.relation === 'direct') ?? members[0];
    const axis = representative.kind === 'tolerability_null' ? 'tolerability' : representative.kind;
    drivers[axis].push({id: `${recordId}/cluster/${sha256(key)}`, key,
      study: representative.study, cluster: representative.cluster ?? representative.study,
      studies: sortedUnique(members.map(c => c.study)), count: 1,
      phenotype: representative.phenotype, domain: representative.domain, kind: representative.kind, state,
      representative, members: members.map(c => c.id), sources: sortedUnique(members.map(c => c.sourceId)),
      relations: sortedUnique(members.map(c => c.relation))});
  }
  const totals = Object.fromEntries(AXES.map(axis => [axis, drivers[axis].length]));
  return {...totals, drivers, counts: {...totals, clusters: groups.size, claims: eligible.length, sources: new Set(eligible.map(c => c.sourceId)).size}};
}
export function aggregateRecords(records) {
  const maxima = Object.fromEntries(STATE_KEYS.map(state => [state,
    Object.fromEntries(DOMAINS.map(domain => [domain,
      Object.fromEntries(MODES.map(mode => [mode, {benefit: 0, harm: 0, tolerability: 0}]))]))]));
  const resolved = records.map(record => {
    const views = {};
    for (const state of STATE_KEYS) {
      views[state] = {};
      for (const domain of DOMAINS) {
        views[state][domain] = {};
        for (const mode of MODES) {
          const view = aggregateView(record.claims, {state, domain, mode, recordId: record.id});
          views[state][domain][mode] = view;
          for (const axis of AXES) maxima[state][domain][mode][axis] = Math.max(maxima[state][domain][mode][axis], view[axis]);
        }
      }
    }
    return {...record, views};
  });
  return {records: resolved, maxima};
}
// Exhaustive post-aggregation coverage/invariant check; also importable for regression tests.
export function validateAggregation({records, maxima}) {
  exactSet(records.map(r => r.id), records.map(r => r.id), 'output record uniqueness');
  const corpusSourceIds = new Set(records.flatMap(record => record.items.map(item => item.id)));
  for (const record of records) {
    exactSet(record.items.map(i => i.id), record.items.map(i => i.id), `${record.id} output source uniqueness`);
    for (const item of record.items) requireValid(item.id === `${record.id}/${item.key}`, `${record.id}: nondeterministic source item id`);
    exactSet(record.claims.map(c => c.id), record.items.flatMap(i => i.claimIds), `${record.id} complete output source/claim coverage`);
    const sources = new Map(record.items.map(i => [i.id, i]));
    for (const claim of record.claims) {
      const source = sources.get(claim.sourceId), index = source?.claimIds.indexOf(claim.id);
      requireValid(source && index >= 0 && claim.id === `${source.id}#${index}`, `${record.id}: nondeterministic/unresolved claim id`);
      requireValid(claim.eligible === isEligibleClaim(claim) && claim.disposition === claimDisposition(claim), `${claim.id}: inconsistent disposition`);
      if (claim.timingSourceKeys) requireValid(stableStringify(claim.timingSourceIds) === stableStringify(claim.timingSourceKeys.map(key => key.startsWith('corpus/') ? key.slice('corpus/'.length) : `${record.id}/${key}`)) &&
        claim.timingSourceIds.every(id => corpusSourceIds.has(id)), `${claim.id}: missing/unresolved timing provenance`);
      requireValid(stableStringify(claim.selectedCitations) === stableStringify(claim.citationIndices.map(i => source.originalCitations[i])), `${claim.id}: selected citations lost or rewritten`);
    }
    for (const state of STATE_KEYS) for (const domain of DOMAINS) for (const mode of MODES) {
      const actual = record.views?.[state]?.[domain]?.[mode];
      const expected = aggregateView(record.claims, {state, domain, mode, recordId: record.id});
      requireValid(stableStringify(actual) === stableStringify(expected), `${record.id}/${state}/${domain}/${mode}: incomplete/miscounted driver/source/cluster coverage`);
      if (mode === 'direct') for (const axis of AXES) {
        const all = record.views[state][domain].all.drivers[axis];
        for (const driver of actual.drivers[axis]) {
          const parent = all.find(c => c.id === driver.id);
          requireValid(parent && driver.members.every(id => parent.members.includes(id)), `${driver.id}: direct is not a true subset`);
        }
      }
    }
  }
  for (const state of STATE_KEYS) for (const domain of DOMAINS) for (const mode of MODES) for (const axis of AXES) {
    requireValid(maxima?.[state]?.[domain]?.[mode]?.[axis] === Math.max(0, ...records.map(r => r.views[state][domain][mode][axis])), `${state}/${domain}/${mode}/${axis}: incorrect maximum`);
  }
  return true;
}
export function tally(items, getKey) {
  const counts = {};
  for (const item of items) { const key = String(getKey(item)); counts[key] = (counts[key] ?? 0) + 1; }
  return Object.fromEntries(Object.entries(counts).sort(([a], [b]) => a < b ? -1 : a > b ? 1 : 0));
}
