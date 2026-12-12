// Paced Snow batch over pathways/items.json. Resumable: state lives in pathways/state.json.
// usage: node batch.mjs [--only id,id] [--concurrency 6] [--gap 45] [--limit N] [--hour-budget 42]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { parseFile, graphComplete } from "./parse.mjs";
import { HOME, ROOT } from "./pathways-root.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const ONLY = arg("only") ? arg("only").split(",") : null;
const CONC = +arg("concurrency", 6), GAP = +arg("gap", 45) * 1000, LIMIT = +arg("limit", 1e9);
const items = JSON.parse(fs.readFileSync(path.join(ROOT, "items.json"), "utf8"));
const TEMPLATE = fs.readFileSync(path.join(HOME, "PROMPT_TEMPLATE.txt"), "utf8");
const stateFile = path.join(ROOT, "state.json");
const readState = () => fs.existsSync(stateFile) ? JSON.parse(fs.readFileSync(stateFile, "utf8")) : {};
const state = readState();
const mine = new Set(); // ids this process asked or finished; only these are written back, so parallel runs don't clobber each other
const save = () => {
  const disk = readState();
  for (const id of mine) disk[id] = state[id];
  fs.writeFileSync(stateFile, JSON.stringify(disk, null, 1));
};
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);

// Ask only while the account's rolling-hour count (all sessions) is under the budget; see oe-client.mjs.
const BUDGET = +arg("hour-budget", 42);
const asksLastHour = accountAsksLastHour; // null when the log is unreadable: the 429 backoff alone then paces

export function prompt(it) {
  const blendy = /blend|stack|\+|CagriTirz|Cagri\//i.test(it.name);
  const kind = it.kind === "mechanism-class"
    ? `mechanism class (vendor pipeline card, stage "${it.pipelineStage}"), not a single named compound; name the precedent compound(s)`
    : "named compound" + (blendy ? " (possibly a multi-component blend)" : "");
  const status = it.status + (it.unverified ? " (vendor-only / unverified identity)" : "");
  const s = TEMPLATE.replace("{{NAME}}", it.name).replace("{{KIND}}", kind).replace("{{STATUS}}", status);
  const room = 5950 - (s.length - "{{MAPNOTE}}".length);
  const note = it.mapNote.length > room ? it.mapNote.slice(0, room - 1) + "…" : it.mapNote;
  return s.replace("{{MAPNOTE}}", note);
}

function finish(it, a) {
  const st = state[it.id];
  const src = a.artifacts?.answerPath;
  const raw = path.join(ROOT, "raw", `${it.id}.md`);
  // a re-ask never destroys the previous answer: it moves to raw/first-attempt/
  if (fs.existsSync(raw)) {
    const old = path.join(ROOT, "raw", "first-attempt");
    fs.mkdirSync(old, { recursive: true });
    fs.renameSync(raw, path.join(old, `${it.id}.${fs.statSync(raw).mtimeMs.toFixed(0)}.md`));
  }
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw);
  else if (a.extracted_answer_raw) fs.writeFileSync(raw, a.extracted_answer_raw);
  // OE's own reference list = the papers Snow actually retrieved; resolve-cites.mjs matches against it
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, path.join(ROOT, "raw", `${it.id}.citations.json`));
  try {
    const { g, errs, warns } = parseFile(raw);
    fs.writeFileSync(path.join(ROOT, "graphs", `${it.id}.json`), JSON.stringify(g, null, 1));
    // OE sometimes ends an answer mid-JSON yet reports success; keep the partial graph and re-ask later
    Object.assign(st, { status: g._truncated ? "truncated" : "done", done_at: new Date().toISOString(), nodes: g.nodes?.length, edges: g.edges?.length, errs, warns: warns.length });
    log(`${g._truncated ? "TRUNCATED (partial graph kept, will re-ask)" : "done"} ${it.id}: ${g.nodes?.length} nodes / ${g.edges?.length} edges, ${errs.length} errors, ${warns.length} warnings`);
  } catch (e) {
    Object.assign(st, { status: "parse_failed", done_at: new Date().toISOString(), error: String(e.message).slice(0, 300) });
    log(`PARSE FAILED ${it.id}: ${e.message}`);
  }
  save();
}

async function main() {
  // parse failures that reparse.mjs recovered have a graph already; items asked 3 times are left for a manual --only
  const recovered = id => graphComplete(path.join(ROOT, "graphs"), id);
  const exhausted = id => !ONLY && (state[id]?.attempts || 0) >= 3;
  let todo = items.filter(it => (!ONLY || ONLY.includes(it.id)) && state[it.id]?.status !== "done"
    && !(state[it.id]?.status === "parse_failed" && recovered(it.id)) && !exhausted(it.id));
  if (ONLY) todo.sort((a, b) => ONLY.indexOf(a.id) - ONLY.indexOf(b.id));
  todo = todo.slice(0, LIMIT);
  log(`${todo.length} items to run; concurrency ${CONC}, gap ${GAP / 1000}s`);
  const client = await connect();
  // count only this account's asks toward the hourly budget (the ask log is shared)
  const account = (await call(client, "oe_auth_status", {})).user?.email || null;
  log(`account ${account || "unknown (counting every account's asks)"}`);
  const inflight = new Map();
  for (const it of todo) if (["pending", "running"].includes(state[it.id]?.status)) { inflight.set(it.id, it); mine.add(it.id); }
  const queue = todo.filter(it => !inflight.has(it.id));
  let lastAsk = 0, halted = null, holdUntil = 0, throttles = 0, holdLogged = 0;
  const hhmm = t => new Date(t).toISOString().slice(11, 19);

  // after a halt, only in-flight answers keep the loop alive
  while ((!halted && queue.length) || inflight.size) {
    if (!halted && queue.length && inflight.size < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = asksLastHour(account);
      if (win && win.length >= BUDGET) {
        holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000; // when enough old asks age out of the window
        if (holdUntil - holdLogged > 120_000) { log(`hour budget: ${win.length}/${BUDGET} asks in the last hour (all sessions); next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
        continue;
      }
      const it = queue.shift();
      try {
        const r = await call(client, "oe_ask", { question: prompt(it), model_profile_name: "snow" });
        if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
        mine.add(it.id); throttles = 0;
        state[it.id] = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), asks_last_hour: r.ask_pacing?.asks_last_hour, attempts: (state[it.id]?.attempts || 0) + 1 };
        inflight.set(it.id, it); save(); lastAsk = Date.now();
        log(`asked ${it.id} (${it.name}) -> ${r.article_id}; asks_last_hour=${r.ask_pacing?.asks_last_hour}`);
      } catch (e) {
        const msg = String(e.message);
        // throttled: the pool frees up as old asks age out, so back off and retry the same item rather than stop
        if (/\b429\b|throttled/i.test(msg) && ++throttles <= 12) {
          queue.unshift(it);
          const s = +(/available in (\d+) seconds/i.exec(msg) || [])[1] || 0;
          holdUntil = Date.now() + Math.max(s * 1000, 180_000);
          log(`throttled on ${it.id} (${throttles} in a row); retrying at ${hhmm(holdUntil)}`);
          continue;
        }
        halted = msg.slice(0, 300);
        mine.add(it.id); state[it.id] = { status: "ask_failed", error: halted, attempts: state[it.id]?.attempts || 0 }; save();
        log(`ASK FAILED on ${it.id}: ${halted} -- halting new asks, draining in-flight`);
      }
      continue;
    }
    for (const [id, it] of inflight) {
      try {
        const a = await call(client, "oe_article_get", { article_id: state[id].article_id });
        if (["pending", "running"].includes(a.status)) { state[id].status = a.status; continue; }
        inflight.delete(id);
        if (a.status === "success") finish(it, a);
        else { state[id].status = a.status || "unknown"; state[id].error = JSON.stringify(a).slice(0, 400); save(); log(`${id} ended with status ${a.status}`); }
      } catch (e) { log(`poll error ${id}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    const canAsk = !halted && queue.length && inflight.size < CONC;
    const wake = canAsk ? Math.max(2000, lastAsk + GAP - Date.now(), holdUntil - Date.now()) : 60000;
    await sleep(Math.min(wake, 60000)); // keep polling in-flight answers at least once a minute
  }
  log(halted ? `stopped early: ${halted}` : "all done");
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  main().then(() => process.exit(0), e => { console.error(e); process.exit(1); });
}
