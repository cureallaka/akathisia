// Akathisia / EPS relevance, schema v2.x, asked in FRESH OpenEvidence threads (one Snow ask per compound).
// Why not pass3's t5: the maintainer deleted every compound thread on 2026-10-03, so an in-thread follow-up can no
// longer see its graph; each ask therefore carries a compact digest of the compound's merged graph
// (tools/graph-digest.mjs) and the node ids it may anchor to. Pre-registration + amendment:
// AKATHISIA_SCHEMA_V2_REGISTRATION.md. The v1 archive and pass3-state.json are never touched.
// Data folder from PATHWAYS_ROOT (tools/pathways-root.mjs; unset, pathways/ as before) — the prompts always
// come from HOME, so every item set is asked exactly the same questions.
// Outputs: akathisia/<id>.json (record), audit/raw/<id>.ak2.md + .ak2.citations.json (raw answer + OE refs),
// akathisia-v2-state.json (state), ask-ledger.json (every ask), akathisia-v2-forget-queue.tsv (chats the maintainer
// may delete once saved — this tool never deletes anything).
// usage: node tools/ak2.mjs --prompt AKATHISIA_PROMPT_V2_1.txt --only seleg,ara290,5ht2c [--concurrency 4] [--gap 30] [--hour-budget 42]
//        node tools/ak2.mjs --prompt ... --eps-candidates      (the 118 ids of data/eps-rollup.json)
//        node tools/ak2.mjs --status | --preview --only seleg
//        --tag v22   writes NOTHING into the banked paths: state akathisia-<tag>-state.json, records
//                    akathisia-<tag>/<id>.json, raws audit/raw/<tag>/ — used for the v2.2 probe so the
//                    banked v2.1 records, their raws and their state are never touched (registration v2.2).
//        --list f    ids from a JSON array file (used for the 2026-10-16 full-coverage batch list).
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, sleep, accountAsksLastHour } from "./oe-client.mjs";
import { extractJson } from "./parse.mjs";
import { digest } from "./graph-digest.mjs";
import { ledgerAppend } from "./oe-ask.mjs";
import { HOME, ROOT } from "./pathways-root.mjs";

const P = (...p) => path.join(ROOT, ...p);
const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const CONC = +arg("concurrency", 4), GAP = +arg("gap", 30) * 1000, BUDGET = +arg("hour-budget", 42);
const MAX_ATTEMPTS = 2, Q_CAP = 6000;
const PROMPT_FILE = arg("prompt", "AKATHISIA_PROMPT_V2_1.txt");
const TEMPLATE = fs.readFileSync(path.join(HOME, PROMPT_FILE), "utf8");
const STATES = ["acute", "tardive", "withdrawal", "chronic_persistent"];
const TAG = arg("tag", null); // tagged runs are fully side-car: banked records/state/raws are never read-write
const STATE_FILE = TAG ? `akathisia-${TAG}-state.json` : "akathisia-v2-state.json";
const REC_DIR = TAG ? `akathisia-${TAG}` : "akathisia";
const RAW_DIR = TAG ? `audit/raw/${TAG}` : "audit/raw";
for (const d of [REC_DIR, RAW_DIR, "audit/raw/old", ...(TAG ? [`${RAW_DIR}/old`] : [])]) fs.mkdirSync(P(d), { recursive: true });

const items = readJson(P("items.json"), []);
const byId = new Map(items.map(it => [it.id, it]));
const stateFile = P(STATE_FILE);
const S = readJson(stateFile, {});
const save = () => writeJson(stateFile, S);
const ONLY = process.argv.includes("--eps-candidates") ? readJson(P("data", "eps-rollup.json"), {}).candidates.map(c => c.id)
  : arg("list") ? readJson(P(arg("list")), [])
  : arg("only") ? arg("only").split(",") : null;

export function buildQuestion(id) {
  const it = byId.get(id);
  const fixed = TEMPLATE.replaceAll("{{NAME}}", it.name).replace("{{GRAPH}}", "");
  const d = digest(ROOT, id, Q_CAP - fixed.length - 150);
  const q = TEMPLATE.replaceAll("{{NAME}}", it.name).replace("{{GRAPH}}", d.text);
  return { question: q, digest: { nodes: d.nodes, edges: d.edges, core_edges: d.core_edges, eps_nodes: d.eps } };
}

// shape check for v2.1: neutral per-state evidence, no verdict enums (see the registration's amendment)
const EVIDENCE_STATUS = new Set(["documented", "insufficient", "studied_not_found", "not_studied", "conflicting"]);
export function shapeErrors(p) {
  const errs = [];
  if (!p || typeof p !== "object") return ["not an object"];
  if (!String(p.akathisia_version || "").startsWith("2.")) errs.push(`akathisia_version ${p.akathisia_version}`);
  if (!Array.isArray(p.eps_inventory)) errs.push("eps_inventory not an array");
  const st = p.states;
  if (!st || typeof st !== "object" || Array.isArray(st)) errs.push("states not an object");
  else for (const s of STATES) {
    const x = st[s];
    if (!x) { errs.push(`state ${s} missing`); continue; }
    if (!EVIDENCE_STATUS.has(x.evidence_status)) errs.push(`state ${s} evidence_status ${x.evidence_status}`);
    if (!Array.isArray(x.findings)) errs.push(`state ${s} findings not an array`);
  }
  for (const k of ["mechanisms", "biomarkers", "human_reports"]) if (p[k] != null && !Array.isArray(p[k])) errs.push(`${k} not an array`);
  return errs;
}

const PENDING = new Set(["pending", "running"]);
const RETRY = new Set(["truncated", "parse_failed", "wrong_shape", "error"]);
function needs(id) {
  const x = S[id];
  if (!x) return "ask";
  if (PENDING.has(x.status)) return "wait";
  if (RETRY.has(x.status) && (x.attempts || 0) < MAX_ATTEMPTS) return "ask";
  return x.status === "done" ? "finished" : "failed";
}

function finish(id, a) {
  const s = S[id];
  const raw = P(RAW_DIR, `${id}.ak2.md`);
  if (fs.existsSync(raw)) fs.renameSync(raw, P(`${RAW_DIR}/old`, `${id}.ak2.${fs.statSync(raw).mtimeMs.toFixed(0)}.md`));
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, raw); else fs.writeFileSync(raw, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P(RAW_DIR, `${id}.ak2.citations.json`));
  s.done_at = new Date().toISOString();
  try {
    const md = fs.readFileSync(raw, "utf8");
    const p = extractJson(md);
    const errs = shapeErrors(p);
    if (errs.length) { s.status = "wrong_shape"; s.shape_errors = errs.slice(0, 8); log(`${id}: wrong shape: ${errs.slice(0, 3).join("; ")}`); return; }
    const fence = md.lastIndexOf("```");
    Object.assign(p, { _article_id: s.article_id, _prompt: PROMPT_FILE, _asked_at: s.asked_at, _digest: s.digest, _summary: fence >= 0 ? md.slice(fence + 3).trim().slice(0, 1500) : "" });
    writeJson(P(REC_DIR, `${id}.json`), p);
    s.counts = { inventory: p.eps_inventory.length, states: STATES.map(k => `${k}:${p.states[k].evidence_status}/${p.states[k].findings.length}`).join(","),
      mechanisms: (p.mechanisms || []).length, biomarkers: (p.biomarkers || []).length, human_reports: (p.human_reports || []).length };
    s.status = p._truncated ? "truncated" : "done";
    log(`${s.status === "truncated" ? "TRUNCATED" : "done"} ${id}: ${JSON.stringify(s.counts)}`);
  } catch (e) {
    s.status = "parse_failed"; s.error = String(e.message).slice(0, 200);
    log(`PARSE FAILED ${id}: ${s.error}`);
  }
}

function writeForgetQueue() {
  const rows = Object.entries(S).filter(([id]) => ["finished", "failed"].includes(needs(id))).map(([id, s]) => {
    const chats = [...(s.history || []).map(h => h.article_id), s.article_id].filter(Boolean);
    return [id, byId.get(id)?.name || id, s.done_at || "", fs.existsSync(P(RAW_DIR, `${id}.ak2.md`)) ? "saved" : "MISSING-LOCAL-COPY", chats.length, chats.join(" ")];
  }).sort((a, b) => a[2].localeCompare(b[2]));
  const qf = TAG ? `akathisia-${TAG}-forget-queue.tsv` : "akathisia-v2-forget-queue.tsv";
  fs.writeFileSync(P(qf), `# Akathisia fresh-thread chats${TAG ? ` (tag ${TAG})` : " v2"}: every answer below is saved in this data folder's ${RAW_DIR} (<id>.ak2.md). The maintainer may delete these chats in OpenEvidence to free stored-chat slots (only rows marked 'saved'). Nothing deletes them automatically.\n` +
    "compound\tname\tfinished_utc\tlocal_copies\tn_chats\tchat_ids\n" + rows.map(r => r.join("\t")).join("\n") + "\n");
  return rows.length;
}

const eligible = () => (ONLY || []).filter(id => byId.has(id) && fs.existsSync(P("graphs2", `${id}.json`)));

async function main() {
  const ids = eligible();
  if (!ids.length) throw new Error("no items: pass --only or --eps-candidates");
  log(`${ids.length} items; prompt ${PROMPT_FILE}; concurrency ${CONC}, gap ${GAP / 1000}s, hour budget ${BUDGET}`);
  const client = await connect();
  const auth = await call(client, "oe_auth_status", {});
  if (!auth.authenticated) throw new Error("relay not logged in — stopping (no asks made)");
  const account = auth.user?.email || null;
  log(`account ${account}`);
  let lastAsk = 0, holdUntil = 0, throttles = 0, errors = 0, halted = null, holdLogged = 0;
  const hhmm = t => new Date(t).toISOString().slice(11, 19);
  for (;;) {
    for (const id of ids) {
      const x = S[id];
      if (!x || !PENDING.has(x.status)) continue;
      try {
        const a = await call(client, "oe_article_get", { article_id: x.article_id });
        if (PENDING.has(a.status)) { x.status = a.status; continue; }
        if (a.status === "success") finish(id, a);
        else { x.status = "error"; x.error = JSON.stringify(a).slice(0, 300); log(`${id} ended with status ${a.status}`); }
        ledgerAppend({ article_id: x.article_id, status: x.status, done_at: new Date().toISOString() });
        writeForgetQueue();
      } catch (e) { log(`poll error ${id}: ${String(e.message).slice(0, 120)}`); }
    }
    save();
    const inflight = ids.filter(id => needs(id) === "wait").length;
    const next = ids.find(id => needs(id) === "ask");
    if (!halted && next && inflight < CONC && Date.now() - lastAsk >= GAP && Date.now() >= holdUntil) {
      const win = accountAsksLastHour(account);
      if (win && win.length >= BUDGET) {
        holdUntil = win[win.length - BUDGET] + 3_600_000 + 5000;
        if (holdUntil - holdLogged > 120_000) { log(`hour budget: ${win.length}/${BUDGET} asks in the last hour (this account, all sessions); next ask ~${hhmm(holdUntil)}`); holdLogged = holdUntil; }
      } else {
        try {
          const f = buildQuestion(next);
          if (f.question.length > Q_CAP) throw new Error(`question ${f.question.length} chars > ${Q_CAP}`);
          const r = await call(client, "oe_ask", { question: f.question, model_profile_name: "snow" });
          if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
          const prev = S[next];
          S[next] = { status: "pending", article_id: r.article_id, asked_at: new Date().toISOString(), attempts: (prev?.attempts || 0) + 1,
            digest: f.digest, chars: f.question.length, prompt: PROMPT_FILE,
            history: [...(prev?.history || []), ...(prev?.article_id ? [{ article_id: prev.article_id, status: prev.status, asked_at: prev.asked_at }] : [])] };
          save(); lastAsk = Date.now(); throttles = 0; errors = 0;
          ledgerAppend({ kind: "akathisia_v2", name: next, article_id: r.article_id, account, asked_at: S[next].asked_at, chars: f.question.length, status: "pending", prompt: PROMPT_FILE });
          log(`asked ${next} (${byId.get(next).name}) -> ${r.article_id}; ${f.question.length} chars; asks_last_hour=${r.ask_pacing?.asks_last_hour}`);
        } catch (e) {
          const msg = String(e.message);
          if (/\b429\b|throttled/i.test(msg)) {
            const s = +(/available in (\d+) seconds/i.exec(msg) || [])[1] || 0;
            holdUntil = Date.now() + Math.max(s * 1000, Math.min(15, 3 * 2 ** throttles++) * 60_000);
            log(`throttled on ${next} (${throttles} in a row); retrying at ${hhmm(holdUntil)}`);
          } else if (/not logged in|authenticat|extension.*not connected|relay/i.test(msg)) {
            halted = msg.slice(0, 300); log(`RELAY PROBLEM on ${next}: ${halted} -- halting new asks, draining in-flight`);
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
    const canAsk = !halted && next && inflight < CONC;
    await sleep(Math.min(30_000, canAsk ? Math.max(2000, lastAsk + GAP - Date.now(), holdUntil - Date.now()) : 30_000));
  }
  const tally = {}; ids.forEach(id => { const k = needs(id); tally[k] = (tally[k] || 0) + 1; });
  log(halted ? `stopped early: ${halted}` : "all done", JSON.stringify(tally), `${writeForgetQueue()} threads in ${TAG ? `akathisia-${TAG}-forget-queue.tsv` : "akathisia-v2-forget-queue.tsv"}`);
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) {
  if (process.argv.includes("--status")) {
    const t = {}; (ONLY ? eligible() : Object.keys(S)).forEach(id => { const k = needs(id); t[k] = (t[k] || 0) + 1; });
    console.log(JSON.stringify({ remaining: Object.entries(t).filter(([k]) => k !== "finished" && k !== "failed").reduce((s, [, v]) => s + v, 0), ...t }));
    process.exit(0);
  }
  if (process.argv.includes("--preview")) {
    for (const id of eligible()) { const f = buildQuestion(id); console.log(`== ${id} ${f.question.length} chars ${JSON.stringify(f.digest)}\n${f.question}\n`); }
    process.exit(0);
  }
  main().then(() => process.exit(0), e => { console.error(String(e.stack || e)); process.exit(1); });
}
