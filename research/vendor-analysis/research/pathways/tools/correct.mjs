// One targeted correction turn ("t7") for an item whose finalized graph was found wrong on review, continuing the
// item's own OpenEvidence thread after its finalize answer. The prompt is written by hand for the item
// (audit/<id>.t7.prompt.txt) and names the exact faults with the evidence. Saves audit/raw/<id>.t7.md and
// patches/<id>.t7.json; apply-patches.mjs merges t7 after t6. State in correction-state.json.
// usage: node tools/correct.mjs --only <id>
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { connect, call, accountAsksLastHour, waitArticle } from "./oe-client.mjs";
import { extractJson } from "./parse.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const P = (...p) => path.join(ROOT, ...p);
const readJson = (f, d) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : d;
const writeJson = (f, v) => { fs.writeFileSync(f + ".tmp", JSON.stringify(v, null, 1)); fs.renameSync(f + ".tmp", f); };
const log = (...a) => console.log(new Date().toISOString().slice(11, 19), ...a);
const arg = k => { const i = process.argv.indexOf(`--${k}`); return i > 0 ? process.argv[i + 1] : null; };

const id = arg("only");
if (!id) { console.error("usage: node tools/correct.mjs --only <id>"); process.exit(1); }
const question = fs.readFileSync(P("audit", `${id}.t7.prompt.txt`), "utf8");
const tip = readJson(P("pass3-state.json"), {})[id]?.t4?.article_id; // the finalize answer
if (!tip) { console.error(`${id}: no finalize answer to follow`); process.exit(1); }
const stateFile = P("correction-state.json");
const S = readJson(stateFile, {});
const s = S[id] ||= {};

const client = await connect();
const account = (await call(client, "oe_auth_status", {})).user?.email || null;
if (!s.t7?.article_id) {
  const win = accountAsksLastHour(account);
  if (win && win.length >= 42) { log(`hour budget reached (${win.length}); try again later`); process.exit(2); }
  const r = await call(client, "oe_ask", { question, model_profile_name: "snow", original_article_id: tip });
  if (!r.article_id) throw new Error("no article_id: " + JSON.stringify(r).slice(0, 200));
  s.t7 = { status: "pending", article_id: r.article_id, follows: tip, asked_at: new Date().toISOString() };
  writeJson(stateFile, S);
  log(`asked ${id} t7 -> ${r.article_id} (follows ${tip})`);
}
const a = await waitArticle(client, s.t7.article_id);
if (a.status !== "success") { s.t7.status = a.status || "error"; writeJson(stateFile, S); log(`${id} t7 ended with status ${a.status}`); process.exit(1); }
const raw = P("audit", "raw", `${id}.t7.md`);
const src = a.artifacts?.answerPath;
if (src && fs.existsSync(src)) fs.copyFileSync(src, raw); else fs.writeFileSync(raw, a.extracted_answer_raw || "");
const cj = a.artifacts?.citationsJsonPath;
if (cj && fs.existsSync(cj)) fs.copyFileSync(cj, P("audit", "raw", `${id}.t7.citations.json`));
const md = fs.readFileSync(raw, "utf8"), p = extractJson(md);
if (!p || !["add_nodes", "add_edges", "revise", "retract"].some(k => Array.isArray(p[k]))) { s.t7.status = "not_a_patch"; writeJson(stateFile, S); log(`${id} t7: not a patch`); process.exit(1); }
for (const k of ["add_nodes", "add_edges", "revise", "retract", "searched_not_found"]) if (!Array.isArray(p[k])) p[k] = [];
p.add_edges = p.add_edges.filter(e => e.source || e.target || !e.note);
const fence = md.lastIndexOf("```");
Object.assign(p, { _turn: "t7", _article_id: s.t7.article_id, _summary: fence >= 0 ? md.slice(fence + 3).trim().slice(0, 1500) : "" });
writeJson(P("patches", `${id}.t7.json`), p);
Object.assign(s.t7, { status: p._truncated ? "truncated" : "done", done_at: new Date().toISOString(),
  counts: { add_nodes: p.add_nodes.length, add_edges: p.add_edges.length, revise: p.revise.length, retract: p.retract.length } });
writeJson(stateFile, S);
log(`done ${id} t7: ${JSON.stringify(s.t7.counts)}`);
await client.close();
process.exit(0);
