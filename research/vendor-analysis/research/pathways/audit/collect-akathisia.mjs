// one-off (2026-10-03): read back the akathisia answers still running when that turn was dropped, so every
// chat on the delete list has a saved copy. Read-only: oe_article_get, no asks.
import fs from "node:fs";
import { connect, call } from "../tools/oe-client.mjs";
import { extractJson } from "../tools/parse.mjs";
const S = JSON.parse(fs.readFileSync("pass3-state.json", "utf8"));
const c = await connect();
for (const [id, s] of Object.entries(S)) {
  const x = s.t5;
  if (!x?.article_id || ["done", "truncated"].includes(x.status)) continue;
  const a = await call(c, "oe_article_get", { article_id: x.article_id, wait_for_completion: true, timeout_sec: 300 });
  const md = a.extracted_answer_raw || "";
  fs.writeFileSync(`audit/raw/${id}.t5.md`, md);
  try { const p = extractJson(md); Object.assign(p, { _turn: "t5", _article_id: x.article_id }); fs.writeFileSync(`akathisia/${id}.json`, JSON.stringify(p, null, 1)); x.status = "done"; }
  catch { x.status = "parse_failed"; }
  x.done_at = new Date().toISOString();
  console.log(id, a.status, x.status);
}
fs.writeFileSync("pass3-state.json", JSON.stringify(S, null, 1));
await c.close(); process.exit(0);
