// MPR calibration anchors — feature vectors in the same schema as features.json.
// Pharmacology from standard published profiles (PDSP/FDA labels/Stahl tables; see ANCHORS-DRAFT.md
// for epidemiology citations). epistemic: 'measured' (binding/occupancy known) vs 'inferred'
// (class-level transfer). Epidemiology targets live separately in CALIBRATION targets below.
export const ANCHORS = {
  haloperidol: { name: 'Haloperidol', occ: 0.92, features: {
    drd2: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 1.2 })],
    drd3: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 7 })],
    htr2a: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 60 })],
    adra1: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 15 })],
  } },
  fluphenazine: { name: 'Fluphenazine', occ: 0.95, features: {
    drd2: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 1.9 })],
    htr2a: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 30 })],
  } },
  risperidone: { name: 'Risperidone', occ: 0.82, features: {
    drd2: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 2.2 })],
    htr2a: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 0.6 })],
    adra1: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 12 })],
    adra2: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 1000 })],
  } },
  olanzapine: { name: 'Olanzapine', occ: 0.75, features: {
    drd2: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 11 })],
    htr2a: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 4 })],
    hrh1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 7 })],
    chrm1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 1.9 })],
  } },
  quetiapine: { name: 'Quetiapine', occ: 0.35, features: {
    drd2: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 329 })],
    hrh1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 8.3 })],
    adra1: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 60 })],
  } },
  ziprasidone: { name: 'Ziprasidone', occ: 0.65, features: {
    drd2: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 3.1 })],
    htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 0.2 })],
    htr1a: [e('agonist', 'E3', 'measured', { metric: 'Ki', value: 3.4 })],
    sert: [e('inhibits_transporter', 'E3', 'measured', { metric: 'Ki', value: 1.4 })],
    dat: [e('inhibits_transporter', 'E3', 'measured', { metric: 'Ki', value: 4 })],
    net: [e('inhibits_transporter', 'E3', 'measured', { metric: 'Ki', value: 16 })],
  } },
  aripiprazole: { name: 'Aripiprazole', occ: 0.87, features: {
    drd2: [e('partial_agonist', 'E1', 'measured', { metric: 'Ki', value: 0.34, emax: 54 })],
    htr2a: [e('partial_agonist', 'E3', 'measured', { metric: 'Ki', value: 8.7 })],
    htr1a: [e('partial_agonist', 'E3', 'measured', { metric: 'Ki', value: 1.7 })],
  } },
  cariprazine: { name: 'Cariprazine', occ: 0.45, features: {
    drd3: [e('partial_agonist', 'E2', 'measured', { metric: 'Ki', value: 0.08, emax: 53 })],
    drd2: [e('partial_agonist', 'E2', 'measured', { metric: 'Ki', value: 0.6, emax: 53 })],
    htr2a: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 130 })],
  } },
  brexpiprazole: { name: 'Brexpiprazole', occ: 0.80, features: {
    drd2: [e('partial_agonist', 'E2', 'measured', { metric: 'Ki', value: 0.11, emax: 40 })],
    htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 0.47 })],
  } },
  lumateperone: { name: 'Lumateperone', occ: 0.39, features: {
    drd2: [e('partial_agonist', 'E2', 'measured', { metric: 'Ki', value: 9 })],
    htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 0.5 })],
  } },
  amisulpride: { name: 'Amisulpride', occ: 0.60, features: {
    drd2: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 1.7 })],
    drd3: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 1.7 })],
  } },
  fluoxetine: { name: 'Fluoxetine', features: {
    sert: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 1.1 })],
    htr2c: [e('antagonist', 'E4', 'measured', { metric: 'Ki', value: 270 })],
    dat: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 3900 })],
  } },
  sertraline: { name: 'Sertraline', features: { sert: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 0.3 })], dat: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 25 })] } },
  paroxetine: { name: 'Paroxetine', features: { sert: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 0.1 })], net: [e('inhibits_transporter', 'E3', 'measured', { metric: 'Ki', value: 40 })] } },
  venlafaxine: { name: 'Venlafaxine', features: { sert: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 7.5 })], net: [e('inhibits_transporter', 'E2', 'measured', { metric: 'Ki', value: 106 })] } },
  propranolol: { name: 'Propranolol', bbb: 'good', features: {
    adrb1: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 1.8 })],
    adrb2: [e('antagonist', 'E1', 'measured', { metric: 'Ki', value: 1.5 })],
    htr1b: [e('binds', 'E4', 'measured', { metric: 'Ki', value: 60 })],
  } },
  nadolol: { name: 'Nadolol', bbb: 'poor', features: { adrb1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 1.0 })], adrb2: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 1.0 })] } },
  betaxolol: { name: 'Betaxolol', bbb: 'good', features: { adrb1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 0.4 })] } },
  mirtazapine: { name: 'Mirtazapine', features: {
    adra2: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 20 })],
    htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 21 })],
    htr2c: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 39 })],
    hrh1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 0.2 })],
  } },
  mianserin: { name: 'Mianserin', features: { htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 21 })], adra2: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 55 })], hrh1: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 1 })] } },
  cyproheptadine: { name: 'Cyproheptadine', features: { htr2a: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 6 })], hrh1: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 0.6 })] } },
  trazodone: { name: 'Trazodone', features: { htr2a: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 36 })], sert: [e('inhibits_transporter', 'E3', 'measured', { metric: 'Ki', value: 160 })], adra1: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 28 })] } },
  b6: { name: 'Vitamin B6 (pyridoxine)', features: {} },
  clonazepam: { name: 'Clonazepam', features: { gabra: [e('pam', 'E2', 'measured')] } },
  biperiden: { name: 'Biperiden', features: { chrm1: [e('antagonist', 'E2', 'measured', { metric: 'Ki', value: 21 })], chrm2: [e('antagonist', 'E3', 'measured', { metric: 'Ki', value: 21 })] } },
  valbenazine: { name: 'Valbenazine', features: { vmat2: [e('inhibits_enzyme', 'E2', 'measured', { metric: 'Ki', value: 63 })] } },
  methylphenidate: { name: 'Methylphenidate', features: { dat: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 84 })], net: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 103 })] } },
  amphetamine: { name: 'Amphetamine', features: { dat: [e('releaser', 'E1', 'measured')], net: [e('releaser', 'E1', 'measured')] } },
  atomoxetine: { name: 'Atomoxetine', features: { net: [e('inhibits_transporter', 'E1', 'measured', { metric: 'Ki', value: 4.5 })], sert: [e('inhibits_transporter', 'E2', 'measured', { metric: 'Ki', value: 77 })] } },
  reserpine: { name: 'Reserpine', features: { vmat2: [e('inhibits_enzyme', 'E2', 'measured')] } },
  tetrabenazine: { name: 'Tetrabenazine', features: { vmat2: [e('inhibits_enzyme', 'E2', 'measured', { metric: 'Ki', value: 2 })] } },
};
function e(type, grade, epist, quant) { return { type, grade, epist, quant: quant || null, rel: 'direct', edge: 'anchor' }; }

// ---- calibration targets (epidemiology cited in ANCHORS-DRAFT.md) ----
export const TARGETS = {
  incidenceOrdering: [ // 493-patient pooled cohort, PMID 28567698 (in-sample fidelity block)
    ['haloperidol', 57], ['risperidone', 20], ['aripiprazole', 18.2], ['ziprasidone', 17.2], ['olanzapine', 3.6], ['quetiapine', 3.5],
  ],
  inSample: ['haloperidol', 'fluphenazine', 'risperidone', 'olanzapine', 'quetiapine', 'ziprasidone', 'aripiprazole', 'cariprazine', 'brexpiprazole', 'amisulpride', 'lumateperone', 'reserpine', 'tetrabenazine', 'mirtazapine', 'mianserin', 'cyproheptadine', 'trazodone', 'clonazepam', 'biperiden'],
  blind: ['fluoxetine', 'sertraline', 'paroxetine', 'venlafaxine', 'propranolol', 'nadolol', 'betaxolol', 'valbenazine', 'methylphenidate', 'amphetamine', 'atomoxetine', 'b6'],
  gates: [
    { id: 'G1 aripiprazole-not-low', check: (id, r) => id !== 'aripiprazole' || !/LOWERS|NO-ROUTE/.test(r.ladder) },
    { id: 'G2 amisulpride-raises-despite-5HT-inert', check: (id, r) => id !== 'amisulpride' || /RAISES/.test(r.ladder) },
    { id: 'G3 lumateperone-nocall-at-39pct', check: (id, r) => { if (id !== 'lumateperone') return true; const lp = r.engines.L.routes.filter(x => x.rule === 'L-PARTIAL'); return lp.length === 0 || /occupan/.test(JSON.stringify(lp)); } },
    { id: 'G4 nadolol-does-not-lower', check: (id, r) => id !== 'nadolol' || !/LOWERS/.test(r.ladder) },
    { id: 'G5 betaxolol-lowers', check: (id, r) => id !== 'betaxolol' || /LOWERS/.test(r.ladder) },
    { id: 'G6 propranolol-lowers', check: (id, r) => id !== 'propranolol' || /LOWERS/.test(r.ladder) },
    { id: 'G7 ssri-acute-raise', check: (id, r) => { if (!['fluoxetine', 'sertraline', 'paroxetine', 'venlafaxine'].includes(id)) return true; return /RAISES/.test(r.ladder); } },
    { id: 'G8 atomoxetine-nocall', check: (id, r) => id !== 'atomoxetine' || !/RAISES/.test(r.ladder) },
    { id: 'G9 b6-miss-displayed', check: (id, r) => { if (id !== 'b6') return true; return r.ladder === 'NO-ROUTE'; } }, // expected miss: mechanism open; must DISPLAY as no-route, not invent relief
    { id: 'G10 mirtazapine-lowers', check: (id, r) => id !== 'mirtazapine' || /LOWERS/.test(r.ladder) },
    { id: 'G11 trazodone-lowers', check: (id, r) => id !== 'trazodone' || /LOWERS/.test(r.ladder) },
    { id: 'G12 clonazepam-lowers-transient', check: (id, r) => id !== 'clonazepam' || /LOWERS/.test(r.ladder) },
    { id: 'G13 haloperidol-raises-strong', check: (id, r) => id !== 'haloperidol' || /RAISES/.test(r.ladder) },
    { id: 'G14 quetiapine-not-raises', check: (id, r) => id !== 'quetiapine' || !/RAISES-STRONG/.test(r.ladder) },
    { id: 'G15 methylphenidate-contested-flag', check: (id, r) => { if (id !== 'methylphenidate') return true; const j = JSON.stringify(r); return /contested|NOT settled/i.test(j); } },
  ],
};
