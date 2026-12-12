// Wrap already banked MPR results; no engines, comparator reports or paid calls are run here.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const STATES = ['acute', 'tardive', 'withdrawal', 'chronic_persistent', 'unspecified'];
const AXES = ['benefit', 'harm', 'tolerability'];

// Views are nested filters over the same clusters. Their numeric totals cannot be summed.
// Keep the stable cluster ID once and retain its outcome, population, provenance and timing.
export function summarizeV3Coverage(rank) {
  if (rank?.version !== 3 || !Array.isArray(rank.records)) throw new Error('Reviewed v3 records are unavailable');
  const counts = {}, details = {};
  for (const rec of rank.records) {
    const clusters = new Map();
    for (const state of STATES) {
      const view = rec.views?.[state]?.all?.all;
      if (!view) throw new Error(`Missing all-domain / all-provenance view: ${rec.id}/${state}`);
      for (const axis of AXES) {
        const drivers = view.drivers?.[axis];
        if (!Array.isArray(drivers) || drivers.length !== view[axis]) throw new Error(`Invalid drivers: ${rec.id}/${state}/${axis}`);
        for (const driver of drivers) {
          if (!driver?.id || !['human', 'animal'].includes(driver.domain)) throw new Error(`Missing cluster identity/domain: ${rec.id}/${state}/${axis}`);
          const domain = driver.domain;
          const direct = rec.views?.[state]?.[domain]?.direct?.drivers?.[axis];
          if (!Array.isArray(direct)) throw new Error(`Missing direct provenance view: ${rec.id}/${state}/${domain}/${axis}`);
          const provenance = direct.some(d => d.id === driver.id) ? 'direct' : 'borrowed';
          const previous = clusters.get(driver.id);
          if (previous && (previous.axis !== axis || previous.domain !== domain || previous.provenance !== provenance)) throw new Error(`Inconsistent cluster metadata: ${driver.id}`);
          const entry = previous || { axis, domain, provenance, states: new Set() };
          entry.states.add(state);
          clusters.set(driver.id, entry);
        }
      }
    }
    const axes = Object.fromEntries(AXES.map(axis => [axis, 0]));
    const groups = new Map();
    for (const cluster of clusters.values()) {
      axes[cluster.axis]++;
      const key = [cluster.axis, cluster.domain, cluster.provenance].join('/');
      const group = groups.get(key) || { axis: cluster.axis, domain: cluster.domain, provenance: cluster.provenance, n: 0, timings: {} };
      group.n++;
      for (const state of cluster.states) group.timings[state] = (group.timings[state] || 0) + 1;
      groups.set(key, group);
    }
    counts[rec.id] = clusters.size;
    details[rec.id] = { axes, groups: [...groups.values()] };
  }
  return { counts, details };
}

export function buildMprData() {
  const here = path.dirname(fileURLToPath(import.meta.url));
  const root = path.resolve(here, '..', '..', '..', '..');
  const res = JSON.parse(fs.readFileSync(path.join(here, '..', 'mpr-results.json'), 'utf8'));
  const xtPath = path.join(root, 'pathways', 'rank', 'crosstension.json');
  const xt = fs.existsSync(xtPath) ? JSON.parse(fs.readFileSync(xtPath, 'utf8')) : [];
  const readPayload = file => { const raw = fs.readFileSync(path.join(root, file), 'utf8'); return JSON.parse(raw.slice(raw.indexOf('{')).replace(/;\s*$/, '')); };
  const v2 = readPayload('akathisia-v2-data.js');
  const meta = Object.fromEntries(v2.rows.map(r => [r.id, { name: r.name, exposure: r.exposure, families: r.families, buckets: r.buckets }]));
  let coverage = { counts: {}, details: {} }, coverageStatus;
  try {
    coverage = summarizeV3Coverage(readPayload('akathisia-rank-data.js'));
    coverageStatus = { available: true, records: Object.keys(coverage.counts).length };
  } catch (error) {
    // A missing/invalid rank is unavailable coverage, never a zero-evidence result.
    coverageStatus = { available: false, message: error.message };
  }
  const data = {
    generated: new Date().toISOString(), spec: 'RULES.md v2',
    calibration: { summary: 'ρ=0.698 (PARTIAL, displayed) · gates 15/15 · blind 12/12 after label fix · full reports: pathways/rank/mpr/CALIBRATION.md + CALIBRATION-v1.md' },
    results: res.results, meta, v3Coverage: coverage.counts, v3CoverageDetails: coverage.details,
    v3CoverageStatus: coverageStatus, crosstensions: xt,
  };
  const output = path.join(root, 'akathisia-mpr-data.js');
  fs.writeFileSync(output, 'window.MPR_DATA=' + JSON.stringify(data) + ';\n');
  console.log('akathisia-mpr-data.js written,', Math.round(fs.statSync(output).size / 1024), 'KB');
  return data;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) buildMprData();
