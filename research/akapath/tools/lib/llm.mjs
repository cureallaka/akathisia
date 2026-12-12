// OpenRouter client for stealth/ox-alpha. Single model, no fallbacks.
//
// Three guards this provider needs:
//
//  1. A local request ledger. `limit_remaining` comes back null from /auth/key, so
//     nothing warns you before a 429 lands mid-run and the run just looks broken.
//     The on-disk ledger is the only counter that exists, and it reserves BEFORE
//     the call, not after.
//  2. Patience, not failure. ox-alpha is a shared free pool: when it saturates,
//     every OpenRouter user gets 429 with limit_source "upstream_provider_shared_pool"
//     regardless of their own key. That is a wait, not an error - so the client
//     waits it out indefinitely and says so, rather than aborting the domain.
//  3. Huge max_tokens. A small cap does not truncate the answer, it deletes it:
//     the reasoning field eats the budget and the call returns 200 OK with
//     content: null, costing a request and returning nothing.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, sleep, nowISO } from './core.mjs';

// stealth/ox-alpha was retired mid-project; this is the id the corpus has been
// built on since, and it is served by both providers below.
export const MODEL = process.env.AKAPATH_MODEL || 'z-ai/glm-5.3-flash';

// Provider selection. OpenAI-compatible chat-completions either way, so the
// body/response handling below is shared; only the base URL and the key
// variable differ.
//
// OpenRouter is the default again. The migration to B.AI was made on the belief
// that OpenRouter had retired z-ai/glm-5.3-flash; it had not - the id is live
// there with the full 1.31M context. B.AI's free tier cost roughly 7x
// throughput (RPM 4 vs 18, concurrency 2 vs 3) and three consecutive passes
// produced zero records on it, against a metered cost on OpenRouter of a few
// dollars a night. B.AI is still selectable with AKAPATH_PROVIDER=bai; the
// streaming client and transport retries written for it are provider-agnostic
// and are kept.
export const PROVIDER = process.env.AKAPATH_PROVIDER || 'openrouter';
const ENDPOINTS = {
  bai: 'https://api.b.ai/v1/chat/completions',
  openrouter: 'https://openrouter.ai/api/v1/chat/completions',
};
const ENDPOINT = ENDPOINTS[PROVIDER] || ENDPOINTS.openrouter;
const apiKeyEnv = { bai: 'BAI_API_KEY', openrouter: 'OPENROUTER_API_KEY' };
const LEDGER = path.join(DIRS.runs, 'ledger.json');

// T5 (2026-09-23): the tracked, append-only spend record. runs/ledger.json
// stays the gitignored DAILY throttle; this JSONL file is tracked and survives
// the daily reset, so a cumulative cost record finally exists. One line per
// COMPLETED model call: ts, label, model, provider, prompt_tokens,
// completion_tokens, cost_usd. cost_usd comes from the provider's usage block
// when it returns one (OpenRouter returns `usage.cost` when the request asks
// for `usage: { include: true }`, which the streaming client already does via
// stream_options); otherwise null - never 0, because 0 would be a fabricated
// number. Spend before 2026-09-23 is not recoverable from disk (checked: the
// run records under runs/raw/ carry no per-call token or cost fields).
const spendLedgerPath = () => process.env.AKAPATH_SPEND_LEDGER || path.join(DIRS.runs, 'spend-ledger.jsonl');

export function appendSpendLine({ ts, label, model, provider, usage }) {
  try {
    const line = {
      ts,
      label,
      model,
      provider,
      prompt_tokens: usage?.prompt_tokens ?? null,
      completion_tokens: usage?.completion_tokens ?? null,
      cost_usd: usage?.cost ?? null,
    };
    fs.mkdirSync(path.dirname(spendLedgerPath()), { recursive: true });
    fs.appendFileSync(spendLedgerPath(), JSON.stringify(line) + '\n', 'utf8');
  } catch (e) {
    // A spend-record failure must never fail the model call itself.
    process.stderr.write(`    [spend-ledger] append failed: ${e.message}\n`);
  }
}

export const LIMITS = {
  perDay: Number(process.env.AKAPATH_RPD || 1000),
  perMinute: Number(process.env.AKAPATH_RPM || 18), // 20 is the cap; leave headroom
  concurrency: Number(process.env.AKAPATH_CONCURRENCY || 3),
  maxTokens: Number(process.env.AKAPATH_MAX_TOKENS || 100000),
  // 0 = wait forever for the pool to clear. Set minutes to give up eventually.
  maxWaitMs: Number(process.env.AKAPATH_MAX_WAIT_MIN || 0) * 60_000,
  poolBackoffCapMs: Number(process.env.AKAPATH_POOL_BACKOFF_CAP_S || 90) * 1000,
};

function loadLedger() {
  try { return JSON.parse(fs.readFileSync(LEDGER, 'utf8')); }
  catch { return { day: '', dayCount: 0, stamps: [], total: 0 }; }
}
function saveLedger(l) {
  fs.mkdirSync(DIRS.runs, { recursive: true });
  fs.writeFileSync(LEDGER, JSON.stringify(l, null, 2), 'utf8');
}

// Reserves one request slot, waiting if the per-minute window is full.
// Throws if the daily budget is exhausted - better a clean stop than a run
// that silently degrades into 429s halfway through.
async function reserve(label) {
  for (;;) {
    const l = loadLedger();
    const today = new Date().toISOString().slice(0, 10);
    if (l.day !== today) { l.day = today; l.dayCount = 0; }

    if (l.dayCount >= LIMITS.perDay) {
      throw new Error(`daily request budget exhausted (${l.dayCount}/${LIMITS.perDay}). Ledger: ${LEDGER}. Resets at UTC midnight, or raise AKAPATH_RPD if your key allows more.`);
    }

    const cutoff = Date.now() - 60_000;
    l.stamps = (l.stamps || []).filter((t) => t > cutoff);
    if (l.stamps.length >= LIMITS.perMinute) {
      const waitMs = l.stamps[0] + 60_000 - Date.now() + 250;
      process.stderr.write(`    [throttle] minute window full, waiting ${(waitMs / 1000).toFixed(1)}s\n`);
      await sleep(Math.max(500, waitMs));
      continue;
    }

    l.stamps.push(Date.now());
    l.dayCount += 1;
    l.total = (l.total || 0) + 1;
    saveLedger(l);
    return { dayCount: l.dayCount, label };
  }
}

// A request the pool rejected never reached the model, so it should not eat a
// slot from the daily budget. Refunding keeps the ledger tracking the thing that
// actually matters - requests the provider served.
function refund() {
  const l = loadLedger();
  l.dayCount = Math.max(0, (l.dayCount || 0) - 1);
  l.total = Math.max(0, (l.total || 0) - 1);
  if (l.stamps?.length) l.stamps.pop();
  saveLedger(l);
}

export function ledgerStatus() {
  const l = loadLedger();
  const today = new Date().toISOString().slice(0, 10);
  const dayCount = l.day === today ? l.dayCount : 0;
  return { day: today, used: dayCount, remaining: LIMITS.perDay - dayCount, total: l.total || 0 };
}

// Reads an OpenAI-compatible SSE stream from a fetch Response and returns the
// assembled message. Tolerant of keepalive comments, partial line buffers,
// empty delta chunks, usage-only final chunks, and providers that ignore the
// stream flag (returns null so the caller can fall back to a plain JSON read).
async function readSSE(res) {
  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';
  let content = '', reasoning = '';
  let finish_reason = null, usage = null, model = null, sawData = false, done = false;

  while (!done) {
    const { value, done: eof } = await reader.read();
    if (eof) break;
    buffer += decoder.decode(value, { stream: true });
    let nl;
    while ((nl = buffer.indexOf('\n')) !== -1) {
      const line = buffer.slice(0, nl).replace(/\r$/, '');
      buffer = buffer.slice(nl + 1);
      if (!line.startsWith('data:')) continue; // covers ": keepalive" comments
      sawData = true;
      const payload = line.slice(5).trim();
      if (!payload || payload === '[DONE]') { if (payload === '[DONE]') done = true; continue; }
      let chunk;
      try { chunk = JSON.parse(payload); } catch { continue; }
      if (chunk.error) {
        const msg = chunk.error.message || JSON.stringify(chunk.error);
        if (/rate.?limit|429|temporarily/i.test(msg)) throw new Error(`RATE:${msg}`);
        throw new Error(`PROVIDER:${msg}`);
      }
      if (chunk.model && !model) model = chunk.model;
      if (chunk.usage) usage = chunk.usage;
      const delta = chunk.choices?.[0]?.delta;
      if (delta?.content) content += delta.content;
      if (delta?.reasoning_content) reasoning += delta.reasoning_content;
      if (chunk.choices?.[0]?.finish_reason) finish_reason = chunk.choices[0].finish_reason;
    }
  }
  if (!sawData) return null; // provider ignored the stream flag; plain JSON body
  return { content: content || null, reasoning: reasoning || null, finish_reason, usage, model };
}

const RETRYABLE = new Set([408, 409, 500, 502, 503, 504]);
// Free tiers like B.AI drop connections outright when burst-throttled rather
// than answering 429 cleanly. Transport retries must therefore be both more
// numerous and far more patient than the old OpenRouter-tuned defaults.
const MAX_TRANSPORT_RETRIES = Number(process.env.AKAPATH_TRANSPORT_RETRIES || 6);
const fmtDur = (ms) => (ms < 60000 ? `${(ms / 1000).toFixed(0)}s` : `${(ms / 60000).toFixed(1)}m`);

export async function callModel({
  system, user, maxTokens = LIMITS.maxTokens, temperature = 0.7,
  label = 'call', maxRetries = 4,
}) {
  const key = process.env[apiKeyEnv[PROVIDER] || 'OPENROUTER_API_KEY'];
  if (!key) throw new Error(`${apiKeyEnv[PROVIDER]} is not set (provider: ${PROVIDER})`);

  let attempt = 0;      // transient/server errors - bounded
  let waits = 0;        // rate-limit pauses - unbounded by default
  let waited = 0;

  for (;;) {
    await reserve(label);
    const started = Date.now();
    let res, bodyText;

    try {
      res = await fetch(ENDPOINT, {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${key}`,
          'Content-Type': 'application/json',
          // Fresh connection per request: the free tier's CDN resets reused
          // keepalive sockets under throttle, which undici surfaces as
          // "fetch failed". One connection per call trades a little latency
          // for a lot of determinism.
          Connection: 'close',
          ...(PROVIDER === 'openrouter' ? { 'HTTP-Referer': 'https://localhost/akapath', 'X-Title': 'akapath' } : {}),
        },
        body: JSON.stringify({
          model: MODEL,
          max_tokens: maxTokens,
          temperature,
          // Streaming is not a nicety here - it is load-bearing. The gateway
          // sends zero bytes on a non-streaming request until generation
          // COMPLETES, and drops idle connections mid-generation; undici's
          // 5-minute headers timeout then aborts every long-generation call
          // ("fetch failed"). With SSE, bytes flow during generation and the
          // header wait disappears.
          stream: true,
          stream_options: { include_usage: true },
          messages: [
            { role: 'system', content: system },
            { role: 'user', content: user },
          ],
        }),
      });
      if (!res.ok) bodyText = await res.text();
      else if ((res.headers.get('content-type') || '').includes('text/event-stream')) {
        const sse = await readSSE(res);
        if (!sse) {
          // Provider ignored the stream flag and sent nothing parseable; treat
          // as empty content so the existing bounded retry ladder handles it.
          bodyText = JSON.stringify({ choices: [{ message: { content: null }, finish_reason: 'error' }] });
        } else {
          bodyText = JSON.stringify({
            choices: [{ message: { content: sse.content, reasoning: sse.reasoning }, finish_reason: sse.finish_reason }],
            usage: sse.usage || {},
            model: sse.model,
          });
        }
      } else {
        bodyText = await res.text();
      }
    } catch (e) {
      // The request never reached the provider, so the reserved slot is
      // refunded - same principle as the 429 refund below.
      refund();
      if (attempt++ >= MAX_TRANSPORT_RETRIES) throw new Error(`transport failure after ${attempt} attempts: ${e.message}`);
      const d = Math.min(90000, 4000 * 2 ** attempt) * (0.7 + Math.random() * 0.6);
      process.stderr.write(`    [retry ${attempt}/${MAX_TRANSPORT_RETRIES}] ${label} transport: ${e.message}, backing off ${fmtDur(d)}\n`);
      await sleep(d);
      continue;
    }

    // 429 is a wait, not a failure. ox-alpha is a shared pool and saturation is
    // routine; the run pauses here until it clears rather than giving up.
    if (res.status === 429) {
      refund();
      waits++;
      const d = Math.min(LIMITS.poolBackoffCapMs, 2000 * 1.6 ** Math.min(waits, 12)) * (0.75 + Math.random() * 0.5);
      waited += d;
      if (LIMITS.maxWaitMs && waited > LIMITS.maxWaitMs) {
        throw new Error(`${MODEL} still rate-limited after ${fmtDur(waited)} of waiting (AKAPATH_MAX_WAIT_MIN reached)`);
      }
      process.stderr.write(`    [paused] ${label}: ${MODEL} rate-limited upstream (wait ${waits}, ${fmtDur(waited)} total) - retrying in ${fmtDur(d)}\n`);
      await sleep(d);
      continue;
    }

    if (!res.ok) {
      const snippet = bodyText.slice(0, 220).replace(/\s+/g, ' ');
      if (RETRYABLE.has(res.status) && attempt++ < maxRetries) {
        const d = Math.min(60000, 1500 * 2 ** attempt) * (0.7 + Math.random() * 0.6);
        process.stderr.write(`    [retry ${attempt}/${maxRetries}] ${label} HTTP ${res.status}, backing off ${fmtDur(d)}\n`);
        await sleep(d);
        continue;
      }
      throw new Error(`HTTP ${res.status}: ${snippet}`);
    }

    let json;
    try { json = JSON.parse(bodyText); }
    catch { throw new Error(`non-JSON response: ${bodyText.slice(0, 200)}`); }

    if (json.error) {
      const msg = json.error.message || JSON.stringify(json.error);
      // Some pool rejections arrive as 200 with an error body.
      if (/rate.?limit|429|temporarily/i.test(msg)) {
        refund(); waits++;
        const d = Math.min(LIMITS.poolBackoffCapMs, 2000 * 1.6 ** Math.min(waits, 12));
        waited += d;
        if (LIMITS.maxWaitMs && waited > LIMITS.maxWaitMs) throw new Error(`${MODEL} rate-limited for ${fmtDur(waited)}`);
        process.stderr.write(`    [paused] ${label}: ${msg}, retrying in ${fmtDur(d)}\n`);
        await sleep(d);
        continue;
      }
      if (attempt++ < maxRetries) {
        const d = Math.min(45000, 1000 * 2 ** attempt);
        process.stderr.write(`    [retry ${attempt}/${maxRetries}] ${label} provider error: ${msg}, backing off ${fmtDur(d)}\n`);
        await sleep(d);
        continue;
      }
      throw new Error(`provider error: ${msg}`);
    }

    const choice = json.choices?.[0];
    const content = choice?.message?.content ?? null;
    const reasoning = choice?.message?.reasoning ?? null;

    // content:null with reasoning present means the token budget went to
    // reasoning. It is a normal turn for this model, not an error - but it cost
    // a request and returned nothing, so retry with more room.
    if (!content) {
      if (attempt++ < maxRetries) {
        const bumped = Math.min(131072, Math.round(maxTokens * 1.4));
        process.stderr.write(`    [retry ${attempt}/${maxRetries}] ${label} empty content (finish=${choice?.finish_reason}), raising max_tokens ${maxTokens} -> ${bumped}\n`);
        maxTokens = bumped;
        await sleep(1200);
        continue;
      }
      throw new Error(`empty content after ${attempt} attempts (finish_reason=${choice?.finish_reason})`);
    }

    return {
      content,
      reasoning,
      usage: json.usage || {},
      finish_reason: choice?.finish_reason,
      elapsed_ms: Date.now() - started,
      waited_ms: waited,
      model: json.model || MODEL,
      at: nowISO(),
      // Completed call: record it (tracked, append-only; no-op failure-safe).
      _spend: appendSpendLine({ ts: nowISO(), label, model: json.model || MODEL, provider: PROVIDER, usage: json.usage || {} }),
    };
  }
}

// Extracts a JSON value from a model reply that may be fenced, prefixed with
// prose, or both. Falls back to brace-matching from the first structural char.
export function extractJSON(text) {
  const fence = text.match(/```(?:json)?\s*([\s\S]*?)```/);
  const candidates = [];
  if (fence) candidates.push(fence[1]);
  candidates.push(text);

  for (const c of candidates) {
    const t = c.trim();
    try { return JSON.parse(t); } catch {}
    const start = t.search(/[[{]/);
    if (start === -1) continue;
    const open = t[start];
    const close = open === '[' ? ']' : '}';
    let depth = 0, inStr = false, esc = false;
    for (let i = start; i < t.length; i++) {
      const ch = t[i];
      if (inStr) {
        if (esc) esc = false;
        else if (ch === '\\') esc = true;
        else if (ch === '"') inStr = false;
        continue;
      }
      if (ch === '"') inStr = true;
      else if (ch === open) depth++;
      else if (ch === close) {
        depth--;
        if (depth === 0) {
          try { return JSON.parse(t.slice(start, i + 1)); } catch { break; }
        }
      }
    }
  }
  throw new Error('no parseable JSON found in model reply');
}

// Simple concurrency gate.
export async function pool(items, limit, fn) {
  const results = new Array(items.length);
  let cursor = 0;
  const workers = Array.from({ length: Math.min(limit, items.length) }, async () => {
    for (;;) {
      const i = cursor++;
      if (i >= items.length) return;
      try { results[i] = { ok: true, value: await fn(items[i], i) }; }
      catch (e) { results[i] = { ok: false, error: e }; }
    }
  });
  await Promise.all(workers);
  return results;
}
