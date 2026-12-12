// Claim-support check for the akathisia records — does each cited abstract state what the record says?
// ZERO OpenEvidence asks, zero network: abstracts come from cite-cache.json, id repairs from
// citations-akathisia-v2.json. Judging is done by independent model seats (see JUDGE.md in the run dir);
// this tool only prepares their inputs and merges their outputs. Banked records are never modified.
//
//   node pathways/tools/claim-support.mjs packets                       → <run>/packets.json
//   node pathways/tools/claim-support.mjs batches --sections state_finding --per 42 --prefix t1
//                                                                        → <run>/batches/t1-NN.json (+ packets.json)
//   node pathways/tools/claim-support.mjs merge                          → <run>/claim-support.json
//                                                                          + claim-support-data.js (page payload)
// Options: --run <dir relative to pathways/> (default audit/claim-support-2026-10-16)
//          --states withdrawal,chronic_persistent (packets/batches)
// Seat outputs live in <run>/seats/<SEAT>/<batch>.json; <run>/seats/ABSTENTIONS.json lists batches a seat
// could not judge (e.g. a content-filter stop — recorded, never retried or reworded).
// Verified by pathways/tools/test-claim-support.mjs (part of check-project.mjs).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

export const PW = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const ROOT = path.resolve(PW, "..");
export const DEFAULT_RUN = "audit/claim-support-2026-10-16";
export const DEFAULT_STATES = ["withdrawal", "chronic_persistent"];
export const LEVELS = ["unrelated", "contradicts", "silent", "partly", "supports"];
export const FLAGS = ["agent", "phenotype", "state", "species", "numbers", "overreach"];
export const SECTIONS = ["state_finding", "mechanism", "eps_inventory"];
const rank = s => LEVELS.indexOf(s);
const readJSON = f => JSON.parse(fs.readFileSync(f, "utf8"));
const writeJSON = (f, v) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, JSON.stringify(v, null, 1) + "\n"); };
export const ent = s => (s || "").replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
  .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(+d)).replace(/&lt;/g, "<").replace(/&gt;/g, ">")
  .replace(/&quot;/g, '"').replace(/&apos;/g, "'").replace(/&amp;/g, "&");

// ---------- packets: one per claim in the chosen states, with each citation's checkability ----------
export function buildPackets({ states = DEFAULT_STATES, withAbstract = false } = {}) {
  const want = new Set(states);
  const cache = readJSON(path.join(PW, "cite-cache.json"));
  const audit = readJSON(path.join(PW, "citations-akathisia-v2.json")).audits;
  const uses = (item, key, rec) => (rec.citations || []).map((c, n) => {
    const a = audit[item]?.[key]?.[n] || {};
    const id = a.id || c.id || null;
    const hit = id && id.startsWith("PMID:") ? cache[id] : null;
    const kind = a.status === "label" ? "label"
      : !id || a.status === "not_found" || a.status === "mismatch" ? "unresolved"
      : hit && hit.ok && hit.abstract ? "abstract" : "no_abstract";
    const u = { n, kind, check_status: a.status || null, id, claimed_title: c.title || null, claimed_year: c.year ?? null,
      title: ent(hit?.title || a.title || "") || null, journal: hit?.journal || a.journal || null, year: hit?.year || a.year || null };
    if (withAbstract && kind === "abstract") u.abstract = ent(hit.abstract);
    return u;
  });
  const list = [];
  for (const f of fs.readdirSync(path.join(PW, "akathisia")).filter(f => f.endsWith(".json")).sort()) {
    const item = f.slice(0, -5);
    const r = readJSON(path.join(PW, "akathisia", f));
    const base = { item, compound: r.compound, schema: r.akathisia_version };
    for (const st of want) (r.states?.[st]?.findings || []).forEach((fi, i) => {
      const key = `ak~states.${st}.findings[${i}]`;
      list.push({ ...base, pid: `${item}|${key}`, key, section: "state_finding", state: st, evidence_status: r.states[st].evidence_status,
        claim: fi.finding, context: fi.context || null, grade: fi.grade, inferred: !!fi.inferred, cites: uses(item, key, fi) });
    });
    (r.mechanisms || []).forEach((m, i) => {
      const hit = (m.states || []).filter(x => want.has(x)); if (!hit.length) return;
      const key = `ak~mechanisms[${i}]`;
      list.push({ ...base, pid: `${item}|${key}`, key, section: "mechanism", state: hit.join("+"), evidence_status: null,
        claim: m.chain, context: null, grade: m.grade, inferred: !!m.inferred, cites: uses(item, key, m) });
    });
    (r.eps_inventory || []).forEach(e => {
      const hit = (e.states || []).filter(x => want.has(x)); if (!hit.length) return;
      const key = `ak~eps_inventory[${e.condition}]`;
      list.push({ ...base, pid: `${item}|${key}`, key, section: "eps_inventory", state: hit.join("+"), evidence_status: null,
        claim: `${e.condition}: ${e.what_is_documented}`, context: null, grade: e.grade, inferred: !!e.inferred, cites: uses(item, key, e) });
    });
  }
  return list;
}
export function packetsFile(list, states = DEFAULT_STATES) {
  const tally = {};
  for (const p of list) for (const c of p.cites) { const k = `${p.section}|${c.kind}`; tally[k] = (tally[k] || 0) + 1; }
  return { states: [...states], records: fs.readdirSync(path.join(PW, "akathisia")).filter(f => f.endsWith(".json")).length,
    packets: list.length, tally, list };
}

// ---------- pairs: judge inputs (claim + one cited abstract) ----------
export function makePairs(listWithAbstracts, sections) {
  const want = new Set(sections);
  const pairs = [];
  for (const p of listWithAbstracts) {
    if (!want.has(p.section)) continue;
    for (const c of p.cites) if (c.kind === "abstract") pairs.push({
      pair: `${p.pid}#${c.n}`, compound: p.compound, section: p.section, filed_under_state: p.state, claim: p.claim,
      claim_context: p.context ? Object.entries(p.context).filter(([, v]) => v).map(([k, v]) => `${k}: ${v}`).join("; ") || null : null,
      claim_grade: p.grade, cited_paper: { id: c.id, title: c.title, journal: c.journal, year: c.year, abstract: c.abstract } });
  }
  return pairs;
}

// ---------- merge: seat verdicts → per-pair reading → per-claim roll-up ----------
export function mergeRun(runDir) {
  const { list } = readJSON(path.join(runDir, "packets.json"));
  const seatDir = path.join(runDir, "seats"), bdir = path.join(runDir, "batches");
  const seats = fs.readdirSync(seatDir, { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name).sort();
  const abst = fs.existsSync(path.join(seatDir, "ABSTENTIONS.json")) ? readJSON(path.join(seatDir, "ABSTENTIONS.json")) : [];
  const batchOf = {}, batchSection = {};
  for (const f of fs.readdirSync(bdir).filter(f => f.endsWith(".json")).sort())
    for (const p of readJSON(path.join(bdir, f))) { batchOf[p.pair] = f.slice(0, -5); batchSection[p.section] = true; }
  const verdicts = {}, problems = [];
  for (const s of seats) for (const f of fs.readdirSync(path.join(seatDir, s)).filter(f => f.endsWith(".json")).sort()) {
    const batch = f.slice(0, -5);
    if (!fs.existsSync(path.join(bdir, f))) { problems.push(`${s}/${batch}: no such batch`); continue; }
    const want = readJSON(path.join(bdir, f)).map(p => p.pair), wantSet = new Set(want), seen = new Set();
    for (const v of readJSON(path.join(seatDir, s, f))) {
      if (!wantSet.has(v.pair)) { problems.push(`${s}/${batch}: unknown pair ${v.pair}`); continue; }
      if (seen.has(v.pair)) { problems.push(`${s}/${batch}: duplicate ${v.pair}`); continue; }
      if (rank(v.support) < 0) { problems.push(`${s}/${batch}: bad support "${v.support}" for ${v.pair}`); continue; }
      const bad = (v.flags || []).filter(x => !FLAGS.includes(x));
      if (bad.length) problems.push(`${s}/${batch}: unknown flags ${bad} for ${v.pair}`);
      seen.add(v.pair);
      (verdicts[v.pair] ||= {})[s] = { support: v.support, flags: (v.flags || []).filter(x => FLAGS.includes(x)),
        absence_part: !!v.absence_part, quote: String(v.quote || ""), note: String(v.note || "") };
    }
    for (const p of want) if (!seen.has(p)) problems.push(`${s}/${batch}: missing ${p}`);
  }
  if (problems.length) throw new Error(`${problems.length} seat-output problems:\n${problems.join("\n")}`);
  const abstained = (s, b) => abst.some(a => a.seat === s && a.batch === b);
  const sentTo = b => seats.filter(s => fs.existsSync(path.join(seatDir, s, b + ".json")) || abstained(s, b));

  const claims = list.map(p => {
    const cites = p.cites.map(c => {
      const pair = `${p.pid}#${c.n}`, out = { ...c };
      if (c.kind !== "abstract" || !batchOf[pair]) return out;
      out.batch = batchOf[pair];
      const v = verdicts[pair] || {};
      out.seats = Object.fromEntries(sentTo(out.batch).map(s => [s, v[s] || (abstained(s, out.batch) ? "abstained" : null)]));
      const judged = Object.keys(out.seats).filter(s => out.seats[s] && typeof out.seats[s] === "object");
      if (!judged.length) return out;
      const lv = judged.map(s => out.seats[s].support);
      out.single = judged.length === 1;
      out.agreed = !out.single && lv.every(x => x === lv[0]);
      out.level = lv.reduce((a, b) => (rank(b) < rank(a) ? b : a)); // conservative: the lower reading
      out.flags_all = FLAGS.filter(f => judged.every(s => out.seats[s].flags.includes(f)));
      out.flags_any = FLAGS.filter(f => judged.some(s => out.seats[s].flags.includes(f)));
      out.absence_part = judged.some(s => out.seats[s].absence_part);
      return out;
    });
    const j = cites.filter(c => c.level);
    const best = j.length ? j.reduce((a, c) => (rank(c.level) > rank(a.level) ? c : a)) : null;
    // check: judged | pending (sent, no verdict) | not_sent (has abstracts, section not batched) | not_checkable
    const check = j.length ? "judged" : cites.some(c => c.batch) ? "pending" : cites.some(c => c.kind === "abstract") ? "not_sent" : "not_checkable";
    return { pid: p.pid, item: p.item, compound: p.compound, schema: p.schema, section: p.section, state: p.state,
      evidence_status: p.evidence_status, claim: p.claim, context: p.context, grade: p.grade, inferred: p.inferred,
      check, judged: j.length > 0, level: best?.level || null, level_agreed: best ? !!best.agreed : null,
      single_seat: j.length > 0 && j.every(c => c.single),
      state_unshown: j.length > 0 && j.every(c => c.flags_all.includes("state")),
      contradicted: j.some(c => c.level === "contradicts"), absence_part: j.some(c => c.absence_part), cites };
  });
  const sum = filter => {
    const xs = claims.filter(filter), t = { claims: xs.length, judged: 0, not_checkable: 0, not_sent: 0, pending: 0,
      single_seat: 0, state_unshown: 0, contradicted: 0, absence_part: 0 };
    for (const l of LEVELS) t[l] = 0;
    for (const c of xs) {
      if (!c.judged) { t[c.check]++; continue; }
      t.judged++; t[c.level]++;
      if (c.single_seat) t.single_seat++; if (c.state_unshown) t.state_unshown++;
      if (c.contradicted) t.contradicted++; if (c.absence_part) t.absence_part++;
    }
    return t;
  };
  const agreement = { pairs: 0, two_seat: 0, agreed: 0, single_seat: 0, unjudged: 0, by_level: {} };
  for (const x of claims.flatMap(c => c.cites.filter(x => x.batch))) {
    agreement.pairs++;
    if (!x.level) { agreement.unjudged++; continue; }
    if (x.single) { agreement.single_seat++; continue; }
    agreement.two_seat++; if (x.agreed) agreement.agreed++;
    const k = seats.map(s => x.seats[s]?.support || "-").join(" / "); agreement.by_level[k] = (agreement.by_level[k] || 0) + 1;
  }
  const byState = section => Object.fromEntries(DEFAULT_STATES.map(s => [s, sum(c => c.section === section && c.state.split("+").includes(s))]));
  const summary = { seats, abstentions: abst, agreement,
    by_section: Object.fromEntries(SECTIONS.map(s => [s, sum(c => c.section === s)])),
    state_findings_by_state: byState("state_finding"),
    mechanisms_by_state: byState("mechanism") };
  const batched_sections = SECTIONS.filter(s => batchSection[s]);
  const outJson = { run: path.relative(PW, runDir).replace(/\\/g, "/"), batched_sections, summary, claims };
  const page = { ...outJson, claims: claims.filter(c => batched_sections.includes(c.section)) };
  return { outJson, page };
}
export const pagePayload = page => "window.CLAIM_SUPPORT = " + JSON.stringify(page) + ";\n";

// ---------- CLI ----------
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
  const RUN = path.join(PW, arg("run", DEFAULT_RUN));
  const states = arg("states", DEFAULT_STATES.join(",")).split(",");
  const cmd = process.argv[2];
  if (cmd === "packets" || cmd === "batches") {
    const pk = packetsFile(buildPackets({ states }), states);
    writeJSON(path.join(RUN, "packets.json"), pk);
    console.log(`packets: ${pk.packets} claims →`, path.relative(ROOT, path.join(RUN, "packets.json")), JSON.stringify(pk.tally));
    if (cmd === "batches") {
      const pairs = makePairs(buildPackets({ states, withAbstract: true }), arg("sections", "state_finding").split(","));
      const per = +arg("per", "42"), prefix = arg("prefix", "t1");
      const nb = Math.ceil(pairs.length / per), size = Math.ceil(pairs.length / nb);
      for (let b = 0; b < nb; b++) {
        const f = path.join(RUN, "batches", `${prefix}-${String(b + 1).padStart(2, "0")}.json`);
        writeJSON(f, pairs.slice(b * size, (b + 1) * size));
        console.log(path.relative(ROOT, f), Math.min(size, pairs.length - b * size), "pairs");
      }
    }
  } else if (cmd === "merge") {
    const { outJson, page } = mergeRun(RUN);
    writeJSON(path.join(RUN, "claim-support.json"), outJson);
    fs.writeFileSync(path.join(ROOT, "claim-support-data.js"), pagePayload(page));
    console.log(JSON.stringify(outJson.summary, null, 1));
  } else {
    console.error("usage: claim-support.mjs packets|batches|merge [--run dir] [--states a,b] [--sections ...] [--per n] [--prefix p]");
    process.exit(2);
  }
}
