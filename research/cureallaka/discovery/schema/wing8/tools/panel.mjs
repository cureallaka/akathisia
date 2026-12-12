// panel.mjs -- cross-family panel (T5). Judges J1 (cheap) and J2 (mid) score every item;
// the arbiter (frontier) sees exactly the split items; the pre-registered combination rule of
// T5 s6 turns the three answers into a final state. Maintainer correction 2026-10-02: seat J2 is
// anthropic/claude-opus-5.5 (never Fable), routed through swarm/router.mjs's own TIER_* env
// mechanism (TIER_MID set here before the dynamic import; swarm/router.mjs stays unedited).
//
// Spend guard (pre-registered): before every call, if pilot spend + (the call's max tokens x
// that seat's output price + 8,000 x input price) would exceed $25, stop with SPEND-CAP-BLOCKED.
// Prices are the pilot ledger's (lib.mjs SEATS); the router's own swarm/ledger.json stays
// understated for mid and cheap and is not the cap authority.
//
// Per-seat raw outputs (prompt + answer text + tokens) go to discovery/schema/work/panel/<pass>/
// (gitignored -- they carry claim/abstract text). The tracked verdicts table carries only
// item_id, per-seat verdict and labels, quote_invalid, load-bearing, final state and cost.
//
// usage: node panel.mjs --items <items.jsonl> --pass first|repeat
//                        --out <verdicts.jsonl> --ledger <ledger.json>
//        [--judge <panel-judge-v1.txt>] [--arbiter <panel-arbiter-v1.txt>] [--limit N]
import fs from "node:fs";
import path from "node:path";
import {
  W8, ROOT, WORK, SEATS, SEAT_MAXTOK, CAPS, SHUFFLE_SEEDS, REGISTRATION,
  readJSONL, appendJSONL, shuffle, sanitizeVerdict, combine, buildJudgePrompt, buildArbiterPrompt,
} from "./lib.mjs";

process.env.TIER_MID ??= SEATS.j2.model; // maintainer correction: mid tier = Opus 5.5, via router env
const { chat, parseJsonLoose } = await import("file:///" + path.join(ROOT, "swarm", "router.mjs").replace(/\\/g, "/"));

const spendGuard = (ledger, seat) => {
  const s = SEATS[seat];
  const projected = (SEAT_MAXTOK[seat] * s.priceOut + 8000 * s.priceIn) / 1e6;
  if (ledger.totalCostUsd + projected > CAPS.spendUsd) {
    throw new Error(
      `SPEND-CAP-BLOCKED: pilot spend $${ledger.totalCostUsd.toFixed(4)} + projected $${projected.toFixed(4)} ` +
      `for seat ${seat} would exceed the $${CAPS.spendUsd} cap.`,
    );
  }
};

function pilotCost(seat, usage) {
  const s = SEATS[seat];
  const inTok = usage?.prompt_tokens ?? 0;
  const outTok = usage?.completion_tokens ?? 0;
  return { inTok, outTok, cost: (inTok / 1e6) * s.priceIn + (outTok / 1e6) * s.priceOut };
}

function addCost(ledger, seat, c) {
  const t = (ledger.seats[seat] ??= { requests: 0, inputTokens: 0, outputTokens: 0, costUsd: 0 });
  t.requests += 1; t.inputTokens += c.inTok; t.outputTokens += c.outTok; t.costUsd += c.cost;
  ledger.totalCostUsd = Object.values(ledger.seats).reduce((sum, x) => sum + x.costUsd, 0);
}

function emptyLedger() {
  return {
    registration: REGISTRATION,
    prices: Object.fromEntries(Object.entries(SEATS).map(([k, s]) => [k, { model: s.model, priceIn: s.priceIn, priceOut: s.priceOut }])),
    seats: {}, totalCostUsd: 0,
  };
}

// One seat call on one item, with the one-retry rule. Returns the sanitized verdict + bookkeeping.
async function judgeItem(seat, tpl, item, haystack, rawDir, ledger, pass) {
  const prompt = seat === "arbiter"
    ? buildArbiterPrompt(tpl, item, item._j1, item._j2)
    : buildJudgePrompt(tpl, item);
  let sanitized = null;
  let attempt = 0;
  let lastRaw = "";
  let lastCost = 0;
  for (attempt = 0; attempt < 2; attempt++) {
    spendGuard(ledger, seat);
    const res = await chat({
      tier: SEATS[seat].tier, temperature: 0, maxTokens: SEAT_MAXTOK[seat],
      messages: [{ role: "user", content: prompt }],
    });
    lastRaw = res.message?.content ?? "";
    const parsed = parseJsonLoose(lastRaw);
    sanitized = sanitizeVerdict(parsed, haystack);
    const c = pilotCost(seat, res.usage);
    lastCost = c.cost;
    addCost(ledger, seat, c);
    fs.mkdirSync(path.dirname(rawPath(rawDir, pass, seat, item.item_id)), { recursive: true });
    fs.writeFileSync(rawPath(rawDir, pass, seat, item.item_id) + (attempt ? ".retry" : ""), JSON.stringify({
      item_id: item.item_id, seat, pass, model: res.model, tier: res.tier,
      prompt, content: lastRaw, parsed, sanitized, usage: res.usage, pilot_cost_usd: c.cost,
    }, null, 2));
    if (!sanitized.unparseable) break; // parseable (any verdict): no retry
  }
  if (sanitized.unparseable) sanitized = { ...sanitized, verdict: "CANNOT_DETERMINE" };
  return { sanitized, prompt, attempts: attempt + 1, cost: lastCost };
}

const rawPath = (rawDir, pass, seat, itemId) => path.join(rawDir, pass, seat, `${itemId}.json`);

const loadBearingBase = (item) => item.tier_cap === "T1" || item.tier_cap === "T2";

const pickLabel = (field, j1, j2, arb, arbCalled) => {
  if (j1[field] != null && j1[field] === j2[field]) return j1[field];
  if (arbCalled && arb && arb[field] != null) return arb[field];
  return "DISAGREE";
};

const isMain = !!process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop());
if (isMain) {
  const get = (flag, dflt) => {
    const i = process.argv.indexOf(flag);
    return i >= 0 ? process.argv[i + 1] : dflt;
  };
  const itemsPath = get("--items");
  const pass = get("--pass", "first");
  const outPath = get("--out", path.join(W8, "runs", "panel", "verdicts.jsonl"));
  const ledgerPath = get("--ledger", path.join(W8, "runs", "panel", "ledger.json"));
  const judgeTpl = fs.readFileSync(get("--judge", path.join(W8, "panel-judge-v1.txt")), "utf8");
  const arbiterTpl = pass === "repeat" ? null : fs.readFileSync(get("--arbiter", path.join(W8, "panel-arbiter-v1.txt")), "utf8");
  const limit = Number(get("--limit", "0")) || Infinity;
  const rawDir = get("--raw-dir", path.join(WORK, "panel"));
  if (!itemsPath) { console.error("usage: node panel.mjs --items <items.jsonl> --pass first|repeat ..."); process.exit(2); }

  const seed = SHUFFLE_SEEDS[pass];
  if (!seed) { console.error(`unknown pass ${pass} (expected first|repeat)`); process.exit(2); }

  const ledger = fs.existsSync(ledgerPath) ? JSON.parse(fs.readFileSync(ledgerPath, "utf8")) : emptyLedger();

  const already = new Set();
  if (fs.existsSync(outPath)) {
    for (const line of fs.readFileSync(outPath, "utf8").split(/\r?\n/)) {
      if (!line.trim()) continue;
      try { const r = JSON.parse(line); if (r.pass === pass) already.add(r.item_id); } catch { /* ignore */ }
    }
  }

  const items = shuffle(readJSONL(itemsPath), seed).slice(0, limit).filter((it) => !already.has(it.item_id));
  process.stderr.write(`panel: pass=${pass} seed=${seed} items=${items.length} (skipped ${already.size} done) spend=$${ledger.totalCostUsd.toFixed(4)}\n`);

  for (const item of items) {
    const spendBefore = ledger.totalCostUsd;
    const haystack = `${item.title ?? ""} ${item.abstract ?? ""}`;
    const r1 = await judgeItem("j1", judgeTpl, item, haystack, rawDir, ledger, pass);
    item._j1 = r1.sanitized;
    const r2 = await judgeItem("j2", judgeTpl, item, haystack, rawDir, ledger, pass);
    item._j2 = r2.sanitized;

    const base = loadBearingBase(item);
    // Pre-registered (T5 s3): load-bearing = tier cap T1 or T2, OR either judge labels
    // scope: OTHER_CONDITION. The judge part can only be known after the judges run.
    const loadBearing = base || r1.sanitized.scope === "OTHER_CONDITION" || r2.sanitized.scope === "OTHER_CONDITION";

    let arb = null;
    let arbCalled = false;
    let final_state = null; // repeat pass decides nothing
    if (pass !== "repeat") {
      const s1 = r1.sanitized.verdict === "SUPPORTED";
      const s2 = r2.sanitized.verdict === "SUPPORTED";
      const split = (s1 ? 1 : 0) + (s2 ? 1 : 0) === 1;
      if (split) {
        const ra = await judgeItem("arbiter", arbiterTpl, item, haystack, rawDir, ledger, pass);
        arb = ra.sanitized;
        arbCalled = true;
      }
      const comb = combine(r1.sanitized, r2.sanitized, arb, loadBearing);
      final_state = comb.final_state;
      arbCalled = comb.arbiter_called;
    }

    const row = {
      item_id: item.item_id, pass, set: item.set ?? null, pmid: item.pmid ?? null,
      j1: stripJudge(r1.sanitized), j2: stripJudge(r2.sanitized),
      arbiter: arb ? stripJudge(arb) : null, arbiter_called: arbCalled,
      load_bearing_base: base, load_bearing: loadBearing,
      final_state, labels: {
        species: pickLabel("species", r1.sanitized, r2.sanitized, arb, arbCalled),
        design: pickLabel("design", r1.sanitized, r2.sanitized, arb, arbCalled),
        scope: pickLabel("scope", r1.sanitized, r2.sanitized, arb, arbCalled),
        clinical_form: pickLabel("clinical_form", r1.sanitized, r2.sanitized, arb, arbCalled),
      },
      cost_usd: Math.round((ledger.totalCostUsd - spendBefore) * 1e6) / 1e6,
    };
    appendJSONL(outPath, row);
    fs.writeFileSync(ledgerPath, JSON.stringify(ledger, null, 2) + "\n");
    process.stderr.write(`  ${item.item_id} -> ${final_state ?? "n/a(repeat)"} spend=$${ledger.totalCostUsd.toFixed(4)}\n`);
  }
  process.stderr.write(`panel: done pass=${pass} total=$${ledger.totalCostUsd.toFixed(4)}\n`);
}

function stripJudge(s) {
  return {
    verdict: s.verdict, quote_invalid: !!s.quote_invalid, unparseable: !!s.unparseable,
    species: s.species, design: s.design, scope: s.scope, clinical_form: s.clinical_form,
  };
}