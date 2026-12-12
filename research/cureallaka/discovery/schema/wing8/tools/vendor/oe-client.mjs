// VENDORED (issuing session, 2026-10-02) from <work>/vendor-analysis/pathways/tools/oe-client.mjs -- outside the program folders, so it is copied here; do not edit below this header.
// Minimal stdio client for the local openevidence-mcp server (same server Claude uses).
import os from "node:os";
import path from "node:path";
import { DatabaseSync } from "node:sqlite";
import { Client } from "file:///<work>/openevidence-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/index.js";
import { StdioClientTransport } from "file:///<work>/openevidence-mcp/node_modules/@modelcontextprotocol/sdk/dist/esm/client/stdio.js";

export async function connect() {
  const transport = new StdioClientTransport({
    command: "node",
    args: ["<work>/openevidence-mcp/dist/server.js"],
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
export function accountAsksLastHour() {
  try {
    const db = new DatabaseSync(ASK_DB, { readOnly: true });
    try { return db.prepare("SELECT asked_at FROM ask_log WHERE asked_at > ? ORDER BY asked_at").all(Date.now() - 3_600_000).map(r => Number(r.asked_at)); }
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
