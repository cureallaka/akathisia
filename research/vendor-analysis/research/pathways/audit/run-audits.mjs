// one-off: send AUDIT_PROMPT.txt as a Snow follow-up on each item's original thread, 30 s apart
import fs from "node:fs";
import { connect, call, sleep } from "../tools/oe-client.mjs";
const items = JSON.parse(fs.readFileSync("items.json", "utf8"));
const state = JSON.parse(fs.readFileSync("state.json", "utf8"));
const tpl = fs.readFileSync("AUDIT_PROMPT.txt", "utf8");
const c = await connect(); const out = {};
for (const id of process.argv.slice(2)) {
  const it = items.find(i => i.id === id);
  const r = await call(c, "oe_ask", { question: tpl.replace("{{NAME}}", it.name), model_profile_name: "snow", original_article_id: state[id].article_id });
  out[id] = r.article_id; console.log(id, r.article_id, JSON.stringify(r.ask_pacing));
  await sleep(30000);
}
fs.writeFileSync("audit/articles.json", JSON.stringify({ pine: "<id>", pine_turn3: "<id>", ...out }, null, 1));
await c.close(); process.exit(0);
