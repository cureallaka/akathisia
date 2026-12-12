// oe-run.mjs -- T3 s3 (G0). One OpenEvidence Snow ask for wing run W<n>R<k> (box A1: at most 30
// asks total = 24 runs (8 wings x 3) + at most 6 replacements; each ask is a fresh thread).
// Asserts the run template's sha256 equals the pre-registered one and its length is < 5800 chars,
// paces on accountAsksLastHour() (>= 40 asks in the rolling hour -> wait 5 min and re-check,
// progress line every 15 min, BLOCKED after 2 h of waiting), asks with wait_for_completion: false,
// writes the article_id to the tracked G0/runs/oe/<run>.json at once, waits with waitArticle
// (45 min cap), fetches the article once more with strip_citation_markers: true, saves the
// answer to discovery/schema/.cache/g0/oe/<run>.md (gitignored -- the text rule), records
// sha256 / status / char count / R3 parse counts in <run>.json, and closes the client (the MCP
// stdio transport keeps node alive otherwise; T0 lesson).
//
// 429 or "throttled": back off 3, 6, 12, 24, 48 min, then BLOCKED_429 (thrown). 403 or a
// challenge page: stop all asks for good (marker .cache/g0/oe/STOP-403) and throw BLOCKED_403.
//
// usage: node oe-run.mjs --run W7R1    (export runOne(run) for oe-batch.mjs)
import fs from "node:fs";
import path from "node:path";
import {
  G0, ROOT, CACHE_HTTP, sha256, sleep,
} from "./lib.mjs";
import { parseRecords, summarize } from "./parse-records.mjs";
import { connect, call, accountAsksLastHour, waitArticle } from "./vendor/oe-client.mjs";

const OE_CACHE = path.join(CACHE_HTTP, "..", "oe"); // discovery/schema/.cache/g0/oe

export function templateOf(run) {
  const m = /^W(\d+)R\d+x?$/.exec(run);
  if (!m) throw new Error(`bad run id "${run}" (expected W<n>R<k>[x])`);
  return `templates/W${m[1]}-v1.txt`;
}

export async function runOne(run) {
  const runPath = path.join(G0, "runs", "oe", `${run}.json`);
  fs.mkdirSync(path.dirname(runPath), { recursive: true });
  fs.mkdirSync(OE_CACHE, { recursive: true });

  const rec = fs.existsSync(runPath) ? JSON.parse(fs.readFileSync(runPath, "utf8")) : { run };
  if (rec.answer_sha256 && rec.answer_chars > 0) {
    console.error(`${run}: already complete (answer_chars ${rec.answer_chars}) -- nothing to do`);
    return { run, skipped: true, rec };
  }
  const hasArticle = !!rec.article_id; // resume: ask already made, only fetch/extract again

  // ---- template checks (pre-registered) ----
  const tplRel = templateOf(run);
  const template = fs.readFileSync(path.join(G0, tplRel), "utf8");
  const prereg = JSON.parse(fs.readFileSync(path.join(G0, "preregistration-g0-v1.json"), "utf8"));
  const tSha = sha256(template);
  const regSha = prereg.inputs_sha256?.[tplRel];
  if (!regSha || tSha !== regSha)
    throw new Error(`template sha256 ${tSha} does not match the pre-registered ${regSha ?? "(missing)"} for ${tplRel}`);
  if (template.length >= 5800) throw new Error(`template too long: ${template.length} chars (cap 5800)`);
  if (fs.existsSync(path.join(OE_CACHE, "STOP-403")))
    throw new Error("BLOCKED_403: a 403/challenge was seen earlier: all asks stopped for good (box A1 honour rule)");

  const client = await connect();
  try {
    // ---- pacing ----
    let waitedMs = 0;
    for (;;) {
      const asks = accountAsksLastHour();
      if (asks == null) { console.error("pace: ask_log unreadable -- proceeding (the ask itself will 429 if throttled)"); break; }
      if (asks.length < 40) { console.error(`pace: ${asks.length} asks in the last hour -- clear`); break; }
      if (waitedMs >= 2 * 60 * 60 * 1000) throw new Error("BLOCKED_429: 2 h of pacing without a free slot");
      console.error(`pace: ${asks.length} asks in the last hour -- waiting 5 min`);
      await sleep(5 * 60 * 1000);
      waitedMs += 5 * 60 * 1000;
      if (waitedMs % (15 * 60 * 1000) === 0) console.error(`pace: progress line (${waitedMs / 60000} min waited)`);
    }

    // ---- ask (fresh thread: no original_article_id); skipped when resuming a recorded ask ----
    let ask = null;
    if (!hasArticle) {
      const backoffs = [3, 6, 12, 24, 48];
      for (let a = 0; ; a++) {
        try {
          ask = await call(client, "oe_ask", {
            question: template, model_profile_name: "snow", wait_for_completion: false,
          });
          break;
        } catch (e) {
          const msg = String(e?.message ?? e);
          if (/403|challenge/i.test(msg)) {
            fs.writeFileSync(path.join(OE_CACHE, "STOP-403"), "403/challenge seen; all asks stopped for good\n");
            throw new Error("BLOCKED_403: 403/challenge from OpenEvidence");
          }
          if (/429|throttl/i.test(msg)) {
            if (a >= backoffs.length) throw new Error(`BLOCKED_429: still throttled after ${backoffs.join("/")}-min back-offs`);
            const min = backoffs[a];
            console.error(`throttled: backing off ${min} min (attempt ${a + 1}/${backoffs.length})`);
            await sleep(min * 60 * 1000);
            continue;
          }
          throw new Error(`oe_ask failed: ${msg}`);
        }
      }
    }
    const articleId = hasArticle ? rec.article_id : (ask?.article_id ?? ask?.id ?? ask?.article?.id);
    if (!articleId) throw new Error(`oe_ask returned no article id; keys: ${ask ? Object.keys(ask).join(",") : String(ask).slice(0, 200)}`);
    rec.article_id = String(articleId);
    fs.writeFileSync(runPath, JSON.stringify(rec, null, 2) + "\n");
    console.error(`${run}: article_id ${rec.article_id}${hasArticle ? " (resume, no new ask)" : " (asked)"}`);

    // ---- wait ----
    const art = await waitArticle(client, rec.article_id, { everyMs: 30000, maxMs: 45 * 60 * 1000 });
    rec.status = art?.status ?? null;
    const final = await call(client, "oe_article_get", { article_id: rec.article_id, strip_citation_markers: true });
    const answerPath = final?.artifacts?.answerPath;
    let answer = "";
    if (answerPath && fs.existsSync(answerPath)) answer = fs.readFileSync(answerPath, "utf8");
    else {
      // the payload carries the answer inline: extracted_answer_clean is the
      // citation-stripped text; extracted_answer_raw the untouched one (blocking-bug fix
      // inherited from the pilot: the first R1 fetch read neither and stored 0 chars)
      answer = final?.extracted_answer_clean ?? final?.extracted_answer_raw ?? final?.artifacts?.answer ?? final?.raw ?? "";
      console.error(`note: no artifacts.answerPath (keys: ${final ? Object.keys(final).join(",") : "null"}); used inline text (${answer ? answer.length : 0} chars)`);
    }
    const mdPath = path.join(OE_CACHE, `${run}.md`);
    fs.writeFileSync(mdPath, answer);
    rec.answer_sha256 = sha256(answer);
    rec.answer_chars = answer.length;
    rec.article_status = final?.status ?? rec.status;

    // ---- parse counts (R3) ----
    const parsed = parseRecords(answer);
    Object.assign(rec, summarize(parsed));
    fs.writeFileSync(runPath, JSON.stringify(rec, null, 2) + "\n");
    console.error(`${run}: status=${rec.article_status} chars=${rec.answer_chars} records=${rec.records} well_formed=${rec.well_formed} malformed=${rec.malformed} gaps=${rec.gaps}`);
    return { run, skipped: false, rec };
  } finally {
    try { await client.close(); } catch { /* best effort */ }
  }
}

if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const i = process.argv.indexOf("--run");
  const run = i >= 0 ? process.argv[i + 1] : null;
  if (!run) { console.error("usage: node oe-run.mjs --run W7R1"); process.exit(2); }
  runOne(run).then((r) => { console.log(JSON.stringify({ run: r.run, skipped: r.skipped, ...r.rec })); })
    .catch((e) => { console.error(`FAILED: ${e?.message ?? e}`); process.exit(1); });
}