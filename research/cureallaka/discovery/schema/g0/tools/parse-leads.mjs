// parse-leads.mjs -- parse an OpenEvidence answer into records + gaps. Deterministic, offline.
// T1 s1: a record starts at a line `RECORD <n>` and has the labelled fields of
// G0/template-v1.txt. Citation markers ([12], [[...]]) are stripped first. A record is
// WELL_FORMED only if all nine fields are present, every enum field holds an allowed value,
// REF splits on | into four non-empty parts with a 4-digit year, and QUOTE is non-empty.
// Lines after a GAPS heading are gaps, not records.
//
// usage: node parse-leads.mjs <answer.md>            (prints {records, gaps} JSON)
import fs from "node:fs";
import { KINDS, POLARITIES, FORMS, SCOPES, SPECIES } from "./lib.mjs";

const FIELD_ENUMS = { KIND: KINDS, POLARITY: POLARITIES, FORM: FORMS, SCOPE: SCOPES, SPECIES: SPECIES };
const REQUIRED = ["READOUT", "KIND", "CLAIM", "POLARITY", "FORM", "SCOPE", "SPECIES", "REF", "QUOTE"];
const LABELS = new Set(REQUIRED);

// Strip citation markers: [[...]] first, then [12] / [12, 13] / [12-14]; tidy space before
// punctuation that stripping leaves behind. Anything else (e.g. [Pending]) is left alone.
export function stripCitations(s) {
  return String(s ?? "")
    .replace(/\[\[[^\]]*\]\]/g, "")
    .replace(/\[\d+(?:\s*[,\u2013\u2014-]\s*\d+)*\]/g, "")
    .replace(/[ \t]+([.,;:])/g, "$1");
}

const GAPS_HEADING = /^#{0,6}\s*\**\s*GAPS\s*\**\s*:?\s*(.*)$/i;

export function parseLeads(text) {
  const lines = stripCitations(text).split(/\r?\n/);
  let gapsStart = -1;
  let gapsHeadingRemainder = "";
  for (let i = 0; i < lines.length; i++) {
    const m = GAPS_HEADING.exec(lines[i].trim());
    if (m) { gapsStart = i; gapsHeadingRemainder = (m[1] || "").trim(); break; }
  }
  const body = gapsStart >= 0 ? lines.slice(0, gapsStart) : lines;
  const gaps = [];
  if (gapsStart >= 0) {
    if (gapsHeadingRemainder) gaps.push(gapsHeadingRemainder);
    for (const raw of lines.slice(gapsStart + 1)) {
      const g = raw.trim();
      if (g) gaps.push(g);
    }
  }

  const records = [];
  let cur = null;
  let curField = null;
  for (const raw of body) {
    const line = raw.trim();
    const rm = /^RECORD\s+(\d+)\s*$/i.exec(line);
    if (rm) { cur = { n: Number(rm[1]), fields: {} }; records.push(cur); curField = null; continue; }
    if (!cur) continue;
    const fm = /^([A-Z]+)\s*:\s*(.*)$/.exec(line);
    if (fm && LABELS.has(fm[1])) {
      cur.fields[fm[1]] = fm[2].trim();
      curField = fm[1];
      continue;
    }
    if (curField && line) cur.fields[curField] = (cur.fields[curField] + " " + line).trim(); // continuation
  }

  for (const r of records) {
    r.problems = [];
    for (const k of REQUIRED) {
      if (!r.fields[k] || !String(r.fields[k]).trim()) r.problems.push("missing:" + k);
    }
    for (const [k, allowed] of Object.entries(FIELD_ENUMS)) {
      const v = (r.fields[k] || "").trim();
      if (v && !allowed.includes(v)) r.problems.push("enum:" + k);
    }
    const ref = String(r.fields.REF || "").split("|").map((p) => p.trim());
    if (String(r.fields.REF || "").trim()) {
      if (ref.length !== 4 || ref.some((p) => !p)) r.problems.push("ref:parts");
      else if (!/^\d{4}$/.test(ref[1])) r.problems.push("ref:year");
    }
    r.well_formed = r.problems.length === 0;
  }

  return {
    records: records.map((r) => ({
      n: r.n, READOUT: r.fields.READOUT ?? "", KIND: r.fields.KIND ?? "", CLAIM: r.fields.CLAIM ?? "",
      POLARITY: r.fields.POLARITY ?? "", FORM: r.fields.FORM ?? "", SCOPE: r.fields.SCOPE ?? "",
      SPECIES: r.fields.SPECIES ?? "", REF: r.fields.REF ?? "", QUOTE: r.fields.QUOTE ?? "",
      well_formed: r.well_formed, problems: r.problems,
    })),
    gaps,
  };
}

export function summarize(parsed) {
  return {
    records: parsed.records.length,
    well_formed: parsed.records.filter((r) => r.well_formed).length,
    malformed: parsed.records.filter((r) => !r.well_formed).length,
    gaps: parsed.gaps.length,
  };
}

if (import.meta.url === `file://${process.argv[1]?.replace(/\\/g, "/")}` ||
    process.argv[1] && import.meta.url.endsWith(process.argv[1].split(/[\\/]/).pop())) {
  const file = process.argv[2];
  if (!file) { console.error("usage: node parse-leads.mjs <answer.md>"); process.exit(2); }
  const parsed = parseLeads(fs.readFileSync(file, "utf8"));
  console.log(JSON.stringify({ ...summarize(parsed), ...parsed }, null, 2));
}