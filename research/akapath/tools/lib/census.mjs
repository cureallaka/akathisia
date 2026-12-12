// The census is how "the agent can always see the folder population".
// It is a compact index of everything already written, rebuilt from disk on every
// run and injected verbatim into every generator prompt. At ~45 tokens per entry,
// 500 pathways cost ~22k tokens - trivial against a 1M context window, and it
// removes the need for a separate dedup pass.
import { loadPathways, aliasKey, writeJSON, DIRS } from './core.mjs';
import path from 'node:path';

export function buildCensus() {
  const items = loadPathways();
  const entries = [];
  const byAlias = new Map();   // normalised alias -> slug
  const byTarget = new Map();  // gene symbol -> [slug]
  const declared = new Set();  // slugs referenced by interactions[]
  const present = new Set();

  for (const { data: p } of items) {
    if (!p.slug) continue;
    present.add(p.slug);
    const sig = p.scores?.signature || '';
    entries.push({
      slug: p.slug,
      name: p.canonical_name,
      system: p.system,
      targets: (p.targets || []).map((t) => `${t.symbol}:${t.direction}`),
      signature: sig,
      composite: p.scores?.composite ?? null,
      discovery_value: p.scores?.discovery_value ?? null,
      evidence: p.scores?.best_evidence_tier ?? null,
      status: p.status || 'draft',
      one_line: p.one_line || '',
      aliases: p.aliases || [],
      revision: p.provenance?.revision ?? 1,
    });

    for (const a of [p.canonical_name, p.slug, ...(p.aliases || [])]) {
      if (a) byAlias.set(aliasKey(a), p.slug);
    }
    for (const t of p.targets || []) {
      if (!t.symbol) continue;
      const k = t.symbol.toUpperCase();
      if (!byTarget.has(k)) byTarget.set(k, []);
      byTarget.get(k).push(p.slug);
    }
    for (const ix of p.interactions || []) if (ix.slug) declared.add(ix.slug);
  }

  entries.sort((a, b) => (b.composite ?? -1) - (a.composite ?? -1));
  // A dangling slug must not be a slug, name or alias we already track: edges
  // that reference a merged-away duplicate's old name would otherwise be
  // "closed" by writing a fresh record under the dead slug, resurrecting the
  // duplicate the dedup pass just removed. Redirecting such an edge to its
  // surviving alias is the reviewer/retarget's job; creating is wrong.
  const dangling = [...declared]
    .filter((s) => !present.has(s) && !byAlias.has(aliasKey(s)))
    .sort();

  return {
    generated_at: new Date().toISOString(),
    count: entries.length,
    entries,
    by_alias: Object.fromEntries(byAlias),
    by_target: Object.fromEntries([...byTarget].map(([k, v]) => [k, v.sort()])),
    dangling_slugs: dangling,
    systems: [...new Set(entries.map((e) => e.system))].sort(),
  };
}

export function saveCensus(census) {
  writeJSON(path.join(DIRS.root, 'census.json'), census);
  return census;
}

// Compact, token-cheap rendering for the prompt. One line per pathway.
export function renderCensusForPrompt(census) {
  if (!census.count) {
    return 'FOLDER IS EMPTY. No pathways exist yet. Every pathway you write is a CREATE.';
  }
  const lines = census.entries.map((e) => {
    const al = e.aliases.length ? ` [aka: ${e.aliases.slice(0, 6).join('; ')}]` : '';
    const tg = e.targets.length ? ` <${e.targets.slice(0, 4).join(', ')}>` : '';
    return `- ${e.slug} | ${e.name}${tg} | ${e.system} | ${e.signature} | composite=${e.composite ?? '-'} | rev${e.revision}${al}`;
  });
  let out = `EXISTING PATHWAYS (${census.count}) - read every line before writing anything:\n${lines.join('\n')}`;
  if (census.dangling_slugs.length) {
    out += `\n\nDANGLING SLUGS - referenced by an existing pathway's interactions[] but never written. These are known gaps and are high-priority CREATE candidates if they fall in your domain:\n${census.dangling_slugs.map((s) => `- ${s}`).join('\n')}`;
  }
  return out;
}

// Detects a proposed slug/alias colliding with something already on disk.
export function findCollision(census, slug, aliases = [], canonical = '') {
  if (census.by_alias[aliasKey(slug)]) return census.by_alias[aliasKey(slug)];
  for (const a of [canonical, ...aliases]) {
    if (!a) continue;
    const hit = census.by_alias[aliasKey(a)];
    if (hit) return hit;
  }
  return null;
}
