// Minimal JSON-Schema validator covering the subset pathway.schema.json uses,
// plus the x-enum indirection that keeps enums.json the single vocabulary source.
// Hand-rolled on purpose: no dependency means nothing to install and nothing to
// break when the machine is offline.
import { SCHEMA, ENUMS } from './core.mjs';

function typeOf(v) {
  if (v === null) return 'null';
  if (Array.isArray(v)) return 'array';
  if (Number.isInteger(v)) return 'integer';
  return typeof v;
}
const typeOk = (v, t) => {
  const a = typeOf(v);
  if (t === 'number') return a === 'number' || a === 'integer';
  if (t === 'integer') return a === 'integer';
  return a === t;
};

function resolve(node, root) {
  if (node && node.$ref) {
    const parts = node.$ref.replace(/^#\//, '').split('/');
    let cur = root;
    for (const p of parts) cur = cur[p];
    return cur;
  }
  return node;
}

function walk(value, schema, root, path, errs) {
  schema = resolve(schema, root);
  if (!schema) return;

  if (schema.type) {
    const types = Array.isArray(schema.type) ? schema.type : [schema.type];
    if (!types.some((t) => typeOk(value, t))) {
      errs.push(`${path}: expected ${types.join('|')}, got ${typeOf(value)}`);
      return;
    }
  }
  if (value === null || value === undefined) return;

  if (schema.const !== undefined && value !== schema.const) {
    errs.push(`${path}: must equal ${JSON.stringify(schema.const)}, got ${JSON.stringify(value)}`);
  }

  // Enum, either inline or by reference into enums.json.
  const enumList = schema.enum || (schema['x-enum'] ? ENUMS[schema['x-enum']] : null);
  if (enumList && typeof value === 'string' && !enumList.includes(value)) {
    const near = enumList.filter((e) => e.includes(value.slice(0, 4)) || value.includes(e.slice(0, 4))).slice(0, 3);
    errs.push(`${path}: "${value}" not in ${schema['x-enum'] || 'enum'}${near.length ? ` (did you mean ${near.join(', ')}?)` : ''}`);
  }

  if (typeof value === 'string') {
    if (schema.minLength && value.length < schema.minLength) errs.push(`${path}: too short (${value.length} < ${schema.minLength})`);
    if (schema.maxLength && value.length > schema.maxLength) errs.push(`${path}: too long (${value.length} > ${schema.maxLength})`);
    if (schema.pattern && !new RegExp(schema.pattern).test(value)) errs.push(`${path}: "${value}" fails /${schema.pattern}/`);
  }
  if (typeof value === 'number') {
    if (schema.minimum !== undefined && value < schema.minimum) errs.push(`${path}: ${value} < min ${schema.minimum}`);
    if (schema.maximum !== undefined && value > schema.maximum) errs.push(`${path}: ${value} > max ${schema.maximum}`);
  }
  if (Array.isArray(value)) {
    if (schema.minItems && value.length < schema.minItems) errs.push(`${path}: needs >= ${schema.minItems} items, got ${value.length}`);
    if (schema.items) value.forEach((v, i) => walk(v, schema.items, root, `${path}[${i}]`, errs));
  }
  if (typeOf(value) === 'object') {
    for (const r of schema.required || []) {
      if (value[r] === undefined) errs.push(`${path}: missing required "${r}"`);
    }
    const props = schema.properties || {};
    if (schema.additionalProperties === false) {
      for (const k of Object.keys(value)) {
        if (!(k in props)) errs.push(`${path}: unexpected property "${k}"`);
      }
    }
    for (const [k, sub] of Object.entries(props)) {
      if (value[k] !== undefined) walk(value[k], sub, root, `${path}.${k}`, errs);
    }
  }
}

export function validatePathway(p) {
  const errs = [];
  walk(p, SCHEMA, SCHEMA, '$', errs);
  errs.push(...semanticChecks(p));
  return errs;
}

// Rules the schema cannot express but the rubric demands. These catch the
// failure modes that actually happen: unsupported harm claims, masking dressed
// up as amelioration, and rationales copy-pasted across all four phenotypes.
function semanticChecks(p) {
  const errs = [];
  const r = p.phenotype_ratings || {};

  const negatives = ENUMS.phenotypes.filter((ph) => (r[ph]?.effect ?? 0) < 0);
  if (negatives.length && !(p.risks || []).length) {
    errs.push(`semantic: negative effect in [${negatives.join(', ')}] but risks[] is empty - a worsening claim must carry a matching risk entry`);
  }

  for (const ph of ENUMS.phenotypes) {
    const rt = r[ph];
    if (!rt) continue;
    if (rt.masking_only && rt.effect > 1) {
      errs.push(`semantic: ${ph} is masking_only but effect=${rt.effect} - symptomatic relief caps at +1 (docs/PHENOTYPES.md)`);
    }
  }

  const rationales = ENUMS.phenotypes.map((ph) => (r[ph]?.rationale || '').trim().toLowerCase()).filter(Boolean);
  if (rationales.length === 4 && new Set(rationales).size === 1) {
    errs.push('semantic: all four phenotype rationales are identical - each must argue from that phenotype\'s own mechanism');
  }

  if (!(p.evidence || []).length) errs.push('semantic: evidence[] must have at least one entry (use tier mechanistic_inference with citations: [] if purely theoretical)');

  for (const [i, e] of (p.evidence || []).entries()) {
    for (const [j, c] of (e.citations || []).entries()) {
      if (!c.pmid && !c.source_note) {
        errs.push(`semantic: evidence[${i}].citations[${j}] has neither pmid nor source_note`);
      }
    }
  }

  if (p.slug && p.id && p.id !== `pw_${p.slug.replace(/-/g, '_')}`) {
    errs.push(`semantic: id "${p.id}" does not match slug "${p.slug}"`);
  }
  return errs;
}
