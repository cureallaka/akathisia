// build_ledger.mjs -- T2 steps 2-4: the KarXT-style repurposing ledger.
// Rules are FIXED by repurposing/rules_v1.json (pre-registered, committed before the first
// request). This script only executes them.
//
// Network discipline (COMMON RULES rule 4): >= 1000 ms per host between requests, every response
// body cached on disk under the gitignored .cache/http/ keyed by sha256 of the FULL url (failures
// cached too), retry only on 429/5xx with exponential back-off, max 4 retries, per-host request
// counters enforced against the rules file's budgets. No email, no key, no identifier sent.
//
// Usage:
//   node repurposing/build_ledger.mjs --fetch          fetch (resumable; cache hits cost nothing)
//   node repurposing/build_ledger.mjs                  build ledger-v1.json + LEDGER.md from cache
//   node repurposing/build_ledger.mjs --check          exit 1 if either output is stale
// Outputs carry no wall-clock timestamp (rule 8): an unchanged rerun is byte-identical.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const ROOT = path.resolve(fileURLToPath(new URL(".", import.meta.url)), "..");
const CACHE = path.join(ROOT, ".cache/http");
const RULES = JSON.parse(fs.readFileSync(path.join(ROOT, "repurposing/rules_v1.json"), "utf8"));
const ARGS = new Set(process.argv.slice(2));
const FETCH = ARGS.has("--fetch");
const CHECK = ARGS.has("--check");

const UA = "akathisia-research-program/0.1"; // no email (COMMON RULES rule 4)
const GAP_MS = RULES.budgets.host_gap_ms;
const MAX_RETRIES = RULES.budgets.retries_max;
const BUDGET = { "rest.uniprot.org": RULES.budgets.uniprot_requests_max, "www.ebi.ac.uk": RULES.budgets.chembl_requests_max };
const used = { "rest.uniprot.org": 0, "www.ebi.ac.uk": 0 };
const lastHit = new Map();
const failures = [];
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

fs.mkdirSync(CACHE, { recursive: true });
const cachePath = (url) => path.join(CACHE, crypto.createHash("sha256").update(url).digest("hex") + ".json");

// Deterministic serialization with sorted keys (Appendix A).
function sortedStringify(v, indent = 2) {
  const norm = (x) => Array.isArray(x) ? x.map(norm)
    : (x && typeof x === "object" && x.constructor === Object)
      ? Object.fromEntries(Object.keys(x).sort().map((k) => [k, norm(x[k])])) : x;
  return JSON.stringify(norm(v), null, indent);
}

async function getJson(url) {
  const cp = cachePath(url);
  if (fs.existsSync(cp)) {
    const rec = JSON.parse(fs.readFileSync(cp, "utf8"));
    return rec.ok ? rec.body : null;
  }
  if (!FETCH) return undefined; // build phase never reaches the network
  const host = new URL(url).host;
  if (!(host in BUDGET)) throw new Error("host not in the allowed budget list: " + host);
  if (used[host] >= BUDGET[host]) throw new Error("request budget exhausted for " + host);
  for (let attempt = 0; ; attempt++) {
    const prev = lastHit.get(host) ?? 0;
    const wait = prev + GAP_MS - Date.now();
    if (wait > 0) await sleep(wait);
    lastHit.set(host, Date.now());
    used[host]++;
    let status = 0, body = null, err = null;
    try {
      const res = await fetch(url, { headers: { "User-Agent": UA, Accept: "application/json" } });
      status = res.status;
      if (res.ok) body = await res.json();
      else await res.text();
    } catch (e) { err = String(e.message ?? e); }
    if (body !== null) {
      fs.writeFileSync(cp, JSON.stringify({ url, status, ok: true, body }));
      return body;
    }
    const retryable = status === 429 || (status >= 500 && status < 600) || err !== null;
    if (retryable && attempt < MAX_RETRIES && used[host] < BUDGET[host]) {
      await sleep(GAP_MS * Math.pow(2, attempt));
      continue;
    }
    fs.writeFileSync(cp, JSON.stringify({ url, status, ok: false, error: err }));
    failures.push({ url, status, error: err });
    return null;
  }
}

// ---------------------------------------------------------------------------
// CNS MPO (rules_v1.json cns_mpo): six desirability components, linear between break-points.
// ---------------------------------------------------------------------------
const clamp01 = (x) => Math.max(0, Math.min(1, x));
const lerpDown = (v, one, zero) => v <= one ? 1 : v >= zero ? 0 : clamp01((zero - v) / (zero - one));
function psaScore(v) {
  if (v >= 40 && v <= 90) return 1;
  if (v <= 20 || v >= 120) return 0;
  return v < 40 ? clamp01((v - 20) / 20) : clamp01((120 - v) / 30);
}
// Second registration (rules_v1.json cns_likeness_4c): four components the ChEMBL API still returns.
function cnsLikeness4c(props) {
  if (!props) return { score: null, components: null, missing: ["molecule_properties"] };
  const num = (k) => { const v = props[k]; if (v === null || v === undefined || v === "") return null;
    const n = Number(v); return Number.isFinite(n) ? n : null; };
  const raw = { alogp: num("alogp"), mw_freebase: num("mw_freebase"), psa: num("psa"), hbd: num("hbd") };
  const missing = Object.entries(raw).filter(([, v]) => v === null).map(([k]) => k);
  if (missing.length) return { score: null, components: null, missing };
  const comp = { alogp: lerpDown(raw.alogp, 3, 5), mw_freebase: lerpDown(raw.mw_freebase, 360, 500),
    psa: psaScore(raw.psa), hbd: lerpDown(raw.hbd, 0.5, 3.5) };
  return { score: +Object.values(comp).reduce((a, b) => a + b, 0).toFixed(3),
    components: Object.fromEntries(Object.entries(comp).map(([k, v]) => [k, +v.toFixed(3)])), values: raw, missing: [] };
}

function cnsMpo(props) {
  if (!props) return { score: null, components: null };
  const num = (k) => { const v = props[k]; if (v === null || v === undefined || v === "") return null;
    const n = Number(v); return Number.isFinite(n) ? n : null; };
  const raw = { cx_logp: num("cx_logp"), cx_logd: num("cx_logd"), mw_freebase: num("mw_freebase"),
    psa: num("psa"), hbd: num("hbd"), cx_most_bpka: num("cx_most_bpka") };
  if (Object.values(raw).some((v) => v === null)) return { score: null, components: null, missing: Object.entries(raw).filter(([, v]) => v === null).map(([k]) => k) };
  const comp = {
    cx_logp: lerpDown(raw.cx_logp, 3, 5), cx_logd: lerpDown(raw.cx_logd, 2, 4),
    mw_freebase: lerpDown(raw.mw_freebase, 360, 500), psa: psaScore(raw.psa),
    hbd: lerpDown(raw.hbd, 0.5, 3.5), cx_most_bpka: lerpDown(raw.cx_most_bpka, 8, 10),
  };
  const score = +Object.values(comp).reduce((a, b) => a + b, 0).toFixed(3);
  return { score, components: Object.fromEntries(Object.entries(comp).map(([k, v]) => [k, +v.toFixed(3)])), values: raw };
}

// Direction classification. The match map is pre-registered; these two action classes split the
// rest into `opposite` (the other class) and `other` (neither class).
const AGONIST_SET = new Set(["AGONIST", "PARTIAL AGONIST", "POSITIVE ALLOSTERIC MODULATOR", "OPENER", "ACTIVATOR"]);
const ANTAGONIST_SET = new Set(["ANTAGONIST", "INVERSE AGONIST", "NEGATIVE ALLOSTERIC MODULATOR", "BLOCKER", "INHIBITOR"]);
function directionMatch(proposed, actionType) {
  const at = (actionType ?? "").toUpperCase();
  const mapped = proposed.filter((d) => Object.hasOwn(RULES.direction_map, d));
  if (mapped.length === 0) return "unmapped";
  if (mapped.some((d) => RULES.direction_map[d].includes(at))) return "match";
  const proposedClasses = new Set(mapped.map((d) => AGONIST_SET.has(RULES.direction_map[d][0]) ? "agonist" : "antagonist"));
  const atClass = AGONIST_SET.has(at) ? "agonist" : ANTAGONIST_SET.has(at) ? "antagonist" : null;
  if (atClass && [...proposedClasses].every((c) => c !== atClass)) return "opposite";
  return "other";
}

// ---------------------------------------------------------------------------
const CHEMBL = "https://www.ebi.ac.uk/chembl/api/data";
const UNIPROT = "https://rest.uniprot.org/uniprotkb/search";

async function resolveTargets() {
  const resolved = [];
  const unresolved = [];
  for (const t of RULES.targets) {
    const uurl = `${UNIPROT}?query=gene_exact:${t.symbol}+AND+organism_id:9606+AND+reviewed:true&fields=accession,gene_primary&format=json`;
    const u = await getJson(uurl);
    if (u === undefined) { unresolved.push({ symbol: t.symbol, reason: "not fetched yet (run --fetch)" }); continue; }
    const hits = u?.results ?? [];
    const exact = hits.filter((h) => (h.genes ?? []).some((g) => g.geneName?.value === t.symbol));
    const pick = (exact.length ? exact : hits).map((h) => h.primaryAccession).filter(Boolean).sort()[0];
    if (!pick) { unresolved.push({ symbol: t.symbol, reason: "no reviewed human UniProt entry for gene_exact" }); continue; }
    const turl = `${CHEMBL}/target.json?target_components__accession=${pick}&target_type=SINGLE%20PROTEIN`;
    const tr = await getJson(turl);
    if (tr === undefined) { unresolved.push({ symbol: t.symbol, uniprot: pick, reason: "not fetched yet (run --fetch)" }); continue; }
    const tchembls = (tr?.targets ?? []).map((x) => x.target_chembl_id).filter(Boolean).sort();
    if (!tchembls.length) { unresolved.push({ symbol: t.symbol, uniprot: pick, reason: "no SINGLE PROTEIN ChEMBL target for this accession" }); continue; }
    resolved.push({ ...t, uniprot: pick, target_chembl_ids: tchembls });
  }
  return { resolved, unresolved };
}

async function fetchMechanisms(resolved) {
  const mechs = [];
  for (const t of resolved) {
    for (const tc of t.target_chembl_ids) {
      const m = await getJson(`${CHEMBL}/mechanism.json?target_chembl_id=${tc}&limit=1000`);
      if (!m) continue;
      for (const r of m.mechanisms ?? []) mechs.push({ target: t, target_chembl_id: tc, mech: r });
    }
  }
  return mechs;
}

async function fetchMolecules(ids) {
  const out = new Map();
  const list = [...ids].sort();
  for (let i = 0; i < list.length; i += 50) {
    const batch = list.slice(i, i + 50);
    const m = await getJson(`${CHEMBL}/molecule.json?molecule_chembl_id__in=${batch.join(",")}&limit=50`);
    if (!m) continue;
    for (const mol of m.molecules ?? []) out.set(mol.molecule_chembl_id, mol);
  }
  return out;
}

// Corpus four-class join: exact key match only (rules_v1.json corpus_join_rule).
function loadCorpus() {
  const agg = path.resolve(ROOT, process.env.AKA_CUREALLAKA_DIR ?? "../..", "data/processed/aggregates/interventions.json");
  if (!fs.existsSync(agg)) return null;
  const j = JSON.parse(fs.readFileSync(agg, "utf8"));
  const m = new Map();
  for (const row of j.rows ?? []) if (typeof row.key === "string") m.set(row.key, row);
  return m;
}
function fourClass(corpus, label) {
  if (!corpus || !label) return "unmapped";
  const row = corpus.get(label.toLowerCase()); // exact key match only (rules_v1.json corpus_join_rule)
  if (!row) return "unmapped";
  const four = ["positive", "negative", "neutral", "indeterminate"];
  if (four.some((k) => typeof row[k] !== "number")) return "unmapped";
  return { positive: row.positive, negative: row.negative, neutral: row.neutral,
    indeterminate: row.indeterminate, named_users: row.named_users ?? null,
    power: row.power ?? null, lane: "self-reported corpus counts, hypothesis lane, never evidence of effect" };
}

async function main() {
  const { resolved, unresolved } = await resolveTargets();
  const mechs = await fetchMechanisms(resolved);
  const mols = await fetchMolecules(new Set(mechs.map((m) => m.mech.molecule_chembl_id).filter(Boolean)));
  const corpus = loadCorpus();
  // T3: FAERS akathisia disproportionality, produced by repurposing/faers_signal.mjs through
  // cureallaka's resolver. Absent file = no FAERS column; rows then carry no faers_akathisia key.
  // At the fold-in (2026-09-28) the 50-compound faers-v1.json was held back in akafp: the column
  // folds in only once complete and suspect-role restricted (maintainer rulings 2.1/2.5, review A2).
  const faersPath = path.join(ROOT, "repurposing/faers-v1.json");
  const faers = fs.existsSync(faersPath) ? JSON.parse(fs.readFileSync(faersPath, "utf8")).results : null;

  // One row per (target, molecule, action_type).
  const rows = [];
  for (const { target, target_chembl_id, mech } of mechs) {
    if (!mech.mec_id || !mech.molecule_chembl_id) continue;
    const mol = mols.get(mech.molecule_chembl_id);
    const label = mol?.pref_name ?? mech.molecule_chembl_id;
    const mpo = cnsMpo(mol?.molecule_properties);
    const lik = cnsLikeness4c(mol?.molecule_properties);
    const phase = mol?.max_phase === null || mol?.max_phase === undefined ? null : Number(mol.max_phase);
    rows.push({
      target_symbol: target.symbol, uniprot: target.uniprot, target_chembl_id,
      molecule_chembl_id: mech.molecule_chembl_id, compound_label: label,
      action_type: mech.action_type ?? null, mechanism_of_action: mech.mechanism_of_action ?? null,
      mec_id: mech.mec_id,
      max_phase: phase, first_approval: mol?.first_approval ?? null,
      molecule_type: mol?.molecule_type ?? null,
      cns_mpo: mpo.score, cns_mpo_components: mpo.components, cns_mpo_missing: mpo.missing ?? null,
      cns_likeness_4c: lik.score, cns_likeness_4c_components: lik.components,
      cns_likeness_4c_values: lik.values ?? null, cns_likeness_4c_missing: lik.missing,
      direction_match: directionMatch(target.proposed_directions, mech.action_type),
      proposed_directions: target.proposed_directions,
      akapath_slugs: target.akapath_slugs, wp1_axis: target.wp1_axis,
      corpus_all_strata: fourClass(corpus, label),
      ...(faers && Object.hasOwn(faers, label.toLowerCase()) ? { faers_akathisia: faers[label.toLowerCase()] } : {}),
    });
  }
  // dedupe on (target_chembl_id, molecule_chembl_id, action_type)
  const seen = new Set();
  const deduped = rows.filter((r) => {
    const k = [r.target_chembl_id, r.molecule_chembl_id, r.action_type].join("|");
    if (seen.has(k)) return false; seen.add(k); return true;
  });

  // Peripheral-partner candidates (the KarXT shape), per target.
  const byTarget = new Map();
  for (const r of deduped) { if (!byTarget.has(r.target_symbol)) byTarget.set(r.target_symbol, []); byTarget.get(r.target_symbol).push(r); }
  const T = RULES.cns_likeness_4c.peripheral_partner_thresholds;
  for (const [, rs] of byTarget) {
    const anchor = rs.filter((r) => r.direction_match === "match" && r.cns_likeness_4c !== null && r.cns_likeness_4c >= T.central_at_or_above);
    const partners = anchor.length
      ? rs.filter((r) => r.direction_match === "opposite" && r.max_phase === 4 && r.cns_likeness_4c !== null && r.cns_likeness_4c < T.peripheral_below)
          .map((r) => ({ molecule_chembl_id: r.molecule_chembl_id, compound_label: r.compound_label,
            action_type: r.action_type, cns_likeness_4c: r.cns_likeness_4c, mec_id: r.mec_id }))
          .sort((a, b) => a.compound_label.localeCompare(b.compound_label))
      : [];
    for (const r of rs) r.peripheral_partner_candidates = partners;
  }
  deduped.sort((a, b) => a.target_symbol.localeCompare(b.target_symbol)
    || a.compound_label.localeCompare(b.compound_label) || (a.action_type ?? "").localeCompare(b.action_type ?? "")
    || a.mec_id - b.mec_id);

  const counts = {
    targets_registered: RULES.targets.length,
    targets_resolved: resolved.length,
    targets_unresolved: unresolved.length,
    rows: deduped.length,
    rows_match: deduped.filter((r) => r.direction_match === "match").length,
    rows_opposite: deduped.filter((r) => r.direction_match === "opposite").length,
    rows_other: deduped.filter((r) => r.direction_match === "other").length,
    rows_unmapped: deduped.filter((r) => r.direction_match === "unmapped").length,
    rows_with_cns_mpo: deduped.filter((r) => r.cns_mpo !== null).length,
    rows_with_cns_likeness_4c: deduped.filter((r) => r.cns_likeness_4c !== null).length,
    rows_corpus_mapped: deduped.filter((r) => r.corpus_all_strata !== "unmapped").length,
    rows_with_faers: deduped.filter((r) => r.faers_akathisia).length,
    rows_faers_evans_signal: deduped.filter((r) => r.faers_akathisia?.signal_of_disproportionate_reporting === true).length,
    targets_with_rows: byTarget.size,
    targets_with_peripheral_partner_candidates: [...byTarget.values()].filter((rs) => rs[0]?.peripheral_partner_candidates?.length).length,
    requests_used: { ...used },
    tool_failures: failures.length,
  };

  const ledger = {
    schema: "akafp-repurposing-ledger/v1",
    registration_id: RULES.registration_id,
    rules_file: "repurposing/rules_v1.json",
    banner: BANNER,
    epistemic: "INFERRED (mechanism records) — hypothesis lane; tier capped by source_class (ChEMBL curated mechanism = resolvable identifier, not outcome evidence)",
    counts, targets_unresolved: unresolved, tool_failures: failures, rows: deduped,
  };
  fs.writeFileSync(path.join(ROOT, "repurposing/ledger-v1.json"), sortedStringify(ledger) + "\n");
  fs.writeFileSync(path.join(ROOT, "repurposing/LEDGER.md"), renderMd(ledger, byTarget));
  console.log(JSON.stringify(counts, null, 2));
  if (failures.length) console.log("tool failures: " + failures.length);
}

const BANNER = "Hypothesis-generation. A row says only that a compound acts at a target named by the program's hypotheses, grounded by a ChEMBL mechanism record. No row is a treatment suggestion; nothing is ranked; corpus counts are self-reported, hypothesis-lane and never evidence of effect. Akathisia carries a documented association with suicidality.";

// One cell for the FAERS column. The full record -- counts, ROR, 95% CI, PRR, the Evans flag and
// the resolver's caveat verbatim -- lives on the row in ledger-v1.json.
function faersCell(r) {
  const f = r.faers_akathisia;
  if (!f) return "not queried";
  if (!f.ok) return "no result: " + (f.reason ?? "").slice(0, 80);
  if (f.a === 0) return "0 co-reports (absence of reports, not of effect)";
  return `ROR ${f.ror} [${f.ror_95ci?.[0]}–${f.ror_95ci?.[1]}], a=${f.counts?.a}`
    + (f.signal_of_disproportionate_reporting ? ", Evans flag" : ", no Evans flag");
}

function renderMd(ledger, byTarget) {
  const L = [];
  L.push("# Repurposing ledger v1 — targets the program's persistent-priority hypotheses name");
  L.push("");
  L.push("> " + BANNER);
  L.push("");
  L.push("Generated by `repurposing/build_ledger.mjs` from `repurposing/ledger-v1.json`; never hand-edited");
  L.push("(`node repurposing/build_ledger.mjs --check` exits non-zero when this file is stale). Rules were");
  L.push("pre-registered in `repurposing/rules_v1.json` before the first request. `direction_match` compares");
  L.push("ChEMBL's `action_type` with the direction akapath's records propose for that target. The pre-registered");
  L.push("six-component CNS MPO (Wager et al. 2010) is `null` for every row: ChEMBL no longer returns `cx_logp`,");
  L.push("`cx_logd` or `cx_most_bpka`, and no property is ever imputed. The column below is a separately");
  L.push("registered four-component CNS-likeness score (`akafp-T2-cns-likeness-4c-v1`, range 0–4, `alogp` standing");
  L.push("in for cLogP) — a physicochemical desirability score, **not** a measurement of brain penetration.");
  L.push("`peripheral_partner_candidates` is the mechanical KarXT shape: same target, opposite action, approved,");
  L.push("CNS-likeness below the scaled peripheral threshold. Rows are sorted by compound label — the order");
  L.push("carries no meaning.");
  L.push("");
  const c = ledger.counts;
  L.push("| Count | Value |");
  L.push("|---|---|");
  for (const k of Object.keys(c).sort()) if (typeof c[k] === "number") L.push(`| ${k} | ${c[k]} |`);
  L.push("");
  for (const symbol of [...byTarget.keys()].sort()) {
    const rs = byTarget.get(symbol);
    const t = RULES.targets.find((x) => x.symbol === symbol);
    L.push(`## ${symbol}`);
    L.push("");
    L.push(`UniProt \`${rs[0].uniprot}\` · ChEMBL target(s) \`${[...new Set(rs.map((r) => r.target_chembl_id))].sort().join(", ")}\``
      + ` · proposed direction(s) \`${(t?.proposed_directions ?? []).join(", ") || "none"}\``
      + ` · WP-1 axis \`${t?.wp1_axis ?? "none"}\``
      + ` · akapath records ${Object.keys(t?.akapath_slugs ?? {}).length}`);
    L.push("");
    const partners = rs[0].peripheral_partner_candidates ?? [];
    if (partners.length) {
      L.push(`Peripheral-partner candidates (same target, opposite action, approved, CNS-likeness 4c < 2): `
        + partners.map((p) => `${p.compound_label} (\`${p.molecule_chembl_id}\`, ${p.action_type}, 4c ${p.cns_likeness_4c})`).join("; "));
      L.push("");
    }
    L.push("| Compound | ChEMBL | Action | Direction | CNS-likeness (4c) | Max phase | First approval | Mechanism (verbatim) | mec_id | Corpus four-class (all strata) | FAERS akathisia |");
    L.push("|---|---|---|---|---|---|---|---|---|---|---|");
    for (const r of rs) {
      const cc = r.corpus_all_strata === "unmapped" ? "unmapped"
        : `+${r.corpus_all_strata.positive} / −${r.corpus_all_strata.negative} / =${r.corpus_all_strata.neutral} / ?${r.corpus_all_strata.indeterminate}`;
      L.push(`| ${r.compound_label} | \`${r.molecule_chembl_id}\` | ${r.action_type ?? ""} | ${r.direction_match} | `
        + `${r.cns_likeness_4c ?? ""} | ${r.max_phase ?? ""} | ${r.first_approval ?? ""} | ${(r.mechanism_of_action ?? "").replace(/\|/g, "\\|")} | ${r.mec_id} | ${cc} | ${faersCell(r)} |`);
    }
    L.push("");
  }
  if (ledger.targets_unresolved.length) {
    L.push("## Targets with no ledger rows");
    L.push("");
    L.push("| Symbol | UniProt | Reason |");
    L.push("|---|---|---|");
    for (const u of ledger.targets_unresolved) L.push(`| ${u.symbol} | ${u.uniprot ?? ""} | ${u.reason} |`);
    L.push("");
  }
  return L.join("\n") + "\n";
}

if (CHECK) {
  const before = ["repurposing/ledger-v1.json", "repurposing/LEDGER.md"]
    .map((p) => fs.existsSync(path.join(ROOT, p)) ? fs.readFileSync(path.join(ROOT, p)) : null);
  await main();
  const after = ["repurposing/ledger-v1.json", "repurposing/LEDGER.md"].map((p) => fs.readFileSync(path.join(ROOT, p)));
  const stale = before.some((b, i) => b === null || !b.equals(after[i]));
  console.log(stale ? "STALE" : "up to date");
  process.exit(stale ? 1 : 0);
} else {
  await main();
}
