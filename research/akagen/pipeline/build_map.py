#!/usr/bin/env python3
"""build_map.py — akagen stage 4: render consensus.json as a self-contained
Braintree-style map (map.html). Editorial chart-paper style after
cureallaka/junk/akathisia-reddit-attribution.html; system-grouped layout after
akapath's brainmap; legibility rules inherited from the atlas round-2 spec.

  python pipeline/build_map.py --run runs/<ts>_pilot

No CDN JavaScript; Google-Fonts <link> with system-serif fallbacks only.
Everything is HYPOTHESIS-labeled; run agreement is rendered as a model-
consistency axis, never as truth (AGENTS.md 5).
"""

import argparse
import json
from pathlib import Path

WING = Path(__file__).resolve().parents[1]

SYSTEM_COLORS = {
    "dopaminergic": "#B0574A",
    "serotonergic": "#5B4B7A",
    "noradrenergic": "#0E4F53",
    "GABAergic": "#3C7A4E",
    "glutamatergic": "#A9603B",
    "neuroimmune": "#7A6E33",
    "endocrine/metabolic": "#2F6690",
    "other": "#6B6B66",
}
TIER_PLAIN = {
    "UNANIMOUS": "all {n} runs",
    "STRONG": "{m} of {n} runs",
    "MAJORITY": "3+ runs",
    "SPLIT": "2 runs",
    "SINGLETON": "1 run only",
}
SYMPTOM_SHORT = {
    "inner_restlessness": "inner restlessness",
    "sleep": "sleep disruption",
    "appetite_gi": "appetite / GI",
    "terror_panic": "terror / panic",
    "muscle_tension_pain": "muscle tension / pain",
    "burning_electric": "burning / electric",
    "pacing_motor": "pacing / motor",
    "suicidality": "suicidality",
    "depression_anhedonia": "depression / anhedonia",
    "cognitive": "cognitive",
    "core": "core syndrome",
}

HTML = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>akagen — hypothesis ensemble map</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --paper:#E9EBE4; --card:#F5F5F0; --grid:#CBB9B4; --grid-fine:#DCCFCB;
  --ink:#141C1A; --ink2:#3A443F; --muted:#7A7D74; --rule:#C8CBC1;
  --amber:#B5822A; --trace:#0E4F53; --red:#A93B23; --green:#3C7A4E; --violet:#5B4B7A;
  --fs-display:clamp(2.2rem,5vw,4.2rem); --fs-h2:clamp(1.3rem,2.6vw,1.8rem);
  --fs-body:1rem; --fs-small:.82rem; --fs-micro:.7rem;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"IBM Plex Sans",-apple-system,"Segoe UI",sans-serif;font-size:var(--fs-body);line-height:1.55;-webkit-font-smoothing:antialiased}
.chartpaper{background-color:var(--paper);background-image:
  linear-gradient(var(--grid-fine) .5px,transparent .5px),linear-gradient(90deg,var(--grid-fine) .5px,transparent .5px),
  linear-gradient(var(--grid) .7px,transparent .7px),linear-gradient(90deg,var(--grid) .7px,transparent .7px);
  background-size:8px 8px,8px 8px,40px 40px,40px 40px;background-position:-.5px -.5px,-.5px -.5px,-.7px -.7px,-.7px -.7px}
.wrap{max-width:1240px;margin:0 auto;padding:0 clamp(1rem,3.4vw,2.4rem)}
.mono{font-family:"IBM Plex Mono",ui-monospace,Menlo,monospace}
.eyebrow{font-family:"IBM Plex Mono",monospace;font-size:var(--fs-micro);text-transform:uppercase;letter-spacing:.2em;color:var(--muted);font-weight:500}
.serif{font-family:"Instrument Serif",Georgia,serif;font-weight:400}
header.hero{border-bottom:1px solid var(--rule);padding:clamp(1.6rem,4vw,2.8rem) 0 1.4rem}
.hero h1{font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:var(--fs-display);line-height:1.04;margin:.35rem 0 .4rem}
.tagline{color:var(--ink2);max-width:60ch}
.lane{display:inline-block;font-family:"IBM Plex Mono",monospace;font-size:var(--fs-micro);letter-spacing:.14em;text-transform:uppercase;background:#3a2e10;color:#ffd27a;border-radius:6px;padding:3px 10px;font-weight:600}
.summary{display:flex;flex-wrap:wrap;gap:.5rem 1.6rem;margin:1rem 0 0;padding:.9rem 1.1rem;background:var(--card);border:1px solid var(--rule);border-radius:10px;font-size:.95rem}
.summary b{font-weight:600}
.ctls{display:flex;flex-wrap:wrap;gap:.5rem;align-items:center;margin:1rem 0 .4rem}
.ctls input{font:inherit;font-size:.9rem;background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:6px 10px;width:230px}
.ctls .toggle{font:inherit;font-size:.85rem;background:var(--card);border:1px solid var(--rule);border-radius:8px;padding:5px 10px;cursor:pointer}
.ctls .toggle.on{background:var(--trace);color:#fff;border-color:var(--trace)}
.legend{display:flex;flex-wrap:wrap;gap:.4rem 1.1rem;font-size:var(--fs-small);color:var(--ink2);margin:.4rem 0 .8rem}
.legend .dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:5px;vertical-align:-1px;border:1px solid var(--ink2)}
svg.map{width:100%;height:auto;display:block;background:transparent}
.mech{cursor:pointer}
.mech.dim{opacity:.12}
.edge{fill:none}
.edge.dim{opacity:.05}
.symcard{cursor:pointer}
.symcard.dim{opacity:.18}
.panel{position:sticky;bottom:0;background:var(--card);border-top:2px solid var(--ink);margin-top:1rem;max-height:44vh;overflow:auto;display:none}
.panel.open{display:block}
.panel-inner{padding:1rem clamp(1rem,3vw,2rem) 1.3rem}
.panel h3{margin:.2rem 0 .3rem;font-family:"Instrument Serif",Georgia,serif;font-weight:400;font-size:1.5rem}
.chip{display:inline-block;font-size:var(--fs-micro);font-family:"IBM Plex Mono",monospace;border:1px solid var(--rule);border-radius:999px;padding:1px 8px;margin:2px 4px 2px 0;background:var(--paper)}
.chip.warn{background:#f6e7c8;border-color:var(--amber);color:#6e4a00}
.why{background:var(--paper);border-left:3px solid var(--trace);padding:.5rem .8rem;margin:.45rem 0;font-size:.9rem;color:var(--ink2)}
.why .src{display:block;font-family:"IBM Plex Mono",monospace;font-size:var(--fs-micro);color:var(--muted);margin-top:.25rem}
.cite{font-size:var(--fs-small);color:var(--ink2)}
footer{border-top:1px solid var(--rule);margin-top:2rem;padding:1.1rem 0 2.4rem;color:var(--muted);font-size:var(--fs-small)}
kbd{font-family:"IBM Plex Mono",monospace;font-size:.8em;background:var(--card);border:1px solid var(--rule);border-radius:4px;padding:0 4px}
</style>
</head>
<body class="chartpaper">
<div class="wrap">
<header class="hero">
  <div class="hero-tag" style="display:flex;gap:.8rem;align-items:baseline;flex-wrap:wrap">
    <span class="eyebrow">akagen · hypothesis wing</span>
    <span class="eyebrow" id="runmeta"></span>
  </div>
  <h1>The ensemble's mechanism map<span style="color:var(--muted)">.</span></h1>
  <p class="tagline">Five independent OpenEvidence (<span class="mono" id="profs"></span>) runs were asked, separately, which neurophysiological mechanisms they judge most likely to explain akathisia and its ten most-reported descriptors. The circles below are what came back — sized by how many runs independently mentioned a mechanism.</p>
  <span class="lane">HYPOTHESIS WING — a map of model beliefs, not evidence. Not treatment guidance.</span>
  <div class="summary" id="summary"></div>
</header>

<div class="ctls">
  <input id="q" placeholder="find a mechanism (ANDed tokens)  /" autocomplete="off">
  <button class="toggle" id="t3">core only (3+ runs)</button>
  <button class="toggle" id="tc">cited only</button>
</div>
<div class="legend" id="legend"></div>

<svg class="map" id="map" viewBox="0 0 1400 940" preserveAspectRatio="xMidYMin meet" role="img" aria-label="mechanism ensemble map"></svg>

<div class="panel" id="panel"><div class="panel-inner" id="panelInner"></div></div>

<footer>
  <p><b>Honest limits.</b> Ensemble consensus reduces variance, not bias: runs can share a wrong belief, and agreement here is <b>model-consistency</b>, never biological validity. Citations are recorded exactly as the source answer gave them and were not re-verified. Singleton circles are one run's belief — kept visible on purpose, drawn small and quiet.</p>
  <p id="ledger" class="mono" style="font-size:var(--fs-micro)"></p>
  <p class="eyebrow" style="margin-top:.8rem">akagen · one-way firewall · reads the corpus, writes only itself · research artifact</p>
</footer>
</div>

<script>
const DATA = /*__AKAGEN_DATA__*/null;
const SYM_SHORT = /*__SYM_SHORT__*/null;
const SYS_COLORS = /*__SYS_COLORS__*/null;
const $ = s => document.querySelector(s);
const esc = s => String(s == null ? "" : s).replace(/\x26/g, "\x26amp;").replace(/\x3C/g, "\x26lt;").replace(/\x3E/g, "\x26gt;").replace(/\x22/g, "\x26quot;");
const SVGNS = "http://www.w3.org/2000/svg";
function sv(tag, attrs, parent){ const e = document.createElementNS(SVGNS, tag); for (const [k,v] of Object.entries(attrs||{})) e.setAttribute(k, v); if (parent) parent.appendChild(e); return e; }

const runsN = DATA.summary.n_runs;
const shortTier = {UNANIMOUS: "all " + runsN + " runs", STRONG: (runsN-1) + " of " + runsN + " runs", MAJORITY: "3 runs", SPLIT: "2 runs", SINGLETON: "1 run only"};

// ---------- header ----------
$("#runmeta").textContent = DATA.meta.run_label;
$("#profs").textContent = DATA.meta.profiles;
{
  const s = DATA.summary;
  $("#summary").innerHTML =
    "<span><b>" + s.clusters + "</b> distinct mechanisms came back across <b>" + s.n_runs + "</b> runs.</span>" +
    "<span><b>" + (s.tiers.UNANIMOUS||0) + "</b> unanimous · <b>" + (s.tiers.STRONG||0) + "</b> " + (runsN-1) + "/5 · <b>" + (s.tiers.MAJORITY||0) + "</b> 3-run · <b>" + (s.tiers.SPLIT||0) + "</b> 2-run · <b>" + (s.tiers.SINGLETON||0) + "</b> single-run.</span>" +
    "<span><b>" + s.literature_anchored + "</b> carried citations.</span>" +
    "<span><b>" + s.direction_conflicts + "</b> had runs disagree on direction — <span style='color:var(--amber)'>amber dashed</span>, never averaged away.</span>";
  $("#ledger").textContent = "runs: " + s.runs.join(", ") + " · extractors: " + s.extractors.join(" + ") + " · extractor-confirmed clusters: " + s.extractor_confirmed + " · generated " + DATA.meta.generated_at_utc;
}
$("#legend").innerHTML =
  "<span><i class='dot' style='width:22px;height:22px'></i> " + runsN + "/5 runs</span>" +
  "<span><i class='dot' style='width:12px;height:12px'></i> 3 runs</span>" +
  "<span><i class='dot' style='width:7px;height:7px'></i> single run</span>" +
  "<span><i class='dot' style='background:#fff;border-style:solid'></i> solid ring = citations given</span>" +
  "<span><i class='dot' style='background:#fff;border-style:dashed'></i> dashed ring = no citation given</span>" +
  "<span><i class='dot' style='background:#f6e7c8;border-color:var(--amber)'></i> runs disagreed on direction</span>" +
  "<span>colour = mechanism system:</span>" +
  Object.entries(SYS_COLORS).filter(([k])=>k!=="other").map(([k,c])=>"<span><i class='dot' style='background:"+c+";border-color:"+c+"'></i>"+k+"</span>").join("");

// ---------- layout ----------
const systems = [...new Set(DATA.clusters.map(c => c.system))];
const cols = 2, rows = Math.ceil(systems.length / cols);
const BAND_W = 470, BAND_H = 300, GRID_X = 10, GRID_Y = 150;
const MAP_H = Math.max(940, GRID_Y + rows * BAND_H + 40);
const SYM_X = 1000, SYM_W = 385;
$("#map").setAttribute("viewBox", "0 0 1400 " + MAP_H);
const pos = {};   // cluster id -> {x, y, r}
{
  systems.forEach((sys, si) => {
    const col = si % cols, row = Math.floor(si / cols);
    const bx = GRID_X + col * (BAND_W + 30), by = GRID_Y + row * BAND_H;
    const members = DATA.clusters.filter(c => c.system === sys)
      .sort((a, b) => b.n_runs - a.n_runs || a.name.localeCompare(b.name));
    const perRow = 4;
    members.forEach((c, mi) => {
      const r = {5:24, 4:20, 3:16, 2:12, 1:8}[c.n_runs] || 8;
      const gx = bx + 10 + (mi % perRow) * 108 + r;
      const gy = by + 34 + Math.floor(mi / perRow) * 64;
      pos[c.id] = {x: gx, y: gy, r};
    });
  });
}
const SYM_POS = {};
{
  const list = DATA.symptoms.filter(s => s.id !== "core");
  list.forEach((s, i) => { SYM_POS[s.id] = {x: SYM_X, y: 168 + i * 62, w: SYM_W, h: 50}; });
  const core = DATA.symptoms.find(s => s.id === "core");
  if (core) SYM_POS.core = {x: SYM_X, y: 168 + list.length * 62 + 10, w: SYM_W, h: 50};
}

// ---------- draw ----------
const svg = $("#map");
function draw(){
  svg.innerHTML = "";
  // system band frames
  systems.forEach((sys, si) => {
    const col = si % cols, row = Math.floor(si / cols);
    const bx = GRID_X + col * (BAND_W + 30), by = GRID_Y + row * BAND_H;
    sv("rect", {x:bx, y:by, width:BAND_W, height:BAND_H-24, rx:10, fill:"#F5F5F0", stroke:"#C8CBC1", "stroke-dasharray":"none", opacity:.72}, svg);
    const t = sv("text", {x:bx+12, y:by+20, "font-size":11, fill:"#7A7D74", "font-family":"IBM Plex Mono,monospace", "letter-spacing":"1.6"}, svg);
    t.textContent = sys.toUpperCase() + " SYSTEM";
  });
  // edges first (under nodes)
  const eg = sv("g", {}, svg);
  for (const s of DATA.symptoms){
    const sp = SYM_POS[s.id]; if (!sp) continue;
    for (const m of s.mechanisms){
      const mp = pos[m.id]; if (!mp) continue;
      const cl = DATA.clusters.find(c => c.id === m.id);
      const w = {5:3.4,4:3,3:2.4,2:1.6,1:1}[m.n_runs] || 1;
      const col = cl.direction_conflict ? "#B5822A" : (SYS_COLORS[cl.system] || "#6B6B66");
      const e = sv("path", {class:"edge", d: bezier(mp, sp), stroke: col, "stroke-width": w,
        opacity: cl.direction_conflict ? .85 : (m.n_runs === 1 ? .3 : .55),
        "stroke-dasharray": cl.direction_conflict ? "7 5" : "none"}, eg);
      e.dataset.mid = m.id; e.dataset.sid = s.id;
    }
  }
  // symptom cards
  for (const s of DATA.symptoms){
    const sp = SYM_POS[s.id]; if (!sp) continue;
    const g = sv("g", {class:"symcard", "data-sid": s.id}, svg);
    sv("rect", {x:sp.x, y:sp.y, width:sp.w, height:sp.h, rx:9, fill:"#F5F5F0", stroke:"#141C1A", "stroke-width": s.id === "core" ? 1.6 : .8, opacity:.95}, g);
    const t = sv("text", {x:sp.x+12, y:sp.y+21, "font-size":13, "font-weight":600, fill:"#141C1A"}, g);
    t.textContent = SYM_SHORT[s.id] || s.label;
    const t2 = sv("text", {x:sp.x+12, y:sp.y+38, "font-size":10, fill:"#7A7D74", "font-family":"IBM Plex Mono,monospace"}, g);
    t2.textContent = (s.id === "core" ? "the syndrome itself" : DATA.meta.descriptor_counts[s.id] != null ? DATA.meta.descriptor_counts[s.id].toLocaleString() + " users reported" : "") + " · " + s.mechanisms.length + " mechanisms";
    g.addEventListener("click", () => focusSymptom(s.id));
  }
  // mechanism nodes
  for (const c of DATA.clusters){
    const p = pos[c.id]; if (!p) continue;
    const col = SYS_COLORS[c.system] || "#6B6B66";
    const g = sv("g", {class:"mech", "data-mid": c.id}, svg);
    sv("circle", {cx:p.x, cy:p.y, r:p.r, fill: c.n_runs === 1 ? "#EDEDE6" : col, "fill-opacity": c.n_runs === 1 ? .55 : .88,
      stroke:"#141C1A", "stroke-width": c.literature_anchored ? 1.4 : 1, "stroke-dasharray": c.literature_anchored ? "none" : "3 3"}, g);
    if (c.direction_conflict){
      const chip = sv("g", {}, g);
      sv("circle", {cx:p.x + p.r - 2, cy:p.y - p.r + 2, r:6, fill:"#B5822A", stroke:"#141C1A", "stroke-width":.8}, chip);
      const t = sv("text", {x:p.x + p.r - 2, y:p.y - p.r + 5, "font-size":8.5, fill:"#fff", "text-anchor":"middle", "font-weight":700}, chip);
      t.textContent = "≠";
    }
    const label = sv("text", {x:p.x, y:p.y + p.r + 12, "font-size":9.5, fill:"#3A443F", "text-anchor":"middle"}, g);
    label.textContent = trim(c.name, 26);
    g.addEventListener("click", ev => { ev.stopPropagation(); openPanel(c); });
    g.addEventListener("mouseenter", () => highlight(c.id, null));
    g.addEventListener("mouseleave", () => highlight(null, null));
  }
}
function bezier(mp, sp){
  const x1 = mp.x + mp.r, y1 = mp.y, x2 = sp.x, y2 = sp.y + 25;
  const mx = (x1 + x2) / 2;
  return "M" + x1 + " " + y1 + " C " + mx + " " + y1 + ", " + mx + " " + y2 + ", " + x2 + " " + y2;
}
function trim(s, n){ s = String(s); return s.length > n ? s.slice(0, n-1) + "…" : s; }

function highlight(mid, sid){
  const q = $("#q").value.toLowerCase().split(/\s+/).filter(Boolean);
  const hay = c => [c.name, c.target, (c.explains||[]).join(" "), (c.why_quotes||[]).map(w=>w.text).join(" ")].join(" ").toLowerCase();
  const match = c => !q.length || q.every(t => hay(c).includes(t));
  const t3 = $("#t3").classList.contains("on"), tc = $("#tc").classList.contains("on");
  for (const g of svg.querySelectorAll(".mech")){
    const c = DATA.clusters.find(x => x.id === g.dataset.mid);
    const pass = c && match(c) && (!t3 || c.n_runs >= 3) && (!tc || c.literature_anchored);
    const hi = mid ? c.id === mid : (sid ? DATA.symptoms.find(s=>s.id===sid).mechanisms.some(m=>m.id===c.id) : true);
    g.classList.toggle("dim", !pass || !hi);
  }
  for (const e of svg.querySelectorAll(".edge")){
    const c = DATA.clusters.find(x => x.id === e.dataset.mid);
    const pass = c && match(c) && (!t3 || c.n_runs >= 3) && (!tc || c.literature_anchored);
    const hi = mid ? e.dataset.mid === mid : (sid ? e.dataset.sid === sid : true);
    e.classList.toggle("dim", !pass || !hi);
  }
  for (const g of svg.querySelectorAll(".symcard")){
    g.classList.toggle("dim", mid != null);
  }
}

let focusSid = null;
function focusSymptom(sid){
  focusSid = (focusSid === sid) ? null : sid;
  highlight(null, focusSid);
  for (const g of svg.querySelectorAll(".symcard")) g.classList.toggle("dim", focusSid != null && g.dataset.sid !== focusSid);
}

// ---------- filters ----------
$("#q").addEventListener("input", () => highlight(null, focusSid));
$("#t3").addEventListener("click", e => { e.target.classList.toggle("on"); highlight(null, focusSid); });
$("#tc").addEventListener("click", e => { e.target.classList.toggle("on"); highlight(null, focusSid); });
addEventListener("keydown", ev => {
  if (ev.target.tagName === "INPUT"){ if (ev.key === "Escape") ev.target.blur(); return; }
  if (ev.key === "/"){ ev.preventDefault(); $("#q").focus(); }
  if (ev.key === "Escape"){ $("#q").value = ""; focusSid = null; closePanel(); highlight(null, null); for (const g of svg.querySelectorAll(".symcard")) g.classList.remove("dim"); }
});

// ---------- details panel ----------
function openPanel(c){
  const p = $("#panel"); p.classList.add("open");
  const el = $("#panelInner");
  const dirChips = Object.entries(c.directions || {}).map(([r,d]) => "<span class='chip " + (c.direction_conflict ? "warn" : "") + "'>run " + r + ": " + d + "</span>").join("");
  el.innerHTML =
    "<div class='eyebrow'>" + esc(c.system) + " system · " + esc(shortTier[c.tier] || c.tier) + (c.extractor_confirmed_runs && c.extractor_confirmed_runs.length ? " · both extractors agree on " + c.extractor_confirmed_runs.length + " run(s)" : "") + "</div>" +
    "<h3>" + esc(c.name) + "</h3>" +
    (c.target ? "<p style='margin:.2rem 0 .4rem'><b>Target:</b> " + esc(c.target) + "</p>" : "") +
    "<div>" + dirChips + (c.direction_conflict ? "<span class='chip warn'>runs disagree — shown, not averaged</span>" : "<span class='chip'>direction: " + esc(c.direction) + "</span>") + "</div>" +
    "<div style='margin:.4rem 0'>" + (c.explains || []).map(x => "<span class='chip'>" + esc(SYM_SHORT[x] || x) + "</span>").join("") + "</div>" +
    (c.why_quotes || []).slice(0, 3).map(w => "<div class='why'>“" + esc(w.text) + "”<span class='src'>— verbatim from " + esc(w.source) + "</span></div>").join("") +
    ((c.citations || []).length ? "<p class='cite'><b>As-given citations</b> (not re-verified): " + (c.citations.map(x => esc(x.text)).join(" · ")) + "</p>" : "<p class='cite' style='color:var(--red)'>No citation given — this circle is one or more models' reasoning, nothing more.</p>") +
    (c.test ? "<p class='cite'><b>Would be weakened by:</b> " + esc(c.test) + "</p>" : "");
  p.scrollIntoView({block: "nearest"});
}
function closePanel(){ $("#panel").classList.remove("open"); }

draw();
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    args = ap.parse_args()
    run_dir = WING / args.run
    consensus = json.loads((run_dir / "consensus.json").read_text(encoding="utf-8-sig"))
    atlas = Path(r"<home>\akathisia\cureallaka\data\processed\atlas\atlas_v1.json")
    counts = {}
    if atlas.exists():
        a = json.loads(atlas.read_text(encoding="utf-8"))
        for did, _ in SYMPTOM_SHORT.items():
            if did == "core":
                continue
            counts[did] = a["descriptors"]["symptoms"]["users_per_bucket"].get(
                {"inner_restlessness": "inner restlessness/agitation", "sleep": "sleep disruption",
                 "appetite_gi": "appetite/GI", "terror_panic": "terror/fear/panic",
                 "muscle_tension_pain": "muscle tension/pain", "burning_electric": "burning/electric/vibration",
                 "pacing_motor": "pacing/motor movement", "suicidality": "suicidality",
                 "depression_anhedonia": "depression/anhedonia", "cognitive": "cognitive impairment"}.get(did, ""), None)
    manifest_path = run_dir / "asks.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    data = {
        "meta": {
            "run_label": args.run,
            "profiles": manifest.get("profile", "snow") + " × " + str(manifest.get("runs", consensus["summary"]["n_runs"])),
            "generated_at_utc": consensus["meta"]["generated_at_utc"],
            "descriptor_counts": counts,
            "lane": consensus["meta"]["lane"],
        },
        "summary": consensus["summary"],
        "clusters": consensus["clusters"],
        "symptoms": consensus["symptoms"],
    }
    html = (HTML
            .replace("/*__AKAGEN_DATA__*/null", json.dumps(data, ensure_ascii=True))
            .replace("/*__SYM_SHORT__*/null", json.dumps(SYMPTOM_SHORT))
            .replace("/*__SYS_COLORS__*/null", json.dumps(SYSTEM_COLORS)))
    out = run_dir / "map.html"
    out.write_text(html, encoding="utf-8")
    print("wrote", out, "({:.1f} KB)".format(out.stat().st_size / 1024))


if __name__ == "__main__":
    main()
