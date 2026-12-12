// Two more turns per item, continuing each item's OpenEvidence thread after the second pass:
//   t4  finalize (FINALIZE_PROMPT.txt): fix unverified citations, unapplied revisions and schema errors,
//       re-tier for a readable core, reconcile contradictions -> patches/<id>.t4.json (merged by apply-patches)
//   t5  akathisia relevance (AKATHISIA_PROMPT.txt), following the t4 answer -> akathisia/<id>.json
// All t4 asks go before any t5. Items without a merged second-pass graph (graphs2/) are skipped.
// State in pass3-state.json; pacing and retries as in pass2.mjs.
// usage: node tools/pass3.mjs [--only id,id] [--concurrency 8] [--gap 30] [--hour-budget 42] [--status]
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { extractJson, validate } from "./parse.mjs";
import { HOME, ROOT } from "./pathways-root.mjs";

const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const ONLY = arg("only") ? arg("only").split(",") : null;
const CONC = +arg("concurrency", 8), GAP = +arg("gap", 30) * 1000, BUDGET = +arg("hour-budget", 42);
// The 429s from 2026-10-01 15:15 UTC were the account's maximum number of stored chats, not a volume cap:
// they cleared as soon as the maintainer deleted a chat. The day budget is only a guard against heavy bursts.
// Each finished compound's chats are listed in forget-queue.tsv so the maintainer can delete them and free slots.
const DAY_BUDGET = +arg("day-budget", 600);
const MAX_ATTEMPTS = 2;
// --turns t4 (default) or t4,t5. The maintainer dropped the akathisia turn on 2026-10-03: its fixed categories
// force a direction on every compound; an open, neutral question would be needed instead.
const TURNS = arg("turns", "t4").split(",");
// 2026-10-14: the maintainer authorized a redesigned akathisia turn (open-inventory, phenotype matrix) as
// AKATHISIA_PROMPT_V2.txt — pass it explicitly; the dropped v1 prompt stays the default untouched:
//   node tools/pass3.mjs --turns t5 --t5-prompt AKATHISIA_PROMPT_V2.txt
// See AKATHISIA_SCHEMA_V2_REGISTRATION.md (probe protocol + acceptance criteria) before any bulk run.
const T5_PROMPT_FILE = arg("t5-prompt", "AKATHISIA_PROMPT.txt");
const P = (...p) => path.join(ROOT, ...p);
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
for (const d of ["patches", "akathisia", "audit/raw", "audit/raw/old"]) fs.mkdirSync(P(d), { recursive: true });

const items = readJson(P("items.json"), []);
const byId = new Map(items.map(it => [it.id, it]));
const S2 = readJson(P("pass2-state.json"), {});
const FINALIZE = fs.readFileSync(path.join(HOME, "FINALIZE_PROMPT.txt"), "utf8");
const AKATHISIA = fs.readFileSync(path.join(HOME, T5_PROMPT_FILE), "utf8");
const stateFile = P("pass3-state.json");
const S = readJson(stateFile, {});
const save = () => writeJson(stateFile, S);
const OK = new Set(["verified", "repaired", "relevant", "on_topic", "label"]);

const PENDING = new Set(["pending", "running"]);
const RETRY = new Set(["truncated", "parse_failed", "wrong_shape", "error"]);
const usable = x => x && (x.status === "done" || x.status === "truncated");
function needs(id) {
  const s = S[id] ||= {};
  const turn = t => {
    const x = s[t];
    if (!x) return "ask";
    if (PENDING.has(x.status)) return "wait";
    if (RETRY.has(x.status) && (x.attempts || 0) < MAX_ATTEMPTS) return "ask";
    return usable(x) ? "ok" : "failed";
  };
  const t4 = turn("t4");
  if (t4 === "ask" || t4 === "wait") return t4 === "ask" ? "ask_t4" : "wait";
  if (!TURNS.includes("t5")) return t4 === "ok" ? "finished" : "failed";
  const t5 = turn("t5"); // t5 also runs when t4 failed for good, following the second-pass thread instead
  return t5 === "ok" || t5 === "failed" ? (t4 === "ok" && t5 === "ok" ? "finished" : "failed") : t5 === "ask" ? "ask_t5" : "wait";
}
// the answer a new turn follows: the latest usable one in the item's thread
function threadTip(id, turn) {
  const s2 = S2[id] || {};
  if (turn === "t5" && usable(S[id]?.t4)) return S[id].t4.article_id;
  return usable(s2.t3) ? s2.t3.article_id : s2.t2?.article_id;
}

// --- finalize prompt: this item's own loose ends, within the ~6,000-character question limit ---
function finalizePrompt(id) {
  const it = byId.get(id), g = readJson(P("graphs2", `${id}.json`), {});
  const au = readJson(P("citations-audit2.json"), {})[id] || {};
  const edges = [...(g.edges || []), ...(g.overflow?.edges || [])];
  const bad = edges.filter(e => ["E1", "E2", "E3", "E4"].includes(e.evidence?.grade) && (au[e.id] || []).length && !au[e.id].some(c => OK.has(c.status)))
    .map(e => `- ${e.id} (${e.evidence.grade}): ` + au[e.id].map(c => [c.cite, c.claimed_title && `"${c.claimed_title.slice(0, 90)}"`].filter(Boolean).join(" ")).join("; "));
  const unapplied = [...(g.nodes || []), ...edges].flatMap(el => (el._rev || []).filter(r => r.applied === false)
    .map(r => `- ${el.id} ${r.field}: ${JSON.stringify(r.to).slice(0, 110)}`));
  const schema = validate(g).errs.map(e => `- ${e}`);
  const nextId = 1 + Math.max(0, ...["t2", "t3"].flatMap(t => (readJson(P("patches", `${id}.${t}.json`), {}).add_edges || [])
    .map(e => +(/^p(\d+)$/.exec(e.id) || [])[1] || 0)));
  const fill = (lists) => FINALIZE.replace("{{NAME}}", it.name).replace("{{N_NODES}}", (g.nodes || []).length).replace("{{N_EDGES}}", (g.edges || []).length)
    .replace("{{NEXT_ID}}", nextId).replace("{{BAD_CITES}}", lists[0]).replace("{{UNAPPLIED}}", lists[1]).replace("{{SCHEMA}}", lists[2]);
  const caps = [bad.length, unapplied.length, schema.length];
  const build = () => fill([bad, unapplied, schema].map((l, k) => l.length ? l.slice(0, caps[k]).join("\n") + (l.length > caps[k] ? `\n- (${l.length - caps[k]} more of the same kind)` : "") : "- none"));
  let q = build();
  while (q.length > 5900 && caps.some(c => c > 3)) { const k = caps.indexOf(Math.max(...caps)); caps[k] = Math.max(3, caps[k] - 2); q = build(); }
  return { question: q, counts: { bad_cites: bad.length, unapplied: unapplied.length, schema: schema.length } };
}

const shapeOk = { t4: p => p && typeof p === "object" && (p.patch_version || p.retier || ["revise", "retract"].some(k => Array.isArray(p[k]))),
  t5: p => p && typeof p === "object" && (p.akathisia_version || p.relation || p.persistent) };

function finishTurn(id, turn, a) {
  const s = S[id][turn];
  const raw = P("audit/raw", `${id}.${turn}.md`);
  if (fs.existsSync(raw)) fs.renameSync(raw, P("audit/raw/old", `${id}.${turn}.${fs.statSync(raw).mtimeMs.toFixed(0)}.md`));
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw); else fs.writeFileSync(raw, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P("audit/raw", `${id}.${turn}.citations.json`));
  s.done_at = new Date().toISOString();
  try {
    const md = fs.readFileSync(raw, "utf8");
    const p = extractJson(md);
    if (!shapeOk[turn](p)) { s.status = "wrong_shape"; log(`${id} ${turn}: answer has the wrong shape`); return; }
    const fence = md.lastIndexOf("```");
    Object.assign(p, { _turn: turn, _article_id: s.article_id, _summary: fence >= 0 ? md.slice(fence + 3).trim().slice(0, 1500) : "" });
    if (turn === "t4") {
      for (const k of ["add_nodes", "add_edges", "revise", "retract", "reconciled"]) if (!Array.isArray(p[k])) p[k] = [];
      writeJson(P("patches", `${id}.t4.json`), p);
      s.counts = { revise: p.revise.length, retract: p.retract.length, primary: (p.retier?.primary || []).length, secondary: (p.retier?.secondary || []).length, reconciled: p.reconciled.length };
    } else {
      writeJson(P("akathisia", `${id}.json`), p);
      s.counts = { relation: p.relation, persistent: p.persistent?.role, repurposing: p.repurposing?.verdict, mechanisms: (p.mechanisms || []).length, biomarkers: (p.biomarkers || []).length };
      if (Array.isArray(p.states)) s.counts.states = p.states.map(x => `${x.state}:${x.role || "?"}`).join(","); // v2 schema
      if (p.none_found === true) s.counts.none_found = true; // v2: the explicit empty answer
    }
    s.status = p._truncated ? "truncated" : "done";
    log(`${s.status === "truncated" ? "TRUNCATED" : "done"} ${id} ${turn}: ${JSON.stringify(s.counts)}`);
  } catch (e) {
    s.status = "parse_failed"; s.error = String(e.message).slice(0, 200);
    log(`PARSE FAILED ${id} ${turn}: ${s.error}`);
  }
}

// our own successful asks (an article was created) across every pass, for the 24-hour budget. The MCP's
// ask_log can't be used for this: it also logs throttled attempts, which OpenEvidence does not count.
const PRIOR_ASKS = (() => {
  const out = [];
  const add = x => { if (x?.asked_at && x.article_id) out.push(Date.parse(x.asked_at)); };
  Object.values(readJson(P("state.json"), {})).forEach(add);
  for (const s of Object.values(S2)) { ["t2", "t3"].forEach(t => add(s[t])); (s.history || []).forEach(add); }
  return out;
})();
const ourAsks24h = () => {
  const since = Date.now() - 86_400_000;
  return [...PRIOR_ASKS, ...Object.values(S).flatMap(s => ["t4", "t5"].map(t => s[t]?.article_id && s[t]?.asked_at ? Date.parse(s[t].asked_at) : null))]
    .filter(t => t && t > since).sort((a, b) => a - b);
};

// forget-queue.tsv: compounds whose thread is finished (all --turns done) with every answer saved locally,
// and all of that thread's chat ids, oldest first. The maintainer deletes these chats; nothing here does.
// Akathisia chats from before the turn was dropped are included (their answers are archived in
// audit/akathisia-archived/; a few were still running when it stopped and were never collected).
function writeForgetQueue() {
  const base = readJson(P("state.json"), {}), adhoc = readJson(P("audit", "articles.json"), {});
  const rows = [];
  for (const it of items) {
    const s = S[it.id] || {}, s2 = S2[it.id] || {};
    if (needs(it.id) !== "finished" && needs(it.id) !== "failed") continue;
    const chats = [], local = [];
    const add = (art, file) => { if (art) { chats.push(art); local.push(!file || fs.existsSync(file)); } };
    add(base[it.id]?.article_id, P("raw", `${it.id}.md`));
    if (adhoc[it.id] && adhoc[it.id] !== s2.t2?.article_id) add(adhoc[it.id], null); // the test audit that pass 2 superseded
    (s2.history || []).forEach(h => add(h.article_id, null));
    add(s2.t2?.article_id, P("audit/raw", `${it.id}.t2.md`));
    add(s2.t3?.article_id, P("audit/raw", `${it.id}.t3.md`));
    add(s.t4?.article_id, usable(s.t4) ? P("audit/raw", `${it.id}.t4.md`) : null);
    add(s.t5?.article_id, s.t5?.article_id ? P("audit", "akathisia-archived", `${it.id}.json`) : null);
    const at = s.t4?.done_at || s.t5?.done_at || "";
    rows.push([it.id, it.name, at, local.every(Boolean) ? "saved" : "MISSING-LOCAL-COPY", chats.length, chats.join(" ")]);
  }
  rows.sort((a, b) => a[2].localeCompare(b[2]));
  const head = "# Finished compound threads: every answer below is saved in vendor-analysis/pathways. Delete these chats in OpenEvidence to free space (only rows marked 'saved').\n" +
    "compound\tname\tfinished_utc\tlocal_copies\tn_chats\tchat_ids";
  fs.writeFileSync(P("forget-queue.tsv"), head + "\n" + rows.map(r => r.join("\t")).join("\n") + "\n");
  return rows.length;
}

const eligible = () => items.map(it => it.id).filter(id => (!ONLY || ONLY.includes(id)) && fs.existsSync(P("graphs2", `${id}.json`)) && threadTip(id, "t4"));

async function main() {
  const ids = eligible();
  for (const id of ids) S[id] ||= {};
  log(`${ids.length} items; turns ${TURNS.join(",")}; concurrency ${CONC}, hour budget ${BUDGET}; ${writeForgetQueue()} finished threads in forget-queue.tsv`);
  const client = await connect();
  // count only this account's asks toward the hourly budget (the ask log is shared)
  const account = (await call(client, "oe_auth_status", {})).user?.email || null;
  log(`account ${account || "unknown (counting every account's asks)"}`);
  let lastAsk = 0, holdUntil = 0, throttles = 0, errors = 0, halted = null, holdLogged = 0;
  const hhmm = t => new Date(t).toISOString().slice(11, 19);
  for (;;) {
    for (const id of ids) for (const turn of ["t4", "t5"]) {
      const x = S[id][turn];
      if (!x || !PENDING.has(x.status)) continue;
      try {
        const a = await call(client, "oe_article_get", { article_id: x.article_id });
        if (PENDING.has(a.status)) { x.status = a.status; continue; }
        if (a.status === "success") { finishTurn(id, turn, a); writeForgetQueue(); }
        else { x.status = "error"; x.error = JSON.stringify(a).slice(0, 300); log(`${id} ${turn} ended with status ${a.status}`); }
      } catch (e) { log(`poll error ${id} ${turn}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    const inflight = ids.filter(id => needs(id) === "wait").length;
    // akathisia turns first: each one completes a compound's thread, whose chats can then be deleted
    const next = ids.find(id => needs(id) === "ask_t5") || ids.find(id => needs(id) === "ask_t4");
    if (!halted && next && inflight < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = accountAsksLastHour(account), day = ourAsks24h();
      if (win && win.length >= BUDGET) {
        holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000;
        if (holdUntil - holdLogged > 120_000) { log(`hour budget: ${win.length}/${BUDGET} asks in the last hour (all sessions); next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
      } else if (day.length >= DAY_BUDGET) {
        holdUntil = day[day.length - DAY_BUDGET] + 86_400_000 + 5000;
        if (holdUntil - holdLogged > 120_000) { log(`day budget: ${day.length}/${DAY_BUDGET} of our asks in the last 24 h; next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
      } else {
        const turn = needs(next) === "ask_t4" ? "t4" : "t5";
        try {
          const f = turn === "t4" ? finalizePrompt(next) : { question: AKATHISIA.replace("{{NAME}}", byId.get(next).name) };
          const r = await call(client, "oe_ask", { question: f.question, model_profile_name: "snow", original_article_id: threadTip(next, turn) });
          if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
          S[next][turn] = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), attempts: (S[next][turn]?.attempts || 0) + 1, asks_last_hour: r.ask_pacing?.asks_last_hour, ...(f.counts ? { asked_with: f.counts } : {}) };
          save(); lastAsk = Date.now(); throttles = 0; errors = 0;
          log(`asked ${next} ${turn} (${byId.get(next).name}) -> ${r.article_id}; asks_last_hour=${r.ask_pacing?.asks_last_hour}${f.counts ? " " + JSON.stringify(f.counts) : ""}`);
        } catch (e) {
          const msg = String(e.message);
          if (/\b429\b|throttled/i.test(msg)) {
            // never give up on a throttle: the hourly pool frees up with time, and the stored-chat cap frees up
            // when the maintainer deletes finished chats. Back off 3, 6, 12, then every 15 min.
            const s = +(/available in (\d+) seconds/i.exec(msg) || [])[1] || 0;
            holdUntil = Date.now() + Math.max(s * 1000, Math.min(15, 3 * 2 ** throttles++) * 60_000);
            log(`throttled on ${next} ${turn} (${throttles} in a row); retrying at ${hhmm(holdUntil)}`);
          } else if (++errors < 5) {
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
    if (halted && !states.includes("wait")) break;
    const canAsk = !halted && next && inflight < CONC;
    await sleep(Math.min(60_000, canAsk ? Math.max(2000, lastAsk + GAP - Date.now(), holdUntil - Date.now()) : 60_000));
  }
  const tally = {}; ids.forEach(id => { const k = needs(id); tally[k] = (tally[k] || 0) + 1; });
  log(halted ? `stopped early: ${halted}` : "all done", JSON.stringify(tally));
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (process.argv.includes("--status")) {
    const t = {}; eligible().forEach(id => { const k = needs(id); t[k] = (t[k] || 0) + 1; });
    console.log(JSON.stringify({ remaining: Object.entries(t).filter(([k]) => k !== "finished" && k !== "failed").reduce((s, [, v]) => s + v, 0), ...t }));
    process.exit(0);
  }
  if (process.argv.includes("--forget-queue")) { console.log(`${writeForgetQueue()} finished threads listed in forget-queue.tsv`); process.exit(0); }
  if (process.argv.includes("--preview")) { // print the finalize prompt for --only items, without asking
    for (const id of ONLY || []) { const f = finalizePrompt(id); console.log(`== ${id} ${f.question.length} chars ${JSON.stringify(f.counts)}\n${f.question}\n`); }
    process.exit(0);
  }
  main().then(() => process.exit(0), e => { console.error(e); process.exit(1); });
}
