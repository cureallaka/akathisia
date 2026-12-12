// parse-records.mjs -- G0's parser (T1 s3, R3), replacing the pilot's parse-leads.mjs for G0.
// Deterministic, offline. A record starts at a line `RECORD <n>` and has the 13 labelled fields
// of Appendix A. Citation markers ([12], [[...]]) are stripped first. A record is WELL_FORMED
// only if all 13 fields are present, every enum field holds an allowed value (TO_KIND uses
// FROM_KIND's values), REF splits on | into four non-empty parts with a 4-digit year, and QUOTE
// is non-empty. Lines after a GAPS heading are gaps, not records.
//
// usage: node parse-records.mjs <answer.md>          (prints {records, gaps} JSON)
import fs from "node:fs";
import { G0_KINDS, G0_RELATIONS, POLARITIES, FORMS, SCOPES, SPECIES } from "./lib.mjs";

export const G0_STAGES = ["INDUCTION", "MAINTENANCE", "PERSISTENCE", "NOT_STATED"];
const FIELD_ENUMS = {
  FROM_KIND: G0_KINDS, TO_KIND: G0_KINDS, RELATION: G0_RELATIONS,
  POLARITY: POLARITIES, FORM: FORMS, STAGE: G0_STAGES, SCOPE: SCOPES, SPECIES: SPECIES,
};
const REQUIRED = ["FROM", "FROM_KIND", "RELATION", "TO", "TO_KIND", "CLAIM", "POLARITY",
  "FORM", "STAGE", "SCOPE", "SPECIES", "REF", "QUOTE"];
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

export function parseRecords(text) {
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
    const fm = /^([A-Z_]+)\s*:\s*(.*)$/.exec(line);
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
      n: r.n, FROM: r.fields.FROM ?? "", FROM_KIND: r.fields.FROM_KIND ?? "",
      RELATION: r.fields.RELATION ?? "", TO: r.fields.TO ?? "", TO_KIND: r.fields.TO_KIND ?? "",
      CLAIM: r.fields.CLAIM ?? "", POLARITY: r.fields.POLARITY ?? "", FORM: r.fields.FORM ?? "",
      STAGE: r.fields.STAGE ?? "", SCOPE: r.fields.SCOPE ?? "", SPECIES: r.fields.SPECIES ?? "",
      REF: r.fields.REF ?? "", QUOTE: r.fields.QUOTE ?? "",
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
  if (!file) { console.error("usage: node parse-records.mjs <answer.md>"); process.exit(2); }
  const parsed = parseRecords(fs.readFileSync(file, "utf8"));
  console.log(JSON.stringify({ ...summarize(parsed), ...parsed }, null, 2));
}