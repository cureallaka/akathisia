#!/usr/bin/env node
// T4 (review fix #4): measure the precision of the akagrid dense-retrieval
// backfill candidates against the claims they were attached to.
//
//   node tools/backfill-precision.mjs --sample [--n 40] [--seed 20260921]
//   node tools/backfill-precision.mjs --report --verdicts runs/backfill-precision-verdicts.json
//
// Step 1 (--sample): draw a seeded, deterministic sample of attached
// candidates from runs/akagrid-backfill/merge-log.jsonl (outcome "attached",
// one row per unique attachment id), join each to its claim text from
// claims.json and to the attachment's stored citation title in the record
// itself, and fetch the abstracts from PubMed E-utilities (efetch, free, no
// key, <= 1 request/second, tool=akathisia-research-program, no email; every
// response cached under runs/akagrid-backfill/abstracts-cache/ - gitignored -
// so a re-run makes no requests). Writes runs/backfill-precision-sample.json.
//
// Step 2 (--report): the adjudication itself is NOT mechanical - a language
// model (the same broad family as the corpus's generators) reads each
// abstract and files supports / tests / contradicts / on_topic / unrelated
// with a one-line reason in a verdicts file. This step joins the verdicts to
// the sample, computes the precision estimate with a Wilson 95% interval
// (code, not hand arithmetic), and writes runs/BACKFILL-PRECISION-2026-09-21.md.
//
// It PROMOTES NOTHING. Backfilled attachments stay unscored until a human
// promotes them; this output is a promotion sheet for a human, not a
// promotion.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, argFlag, nowISO, sleep } from './lib/core.mjs';

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const TOOL_PARAM = 'akathisia-research-program'; // no email anywhere
const MIN_INTERVAL_MS = 1100;
const MERGE_LOG = path.join(DIRS.runs, 'akagrid-backfill', 'merge-log.jsonl');
const CLAIMS = path.join(DIRS.runs, 'akagrid-backfill', 'claims.json');
const CACHE_DIR = path.join(DIRS.runs, 'akagrid-backfill', 'abstracts-cache');
const SAMPLE_OUT = path.join(DIRS.runs, 'backfill-precision-sample.json');
const MD_OUT = path.join(DIRS.runs, 'BACKFILL-PRECISION-2026-09-21.md');

// ---------------------------------------------------------------------------
// Deterministic sampling: mulberry32 PRNG, Fisher-Yates over the sorted
// unique attachment ids. Same seed -> same sample, forever.
// ---------------------------------------------------------------------------
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function loadAttached() {
  const byId = new Map();
  const lines = fs.readFileSync(MERGE_LOG, 'utf8').trim().split('\n');
  for (const line of lines) {
    const j = JSON.parse(line);
    if (j.outcome !== 'attached') continue;
    if (!byId.has(j.id)) byId.set(j.id, j);   // first occurrence wins
  }
  return byId;
}

// ---------------------------------------------------------------------------
// E-utilities with a 1 req/s limiter and exponential backoff on 429/5xx.
// ---------------------------------------------------------------------------
let lastCall = 0;
async function throttledFetch(url) {
  let backoff = 2000;
  for (let attempt = 0; attempt < 4; attempt++) {
    const wait = lastCall + MIN_INTERVAL_MS - Date.now();
    if (wait > 0) await sleep(wait);
    lastCall = Date.now();
    const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
    if (res.ok) return res;
    if (res.status === 429 || res.status >= 500) {
      process.stderr.write(`  . HTTP ${res.status}, backing off ${backoff}ms\n`);
      await sleep(backoff);
      backoff *= 2;
      continue;
    }
    throw new Error(`E-utilities HTTP ${res.status}`);
  }
  throw new Error('E-utilities: exhausted retries');
}

const abstractPath = (pmid) => path.join(CACHE_DIR, `${pmid}.json`);

function fetchCached(pmid) {
  try { return JSON.parse(fs.readFileSync(abstractPath(pmid), 'utf8')); } catch { return null; }
}
function storeCache(pmid, rec) {
  fs.mkdirSync(CACHE_DIR, { recursive: true });
  fs.writeFileSync(abstractPath(pmid), JSON.stringify(rec, null, 1) + '\n', 'utf8');
}

// CORRECTNESS NOTE (2026-09-21). This function previously requested
// `rettype=abstract&retmode=text` and split the blob with `/(?=^PMID: )/m`, on
// the belief that the text format prints "PMID: <id>" at the HEAD of each
// record. It prints it at the END. Every chunk therefore began with record N's
// trailing PMID line and then contained the whole of record N+1, so each
// cached file was stored under the PMID of the PREVIOUS paper, and the first
// record of every batch (having no preceding PMID line) was dropped entirely.
//
// Left unfixed, all 40 adjudications would have been judgements about the wrong
// papers, and the precision estimate - the one number akagrid's memo says
// matters downstream - would have been confidently wrong with no symptom.
//
// The fix is to stop parsing a human-readable format. `retmode=xml` delimits
// records with </PubmedArticle>, and each record carries its own <PMID>, so the
// id-to-abstract association is structural rather than inferred. The old
// `<pmid>.txt` cache files are deliberately left in place as evidence of the
// bug; the corrected cache is `<pmid>.json`.
const stripTags = (s) => String(s || '')
  .replace(/<[^>]+>/g, ' ')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'")
  .replace(/&#x([0-9a-fA-F]+);/g, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#([0-9]+);/g, (_, d) => String.fromCodePoint(Number(d)))
  .replace(/\s+/g, ' ').trim();

export function parsePubmedArticlesXML(xml) {
  const out = new Map();
  for (const m of xml.matchAll(/<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/g)) {
    const body = m[1];
    // The article's own PMID is the first <PMID> inside MedlineCitation; the
    // reference list further down can contain others, so anchor on the first.
    const pmid = (body.match(/<PMID[^>]*>(\d+)<\/PMID>/) || [])[1];
    if (!pmid) continue;
    const title = stripTags((body.match(/<ArticleTitle[^>]*>([\s\S]*?)<\/ArticleTitle>/) || [])[1]);
    const journal = stripTags((body.match(/<Journal>[\s\S]*?<Title>([\s\S]*?)<\/Title>/) || [])[1]);
    const year = Number((body.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || [])[1]) || null;
    const parts = [...body.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map((a) => stripTags(a[1]));
    const labels = [...body.matchAll(/<AbstractText[^>]*Label="([^"]*)"[^>]*>/g)].map((a) => a[1]);
    const abstract = parts.map((p, i) => (labels[i] ? `${labels[i]}: ${p}` : p)).join(' ').trim();
    out.set(pmid, { pmid, title, journal, year, abstract });
  }
  return out;
}

async function fetchAbstracts(pmidList, cache) {
  const url = `${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&tool=${TOOL_PARAM}&id=${pmidList.join(',')}`;
  let xml = cache[url];
  if (xml === undefined) {
    const res = await throttledFetch(url);
    xml = await res.text();
    cache[url] = xml;
  }
  const out = parsePubmedArticlesXML(xml);
  for (const id of pmidList) if (!out.has(id)) out.set(id, null);  // failed batch member: not cached as absent-from-PubMed
  return out;
}

async function doSample() {
  const N = Number(argFlag('n', 40));
  const SEED = Number(argFlag('seed', 20260921));
  const attached = loadAttached();
  const ids = [...attached.keys()].sort();
  const rng = mulberry32(SEED);
  // Fisher-Yates with the seeded PRNG, then take the first N.
  for (let i = ids.length - 1; i > 0; i--) {
    const j = Math.floor(rng() * (i + 1));
    [ids[i], ids[j]] = [ids[j], ids[i]];
  }
  const picked = ids.slice(0, N);

  const claims = JSON.parse(fs.readFileSync(CLAIMS, 'utf8'));
  const byClaimId = new Map(claims.map((c) => [c.id, c]));

  // The attachment's stored title lives in the record itself.
  const allRecords = loadPathways();
  const items = [];
  for (const [i, id] of picked.entries()) {
    const slug = id.split('#')[0];
    const rec = allRecords.find((x) => x.data.slug === slug);
    const claim = byClaimId.get(id) || null;
    const pmid = attached.get(id).top3?.[0]?.pmid ? String(attached.get(id).top3[0].pmid) : null;
    let storedTitle = null, entryIndex = claim?.entry ?? null;
    if (pmid) {
      // The merge-log's id is <slug>#<entry>, but entry numbers and even
      // records drift as the corpus is enriched; search the slug's record
      // first, then any record that currently holds the PMID (first hit wins).
      const others = rec ? allRecords.filter((x) => x !== rec && (x.data.evidence || []).some((e) => (e.citations || []).some((c) => String(c.pmid) === pmid))) : [];
      const sourceRecords = [...(rec ? [rec] : []), ...others];
      for (const src of sourceRecords) {
        const found = (() => {
          for (const [ei, e] of (src.data.evidence || []).entries()) {
            for (const c of e.citations || []) {
              if (String(c.pmid) === pmid) return { c, ei };
            }
          }
          return null;
        })();
        if (found) {
          storedTitle = found.c.title || null;
          if (entryIndex === null || src !== rec) entryIndex = found.ei;
          break;
        }
      }
      if (storedTitle === null) entryIndex = entryIndex === null ? null : entryIndex;
    }
    items.push({
      n: i + 1,
      id,
      slug,
      entry_index: entryIndex,
      tier: claim?.tier ?? attached.get(id).tier ?? null,
      claim: claim?.text ?? null,
      pmid,
      stored_title: storedTitle,
      abstract_cache: pmid ? path.relative(DIRS.root, abstractPath(pmid)) : null,
      abstract_cache_legacy_broken: pmid ? path.relative(DIRS.root, path.join(CACHE_DIR, `${pmid}.txt`)) : null,
    });
  }

  // Fetch abstracts for the distinct PMIDs in chunks of 10.
  const pmids = [...new Set(items.map((x) => x.pmid).filter(Boolean))];
  const urlCache = {};
  let requests = 0;
  for (let i = 0; i < pmids.length; i += 10) {
    const chunk = pmids.slice(i, i + 10);
    const uncached = chunk.filter((p) => fetchCached(p) === null);
    if (!uncached.length) continue;              // whole chunk already cached: no request at all
    requests++;
    const got = await fetchAbstracts(chunk, urlCache);
    for (const [pmid, rec] of got) {
      if (rec !== null && fetchCached(pmid) === null) storeCache(pmid, rec);
    }
  }

  // Alignment check. The sample's `stored_title` comes from the corpus, the
  // fetched title comes from PubMed; if the id-to-abstract association were off
  // by one again, these would disagree wholesale. This is the check that would
  // have caught the text-parsing bug immediately.
  let aligned = 0, mismatched = [];
  const norm = (t) => String(t || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  for (const it of items) {
    const rec = it.pmid ? fetchCached(it.pmid) : null;
    it.fetched_title = rec?.title || null;
    it.abstract = rec?.abstract || null;
    if (!rec || !it.stored_title) continue;
    const a = new Set(norm(it.stored_title).split(' ').filter((w) => w.length > 3));
    const b = new Set(norm(rec.title).split(' ').filter((w) => w.length > 3));
    let shared = 0;
    for (const w of a) if (b.has(w)) shared++;
    const sim = a.size ? shared / a.size : 0;
    if (sim >= 0.5) aligned++; else mismatched.push(`${it.n} ${it.pmid} stored="${it.stored_title}" fetched="${rec.title}"`);
  }
  console.log(`\n  title alignment: ${aligned} aligned, ${mismatched.length} mismatched (of ${items.filter((x) => x.stored_title).length} with a stored title)`);
  for (const m of mismatched) console.log(`   ! ${m}`);

  const sample = {
    generated_at: nowISO(),
    generated_by: 'tools/backfill-precision.mjs --sample',
    method: `seeded mulberry32 Fisher-Yates over ${ids.length} unique attached ids from runs/akagrid-backfill/merge-log.jsonl (outcome "attached"); abstracts from E-utilities efetch, cached under runs/akagrid-backfill/abstracts-cache/`,
    seed: SEED,
    n_requested: N,
    n_sampled: items.length,
    pool_size: ids.length,
    efetch_requests_this_run: requests,
    command: `node tools/backfill-precision.mjs --sample --n ${N} --seed ${SEED}`,
    items,
  };
  fs.writeFileSync(SAMPLE_OUT, JSON.stringify(sample, null, 1) + '\n', 'utf8');
  console.log(`\nbackfill-precision sample: ${items.length}/${ids.length} (seed ${SEED})`);
  console.log(`  efetch requests this run: ${requests} (cache: ${path.relative(DIRS.root, CACHE_DIR)})`);
  console.log(`  wrote ${path.relative(DIRS.root, SAMPLE_OUT)}`);
  for (const it of items) console.log(`  ${String(it.n).padStart(2)} ${it.id} PMID ${it.pmid}`);
}

// ---------------------------------------------------------------------------
// Wilson score interval (95%): code, not hand arithmetic.
// Exported since 2026-09-23 so apply-adjudication.mjs reuses the identical
// implementation instead of a divergent copy.
// ---------------------------------------------------------------------------
export function wilson(k, n, z = 1.959963984540054) {
  if (!n) return null;
  const p = k / n;
  const denom = 1 + (z * z) / n;
  const centre = (p + (z * z) / (2 * n)) / denom;
  const half = (z * Math.sqrt((p * (1 - p)) / n + (z * z) / (4 * n * n))) / denom;
  return { k, n, p: Number(p.toFixed(4)), lo: Number((centre - half).toFixed(4)), hi: Number((centre + half).toFixed(4)) };
}

async function doReport() {
  const verdictsPath = String(argFlag('verdicts', 'runs/backfill-precision-verdicts.json'));
  const sample = JSON.parse(fs.readFileSync(SAMPLE_OUT, 'utf8'));
  const verdicts = JSON.parse(fs.readFileSync(path.resolve(verdictsPath), 'utf8'));
  const byId = new Map((verdicts.verdicts || []).map((v) => [v.id, v]));
  const items = sample.items.map((it) => ({ ...it, ...(byId.get(it.id) || { verdict: 'MISSING_VERDICT', reason: '' }) }));

  const counts = {};
  for (const it of items) counts[it.verdict] = (counts[it.verdict] || 0) + 1;
  const n = items.length;
  const strict = wilson(counts.supports || 0, n);
  const lenient = wilden(counts, n);
  function wilden(c, n) { return wilson((c.supports || 0) + (c.tests || 0), n); }

  const L = [];
  L.push(`# Backfill precision — akagrid dense-retrieval candidates — ${path.basename(MD_OUT).replace(/^BACKFILL-PRECISION-|\.md$/g, '')} (review fix #4)`);
  L.push('');
  L.push(`\`${sample.method}\``);
  L.push('');
  L.push(`- **Sample:** ${sample.n_sampled} of ${sample.pool_size} attached candidates, seed **${sample.seed}**, command: \`${sample.command}\`.`);
  L.push(`- **Adjudication:** each abstract read against the exact claim the attachment was attached to; verdicts supports / tests / contradicts / on_topic / unrelated with a one-line reason.`);
  L.push(`- **Precision (strict — "supports"):** ${(strict.p * 100).toFixed(1)}% (${strict.k}/${strict.n}), Wilson 95% CI **[${(strict.lo * 100).toFixed(1)}%, ${(strict.hi * 100).toFixed(1)}%]**.`);
  L.push(`- **Precision (lenient — "supports" + "tests"):** ${(lenient.p * 100).toFixed(1)}% (${lenient.k}/${lenient.n}), Wilson 95% CI **[${(lenient.lo * 100).toFixed(1)}%, ${(lenient.hi * 100).toFixed(1)}%]**.`);
  L.push(`- **Verdict tally:** ${Object.entries(counts).map(([k, v]) => `${k} ${v}`).join(', ')}.`);
  L.push('');
  L.push('> **Who adjudicated this, and what that limits.** Every verdict below was made by');
  L.push(`> **${verdicts.adjudicator || 'an unnamed language model'}**.`);
  L.push('>');
  L.push(`> ${verdicts.adjudicator_caveat || ''}`);
  L.push('>');
  L.push('> This is the same-model caveat the corpus documentation already carries, and it is the');
  L.push('> binding limitation on every number above: a language model judged whether a language');
  L.push('> model\'s retrieval was right. The estimate is measured and reproducible, but it is');
  L.push('> **not the human layer the 2026-09-21 review asked for**. Treat this as a');
  L.push('> **promotion sheet for a human** — a starting shortlist with reasons — not as a');
  L.push('> promotion. **Nothing was promoted.** Backfilled attachments remain unscored until a');
  L.push('> human promotes them; `tools/verify.mjs` treats `backfilled` as terminal precisely so');
  L.push('> that promotion can never happen as a side effect.');
  L.push('');
  L.push('## Per-item adjudication');
  L.push('');
  L.push('| # | record | PMID | claimed tier | verdict | reason |');
  L.push('|---|---|---|---|---|---|');
  items.forEach((it) => {
    L.push(`| ${it.n} | \`${it.id}\` | ${it.pmid} | ${it.tier} | **${it.verdict}** | ${String(it.reason || '').replace(/\|/g, '/')} |`);
  });
  L.push('');
  L.push('## The claims and abstracts');
  L.push('');
  items.forEach((it) => {
    L.push(`### ${it.n}. \`${it.id}\` — PMID ${it.pmid} — ${it.tier} — ${it.verdict}`);
    L.push('');
    L.push(`**Claim attached to:** ${it.claim || '_(claim text unavailable)_'}`);
    L.push('');
    L.push(`**Attachment's stored title:** ${it.stored_title || '_(none)_'}`);
    L.push('');
    L.push(`**Reason:** ${it.reason || ''}`);
    L.push('');
    L.push(`**Abstract:** see \`${it.abstract_cache}\` (gitignored cache; not reproduced here to keep tracked files lean).`);
    L.push('');
  });
  L.push('## Method notes');
  L.push('');
  L.push('- Sampling is deterministic: mulberry32 seeded Fisher-Yates over the sorted unique attachment ids; the seed and command are recorded above, so the sample is exactly reproducible.');
  L.push('- Abstracts come from PubMed E-utilities `efetch` (free, unauthenticated), rate-limited to one request per second, `tool=akathisia-research-program`, no email address; every response cached under `runs/akagrid-backfill/abstracts-cache/` (gitignored) so re-runs cost nothing.');
  L.push('- "supports" = the abstract directly evidences the attached claim; "tests" = the study would test it but the abstract alone does not confirm the asserted result; "contradicts" = the abstract states the opposite; "on_topic" = same mechanism/topic but the specific claim is neither supported nor tested; "unrelated" = different subject.');
  L.push('- The strict rate is the headline: a candidate that merely shares a topic with the claim was the failure mode the retrieval controls (0/16 recall; 3/10 for the OE pass) were built to catch.');
  L.push('- Adjudication is one model reading; a second model or a human may reasonably disagree on individual items. The verdicts file (`' + verdictsPath + '`) is kept so disagreements can be item-level.');
  L.push('');
  fs.writeFileSync(MD_OUT, L.join('\n') + '\n', 'utf8');
  console.log(`\nbackfill-precision report: strict ${(strict.p * 100).toFixed(1)}% (${strict.k}/${strict.n}) CI [${(strict.lo * 100).toFixed(1)}, ${(strict.hi * 100).toFixed(1)}]; lenient ${(lenient.p * 100).toFixed(1)}% (${lenient.k}/${lenient.n}) CI [${(lenient.lo * 100).toFixed(1)}, ${(lenient.hi * 100).toFixed(1)}]`);
  console.log(`  verdicts: ${JSON.stringify(counts)}`);
  console.log(`  wrote ${path.relative(DIRS.root, MD_OUT)}`);
}

// Run only when invoked directly: apply-adjudication.mjs (and, through it, the
// doctor) imports wilson() from here and must not regenerate the sample.
if (import.meta.url === `file://${process.argv[1]}` || process.argv[1]?.endsWith('backfill-precision.mjs')) {
  const REPORT = !!argFlag('report', false);
  if (REPORT) await doReport(); else await doSample();
}
