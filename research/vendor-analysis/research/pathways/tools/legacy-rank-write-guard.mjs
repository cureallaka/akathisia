// Legacy rank tools share output/input paths with the sealed v3 rank. Check before any mutation.
import fs from 'node:fs';
import path from 'node:path';

const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const STATES = ['acute', 'tardive', 'withdrawal', 'chronic_persistent'];

export function assertLegacyRankWritable(root, operation = 'Legacy rank write') {
  const filename = path.join(root, 'akathisia-rank-data.js');
  const refuse = reason => { throw new Error(`${operation} refused: ${reason}. No files changed by this tool.`); };
  let script;
  try { script = fs.readFileSync(filename, 'utf8'); }
  catch (error) {
    if (error.code === 'ENOENT') return; // A new legacy project has no canonical output yet.
    refuse(`cannot read canonical rank ${filename}: ${error.message}`);
  }

  // Parse the data assignment only; never execute a generated payload to learn its version.
  const trimmed = script.replace(/^\uFEFF/u, '').trim();
  const assignment = trimmed.match(/^window\.AKATHISIA_RANK\s*=\s*/u);
  if (!assignment) refuse(`canonical rank ${filename} is malformed or unrecognized`);
  let json = trimmed.slice(assignment[0].length);
  if (json.endsWith(';')) json = json.slice(0, -1).trimEnd();
  let data;
  try { data = JSON.parse(json); }
  catch { refuse(`canonical rank ${filename} is malformed or unrecognized`); }
  if (!isObject(data)) refuse(`canonical rank ${filename} is malformed or unrecognized`);
  if (Object.hasOwn(data, 'version')) {
    if (!Number.isSafeInteger(data.version) || data.version < 1)
      refuse(`canonical rank ${filename} has a malformed version`);
    if (data.version >= 3)
      refuse(`canonical rank is v${data.version}; preserve its data, audits and historical chunks; use versioned outputs in a separate project copy`);
  }
  // Historical v1/v2 output predates the version field. A missing version alone is not proof
  // that a damaged or unrelated JSON object is safe to overwrite.
  if (!Number.isSafeInteger(data.n) || data.n < 0 || !Number.isSafeInteger(data.rated) ||
      data.rated < 0 || data.rated > data.n || !isObject(data.states) ||
      !STATES.every(state => isObject(data.states[state]) &&
        Array.isArray(data.states[state].rows) && Array.isArray(data.states[state].nosig)))
    refuse(`canonical rank ${filename} is malformed or unrecognized`);
}
