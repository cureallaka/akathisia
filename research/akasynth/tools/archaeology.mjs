#!/usr/bin/env node
// archaeology.mjs — WP-6 trial-data archaeology (T1 of runs/HANDOFF-2026-09-25.md).
// Pre-registration: runs/TRIAL-ARCHAEOLOGY-2026-09-25.prereg.json (committed with this file,
// before the first request). Three modes, one code path:
//   node tools/archaeology.mjs fetch            walk every registered query, fetching what is not
//                                               cached (per-host pacing, back-off, budget enforced)
//   node tools/archaeology.mjs build            same walk, offline (cache only); analyse; write
//                                               runs/TRIAL-ARCHAEOLOGY-2026-09-25.json
//   node tools/archaeology.mjs render [--check] JSON -> runs/TRIAL-ARCHAEOLOGY-2026-09-25.md;
//                                               --check exits 1 when the .md is stale
// Cache: runs/_handoff-cache/archaeology/<sha256(url)>.{body,meta.json} (gitignored). Output
// carries no wall-clock time; it names the last commit that touched this file instead.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = path.join(ROOT, "runs", "_handoff-cache", "archaeology");
const OUT_JSON = path.join(ROOT, "runs", "TRIAL-ARCHAEOLOGY-2026-09-25.json");
const OUT_MD = path.join(ROOT, "runs", "TRIAL-ARCHAEOLOGY-2026-09-25.md");
const PREREG = "runs/TRIAL-ARCHAEOLOGY-2026-09-25.prereg.json";
const COUNTER = path.join(CACHE, "request-count.json");

const BUDGET = { "clinicaltrials.gov": 30, "api.fda.gov": 3, "eutils.ncbi.nlm.nih.gov": 10, "www.ebi.ac.uk": 5 };
const GAP_MS = { "clinicaltrials.gov": 1000, "api.fda.gov": 1100, "eutils.ncbi.nlm.nih.gov": 2500, "www.ebi.ac.uk": 1000 };

export const VMAT2 = ["valbenazine", "NBI-98854", "deutetrabenazine", "SD-809", "tetrabenazine"];
export const LABEL_DRUGS = ["valbenazine", "deutetrabenazine", "tetrabenazine"];
export const A2A_NAMES = ["preladenant", "SCH 420814", "SCH420814", "istradefylline", "KW-6002", "tozadenant", "SYN115", "vipadenant", "BIIB014"];
export const OUTCOME_RE = /akathisia|barnes|\bBARS\b|restless/i;
export const AE_RE = /akathisia|restless|agitation/i;
export const TEST_RE = /akathisia|restless/i;
export const LABEL_RE = /akathisia|restless/i;
const VMAT2_NAME_RE = /valbenazine|NBI-98854|deutetrabenazine|SD-809|tetrabenazine|TBZ|VBZ/i;
const PLACEBO_RE = /placebo/i;

// ---------- URLs (the registered queries) ----------
const qs = (o) => new URLSearchParams(o).toString();
const CTG = "https://clinicaltrials.gov/api/v2/studies";
const EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils";
const EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search";
export const urls = {
  ctgList: (params, pageToken) =>
    `${CTG}?${qs({ ...params, pageSize: "100", countTotal: "true", ...(pageToken ? { pageToken } : {}) })}`,
  ctgStudy: (nct) => `${CTG}/${nct}`,
  label: (drug) => `https://api.fda.gov/drug/label.json?${qs({ search: `openfda.generic_name:"${drug}"`, limit: "5" })}`,
  esearch: (term) => `${EU}/esearch.fcgi?${qs({ db: "pubmed", term, retmax: "100", retmode: "json", tool: "akathisia-research-program" })}`,
  esummary: (ids) => `${EU}/esummary.fcgi?${qs({ db: "pubmed", id: ids.join(","), retmode: "json", tool: "akathisia-research-program" })}`,
  epmc: (query) => `${EPMC}?${qs({ query, format: "json", pageSize: "100", resultType: "lite" })}`,
};
export const A2A_TERM = "akathisia AND (preladenant OR istradefylline OR tozadenant OR vipadenant OR SCH 420814 OR KW-6002 OR SYN115)";
export const LIT_QUERIES = ["preladenant AND akathisia", "istradefylline AND akathisia", "(adenosine A2A antagonist) AND akathisia"];

// ---------- cache + network ----------
export const keyOf = (url) => crypto.createHash("sha256").update(url).digest("hex");
export function readCached(url) {
  const k = keyOf(url);
  const bp = path.join(CACHE, `${k}.body`), mp = path.join(CACHE, `${k}.meta.json`);
  if (!fs.existsSync(bp) || !fs.existsSync(mp)) return null;
  return { key: k, body: fs.readFileSync(bp, "utf8"), meta: JSON.parse(fs.readFileSync(mp, "utf8")) };
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const lastAt = {};
function counts() { return fs.existsSync(COUNTER) ? JSON.parse(fs.readFileSync(COUNTER, "utf8")) : {}; }
function bump(host) { const c = counts(); c[host] = (c[host] || 0) + 1; fs.writeFileSync(COUNTER, JSON.stringify(c, null, 2)); return c[host]; }

let OFFLINE = true;
const trail = []; // every URL the walk touched, in order
async function get(url) {
  trail.push(url);
  const hit = readCached(url);
  if (hit) return hit;
  if (OFFLINE) throw new Error(`not cached (run fetch first): ${url}`);
  const host = new URL(url).host;
  let status = 0, body = "", attempts = 0;
  for (let i = 0; i <= 4; i++) {
    if ((counts()[host] || 0) >= BUDGET[host]) throw new Error(`request budget exhausted for ${host} (${BUDGET[host]})`);
    const wait = (lastAt[host] || 0) + GAP_MS[host] - Date.now();
    if (wait > 0) await sleep(wait);
    lastAt[host] = Date.now();
    attempts++;
    const n = bump(host);
    try {
      const r = await fetch(url, { headers: { "User-Agent": "akathisia-research-program (research; no PII)" } });
      status = r.status; body = await r.text();
    } catch (e) { status = -1; body = String(e); }
    console.log(`  [${host} #${n}] ${status} ${url.slice(0, 110)}`);
    if (status === 429 || status >= 500 || status === -1) { if (i < 4) { await sleep(2000 * 2 ** i); continue; } }
    break;
  }
  const k = keyOf(url);
  fs.writeFileSync(path.join(CACHE, `${k}.body`), body);
  fs.writeFileSync(path.join(CACHE, `${k}.meta.json`), JSON.stringify({ url, host, status, attempts }, null, 2));
  return { key: k, body, meta: { url, host, status, attempts } };
}
const json = (r) => { try { return JSON.parse(r.body); } catch { return null; } };

async function ctgAll(params) {
  const pages = [], studies = []; let token = null;
  do {
    const r = await get(urls.ctgList(params, token));
    const d = json(r);
    pages.push({ url: r.meta.url, key: r.key, status: r.meta.status, totalCount: d?.totalCount ?? null, n: d?.studies?.length ?? 0 });
    if (!d) break;
    for (const s of d.studies || []) studies.push({ s, key: r.key });
    token = d.nextPageToken || null;
  } while (token);
  return { pages, studies };
}

// ---------- statistics (stdlib) ----------
const lf = [0];
function logFact(n) { for (let i = lf.length; i <= n; i++) lf[i] = lf[i - 1] + Math.log(i); return lf[n]; }
const logC = (n, k) => logFact(n) - logFact(k) - logFact(n - k);
// X ~ Hypergeom: population N = n1+n2, successes K = a+c, draws n1 (drug arm). a = drug affected.
export function fisher(a, n1, c, n2) {
  const N = n1 + n2, K = a + c;
  const lo = Math.max(0, K - n2), hi = Math.min(K, n1);
  const p = (x) => Math.exp(logC(K, x) + logC(N - K, n1 - x) - logC(N, n1));
  const pa = p(a);
  let greater = 0, two = 0;
  for (let x = lo; x <= hi; x++) { const px = p(x); if (x >= a) greater += px; if (px <= pa * (1 + 1e-7)) two += px; }
  return { one_sided_greater: Math.min(1, greater), two_sided: Math.min(1, two) };
}
const r6 = (x) => (x == null ? null : Number(x.toPrecision(6)));

// ---------- extraction ----------
function studyFacts(s) {
  const ps = s.protocolSection || {};
  const id = ps.identificationModule || {}, st = ps.statusModule || {}, de = ps.designModule || {};
  return {
    nct: id.nctId, title: id.briefTitle ?? null,
    phases: de.phases ?? [], conditions: ps.conditionsModule?.conditions ?? [],
    interventions: (ps.armsInterventionsModule?.interventions ?? []).map((i) => i.name),
    status: st.overallStatus ?? null, why_stopped: st.whyStopped ?? null,
    enrollment: de.enrollmentInfo?.count ?? null, enrollment_type: de.enrollmentInfo?.type ?? null,
    has_results: !!s.hasResults, sponsor: ps.sponsorCollaboratorsModule?.leadSponsor?.name ?? null,
  };
}
// Rule A = the registered arm rule (TA-2026-09-25-A); rule B = the post-hoc amendment
// (TA-2026-09-25-B: placebo judged by title only; groups not concurrent with placebo excluded).
const NONCONCURRENT_RE = /pre-?randomi[sz]|run-?in|open[- ]label/i;
export const RULES = ["A", "B"];
function classifyGroup(g, rule) {
  const t = g.title || "", d = g.description || "";
  if (rule === "A") {
    if (PLACEBO_RE.test(t) && !VMAT2_NAME_RE.test(t) && !VMAT2_NAME_RE.test(d)) return "PLACEBO";
    if ((VMAT2_NAME_RE.test(t) || VMAT2_NAME_RE.test(d)) && !PLACEBO_RE.test(t)) return "DRUG";
    return "OTHER";
  }
  if (PLACEBO_RE.test(t) && !VMAT2_NAME_RE.test(t)) return "PLACEBO";
  if ((VMAT2_NAME_RE.test(t) || VMAT2_NAME_RE.test(d)) && !PLACEBO_RE.test(t) && !NONCONCURRENT_RE.test(t)) return "DRUG";
  return "OTHER";
}
function aeFacts(s) {
  const m = s.resultsSection?.adverseEventsModule;
  if (!m) return null;
  const groups = (m.eventGroups || []).map((g) => ({
    id: g.id, title: g.title ?? "", class_A: classifyGroup(g, "A"), class_B: classifyGroup(g, "B"),
    other_at_risk: g.otherNumAtRisk ?? null, serious_at_risk: g.seriousNumAtRisk ?? null,
  }));
  const events = [];
  for (const [cls, list] of [["serious", m.seriousEvents || []], ["other", m.otherEvents || []]])
    for (const e of list) if (AE_RE.test(e.term || ""))
      events.push({ cls, term: e.term, organ_system: e.organSystem ?? null,
        stats: (e.stats || []).map((x) => ({ group: x.groupId, affected: x.numAffected ?? null, at_risk: x.numAtRisk ?? null })) });
  const testEv = events.filter((e) => TEST_RE.test(e.term));
  const perGroup = groups.map((g) => {
    const st = testEv.flatMap((e) => e.stats.filter((x) => x.group === g.id));
    const aff = st.map((x) => x.affected).filter((x) => x != null);
    const risk = st.map((x) => x.at_risk).filter((x) => x != null);
    return { id: g.id, affected: aff.length ? Math.max(...aff) : null,
      at_risk: risk.length ? Math.max(...risk) : (g.other_at_risk ?? g.serious_at_risk) };
  });
  return { frequency_threshold: m.frequencyThreshold ?? null, groups, events, test_terms_posted: testEv.length, per_group: perGroup };
}
function armTest(ae, rule) {
  const cls = Object.fromEntries(ae.groups.map((g) => [g.id, g[`class_${rule}`]]));
  const ok = ae.per_group.filter((g) => g.affected != null && g.at_risk != null);
  const sum = (c, f) => ok.filter((g) => cls[g.id] === c).reduce((a, g) => a + g[f], 0);
  const nG = (c) => ok.filter((g) => cls[g.id] === c).length;
  return { drug_groups: nG("DRUG"), placebo_groups: nG("PLACEBO"),
    drug_affected: sum("DRUG", "affected"), drug_at_risk: sum("DRUG", "at_risk"),
    placebo_affected: sum("PLACEBO", "affected"), placebo_at_risk: sum("PLACEBO", "at_risk") };
}
// TA-2026-09-25-B-desc: posted results of a Question-B study, verbatim.
function postedResults(s) {
  const rs = s.resultsSection;
  if (!rs) return null;
  const ae = rs.adverseEventsModule || {};
  return {
    limitations_and_caveats: rs.moreInfoModule?.limitationsAndCaveats?.description ?? null,
    outcome_measures: (rs.outcomeMeasuresModule?.outcomeMeasures || []).map((o) => ({
      type: o.type ?? null, title: o.title ?? null, param_type: o.paramType ?? null, unit: o.unitOfMeasure ?? null,
      groups: (o.groups || []).map((g) => ({ id: g.id, title: g.title })),
      denoms: (o.denoms || []).flatMap((d) => (d.counts || []).map((c) => ({ group: c.groupId, value: c.value }))),
      measurements: (o.classes || []).flatMap((cl) => (cl.categories || []).flatMap((cat) => (cat.measurements || []).map((m) =>
        ({ class: cl.title ?? null, category: cat.title ?? null, group: m.groupId, value: m.value ?? null, spread: m.spread ?? null })))),
      analyses: (o.analyses || []).map((a) => ({ method: a.statisticalMethod ?? null, p_value: a.pValue ?? null, groups: a.groupIds ?? [] })),
    })),
    ae_frequency_threshold: ae.frequencyThreshold ?? null,
    ae_groups: (ae.eventGroups || []).map((g) => ({ id: g.id, title: g.title, other_at_risk: g.otherNumAtRisk ?? null })),
    ae_rows: [...(ae.seriousEvents || []).map((e) => ["serious", e]), ...(ae.otherEvents || []).map((e) => ["other", e])]
      .filter(([, e]) => AE_RE.test(e.term || ""))
      .map(([cls, e]) => ({ cls, term: e.term, stats: (e.stats || []).map((x) => ({ group: x.groupId, affected: x.numAffected ?? null, at_risk: x.numAtRisk ?? null })) })),
  };
}

// ---------- the walk ----------
async function walk() {
  // Question A
  const byNct = new Map();
  const qaQueries = [];
  for (const drug of VMAT2) {
    const { pages, studies } = await ctgAll({ "query.intr": drug });
    qaQueries.push({ drug, pages });
    for (const { s, key } of studies) {
      const f = studyFacts(s);
      if (!byNct.has(f.nct)) byNct.set(f.nct, { s, key, queried_by: [] });
      byNct.get(f.nct).queried_by.push(drug);
    }
  }
  const labels = [];
  for (const drug of LABEL_DRUGS) {
    const r = await get(urls.label(drug)); const d = json(r);
    for (const res of d?.results || []) {
      const seen = new Set();
      for (const [field, v] of Object.entries(res)) {
        if (field === "openfda") continue;
        const texts = Array.isArray(v) ? v.filter((x) => typeof x === "string") : typeof v === "string" ? [v] : [];
        for (const t of texts) for (const sent of t.split(/(?<=[.!?])\s+/)) {
          if (!LABEL_RE.test(sent) || seen.has(field + "\u0000" + sent)) continue;
          seen.add(field + "\u0000" + sent);
          labels.push({ drug, set_id: res.set_id ?? null, version: res.version ?? null, effective_time: res.effective_time ?? null, field, sentence: sent.trim(), cache_key: r.key });
        }
      }
    }
    if (!d?.results) labels.push({ drug, none: true, status: r.meta.status, cache_key: r.key });
  }
  // Question B
  const rec = await get(urls.ctgStudy("NCT00693472")); const recD = json(rec);
  const a2aSearch = await ctgAll({ "query.term": A2A_TERM });
  const pubmed = [], epmc = [];
  for (const q of LIT_QUERIES) {
    const r = await get(urls.esearch(q)); const d = json(r);
    pubmed.push({ query: q, count: d?.esearchresult?.count != null ? Number(d.esearchresult.count) : null, ids: d?.esearchresult?.idlist ?? [], cache_key: r.key, status: r.meta.status });
  }
  const pmids = [...new Set(pubmed.flatMap((p) => p.ids))].sort((a, b) => Number(a) - Number(b));
  let summaries = [];
  if (pmids.length) {
    const r = await get(urls.esummary(pmids)); const d = json(r);
    summaries = pmids.map((id) => ({ pmid: id, title: d?.result?.[id]?.title ?? null, pubdate: d?.result?.[id]?.pubdate ?? null, source: d?.result?.[id]?.source ?? null, cache_key: r.key }));
  }
  for (const q of LIT_QUERIES) {
    const r = await get(urls.epmc(q)); const d = json(r);
    epmc.push({ query: q, hit_count: d?.hitCount ?? null, cache_key: r.key, status: r.meta.status,
      results: (d?.resultList?.result || []).map((x) => ({ id: x.id, source: x.source, pmid: x.pmid ?? null, title: x.title ?? null, year: x.pubYear ?? null })) });
  }
  // Question C
  const qc = await ctgAll({ "query.cond": "akathisia" });
  const qcPersistent = await ctgAll({ "query.cond": "akathisia", "query.term": "persistent" });
  return { byNct, qaQueries, labels, rec, recD, a2aSearch, pubmed, summaries, epmc, qc, qcPersistent };
}

function analyse(w) {
  // A
  const studies = [...w.byNct.values()].map(({ s, key, queried_by }) => {
    const f = studyFacts(s);
    const ps = s.protocolSection || {};
    const om = ps.outcomesModule || {};
    const outcome_matches = [];
    for (const [kind, list] of [["primary", om.primaryOutcomes || []], ["secondary", om.secondaryOutcomes || []]])
      for (const o of list) if (OUTCOME_RE.test(o.measure || "")) outcome_matches.push({ kind, measure: o.measure });
    const ae = aeFacts(s);
    const tests = {};
    for (const rule of RULES) {
      const t = ae ? armTest(ae, rule) : null;
      const eligible = !!(f.has_results && ae && ae.test_terms_posted > 0 && t.drug_groups > 0 && t.placebo_groups > 0);
      let fr = null;
      if (eligible) { const x = fisher(t.drug_affected, t.drug_at_risk, t.placebo_affected, t.placebo_at_risk);
        fr = { one_sided_greater: r6(x.one_sided_greater), two_sided: r6(x.two_sided) }; }
      tests[rule] = { eligible, counts: eligible ? t : null, fisher: fr };
    }
    return { ...f, queried_by: [...new Set(queried_by)], cache_key: key, outcome_matches, ae, tests };
  }).sort((a, b) => a.nct.localeCompare(b.nct));
  const byRule = {};
  for (const rule of RULES) {
    const elig = studies.filter((s) => s.tests[rule].eligible);
    const pool = elig.reduce((p, s) => { const t = s.tests[rule].counts;
      return { a: p.a + t.drug_affected, n1: p.n1 + t.drug_at_risk, c: p.c + t.placebo_affected, n2: p.n2 + t.placebo_at_risk }; }, { a: 0, n1: 0, c: 0, n2: 0 });
    let pooled = null, reading = "INSUFFICIENT";
    if (elig.length) {
      const fr = fisher(pool.a, pool.n1, pool.c, pool.n2);
      pooled = { drug_affected: pool.a, drug_at_risk: pool.n1, placebo_affected: pool.c, placebo_at_risk: pool.n2,
        drug_rate: r6(pool.a / pool.n1), placebo_rate: r6(pool.c / pool.n2),
        one_sided_greater: r6(fr.one_sided_greater), two_sided: r6(fr.two_sided) };
      reading = pool.a / pool.n1 > pool.c / pool.n2 ? (fr.one_sided_greater < 0.05 ? "CONSISTENT" : "DIRECTION_ONLY") : "NOT_CONSISTENT";
    }
    const nTests = elig.length ? elig.length + 1 : 0;
    byRule[rule] = { registration: rule === "A" ? "TA-2026-09-25-A (registered)" : "TA-2026-09-25-B (post hoc, exploratory)",
      eligible_for_test: elig.map((s) => s.nct), number_of_tests: nTests, bonferroni_threshold: nTests ? r6(0.05 / nTests) : null,
      per_trial_below_bonferroni: elig.filter((s) => s.tests[rule].fisher.one_sided_greater < 0.05 / nTests).map((s) => s.nct),
      pooled, reading };
  }
  const A = {
    queries: w.qaQueries,
    studies_found: studies.length,
    studies_with_results: studies.filter((s) => s.has_results).length,
    studies_with_akathisia_outcome: studies.filter((s) => s.outcome_matches.length).map((s) => s.nct),
    studies_with_ae_match: studies.filter((s) => s.ae && s.ae.events.length).map((s) => s.nct),
    studies_with_test_term: studies.filter((s) => s.ae && s.ae.test_terms_posted > 0).map((s) => s.nct),
    studies_results_no_test_term: studies.filter((s) => s.has_results && s.ae && s.ae.test_terms_posted === 0).length,
    tests: byRule,
    registered_reading: "If posted adverse-event tables show akathisia or restlessness terms more often in drug arms than placebo arms, that is consistent with the crossed prediction's akathisia limb; it is an adverse-event proxy, not a BARS measurement, and says nothing about relief of existing akathisia.",
    studies,
    labels: w.labels,
  };
  // B
  const ps = w.recD?.protocolSection || {};
  const B = {
    record: w.recD ? { ...studyFacts(w.recD), collaborators: (ps.sponsorCollaboratorsModule?.collaborators || []).map((c) => c.name),
      start: ps.statusModule?.startDateStruct?.date ?? null, completion: ps.statusModule?.completionDateStruct?.date ?? null,
      last_update: ps.statusModule?.lastUpdatePostDateStruct?.date ?? null,
      references: (ps.referencesModule?.references || []).map((r) => ({ pmid: r.pmid ?? null, type: r.type ?? null, citation: r.citation ?? null })),
      cache_key: w.rec.key } : { error: `status ${w.rec.meta.status}`, cache_key: w.rec.key },
    a2a_registry_search: { term: A2A_TERM, pages: w.a2aSearch.pages, studies: w.a2aSearch.studies.map(({ s, key }) => ({ ...studyFacts(s), cache_key: key })) },
    posted_results_addendum: {
      registration: "TA-2026-09-25-B-desc (post hoc, descriptive)",
      studies: w.a2aSearch.studies.filter(({ s }) => s.hasResults).map(({ s, key }) => ({ nct: studyFacts(s).nct, ...postedResults(s), cache_key: key }))
        .sort((a, b) => a.nct.localeCompare(b.nct)),
    },
    pubmed: w.pubmed, pubmed_summaries: w.summaries, europe_pmc: w.epmc,
    searches_run: w.pubmed.length + w.epmc.length,
  };
  // C
  const nameRe = new RegExp(A2A_NAMES.map((n) => n.replace(/[-\s]/g, "[-\\s]?")).join("|"), "i");
  const C = {
    pages: w.qc.pages,
    studies: w.qc.studies.map(({ s, key }) => { const f = studyFacts(s);
      return { ...f, akathisia_verbatim_in_conditions: f.conditions.some((c) => /akathisia/i.test(c)), a2a_intervention: f.interventions.some((i) => nameRe.test(i)), cache_key: key }; })
      .sort((a, b) => a.nct.localeCompare(b.nct)),
    persistent_recheck: { pages: w.qcPersistent.pages, ncts: w.qcPersistent.studies.map(({ s }) => studyFacts(s).nct).sort() },
  };
  C.total = C.studies.length;
  C.verbatim_condition = C.studies.filter((s) => s.akathisia_verbatim_in_conditions).length;
  C.with_results = C.studies.filter((s) => s.has_results).length;
  C.status_counts = C.studies.reduce((o, s) => ((o[s.status] = (o[s.status] || 0) + 1), o), {});
  // provenance
  const reqs = [...new Set(trail)].map((u) => { const h = readCached(u); return { url: u, host: h.meta.host, status: h.meta.status, attempts: h.meta.attempts, cache_key: h.key }; });
  const perHost = reqs.reduce((o, r) => ((o[r.host] = (o[r.host] || 0) + r.attempts), o), {});
  return { A, B, C, requests: reqs, requests_per_host: perHost };
}

function toolCommit() {
  try { return execFileSync("git", ["log", "-1", "--format=%h %cs", "--", "tools/archaeology.mjs"], { cwd: ROOT, encoding: "utf8" }).trim() || "uncommitted"; }
  catch { return "unknown"; }
}

// ---------- render ----------
const esc = (s) => String(s ?? "").replace(/\|/g, "\\|").replace(/\s+/g, " ").trim();
export function render(d) {
  const A = d.A, B = d.B, C = d.C, L = [];
  const pooledTxt = (r) => { const t = A.tests[r], p = t.pooled; return p ? `${t.eligible_for_test.length} eligible trial(s), drug ${p.drug_affected}/${p.drug_at_risk} vs placebo ${p.placebo_affected}/${p.placebo_at_risk}, one-sided Fisher p = ${p.one_sided_greater} (two-sided ${p.two_sided}; ${t.number_of_tests} tests, Bonferroni ${t.bonferroni_threshold}) → **${t.reading}**` : `no eligible trial → **${t.reading}**`; };
  const R = B.record, P = B.posted_results_addendum.studies;
  L.push("# Trial-data archaeology (WP-6) — generated", "",
    `<!-- generated by tools/archaeology.mjs render from runs/TRIAL-ARCHAEOLOGY-2026-09-25.json; tool commit ${d.tool_commit}; do not edit by hand -->`, "",
    `Pre-registration \`${d.prereg}\` (A registered; B and B-desc post hoc). Registry and label records only; research hypothesis-generation, not treatment guidance.`,
    `**A (VMAT2 inhibitors).** ${A.studies_found} CT.gov studies; ${A.studies_with_results} with results; ${A.studies_with_akathisia_outcome.length} with an akathisia/restlessness outcome measure (${A.studies_with_akathisia_outcome.join(", ") || "none"}); ${A.studies_with_test_term.length} with an akathisia/restlessness AE term posted.`,
    `Registered rule A: ${pooledTxt("A")}. Post-hoc rule B: ${pooledTxt("B")}.`,
    `Reading (registered): ${A.registered_reading}`,
    `**B (A2A).** NCT00693472: ${R.status ?? R.error}; why stopped: ${R.why_stopped ?? "no whyStopped field"}; enrollment ${R.enrollment ?? "?"} (${R.enrollment_type ?? "?"}); results posted: ${R.has_results ? "yes" : "no"}; sponsor ${R.sponsor ?? "?"}; ${R.references?.length ?? 0} linked reference(s). Registry search: ${B.a2a_registry_search.studies.length} A2A-antagonist akathisia stud(ies). Literature: ${B.pubmed.map((p) => p.count).join(" / ")} PubMed and ${B.europe_pmc.map((e) => e.hit_count).join(" / ")} Europe PMC hits over ${B.searches_run} searches.`,
    `**C.** ${C.total} studies for condition "akathisia" (${C.verbatim_condition} name it verbatim; ${C.with_results} with results); condition + "persistent": ${C.persistent_recheck.ncts.length}.`,
    "", "## A. VMAT2-inhibitor studies (one row per NCT id)", "",
    "| NCT | queried as | phase | status | results | akathisia outcome measure | AE terms (verbatim) | rule A drug / placebo | p A | rule B drug / placebo | p B |",
    "|---|---|---|---|---|---|---|---|---|---|---|");
  const cell = (t) => (t.eligible ? `${t.counts.drug_affected}/${t.counts.drug_at_risk} vs ${t.counts.placebo_affected}/${t.counts.placebo_at_risk}` : "");
  for (const s of A.studies) {
    const terms = s.ae ? [...new Set(s.ae.events.map((e) => e.term))].join("; ") : "";
    L.push(`| ${s.nct} | ${s.queried_by.join(", ")} | ${esc(s.phases.join("/"))} | ${s.status} | ${s.has_results ? "yes" : "no"} | ${esc(s.outcome_matches.map((o) => `${o.kind}: ${o.measure}`).join(" · "))} | ${esc(terms)} | ${cell(s.tests.A)} | ${s.tests.A.fisher?.one_sided_greater ?? ""} | ${cell(s.tests.B)} | ${s.tests.B.fisher?.one_sided_greater ?? ""} |`);
  }
  L.push("", "## A. Label sentences (openFDA drug/label)", "", "| drug | set_id | version | field | sentence (verbatim) |", "|---|---|---|---|---|");
  for (const l of A.labels) L.push(l.none ? `| ${l.drug} | — | — | — | no label returned (HTTP ${l.status}) |` : `| ${l.drug} | ${l.set_id} | ${l.version} | ${l.field} | ${esc(l.sentence)} |`);
  L.push("", "## B. A2A antagonists", "", "| search | host | hits |", "|---|---|---|");
  for (const p of B.pubmed) L.push(`| ${esc(p.query)} | PubMed | ${p.count} |`);
  for (const e of B.europe_pmc) L.push(`| ${esc(e.query)} | Europe PMC | ${e.hit_count} |`);
  L.push(`| ${esc(B.a2a_registry_search.term)} | ClinicalTrials.gov | ${B.a2a_registry_search.studies.length} |`, "");
  for (const s of B.pubmed_summaries) L.push(`- PMID ${s.pmid}: ${esc(s.title)} (${esc(s.source)}, ${esc(s.pubdate)})`);
  for (const s of B.a2a_registry_search.studies) L.push(`- ${s.nct}: ${esc(s.title)} — ${s.status}${s.why_stopped ? `; why stopped: ${esc(s.why_stopped)}` : ""}`);
  L.push("", "### B-desc. Posted results of the A2A-antagonist akathisia studies (verbatim registry values)", "");
  for (const r of P) {
    const gt = Object.fromEntries(r.outcome_measures.flatMap((o) => o.groups.map((g) => [g.id, g.title])));
    L.push(`**${r.nct}** — limitations and caveats: ${esc(r.limitations_and_caveats) || "none posted"}`, "", "| type | outcome measure | group | n | value (spread) |", "|---|---|---|---|---|");
    for (const o of r.outcome_measures) for (const m of o.measurements) {
      const n = o.denoms.find((x) => x.group === m.group)?.value ?? "";
      L.push(`| ${o.type} | ${esc(o.title)} (${esc(o.unit)}) | ${esc(o.groups.find((g) => g.id === m.group)?.title ?? m.group)}${m.class || m.category ? ` [${esc([m.class, m.category].filter(Boolean).join(" / "))}]` : ""} | ${n} | ${m.value}${m.spread != null ? ` (${m.spread})` : ""} |`);
    }
    const aeg = Object.fromEntries(r.ae_groups.map((g) => [g.id, g.title]));
    L.push("", `AE rows matching /akathisia|restless|agitation/i (frequency threshold ${r.ae_frequency_threshold}%): ` +
      (r.ae_rows.map((e) => `${e.term} (${e.cls}): ${e.stats.map((x) => `${aeg[x.group] ?? x.group} ${x.affected}/${x.at_risk}`).join(", ")}`).join("; ") || "none"), "");
  }
  L.push("", "## C. Every study with akathisia as a condition", "", "| NCT | title | phase | status | why stopped | enrollment | results | verbatim condition | A2A arm |", "|---|---|---|---|---|---|---|---|---|");
  for (const s of C.studies) L.push(`| ${s.nct} | ${esc(s.title)} | ${esc(s.phases.join("/"))} | ${s.status} | ${esc(s.why_stopped)} | ${s.enrollment ?? ""} | ${s.has_results ? "yes" : "no"} | ${s.akathisia_verbatim_in_conditions ? "yes" : "no"} | ${s.a2a_intervention ? "yes" : ""} |`);
  L.push("", `Requests (distinct URLs ${d.requests.length}; attempts per host): ${Object.entries(d.requests_per_host).map(([h, n]) => `${h} ${n}`).join(", ")}.`, "");
  return L.join("\n");
}

// ---------- main ----------
const mode = process.argv[2];
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  fs.mkdirSync(CACHE, { recursive: true });
  if (mode === "fetch" || mode === "build") {
    OFFLINE = mode === "build";
    const w = await walk();
    if (mode === "fetch") { console.log(`fetch complete: ${new Set(trail).size} distinct URLs; network counter ${JSON.stringify(counts())}`); }
    else {
      const out = { schema: "akasynth/trial-archaeology/v1", prereg: PREREG, tool_commit: toolCommit(), ...analyse(w) };
      fs.writeFileSync(OUT_JSON, JSON.stringify(out, null, 2) + "\n");
      console.log(`build: A studies ${out.A.studies_found}; ${RULES.map((r) => `rule ${r} eligible ${out.A.tests[r].eligible_for_test.length} reading ${out.A.tests[r].reading}`).join("; ")}; C ${out.C.total} -> ${path.relative(ROOT, OUT_JSON)}`);
    }
  } else if (mode === "render") {
    const md = render(JSON.parse(fs.readFileSync(OUT_JSON, "utf8")));
    if (process.argv.includes("--check")) {
      const cur = fs.existsSync(OUT_MD) ? fs.readFileSync(OUT_MD, "utf8").replace(/\r\n/g, "\n") : "";
      if (cur !== md) { console.error("ARCHAEOLOGY-RENDER: STALE (run: node tools/archaeology.mjs render)"); process.exit(1); }
      console.log("ARCHAEOLOGY-RENDER: up to date");
    } else { fs.writeFileSync(OUT_MD, md); console.log(`rendered ${path.relative(ROOT, OUT_MD)}`); }
  } else { console.error("usage: node tools/archaeology.mjs fetch|build|render [--check]"); process.exit(2); }
}
