// EPS condition pass: one fresh-thread Snow ask per condition and run (r1, optionally r2 = an independent
// repeat), schema in conditions/SCHEMA.md, prompt conditions/CONDITION_PROMPT.txt. Hard cap on total asks
// (--max-asks, retries included) so the authorized spend can never be exceeded by re-asks.
// Inputs:  conditions/conditions.json  [{id, name, scope}]   (the frozen condition list)
// Outputs: conditions/raw/<id>.<run>.md + .citations.json, conditions/runs/<id>.<run>.json (parsed graph),
//          conditions/state.json, ask-ledger.json, conditions/forget-queue.tsv (never deletes anything)
// usage: node tools/conditions.mjs --runs r1,r2 --max-asks 15 [--only akathisia,...] [--concurrency 4] [--gap 30]
//        node tools/conditions.mjs --status | --preview --only akathisia
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { parseCondition } from "./parse-condition.mjs";
import { ledgerAppend } from "./oe-ask.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(ROOT, "conditions", ...p);
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const CONC = +arg("concurrency", 4), GAP = +arg("gap", 30) * 1000, BUDGET = +arg("hour-budget", 42);
const RUNS = arg("runs", "r1").split(","), MAX_ASKS = +arg("max-asks", 15), MAX_ATTEMPTS = +arg("max-attempts", 2), Q_CAP = 6000;
// --max-attempts exists for the one-item eps_family r2 allowance (EPS-PROGRAM-REPORT open item):
// r2 failed twice OE-side (truncated, then computation_error); rerun it with --only eps_family --runs r2
// --max-attempts 3 --max-asks 16 so exactly one more ask is possible and nothing else is touched.
for (const d of ["raw", "raw/old", "runs"]) fs.mkdirSync(P(d), { recursive: true });

const LIST = readJson(P("conditions.json"), []);
const byId = new Map(LIST.map(c => [c.id, c]));
const ONLY = arg("only") ? arg("only").split(",") : null;
const TEMPLATE = fs.readFileSync(P("CONDITION_PROMPT.txt"), "utf8");
const stateFile = P("state.json");
const S = readJson(stateFile, {});
const save = () => writeJson(stateFile, S);
const key = (id, run) => `${id}.${run}`;
const asksMade = () => Object.values(S).reduce((s, x) => s + (x.attempts || 0), 0);

export function buildQuestion(id) {
  const c = byId.get(id);
  return TEMPLATE.replaceAll("{{NAME}}", c.name).replaceAll("{{SCOPE}}", c.scope || "").replaceAll("{{ANCHORS}}", c.anchors_hint || "none known");
}

const PENDING = new Set(["pending", "running"]);
const RETRY = new Set(["truncated", "parse_failed", "wrong_shape", "error"]);
function needs(k) {
  const x = S[k];
  if (!x) return "ask";
  if (PENDING.has(x.status)) return "wait";
  if (RETRY.has(x.status) && (x.attempts || 0) < MAX_ATTEMPTS) return "ask";
  return x.status === "done" ? "finished" : "failed";
}

function finish(k, a) {
  const s = S[k];
  const raw = P("raw", `${k}.md`);
  if (fs.existsSync(raw)) fs.renameSync(raw, P("raw/old", `${k}.${fs.statSync(raw).mtimeMs.toFixed(0)}.md`));
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw); else fs.writeFileSync(raw, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P("raw", `${k}.citations.json`));
  s.done_at = new Date().toISOString();
  try {
    const { g, errs, warns } = parseCondition(fs.readFileSync(raw, "utf8"));
    g._provenance = { article_id: s.article_id, asked_at: s.asked_at, done_at: s.done_at, run: k.split(".").pop(), model: "OpenEvidence Snow", prompt: "conditions/CONDITION_PROMPT.txt" };
    writeJson(P("runs", `${k}.json`), g);
    s.counts = { nodes: (g.nodes || []).length, edges: (g.edges || []).length, overflow: ((g.overflow?.nodes || []).length) + "/" + ((g.overflow?.edges || []).length), errors: errs.length, warnings: warns.length };
    s.errors = errs.slice(0, 12);
    s.status = g._truncated ? "truncated" : errs.length > 5 && !(g.nodes || []).length ? "wrong_shape" : "done";
    log(`${s.status} ${k}: ${JSON.stringify(s.counts)}`);
  } catch (e) {
    s.status = "parse_failed"; s.error = String(e.message).slice(0, 200);
    log(`PARSE FAILED ${k}: ${s.error}`);
  }
}

function writeForgetQueue() {
  const rows = Object.entries(S).filter(([k]) => ["finished", "failed"].includes(needs(k))).map(([k, s]) => {
    const chats = [...(s.history || []).map(h => h.article_id), s.article_id].filter(Boolean);
    return [k, s.done_at || "", fs.existsSync(P("raw", `${k}.md`)) ? "saved" : "MISSING-LOCAL-COPY", chats.length, chats.join(" ")];
  });
  fs.writeFileSync(P("forget-queue.tsv"), "# EPS condition-pass chats: every answer is saved in pathways/conditions/raw. The maintainer may delete these chats in OpenEvidence (rows marked 'saved'); nothing deletes them automatically.\n" +
    "condition_run\tfinished_utc\tlocal_copies\tn_chats\tchat_ids\n" + rows.map(r => r.join("\t")).join("\n") + "\n");
}

async function main() {
  const keys = LIST.filter(c => !ONLY || ONLY.includes(c.id)).flatMap(c => RUNS.map(r => key(c.id, r)));
  log(`${keys.length} condition runs (${RUNS.join(",")}); max asks ${MAX_ASKS} (made so far ${asksMade()}); hour budget ${BUDGET}`);
  const client = await connect();
  const auth = await call(client, "oe_auth_status", {});
  if (!auth.authenticated) throw new Error("relay not logged in — stopping (no asks made)");
  const account = auth.user?.email || null;
  let lastAsk = 0, holdUntil = 0, throttles = 0, errors = 0, halted = null;
  for (;;) {
    for (const k of keys) {
      const x = S[k];
      if (!x || !PENDING.has(x.status)) continue;
      try {
        const a = await call(client, "oe_article_get", { article_id: x.article_id });
        if (PENDING.has(a.status)) { x.status = a.status; continue; }
        if (a.status === "success") finish(k, a); else { x.status = "error"; x.error = JSON.stringify(a).slice(0, 300); log(`${k} ended with status ${a.status}`); }
        ledgerAppend({ article_id: x.article_id, status: x.status, done_at: new Date().toISOString() });
        writeForgetQueue();
      } catch (e) { log(`poll error ${k}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    const inflight = keys.filter(k => needs(k) === "wait").length;
    const next = keys.find(k => needs(k) === "ask");
    if (next && asksMade() >= MAX_ASKS && !halted) { halted = `ask cap ${MAX_ASKS} reached`; log(`ASK CAP reached (${asksMade()}): no further asks; draining in-flight`); }
    if (!halted && next && inflight < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = accountAsksLastHour(account);
      if (win && win.length >= BUDGET) holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000;
      else {
        try {
          const q = buildQuestion(next.split(".")[0]);
          if (q.length > Q_CAP) throw new Error(`question ${q.length} chars > ${Q_CAP}`);
          const r = await call(client, "oe_ask", { question: q, model_profile_name: "snow" });
          if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
          const prev = S[next];
          S[next] = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), attempts: (prev?.attempts || 0) + 1, chars: q.length,
            history: [...(prev?.history || []), ...(prev?.article_id ? [{ article_id: prev.article_id, status: prev.status, asked_at: prev.asked_at }] : [])] };
          save(); lastAsk = Date.now(); throttles = 0; errors = 0;
          ledgerAppend({ kind: "condition", name: next, article_id: r.article_id, account, asked_at: S[next].asked_at, chars: q.length, status: "pending" });
          log(`asked ${next} -> ${r.article_id}; ${q.length} chars; asks_last_hour=${r.ask_pacing?.asks_last_hour}`);
        } catch (e) {
          const msg = String(e.message);
          if (/\b429\b|throttled/i.test(msg)) { holdUntil = Date.now() + Math.min(15, 3 * 2 ** throttles++) * 60_000; log(`throttled on ${next}; retrying later`); }
          else if (++errors < 4) { holdUntil = Date.now() + 120_000; log(`ask error on ${next}: ${msg.slice(0, 200)}`); }
          else { halted = msg.slice(0, 300); log(`ASK FAILED on ${next}: ${halted} -- halting new asks`); }
        }
        continue;
      }
    }
    const st = keys.map(needs);
    if (st.every(x => x === "finished" || x === "failed")) break;
    if (halted && !st.includes("wait")) break;
    await sleep(20_000);
  }
  const tally = {}; keys.forEach(k => { const v = needs(k); tally[v] = (tally[v] || 0) + 1; });
  log(halted ? `stopped: ${halted}` : "all done", JSON.stringify(tally), `asks made ${asksMade()}`);
  writeForgetQueue();
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (process.argv.includes("--status")) { const t = {}; Object.keys(S).forEach(k => { const v = needs(k); t[v] = (t[v] || 0) + 1; }); console.log(JSON.stringify({ asks_made: asksMade(), ...t })); process.exit(0); }
  if (process.argv.includes("--preview")) { for (const c of LIST.filter(c => !ONLY || ONLY.includes(c.id))) { const q = buildQuestion(c.id); console.log(`== ${c.id} ${q.length} chars\n${q}\n`); } process.exit(0); }
  main().then(() => process.exit(0), e => { console.error(String(e.stack || e)); process.exit(1); });
}
