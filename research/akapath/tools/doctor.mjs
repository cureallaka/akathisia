#!/usr/bin/env node
// Preflight. "Foundationally sound before starting" needs to be checkable, not
// asserted - so this runs the checks and exits non-zero if any fail.
//
//   node tools/doctor.mjs [--offline]
//
// The self-tests matter most: they prove docs/SCORING.md and lib/score.mjs still
// agree, and that the validator actually rejects bad records. Those two silently
// drifting apart is how a corpus like this goes wrong without anyone noticing.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createRequire } from 'node:module';
import { DIRS, ENUMS, SCHEMA, readJSON, argFlag, ensureDirs, loadPathways } from './lib/core.mjs';
import { scorePathway, SCORER_VERSION } from './lib/score.mjs';
import { fitToBudget } from './lib/review-text.mjs';
import { validatePathway } from './lib/validate.mjs';
import { buildCensus } from './lib/census.mjs';
import { designClassFor, verdictFor, UNRESOLVED } from './pubtype-audit.mjs';
import { ledgerStatus, LIMITS, MODEL, PROVIDER } from './lib/llm.mjs';
import { spawnSync } from 'node:child_process';
import { DEFAULT_RUN, runIdFromArgv, resolveFalsifyRun, relPaths } from './lib/falsify-run.mjs';

const OFFLINE = !!argFlag('offline', false);
let failures = 0, warnings = 0;

const ok   = (m, d = '') => console.log(`  \x1b[32mPASS\x1b[0m  ${m}${d ? `  ${d}` : ''}`);
const bad  = (m, d = '') => { failures++; console.log(`  \x1b[31mFAIL\x1b[0m  ${m}${d ? `  ${d}` : ''}`); };
const warn = (m, d = '') => { warnings++; console.log(`  \x1b[33mWARN\x1b[0m  ${m}${d ? `  ${d}` : ''}`); };

function section(t) { console.log(`\n${t}`); }

function checkStructure() {
  section('Structure');
  ensureDirs(); // a missing working directory is not a diagnosis, it is a chore
  const major = Number(process.versions.node.split('.')[0]);
  major >= 20 ? ok('node >= 20', `v${process.versions.node}`) : bad('node >= 20 required', `found v${process.versions.node}`);

  for (const [k, d] of Object.entries(DIRS)) {
    fs.existsSync(d) ? ok(`dir ${k}`) : bad(`dir ${k} missing`, d);
  }
  for (const f of ['docs/PHENOTYPES.md', 'docs/SCORING.md', 'schema/enums.json', 'schema/pathway.schema.json', 'frontier/domains.json']) {
    fs.existsSync(path.join(DIRS.root, f)) ? ok(`file ${f}`) : bad(`file ${f} missing`);
  }
  try {
    const d = readJSON(path.join(DIRS.frontier, 'domains.json')).domains;
    const ids = d.map((x) => x.id);
    new Set(ids).size === ids.length ? ok(`frontier domains`, `${ids.length} unique`) : bad('duplicate domain ids');
  } catch (e) { bad('domains.json unreadable', e.message); }

  // Write test - catches a read-only or permission-blocked folder before a run
  // spends requests only to fail at the last step.
  try {
    const p = path.join(DIRS.pathways, '.writetest');
    fs.writeFileSync(p, 'x'); fs.unlinkSync(p);
    ok('pathways/ is writable');
  } catch (e) { bad('pathways/ not writable', e.message); }
}

function checkVocab() {
  section('Vocabulary and schema');
  const tiers = ENUMS.evidence_tiers;
  const weights = Object.keys(ENUMS.evidence_tier_weights);
  const missing = tiers.filter((t) => !weights.includes(t));
  missing.length ? bad('evidence tiers without a weight', missing.join(', ')) : ok('every evidence tier has a weight');

  // Every x-enum reference in the schema must resolve, or validation silently
  // passes values it was supposed to police.
  const unresolved = [];
  (function scan(node, trail) {
    if (!node || typeof node !== 'object') return;
    if (node['x-enum'] && !ENUMS[node['x-enum']]) unresolved.push(`${trail} -> ${node['x-enum']}`);
    for (const [k, v] of Object.entries(node)) scan(v, `${trail}/${k}`);
  })(SCHEMA, '');
  unresolved.length ? bad('schema x-enum refs not in enums.json', unresolved.join(', ')) : ok('all schema x-enum refs resolve');

  ENUMS.phenotypes.length === 4 ? ok('four phenotypes', ENUMS.phenotypes.join(', ')) : bad('expected exactly 4 phenotypes');
}

// The numbers here are lifted straight from the worked-examples table in
// docs/SCORING.md. If this fails, the documentation and the scorer disagree.
function checkScorer() {
  section('Scorer self-test (against docs/SCORING.md)');
  const mk = (a, t, w, c) => ({
    phenotype_ratings: {
      acute: { effect: a, confidence: 1, rationale: 'x' },
      tardive: { effect: t, confidence: 1, rationale: 'x' },
      withdrawal: { effect: w, confidence: 1, rationale: 'x' },
      chronic: { effect: c, confidence: 1, rationale: 'x' },
    }, evidence: [],
  });
  const cases = [
    ['flat restorative  +3/+3/+3/+3', mk(3, 3, 3, 3), 66.5],
    ['narrow but strong +5/+5/ 0/ 0', mk(5, 5, 0, 0), 32.1],
    ['broad and mild    +2/+2/+2/+2', mk(2, 2, 2, 2), 49.8],
    ['anticholinergic   +4/-3/ 0/-1', mk(4, -3, 0, -1), 0.0],
    ['withdrawal-only    0/ 0/+5/+1', mk(0, 0, 5, 1), 16.3],
    ['all unknown        0/ 0/ 0/ 0', mk(0, 0, 0, 0), 0.0],
  ];
  for (const [name, p, expect] of cases) {
    const got = scorePathway(p).breadth_score;
    Math.abs(got - expect) < 0.05 ? ok(name, `= ${got}`) : bad(name, `expected ${expect}, got ${got}`);
  }

  // The headline property the whole ranking rests on.
  const flat = scorePathway(mk(3, 3, 3, 3)).breadth_score;
  const narrow = scorePathway(mk(5, 5, 0, 0)).breadth_score;
  flat > narrow * 1.5
    ? ok('breadth beats intensity', `flat ${flat} vs narrow ${narrow}`)
    : bad('breadth does not dominate intensity', `flat ${flat} vs narrow ${narrow}`);

  // A fabricated citation must not be able to lift evidence_strength.
  const withFake = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'rct_human_akathisia', claim: 'x', citations: [{ pmid: '99999999', verification: { state: 'not_found' } }] }],
  };
  scorePathway(withFake).evidence_strength === 0
    ? ok('unverified citations excluded from evidence_strength')
    : bad('a not_found citation still counted toward evidence_strength');

  // An uncited claim to a human tier is recall, not literature - it must decay.
  const uncitedRct = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'rct_human_adjacent', claim: 'x', citations: [{ pmid: null, verification: { state: 'no_pmid' } }] }],
  };
  const gotUncited = scorePathway(uncitedRct).evidence_strength;
  Math.abs(gotUncited - 0.05) < 0.001
    ? ok('uncited human tier decays to mechanistic_inference', `= ${gotUncited}`)
    : bad('uncited human tier carried claimed weight', `expected 0.05, got ${gotUncited}`);

  // One verified citation supports the entry's full claimed tier.
  const verifiedRct = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'rct_human_adjacent', claim: 'x', citations: [{ pmid: '12345678', verification: { state: 'verified' } }] }],
  };
  const gotVerified = scorePathway(verifiedRct).evidence_strength;
  Math.abs(gotVerified - 0.85) < 0.001
    ? ok('verified citation carries claimed tier', `= ${gotVerified}`)
    : bad('verified citation failed to carry tier weight', `expected 0.85, got ${gotVerified}`);

  // A record with both an uncited RCT and cited animal work ranks on the real one.
  const mixed = {
    ...mk(3, 3, 3, 3),
    evidence: [
      { tier: 'rct_human_akathisia', claim: 'unverifiable RCT claim', citations: [] },
      { tier: 'animal_adjacent', claim: 'cited rodent work', citations: [{ pmid: '23456789', verification: { state: 'verified' } }] },
    ],
  };
  const gotMixed = scorePathway(mixed).evidence_strength;
  Math.abs(gotMixed - 0.25) < 0.001 && scorePathway(mixed).best_evidence_tier === 'animal_adjacent'
    ? ok('best supported tier wins over unsupported claims', `= ${gotMixed} (animal_adjacent)`)
    : bad('unsupported claim outranked cited evidence', `evid=${gotMixed}, best=${scorePathway(mixed).best_evidence_tier}`);

  // --- score/1.2.0 worked examples (docs/SCORING.md) ---

  // Worked example (a): the record's ONLY verified entry is a refuting RCT.
  // Under score/1.1.0 this evidence carried weight 1.0 and RAISED
  // translational_readiness to 66.5. Under 1.2.0 it contributes to
  // contradiction_strength instead: evidence_strength falls to 0 (no surviving
  // supports-side entry), contradiction_strength = 1.0, translational = 0.
  const refutesOnly = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'rct_human_akathisia', claim: 'x', direction: 'refutes', citations: [{ pmid: '34567890', verification: { state: 'verified' } }] }],
  };
  const gotA = scorePathway(refutesOnly);
  gotA.evidence_strength === 0
    && Math.abs(gotA.contradiction_strength - 1.0) < 0.001
    && gotA.best_contradiction_tier === 'rct_human_akathisia'
    && gotA.translational_readiness === 0
    && gotA.discovery_value === 0
    ? ok('verified refuting RCT alone cannot lift evidence or readiness', `evid=${gotA.evidence_strength} contra=${gotA.contradiction_strength} transl=${gotA.translational_readiness}`)
    : bad('refutes-only RCT mis-scored', JSON.stringify({ es: gotA.evidence_strength, cs: gotA.contradiction_strength, tr: gotA.translational_readiness, dv: gotA.discovery_value }));

  // Worked example (b): supporting case-series evidence (0.55, verified) plus a
  // verified refuting RCT (1.0). The contradiction cancels readiness outright
  // and drives discovery_value to 0 (it was 66.5 x 0.45 = 29.9 under 1.1.0).
  const supportsPlusRefutes = {
    ...mk(3, 3, 3, 3),
    evidence: [
      { tier: 'case_series_human', claim: 'x', direction: 'supports', citations: [{ pmid: '11111111', verification: { state: 'verified' } }] },
      { tier: 'rct_human_akathisia', claim: 'x', direction: 'refutes', citations: [{ pmid: '22222222', verification: { state: 'verified' } }] },
    ],
  };
  const gotB = scorePathway(supportsPlusRefutes);
  Math.abs(gotB.evidence_strength - 0.55) < 0.001
    && Math.abs(gotB.contradiction_strength - 1.0) < 0.001
    && gotB.translational_readiness === 0
    && gotB.discovery_value === 0
    ? ok('verified refuting RCT cancels readiness over a supports tier', `evid=${gotB.evidence_strength} contra=${gotB.contradiction_strength} transl=${gotB.translational_readiness} disc=${gotB.discovery_value}`)
    : bad('supports+refutes mis-scored', JSON.stringify({ es: gotB.evidence_strength, cs: gotB.contradiction_strength, tr: gotB.translational_readiness, dv: gotB.discovery_value }));

  // A `mixed` entry keeps its pre-1.2.0 behaviour: it still counts toward
  // evidence_strength (only direction === 'refutes' moved sides).
  const mixedVerified = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'case_series_human', claim: 'x', direction: 'mixed', citations: [{ pmid: '33333333', verification: { state: 'verified' } }] }],
  };
  Math.abs(scorePathway(mixedVerified).evidence_strength - 0.55) < 0.001
    ? ok('mixed direction keeps counting toward evidence_strength')
    : bad('mixed direction was exiled from evidence_strength');

  // A `rejected` citation (human adjudication, T3) cannot keep an entry alive -
  // same treatment as not_found. With no other live entry, evidence is 0.
  const rejectedCite = {
    ...mk(3, 3, 3, 3),
    evidence: [{ tier: 'rct_human_akathisia', claim: 'x', citations: [{ pmid: '45678901', verification: { state: 'rejected' } }] }],
  };
  scorePathway(rejectedCite).evidence_strength === 0
    ? ok('rejected citation excluded from evidence_strength')
    : bad('a rejected citation still counted toward evidence_strength');
}

// The design-class mapping (docs/SCORING.md, "Design class") is pure and must
// keep agreeing with the worked example that motivated it: a Review cannot
// carry a trial-adjacent tier, and a Journal-Article-only paper resolves
// `unresolved` rather than asserting a design it never stated.
function checkDesignClass() {
  section('Design-class self-test (against docs/SCORING.md)');
  const review = designClassFor(['Journal Article', 'Review']);
  review.design_class === 'mechanistic_inference'
    ? ok('Review publication type caps at mechanistic_inference', JSON.stringify(review.informative))
    : bad('Review publication type did not cap at mechanistic_inference', review.design_class);

  const bare = designClassFor(['Journal Article']);
  bare.design_class === UNRESOLVED
    ? ok('Journal-Article-only paper is unresolved (never overstated)')
    : bad('Journal-Article-only paper did not resolve unresolved', String(bare.design_class));

  const rct = designClassFor(['Journal Article', 'Randomized Controlled Trial']);
  rct.design_class === 'rct_human_akathisia'
    ? ok('RCT publication type licenses the top rung as a ceiling')
    : bad('RCT publication type did not license the top rung', String(rct.design_class));

  verdictFor('rct_human_adjacent', 'mechanistic_inference', ['Review']).verdict === 'overstated'
    ? ok('trial-adjacent claim on a Review is overstated')
    : bad('Review overclaim not flagged', `got ${verdictFor('rct_human_adjacent', 'mechanistic_inference', ['Review']).verdict}`);

  verdictFor('mechanistic_inference', 'mechanistic_inference', ['Review']).verdict === 'consistent'
    ? ok('floor-tier claim on a Review is consistent')
    : bad('floor-tier claim on a Review misjudged', `got ${verdictFor('mechanistic_inference', 'mechanistic_inference', ['Review']).verdict}`);

  verdictFor('rct_human_adjacent', UNRESOLVED, ['Journal Article']).verdict === 'unresolved'
    ? ok('above-floor claim on an unspecified paper is unresolved, not overstated')
    : bad('unspecified paper misjudged as conclusive', `got ${verdictFor('rct_human_adjacent', UNRESOLVED, ['Journal Article']).verdict}`);

  const withinCeil = verdictFor('mechanistic_inference', 'rct_human_akathisia', ['Randomized Controlled Trial']);
  withinCeil.verdict === 'understated'
    ? ok('reasoning-grade claim over an affirmatively-trial paper is understated (surfaced, not silently accepted)')
    : bad('understated case misjudged', `got ${withinCeil.verdict}`);
}

function checkReviewProjection() {
  section('Review compaction self-test');
  // A synthetic corpus far larger than any budget must come back smaller than
  // it, no matter which projection stage wins.
  const fat = [];
  for (let i = 0; i < 300; i++) {
    fat.push({
      slug: `pathway-number-${i}`, canonical_name: `Pathway number ${i} with a long descriptive name`,
      aliases: [`alias-${i}-a`, `alias-${i}-b`], system: 'dopaminergic', status: 'draft',
      one_line: 'x'.repeat(2000), differential_notes: 'y'.repeat(1500),
      targets: Array.from({ length: 12 }, (_, j) => ({ symbol: `GENE${j}`, direction: 'antagonist', confidence: 0.5 })),
      circuit_loci: ['striatum', 'gpe', 'stn'],
      mechanism: { molecular: 'z'.repeat(2500), cellular: 'z'.repeat(1200), circuit: 'z'.repeat(1200), chain: ['a', 'b'], counter_argument: 'c'.repeat(800) },
      phenotype_ratings: { acute: { effect: 2, confidence: 0.5, rationale: 'r'.repeat(900) }, tardive: { effect: 2, confidence: 0.5, rationale: 'r'.repeat(900) }, withdrawal: { effect: 2, confidence: 0.5, rationale: 'r'.repeat(900) }, chronic: { effect: 2, confidence: 0.5, rationale: 'r'.repeat(900) } },
      evidence: [{ tier: 'mechanistic_inference', claim: 'q'.repeat(600), citations: [] }],
      interactions: [{ slug: 'other', type: 'synergy' }],
      scores: { composite: 30, signature: 'A+2 T+2 W+2 C+2' },
    });
  }
  const totalFat = JSON.stringify(fat).length;
  const budget = 700000; // deliberately ~10x smaller than the synthetic corpus
  const { text, stage } = fitToBudget(fat, budget);
  text.length <= budget
    ? ok(`compaction guarantees budget (stage "${stage}")`, `${totalFat.toLocaleString()} -> ${text.length.toLocaleString()} chars`)
    : bad('compacted review corpus still over budget', `${text.length} > ${budget}`);
  const everySlugKept = fat.every((p) => text.includes(p.slug));
  everySlugKept
    ? ok('compaction never drops whole records')
    : bad('compaction dropped records', 'every slug should survive trimming');
}

function checkInvariants() {
  section('Structural invariants');
  // Cross-cutting corpus guarantees that one-off tools (dedup, normalize,
  // cite-repair) must preserve. Read-only: this section never writes.
  const items = loadPathways();
  if (!items.length) { ok('corpus nonempty check skipped (empty)'); return; }

  const fail = (name, detail) => bad(name, detail);
  const pass = (name, detail) => ok(name, detail);

  // 1a. Alias collisions. Two severities: an alias that claims another record's
  //     SLUG (or identical canonical_name) is a near-certain same-mechanism twin
  //     and must be merged; two records merely sharing a generic descriptive
  //     alias string is only a reviewer flag - merging on it would destroy
  //     legitimate distinctions (e.g. a tapering strategy vs a GABA-A mechanism
  //     that both describe "gabaergic support").
  const byAlias = new Map();
  const slugClaims = [];
  const sharedAliases = [];
  for (const { data } of items) {
    for (const a of [data.canonical_name, data.slug, ...(data.aliases || [])]) {
      if (!a) continue;
      const k = String(a).toLowerCase().replace(/[^a-z0-9]/g, '');
      if (!k) continue;
      if (byAlias.has(k) && byAlias.get(k) !== data.slug) {
        const other = byAlias.get(k);
        // Identity iff the shared key IS one of the two slugs: one record
        // claims the other's slug as an alias. Anything else is a shared
        // descriptive alias - reviewer territory.
        const isSlugIdentity = k === other.replace(/[^a-z0-9]/g, '') || k === data.slug.replace(/[^a-z0-9]/g, '');
        (isSlugIdentity ? slugClaims : sharedAliases).push(`${a}: ${other} vs ${data.slug}`);
      } else byAlias.set(k, data.slug);
    }
  }
  slugClaims.length === 0
    ? pass('no slug-identity alias collisions')
    : fail('slug-identity alias collisions (same mechanism, two records)', slugClaims.slice(0, 5).join(' | '));
  sharedAliases.length === 0
    ? pass('no shared descriptive aliases')
    : warn('shared descriptive aliases (reviewer should adjudicate, not auto-merge)', `${sharedAliases.length}: ${sharedAliases.slice(0, 2).join(' | ')}`);

  // 2. No duplicate target symbols within any record (normalize holds).
  const dupTargets = [];
  for (const { data } of items) {
    const seen = new Map();
    for (const t of data.targets || []) {
      const k = (t.symbol || '').toUpperCase();
      if (!k) continue;
      seen.set(k, (seen.get(k) || 0) + 1);
    }
    const dups = [...seen.entries()].filter(([, n]) => n > 1);
    if (dups.length) dupTargets.push(`${data.slug}: ${dups.map(([s, n]) => `${s}x${n}`).join(', ')}`);
  }
  dupTargets.length === 0
    ? pass('no duplicate target symbols within records')
    : fail('duplicate target symbols', dupTargets.slice(0, 3).join(' | '));

  // 3. Every interaction edge either resolves to a record or is a known dangling
  //    slug; and the dangling list itself contains no alias-resolvable slug.
  const census = buildCensus();
  const present = new Set(items.map(({ data }) => data.slug));
  const dangling = new Set(census.dangling_slugs);
  const unresolved = [];
  for (const { data } of items) {
    for (const e of data.interactions || []) {
      if (!e.slug) continue;
      if (!present.has(e.slug) && !dangling.has(e.slug)) unresolved.push(`${data.slug} -> ${e.slug}`);
    }
  }
  unresolved.length === 0
    ? pass('interaction edges resolve or are census-dangling')
    : fail('edges resolve to neither records nor dangling list', unresolved.slice(0, 3).join(' | '));
  const aliasResolvable = census.dangling_slugs.filter((s) => census.by_alias[aliasKeyOf(s)]);
  aliasResolvable.length === 0
    ? pass('dangling list is alias-clean')
    : fail('dangling slugs shadow existing aliases (resurrection risk)', aliasResolvable.slice(0, 3).join(', '));

  // 4. Scores are current: right scorer version and matching recomputation.
  let staleVersion = 0, mismatched = 0;
  for (const { data } of items) {
    if (data.scores?.scorer !== SCORER_VERSION) staleVersion++;
    const fresh = scorePathway(data);
    if (Math.abs((fresh.composite ?? 0) - (data.scores?.composite ?? 0)) > 0.05
      || Math.abs((fresh.evidence_strength ?? 0) - (data.scores?.evidence_strength ?? 0)) > 0.005
      || Math.abs((fresh.contradiction_strength ?? 0) - (data.scores?.contradiction_strength ?? 0)) > 0.005) mismatched++;
  }
  staleVersion === 0
    ? pass('all scores carry current scorer version', SCORER_VERSION)
    : fail('stale scorer versions present', `${staleVersion} record(s) not on ${SCORER_VERSION}`);
  mismatched === 0
    ? pass('stored scores match recomputation')
    : fail('stored scores drifted from recomputation', `${mismatched} record(s) differ`);

  // 4b. Direction hygiene (score/1.2.0). An evidence entry with no `direction`
  //     is scored on the supports side (pre-1.2.0 behaviour), so absence is a
  //     documentation gap rather than a scoring error - a warning, not a fail.
  const absentDirection = [];
  for (const { data } of items) {
    for (const [i, e] of (data.evidence || []).entries()) {
      if (e.direction === undefined) absentDirection.push(`${data.slug}#e${i}`);
    }
  }
  absentDirection.length === 0
    ? pass('every evidence entry carries a direction')
    : warn('evidence entries with no direction (scored as supports; pre-1.2.0 records)', `${absentDirection.length} entries, e.g. ${absentDirection.slice(0, 3).join(', ')}`);

  // 5. Tier-support invariant: any record claiming a tier above
  //    mechanistic_inference must hold >=1 verified citation.
  const floorW = ENUMS.evidence_tier_weights['mechanistic_inference'];
  const overclaims = [];
  for (const { data } of items) {
    const tier = data.scores?.best_evidence_tier;
    if (!tier || (ENUMS.evidence_tier_weights[tier] ?? 0) <= floorW) continue;
    const hasVerified = (data.evidence || []).some((e) => (e.citations || []).some((c) => c.verification?.state === 'verified'));
    if (!hasVerified) overclaims.push(data.slug);
  }
  overclaims.length === 0
    ? pass('no unsupported tier overclaims')
    : fail('records claiming supported tiers without verified citations', overclaims.slice(0, 3).join(', '));
}

function aliasKeyOf(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9]/g, ''); }

// T5 self-test (2026-09-23): the spend ledger records one line per completed
// call with real usage values, and cost_usd stays null when the provider sent
// no usage - never 0. Mocked usage object; no network.
function checkSpendLedger() {
  section('Spend ledger self-test (T5 fixture, no network)');
  const tmp = path.join(os.tmpdir(), `akapath-spend-test-${Date.now()}.jsonl`);
  process.env.AKAPATH_SPEND_LEDGER = tmp;
  import('./lib/llm.mjs').then(({ appendSpendLine }) => {
    try {
      appendSpendLine({ ts: '2026-09-24T00:00:00Z', label: 'unit', model: 'm', provider: 'p', usage: { prompt_tokens: 100, completion_tokens: 50, cost: 0.0123 } });
      appendSpendLine({ ts: '2026-09-24T00:00:01Z', label: 'unit-nousage', model: 'm', provider: 'p', usage: {} });
      const lines = fs.readFileSync(tmp, 'utf8').trim().split('\n').map((l) => JSON.parse(l));
      lines.length === 2
        && lines[0].prompt_tokens === 100 && lines[0].completion_tokens === 50 && lines[0].cost_usd === 0.0123
        && lines[1].cost_usd === null && lines[1].prompt_tokens === null
        ? ok('spend ledger appends usage fields; cost_usd null (never 0) when usage missing')
        : bad('spend ledger content wrong', JSON.stringify(lines));
    } finally {
      fs.rmSync(tmp, { force: true });
      delete process.env.AKAPATH_SPEND_LEDGER;
    }
  });
}
// Pass C run resolution (handoff 2026-09-25 T1): with no --run each harness tool
// resolves exactly the 2026-09-23 paths and tag; with --run it resolves the named
// run. Each tool is spawned with --print-paths, which exits before any write.
function checkFalsifyRunPaths() {
  section('Pass C run resolution (no file writes)');
  const expect = (run) => ({ run, TAG: run, BASE: `runs/${run}`, SELECTION: `runs/${run}/selection.json`, VERDICTS: `runs/${run}/verdicts.json` });
  const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const dflt = relPaths(resolveFalsifyRun(runIdFromArgv(['node', 'x'])));
  same(dflt, expect(DEFAULT_RUN)) && DEFAULT_RUN === 'falsify-2026-09-23'
    ? ok('resolver default is falsify-2026-09-23') : bad('resolver default drifted', JSON.stringify(dflt));
  for (const tool of ['falsify-select.mjs', 'falsify-search.mjs', 'apply-falsification.mjs']) {
    for (const run of [null, 'falsify-2026-09-25']) {
      const args = [path.join(DIRS.root, 'tools', tool), ...(run ? ['--run', run] : []), '--print-paths'];
      const r = spawnSync(process.execPath, args, { cwd: DIRS.root, encoding: 'utf8' });
      let got = null;
      try { got = JSON.parse(r.stdout.trim()); } catch { got = null; }
      const want = expect(run || 'falsify-2026-09-23');
      r.status === 0 && same(got, want)
        ? ok(`${tool} ${run ? `--run ${run}` : '(default)'} resolves ${want.BASE}, tag ${want.TAG}`)
        : bad(`${tool} ${run ? `--run ${run}` : '(default)'} resolution`, (r.stdout || r.stderr || '').trim().slice(0, 200));
    }
  }
}

// T3 self-test (2026-09-23): the adjudication apply tool must make exactly the
// expected state changes on a temp copy, and dry-run must write nothing.
async function checkAdjudicationApply() {
  section('Adjudication apply self-test (T3 fixture)');
  const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), 'akapath-adj-test-'));
  try {
    const { runApply } = (await import('./apply-adjudication.mjs'));
    const base = {
      schema_version: '1.0.0', slug: 'adj-fixture', canonical_name: 'Adjudication fixture pathway',
      one_line: 'A synthetic record used only by the doctor adjudication self-test fixture.',
      system: 'dopaminergic',
      targets: [{ symbol: 'DRD2', kind: 'receptor', direction: 'antagonist' }],
      mechanism: {
        molecular: 'A sufficiently long molecular description to satisfy the minimum length rule.',
        circuit: 'A sufficiently long circuit-level description to satisfy the minimum length rule.',
        symptom: 'A sufficiently long symptom-level description to satisfy the minimum length rule.',
        chain: ['step one', 'step two'], mode: 'restorative', acts_on_component: 'both',
      },
      phenotype_ratings: {
        acute: { effect: 1, confidence: 0.5, rationale: 'acute-specific reasoning goes here ok' },
        tardive: { effect: 1, confidence: 0.5, rationale: 'tardive-specific reasoning goes here ok' },
        withdrawal: { effect: 1, confidence: 0.5, rationale: 'withdrawal-specific reasoning here ok' },
        chronic: { effect: 1, confidence: 0.5, rationale: 'chronic-specific reasoning goes here ok' },
      },
      evidence: [
        { tier: 'rct_human_adjacent', claim: 'backfilled candidate one, long enough claim text', citations: [{ pmid: '42083337', title: 'x', verification: { state: 'backfilled', cosine: 0.9, retrieved_by: 'akagrid-dense-qwen3-0.6b' } }] },
        { tier: 'open_label_human_akathisia', claim: 'backfilled candidate two, long enough claim text', citations: [{ pmid: '42083338', title: 'y', verification: { state: 'backfilled' } }] },
      ],
      provenance: { created_at: 'now', model: 'test', run_id: 'test' },
    };
    const decisions = {
      annotator: 'human:DOCTOR', date: '2026-09-24',
      _sampleById: [
        { id: 'adj-fixture#0', slug: 'adj-fixture', entry_index: 0, pmid: '42083337' },
        { id: 'adj-fixture#1', slug: 'adj-fixture', entry_index: 1, pmid: '42083338' },
      ],
      _modelVerdicts: [
        { id: 'adj-fixture#0', verdict: 'supports' },
        { id: 'adj-fixture#1', verdict: 'supports' },
      ],
      items: [
        { id: 'adj-fixture#0', kind: 'backfill', choice: 'SUPPORTS', note: '' },
        { id: 'adj-fixture#1', kind: 'backfill', choice: 'OFF_TOPIC', note: '' },
        { id: 'adj-fixture#2', kind: 'backfill', choice: 'UNSURE', note: '' },
        { id: 'pubtype-99999999', kind: 'pubtype', choice: 'rct_human_adjacent', note: '' },
      ],
    };

    // 1. Dry-run on an in-memory clone must not write anything anywhere.
    const dryClone = structuredClone(base);
    const dry = runApply(decisions, [{ file: path.join(tmpRoot, 'should-not-exist.json'), data: dryClone }], { apply: false });
    dry.stats.applied === 2 && dry.stats.skipped === 1 && dry.stats.unknownId === 1 && dry.touched === 0 && !fs.existsSync(path.join(tmpRoot, 'should-not-exist.json'))
      ? ok('dry-run changes nothing on disk and reports exact counts', `applied=${dry.stats.applied} skipped=${dry.stats.skipped} unknown=${dry.stats.unknownId}`)
      : bad('dry-run behaviour wrong', JSON.stringify(dry.stats));

    // kappa check: human SUPPORTS+OFF_TOPIC vs model supports+supports -> partial disagreement
    dry.stats.kappa !== null && dry.stats.kappa < 1
      ? ok('human-vs-model kappa computed and below 1 when they disagree', `kappa=${dry.stats.kappa.toFixed(3)}`)
      : bad('kappa missing or wrongly 1', String(dry.stats.kappa));

    // 2. --apply on a temp-copy file produces exactly the expected states.
    const file = path.join(tmpRoot, 'adj-fixture.json');
    fs.writeFileSync(file, JSON.stringify(base, null, 2));
    const applied = runApply(decisions, [{ file, data: JSON.parse(fs.readFileSync(file, 'utf8')) }], { apply: true });
    const rec = JSON.parse(fs.readFileSync(file, 'utf8'));
    const v0 = rec.evidence[0].citations[0].verification;
    const v1 = rec.evidence[1].citations[0].verification;
    v0.state === 'verified' && v0.adjudicated_by === 'human:DOCTOR' && v0.adjudication === 'SUPPORTS' && v0.cosine === 0.9
      ? ok('SUPPORTS promotes to verified with adjudication fields, preserves backfill provenance')
      : bad('SUPPORTS handling wrong', JSON.stringify(v0));
    v1.state === 'rejected' && v1.adjudication === 'OFF_TOPIC' && v1.adjudicated_at === new Date().toISOString().slice(0, 10)
      ? ok('OFF_TOPIC rejects with adjudication fields')
      : bad('OFF_TOPIC handling wrong', JSON.stringify(v1));
    applied.touched === 1
      ? ok('apply writes exactly one record')
      : bad('apply touched wrong number of records', String(applied.touched));
  } finally {
    fs.rmSync(tmpRoot, { recursive: true, force: true });
  }
}

function checkValidator() {
  section('Validator self-test');
  const base = {
    schema_version: '1.0.0', slug: 'test-pathway', canonical_name: 'Test pathway',
    one_line: 'A synthetic record used only by the doctor self-test to prove validation works.',
    system: 'dopaminergic',
    targets: [{ symbol: 'DRD2', kind: 'receptor', direction: 'antagonist' }],
    mechanism: {
      molecular: 'A sufficiently long molecular description to satisfy the minimum length rule.',
      circuit: 'A sufficiently long circuit-level description to satisfy the minimum length rule.',
      symptom: 'A sufficiently long symptom-level description to satisfy the minimum length rule.',
      chain: ['step one', 'step two'], mode: 'restorative', acts_on_component: 'both',
    },
    phenotype_ratings: {
      acute: { effect: 1, confidence: 0.5, rationale: 'acute-specific reasoning goes here ok' },
      tardive: { effect: 1, confidence: 0.5, rationale: 'tardive-specific reasoning goes here ok' },
      withdrawal: { effect: 1, confidence: 0.5, rationale: 'withdrawal-specific reasoning here ok' },
      chronic: { effect: 1, confidence: 0.5, rationale: 'chronic-specific reasoning goes here ok' },
    },
    evidence: [{ tier: 'mechanistic_inference', claim: 'a claim long enough to pass', citations: [] }],
    provenance: { created_at: 'now', model: 'test', run_id: 'test' },
  };
  const clean = validatePathway(structuredClone(base));
  clean.length === 0 ? ok('valid record passes') : bad('valid record rejected', clean.join(' | '));

  const cases = [
    ['bad enum value rejected', (p) => { p.system = 'made_up_system'; }],
    ['unknown property rejected', (p) => { p.wat = 1; }],
    ['missing phenotype rejected', (p) => { delete p.phenotype_ratings.chronic; }],
    ['out-of-range effect rejected', (p) => { p.phenotype_ratings.acute.effect = 9; }],
    ['identical rationales rejected', (p) => { for (const k of Object.keys(p.phenotype_ratings)) p.phenotype_ratings[k].rationale = 'same reasoning everywhere here'; }],
    ['harm without risks rejected', (p) => { p.phenotype_ratings.tardive.effect = -2; }],
    ['masking above +1 rejected', (p) => { p.phenotype_ratings.acute.effect = 4; p.phenotype_ratings.acute.masking_only = true; }],
    ['empty evidence rejected', (p) => { p.evidence = []; }],
  ];
  for (const [name, mutate] of cases) {
    const p = structuredClone(base);
    mutate(p);
    validatePathway(p).length > 0 ? ok(name) : bad(name, 'validator let it through');
  }
}

function checkCorpus() {
  section('Corpus');
  const census = buildCensus();
  ok('census builds', `${census.count} pathway(s), ${census.dangling_slugs.length} dangling slug(s)`);
  let invalid = 0;
  for (const f of fs.existsSync(DIRS.pathways) ? fs.readdirSync(DIRS.pathways).filter((x) => x.endsWith('.json')) : []) {
    try {
      const errs = validatePathway(readJSON(path.join(DIRS.pathways, f)));
      if (errs.length) { invalid++; if (invalid <= 3) warn(`invalid: ${f}`, errs[0]); }
    } catch (e) { invalid++; warn(`unreadable: ${f}`, e.message); }
  }
  invalid === 0 ? ok('every pathway on disk validates') : warn(`${invalid} pathway file(s) fail validation`, 'run npm run score, or regenerate');
}

async function checkNetwork() {
  section('Providers');
  const keyEnv = PROVIDER === 'bai' ? 'BAI_API_KEY' : 'OPENROUTER_API_KEY';
  const key = process.env[keyEnv];
  if (!key) { bad(`${keyEnv} not set`, `export it before running generate (provider: ${PROVIDER})`); return; }
  ok(`${keyEnv} present`, `...${key.slice(-4)} (provider: ${PROVIDER})`);

  const led = ledgerStatus();
  ok('request ledger', `${led.used}/${LIMITS.perDay} used today, ${led.remaining} left`);
  if (led.remaining < 30) warn('daily request budget nearly exhausted', `${led.remaining} left`);

  if (OFFLINE) { warn('network checks skipped', '--offline'); return; }

  try {
    const res = await fetch(`${PROVIDER === 'bai' ? 'https://api.b.ai/v1' : 'https://openrouter.ai/api/v1'}/models`, { headers: { Authorization: `Bearer ${key}` }, signal: AbortSignal.timeout(20000) });
    const models = (await res.json()).data || [];
    const m = models.find((x) => x.id === MODEL);
    if (!m) bad(`model ${MODEL} not available on ${PROVIDER}`, 'check the id, or set AKAPATH_MODEL');
    else {
      const free = !m.pricing || (m.pricing?.prompt === '0' && m.pricing?.completion === '0');
      ok(`model ${MODEL} available on ${PROVIDER}`, `ctx ${m.context_length ?? '?'}${free ? ', free' : ''}`);
    }
  } catch (e) { bad(`${PROVIDER} unreachable`, e.message); }

  try {
    const res = await fetch('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=1&term=akathisia', { signal: AbortSignal.timeout(20000) });
    const n = Number((await res.json()).esearchresult?.count ?? 0);
    n > 0 ? ok('PubMed E-utilities reachable', `${n} akathisia records`) : bad('PubMed returned no results');
  } catch (e) { bad('PubMed unreachable', e.message, ' - verification will be skipped'); }
}

console.log('\nakapath doctor');
checkStructure();
checkVocab();
checkScorer();
checkValidator();
checkDesignClass();
checkSpendLedger();
await checkAdjudicationApply();
checkFalsifyRunPaths();
checkReviewProjection();
checkCorpus();
checkInvariants();
await checkNetwork();

console.log(`\n${failures ? `\x1b[31m${failures} failure(s)\x1b[0m` : '\x1b[32mall checks passed\x1b[0m'}${warnings ? `, ${warnings} warning(s)` : ''}`);
if (!failures) console.log('\nready. next: npm run generate -- --priority 1 --limit 2 --per-domain 6\n');
process.exit(failures ? 1 : 0);
