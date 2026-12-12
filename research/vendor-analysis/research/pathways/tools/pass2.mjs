// Second pass over every item, in each item's own OpenEvidence thread (resumable via pass2-state.json):
//   t2  blind gap audit (AUDIT_PROMPT.txt) as a follow-up on the first-pass answer -> patches/<id>.t2.json
//   sweep  PubMed search by name/aliases/sequence for papers the graph does not cite (tools/sweep.mjs)
//   t3  literature turn (LITERATURE_PROMPT.txt) listing those papers, as a follow-up on the t2 answer
//       -> patches/<id>.t3.json; skipped when the sweep finds nothing uncited
// Patches never touch graphs/; tools/apply-patches.mjs merges them into graphs2/ for the viewer.
// usage: node tools/pass2.mjs [--only id,id] [--concurrency 8] [--gap 30] [--hour-budget 42]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { extractJson, normalize } from "./parse.mjs";
import { sweep, citedSet, graphText, turn3Prompt } from "./sweep.mjs";
import { HOME, ROOT } from "./pathways-root.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const ONLY = arg("only") ? arg("only").split(",") : null;
const CONC = +arg("concurrency", 8), GAP = +arg("gap", 30) * 1000, BUDGET = +arg("hour-budget", 42);
const MAX_ATTEMPTS = 2; // per turn; a truncated answer is kept if the retry is truncated too
const P = (...p) => path.join(ROOT, ...p);
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
for (const d of ["patches", "audit/raw", "audit/raw/old", "audit/sweeps"]) fs.mkdirSync(P(d), { recursive: true });

const items = readJson(P("items.json"), []);
const byId = new Map(items.map(it => [it.id, it]));
const base = readJson(P("state.json"), {});
const citeAudit = readJson(P("citations-audit.json"), {});
const AUDIT = fs.readFileSync(path.join(HOME, "AUDIT_PROMPT.txt"), "utf8");
const [LIT_HEAD, LIT_TAIL] = fs.readFileSync(path.join(HOME, "LITERATURE_PROMPT.txt"), "utf8").split("{{PAPERS}}");
const stateFile = P("pass2-state.json");
const S = readJson(stateFile, {});
const save = () => writeJson(stateFile, S);

const PENDING = new Set(["pending", "running"]);
const RETRY = new Set(["truncated", "parse_failed", "not_a_patch", "error"]);
function needs(id) {
  const s = S[id] ||= {};
  const turn = t => {
    const x = s[t];
    if (!x) return "ask";
    if (PENDING.has(x.status)) return "wait";
    if (RETRY.has(x.status) && (x.attempts || 0) < MAX_ATTEMPTS) return "ask";
    return x.status === "done" || x.status === "truncated" ? "ok" : "failed";
  };
  const t2 = turn("t2");
  if (t2 !== "ok") return t2 === "ask" ? "ask_t2" : t2;
  if (!s.sweep || (s.sweep.status === "error" && (s.sweep.attempts || 0) < 3)) return "sweep";
  if (s.sweep.status !== "done" || !s.sweep.listed?.length) return "finished"; // nothing uncited: no third turn
  const t3 = turn("t3");
  return t3 === "ok" ? "finished" : t3 === "ask" ? "ask_t3" : t3;
}

const isPatch = p => p && typeof p === "object" && (p.patch_version || ["add_nodes", "add_edges", "revise", "retract"].some(k => Array.isArray(p[k])));
const maxPid = p => Math.max(0, ...(p?.add_edges || []).map(e => +(/^p(\d+)$/.exec(e.id) || [])[1] || 0));

function finishTurn(id, turn, a) {
  const s = S[id][turn];
  const raw = P("audit/raw", `${id}.${turn}.md`);
  if (fs.existsSync(raw)) fs.renameSync(raw, P("audit/raw/old", `${id}.${turn}.${fs.statSync(raw).mtimeMs.toFixed(0)}.md`));
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw);
  else fs.writeFileSync(raw, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P("audit/raw", `${id}.${turn}.citations.json`));
  s.done_at = new Date().toISOString();
  try {
    const md = fs.readFileSync(raw, "utf8");
    const p = extractJson(md);
    if (!isPatch(p)) { s.status = "not_a_patch"; log(`${id} ${turn}: answer is not a patch`); return; }
    for (const k of ["add_nodes", "add_edges", "revise", "retract", "searched_not_found", "verdicts"]) if (!Array.isArray(p[k])) p[k] = [];
    p.add_edges = p.add_edges.filter(e => e.source || e.target || !e.note); // note-only pseudo-edges, as in graphs
    const fence = md.lastIndexOf("```");
    Object.assign(p, { _turn: turn, _article_id: s.article_id, _summary: fence >= 0 ? md.slice(fence + 3).trim().slice(0, 1500) : "" });
    writeJson(P("patches", `${id}.${turn}.json`), p);
    s.status = p._truncated ? "truncated" : "done";
    s.counts = { add_nodes: p.add_nodes.length, add_edges: p.add_edges.length, revise: p.revise.length, retract: p.retract.length, verdicts: p.verdicts.length };
    log(`${s.status === "truncated" ? "TRUNCATED" : "done"} ${id} ${turn}: +${s.counts.add_nodes} nodes, +${s.counts.add_edges} edges, ${s.counts.revise} revisions, ${s.counts.retract} retractions${turn === "t3" ? `, ${s.counts.verdicts} verdicts` : ""}`);
  } catch (e) {
    s.status = "parse_failed"; s.error = String(e.message).slice(0, 200);
    log(`PARSE FAILED ${id} ${turn}: ${s.error}`);
  }
}

async function doSweep(id) {
  const s = S[id], it = byId.get(id);
  const g = normalize(readJson(P("graphs", `${id}.json`), {}));
  const t2 = readJson(P("patches", `${id}.t2.json`), null);
  try {
    const res = await sweep({ item: it, g, cited: citedSet(g, citeAudit[id], [t2]), known: graphText(g, [t2]) });
    const nextId = maxPid(t2) + 1;
    const { prompt, listed } = turn3Prompt({ head: LIT_HEAD, tail: LIT_TAIL }, it.name, res.terms, res.candidates, nextId);
    writeJson(P("audit/sweeps", `${id}.json`), { ...res, nextId, listed, prompt });
    s.sweep = { status: "done", at: new Date().toISOString(), terms: res.terms, total: res.total, focused: res.focused, uncited: res.uncited, listed: listed.map(l => l.pmid) };
    log(`sweep ${id}: ${res.total} PubMed hits${res.focused ? " (focused)" : ""}, ${res.uncited} uncited on-topic, ${listed.length} listed`);
  } catch (e) {
    s.sweep = { status: "error", attempts: (s.sweep?.attempts || 0) + 1, error: String(e.message).slice(0, 200) };
    log(`sweep error ${id}: ${s.sweep.error}`);
  }
}

async function main() {
  const ids = items.map(it => it.id).filter(id => (!ONLY || ONLY.includes(id)) && base[id]?.article_id);
  log(`${ids.length} items; ${ids.filter(id => needs(id) === "finished").length} already finished; concurrency ${CONC}, hour budget ${BUDGET}`);
  const client = await connect();
  // count only this account's asks toward the hourly budget (the ask log is shared)
  const account = (await call(client, "oe_auth_status", {})).user?.email || null;
  log(`account ${account || "unknown (counting every account's asks)"}`);
  let lastAsk = 0, holdUntil = 0, throttles = 0, errors = 0, halted = null, holdLogged = 0;
  const hhmm = t => new Date(t).toISOString().slice(11, 19);

  for (;;) {
    // 1. poll answers in flight
    for (const id of ids) for (const turn of ["t2", "t3"]) {
      const x = S[id][turn];
      if (!x || !PENDING.has(x.status)) continue;
      try {
        const a = await call(client, "oe_article_get", { article_id: x.article_id });
        if (PENDING.has(a.status)) { x.status = a.status; continue; }
        if (a.status === "success") finishTurn(id, turn, a);
        else { x.status = "error"; x.error = JSON.stringify(a).slice(0, 300); log(`${id} ${turn} ended with status ${a.status}`); }
      } catch (e) { log(`poll error ${id} ${turn}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    // 2. PubMed sweeps (no OE asks involved)
    let n = 0;
    for (const id of ids) if (needs(id) === "sweep" && n++ < 4) { await doSweep(id); save(); }
    // 3. one ask if pacing allows; finishing items (t3) goes before starting new ones (t2)
    const inflight = ids.filter(id => needs(id) === "wait").length;
    const next = ids.find(id => needs(id) === "ask_t3") || ids.find(id => needs(id) === "ask_t2");
    if (!halted && next && inflight < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = accountAsksLastHour(account);
      if (win && win.length >= BUDGET) {
        holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000;
        if (holdUntil - holdLogged > 120_000) { log(`hour budget: ${win.length}/${BUDGET} asks in the last hour (all sessions); next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
      } else {
        const turn = needs(next) === "ask_t3" ? "t3" : "t2";
        try {
          const question = turn === "t2" ? AUDIT.replace("{{NAME}}", byId.get(next).name) : readJson(P("audit/sweeps", `${next}.json`)).prompt;
          const orig = turn === "t2" ? base[next].article_id : S[next].t2.article_id;
          const r = await call(client, "oe_ask", { question, model_profile_name: "snow", original_article_id: orig });
          if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
          S[next][turn] = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), attempts: (S[next][turn]?.attempts || 0) + 1, asks_last_hour: r.ask_pacing?.asks_last_hour };
          save(); lastAsk = Date.now(); throttles = 0; errors = 0;
          log(`asked ${next} ${turn} (${byId.get(next).name}) -> ${r.article_id}; asks_last_hour=${r.ask_pacing?.asks_last_hour}`);
        } catch (e) {
          const msg = String(e.message);
          if (/\b429\b|throttled/i.test(msg) && ++throttles <= 12) {
            const s = +(/available in (\d+) seconds/i.exec(msg) || [])[1] || 0;
            holdUntil = Date.now() + Math.max(s * 1000, 180_000);
            log(`throttled on ${next} ${turn} (${throttles} in a row); retrying at ${hhmm(holdUntil)}`);
          } else if (++errors < 5 && !/\b429\b|throttled/i.test(msg)) {
            holdUntil = Date.now() + 120_000;
            log(`ask error on ${next} ${turn} (${errors} in a row): ${msg.slice(0, 200)}; retrying at ${hhmm(holdUntil)}`);
          } else {
            halted = msg.slice(0, 300);
            log(`ASK FAILED on ${next} ${turn}: ${halted} -- halting new asks, draining in-flight`);
          }
        }
        continue;
      }
    }
    const states = ids.map(needs);
    if (states.every(x => x === "finished" || x === "failed")) break;
    if (halted && !states.includes("wait") && !states.includes("sweep")) break;
    const canAsk = !halted && next && inflight < CONC;
    await sleep(Math.min(60_000, canAsk ? Math.max(2000, lastAsk + GAP - Date.now(), holdUntil - Date.now()) : 60_000));
  }
  const tally = {}; ids.forEach(id => { const k = needs(id); tally[k] = (tally[k] || 0) + 1; });
  log(halted ? `stopped early: ${halted}` : "all done", JSON.stringify(tally));
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (process.argv.includes("--status")) { // for supervise.mjs: how many items still need work
    const t = {}; items.filter(it => base[it.id]?.article_id).forEach(it => { const k = needs(it.id); t[k] = (t[k] || 0) + 1; });
    console.log(JSON.stringify({ remaining: Object.entries(t).filter(([k]) => k !== "finished" && k !== "failed").reduce((s, [, v]) => s + v, 0), ...t }));
    process.exit(0);
  }
  main().then(() => process.exit(0), e => { console.error(e); process.exit(1); });
}
