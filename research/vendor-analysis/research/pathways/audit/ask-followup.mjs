// one-off: ask a Snow follow-up from a prompt file; prints the new article id
import fs from "node:fs";
import { connect, call } from "../tools/oe-client.mjs";
const [orig, file] = process.argv.slice(2);
const c = await connect();
const r = await call(c, "oe_ask", { question: fs.readFileSync(file, "utf8"), model_profile_name: "snow", original_article_id: orig });
console.log(JSON.stringify({ article_id: r.article_id, status: r.status, ask_pacing: r.ask_pacing }));
await c.close(); process.exit(0);
