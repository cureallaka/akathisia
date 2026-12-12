// one-off: wait for every audit article in audit/articles.json and copy each answer to audit/<key>.md
import fs from "node:fs";
import { connect, waitArticle } from "../tools/oe-client.mjs";
const arts = JSON.parse(fs.readFileSync("audit/articles.json", "utf8"));
const c = await connect();
await Promise.all(Object.entries(arts).map(async ([k, id]) => {
  const a = await waitArticle(c, id, { everyMs: 30000 });
  const src = a.artifacts?.answerPath;
  if (src && fs.existsSync(src)) fs.copyFileSync(src, `audit/${k}.md`);
  console.log(k, a.status, src ? fs.statSync(src).size : 0);
}));
await c.close(); process.exit(0);
