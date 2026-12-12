// oe-client - a zero-dependency MCP-over-stdio client for the openevidence-mcp
// server. This is the Phase 0 unlock: cite-oe.mjs used to say a Node script
// "cannot and must not" drive OE, and made the harness agent the ask driver -
// one agent turn per ask plus a shell call to --record-ask. That reasoning was
// half right: the real constraint is SERIALISATION (one ask at a time through
// the single logged-in tab), not which process makes the call. The MCP server
// is itself a Node process driving that relay; a script that spawns it is
// exactly equivalent and costs no harness turn.
//
// Wire format: newline-delimited JSON-RPC 2.0 over the child's stdin/stdout.
//   1. -> initialize  {protocolVersion, capabilities, clientInfo}
//   2. <- result      {protocolVersion, serverInfo, ...}
//   3. -> notifications/initialized
//   4. -> tools/call  {name, arguments}   <-> result / error
//
// ONE server process is reused for the whole run; do not respawn per ask.
// Calls are serialised by the caller (cite-oe --run) - this client does not
// pipeline, so request ids are a formality kept for correctness anyway.
//
// Verified working shapes (measured against openevidence-mcp 1.26.0):
//   oe_health  args: {}
//   oe_ask     args: { question, wait_for_completion: true, timeout_sec: 180,
//                      crossref_validate: true }
//              -> { article_id, status, artifacts: { citationsJsonPath, ... } }
// Result payloads arrive both as content[0].text (JSON string) and as
// structuredContent; we prefer structuredContent and fall back to the text.
import { spawn } from 'node:child_process';
import { createInterface } from 'node:readline';
import { sleep } from './core.mjs';

const PROTOCOL_VERSION = '2024-11-05';
const START_TIMEOUT_MS = 30_000;
const HEALTH_TIMEOUT_MS = 20_000;

export class OeClient {
  constructor({ serverPath, onEvent = () => {} } = {}) {
    if (!serverPath) throw new Error('OeClient: serverPath is required');
    this.serverPath = serverPath;
    this.onEvent = onEvent; // (obj) => void, for the run log
    this.child = null;
    this.nextId = 1;
    this.pending = new Map(); // id -> { resolve, reject, timer }
    this.buf = '';
    this.dead = false;
  }

  start() {
    if (this.child) return;
    this.child = spawn(process.execPath, [this.serverPath], {
      stdio: ['pipe', 'pipe', 'pipe'],
      windowsHide: true,
    });
    this.child.stdout.setEncoding('utf8');
    const rl = createInterface({ input: this.child.stdout });
    rl.on('line', (line) => this.#handleLine(line));
    this.child.stderr.setEncoding('utf8');
    this.child.stderr.on('data', (chunk) => {
      // Server logs go to stderr; keep them off our stdout but record the tail.
      for (const line of String(chunk).split(/\r?\n/)) {
        if (line.trim()) this.onEvent({ kind: 'server-stderr', line });
      }
    });
    this.child.on('exit', (code) => {
      this.dead = true;
      for (const [, p] of this.pending) {
        clearTimeout(p.timer);
        p.reject(new Error(`oe server exited (code ${code}) while a call was pending`));
      }
      this.pending.clear();
    });
  }

  async initialize() {
    this.start();
    const res = await this.#request('initialize', {
      protocolVersion: PROTOCOL_VERSION,
      capabilities: {},
      clientInfo: { name: 'akapath-cite-oe', version: '0.1.0' },
    }, START_TIMEOUT_MS);
    this.#notify('notifications/initialized');
    this.serverInfo = res?.serverInfo ?? null;
    return this.serverInfo;
  }

  async call(tool, args, timeoutMs = 300_000) {
    if (this.dead) throw new Error('oe server is not running');
    this.start();
    const res = await this.#request('tools/call', { name: tool, arguments: args }, timeoutMs);
    if (res?.isError) {
      const text = res?.content?.find((c) => c.type === 'text')?.text || 'unknown tool error';
      const err = new Error(text);
      err.isToolError = true;
      throw err;
    }
    if (res?.structuredContent && typeof res.structuredContent === 'object') return res.structuredContent;
    const text = res?.content?.find((c) => c.type === 'text')?.text;
    if (typeof text === 'string') {
      try { return JSON.parse(text); } catch { return text; }
    }
    return res;
  }

  async health() {
    return this.call('oe_health', {}, HEALTH_TIMEOUT_MS);
  }

  async ask(question, { timeoutSec = 180 } = {}) {
    return this.call('oe_ask', {
      question,
      wait_for_completion: true,
      timeout_sec: timeoutSec,
      crossref_validate: true,
    }, (timeoutSec + 60) * 1000);
  }

  async stop() {
    if (!this.child) return;
    const c = this.child;
    this.child = null;
    try { c.stdin.end(); } catch {}
    await sleep(500);
    try { c.kill(); } catch {}
  }

  #notify(method, params) {
    const msg = { jsonrpc: '2.0', method };
    if (params !== undefined) msg.params = params;
    this.child.stdin.write(JSON.stringify(msg) + '\n');
  }

  #request(method, params, timeoutMs) {
    const id = this.nextId++;
    const msg = { jsonrpc: '2.0', id, method };
    if (params !== undefined) msg.params = params;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new Error(`${method} timed out after ${timeoutMs}ms`));
      }, timeoutMs);
      this.pending.set(id, { resolve, reject, timer });
      this.child.stdin.write(JSON.stringify(msg) + '\n');
    });
  }

  #handleLine(line) {
    const s = line.trim();
    if (!s) return;
    let msg;
    try { msg = JSON.parse(s); } catch { return; } // non-JSON noise: ignore
    if (msg.id === undefined || msg.id === null) return; // notification
    const p = this.pending.get(msg.id);
    if (!p) return;
    this.pending.delete(msg.id);
    clearTimeout(p.timer);
    if (msg.error) p.reject(new Error(`rpc ${msg.error.code}: ${msg.error.message}`));
    else p.resolve(msg.result);
  }
}
