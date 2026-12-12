// Minimal stdio client for a local openevidence-mcp server (the same servers Claude uses).
import os from "node:os";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";
import { Client } from "file:///<home>/akathisia/openevidence-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///<home>/akathisia/openevidence-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";

// Which local install to drive. Each install runs its own browser relay: OE-1 (relay 8787) and OE-2
// (relay 8788). Every vendor-pathways thread was asked through OE-2, so follow-ups must go through OE-2.
// The server reads its relay port only from the environment, so pass it explicitly.
const INSTALLS = {
  "oe-1": { dir: "<home>/akathisia/openevidence-mcp", port: "8787" },
  "oe-2": { dir: "<home>/akathisia/openevidence-mcp2", port: "8788" },
};
export const OE_INSTALL = process.env.OE_INSTALL || "oe-2";

export async function connect() {
  const inst = INSTALLS[OE_INSTALL];
  if (!inst) throw new Error(`unknown OE_INSTALL ${OE_INSTALL}`);
  const transport = new StdioClientTransport({
    command: "node",
    args: [`${inst.dir}/dist/server.js`],
    env: { ...process.env, OE_MCP_RELAY_PORT: inst.port },
    stderr: "ignore",
  });
  const client = new Client({ name: "vendor-pathways-batch", version: "0.1.0" });
  await client.connect(transport);
  return client;
}

export async function call(client, name, args) {
  const r = await client.callTool({ name, arguments: args }, undefined, { timeout: 15 * 60 * 1000 });
  const text = (r.content || []).map(c => c.text || "").join("");
  if (r.isError) throw new Error(`${name}: ${text.slice(0, 500)}`);
  try { return JSON.parse(text); } catch { return { raw: text }; }
}

export const sleep = ms => new Promise(r => setTimeout(r, ms));

// OpenEvidence throttles an account at ~50 asks per rolling hour (429 "throttled"), and that pool is shared
// with every other session on the account. The MCP logs each ask in its ask_log table; this returns the
// ask timestamps (ms) of the last hour across all sessions, or null if the log can't be read.
const ASK_DB = path.join(process.env.OE_MCP_ROOT_DIR || path.join(os.homedir(), ".openevidence-mcp"), "db", "oe.sqlite");
// The limit is per account and both installs log into the same ask_log, so pass the account (email) the
// runner uses; without it every account's asks are counted, which over-throttles.
export function accountAsksLastHour(account = null) {
  try {
    const db = new DatabaseSync(ASK_DB, { readOnly: true });
    try {
      const since = Date.now() - 3_600_000;
      const rows = account
        ? db.prepare("SELECT asked_at FROM ask_log WHERE account = ? AND asked_at > ? ORDER BY asked_at").all(account, since)
        : db.prepare("SELECT asked_at FROM ask_log WHERE asked_at > ? ORDER BY asked_at").all(since);
      return rows.map(r => Number(r.asked_at));
    }
    finally { db.close(); }
  } catch { return null; }
}

// Poll until the article leaves pending/running; returns the final payload.
export async function waitArticle(client, id, { everyMs = 30000, maxMs = 60 * 60 * 1000 } = {}) {
  const t0 = Date.now();
  for (;;) {
    const a = await call(client, "oe_article_get", { article_id: id });
    if (!["pending", "running"].includes(a.status)) return a;
    if (Date.now() - t0 > maxMs) return a;
    await sleep(everyMs);
  }
}
