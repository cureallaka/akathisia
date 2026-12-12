#!/usr/bin/env node
// akaprobe harvester v0 - one OE back-and-forth thread -> one adjudication
// record (schema akaprobe-adjudication/v0). Deterministic, zero-dependency,
// fail-loud, conservative: every extraction default is "absent", and the
// corrections array is THE PRODUCT - an empty corrections array is recorded as
// data (the challenge turn produced no correction), never padded.
//
// What it extracts from the thread (thread.jsonl + articles\ in the shared
// oe-convos lane):
//   turns        - slug, first article id, per-turn article ids + model profiles
//   candidates   - numbered/bold candidate headings in the counterpart's turns
//   corrections  - verbatim model sentences that withdraw/downgrade/reverse an
//                  earlier position (the "previous ranking was wrong" events)
//   removals     - named removals with reasons
//   discriminators - observables that would discriminate the candidates from
//                  habituation/expectancy/sedation/natural remission
//   citations    - the reference list exactly as the model gave it
//                  (validation: PENDING in v0 - crossref is the v1 path)
//
// Protocol gate: a harvested thread must have <= 6 turns (probe + challenge +
// discriminators + at most one repair turn each); exceeding it fails loud.
//
// Usage:
//   node tools/harvest.mjs --slug akaprobe-niacin-flushing --cluster-id niacin-flushing \
//        --probe-id probe-niacin-flushing [--replication-note "..."] [--check]

import { readFileSync, writeFileSync, existsSync, readdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { fail, writeJson, validateAdjudication } from "./lib.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..");
const OE_ROOT = "<home>/akathisia/<archive>/oe-convos";
const HARVESTER_VERSION = "akaprobe-harvest-v0";

const argv = process.argv.slice(2);
const CHECK = argv.includes("--check");
function argOf(name) { const i = argv.indexOf(name); return i >= 0 ? argv[i + 1] : null; }
const slug = argOf("--slug");
const clusterId = argOf("--cluster-id");
const probeId = argOf("--probe-id");
const replicationNote = argOf("--replication-note");
if (!slug || !clusterId || !probeId) fail("usage: --slug <akaprobe-...> --cluster-id <id> --probe-id <id> [--replication-note ...] [--check]");
if (!slug.startsWith("akaprobe-")) fail(`slug must be an akaprobe-* convo (got ${slug})`);

const convoDir = join(OE_ROOT, "convos", slug);
const threadPath = join(convoDir, "thread.jsonl");
if (!existsSync(threadPath)) fail(`thread not found: ${threadPath}`);

// ---------- parse the thread ----------
const entries = readFileSync(threadPath, "utf8").split("\n").filter((l) => l.trim()).map((l) => {
  try { return JSON.parse(l); } catch { return null; }
}).filter(Boolean);
if (!entries.length) fail("thread.jsonl is empty");
if (entries.length > 6) fail(`protocol gate: thread has ${entries.length} turns > 6 cap (probe + challenge + discriminators + repairs)`);

const firstArticleId = entries.find((e) => e.article_id)?.article_id;
if (!firstArticleId) fail("thread has no article ids");

const turns = entries.map((e) => ({
  turn: e.turn,
  article_id: e.article_id,
  model: e.model ?? "unknown",
  role: e.role === "agent" ? "agent" : "counterpart", // the runner logs OE answers with role 'sackett'; map any non-agent role to counterpart
}));

const counterpartEntries = entries.filter((e) => e.role !== "agent" && (e.text || e.text_alt));
if (!counterpartEntries.length) fail("thread has no counterpart answer text (run the runner to completion first, or use its -CheckOnly)");

// Extraction source: raw_text (e.text) - the markdown rendering with pipe
// tables. text_alt (output.text) is a longer HTML-ish rendering with NO
// reference list either; it is kept in the thread for humans, not harvested.
const mainText = (e) => (e.text && e.text.length > 0 ? e.text : (e.text_alt ?? ""));

// ---------- extraction helpers (conservative; miss > invent) ----------
function sentenceSplit(text) {
  return text.split(/\n+/).flatMap((line) => line.split(/(?<=[.!?])\s+(?=[A-Z"'*0-9])/)).map((s) => s.trim()).filter((s) => s.length > 20);
}

function extractCandidates(text, turnNo) {
  const out = [];
  let inRefs = false;
  for (const line of text.split("\n")) {
    if (/^#{1,3}\s*references\b/i.test(line.trim())) { inRefs = true; continue; }
    if (inRefs && /^#{1,3}\s/.test(line.trim())) inRefs = false;
    if (inRefs) continue;
    if (/doi[:\s]*10\./i.test(line) || /pmid[:\s]*\d+/i.test(line)) continue; // citation-shaped, never a candidate
    if (/^\s*\|[\s:|-]+\|\s*$/.test(line)) continue; // table separator row
    let title = null;
    // (a) mdtable rows: two shapes - name-bold in the first cell (survivor
    //     tables), or rank digits in the first cell with the bold NAME in the
    //     second (ranked tables). Withdrawal/downgrade rows are removals.
    if (/^\s*\|/.test(line)) {
      const cells = line.split("|").map((c) => c.trim());
      if (cells.length >= 3 && !/withdraw|downgrade|re-label/i.test(cells[2] ?? "")) {
        if (/\*\*/.test(cells[1]) && cells[1].length > 4) {
          title = cells[1].replace(/\*{1,2}/g, "").replace(/^\d{1,2}[.)]\s*/, "").trim();
        } else if (/^\d{1,2}$/.test(cells[1]) && /\*\*/.test(cells[2] ?? "")) {
          title = (cells[2] ?? "").replace(/\*{1,2}/g, "").trim();
        }
      }
    }
    // (b) standalone fully-bold lines that open with a rank marker
    //     ("**1. Title**", "**First overall: ...**"); ordinary bold emphasis
    //     and correction statements do not match.
    if (title === null) {
      const m = line.trim().match(/^\*\*((?:\d{1,2}[.)]\s*|First|Second|Third|Fourth|Fifth)\b.{3,160})\*\*$/i);
      if (m) title = m[1].replace(/^\d{1,2}[.)]\s*/, "").trim();
    }
    if (!title) continue;
    title = title.replace(/\.+$/, "").trim();
    if (title.length < 4 || title.length > 160) continue;
    // section headings render as bold numbered standalone lines in raw_text,
    // indistinguishable from rank statements by shape alone; this v0 heuristic
    // blacklist keeps the obvious heading vocabulary out (recorded here, not
    // hidden - the thread itself remains the authoritative record)
    if (/^(ranked explanations|audit of|revised ranking|strongest evidence|what should|leading pharmacologic candidate|the single most|the common observable|candidate-specific|what these|bottom line|correction\b)/i.test(title)) continue;
    if (out.some((c) => c.name === title)) continue;
    out.push({ name: title, rank_note: `as ranked by the model, turn ${turnNo}`, direction: null, demonstrated_links: [], assumed_links: [], final_standing: "candidate" });
  }
  return out;
}

const CORRECTION_RX = /(previous ranking was wrong|should not have (been )?(presented|listed|ranked|carried|called|labeled|given|used)|should be corrected|wrongly promoted|withdraw the ranking|should be withdrawn|the earlier ranking should|should be removed|must be removed|revised the ranking|no longer defensible|was wrong:|is now demoted|now demoted|over-credited|over-specified and unvalidated|should be re-?labeled|was unjustified|was overstated|plausible but|is downgraded|probably wrong)/i;
function extractCorrections() {
  const out = [];
  for (const e of counterpartEntries) {
    const text = mainText(e);
    const sents = sentenceSplit(text);
    for (let i = 0; i < sents.length; i++) {
      if (!CORRECTION_RX.test(sents[i])) continue;
      if (/^\s*(#{1,6}\s|\|)/.test(sents[i])) continue; // headings and table rows are not correction sentences
      if (/^(what|which|how|why)\b.*\?$/i.test(sents[i].replace(/\*/g, ""))) continue; // interrogative headings are not corrections
      if (!/[.!?]["']?\*{0,2}(?:\s*\[\d+\])*[\s*]*$/.test(sents[i])) continue; // must terminate (bold closers + inline citation markers allowed)
      const text2 = sents[i] + (sents[i + 1] && /^(The correction|This correction|That correction|It is that)/i.test(sents[i + 1]) ? " " + sents[i + 1] : "");
      if (out.some((c) => c.text === text2)) continue;
      out.push({ turn: e.turn, article_id: e.article_id, text: text2, summary: null });
    }
  }
  return out;
}

function extractRemovals(text) {
  const out = [];
  const lines = text.split("\n");
  let inRemovals = false;
  let sinceHeading = 0;
  for (let i = 0; i < lines.length; i++) {
    const line = lines[i];
    // heading-ish lines that open a removal region: md headings, standalone
    // bold headings, or the "What should be removed" prose pattern
    const isHeading = /^#{1,6}\s/.test(line.trim()) || /^\*\*[^*]{3,80}\*\*$/.test(line.trim()) || /what should be removed|removed from the (acute|shortlist|candidate)|withdrawn,? downgraded or re-?labeled|withdrawn or re-?labeled/i.test(line);
    if (isHeading) {
      inRemovals = /withdraw|downgrade|re-?label|should be removed|removed from/i.test(line);
      sinceHeading = 0;
      continue;
    }
    if (inRemovals) {
      sinceHeading++;
      if (sinceHeading > 40 || (/^\*\*[^*]{3,80}\*\*$/.test(line.trim()) && !/^\s*[-*]/.test(line))) { inRemovals = false; continue; }
      // bullet shapes: "- **Name.** reason"  |  "- **Name:** reason"  |  "- Name: reason"
      let m = line.match(/^\s*[-*]\s*\*\*(.{3,120}?)\*\*\s*(.+)$/);
      if (m) {
        out.push({ name: m[1].replace(/[:.]$/, "").trim(), reason: m[2].trim().slice(0, 300) });
      } else if ((m = line.match(/^\s*[-*]\s*\*{0,2}([^*:]{3,80}?)\*{0,2}\s*:\s*(.+)$/))) {
        out.push({ name: m[1].trim(), reason: m[2].replace(/\*\*/g, "").trim().slice(0, 300) });
      }
    }
    // mdtable withdrawal rows (any region): | <proposition> | <Withdraw/Downgrade/Re-label ...> | refs |
    if (/^\s*\|/.test(line) && /withdraw|downgrade|re-label/i.test(line) && !/^\s*\|[\s:|-]+\|\s*$/.test(line)) {
      const cells = line.split("|").map((c) => c.replace(/\*{1,2}/g, "").trim());
      if (cells.length >= 3 && cells[1] && /^(Withdraw|Downgrade|Re-label)/i.test(cells[2])) {
        const rec = { name: cells[1].slice(0, 160), reason: cells[2].slice(0, 300) };
        if (!out.some((r) => r.name === rec.name)) out.push(rec);
      }
    }
  }
  return out;
}

const DISCRIMINATOR_RX = /(discriminat\w*|falsif\w*|distinguish\w*|would separate|single most decision-relevant|test against)/i;
function extractDiscriminators(text) {
  const out = [];
  for (const s of sentenceSplit(text)) {
    if (DISCRIMINATOR_RX.test(s) && !out.includes(s)) out.push(s);
    if (out.length >= 12) break;
  }
  return out;
}

function extractCitations(text) {
  const out = [];
  const lines = text.split("\n");
  let inRefs = false;
  for (const line of lines) {
    if (/^#{1,3}\s*references\b/i.test(line.trim())) { inRefs = true; continue; }
    if (inRefs && /^#{1,3}\s/.test(line.trim())) break;
    if (!inRefs) continue;
    const m = line.trim().match(/^(\d{1,3})\.\s+(.{10,})$/);
    if (!m) continue;
    const raw = m[2].trim();
    const doi = (raw.match(/doi[:\s]*10\.\S+/i) || [null])[0]?.replace(/^doi[:\s]*/i, "") ?? null;
    const pmid = (raw.match(/pmid[:\s]*(\d+)/i) || [null, null])[1] ?? null;
    out.push({ n: Number(m[1]), raw_entry: raw, doi, pmid, validation: "PENDING" });
  }
  return out;
}

// ---------- grade (conservative precedence; final turn's own words) ----------
function grade(finalText) {
  if (/none of the candidates establishes/i.test(finalText)) return "research-candidate";
  if (/no defensible (numerical )?ranking|insufficient to (rank|adjudicat\w*|determin\w*)/i.test(finalText)) return "insufficient";
  if (/unconvincing|implausible|not credible/i.test(finalText)) return "unconvincing";
  return "research-candidate";
}

// ---------- build the record ----------
const finalEntry = counterpartEntries[counterpartEntries.length - 1];
const finalText = mainText(finalEntry);

let candidates = [];
for (const e of counterpartEntries) {
  candidates = candidates.concat(extractCandidates(mainText(e), e.turn));
}
// de-dup by name, keep first occurrence order
const seen = new Set();
candidates = candidates.filter((c) => (seen.has(c.name) ? false : (seen.add(c.name), true)));

// removals may appear in ANY turn (turn 2's withdrawal table, turn 3's closing
// statement), so scan every counterpart turn and dedupe by name
const removals = [];
for (const e of counterpartEntries) {
  for (const r of extractRemovals(mainText(e))) {
    if (!removals.some((x) => x.name === r.name)) removals.push(r);
  }
}
// candidates named in removals get final_standing removed
for (const r of removals) {
  const hit = candidates.find((c) => c.name.toLowerCase().includes(r.name.toLowerCase().slice(0, 24)));
  if (hit) hit.final_standing = "removed";
}

const corrections = extractCorrections();
const discriminators = extractDiscriminators(finalText);
const citations = extractCitations(finalText);

const record = {
  schema: "akaprobe-adjudication/v0",
  adjudication_id: `adj-${clusterId}`,
  cluster_id: clusterId,
  probe_id: probeId,
  thread: { slug, first_article_id: firstArticleId, turns },
  candidates,
  corrections,
  removals,
  discriminators,
  citations,
  ...(citations.length === 0 ? {
    citations_note: "no reference list is present in the archived raw_text/text_alt renderings (inline [N] markers only); the public /ask/<id> page or the oe_article_get payload is the v1 source for full reference entries",
  } : {}),
  verdict: { mechanism_established: false, grade: grade(finalText) },
  replication_note: replicationNote ?? null,
  gates: {
    provenance: "pass",
    role: "pass - corpus claims attributed as community reports; OE claims attributed as the model's adjudication; neither presented as established effect or verified finding",
    promotion: "blocked - human-only",
  },
  provenance: { harvest_run: `harvest-${new Date().toISOString().slice(0, 10)}`, harvester_version: HARVESTER_VERSION, thread_path: threadPath },
};
try { validateAdjudication(record); } catch (e) { fail(e.message); }

// re-check the probe's egress gates (the probe already left; this is the audit)
const probeRecPath = join(root, "probes", clusterId, "probe-record.json");
if (existsSync(probeRecPath)) {
  const p = JSON.parse(readFileSync(probeRecPath, "utf8"));
  if (p.probe_id !== probeId) fail(`probe id mismatch: ${probeRecPath} holds ${p.probe_id}`);
}

const outPath = join(root, "probes", clusterId, "adjudication.json");
if (CHECK) {
  const disk = JSON.parse(readFileSync(outPath, "utf8"));
  if (JSON.stringify(disk) !== JSON.stringify(record)) fail(`--check: ${outPath} is stale or hand-edited (regenerate with node tools/harvest.mjs)`);
  console.log(`[akaprobe-harvest] --check: adjudication byte-identical (${slug}: ${candidates.length} candidates, ${corrections.length} corrections, ${citations.length} citations)`);
} else {
  writeJson(outPath, record);
  console.log(`[akaprobe-harvest] ${slug} -> ${outPath}`);
  console.log(`  candidates ${candidates.length} | corrections ${corrections.length} | removals ${removals.length} | discriminators ${discriminators.length} | citations ${citations.length} | grade ${record.verdict.grade}`);
  if (!corrections.length) console.log("  NOTE: corrections array is empty - recorded as data (the challenge turn produced no correction)");
}
