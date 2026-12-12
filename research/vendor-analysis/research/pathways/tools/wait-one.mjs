import { connect, waitArticle } from "./oe-client.mjs";
const id = process.argv[2];
const c = await connect();
const a = await waitArticle(c, id);
console.log(JSON.stringify({ status: a.status, answerPath: a.artifacts?.answerPath, citations: a.artifacts?.citationCount }));
await c.close();
process.exit(0);
