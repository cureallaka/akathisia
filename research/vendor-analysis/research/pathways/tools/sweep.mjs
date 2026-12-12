// PubMed sweep for the pass-2 literature turn: find papers on a compound that its graph does not cite.
// OpenEvidence's own retrieval misses much of the small and non-English literature (e.g. Khavinson peptides
// in Bull Exp Biol Med / Adv Gerontol), and some papers name a compound only by sequence or code. So search
// PubMed by every name, alias and sequence, drop what is already cited, and rank what is left.
import fs from "node:fs";
import path from "node:path";
import { citeOf } from "./parse.mjs";
import { ROOT } from "./pathways-root.mjs";

const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/";
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function get(url, json) {
  for (let i = 0; i < 4; i++) {
    try {
      const r = await fetch(url);
      if (r.status === 429) { await sleep(1500 * (i + 1)); continue; }
      if (!r.ok) return null;
      return json ? await r.json() : await r.text();
    } catch { await sleep(1000 * (i + 1)); }
  }
  return null;
}

// For compounds with a large literature, a relevance-sorted search is dominated by the main indication
// (tropisetron: 1,500 papers, mostly antiemetic trials). Search three topic slices instead.
const tiab = ts => ts.map(t => `${t}[tiab]`).join(" OR ");
// Neuropsychiatric topics are queried one by one (8 results each): in a single OR'd query, common topics
// (cognition, anxiety) fill the top results and push out rare ones; tropisetron's fluvoxamine-OCD trial was lost that way.
const FOCUS = {
  ...Object.fromEntries([["anhedoni*", "hedonic"], ["reward*", "motivation*"], ["obsess*", "compuls*", "OCD"], ["akathisi*", "restlessness"],
    ["dyskines*", "extrapyramidal", "dystoni*", "parkinsonism"], ["depress*"], ["anxi*"], ["psychos*", "schizophren*", "hallucinat*"],
    ["cognit*", "memory"], ["withdrawal", "dependence", "addict*", "craving"], ["sleep", "insomni*"]].map((ts, i) => [`neuro${i}`, { q: tiab(ts), n: 8 }])),
  molecular: { q: tiab(["express*", "transcript*", "epigen*", "methylat*", "off-target", "affinity", "dopamin*", "serotonin*", "glutamat*", "GABA*", "noradren*", "cholinerg*", "opioid*", "cannabinoid*"]), n: 40 },
  adverse: { q: tiab(["adverse", "toxic*", "overdose", "case report", "QT", "hepatotox*", "safety"]), n: 40 },
};
const BIG = 150; // above this many hits, run the topic slices instead of taking everything

// Topics a first pass tends to leave out. A paper on one the graph does not mention yet ranks higher,
// so routine papers on the compound's main indication sink below novel neuropsychiatric/molecular/adverse ones.
export const TOPICS = {
  anhedonia: /anhedoni|hedonic/i, reward: /\breward|motivation/i, compulsion: /obsess|compuls|\bOCD\b/i, akathisia: /akathisi/i,
  motor: /dyskines|extrapyramidal|parkinsonism|dystoni|tremor/i, depression: /depress/i, anxiety: /anxi/i,
  psychosis: /psychos|psychotic|schizophren|hallucinat/i, cognition: /cogniti|memory|learning/i, sleep: /\bsleep|insomni|somnolen/i,
  dependence: /withdrawal|dependence|addict|craving|abuse/i, pain: /\bpain|analges|nocicept/i, seizure: /seizure|epilep|convuls/i,
  serotonin: /serotonin|5-HT/i, dopamine: /dopamin/i, noradrenaline: /noradrena|norepineph/i, glutamate: /glutamat|NMDA|AMPA/i,
  gaba: /GABA/i, acetylcholine: /cholinerg|acetylcholin|nicotinic|muscarinic/i, opioid: /opioid/i, cannabinoid: /cannabinoid/i,
  neurotrophin: /BDNF|neurotroph|NGF/i, inflammation: /inflamm|cytokin|interleukin|TNF/i, oxidative: /oxidat|antioxid/i,
  mitochondria: /mitochondri/i, epigenetic: /epigen|methylat|histone|acetylat/i, expression: /\bexpression|transcript|mRNA/i,
  apoptosis: /apopto|caspase/i, hormone: /cortisol|corticoster|prolactin|testosteron|estrogen|melatonin|growth hormone|thyroid|insulin/i,
  cardiac: /\bQT\b|arrhythm|cardiotox|torsade/i, liver: /hepatotox|liver injury|transaminase/i, kidney: /nephrotox|renal failure|kidney injury/i,
};
export function graphText(g, patches = []) {
  const parts = [g?.summary, ...[...(g?.nodes || []), ...(g?.overflow?.nodes || [])].flatMap(n => [n.label, n.notes]),
    ...[...(g?.edges || []), ...(g?.overflow?.edges || [])].map(e => e.notes)];
  for (const p of patches) parts.push(...(p?.add_nodes || []).flatMap(n => [n.label, n.notes]), ...(p?.add_edges || []).map(e => e.notes));
  return parts.filter(Boolean).join(" ");
}
const novelTopics = (text, known) => Object.entries(TOPICS).filter(([, re]) => re.test(text) && !re.test(known)).map(([k]) => k);

const SALT = /\b(hcl|hydrochloride|dihydrochloride|\dhcl|fumarate|hemifumarate|bromide|acetate|citrate|tartrate|mesylate|maleate|sulfate|sodium|potassium|free base|lysine|tfa)\b/gi;
const GENERIC = /^(vendor|claim|unverified|investigational|research|peptide|peptides|blend|stack|analog|analogue|mechanism|class|inhibitor|agonist|antagonist|modulator|activator|compound|drug|oral|injectable|nasal|spray|capsule|tablet|solution)$/i;
const SEQ = /^[A-Z][a-z]{2}(-[A-Z][a-z]{2})+$/; // peptide sequence written as Glu-Asp-Arg

// search terms: the item's name parts, the graph's compound name and aliases, and (for mechanism classes and
// blends) the layer-0 member compounds
export function sweepTerms(item, g) {
  const raw = [item.name, g?.compound?.name, ...(g?.compound?.aliases || [])];
  const multi = item.kind === "mechanism-class" || /blend|stack|\+/i.test(item.name) || (g?.nodes || []).some(n => n.kind === "blend");
  if (multi) raw.push(...(g?.nodes || []).filter(n => n.layer === 0 && ["compound", "active_species"].includes(n.kind)).map(n => n.label));
  const out = new Map();
  raw.forEach((r, idx) => {
    if (!r) return;
    for (let p of splitNames(String(r))) {
      p = p.replace(SALT, " ").replace(/[®™"]/g, "").replace(/\s+/g, " ").trim().replace(/^[-–:\s]+|[-–:\s]+$/g, "");
      p = p.replace(/^(presumed|probable|precedent|possibly|likely|vendor claim|commonly cited)\s*:?\s*/i, "");
      if (p.length < 4 || p.length > 60 || GENERIC.test(p) || !/[a-z]{3}|\d/i.test(p) || junkTerm(p, idx === 0)) continue;
      const k = p.toLowerCase();
      if (!out.has(k)) out.set(k, p);
    }
  });
  // hand corrections from sweep-terms.json: "add" terms go first, "drop" removes derived ones (case-insensitive)
  const o = TERM_OVERRIDES[item.id];
  if (o) {
    for (const t of o.drop || []) out.delete(t.toLowerCase());
    return [...new Set([...(o.add || []), ...out.values()].map(t => t.toLowerCase()))].map(k => (o.add || []).find(t => t.toLowerCase() === k) || out.get(k)).slice(0, 8);
  }
  return [...out.values()].slice(0, 8);
}
// Some names search badly: a chemical name in parentheses is dropped as a note ("CBT101 (dodecyl creatine ester)"),
// Snow reorders words ("creatine dodecyl ester"), or an acronym is common English or a place name ("SANA").
// pathways/sweep-terms.json fixes those per item id: {"<id>": {"add": [terms], "drop": [terms], "why": "..."}};
// a PATHWAYS_ROOT item set keeps its own next to its items.json (tools/pathways-root.mjs).
const TERM_OVERRIDES = (() => {
  try { return JSON.parse(fs.readFileSync(path.join(ROOT, "sweep-terms.json"), "utf8")); } catch { return {}; }
})();

// Split an alias list into names without cutting chemical names apart: IUPAC names carry commas and
// parentheses ("4,16-androstadien-3-one", "N-(4-chlorophenoxy)..."), so split only on list separators
// (", " "; " " / " " + " " or ") and on a trailing " (CODE)" after a name.
function splitNames(s) {
  // split only outside parentheses ("BIA 10-2474 (FAAH inhibitor / toxic comparator)" stays whole)
  const parts = []; let depth = 0, cur = "";
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === "(" || ch === "[") depth++; else if (ch === ")" || ch === "]") depth = Math.max(0, depth - 1);
    const sep = depth === 0 && /^(;\s|,\s|\s\/\s|\s\+\s|\s–\s|\s+or\s+)/.exec(s.slice(i));
    if (sep) { parts.push(cur); cur = ""; i += sep[0].length - 1; } else cur += ch;
  }
  parts.push(cur);
  const out = [];
  for (const p of parts) {
    const m = /^(.+?)\s+\(([^()]+)\)$/.exec(p.trim());
    // "Name (CODE)" -> both; "Name (descriptive note)" -> the name only
    if (m) out.push(m[1], ...(/\d/.test(m[2]) || /^[A-Z][A-Z0-9-]+$/.test(m[2]) ? [m[2]] : []));
    else out.push(p);
  }
  return out;
}

// Terms that matched unrelated literature in the first sweep (2026-10-03: 618 of 2,570 listed papers were
// off-topic): chemical-name fragments, generic words, author-year notes, and short all-caps aliases such as
// "ANDR" (andrographolide; the botanist "Andr."). The item's own name is kept even when short.
const FRAGMENT = /^(methyl|ethyl|propyl|butyl|benzyl|phenyl|amino|acid|ester|salt|long|cyclo|peripheral|intermediate|derivative|analogue|analog|monohydrate|oxalate|unconfirmed|(trans|cis) isomer|isomer|racemate)$/i;
function junkTerm(p, isItemName) {
  if (FRAGMENT.test(p)) return true;
  if (isItemName) return false; // the catalog name itself is always searched (e.g. "3,3-Diphenylcyclobutanamine")
  if (/^compound\s+\d+$/i.test(p) || /\b(19|20)\d\d\b/.test(p) || /^\d+([-–]\d+)?$/.test(p) || /^[±+-]/.test(p)) return true;
  if (/^\d/.test(p) && /[a-z]{3}/i.test(p)) return true;                 // locant-led IUPAC fragment: "4-dimethoxyphenyl"
  if (/(yl|oxy|ylamino|yl\))$|^\w+yl\b/i.test(p) && !/\d{2,}/.test(p)) return true; // substituent names
  if (/[[\]{}]/.test(p) || (p.match(/\d+,\d+/g) || []).length > 0 && p.length > 25) return true; // full IUPAC names
  if (/^[A-Z]{2,4}$/.test(p)) return true;                                 // short all-caps alias: "ANDR", "DAC"
  return false;
}

// whole-phrase mentions; a sequence term must not be part of a longer sequence (Glu-Asp-Arg-Tyr motif)
export function mentions(text, term) {
  const s = String(text || "").toLowerCase(), t = term.toLowerCase(), seq = SEQ.test(term);
  let n = 0;
  for (let i = s.indexOf(t); i >= 0; i = s.indexOf(t, i + 1)) {
    const b = s[i - 1], a = s[i + t.length], a2 = s[i + t.length + 1] || "";
    const okB = !b || !/[a-z0-9]/.test(b) && !(seq && /[-/]/.test(b));
    const okA = !a || !/[a-z0-9]/.test(a) && !(seq && a === "-" && /[a-z]/.test(a2));
    if (okB && okA) n++;
  }
  return n;
}

const norm = t => String(t || "").toLowerCase().replace(/<[^>]+>/g, "").replace(/[^a-z0-9]+/g, " ").trim();

// every citation the item already has: first-pass graph, its verified/repaired audit, and the audit patch
export function citedSet(g, audit, patches = []) {
  const pmids = new Set(), dois = new Set(), titles = new Set();
  const add = c => {
    const { id, title } = citeOf(c);
    if (id?.startsWith("PMID:")) pmids.add(id.slice(5));
    if (id?.startsWith("DOI:")) dois.add(id.slice(4).toLowerCase());
    if (title) titles.add(norm(title));
  };
  for (const e of [...(g?.edges || []), ...(g?.overflow?.edges || [])]) (e.evidence?.citations || []).forEach(add);
  for (const checks of Object.values(audit || {})) for (const c of checks) {
    if (c.id) add({ id: c.id }); if (c.title) titles.add(norm(c.title));
  }
  for (const p of patches) {
    for (const e of p?.add_edges || []) (e.evidence?.citations || []).forEach(add);
    for (const r of [...(p?.revise || []), ...(p?.retract || [])]) {
      (r.citations || []).forEach(add);
      if (Array.isArray(r.to)) r.to.forEach(x => x && typeof x === "object" && ("title" in x || "id" in x) && add(x));
    }
  }
  return { pmids, dois, titles };
}

function parseArticles(xml) {
  const out = [];
  for (const a of String(xml || "").split("<PubmedArticle>").slice(1)) {
    const g = re => ((re.exec(a) || [])[1] || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
    const abs = [...a.matchAll(/<AbstractText[^>]*>([\s\S]*?)<\/AbstractText>/g)].map(m => m[1].replace(/<[^>]+>/g, "")).join(" ").replace(/\s+/g, " ").trim();
    out.push({
      pmid: g(/<PMID[^>]*>(\d+)<\/PMID>/),
      title: g(/<ArticleTitle>([\s\S]*?)<\/ArticleTitle>/).replace(/^\[(.*)\]\.?$/, "$1"),
      abstract: abs,
      year: g(/<PubDate>[\s\S]*?<Year>(\d{4})<\/Year>/) || g(/<MedlineDate>(\d{4})/),
      journal: g(/<ISOAbbreviation>([\s\S]*?)<\/ISOAbbreviation>/) || g(/<Title>([\s\S]*?)<\/Title>/),
      doi: (g(/<ArticleId IdType="doi">([\s\S]*?)<\/ArticleId>/) || "").toLowerCase(),
      types: [...a.matchAll(/<PublicationType[^>]*>([\s\S]*?)<\/PublicationType>/g)].map(m => m[1]),
    });
  }
  return out;
}

const RESULT = /increas|decreas|reduc|inhibit|activat|improv|induc|block|bind|express|stimulat|suppress|protect|prevent|enhanc|attenuat|restor/i;
// the abstract sentences that name the compound, result-bearing ones first, back in reading order
export function excerpt(abs, terms, max = 300) {
  const sents = (abs.match(/[^.!?]+[.!?]+(?=\s|$)/g) || [abs]).map(s => s.trim());
  const hits = sents.map((s, i) => ({ s, i, named: terms.some(t => mentions(s, t)), res: RESULT.test(s) }));
  let pick = hits.filter(h => h.named);
  if (!pick.length) pick = hits.slice(0, 2);
  pick.sort((a, b) => (b.res - a.res) || a.i - b.i);
  const chosen = []; let len = 0;
  for (const h of pick) { if (len + h.s.length > max && chosen.length) break; chosen.push(h); len += h.s.length + 1; }
  chosen.sort((a, b) => a.i - b.i);
  let out = chosen.map(h => h.s).join(" ");
  if (out.length > max) out = out.slice(0, max).replace(/\s\S*$/, "") + "…";
  return out;
}

export async function sweep({ item, g, cited, known = "" }) {
  const terms = sweepTerms(item, g);
  const res = { terms, total: 0, focused: false, searched: 0, uncited: 0, candidates: [] };
  if (!terms.length) return res;
  // an override may give the whole PubMed query (e.g. an ambiguous acronym AND its topic); terms still pick excerpts
  const q = TERM_OVERRIDES[item.id]?.query || terms.map(t => `"${t}"[tiab]`).join(" OR ");
  const search = async (term, n = BIG) => (await get(`${EU}esearch.fcgi?db=pubmed&retmode=json&retmax=${n}&sort=relevance&term=${encodeURIComponent(term)}`, true))?.esearchresult;
  const r = await search(q);
  if (!r) throw new Error("PubMed search failed");
  res.total = +(r.count || 0);
  let ids = r.idlist || [];
  if (res.total > BIG) {
    res.focused = true; ids = [];
    for (const f of Object.values(FOCUS)) {
      await sleep(400);
      for (const id of (await search(`(${q}) AND (${f.q})`, f.n))?.idlist || []) if (!ids.includes(id)) ids.push(id);
    }
  }
  res.searched = ids.length;
  const fresh = ids.filter(id => !cited.pmids.has(id));
  const papers = [];
  for (let i = 0; i < fresh.length; i += 100) {
    await sleep(400);
    papers.push(...parseArticles(await get(`${EU}efetch.fcgi?db=pubmed&retmode=xml&id=${fresh.slice(i, i + 100).join(",")}`)));
  }
  const rank = new Map(ids.map((id, i) => [id, i]));
  for (const p of papers) {
    if (p.doi && cited.dois.has(p.doi)) continue;
    const nt = norm(p.title);
    if (cited.titles.has(nt) || [...cited.titles].some(t => t.length > 30 && (nt.startsWith(t) || t.startsWith(nt)))) continue;
    const inTitle = terms.reduce((s, t) => s + mentions(p.title, t), 0), inAbs = terms.reduce((s, t) => s + mentions(p.abstract, t), 0);
    if (!inTitle && !inAbs) continue; // matched only through indexing, or a sequence inside a longer one
    const trial = p.types.some(t => /Randomized Controlled Trial|Clinical Trial|Meta-Analysis/i.test(t));
    const review = p.types.some(t => /^Review$|Systematic Review/i.test(t));
    p.novel = novelTopics(p.title + " " + p.abstract, known);
    p.score = Math.min(inTitle, 2) * 2 + Math.min(inAbs, 4) * .75 + 2.5 * Math.min(p.novel.length, 3) + (trial ? 1 : 0) - (review ? 3 : 0)
      + 1.5 * (1 - (rank.get(p.pmid) ?? ids.length) / Math.max(ids.length, 1));
    p.kind = trial ? "trial" : review ? "review" : null;
    p.excerpt = p.abstract ? excerpt(p.abstract, terms) : "";
    res.candidates.push(p);
  }
  res.uncited = res.candidates.length;
  res.candidates.sort((a, b) => b.score - a.score);
  res.candidates = res.candidates.slice(0, 30).map(({ pmid, title, year, journal, kind, excerpt, score, novel }) => ({ pmid, title, year, journal, kind, excerpt, novel, score: +score.toFixed(2) }));
  return res;
}

// the third-turn prompt; fills the ~6,000-character question limit with as many papers as fit
// (excerpts for the first ten, titles only after that, at most eighteen)
export function turn3Prompt(template, name, terms, papers, nextId, limit = 5900) {
  const head = template.head.replace("{{NAME}}", name).replace("{{TERMS}}", terms.map(t => `"${t}"`).join(", "));
  const tail = template.tail.replace("{{NEXT_ID}}", String(nextId));
  let room = limit - head.length - tail.length, lines = [], listed = [];
  for (const p of papers) {
    if (listed.length >= 18) break;
    const meta = `- PMID:${p.pmid} (${p.year || "n.d."}, ${p.journal || "?"}${p.kind ? ", " + p.kind : ""}) "${p.title}"`;
    const full = p.excerpt && lines.length < 10 ? `${meta} — ${p.excerpt}` : null;
    const line = full && full.length + 1 <= room ? full : meta.length + 1 <= room ? meta : null;
    if (!line) break;
    lines.push(line); listed.push({ pmid: p.pmid, excerpt: line === full }); room -= line.length + 1;
  }
  return { prompt: head + lines.join("\n") + tail, listed };
}
