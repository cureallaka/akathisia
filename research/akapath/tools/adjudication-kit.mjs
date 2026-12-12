#!/usr/bin/env node
// T3 (2026-09-23): build the one-afternoon human adjudication kit.
//
//   node tools/adjudication-kit.mjs
//
// Writes runs/adjudication-kit-2026-09-23/kit.html (TRACKED: it contains only
// public PubMed abstracts and model-generated claims) - 47 items:
//   - 40 backfill candidates from runs/backfill-precision-sample.json
//     (id = <slug>#<entry_index>, the exact format akagrid's threshold-curve
//     tool reads - do not change)
//   - 7 design-class items, one per paper, covering the 8 unresolved rows of
//     runs/pubtype-audit-2026-09-21.json (abstracts fetched via E-utilities if
//     not already cached; cached under runs/pubtype-cache/kit-abstracts/,
//     gitignored)
// Anti-anchoring: the 2026-09-21 model verdicts are hidden behind a per-item
// button that stays disabled until the human has chosen. No decision is made
// by this tool or by any agent; "Download decisions" emits
// decisions-<initials>-<date>.json in the schema tools/apply-adjudication.mjs
// consumes.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, ENUMS, nowISO, sleep } from './lib/core.mjs';
import { designClassFor } from './pubtype-audit.mjs';

const OUT_DIR = path.join(DIRS.runs, 'adjudication-kit-2026-09-23');
const OUT = path.join(OUT_DIR, 'kit.html');
const SAMPLE = path.join(DIRS.runs, 'backfill-precision-sample.json');
const VERDICTS = path.join(DIRS.runs, 'backfill-precision-verdicts.json');
const PUBTYPE = path.join(DIRS.runs, 'pubtype-audit-2026-09-21.json');
const KIT_ABS = path.join(DIRS.runs, 'pubtype-cache', 'kit-abstracts');

const CHOICES = ['SUPPORTS', 'ON_TOPIC_NOT_SUPPORTING', 'OFF_TOPIC', 'UNSURE'];
// pubtype items take a design class (apply-adjudication.mjs rejects anything
// else for them); 'unresolved' is their "can't tell". Labels follow
// pubtype-audit.mjs's TYPE_CEILING.
const DESIGN_LABELS = {
  rct_human_akathisia: 'randomised trial in akathisia patients',
  rct_human_adjacent: 'randomised trial in another condition, or a meta-analysis / systematic review / guideline',
  open_label_human_akathisia: 'non-randomised or open-label trial in people',
  case_series_human: 'case series (several patients, no comparison group)',
  case_report_human: 'single-patient case report',
  animal_akathisia_model: 'animal model of akathisia',
  animal_adjacent: 'other animal study',
  in_vitro: 'lab study on cells or tissue',
  mechanistic_inference: 'no new data (narrative review, commentary, theory, protocol)',
  unresolved: "can't tell",
};
const RUBRIC_MAP = 'Model-verdict mapping (backfill-precision-verdicts.json rubric): supports -> SUPPORTS; tests / on_topic -> ON_TOPIC_NOT_SUPPORTING; contradicts / unrelated -> OFF_TOPIC (a contradicting abstract is never supporting - if the paper actively undermines the claim, choose OFF_TOPIC and say so in the note; the apply tool will mark the citation rejected). UNSURE is always yours to use.';

const EUTILS = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils';
const TOOL_PARAM = 'akathisia-research-program';
const MIN_INTERVAL_MS = 2500;
let lastCall = 0;
async function throttled(url) {
  const wait = lastCall + MIN_INTERVAL_MS - Date.now();
  if (wait > 0) await sleep(wait);
  lastCall = Date.now();
  let backoff = 3000;
  for (let a = 0; a < 4; a++) {
    const res = await fetch(url, { headers: { 'User-Agent': 'akapath/0.1 (research tooling)' } });
    if (res.ok) return res.text();
    if (res.status === 429 || res.status >= 500) { await sleep(backoff); backoff *= 2; continue; }
    throw new Error(`HTTP ${res.status}`);
  }
  throw new Error('exhausted retries');
}
const stripTags = (s) => String(s || '')
  .replace(/<[^>]+>/g, ' ')
  .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'")
  .replace(/\s+/g, ' ').trim();

async function fetchAbstract(pmid) {
  fs.mkdirSync(KIT_ABS, { recursive: true });
  const f = path.join(KIT_ABS, `${pmid}.json`);
  if (fs.existsSync(f)) { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { /* refetch */ } }
  const xml = await throttled(`${EUTILS}/efetch.fcgi?db=pubmed&retmode=xml&tool=${TOOL_PARAM}&id=${pmid}`);
  const body = (xml.match(/<PubmedArticle>([\s\S]*?)<\/PubmedArticle>/) || [])[1] || '';
  const title = stripTags((body.match(/<ArticleTitle[^>]*>([\s\S]*?)<\/ArticleTitle>/) || [])[1]);
  const year = Number((body.match(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || [])[1]) || null;
  const parts = [...body.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map((x) => stripTags(x[1]));
  const labels = [...body.matchAll(/<AbstractText[^>]*Label="([^"]*)"[^>]*>/g)].map((x) => x[1]);
  const abstract = parts.map((p, i) => (labels[i] ? `${labels[i]}: ${p}` : p)).join(' ').trim();
  const types = [...body.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map((t) => stripTags(t[1]));
  const rec = { pmid: String(pmid), title, year, abstract, publication_types: types };
  fs.writeFileSync(f, JSON.stringify(rec, null, 1) + '\n');
  return rec;
}

const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function itemHTML(it, idx, modelVerdict, modelReason) {
  const pubtype = it.kind === 'pubtype';
  const options = pubtype
    ? ENUMS.design_classes.map((c) => [c, `${c} - ${DESIGN_LABELS[c] || ''}`])
    : CHOICES.map((c) => [c, c]);
  const choices = options.map(([v, l]) => `<label class="choice"><input type="radio" name="c${idx}" value="${v}" data-id="${esc(it.id)}"> ${esc(l)}</label>`).join('');
  const model = modelVerdict
    ? `<div class="modelverdict" id="mv${idx}" hidden><b>Model verdict (2026-09-21, same-family model - shown only after your choice):</b> ${esc(modelVerdict)}${modelReason ? ` - ${esc(modelReason)}` : ''}</div>`
    : '';
  const reveal = modelVerdict ? `<button type="button" class="reveal" data-idx="${idx}" disabled>show the model's verdict</button>` : '';
  return `
<div class="item" id="item-${idx}" data-item-id="${esc(it.id)}" data-kind="${it.kind}">
  <div class="head"><b>#${idx + 1}</b> · <code>${esc(it.id)}</code> · <span class="kind">${it.kind}</span>${it.slug ? ` · <code>${esc(it.slug)}</code>` : ''}${it.tier ? ` · claimed tier <code>${esc(it.tier)}</code>` : ''}</div>
  ${it.one_line ? `<div class="oneline">${esc(it.one_line)}</div>` : ''}
  <div class="claim"><b>${pubtype ? 'Why this paper is here:' : 'Claim the citation was attached to:'}</b> ${esc(it.claim)}</div>
  <div class="paper"><b>PMID <a href="https://pubmed.ncbi.nlm.nih.gov/${esc(it.pmid)}/">${esc(it.pmid)}</a> (${esc(it.year ?? '?')}):</b> ${esc(it.title)}${it.pubtypes ? ` <span class="pubtypes">[${esc(it.pubtypes.join('; '))}]</span>` : ''}</div>
  <details class="abstract"><summary>Abstract</summary><div class="abstract">${esc(it.abstract || '(no abstract available)')}</div></details>
  <div class="ask">${pubtype ? 'What kind of study is this paper?' : 'Does this paper support the claim?'}</div>
  <div class="controls">
    <div class="${pubtype ? 'choices-design' : 'choices'}">${choices}</div>
    <input type="text" class="note" placeholder="optional note" data-note="${esc(it.id)}">
    ${reveal}
    ${model}
  </div>
</div>`;
}

async function main() {
  const sample = JSON.parse(fs.readFileSync(SAMPLE, 'utf8'));
  const verdicts = JSON.parse(fs.readFileSync(VERDICTS, 'utf8'));
  const pubtype = JSON.parse(fs.readFileSync(PUBTYPE, 'utf8'));
  const vById = new Map((verdicts.verdicts || []).map((v) => [v.id, v]));

  const records = JSON.parse(fs.readFileSync(path.join(DIRS.root, 'census.json'), 'utf8'));
  const oneLineBySlug = new Map((sample.items || []).map((x) => [x.slug, null])); // filled below from records
  // one_line comes from the record files (sample does not carry it)
  const { loadPathways } = await import('./lib/core.mjs');
  const recs = new Map(loadPathways().map((x) => [x.data.slug, x.data]));

  const items = [];
  for (const s of sample.items) {
    const rec = recs.get(s.slug);
    items.push({
      kind: 'backfill', id: s.id, slug: s.slug, tier: s.tier, claim: s.claim,
      pmid: s.pmid, title: s.fetched_title || s.stored_title, year: null, pubtypes: null,
      abstract: s.abstract, one_line: rec?.one_line || '',
    });
  }
  const unresolvedRows = pubtype.rows.filter((r) => r.design_class === 'unresolved');
  // One item per paper: design_class describes the paper, and
  // apply-adjudication.mjs writes the choice to every flagged citation of it.
  const rowsByPmid = new Map();
  for (const r of unresolvedRows) {
    const k = String(r.pmid);
    if (!rowsByPmid.has(k)) rowsByPmid.set(k, []);
    rowsByPmid.get(k).push(r);
  }
  for (const [pmid, rows] of rowsByPmid) {
    const r = rows[0];
    const a = await fetchAbstract(pmid);
    const dc = designClassFor(a.publication_types || []);
    const where = rows.map((x) => `${x.slug} evidence[${x.evidence_index}] (claims tier ${x.claimed_tier})`).join('; ');
    items.push({
      kind: 'pubtype', id: `pubtype-${pmid}`, pmid, tier: r.claimed_tier,
      claim: `cited by ${where}; publication types on file now give design_class ${dc.design_class || 'none'}. Choose the design class the paper's publication types support (one of design_classes).`,
      title: a.title, year: a.year, pubtypes: a.publication_types, abstract: a.abstract,
      slug: r.slug, one_line: recs.get(r.slug)?.one_line || '',
    });
  }
  const nBackfill = items.filter((x) => x.kind === 'backfill').length;
  const nPub = items.length - nBackfill;

  const blocks = items.map((it, i) => {
    const v = it.kind === 'backfill' ? vById.get(it.id) : null;
    return itemHTML(it, i, v?.verdict || null, v?.reason || null);
  }).join('\n');

  const html = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>akapath adjudication kit - ${items.length} items</title>
<style>
:root{color-scheme:dark}
body{font-family:Segoe UI,system-ui,sans-serif;max-width:980px;margin:2rem auto;padding:0 1rem;background:#121417;color:#e4e6ea;line-height:1.5}
a{color:#8ab4f8}a:visited{color:#c58af9}code{color:#cfd3da}
h1{font-size:1.4rem}.sub{color:#9aa3ad;font-size:.9rem}
.item{border:1px solid #2c3139;border-radius:8px;padding:1rem;margin:1rem 0;background:#1a1d22}
.item:has(input[type=radio]:checked){border-color:#2e7d57}
.head{font-size:.9rem;color:#aab2bd}.kind{background:#2a2f37;border-radius:3px;padding:0 4px}
.oneline{font-style:italic;color:#9aa3ad;margin:.3rem 0}
.claim,.paper{margin:.4rem 0}.pubtypes{color:#9aa3ad}
details.abstract{margin:.4rem 0}details.abstract>summary{cursor:pointer;color:#8ab4f8}
div.abstract{white-space:pre-wrap;font-size:.85rem;background:#121417;padding:.5rem;border:1px solid #2c3139;border-radius:4px;margin-top:.3rem}
.ask{font-weight:600;color:#f3f4f6;margin:.7rem 0 .3rem}
.choice{margin-right:.8rem}.choices-design{display:grid;gap:.15rem}
input[type=text]{background:#0f1114;color:#e4e6ea;border:1px solid #3a404a;border-radius:4px;padding:.25rem .45rem}
.note{width:280px;margin-top:.5rem}
button{cursor:pointer;background:#2a2f37;color:#e4e6ea;border:1px solid #3a404a;border-radius:4px;padding:.3rem .7rem}button:disabled{opacity:.45;cursor:default}
#dl{background:#1f6feb;border-color:#1f6feb;color:#fff;font-weight:600}
.reveal{margin-left:1rem}.modelverdict{background:#2b2512;border:1px solid #6b5a1e;color:#f1e3b3;padding:.5rem;margin-top:.5rem;font-size:.85rem;border-radius:4px}
#bar{position:sticky;top:0;background:#121417;border-bottom:1px solid #2c3139;padding:.6rem 0;z-index:1}
#bar2{margin:1.5rem 0}#progress{color:#9aa3ad;margin-left:.5rem}
</style></head><body>
<div id="bar"><b>akapath adjudication kit</b> - ${items.length} items (${nBackfill} backfill + ${nPub} design-class, one per paper). Decide every item; "show the model's verdict" unlocks only after your choice. Then Download decisions at the bottom. <span id="progress"></span></div>
<p class="sub">Generated ${nowISO()} by tools/adjudication-kit-2026-09-23 (tools/adjudication-kit.mjs). ${esc(RUBRIC_MAP)}</p>
<p class="sub">The only external links are PubMed abstract pages. Nothing here is a treatment recommendation; this is research adjudication of citation-to-claim fit. This page does not save as you go: keep the tab open until you have downloaded your decisions.</p>
${blocks}
<div id="bar2">Your initials: <input type="text" id="initials" placeholder="initials"> <button id="dl">Download decisions</button></div>
<script>
const items = document.querySelectorAll('.item');
function progress(){const done=[...items].filter(it=>it.querySelector('input[type=radio]:checked')).length;document.getElementById('progress').textContent=done+'/'+items.length+' chosen';}
function chosen(btn){const i=+btn.dataset.idx;const sel=document.querySelector('input[name="c'+i+'"]:checked');btn.disabled=!sel;const mv=document.getElementById('mv'+i);if(sel&&mv)mv.hidden=false;}
document.querySelectorAll('.reveal').forEach(b=>{b.disabled=true;b.addEventListener('click',()=>chosen(b));});
document.querySelectorAll('input[type=radio]').forEach(r=>r.addEventListener('change',()=>{const b=document.querySelector('.reveal[data-idx="'+r.name.slice(1)+'"]');if(b)b.disabled=false;progress();}));
progress();
document.getElementById('dl').addEventListener('click',()=>{
  const initials=(document.getElementById('initials').value||'??').trim();
  const out={annotator:'human:'+initials,date:new Date().toISOString().slice(0,10),items:[]};
  items.forEach(it=>{
    const id=it.dataset.itemId;const sel=it.querySelector('input[type=radio]:checked');
    if(!sel)return;
    out.items.push({id,kind:it.dataset.kind,choice:sel.value,note:it.querySelector('.note').value||''});
  });
  const a=document.createElement('a');
  a.href=URL.createObjectURL(new Blob([JSON.stringify(out,null,2)],{type:'application/json'}));
  a.download='decisions-'+initials+'-'+new Date().toISOString().slice(0,10)+'.json';a.click();
});
</script>
</body></html>`;

  fs.mkdirSync(OUT_DIR, { recursive: true });
  fs.writeFileSync(OUT, html, 'utf8');
  console.log(`wrote ${path.relative(DIRS.root, OUT)}: ${items.length} item blocks (${nBackfill} backfill + ${nPub} pubtype, from ${unresolvedRows.length} flagged citations)`);
}

main().catch((e) => { console.error(`fatal: ${e.message}`); process.exit(1); });
