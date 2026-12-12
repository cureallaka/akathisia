// Fire one or more fresh-thread Snow asks and bank each answer verbatim, with its article id, in one directory.
// Every ask is appended to ask-ledger.json (pathways root) the moment OpenEvidence returns an article id, so
// provenance survives a crash. Refuses to ask when the relay is not logged in or the account's rolling-hour
// count (all sessions, this account) would exceed --hour-budget. Never retries on its own.
// usage: node tools/oe-ask.mjs --kind consult --dir conditions/consults c1-condition-schema c2-... [--hour-budget 42]
//   reads  <dir>/<name>.question.txt
//   writes <dir>/<name>.md (answer as streamed), <name>.citations.json (OE's reference list), <name>.meta.json
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, accountAsksLastHour, waitArticle } from "./oe-client.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const LEDGER = path.join(ROOT, "ask-ledger.json");
const MAX_CHARS = 6000;

export function ledgerAppend(entry) {
  const l = fs.existsSync(LEDGER) ? JSON.parse(fs.readFileSync(LEDGER, "utf8")) : [];
  const i = l.findIndex(x => x.article_id && x.article_id === entry.article_id);
  if (i >= 0) l[i] = { ...l[i], ...entry }; else l.push(entry);
  fs.writeFileSync(LEDGER + ".tmp", JSON.stringify(l, null, 1)); fs.renameSync(LEDGER + ".tmp", LEDGER);
}

// copy the answer + OE reference list out of the MCP's temp artifacts into <dir>/<name>.*
export function bank(a, dir, name) {
  const md = path.join(dir, `${name}.md`);
  if (fs.existsSync(md)) fs.renameSync(md, path.join(dir, `${name}.${fs.statSync(md).mtimeMs.toFixed(0)}.prev.md`));
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, md); else fs.writeFileSync(md, a.extracted_answer_raw || "");
  const cj = a.artifacts?.citationsJsonPath;
  if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, path.join(dir, `${name}.citations.json`));
  return md;
}

async function main() {
  const arg = (k, d) => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : d; };
  const kind = arg("kind", "consult"), dir = path.join(ROOT, arg("dir", "conditions/consults")), budget = +arg("hour-budget", 42);
  const flags = new Set(["--kind", "--dir", "--hour-budget"]);
  const names = process.argv.slice(2).filter((x, i, a) => !x.startsWith("--") && !flags.has(a[i - 1]));
  const qs = names.map(n => ({ name: n, q: fs.readFileSync(path.join(dir, `${n}.question.txt`), "utf8").trim() }));
  for (const { name, q } of qs) if (q.length > MAX_CHARS) throw new Error(`${name}: ${q.length} chars > ${MAX_CHARS}`);
  const client = await connect();
  const auth = await call(client, "oe_auth_status", {});
  if (!auth.authenticated) throw new Error("relay not logged in: " + JSON.stringify(auth).slice(0, 200));
  const account = auth.user?.email;
  const win = accountAsksLastHour(account) || [];
  if (win.length + qs.length > budget) throw new Error(`hour budget: ${win.length} asks in the last hour + ${qs.length} > ${budget}`);
  const pending = [];
  for (const { name, q } of qs) {
    const r = await call(client, "oe_ask", { question: q, model_profile_name: "snow" });
    if (!r.article_id) throw new Error(`${name}: no article id: ${JSON.stringify(r).slice(0, 200)}`);
    const meta = { kind, name, article_id: r.article_id, account, asked_at: new Date().toISOString(), chars: q.length, status: "pending" };
    ledgerAppend(meta); fs.writeFileSync(path.join(dir, `${name}.meta.json`), JSON.stringify(meta, null, 1));
    console.log(`asked ${name} -> ${r.article_id} (asks_last_hour=${r.ask_pacing?.asks_last_hour})`);
    pending.push(meta);
    await new Promise(res => setTimeout(res, 20000));
  }
  for (const meta of pending) {
    const a = await waitArticle(client, meta.article_id, { everyMs: 30000, maxMs: 45 * 60 * 1000 });
    meta.status = a.status; meta.done_at = new Date().toISOString();
    if (a.status === "success") meta.answer_file = path.relative(ROOT, bank(a, dir, meta.name)).replaceAll("\\", "/");
    ledgerAppend(meta); fs.writeFileSync(path.join(dir, `${meta.name}.meta.json`), JSON.stringify(meta, null, 1));
    console.log(`${meta.name}: ${a.status}${meta.answer_file ? " -> " + meta.answer_file : ""}`);
  }
  await client.close();
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) main().then(() => process.exit(0), e => { console.error(String(e.stack || e)); process.exit(1); });
