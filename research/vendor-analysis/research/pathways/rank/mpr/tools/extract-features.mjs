// MPR feature extractor — deterministic, no scores, edges only.
// Reads the 119 akathisia-corpus ids from akathisia-v2-data.js and scans graphs2/<id>.json
// for layer-2 target_protein interactions. Output: ../features.json + unmapped report.
// Usage: node extract-features.mjs [--root vendor-analysis-root]
import fs from 'fs';
import path from 'path';
import url from 'url';

const here = path.dirname(url.fileURLToPath(import.meta.url));
const rootArg = process.argv.includes('--root') ? process.argv[process.argv.indexOf('--root') + 1] : null;
const ROOT = rootArg || path.resolve(here, '..', '..', '..', '..'); // .../vendor-analysis
const GRAPHS = path.join(ROOT, 'pathways', 'graphs2');
const V2 = path.join(ROOT, 'akathisia-v2-data.js');
const OUT = path.join(here, '..', 'features.json');
const MAPREPORT = path.join(here, '..', 'receptor-map-report.json');

// Canonical receptor map: key -> {label, uniprot[], labelRx}
const RECEPTORS = {
  drd1: { uniprot: ['P21728'], rx: /\bD1\b.*receptor|DRD1/i },
  drd2: { uniprot: ['P14416'], rx: /\bD2\b.*receptor|DRD2|D2-like/i },
  drd3: { uniprot: ['P35462'], rx: /\bD3\b.*receptor|DRD3/i },
  drd4: { uniprot: ['P21917'], rx: /\bD4\b.*receptor|DRD4/i },
  drd5: { uniprot: ['P21918'], rx: /\bD5\b.*receptor|DRD5/i },
  htr1a: { uniprot: ['P08908'], rx: /5-?HT1A/i },
  htr1b: { uniprot: ['P28222'], rx: /5-?HT1B/i },
  htr1d: { uniprot: ['P28221'], rx: /5-?HT1D/i },
  htr2a: { uniprot: ['P28223'], rx: /5-?HT2A/i },
  htr2b: { uniprot: ['P41595'], rx: /5-?HT2B/i },
  htr2c: { uniprot: ['P28335'], rx: /5-?HT2C/i },
  htr3a: { uniprot: ['P46098'], rx: /5-?HT3/i },
  htr5a: { uniprot: ['P47898'], rx: /5-?HT5/i },
  htr6: { uniprot: ['P50489'], rx: /5-?HT6/i },
  htr7: { uniprot: ['P34969'], rx: /5-?HT7/i },
  adra1: { uniprot: ['P35348', 'P35346', 'P25100'], rx: /alpha-?1[ABD]?|α1[ABD]?-?adrenoceptor|ADRA1/i },
  adra2: { uniprot: ['P08913', 'P18089', 'P18825'], rx: /alpha-?2|α2-?adrenoceptor|ADRA2/i },
  adrb1: { uniprot: ['P08588'], rx: /beta-?1|β1-?adrenoceptor|ADRB1/i },
  adrb2: { uniprot: ['P07550'], rx: /beta-?2|β2-?adrenoceptor|ADRB2/i },
  adrb3: { uniprot: ['P13945'], rx: /beta-?3|β3-?adrenoceptor|ADRB3/i },
  adrbx: { uniprot: [], rx: /beta-?adrenergic|β-?adrenergic/i },
  adora1: { uniprot: ['P30542'], rx: /adenosine A1|ADORA1/i },
  adora2a: { uniprot: ['P29274'], rx: /adenosine A2A|ADORA2A/i },
  adora2b: { uniprot: ['P29275'], rx: /adenosine A2B|ADORA2B/i },
  taar1: { uniprot: ['Q96RJ0'], rx: /TAAR1|trace amine/i },
  sigma1: { uniprot: ['Q99720'], rx: /sigma-?1|σ1/i },
  sigma2: { uniprot: ['Q5T2I2'], rx: /sigma-?2|σ2|TMEM97/i },
  chrm1: { uniprot: ['P11229'], rx: /M1.*muscarinic|muscarinic.*M1|CHRM1/i },
  chrm2: { uniprot: ['P08172'], rx: /M2.*muscarinic|muscarinic.*M2|CHRM2/i },
  chrm3: { uniprot: ['P20309'], rx: /M3.*muscarinic|muscarinic.*M3|CHRM3/i },
  chrm4: { uniprot: ['P08173'], rx: /M4.*muscarinic|muscarinic.*M4|CHRM4/i },
  chrm5: { uniprot: ['P08912'], rx: /M5.*muscarinic|muscarinic.*M5|CHRM5/i },
  hrh1: { uniprot: ['P35367'], rx: /H1.*histamine|histamine.*H1|HRH1/i },
  net: { uniprot: ['P22463'], rx: /noradrenaline transporter|norepinephrine transporter|NET\b|SLC6A2/i },
  dat: { uniprot: ['Q01959'], rx: /dopamine transporter|DAT\b|SLC6A3/i },
  sert: { uniprot: ['P31645'], rx: /serotonin transporter|SERT\b|SLC6A4/i },
  vmat2: { uniprot: ['Q15873'], rx: /VMAT2|vesicular monoamine transporter 2|SLC18A2/i },
  oprm1: { uniprot: ['P35372'], rx: /mu.?opioid|μ-?opioid|MOR\b|OPRM1|Opioid receptor \(mu/i },
  oprk1: { uniprot: ['P41145'], rx: /kappa.?opioid|κ-?opioid|KOR\b|OPRK1/i },
  oprd1: { uniprot: ['P41143'], rx: /delta.?opioid|δ-?opioid|DOR\b|OPRD1/i },
  grin: { uniprot: ['Q05586', 'Q13255', 'Q13224', 'Q12879', 'Q13001'], rx: /NMDA|GRIN|glutamate \[NMDA\]/i },
  gabra: { uniprot: ['P14867', 'P47869', 'P34903', 'P48169', 'P31644', 'P18505'], rx: /GABA[-_ ]?A/i },
  gabab: { uniprot: ['O14841', 'O14842'], rx: /GABA[-_ ]?B|GB1\/GB2/i },
  grm23: { uniprot: ['Q14416', 'Q14832'], rx: /mGlu2|mGlu3|GRM2|GRM3/i },
  grm5: { uniprot: ['Q14833'], rx: /mGlu5|GRM5/i },
  gria: { uniprot: ['P39086', 'P42262', 'Q13002'], rx: /AMPA|GluA1|GRIA/i },
  maoa: { uniprot: ['P21397'], rx: /MAO-?A|monoamine oxidase A/i },
  maob: { uniprot: ['P27338'], rx: /MAO-?B|monoamine oxidase B/i },
  pde4: { uniprot: ['Q08170', 'Q08493', 'Q08494', 'Q08495'], rx: /PDE4|phosphodiesterase 4/i },
  cnr1: { uniprot: ['P21554'], rx: /CB1|cannabinoid CB1|CNR1/i },
  tau: { uniprot: ['P10636-8'], rx: /Tau protein|MAPT/i },
};

function mapNode(n) {
  if (!n || n.kind !== 'target_protein') return null;
  const up = String(n.primary_id || '');
  const xm = n.xrefs || {};
  const ids = [up, xm.UniProt].filter(Boolean).map(String);
  for (const [key, spec] of Object.entries(RECEPTORS)) {
    if (ids.some(i => spec.uniprot.includes(i))) return key;
  }
  const label = String(n.label || '');
  for (const [key, spec] of Object.entries(RECEPTORS)) {
    if (spec.rx.test(label)) return key;
  }
  return null; // target protein we don't consume
}

function sourceRel(srcId, nodeById, compoundId) {
  if (srcId === 'class' || srcId === 'n0_class') return 'class';
  const n = nodeById.get(srcId);
  if (!n) return srcId === compoundId ? 'direct' : 'other';
  if (n.kind === 'metabolite') return 'metabolite';
  if (n.kind === 'compound') return n.id === compoundId ? 'direct' : 'component';
  return srcId === compoundId ? 'direct' : 'other';
}

// load record ids
let v2raw = fs.readFileSync(V2, 'utf8');
v2raw = v2raw.slice(v2raw.indexOf('{')).replace(/;\s*$/, '');
const V2DATA = JSON.parse(v2raw);
const ids = V2DATA.rows.map(r => r.id);
const names = Object.fromEntries(V2DATA.rows.map(r => [r.id, r.name]));

const compounds = {};
const unmapped = {};
let filesUsed = 0, filesMissing = [], edgesScanned = 0, featuresEmitted = 0;

for (const id of ids) {
  const fp = path.join(GRAPHS, id + '.json');
  if (!fs.existsSync(fp)) { filesMissing.push(id); compounds[id] = { name: names[id] || id, edges: [], features: {}, missing_graph: true }; continue; }
  filesUsed++;
  const j = JSON.parse(fs.readFileSync(fp, 'utf8'));
  const nodeById = new Map(j.nodes.map(n => [n.id, n]));
  const feats = {};
  const list = [];
  for (const e of j.edges) {
    edgesScanned++;
    const key = mapNode(nodeById.get(e.target));
    if (!key) {
      const t = nodeById.get(e.target);
      if (t && t.kind === 'target_protein' && !unmapped[t.label]) unmapped[t.label] = { file: id, uniprot: t.primary_id || null };
      continue;
    }
    const rel = sourceRel(e.source, nodeById, id);
    const rec = {
      edge: e.id, target: key, type: e.type || 'binds', sign: e.sign ?? 0,
      rel,
      quant: e.quant && typeof e.quant === 'object' ? { metric: e.quant.metric, value: e.quant.value, unit: e.quant.unit } : null,
      grade: e.evidence?.grade ?? null, inferred: !!e.evidence?.inferred,
      salience: e.salience ?? null, source: e.source,
      condition: e.condition?.applies_when || null,
      tier: e.tier || null,
    };
    list.push(rec); featuresEmitted++;
    (feats[key] ??= []).push(rec);
  }
  compounds[id] = { name: names[id] || id, edges: list, features: feats, missing_graph: false };
}

fs.writeFileSync(OUT, JSON.stringify({
  generated: new Date().toISOString(), source: 'graphs2/*.json', records: ids.length,
  filesUsed, filesMissing, edgesScanned, featuresEmitted, compounds,
}, null, 1));
fs.writeFileSync(MAPREPORT, JSON.stringify({
  receptors: Object.keys(RECEPTORS), unmappedTargets: unmapped, filesMissing,
}, null, 1));
console.log(`records=${ids.length} filesUsed=${filesUsed} missing=${filesMissing.length} edgesScanned=${edgesScanned} features=${featuresEmitted}`);
console.log('unmapped target_protein labels:', Object.keys(unmapped).length);
