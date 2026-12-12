#!/usr/bin/env node
// figures.mjs — emit monochrome-safe SVG figures for docs/MANUSCRIPT.md into docs/figures/.
// Zero dependencies (Node >= 20, fs/path only). Deterministic given the input artifacts:
//   Fig 1  rule-conditional ranking — run-2 published budget rank (runs/budget-scores.json,
//          rows[].rank_budgeted, the frozen run-2 record) vs run-3 EFFORT-NEUTRAL primary
//          rank (runs/metrics-scores.json rows[].rank_en); anchor highlighted.
//   Fig 2  evidence budget / adversarial load — grounded supporting and contradicting edge
//          counts per model (runs/metrics-scores.json rows[].supports_available /
//          contradicts_available), grouped by arm, anchor outlined; guard means annotated
//          from the same file.
// No score is computed here: every count is read verbatim from the score-all.mjs artifacts.
// Usage: node tools/figures.mjs
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { commitStamp, writeIfChanged } from "./stable-write.mjs";

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const OUT = path.join(ROOT, "docs", "figures");
fs.mkdirSync(OUT, { recursive: true });

const readJson = (p) => JSON.parse(fs.readFileSync(path.join(ROOT, ...p.split("/")), "utf8"));
const budget = readJson("runs/budget-scores.json");   // run-2 published artifact (read-only)
const metrics = readJson("runs/metrics-scores.json"); // run-3 primary
const ANCHOR = "accumbens-core-shell-mismatch";
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const stampLocal = commitStamp(ROOT).slice(0, 10); // HEAD commit's (committer-local) date, never the wall clock

// Merge the two artifacts on slug (both hold all 25 compared models).
const budgetBySlug = new Map(budget.rows.map((r) => [r.slug, r]));
const rows = metrics.rows.map((r) => ({ ...r, rank_run2: budgetBySlug.get(r.slug)?.rank_budgeted ?? null }));
const missing = rows.filter((r) => r.rank_run2 == null);
if (missing.length) throw new Error(`no run-2 rank for: ${missing.map((m) => m.slug).join(", ")}`);

function header(w, h) {
  return [
    `<?xml version="1.0" encoding="UTF-8"?>`,
    `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" font-family="Helvetica, Arial, sans-serif">`,
    `<!-- generated ${commitStamp(ROOT)} by tools/figures.mjs (local date ${stampLocal}); monochrome-safe -->`,
    `<rect x="0" y="0" width="${w}" height="${h}" fill="#ffffff"/>`,
  ];
}

// ---------------------------------------------------------------- Fig 1: rank transfer ---
function fig1() {
  const W = 980, H = 880, L = 90, T = 110, PW = 760, PH = 620;
  const x = (r) => L + ((r - 1) / 24) * PW;
  const y = (r) => T + ((r - 1) / 24) * PH;
  const S = [...header(W, H)];
  S.push(`<text x="${L}" y="46" font-size="20" font-weight="bold" fill="#000">Rule-conditional ranking — run 2 rule vs run 3 EFFORT-NEUTRAL primary</text>`);
  S.push(`<text x="${L}" y="70" font-size="13" fill="#444">25 compared models. Both published rankings are of the same frozen evidence; the diagonal is rank preservation.</text>`);
  S.push(`<text x="${L}" y="88" font-size="12" fill="#444">Data: runs/budget-scores.json (run-2 ranks, frozen record) + runs/metrics-scores.json (run-3 ranks). Generated ${stampLocal} by tools/figures.mjs.</text>`);
  for (const t of [1, 5, 10, 15, 20, 25]) {
    S.push(`<line x1="${x(t)}" y1="${T}" x2="${x(t)}" y2="${T + PH}" stroke="#ddd" stroke-width="1"/>`);
    S.push(`<line x1="${L}" y1="${y(t)}" x2="${L + PW}" y2="${y(t)}" stroke="#ddd" stroke-width="1"/>`);
    S.push(`<text x="${x(t)}" y="${T + PH + 22}" font-size="12" fill="#000" text-anchor="middle">${t}</text>`);
    S.push(`<text x="${L - 12}" y="${y(t) + 4}" font-size="12" fill="#000" text-anchor="end">${t}</text>`);
  }
  S.push(`<line x1="${L}" y1="${T + PH}" x2="${L + PW}" y2="${T + PH}" stroke="#000" stroke-width="1.5"/>`);
  S.push(`<line x1="${L}" y1="${T}" x2="${L}" y2="${T + PH}" stroke="#000" stroke-width="1.5"/>`);
  S.push(`<text x="${L + PW / 2}" y="${T + PH + 48}" font-size="14" fill="#000" text-anchor="middle">rank under run-2 rule (net_budgeted, published record)</text>`);
  S.push(`<text x="${L - 54}" y="${T + PH / 2}" font-size="14" fill="#000" text-anchor="middle" transform="rotate(-90 ${L - 54} ${T + PH / 2})">rank under run-3 EFFORT-NEUTRAL primary (net_EN)</text>`);
  S.push(`<line x1="${x(1)}" y1="${y(1)}" x2="${x(25)}" y2="${y(25)}" stroke="#bbb" stroke-width="1" stroke-dasharray="6 4"/>`);
  S.push(`<text x="${x(19)}" y="${y(16.4)}" font-size="11" fill="#888" transform="rotate(45 ${x(19)} ${y(16.4)})">unchanged rank</text>`);
  // points: main = filled square, blind = filled circle; anchor = star drawn last, on top
  for (const r of rows) {
    if (r.slug === ANCHOR) continue;
    const cx = x(r.rank_run2), cy = y(r.rank_en);
    if (r.arm === "main") S.push(`<rect x="${(cx - 5).toFixed(1)}" y="${(cy - 5).toFixed(1)}" width="10" height="10" fill="#000"/>`);
    else S.push(`<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="5" fill="#666"/>`);
  }
  {
    const a = rows.find((r) => r.slug === ANCHOR);
    const cx = x(a.rank_run2), cy = y(a.rank_en);
    const pts = [];
    for (let i = 0; i < 10; i++) {
      const rad = (Math.PI / 5) * i - Math.PI / 2;
      const rr = i % 2 === 0 ? 13 : 5.2;
      pts.push(`${(cx + rr * Math.cos(rad)).toFixed(1)},${(cy + rr * Math.sin(rad)).toFixed(1)}`);
    }
    S.push(`<polygon points="${pts.join(" ")}" fill="#000"/>`);
    S.push(`<text x="${cx - 6}" y="${cy + 34}" font-size="12" font-weight="bold" fill="#000">${esc(ANCHOR)} (anchor): #17 → #1</text>`);
  }
  const ly = T + PH + 78;
  S.push(`<rect x="${L}" y="${ly - 10}" width="10" height="10" fill="#000"/>`);
  S.push(`<text x="${L + 18}" y="${ly}" font-size="12" fill="#000">main (knowing) arm, 7 models</text>`);
  S.push(`<circle cx="${L + 300}" cy="${ly - 5}" r="5" fill="#666"/>`);
  S.push(`<text x="${L + 314}" y="${ly}" font-size="12" fill="#000">blind (pre-2011) arm, 18 models</text>`);
  S.push(`<text x="${L}" y="${ly + 24}" font-size="12" fill="#444">Off-diagonal = the rule change alone re-ranked the model (main-arm moves are rule-only; blind moves combine rule + new adversarial evidence).</text>`);
  S.push(`</svg>`);
  writeIfChanged(path.join(OUT, "fig1-rule-conditional-rank.svg"), S.join("\n"));
  console.log(`fig1-rule-conditional-rank.svg: ${rows.length} models plotted (anchor #17 -> #1)`);
}

// ------------------------------------------------- Fig 2: evidence budget / attacks ------
function fig2() {
  const sorted = [...rows].sort((a, b) => (a.arm === b.arm ? a.slug.localeCompare(b.slug) : a.arm === "main" ? -1 : 1));
  const maxCount = Math.max(...sorted.map((r) => Math.max(r.supports_available, r.contradicts_available)));
  const W = 1000, rowH = 26, L = 352, PW = 560, T = 136, groupGap = 26;
  const H = T + sorted.length * rowH + groupGap + 130;
  const bx = (c) => L + (c / maxCount) * PW;
  const S = [...header(W, H)];
  S.push(`<text x="40" y="40" font-size="20" font-weight="bold" fill="#000">Grounded evidence budget and adversarial load, per model and arm</text>`);
  S.push(`<text x="40" y="64" font-size="13" fill="#444">Solid black = grounded supporting edges; dark gray = grounded contradicting edges (post-run-3 state).</text>`);
  S.push(`<text x="40" y="82" font-size="13" fill="#444">Data: runs/metrics-scores.json (supports_available / contradicts_available; guard means from the same file).</text>`);
  S.push(`<text x="40" y="100" font-size="13" fill="#444">Generated ${stampLocal} by tools/figures.mjs. Anchor outlined and labelled.</text>`);
  let cy = T;
  let prevArm = null;
  for (const r of sorted) {
    if (prevArm === null || r.arm !== prevArm) {
      if (prevArm !== null) cy += groupGap;
      S.push(`<text x="${L}" y="${cy - 8}" font-size="13" font-weight="bold" fill="#000">${r.arm === "main" ? "MAIN (knowing) — 7 models" : "BLIND (pre-2011) — 18 models"}</text>`);
      prevArm = r.arm;
    }
    const isAnchor = r.slug === ANCHOR;
    const wS = (bx(r.supports_available) - L).toFixed(1);
    const wC = (bx(r.contradicts_available) - L).toFixed(1);
    const yS = cy + 2, yC = cy + 13;
    S.push(`<rect x="${L}" y="${yS}" width="${wS}" height="9" fill="#000" ${isAnchor ? 'stroke="#000" stroke-width="1.5"' : ""}/>`);
    S.push(`<rect x="${L}" y="${yC}" width="${wC}" height="9" fill="#777" ${isAnchor ? 'stroke="#000" stroke-width="2"' : 'stroke="#000" stroke-width="0.8"'}/>`);
    S.push(`<text x="${L - 8}" y="${yC + 8}" font-size="10.5" fill="#000" text-anchor="end"${isAnchor ? ' font-weight="bold"' : ""}>${esc(r.slug)}${isAnchor ? "  ◄ anchor" : ""}</text>`);
    cy += rowH;
  }
  const capX = bx(metrics.N_S);
  S.push(`<line x1="${capX.toFixed(1)}" y1="${T - 26}" x2="${capX.toFixed(1)}" y2="${cy}" stroke="#888" stroke-width="1" stroke-dasharray="5 4"/>`);
  S.push(`<text x="${(capX + 6).toFixed(1)}" y="${T - 32}" font-size="11" fill="#444">EFFORT-NEUTRAL per-side caps: N_S = ${metrics.N_S} supports, N_C = ${metrics.N_C} contradicts</text>`);
  const guardBlock = metrics.guard || {};
  const gm = guardBlock.means || {};
  const gr = guardBlock.ratios || {};
  if (gm.main && gm["blind-pre2011"] && gr.supports != null) {
    const mM = gm.main, bM = gm["blind-pre2011"];
    S.push(`<text x="40" y="${cy + 16}" font-size="12" fill="#000">Arm means (grounded): main ${mM.mean_supports.toFixed(2)}S/${mM.mean_contradicts.toFixed(2)}C vs blind ${bM.mean_supports.toFixed(2)}S/${bM.mean_contradicts.toFixed(2)}C — guard ratios ${gr.supports}× / ${gr.contradicts}×, threshold 1.5×.</text>`);
  }
  const ly = cy + 48;
  S.push(`<rect x="40" y="${ly - 10}" width="24" height="9" fill="#000"/>`);
  S.push(`<text x="72" y="${ly - 2}" font-size="12" fill="#000">grounded supports</text>`);
  S.push(`<rect x="220" y="${ly - 10}" width="24" height="9" fill="#777" stroke="#000"/>`);
  S.push(`<text x="252" y="${ly - 2}" font-size="12" fill="#000">grounded contradicts — the attack channel run 3 equalized (blind arm mean 1.67 → 5.00; runs/RUN-3-REPORT.md §4)</text>`);
  S.push(`</svg>`);
  writeIfChanged(path.join(OUT, "fig2-evidence-budget-contradictions.svg"), S.join("\n"));
  console.log(`fig2-evidence-budget-contradictions.svg: ${sorted.length} models, max count ${maxCount}`);
}

fig1();
fig2();
console.log(`figures written to ${path.relative(ROOT, OUT)} (local date ${stampLocal})`);