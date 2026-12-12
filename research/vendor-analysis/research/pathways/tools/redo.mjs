// Second literature round (turn "t6") for the items picked in audit/redo-plan.json (maintainer, 2026-10-03: the 95
// whose first literature check failed or that have >= 5 papers on topics missing from the graph, plus tropisetron).
// The first round's PubMed search was faulty (24% of listed papers off-topic; rare topics crowded out). Per item:
// re-run the fixed sweep, drop papers already cited or already judged, ask LITERATURE_REDO_PROMPT.txt as a
// follow-up on the item's finalize answer, save patches/<id>.t6.json, then move the item's thread from
// keep-for-redo.tsv to forget-now.tsv and rebuild forget-now.html.
// usage: node tools/redo.mjs [--only id,id] [--concurrency 8] [--gap 30] [--hour-budget 42] [--status]
import fs from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { extractJson, normalize } from "./parse.mjs";
import { sweep, citedSet, graphText, turn3Prompt } from "./sweep.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const ONLY = arg("only") ? arg("only").split(",") : null;
const CONC = +arg("concurrency", 8), GAP = +arg("gap", 30) * 1000, BUDGET = +arg("hour-budget", 42);
const MAX_ATTEMPTS = 2;
const P = (...p) => path.join(ROOT, ...p);
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

const items = readJson(P("items.json"), []);
const byId = new Map(items.map(it => [it.id, it]));
const plan = readJson(P("audit", "redo-plan.json"), {});
const S2 = readJson(P("pass2-state.json"), {}), S3 = readJson(P("pass3-state.json"), {});
const [HEAD, TAIL] = fs.readFileSync(P("LITERATURE_REDO_PROMPT.txt"), "utf8").split("{{PAPERS}}");
const stateFile = P("redo-state.json");
const S = readJson(stateFile, {});
const save = () => writeJson(stateFile, S);
const ids = items.map(it => it.id).filter(id => plan[id]?.targeted && (!ONLY || ONLY.includes(id)));
for (const id of ids) S[id] ||= {};

const PENDING = new Set(["pending", "running"]);
const RETRY = new Set(["truncated", "parse_failed", "not_a_patch", "error"]);
const usable = x => x && ["done", "truncated"].includes(x.status);
function needs(id) {
  const s = S[id], x = s.t6;
  if (s.skipped) return "finished";
  if (!x) return "ask";
  if (PENDING.has(x.status)) return "wait";
  if (RETRY.has(x.status) && (x.attempts || 0) < MAX_ATTEMPTS) return "ask";
  return usable(x) ? "finished" : "failed";
}
// the newest usable answer in the item's thread
const threadTip = id => usable(S3[id]?.t4) ? S3[id].t4.article_id : usable(S2[id]?.t3) ? S2[id].t3.article_id : S2[id]?.t2?.article_id;

async function buildPrompt(id) {
  const it = byId.get(id);
  const g = normalize(readJson(P("graphs2", `${id}.json`), {}));
  const base = normalize(readJson(P("graphs", `${id}.json`), {}));
  const audit = readJson(P("citations-audit2.json"), {})[id] || {};
  const judged = new Set((g.pass2?.verdicts || []).map(v => String(v.pmid).replace(/^PMID:/i, "")));
  const res = await sweep({ item: it, g, cited: citedSet(g, audit, []), known: graphText(base, []) });
  const fresh = res.candidates.filter(p => !judged.has(p.pmid));
  const nextId = 1 + Math.max(0, ...["t2", "t3", "t4"].flatMap(t => (readJson(P("patches", `${id}.${t}.json`), {}).add_edges || [])
    .map(e => +(/^p(\d+)$/.exec(e.id) || [])[1] || 0)));
  const { prompt, listed } = turn3Prompt({ head: HEAD, tail: TAIL }, it.name, res.terms, fresh, nextId);
  writeJson(P("audit", "sweeps", `${id}.redo.json`), { ...res, candidates: fresh, nextId, listed, prompt });
  return { prompt, listed: listed.length };
}

// once an item's redo is saved, its thread is no longer needed: move it to the delete list
function releaseThread(id) {
  const lines = f => fs.existsSync(P(f)) ? fs.readFileSync(P(f), "utf8").split("\n").filter(Boolean) : [];
  const keep = lines("keep-for-redo.tsv"), del = lines("forget-now.tsv");
  const row = keep.find(l => l.split("\t")[0] === id);
  if (!row) return;
  const c = row.split("\t");
  const chats = [...c[5].split(" ").filter(Boolean), S[id].t6?.article_id].filter(Boolean);
  const moved = [c[0], c[1], S[id].t6?.done_at || c[2], c[3], chats.length, chats.join(" ")].join("\t");
  fs.writeFileSync(P("keep-for-redo.tsv"), keep.filter(l => l !== row).join("\n") + "\n");
  fs.writeFileSync(P("forget-now.tsv"), [...del, moved].join("\n") + "\n");
  spawnSync(process.execPath, ["tools/forget-page.mjs"], { cwd: ROOT });
}

function finish(id, a) {
  const s = S[id].t6;
  const raw = P("audit", "raw", `${id}.t6.md`);
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw); else fs.writeFileSync(raw, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P("audit", "raw", `${id}.t6.citations.json`));
  s.done_at = new Date().toISOString();
  try {
    const md = fs.readFileSync(raw, "utf8"), p = extractJson(md);
    if (!p || !["add_nodes", "add_edges", "revise", "retract", "verdicts"].some(k => Array.isArray(p[k]))) { s.status = "not_a_patch"; log(`${id}: answer is not a patch`); return; }
    for (const k of ["add_nodes", "add_edges", "revise", "retract", "searched_not_found", "verdicts"]) if (!Array.isArray(p[k])) p[k] = [];
    p.add_edges = p.add_edges.filter(e => e.source || e.target || !e.note);
    const fence = md.lastIndexOf("```");
    Object.assign(p, { _turn: "t6", _article_id: s.article_id, _summary: fence >= 0 ? md.slice(fence + 3).trim().slice(0, 1500) : "" });
    writeJson(P("patches", `${id}.t6.json`), p);
    s.status = p._truncated ? "truncated" : "done";
    s.counts = { add_nodes: p.add_nodes.length, add_edges: p.add_edges.length, revise: p.revise.length, retract: p.retract.length, verdicts: p.verdicts.length, used: p.verdicts.filter(v => v.used).length };
    log(`${s.status === "truncated" ? "TRUNCATED" : "done"} ${id}: ${JSON.stringify(s.counts)}`);
    if (usable(s)) releaseThread(id);
  } catch (e) { s.status = "parse_failed"; s.error = String(e.message).slice(0, 200); log(`PARSE FAILED ${id}: ${s.error}`); }
}

async function main() {
  log(`${ids.length} items; concurrency ${CONC}, hour budget ${BUDGET}`);
  const client = await connect();
  const account = (await call(client, "oe_auth_status", {})).user?.email || null;
  log(`account ${account || "unknown (counting every account's asks)"}`);
  let lastAsk = 0, holdUntil = 0, throttles = 0, errors = 0, halted = null, holdLogged = 0;
  const hhmm = t => new Date(t).toISOString().slice(11, 19);
  for (;;) {
    for (const id of ids) {
      const x = S[id].t6;
      if (!x || !PENDING.has(x.status)) continue;
      try {
        const a = await call(client, "oe_article_get", { article_id: x.article_id });
        if (PENDING.has(a.status)) { x.status = a.status; continue; }
        if (a.status === "success") finish(id, a);
        else { x.status = "error"; x.error = JSON.stringify(a).slice(0, 300); log(`${id} ended with status ${a.status}`); }
      } catch (e) { log(`poll error ${id}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    const inflight = ids.filter(id => needs(id) === "wait").length;
    const next = ids.find(id => needs(id) === "ask");
    if (!halted && next && inflight < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = accountAsksLastHour(account);
      if (win && win.length >= BUDGET) {
        holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000;
        if (holdUntil - holdLogged > 120_000) { log(`hour budget: ${win.length}/${BUDGET}; next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
      } else {
        try {
          const f = await buildPrompt(next);
          if (!f.listed) { S[next].skipped = "no new papers"; save(); log(`skip ${next}: no new papers`); continue; }
          const r = await call(client, "oe_ask", { question: f.prompt, model_profile_name: "snow", original_article_id: threadTip(next) });
          if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
          S[next].t6 = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), attempts: (S[next].t6?.attempts || 0) + 1, listed: f.listed };
          save(); lastAsk = Date.now(); throttles = 0; errors = 0;
          log(`asked ${next} (${byId.get(next).name}) -> ${r.article_id}; ${f.listed} papers; asks_last_hour=${r.ask_pacing?.asks_last_hour}`);
        } catch (e) {
          const msg = String(e.message);
          if (/\b429\b|throttled/i.test(msg)) {
            // hourly pool or the stored-chat cap (frees when the maintainer deletes finished threads): never give up
            holdUntil = Date.now() + Math.min(15, 3 * 2 ** throttles++) * 60_000;
            log(`throttled on ${next} (${throttles} in a row); retrying at ${hhmm(holdUntil)}`);
          } else if (++errors < 5) {
            holdUntil = Date.now() + 120_000;
            log(`ask error on ${next} (${errors} in a row): ${msg.slice(0, 200)}; retrying at ${hhmm(holdUntil)}`);
          } else { halted = msg.slice(0, 300); log(`ASK FAILED on ${next}: ${halted} -- halting new asks, draining in-flight`); }
        }
        continue;
      }
    }
    const states = ids.map(needs);
    if (states.every(x => x === "finished" || x === "failed")) break;
    if (halted && !states.includes("wait")) break;
    await sleep(Math.min(60_000, !halted && next && inflight < CONC ? Math.max(2000, lastAsk + GAP - Date.now(), holdUntil - Date.now()) : 60_000));
  }
  const tally = {}; ids.forEach(id => { const k = needs(id); tally[k] = (tally[k] || 0) + 1; });
  log(halted ? `stopped early: ${halted}` : "all done", JSON.stringify(tally));
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (process.argv.includes("--status")) {
    const t = {}; ids.forEach(id => { const k = needs(id); t[k] = (t[k] || 0) + 1; });
    console.log(JSON.stringify({ remaining: Object.entries(t).filter(([k]) => k !== "finished" && k !== "failed").reduce((s, [, v]) => s + v, 0), ...t }));
    process.exit(0);
  }
  main().then(() => process.exit(0), e => { console.error(e); process.exit(1); });
}
