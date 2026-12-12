#!/usr/bin/env node
// archaeology-verify.mjs — deterministic checker for runs/TRIAL-ARCHAEOLOGY-2026-09-25.json
// (T1 of runs/HANDOFF-2026-09-25.md). Re-derives every count and re-finds every verbatim string
// in the cached responses under runs/_handoff-cache/archaeology/ (keyed by sha256 of the full
// URL). Deliberately does not import tools/archaeology.mjs: group classification, test counts
// and Fisher p-values are re-implemented here (Fisher by pmf recursion, not log-factorials).
// Exits 1 on any mismatch.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const CACHE = path.join(ROOT, "runs", "_handoff-cache", "archaeology");
const d = JSON.parse(fs.readFileSync(path.join(ROOT, "runs", "TRIAL-ARCHAEOLOGY-2026-09-25.json"), "utf8"));

let checks = 0, fails = 0;
const problems = [];
function ok(cond, msg) { checks++; if (!cond) { fails++; if (problems.length < 40) problems.push(msg); } }
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const sha = (u) => crypto.createHash("sha256").update(u).digest("hex");
const bodyOf = (key) => fs.readFileSync(path.join(CACHE, `${key}.body`), "utf8");
const parsed = {};
const jsonOf = (key) => (parsed[key] ??= JSON.parse(bodyOf(key)));
const close = (x, y) => (x === null && y === null) || (x != null && y != null && Math.abs(x - y) <= 1e-5 * Math.max(1e-12, Math.abs(y)) + 1e-12);

// 1. provenance: every request cached, key = sha256(url), HTTP 200
for (const r of d.requests) {
  ok(r.cache_key === sha(r.url), `cache key mismatch for ${r.url}`);
  const mp = path.join(CACHE, `${r.cache_key}.meta.json`);
  ok(fs.existsSync(mp) && fs.existsSync(path.join(CACHE, `${r.cache_key}.body`)), `cache files missing for ${r.url}`);
  if (fs.existsSync(mp)) { const m = JSON.parse(fs.readFileSync(mp, "utf8")); ok(m.url === r.url && m.status === r.status && m.status === 200, `meta mismatch/non-200 for ${r.url}`); }
}
const perHost = d.requests.reduce((o, r) => ((o[r.host] = (o[r.host] || 0) + r.attempts), o), {});
ok(same(perHost, d.requests_per_host), "requests_per_host mismatch");
const CAP = { "clinicaltrials.gov": 200, "api.fda.gov": 40, "eutils.ncbi.nlm.nih.gov": 250, "www.ebi.ac.uk": 150 };
for (const [h, n] of Object.entries(perHost)) ok(n <= CAP[h], `request cap exceeded for ${h}`);

// helpers over raw CT.gov study objects
const nctOf = (s) => s.protocolSection.identificationModule.nctId;
function studiesFromPages(pages) {
  const out = [];
  for (const p of pages) { ok(p.key === sha(p.url), `page key mismatch ${p.url}`); const j = jsonOf(p.key);
    ok(p.totalCount === (j.totalCount ?? null) && p.n === (j.studies || []).length, `page counts mismatch ${p.url}`);
    for (const s of j.studies || []) out.push(s); }
  return out;
}
function checkFacts(rec, s, label) {
  const ps = s.protocolSection, st = ps.statusModule || {}, de = ps.designModule || {};
  ok(rec.nct === nctOf(s), `${label}: nct`);
  ok(rec.title === (ps.identificationModule.briefTitle ?? null), `${label}: title`);
  ok(rec.status === (st.overallStatus ?? null), `${label}: status`);
  ok(rec.why_stopped === (st.whyStopped ?? null), `${label}: why_stopped`);
  ok(rec.has_results === !!s.hasResults, `${label}: has_results`);
  ok(rec.enrollment === (de.enrollmentInfo?.count ?? null), `${label}: enrollment`);
  ok(same(rec.phases, de.phases ?? []), `${label}: phases`);
  ok(same(rec.conditions, ps.conditionsModule?.conditions ?? []), `${label}: conditions`);
  ok(rec.sponsor === (ps.sponsorCollaboratorsModule?.leadSponsor?.name ?? null), `${label}: sponsor`);
}

// Fisher by pmf recursion (independent of the builder's log-factorial form)
function fisherRec(a, n1, c, n2) {
  const N = n1 + n2, K = a + c, lo = Math.max(0, K - n2), hi = Math.min(K, n1);
  const w = new Map(); let x = lo, v = 1; w.set(x, v);
  for (x = lo; x < hi; x++) { v = v * ((K - x) * (n1 - x)) / ((x + 1) * (N - K - n1 + x + 1)); w.set(x + 1, v); }
  let tot = 0; for (const val of w.values()) tot += val;
  const pa = w.get(a) / tot; let g = 0, t2 = 0;
  for (const [k, val] of w) { const p = val / tot; if (k >= a) g += p; if (p <= pa * (1 + 1e-7)) t2 += p; }
  return { g: Math.min(1, g), t: Math.min(1, t2) };
}

// 2. Question A
const OUTCOME_RE = /akathisia|barnes|\bBARS\b|restless/i, AE_RE = /akathisia|restless|agitation/i, TEST_RE = /akathisia|restless/i;
const VM = /valbenazine|NBI-98854|deutetrabenazine|SD-809|tetrabenazine|TBZ|VBZ/i, PL = /placebo/i, NC = /pre-?randomi[sz]|run-?in|open[- ]label/i;
const cls = (g, rule) => {
  const t = g.title || "", de = g.description || "";
  if (rule === "A") return PL.test(t) && !VM.test(t) && !VM.test(de) ? "PLACEBO" : (VM.test(t) || VM.test(de)) && !PL.test(t) ? "DRUG" : "OTHER";
  return PL.test(t) && !VM.test(t) ? "PLACEBO" : (VM.test(t) || VM.test(de)) && !PL.test(t) && !NC.test(t) ? "DRUG" : "OTHER";
};
const raw = new Map(); const queriedBy = new Map();
for (const q of d.A.queries) for (const s of studiesFromPages(q.pages)) {
  const n = nctOf(s); if (!raw.has(n)) raw.set(n, s); (queriedBy.get(n) || queriedBy.set(n, new Set()).get(n)).add(q.drug);
}
ok(d.A.studies_found === raw.size && d.A.studies.length === raw.size, "A: studies_found");
const pools = { A: { a: 0, n1: 0, c: 0, n2: 0, k: 0 }, B: { a: 0, n1: 0, c: 0, n2: 0, k: 0 } };
const derived = { outcome: [], aeMatch: [], testTerm: [], resNoTerm: 0, results: 0, elig: { A: [], B: [] } };
for (const rec of d.A.studies) {
  const s = raw.get(rec.nct); ok(!!s, `A: ${rec.nct} not in cached pages`); if (!s) continue;
  checkFacts(rec, s, `A ${rec.nct}`);
  ok(same(rec.queried_by, [...queriedBy.get(rec.nct)]), `A ${rec.nct}: queried_by`);
  const body = bodyOf(rec.cache_key);
  if (s.hasResults) derived.results++;
  const om = s.protocolSection.outcomesModule || {};
  const want = [...(om.primaryOutcomes || []).map((o) => ["primary", o.measure]), ...(om.secondaryOutcomes || []).map((o) => ["secondary", o.measure])]
    .filter(([, m]) => OUTCOME_RE.test(m || "")).map(([kind, measure]) => ({ kind, measure }));
  ok(same(rec.outcome_matches, want), `A ${rec.nct}: outcome matches`);
  for (const o of rec.outcome_matches) ok(body.includes(JSON.stringify(o.measure).slice(1, -1)), `A ${rec.nct}: outcome not verbatim`);
  if (want.length) derived.outcome.push(rec.nct);
  const m = s.resultsSection?.adverseEventsModule;
  ok(!!m === !!rec.ae, `A ${rec.nct}: ae presence`);
  if (!m) { for (const r of ["A", "B"]) ok(!rec.tests[r].eligible, `A ${rec.nct}: eligible without AE`); continue; }
  const ev = [...(m.seriousEvents || []).map((e) => ["serious", e]), ...(m.otherEvents || []).map((e) => ["other", e])].filter(([, e]) => AE_RE.test(e.term || ""));
  ok(same(rec.ae.events.map((e) => [e.cls, e.term]), ev.map(([c, e]) => [c, e.term])), `A ${rec.nct}: AE terms`);
  rec.ae.events.forEach((e, i) => {
    ok(body.includes(JSON.stringify(e.term).slice(1, -1)), `A ${rec.nct}: AE term not verbatim`);
    ok(same(e.stats.map((x) => [x.group, x.affected, x.at_risk]), (ev[i]?.[1].stats || []).map((x) => [x.groupId, x.numAffected ?? null, x.numAtRisk ?? null])), `A ${rec.nct}: AE stats ${e.term}`);
  });
  if (ev.length) derived.aeMatch.push(rec.nct);
  const test = ev.filter(([, e]) => TEST_RE.test(e.term));
  if (test.length) derived.testTerm.push(rec.nct); else if (s.hasResults) derived.resNoTerm++;
  for (const rule of ["A", "B"]) {
    const t = { drug_groups: 0, placebo_groups: 0, drug_affected: 0, drug_at_risk: 0, placebo_affected: 0, placebo_at_risk: 0 };
    for (const g of m.eventGroups || []) {
      const c = cls(g, rule); if (c === "OTHER") continue;
      const st = test.flatMap(([, e]) => (e.stats || []).filter((x) => x.groupId === g.id));
      const aff = st.map((x) => x.numAffected).filter((x) => x != null), risk = st.map((x) => x.numAtRisk).filter((x) => x != null);
      if (!aff.length) continue;
      const ar = risk.length ? Math.max(...risk) : (g.otherNumAtRisk ?? g.seriousNumAtRisk ?? null); if (ar == null) continue;
      const k = c === "DRUG" ? "drug" : "placebo"; t[`${k}_groups`]++; t[`${k}_affected`] += Math.max(...aff); t[`${k}_at_risk`] += ar;
    }
    const eligible = !!(s.hasResults && test.length && t.drug_groups && t.placebo_groups);
    ok(rec.tests[rule].eligible === eligible, `A ${rec.nct}: eligible ${rule}`);
    if (!eligible) continue;
    derived.elig[rule].push(rec.nct);
    ok(same(rec.tests[rule].counts, t), `A ${rec.nct}: counts ${rule}`);
    const f = fisherRec(t.drug_affected, t.drug_at_risk, t.placebo_affected, t.placebo_at_risk);
    ok(close(rec.tests[rule].fisher.one_sided_greater, f.g) && close(rec.tests[rule].fisher.two_sided, f.t), `A ${rec.nct}: fisher ${rule}`);
    const P = pools[rule]; P.a += t.drug_affected; P.n1 += t.drug_at_risk; P.c += t.placebo_affected; P.n2 += t.placebo_at_risk; P.k++;
  }
}
ok(d.A.studies_with_results === derived.results, "A: studies_with_results");
ok(same(d.A.studies_with_akathisia_outcome, derived.outcome), "A: outcome list");
ok(same(d.A.studies_with_ae_match, derived.aeMatch), "A: ae match list");
ok(same(d.A.studies_with_test_term, derived.testTerm), "A: test term list");
ok(d.A.studies_results_no_test_term === derived.resNoTerm, "A: results without test term");
for (const rule of ["A", "B"]) {
  const T = d.A.tests[rule], P = pools[rule];
  ok(same(T.eligible_for_test, derived.elig[rule]), `A: eligible list ${rule}`);
  ok(T.number_of_tests === (P.k ? P.k + 1 : 0), `A: number_of_tests ${rule}`);
  if (!P.k) { ok(T.reading === "INSUFFICIENT" && T.pooled === null, `A: reading ${rule}`); continue; }
  ok(same([T.pooled.drug_affected, T.pooled.drug_at_risk, T.pooled.placebo_affected, T.pooled.placebo_at_risk], [P.a, P.n1, P.c, P.n2]), `A: pooled counts ${rule}`);
  const f = fisherRec(P.a, P.n1, P.c, P.n2);
  ok(close(T.pooled.one_sided_greater, f.g) && close(T.pooled.two_sided, f.t), `A: pooled fisher ${rule}`);
  const reading = P.a / P.n1 > P.c / P.n2 ? (f.g < 0.05 ? "CONSISTENT" : "DIRECTION_ONLY") : "NOT_CONSISTENT";
  ok(T.reading === reading, `A: reading ${rule}`);
  ok(close(T.bonferroni_threshold, 0.05 / (P.k + 1)), `A: bonferroni ${rule}`);
}
// labels: every sentence verbatim inside the named field of the named label; recount
const LABEL_RE = /akathisia|restless/i;
let labelCount = 0;
for (const r of d.requests.filter((x) => x.host === "api.fda.gov")) {
  const j = jsonOf(r.cache_key);
  for (const res of j.results || []) {
    const seen = new Set();
    for (const [field, v] of Object.entries(res)) {
      if (field === "openfda") continue;
      const texts = Array.isArray(v) ? v.filter((x) => typeof x === "string") : typeof v === "string" ? [v] : [];
      for (const t of texts) for (const sent of t.split(/(?<=[.!?])\s+/)) if (LABEL_RE.test(sent) && !seen.has(field + "\u0000" + sent)) { seen.add(field + "\u0000" + sent); labelCount++; }
    }
  }
}
const labelRows = d.A.labels.filter((l) => !l.none);
ok(labelRows.length === labelCount, `A: label sentence count ${labelRows.length} vs ${labelCount}`);
for (const l of labelRows) {
  const res = (jsonOf(l.cache_key).results || []).find((x) => x.set_id === l.set_id && x.version === l.version);
  const v = res?.[l.field]; const text = Array.isArray(v) ? v.join("\n") : String(v ?? "");
  ok(!!res && text.includes(l.sentence) && LABEL_RE.test(l.sentence), `A: label sentence not verbatim (${l.set_id} ${l.field})`);
}

// 3. Question B
const B = d.B, recRaw = jsonOf(B.record.cache_key);
checkFacts(B.record, recRaw, "B NCT00693472");
ok(same(B.record.references, (recRaw.protocolSection.referencesModule?.references || []).map((r) => ({ pmid: r.pmid ?? null, type: r.type ?? null, citation: r.citation ?? null }))), "B: references");
const a2a = studiesFromPages(B.a2a_registry_search.pages);
ok(same(B.a2a_registry_search.studies.map((s) => s.nct), a2a.map(nctOf)), "B: A2A search ncts");
B.a2a_registry_search.studies.forEach((s, i) => a2a[i] && checkFacts(s, a2a[i], `B search ${s.nct}`));
const withRes = a2a.filter((s) => s.hasResults).map(nctOf).sort();
ok(same(B.posted_results_addendum.studies.map((s) => s.nct), withRes), "B-desc: study set");
for (const r of B.posted_results_addendum.studies) {
  const s = a2a.find((x) => nctOf(x) === r.nct), body = bodyOf(r.cache_key), rs = s.resultsSection;
  ok((rs.moreInfoModule?.limitationsAndCaveats?.description ?? null) === r.limitations_and_caveats, `B-desc ${r.nct}: limitations`);
  const oms = rs.outcomeMeasuresModule?.outcomeMeasures || [];
  ok(oms.length === r.outcome_measures.length, `B-desc ${r.nct}: outcome count`);
  r.outcome_measures.forEach((o, i) => {
    ok(o.title === oms[i]?.title && body.includes(JSON.stringify(o.title).slice(1, -1)), `B-desc ${r.nct}: outcome title`);
    const vals = (oms[i]?.classes || []).flatMap((cl) => (cl.categories || []).flatMap((c) => (c.measurements || []).map((m) => [m.groupId, m.value ?? null, m.spread ?? null])));
    ok(same(o.measurements.map((m) => [m.group, m.value, m.spread]), vals), `B-desc ${r.nct}: measurements ${o.title}`);
    const den = (oms[i]?.denoms || []).flatMap((x) => (x.counts || []).map((c) => [c.groupId, c.value]));
    ok(same(o.denoms.map((x) => [x.group, x.value]), den), `B-desc ${r.nct}: denoms`);
  });
  const ae = rs.adverseEventsModule || {};
  const rows = [...(ae.seriousEvents || []), ...(ae.otherEvents || [])].filter((e) => AE_RE.test(e.term || ""));
  ok(same(r.ae_rows.map((e) => [e.term, e.stats.map((x) => [x.group, x.affected, x.at_risk])]), rows.map((e) => [e.term, (e.stats || []).map((x) => [x.groupId, x.numAffected ?? null, x.numAtRisk ?? null])])), `B-desc ${r.nct}: AE rows`);
}
for (const p of B.pubmed) {
  const j = jsonOf(p.cache_key);
  ok(p.count === Number(j.esearchresult.count) && same(p.ids, j.esearchresult.idlist), `B: pubmed ${p.query}`);
}
const pm = [...new Set(B.pubmed.flatMap((p) => p.ids))].sort((a, b) => a - b);
ok(same(B.pubmed_summaries.map((s) => s.pmid), pm), "B: pubmed summary set");
for (const s of B.pubmed_summaries) ok(jsonOf(s.cache_key).result?.[s.pmid]?.title === s.title, `B: pubmed title ${s.pmid}`);
for (const e of B.europe_pmc) {
  const j = jsonOf(e.cache_key);
  ok(e.hit_count === j.hitCount && e.results.length === (j.resultList?.result || []).length, `B: europe pmc ${e.query}`);
}
ok(B.searches_run === B.pubmed.length + B.europe_pmc.length, "B: searches_run");

// 4. Question C
const cs = studiesFromPages(d.C.pages);
const cN = cs.map(nctOf).sort();
ok(same(d.C.studies.map((s) => s.nct), cN) && d.C.total === cN.length, "C: study set");
for (const rec of d.C.studies) { const s = cs.find((x) => nctOf(x) === rec.nct); checkFacts(rec, s, `C ${rec.nct}`);
  ok(rec.akathisia_verbatim_in_conditions === (s.protocolSection.conditionsModule?.conditions || []).some((c) => /akathisia/i.test(c)), `C ${rec.nct}: verbatim flag`); }
ok(d.C.verbatim_condition === d.C.studies.filter((s) => s.akathisia_verbatim_in_conditions).length, "C: verbatim count");
ok(d.C.with_results === cs.filter((s) => s.hasResults).length, "C: with_results");
const sc = {}; for (const s of cs) { const k = s.protocolSection.statusModule.overallStatus; sc[k] = (sc[k] || 0) + 1; }
ok(same(Object.keys(sc).sort().map((k) => [k, sc[k]]), Object.keys(d.C.status_counts).sort().map((k) => [k, d.C.status_counts[k]])), "C: status counts");
ok(same(d.C.persistent_recheck.ncts, studiesFromPages(d.C.persistent_recheck.pages).map(nctOf).sort()), "C: persistent recheck");

if (fails) { console.error(problems.join("\n")); console.error(`ARCHAEOLOGY-VERIFY: FAIL (${fails}/${checks} checks failed)`); process.exit(1); }
console.log(`ARCHAEOLOGY-VERIFY: OK (${checks} checks; A ${d.A.studies_found} studies, ${labelRows.length} label sentences; B ${B.posted_results_addendum.studies.length} posted-results records; C ${d.C.total} studies)`);
