// G0 v3 copy of cureallaka@39073ee discovery/schema/g0/tools/quote-check.mjs (unchanged; lib.mjs imports it).
// v3's own quote rule (P4: verbatim after whitespace collapse) is quoteValid() in v2lib.mjs, not this file.
//
// quote-check.mjs -- is a quoted sentence really in an abstract? Deterministic, offline.
// Issued with discovery/schema/HANDOFF-2026-10-02.md (wing-8 pilot). Pure functions only.
//
//   EXACT    every fragment of the quote (split on an ellipsis) appears in the abstract after
//            light normalisation (case, whitespace, dashes, HTML entities)
//   COMPACT  every fragment appears after removing ALL characters except [a-z0-9%]
//            (absorbs "D(2)" vs "D2", "D 2 R" vs "D2R", "P &lt; 0.05" vs "P < 0.05")
//   ABSENT   otherwise -- the quote is not in this abstract
// A fragment shorter than 3 words is ignored; a quote with no usable fragment is ABSENT.

const ENTITIES = { amp: "&", lt: "<", gt: ">", quot: '"', apos: "'", nbsp: " " };

export function decodeEntities(s) {
  return String(s ?? "")
    .replace(/&#x([0-9a-f]+);/gi, (_, h) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d) => String.fromCodePoint(parseInt(d, 10)))
    .replace(/&([a-z]+);/gi, (m, n) => ENTITIES[n.toLowerCase()] ?? m);
}

export function light(s) {
  return decodeEntities(s).toLowerCase().normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[\u2010-\u2015\u2212]/g, "-")
    .replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"')
    .replace(/\s+/g, " ").trim();
}

export const compact = (s) => light(s).replace(/[^a-z0-9%]/g, "");

function fragments(quote) {
  return String(quote ?? "")
    .replace(/^["'\u201c\u201d\s]+|["'\u201c\u201d\s]+$/g, "")
    .split(/\u2026|\.\.\./)
    .map((f) => f.trim().replace(/^[.,;:\s]+|[.,;:\s]+$/g, ""))
    .filter((f) => f.split(/\s+/).length >= 3);
}

export function quoteInAbstract(quote, abstract) {
  const fr = fragments(quote);
  if (!fr.length || !abstract) return "ABSENT";
  const A = light(abstract);
  if (fr.every((f) => A.includes(light(f)))) return "EXACT";
  const C = compact(abstract);
  if (fr.every((f) => C.includes(compact(f)))) return "COMPACT";
  return "ABSENT";
}
