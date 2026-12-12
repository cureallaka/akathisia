// MPR engines — deterministic, per RULES.md v1 (frozen pre-calibration).
// No agent-written numbers: every output is computed from feature edges + the frozen
// parameters below. Anchor mode uses the anchor's measured clinical occupancy (f.occ);
// vendor mode sweeps occupancy because exposure is unknown (RULES.md §4.2).
import fs from 'fs';

const P = {
  sweep: [0.20, 0.50, 0.80, 0.95],
  emaxKnown: { aripiprazole: 54, cariprazine: 53, brexpiprazole: 40 },
  emaxUnknownBound: [25, 54],
  bands: { deep: 15, riskFloor: 45, pinnedFloor: 55, quietHigh: 130 }, // v2 (RULES.md §9): antagonist risk <45, deep <15; partial pinned ≥55
  sertPotentKi: 50,          // SSRI-class gate: SERT inhibition counts as the 5-HT2C route only if Ki ≤ 50 nM
  grades: { E1: 6, E2: 5, E3: 4, E4: 3, E5: 2, E6: 1 },
};
const D = { RAISES: 'raises', LOWERS: 'lowers', MIXED: 'mixed', NOCALL: 'no_call' };

function tierOf(edges) {
  let best = 0; for (const e of edges) best = Math.max(best, P.grades[e.grade] ?? 0);
  if (best >= 5) return 'A'; if (best >= 4) return 'B'; if (best >= 3) return 'C'; if (best >= 1) return 'D'; return 'E';
}
const edgeSummary = e => ({ edge: e.edge, target: e.target, type: e.type, grade: e.grade, inferred: e.inferred, rel: e.rel, quant: e.quant });
const pickBest = arr => {
  const rank = x => (x.rel === 'direct' ? 3 : x.rel === 'metabolite' ? 2 : 1);
  return [...arr].sort((a, b) => rank(b) - rank(a) || (P.grades[b.grade] ?? 0) - (P.grades[a.grade] ?? 0))[0];
};
const delivered = (occ, E) => occ * E + (1 - occ) * 100;
function bandOf(v, isPartial) {
  if (v > P.bands.quietHigh) return 'upward';
  if (isPartial) {
    if (v >= P.bands.pinnedFloor) return 'pinned-pool';
    if (v >= P.bands.riskFloor) return 'quiet-borderline';
    return 'quiet';
  }
  if (v >= P.bands.riskFloor) return 'quiet';
  if (v <= P.bands.deep) return 'deep-compression';
  return 'compressed';
}
const RISKY = new Set(['deep-compression', 'compressed', 'pinned-pool']);
function kiN(e) { // Ki in nM; converts pKi; ignores other metrics
  if (!e.quant) return null; const m = String(e.quant.metric || ''); const v = parseFloat(e.quant.value);
  if (!isFinite(v)) return null;
  if (/pKi/i.test(m)) return Math.pow(10, -v) * 1e9;
  if (/^Ki$/i.test(m)) return v;
  return null;
}
const bestKi = (arr, typeRx) => Math.min(...(arr || []).filter(e => typeRx.test(e.type)).map(kiN).filter(x => x != null), Infinity);
const potentSERT = f => { const k = bestKi(f.features.sert, /inhibit/i); return k !== Infinity && k <= P.sertPotentKi; };
const potentHTR2Cag = f => { const k = bestKi(f.features.htr2c, /^agonist/); return (f.features.htr2c || []).some(e => /^agonist/.test(e.type)) && (k === Infinity || k <= 1000); };

// ---------- Engine L ----------
function engineL(f) {
  const routes = []; const sev = { deep: 4, compressed: 3, pinned: 2.5, upper: 2, quiet: 0, upward: 2 };
  const get = k => (f.features[k] || []);
  const d2 = get('drd2'), d3 = get('drd3'), d1 = get('drd1'), htr2c = get('htr2c'), htr2a = get('htr2a'),
    adrb = [...get('adrb1'), ...get('adrb2'), ...get('adrbx')], gabaa = get('gabra'), gabab = get('gabab'),
    dat = get('dat'), vmat2 = get('vmat2'), mao = [...get('maoa'), ...get('maob')], oprm = get('oprm1'), oprk = get('oprk1');
  const antag = d2.filter(e => e.type === 'antagonist' || e.type === 'inverse_agonist');
  const part = d2.filter(e => e.type === 'partial_agonist');
  const ag = d2.filter(e => e.type === 'agonist');
  let maxSev = 0;

  if (antag.length) {
    if (f.occ != null) {
      const v = delivered(f.occ, 0), band = bandOf(v, false);
      const risky = RISKY.has(band);
      if (risky) maxSev = Math.max(maxSev, sev[band === 'pinned-pool' ? 'upper' : band]);
      routes.push({ rule: 'L-ANTAG', direction: risky ? D.RAISES : D.NOCALL, timing: ['acute'],
        detail: `D2 antagonist at measured clinical occupancy ${Math.round(f.occ * 100)}% → delivered signal ${v.toFixed(1)}% of endogenous (${band}). Risk when delivered <${P.bands.riskFloor}; deep compression <${P.bands.deep} carries parkinsonism co-flag (EPS zone ≥75–85% occupancy).`,
        drivers: antag.slice(0, 4).map(edgeSummary), tier: tierOf(antag),
        chronic_flag: true, withdrawal_flag: true, caveats: band === 'quiet' ? ['inside calibrated range at this occupancy — quiet anchor'] : [] });
    } else {
      const regions = P.sweep.map(o => `${Math.round(o * 100)}%→${delivered(o, 0).toFixed(0)}`);
      routes.push({ rule: 'L-ANTAG', direction: D.RAISES, timing: ['acute'],
        detail: `D2 antagonist (occupancy unknown — sweep): delivered signal ${regions.join(', ')}% of endogenous. Risk region: occupancy where delivered <${P.bands.riskFloor} (deep <${P.bands.deep}).`,
        drivers: antag.slice(0, 4).map(edgeSummary), tier: tierOf(antag),
        chronic_flag: true, withdrawal_flag: true, caveats: ['magnitude conditional on unknown exposure/occupancy'] });
      maxSev = Math.max(maxSev, 2);
    }
  }
  if (part.length) {
    const e = pickBest(part);
    const emax = e.quant?.emax ?? (e.quant && /emax/i.test(e.quant.metric || '') ? e.quant.value : null);
    const es = emax != null ? [emax] : P.emaxUnknownBound;
    const lines = [];
    for (const E of es) {
      if (f.occ != null) {
        const v = delivered(f.occ, E), band = bandOf(v, true);
        const risky = RISKY.has(band);
        if (risky) maxSev = Math.max(maxSev, sev[band === 'pinned-pool' ? 'pinned' : band]);
        lines.push(`E=${E} @${Math.round(f.occ * 100)}%→${v.toFixed(1)}(${band})`);
        routes.push({ rule: 'L-PARTIAL', direction: risky ? D.RAISES : D.NOCALL, timing: ['acute'],
          detail: `D2 partial agonist at measured occupancy ${Math.round(f.occ * 100)}%: ${lines.join('; ')}. Level preserved, depth lost (pinned pool); aripiprazole anchor ≈60 → akathisia with low parkinsonism; lumateperone anchor: 39% occupancy → no call.`,
          drivers: part.slice(0, 4).map(edgeSummary), tier: tierOf(part),
          caveats: emax == null ? ['Emax unknown — bounds computed'] : [] });
      } else {
        for (const occ of P.sweep) lines.push(`E=${E} @${Math.round(occ * 100)}%→${delivered(occ, E).toFixed(1)}(${bandOf(delivered(occ, E), true)})`);
        routes.push({ rule: 'L-PARTIAL', direction: D.RAISES, timing: ['acute'],
          detail: `D2 partial agonist (occupancy unknown — sweep): ${lines.join('; ')}. Level preserved, depth lost; risk above the motor floor for pinned pools; lumateperone anchor shows 39% occupancy → no call.`,
          drivers: part.slice(0, 4).map(edgeSummary), tier: tierOf(part),
          caveats: ['Emax unknown — bounds computed at 25%/54% (aripiprazole-matched)', 'magnitude conditional on unknown exposure'] });
        maxSev = Math.max(maxSev, 2);
      }
    }
  }
  if (ag.length) {
    routes.push({ rule: 'L-AGONIST', direction: D.MIXED, timing: ['acute'],
      detail: 'D2-family agonist: delivered signal above endogenous at sufficient occupancy — upward displacement arm (D1-ward urge); occupancy-threshold conditional.',
      drivers: ag.slice(0, 3).map(edgeSummary), tier: tierOf(ag), caveats: ['no clean clinical agonist anchor; weakest engine call'] });
  }
  if (potentSERT(f) || potentHTR2Cag(f)) {
    routes.push({ rule: 'L-5HT2C', direction: D.RAISES, timing: ['acute'],
      detail: 'Serotonergic suppression of VTA pacing via the 5-HT2C/2B gate (acute SSRI-class entry; tolerizes ~3 weeks). Chronic-persistent: NO CALL (no carrier). Withdrawal: conditional flag.',
      drivers: [...get('sert'), ...htr2c].slice(0, 4).map(edgeSummary), tier: tierOf([...get('sert'), ...htr2c]),
      withdrawal_flag: true, caveats: ['chronic SSRI akathisia has no carrier in the source model'] });
    maxSev = Math.max(maxSev, 2);
  }
  if (dat.some(e => /inhibit/i.test(e.type) || e.type === 'releaser')) {
    routes.push({ rule: 'L-UPWARD', direction: D.RAISES, timing: ['acute'],
      detail: 'DAT inhibition/release → upward delivered-signal displacement (D1-ward urge arm; cathinone fingerprint BARS 11/14). Under D2 blockade this co-load amplifies (OR≈4.0). Monotherapy direction NOT settled — methylphenidate was historically an akathisia treatment.',
      drivers: dat.slice(0, 3).map(edgeSummary), tier: tierOf(dat), caveats: ['solo-stimulant attribution contested (intoxication-agitation reading)'] });
    maxSev = Math.max(maxSev, 2);
  }
  if (vmat2.some(e => /inhibit/i.test(e.type))) {
    routes.push({ rule: 'L-VMAT2', direction: D.MIXED, timing: ['acute', 'withdrawal'],
      detail: 'VMAT2 inhibition → delivered-signal compression; tardive-state inversion: depleters improve tardive forms, withdrawal can unmask. Direction mixed by state.',
      drivers: vmat2.slice(0, 3).map(edgeSummary), tier: tierOf(vmat2) });
    maxSev = Math.max(maxSev, 2);
  }
  if (mao.some(e => /inhibit/i.test(e.type))) {
    routes.push({ rule: 'L-MAO', direction: D.MIXED, timing: ['acute'],
      detail: 'MAO inhibition raises monoamine availability — weak upward-arm pressure, conditional on dopaminergic co-engagement.',
      drivers: mao.slice(0, 2).map(edgeSummary), tier: tierOf(mao), caveats: ['no clean MAO anchor'] });
  }
  const d1ag = d1.filter(e => e.type === 'agonist'), d1an = d1.filter(e => e.type === 'antagonist');
  if (d1ag.length || d1an.length || d3.some(e => e.type === 'agonist')) {
    routes.push({ rule: 'L-H12', direction: D.NOCALL, timing: [],
      detail: 'D1-vs-D2/D3 balance displacement flag (state-dependent; RLS-augmentation adjacent template; human D1 anchors ligand-confounded).',
      drivers: [...d1ag, ...d1an, ...d3].slice(0, 4).map(edgeSummary), tier: tierOf([...d1ag, ...d1an, ...d3]) });
  }
  if (f.bbb !== 'poor' && adrb.some(e => e.type === 'antagonist')) {
    routes.push({ rule: 'L-BB', direction: D.LOWERS, timing: ['acute'],
      detail: `β-adrenergic blockade → fronto-insular gain damping${f.bbb === 'good' ? '; CNS-penetrant (anchor property)' : '; BBB penetration unknown'}. Hydrophilic agents fail (nadolol fingerprint).`,
      drivers: adrb.slice(0, 3).map(edgeSummary), tier: tierOf(adrb), caveats: f.bbb == null ? ['BBB penetration unknown'] : [] });
  } else if (f.bbb === 'poor' && adrb.some(e => e.type === 'antagonist')) {
    routes.push({ rule: 'L-BB', direction: D.NOCALL, timing: [],
      detail: 'β-blockade fingerprint present but compound is hydrophilic/BBB-poor (nadolol anchor: null on both channels).',
      drivers: adrb.slice(0, 2).map(edgeSummary), tier: tierOf(adrb), caveats: ['penetration null'] });
  }
  if (htr2a.some(e => e.type === 'antagonist')) {
    routes.push({ rule: 'L-5HT2A', direction: D.LOWERS, timing: ['acute'],
      detail: '5-HT2A antagonism → readout/surge damping (mirtazapine/mianserin/cyproheptadine/trazodone class; SMD −1.07). Attribution confounded; NEVER overrides the generator call.',
      drivers: htr2a.slice(0, 3).map(edgeSummary), tier: tierOf(htr2a), caveats: ['receptor attribution unknown (H1/α2 confounds)'] });
    maxSev = Math.max(maxSev, -1); // reducer presence does not add risk severity; recorded via direction
  }
  if (gabaa.some(e => /agonist|pam/i.test(e.type))) {
    routes.push({ rule: 'L-BZD', direction: D.LOWERS, timing: ['acute'],
      detail: 'GABA-A positive modulation → pathway-agnostic output shunt; transient relief, relapse on withdrawal; efficacy contested.',
      drivers: gabaa.slice(0, 3).map(edgeSummary), tier: tierOf(gabaa), withdrawal_flag: true, caveats: ['masking vs generator unresolved'] });
  }
  if (gabab.some(e => /agonist|pam/i.test(e.type))) {
    routes.push({ rule: 'L-GABAB', direction: D.LOWERS, timing: ['acute'], withdrawal_flag: true,
      detail: 'GABA-B agonism → drive-side damping analog; withdrawal-emergent akathisia analog documented for gabapentinoid discontinuation.',
      drivers: gabab.slice(0, 3).map(edgeSummary), tier: tierOf(gabab), caveats: ['no direct akathisia-RCT anchor'] });
  }
  if (oprm.some(e => e.type === 'agonist')) routes.push({ rule: 'L-MOR-AG', direction: D.LOWERS, timing: ['acute'], detail: 'MOR engagement of the opioid brake (n=5 trial). Thin.', drivers: oprm.slice(0, 2).map(edgeSummary), tier: 'D', caveats: ['thin tier; subtype attribution open'] });
  if (oprm.some(e => e.type === 'antagonist')) routes.push({ rule: 'L-MOR-AN', direction: D.RAISES, timing: ['acute'], detail: 'MOR blockade removes the compensatory brake (naloxone monotherapy prediction: worsens). Pre-registered, never run.', drivers: oprm.filter(e => e.type === 'antagonist').slice(0, 2).map(edgeSummary), tier: 'D', caveats: ['prediction-tier'] });
  let ratioNote = null;
  if (htr2a.length && (antag.length || part.length)) {
    const b2a = htr2a.find(x => x.quant?.metric === 'Ki'), bD2 = pickBest([...antag, ...part]);
    if (b2a?.quant?.value && bD2?.quant?.value) ratioNote = `5-HT2A:D2 Ki ratio ${(b2a.quant.value / bD2.quant.value).toFixed(2)} (subordinate modifier; never overrides)`;
  }
  return { engine: 'L', name: 'delivered-signal', routes, annotations: ratioNote ? [ratioNote] : [], severity: maxSev };
}

// ---------- Engine C ----------
function engineC(f) {
  const routes = [];
  const get = k => (f.features[k] || []);
  const d2 = get('drd2'), htr2c = get('htr2c'), htr2a = get('htr2a'), adrb = [...get('adrb1'), ...get('adrb2'), ...get('adrbx')],
    gabaa = get('gabra'), gabab = get('gabab'), dat = get('dat'), oprm = get('oprm1'), oprk = get('oprk1'),
    chrm = [...get('chrm1'), ...get('chrm2'), ...get('chrm3'), ...get('chrm4')];
  const antag = d2.filter(e => e.type === 'antagonist' || e.type === 'inverse_agonist');
  const part = d2.filter(e => e.type === 'partial_agonist');
  if (antag.length || part.length) {
    const atAnchor = f.occ != null && antag.length ? bandOf(delivered(f.occ, 0), false) : null;
    const risky = atAnchor == null ? true : RISKY.has(atAnchor);
    routes.push({ rule: 'C-R1/R2', direction: risky ? D.RAISES : D.NOCALL, timing: ['acute'],
      detail: (antag.length ? 'D2-family blockade' : 'D2 partial agonism') + ` → drive persists while the dopamine-paced MOR-gated brake loses recruitability.${atAnchor ? ` At measured occupancy ${Math.round(f.occ * 100)}%: ${atAnchor}.` : ' Occupancy unknown — conditional.'} Chronic-risk flag under sustained high-dose; withdrawal-rebound flag. Tardive: NO CALL (OPEN).`,
      drivers: [...antag, ...part].slice(0, 4).map(edgeSummary), tier: tierOf([...antag, ...part]),
      chronic_flag: true, withdrawal_flag: true, tardive: 'no_call' });
  }
  if (potentSERT(f) || potentHTR2Cag(f)) {
    routes.push({ rule: 'C-R3', direction: D.RAISES, timing: ['acute'],
      detail: 'Serotonergic suppression of dopamine pacing (5-HT2C/2B VTA gate) — acute entry; tolerizes ~21 d → chronic NO CALL; withdrawal conditional.',
      drivers: [...get('sert'), ...htr2c].slice(0, 4).map(edgeSummary), tier: tierOf([...get('sert'), ...htr2c]), withdrawal_flag: true });
  }
  if (dat.some(e => /inhibit/i.test(e.type) || e.type === 'releaser')) {
    routes.push({ rule: 'C-COLOAD', direction: D.NOCALL, timing: [],
      detail: 'Catecholamine elevation alone does NOT produce the syndrome (stimulant movement profile lacks akathisia; methylphenidate was an akathisia TREATMENT). Amplifier-under-D2-blockade (OR≈4.0), not a solo route.',
      drivers: dat.slice(0, 3).map(edgeSummary), tier: tierOf(dat), caveats: ['noradrenergic/stimulant induction OPEN'] });
  }
  if (oprm.some(e => e.type === 'agonist')) routes.push({ rule: 'C-R5a', direction: D.LOWERS, timing: ['acute'], detail: 'Opioid agonist engages the brake (5/5 movement relief; naloxone reactivation 1/5). Thin, opioid-class-general.', drivers: oprm.slice(0, 2).map(edgeSummary), tier: 'D', caveats: ['MOR attribution not established'] });
  if (oprm.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-R5b', direction: D.RAISES, timing: ['acute'], detail: 'MOR/KOR blockade removes brake opposition → predicted worsening (pre-registered P1/P4; never run).', drivers: oprm.filter(e => e.type === 'antagonist').slice(0, 2).map(edgeSummary), tier: 'D', caveats: ['prediction-tier'] });
  if (oprk.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-R5c', direction: D.LOWERS, timing: ['acute'], detail: 'KOR blockade predicted to relieve the SUBJECTIVE pole (dynorphin aversive-valence route). Pre-registered discriminating prediction.', drivers: oprk.filter(e => e.type === 'antagonist').slice(0, 2).map(edgeSummary), tier: 'D', caveats: ['prediction-tier'] });
  if (htr2a.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-RED-5HT2A', direction: D.LOWERS, timing: ['acute'], detail: '5-HT2A-class add-on → best-supported reducer class (SMD −1.07), receptor-confounded.', drivers: htr2a.slice(0, 3).map(edgeSummary), tier: tierOf(htr2a), caveats: ['no clean 5-HT2A-only agent trialed'] });
  if (f.bbb !== 'poor' && adrb.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-RED-BB', direction: D.LOWERS, timing: ['acute'], detail: 'CNS-penetrant β-blockade → gain damping (SMD −0.46; hydrophilic agents fail); relieves without anxiolysis.', drivers: adrb.slice(0, 3).map(edgeSummary), tier: tierOf(adrb), caveats: f.bbb == null ? ['BBB penetration unknown'] : [] });
  else if (f.bbb === 'poor' && adrb.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-RED-BB', direction: D.NOCALL, timing: [], detail: 'β-blockade fingerprint present but hydrophilic/BBB-poor (nadolol anchor: null).', drivers: adrb.slice(0, 2).map(edgeSummary), tier: tierOf(adrb) });
  if (gabaa.some(e => /agonist|pam/i.test(e.type))) routes.push({ rule: 'C-RED-BZD', direction: D.LOWERS, timing: ['acute'], detail: 'GABA-A modulation → pathway-agnostic postsynaptic shunt; transient relief, relapse on withdrawal; contested.', drivers: gabaa.slice(0, 3).map(edgeSummary), tier: tierOf(gabaa), withdrawal_flag: true });
  if (gabab.some(e => /agonist|pam/i.test(e.type))) routes.push({ rule: 'C-RED-GABAB', direction: D.LOWERS, timing: ['acute'], detail: 'GABA-B agonism → drive-side damping analog; withdrawal-emergent flag (gabapentinoid analog).', drivers: gabab.slice(0, 3).map(edgeSummary), tier: tierOf(gabab), withdrawal_flag: true });
  if (chrm.some(e => e.type === 'antagonist')) routes.push({ rule: 'C-RED-ACH', direction: D.NOCALL, timing: [], detail: 'Antimuscarinic fingerprint: MIXED evidence (biperiden trial null; NMA-effective) — no clean call.', drivers: chrm.slice(0, 3).map(edgeSummary), tier: tierOf(chrm), caveats: ['mixed evidence'] });
  return { engine: 'C', name: 'gate-imbalance', routes, annotations: [] };
}

// ---------- Engine S ----------
function engineS(f) {
  const routes = [];
  const get = k => (f.features[k] || []);
  const d2 = get('drd2'), adrb = [...get('adrb1'), ...get('adrb2'), ...get('adrbx')], vmat2 = get('vmat2');
  const antag = d2.filter(e => e.type === 'antagonist' || e.type === 'inverse_agonist');
  const part = d2.filter(e => e.type === 'partial_agonist');
  if (antag.length || part.length) {
    const atAnchor = f.occ != null && antag.length ? bandOf(delivered(f.occ, 0), false) : null;
    const risky = atAnchor == null ? true : RISKY.has(atAnchor);
    routes.push({ rule: 'S-R1', direction: risky ? D.RAISES : D.NOCALL, timing: ['acute'],
      detail: `Shell dopamine deficit under D2-family blockade → mismatched LC noradrenergic activation of shell vs core → subjective restlessness (2011 base rule).${atAnchor ? ` Measured occupancy ${Math.round(f.occ * 100)}% → ${atAnchor}.` : ''}`,
      drivers: [...antag, ...part].slice(0, 4).map(edgeSummary), tier: tierOf([...antag, ...part]), chronic_flag: true, withdrawal_flag: true });
  }
  if (f.bbb !== 'poor' && adrb.some(e => e.type === 'antagonist')) {
    routes.push({ rule: 'S-R2', direction: D.LOWERS, timing: ['acute'], detail: 'β-adrenergic dampening of the noradrenergic mismatch — the 2011 model\'s native reducer prediction (propranolol).', drivers: adrb.slice(0, 3).map(edgeSummary), tier: tierOf(adrb) });
  }
  if (vmat2.some(e => /inhibit/i.test(e.type))) {
    routes.push({ rule: 'S-R3', direction: D.MIXED, timing: ['tardive-relevant', 'withdrawal'],
      detail: 'Depleter fingerprint: durable adapted (tardive-like) states improve with depletion; withdrawal can unmask (reserpine 87%, tetrabenazine 58%). TARDIVE-RELEVANT flag at prediction tier — the only engine carrying a tardive signal.',
      drivers: vmat2.slice(0, 3).map(edgeSummary), tier: 'D', caveats: ['state-inversion layer carries the flag; not a tardive generator'] });
  }
  return { engine: 'S', name: 'state-inversion', routes, annotations: [] };
}

const ENGINES = { L: engineL, C: engineC, S: engineS };

function ladder(routes) {
  const dirs = routes.filter(r => r.direction !== D.NOCALL).map(r => r.direction);
  if (!dirs.length) return routes.length ? 'NO-CALL (conditions not met)' : 'NO-ROUTE';
  const raises = dirs.filter(d => d === D.RAISES).length, lowers = dirs.filter(d => d === D.LOWERS).length;
  if (raises && lowers) return 'MIXED (conflict shown, not netted)';
  if (raises) return raises >= 2 ? 'RAISES-STRONG' : 'RAISES';
  if (lowers) return 'LOWERS';
  return 'MIXED (conflict shown, not netted)';
}

export function runOne(f) {
  const per = {};
  for (const [k, fn] of Object.entries(ENGINES)) per[k] = fn(f);
  return { id: f.id, name: f.name, ladder: ladder(Object.values(per).flatMap(p => p.routes)), engines: per };
}
export function runAll(featuresById) {
  const out = {};
  for (const [id, f] of Object.entries(featuresById)) { f.id = id; out[id] = runOne(f); }
  return out;
}
export { P, D };

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const [, , inPath, outPath] = process.argv;
  const feats = JSON.parse(fs.readFileSync(inPath, 'utf8'));
  const res = runAll(feats.compounds);
  fs.writeFileSync(outPath, JSON.stringify({ generated: new Date().toISOString(), spec: 'RULES.md v1', results: res }, null, 1));
  console.log('engines ran for', Object.keys(res).length, 'compounds');
}
