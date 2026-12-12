#!/usr/bin/env node
// Builds the brain map: graph/nodes.json, graph/edges.json and a fully
// self-contained graph/brainmap.html (no CDN, no build step - it opens from disk
// and is safe to publish as an Artifact).
//
// Nodes are pathways, molecular targets and circuit loci. Edges come from
// declared interactions plus the structural pathway->target and pathway->locus
// links, which is what makes shared mechanisms visible as convergence.
import fs from 'node:fs';
import path from 'node:path';
import { DIRS, loadPathways, writeJSON, ENUMS } from './lib/core.mjs';

const PH = ENUMS.phenotypes;

// How hard a pathway is held to its system anchor. It competes with ~9k
// interaction springs pulling the clusters back together, so set too low the
// ring collapses into one blob. Declared here, not next to renderHTML: the
// top-level build call runs before anything declared further down the file.
const GROUP_PULL = Number(process.env.AKAPATH_MAP_PULL || 0.22);

function build() {
  const items = loadPathways().map((x) => x.data);
  const nodes = new Map();
  const edges = [];
  const addNode = (id, n) => { if (!nodes.has(id)) nodes.set(id, { id, ...n }); return nodes.get(id); };

  for (const p of items) {
    const eff = Object.fromEntries(PH.map((ph) => [ph, p.phenotype_ratings?.[ph]?.effect ?? 0]));
    addNode(`pw:${p.slug}`, {
      kind: 'pathway',
      label: p.canonical_name,
      slug: p.slug,
      system: p.system,
      one_line: p.one_line,
      composite: p.scores?.composite ?? 0,
      discovery: p.scores?.discovery_value ?? 0,
      translational: p.scores?.translational_readiness ?? 0,
      evidence: p.scores?.best_evidence_tier || null,
      evidence_strength: p.scores?.evidence_strength ?? 0,
      signature: p.scores?.signature || '',
      mode: p.mechanism?.mode || 'unclear',
      component: p.mechanism?.acts_on_component || 'unclear',
      effects: eff,
      chain: p.mechanism?.chain || [],
      circuit: p.mechanism?.circuit || '',
      symptom: p.mechanism?.symptom || '',
      counter: p.mechanism?.counter_argument || '',
      predictions: p.testable_predictions || [],
      interventions: (p.interventions || []).map((i) => i.name),
      risks: (p.risks || []).map((r) => r.risk),
      status: p.status || 'draft',
      revision: p.provenance?.revision ?? 1,
    });

    for (const t of p.targets || []) {
      if (!t.symbol) continue;
      const id = `tg:${t.symbol.toUpperCase()}`;
      const n = addNode(id, { kind: 'target', label: t.symbol.toUpperCase(), name: t.name || '', target_kind: t.kind, degree: 0 });
      n.degree++;
      edges.push({ source: `pw:${p.slug}`, target: id, kind: 'acts_on', label: t.direction });
    }
    for (const loc of p.circuit_loci || []) {
      const id = `loc:${loc}`;
      const n = addNode(id, { kind: 'locus', label: loc.replace(/_/g, ' '), degree: 0 });
      n.degree++;
      edges.push({ source: `pw:${p.slug}`, target: id, kind: 'localises_to' });
    }
    for (const ix of p.interactions || []) {
      if (!ix.slug) continue;
      edges.push({
        source: `pw:${p.slug}`, target: `pw:${ix.slug}`, kind: 'interaction',
        label: ix.type, note: ix.note || '', confidence: ix.confidence ?? null,
        dangling: !items.some((q) => q.slug === ix.slug),
      });
    }
  }

  // Drop edges pointing at pathways that were never written, but keep a record -
  // they are the map's own to-do list.
  const dangling = edges.filter((e) => e.dangling).map((e) => e.target.replace(/^pw:/, ''));
  const live = edges.filter((e) => nodes.has(e.source) && nodes.has(e.target));

  return {
    generated_at: new Date().toISOString(),
    nodes: [...nodes.values()],
    edges: live,
    dangling_targets: [...new Set(dangling)].sort(),
    stats: {
      pathways: [...nodes.values()].filter((n) => n.kind === 'pathway').length,
      targets: [...nodes.values()].filter((n) => n.kind === 'target').length,
      loci: [...nodes.values()].filter((n) => n.kind === 'locus').length,
      edges: live.length,
    },
  };
}

// Settle the layout here rather than in the reader's browser. The simulation is
// deterministic - golden-angle seeding, no RNG unless a node escapes, which the
// clamps prevent - so what Node computes is exactly what the browser would have
// computed, minus ~400 frames of jank on every single open. The page ships with
// coordinates and starts at alpha 0; interaction repaints but never reheats it,
// because reheating a frozen layout resumes the collapse toward the force
// model's packed equilibrium - the slow gravity every node click used to cause.
//
// This runs the page's own script, so there is no second copy of the physics to
// drift out of sync.
// Spread the systems over a DISC, not a ring. A ring leaves a hole in the middle
// that every cross-system interaction edge has to traverse - 9k chords through
// empty space, which reads as worse noise than the hairball it replaced, and
// gives the reader nothing when they zoom into the centre. Golden-angle
// placement on sqrt-spaced radii fills the area evenly, and the disc radius is
// derived from summed cluster areas so it tracks the corpus.
function systemAnchors(graph) {
  const count = {};
  for (const n of graph.nodes) if (n.kind === 'pathway') count[n.system || 'other'] = (count[n.system || 'other'] || 0) + 1;
  const sys = Object.entries(count).sort((a, b) => b[1] - a[1]);
  if (!sys.length) return {};
  const SPACING = Number(process.env.AKAPATH_MAP_SPACING || 62);
  // Room each cluster needs, then the disc that holds them all with slack.
  const areas = sys.map(([, v]) => Math.PI * Math.pow(Math.sqrt(v) * SPACING * 0.5, 2));
  const R = Math.max(900, Math.sqrt(areas.reduce((a, b) => a + b, 0) / Math.PI) * 1.35);
  const GA = Math.PI * (3 - Math.sqrt(5));
  const out = {};
  sys.forEach(([name], i) => {
    const r = R * Math.sqrt((i + 0.5) / sys.length), a = i * GA;
    out[name] = [Math.round(Math.cos(a) * r), Math.round(Math.sin(a) * r)];
  });
  return out;
}

function precomputeLayout(graph) {
  graph.system_anchors = systemAnchors(graph);
  const src = renderHTML(graph).match(/<script>([\s\S]*)<\/script>/)[1]
    + '\n;globalThis.__L={nodes:()=>nodes,repulse,springs,integrate,'
    + 'cool:()=>COOL,get:()=>alpha,set:(v)=>{alpha=v;},'
    + 'reset:(gm)=>{groupMode=!!gm;alpha=1;for(let i=0;i<nodes.length;i++){const n=nodes[i];'
    + 'const r=R0*Math.sqrt((i+.5)/nodes.length),a=i*GA;'
    + 'const bx=(gm&&n.anchor)?n.anchor[0]:0, by=(gm&&n.anchor)?n.anchor[1]:0;'
    + 'const s=(gm&&n.anchor)?0.12:1;'
    + 'n.x=bx+Math.cos(a)*r*s;n.y=by+Math.sin(a)*r*s;n.vx=n.vy=n.fx=n.fy=0;}}};';
  const el = () => ({
    getBoundingClientRect: () => ({ width: 1200, height: 800, left: 0, top: 0 }),
    addEventListener() {}, style: {}, classList: { toggle() {} }, dataset: {},
    set innerHTML(v) {}, width: 1200, height: 800,
    getContext: () => new Proxy({}, { get: () => () => {} }),
  });
  const win = {
    document: { getElementById: () => el(), querySelectorAll: () => [], body: {} },
    getComputedStyle: () => ({ color: '#000' }),
    ResizeObserver: class { observe() {} },
    matchMedia: () => ({ addEventListener() {} }),
    requestAnimationFrame: () => 0,
    devicePixelRatio: 1, addEventListener() {},
    Math, JSON, Map, Set, Number, String, Object, Array, console,
  };
  new Function(...Object.keys(win), src)(...Object.values(win));

  const L = globalThis.__L;
  const settle = (grouped) => {
    L.reset(grouped);
    let frames = 0;
    while (L.get() > 0 && frames < 2000) {
      L.repulse(); L.springs(); L.integrate();
      L.set(Math.max(0, L.get() - L.cool()));
      frames++;
    }
    return new Map(L.nodes().map((n) => [n.id, [n.x, n.y]]));
  };

  // Two passes: the single force graph, then the system-grouped one. Shipping
  // both means the reader toggles between them instantly.
  const force = settle(false);
  const grouped = settle(true);
  delete globalThis.__L;

  const r1 = (v) => Math.round(v * 10) / 10;   // 0.1px, below any visible difference
  let unplaced = 0;
  for (const n of graph.nodes) {
    const f = force.get(n.id), g = grouped.get(n.id);
    const ok = f && g && f.every(Number.isFinite) && g.every(Number.isFinite);
    if (!ok) { unplaced++; continue; }
    n.x = r1(f[0]); n.y = r1(f[1]);
    n.gx = r1(g[0]); n.gy = r1(g[1]);
  }
  // Only claim a settled layout if every node got one in both; otherwise the
  // page falls back to seeding and settling itself, which is still correct.
  graph.prelaid = unplaced === 0;
  return { unplaced };
}

const g = build();
const t0 = Date.now();
const laid = precomputeLayout(g);
const layoutMs = Date.now() - t0;

fs.mkdirSync(DIRS.graph, { recursive: true });
writeJSON(path.join(DIRS.graph, 'nodes.json'), g.nodes);
writeJSON(path.join(DIRS.graph, 'edges.json'), g.edges);
writeJSON(path.join(DIRS.graph, 'graph.json'), g);

fs.writeFileSync(path.join(DIRS.graph, 'brainmap.html'), renderHTML(g), 'utf8');

console.log(`\nbrain map built:`);
console.log(`  ${g.stats.pathways} pathways, ${g.stats.targets} targets, ${g.stats.loci} loci, ${g.stats.edges} edges`);
console.log(`  2 layouts precomputed in ${(layoutMs / 1000).toFixed(1)}s` +
  (laid.unplaced ? ` - ${laid.unplaced} node(s) unplaced, page will settle itself` : ', page opens ready'));
if (g.dangling_targets.length) console.log(`  ${g.dangling_targets.length} dangling interaction target(s): ${g.dangling_targets.slice(0, 8).join(', ')}${g.dangling_targets.length > 8 ? ' ...' : ''}`);
console.log(`  -> ${path.join(DIRS.graph, 'brainmap.html')}`);

function renderHTML(graph) {
  const data = JSON.stringify(graph).replace(/</g, '\\u003c');
  return `<title>Akathisia Brain Map</title>
<style>
:root{
  --bg:#f7f7f5; --panel:#fff; --ink:#1a1a18; --muted:#6b6b66; --line:#e2e2dd;
  --accent:#7a5cff; --pos:#1f9d55; --neg:#d64545; --chip:#f0f0ec;
}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){
  --bg:#14140f; --panel:#1d1d18; --ink:#ecece6; --muted:#9a9a92; --line:#2f2f28;
  --accent:#a894ff; --pos:#4ade80; --neg:#f87171; --chip:#26261f;
}}
:root[data-theme="dark"]{
  --bg:#14140f; --panel:#1d1d18; --ink:#ecece6; --muted:#9a9a92; --line:#2f2f28;
  --accent:#a894ff; --pos:#4ade80; --neg:#f87171; --chip:#26261f;
}
*{box-sizing:border-box}
/* Flex column rather than a magic "100vh - 56px": the control bars wrap on
   narrow windows, so any hardcoded chrome height is wrong at some width, and
   an over-tall .wrap is what feeds an over-tall canvas. */
body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  display:flex;flex-direction:column;height:100vh;overflow:hidden}
header{padding:14px 18px;border-bottom:1px solid var(--line);display:flex;gap:16px;align-items:baseline;flex-wrap:wrap}
h1{font-size:16px;margin:0;font-weight:650;letter-spacing:-.01em}
.sub{color:var(--muted);font-size:12.5px}
/* minmax(0,...) on BOTH axes is load-bearing. A canvas carries an intrinsic
   aspect ratio from its width/height attributes, and a bare 1fr track is
   minmax(auto,1fr) whose auto minimum is the item's min-content size. With an
   auto-sized row, height:100% on the canvas does not resolve, so the used height
   falls back to that aspect ratio - a canvas seeded 29x320 before layout
   resolved produced a 925x10207 element, i.e. a 9.4MP backing store repainted
   every frame. Definite tracks keep the percentage resolvable and the ratio
   unused. */
.wrap{display:grid;grid-template-columns:minmax(0,1fr) 340px;grid-template-rows:minmax(0,1fr);flex:1;min-height:0}
@media(max-width:820px){.wrap{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,1fr) 40vh}#side{border-left:none;border-top:1px solid var(--line)}}
header,.ctl,.legend{flex:none}
#cv{width:100%;height:100%;display:block;cursor:grab;min-width:0;min-height:0}
#cv:active{cursor:grabbing}
#side{border-left:1px solid var(--line);background:var(--panel);overflow-y:auto;padding:14px}
.ctl{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:8px 18px;border-bottom:1px solid var(--line);background:var(--panel)}
button,select,input{font:inherit;background:var(--chip);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:4px 10px;cursor:pointer}
#q{width:190px;cursor:text}
mark{background:#ffd54a;color:#1a1a18;border-radius:3px;padding:0 1px}
button.on{background:var(--accent);color:#fff;border-color:transparent}
.k{font-size:11px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em;margin:14px 0 5px}
.chip{display:inline-block;background:var(--chip);border:1px solid var(--line);border-radius:999px;padding:1px 8px;font-size:11.5px;margin:2px 3px 2px 0}
.sig{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px}
.pos{color:var(--pos)}.neg{color:var(--neg)}
ul{margin:4px 0;padding-left:17px}li{margin:3px 0}
.empty{color:var(--muted);padding:30px 6px;text-align:center;font-size:13px}
.legend{display:flex;gap:10px;flex-wrap:wrap;font-size:11.5px;color:var(--muted);padding:6px 18px}
.dot{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.note{font-size:11.5px;color:var(--muted);border-top:1px solid var(--line);margin-top:16px;padding-top:10px}
</style>
<header>
  <h1>Akathisia Brain Map</h1>
  <span class="sub">${graph.stats.pathways} pathways &middot; ${graph.stats.targets} targets &middot; ${graph.stats.loci} loci &middot; ${graph.stats.edges} edges</span>
</header>
<div class="ctl">
  <span class="sub">find</span>
  <input id="q" type="search" aria-label="find nodes" autocomplete="off" spellcheck="false">
  <span id="qstat" class="sub"></span>
  <span class="sub" style="margin-left:10px">phenotype</span>
  <button data-ph="all" class="on">all</button>
  <button data-ph="acute">acute</button>
  <button data-ph="tardive">tardive</button>
  <button data-ph="withdrawal">withdrawal</button>
  <button data-ph="chronic">chronic</button>
  <span class="sub" style="margin-left:10px">size by</span>
  <select id="size"><option value="composite">composite</option><option value="discovery">discovery value</option><option value="translational">translational readiness</option><option value="degree">connections</option></select>
  <span class="sub" style="margin-left:10px">hubs</span>
  <input id="hub" type="range" min="0" max="20" value="0" style="width:110px;padding:0" aria-label="show top N most-connected pathways">
  <span id="hubv" class="sub"></span>
  <button id="reset">reset view</button>
</div>
<div class="ctl">
  <span class="sub">layout</span>
  <select id="layout">
    <option value="system">grouped by system</option>
    <option value="force">single force graph</option>
  </select>
  <span class="sub" style="margin-left:10px">show</span>
  <select id="show">
    <option value="pw">pathways only</option>
    <option value="pw_tg">pathways + targets</option>
    <option value="all">everything</option>
  </select>
  <span class="sub" style="margin-left:10px">edges</span>
  <select id="edges">
    <option value="interaction">interactions only</option>
    <option value="all">all</option>
    <option value="none">none</option>
  </select>
  <span class="sub" style="margin-left:10px">labels</span>
  <select id="labels">
    <option value="auto">auto (declutter)</option>
    <option value="hubs">headings only</option>
    <option value="all">every node</option>
    <option value="none">none</option>
  </select>
</div>
<div class="legend">
  <span><i class="dot" style="background:var(--accent)"></i>pathway</span>
  <span><i class="dot" style="background:#e0a030"></i>molecular target</span>
  <span><i class="dot" style="background:#3aa0c8"></i>circuit locus</span>
  <span>edge opacity = interaction confidence &middot; node size = selected score &middot; dimmed = does not help the selected phenotype &middot; find hides nodes whose record lacks the text</span>
</div>
<div class="wrap">
  <canvas id="cv"></canvas>
  <div id="side"><div class="empty">Click any node for its mechanism, ratings and predictions.</div></div>
</div>
<script>
const G = ${data};
const KIND_COLOR = { pathway:'#7a5cff', target:'#e0a030', locus:'#3aa0c8' };
let phenotype='all', sizeBy='composite', sel=null;
// Find-box tokens (empty = no filter). Declared with the other early state
// because recomputeActive() reads it and that runs during setup.
let qTokens=[];
// Display state. Defaults are the de-noised view: the raw graph is 16.8k edges
// over 2.4k nodes and reads as a hairball, so open on pathways + interaction
// edges grouped by system, and let the reader add the rest back deliberately.
let layoutMode='system', showKinds='pw', edgeMode='interaction', labelMode='auto';
const SYS_ANCHOR=G.system_anchors||{};
const cv=document.getElementById('cv'), ctx=cv.getContext('2d');
const side=document.getElementById('side');
let view={x:0,y:0,k:1}, drag=null;
// Declared up here because resize() runs during setup and calls kick(); leaving
// these in the simulation block below puts them in the temporal dead zone.
let alpha=G.prelaid?0:1, running=false, dirty=true, fitted=false;
// CSS pixel size of the canvas and the backing-store scale, kept explicitly
// rather than derived from cv.width/devicePixelRatio - the backing store is
// capped independently of the device ratio, so the two are not interchangeable.
let CSSW=1200, CSSH=800, SCALE=1;

// Seed on a golden-angle spiral sized to the node count, not a fixed 600px box.
// Random placement of thousands of nodes into a small box guarantees
// near-coincident pairs, and near-coincident pairs are what detonated the
// repulsion term on frame one.
const R0=Math.max(420,Math.sqrt(G.nodes.length)*34);
const GA=Math.PI*(3-Math.sqrt(5));
// Two layouts arrive precomputed from the build: x/y is the single force graph,
// gx/gy is the system-grouped one. Both are kept so switching is instant rather
// than a re-simulation. The spiral is the fallback for a payload lacking them.
const nodes=G.nodes.map((n,i)=>{
  const r=R0*Math.sqrt((i+.5)/G.nodes.length), a=i*GA;
  const sx=Math.cos(a)*r, sy=Math.sin(a)*r;
  const start=layoutMode==='system'?[n.gx,n.gy]:[n.x,n.y];
  return {...n,
    ox:n.x??sx, oy:n.y??sy,             // force layout
    gx:n.gx??sx, gy:n.gy??sy,           // grouped layout
    x:start[0]??sx, y:start[1]??sy,
    anchor:n.kind==='pathway'?(SYS_ANCHOR[n.system]||null):null,
    vx:0,vy:0,fx:0,fy:0,deg:0,mass:1,_act:true,_vis:true};
});
const byId=new Map(nodes.map(n=>[n.id,n]));
const edges=G.edges.map(e=>({...e,s:byId.get(e.source),t:byId.get(e.target)})).filter(e=>e.s&&e.t);
// One pass over edges, not a full edge scan per node: the old form was
// O(nodes x edges) and cost tens of millions of operations before first paint.
for(const e of edges){ e.s.deg++; e.t.deg++; }
// Degree as mass. A locus carrying 600+ edges receives 600 spring impulses per
// tick; without this it behaves like a ping-pong ball instead of the anchor it
// is. Dedup and target normalisation concentrated degree sharply, which is why
// the map destabilised exactly when the corpus got cleaner.
for(const n of nodes) n.mass=1+Math.sqrt(n.deg)*0.5;

// Hub slider. hubN=0 means off; otherwise hubSet holds the N most-connected
// pathways and everything not involved (non-hub nodes, their labels, edges
// that aren't hub-to-hub) is not drawn at all. Recomputed only when the slider
// moves - degree never changes at rest.
let hubN=0, hubSet=null;

// Find index: every string in a node's record - label, slug, gene name,
// interventions, predictions, risks, mechanism text - lowercased with
// non-alphanumerics folded to spaces, so the slug "activated-charcoal"
// answers to the query "activated charcoal". One-time cost of a few tens of
// ms across the whole corpus; the per-keystroke rescan of 2.5k short strings
// is then well under a millisecond.
function hayOf(n){
  const out=[];
  const walk=(v)=>{
    if(typeof v==='string') out.push(v);
    else if(Array.isArray(v)) for(const x of v) walk(x);
    else if(v&&typeof v==='object') for(const k in v) walk(v[k]);
  };
  for(const k in n) if(k[0]!=='_') walk(n[k]);
  return out.join(' ').toLowerCase().replace(/[^a-z0-9]+/g,' ');
}
for(const n of nodes) n._hay=hayOf(n);
// A node survives the find box when every query token occurs somewhere in its
// record. Substring, not whole-word: "a2a" has to find ADORA2A.
function qMatch(n){
  for(const t of qTokens) if(n._hay.indexOf(t)<0) return false;
  return true;
}

// Activity depends only on the phenotype filter, so compute it when that
// changes rather than re-deriving it per node and per edge on every frame.
function recomputeActive(){
  const all=phenotype==='all';
  for(const n of nodes) n._act = all || (n.kind==='pathway' ? (n.effects?.[phenotype]??0)>=2 : false);
  if(!all) for(const e of edges){
    if(e.s.kind!=='pathway' && e.t.kind==='pathway' && e.t._act) e.s._act=true;
    if(e.t.kind!=='pathway' && e.s.kind==='pathway' && e.s._act) e.t._act=true;
  }
  // Kind filter. Loci are the worst offenders in the raw graph: 37 nodes soak up
  // 4.5k edges because nearly every pathway localises to dorsal striatum, so
  // they read as a solid mat rather than as information.
  for(const n of nodes){
    n._vis = (n.kind==='pathway' ? true
            : n.kind==='target'  ? showKinds!=='pw'
            : showKinds==='all') && qMatch(n);
  }
  buildLabelOrder();
}
function active(n){ return n._act; }
// One predicate for "on screen right now". The hub slider used to hide non-hubs
// from drawing only: at() consulted _vis alone, so with the slider up, a
// mousedown on empty-looking space still grabbed a hidden non-hub node - the
// pointer dragged an invisible node (nothing appeared to move) instead of
// panning, and the canvas felt dead exactly where the slider had just cleared
// it. Hide once, hide everywhere: draw loop, label loop and the picker all ask
// this same function, so what you can click is exactly what is drawn.
function drawable(n){ return n._vis && (!hubN||hubSet.has(n)); }
function edgeShown(e){
  if(edgeMode==='none') return false;
  if(edgeMode==='interaction' && e.kind!=='interaction') return false;
  return e.s._vis && e.t._vis;
}

// Labels are ranked once per settings change, then drawn greedily until the
// screen-space budget runs out - so importance decides what survives, not
// iteration order.
let labelOrder=[];
function buildLabelOrder(){
  const weight=(n)=> n.kind==='pathway' ? (n[sizeBy]??0) : (n.deg||0)*0.6;
  labelOrder=nodes.filter(n=>n._vis).sort((a,b)=>weight(b)-weight(a));
}
function radius(n){
  if(sizeBy==='degree') return 4+Math.sqrt(n.deg||1)*2.2;
  if(n.kind==='pathway'){ const v=n[sizeBy]??0; return 5+Math.sqrt(Math.max(0,v))*1.5; }
  return 3.5+Math.min(7,Math.sqrt(n.deg||1)*1.7);
}
// Top-N pathways by edge count. Sliced, not ranked further - draw order doesn't
// matter here, only membership.
function buildHubSet(){
  if(!hubN){ hubSet=null; return; }
  const ranked=nodes.filter(n=>n.kind==='pathway').sort((a,b)=>(b.deg||0)-(a.deg||0)).slice(0,hubN);
  hubSet=new Set(ranked);
  const lo=ranked.length?ranked[ranked.length-1].deg||0:0;
  const hv=document.getElementById('hubv');
  if(hv) hv.textContent=ranked.length+' hubs ('+lo+'+ edges)';
}
const MAX_BACKING_PX=6e6;   // ~6MP ceiling; a 4K 2x pane would otherwise ask for 35MP
function resize(){
  const r=cv.getBoundingClientRect();
  // Before layout resolves, the box is degenerate. Writing that into the width
  // and height attributes gives the canvas a nonsense intrinsic aspect ratio,
  // which is what CSS then sizes the element from. Refuse to seed it.
  if(r.width<2||r.height<2) return;
  CSSW=r.width; CSSH=Math.max(320,r.height);
  let s=Math.min(2,devicePixelRatio||1);
  const over=(CSSW*s*CSSH*s)/MAX_BACKING_PX;
  if(over>1) s/=Math.sqrt(over);
  const w=Math.round(CSSW*s), h=Math.round(CSSH*s);
  if(w===cv.width&&h===cv.height) return;   // a no-op write still clears the canvas
  SCALE=s; cv.width=w; cv.height=h;
  // A precomputed layout never runs step()'s cooling branch, so this is where it
  // gets framed - on the first measurement that reflects real layout.
  if(!fitted&&alpha===0){ fitted=true; fitView(); }
  kick();
}
// Three chances to get a real measurement, all idempotent thanks to the
// unchanged-size guard: now (usually still pre-layout, so the degenerate-box
// check rejects it), on the observer's initial callback, and on the next frame.
// Relying on rAF alone leaves a page opened in a background tab unsized.
resize();
new ResizeObserver(resize).observe(cv);
requestAnimationFrame(resize);

// --- force simulation -------------------------------------------------------
// Three properties this layout must have, none of which the naive version had:
//
// 1. BOUNDED FORCES. Repulsion was 900/d2 with d2 floored at .01, so a
//    coincident pair produced ~90,000 in one tick and left the scene entirely.
//    The unbounded spring term then dragged its neighbours out after it, and a
//    single non-finite coordinate poisoned the rest, because
//    Math.hypot(NaN,NaN)||.01 silently evaluates to .01 rather than throwing.
//    Every force is now clamped and every position is checked for finiteness.
// 2. SUB-QUADRATIC COST. Repulsion is short range (CUT px), so it is evaluated
//    through a uniform spatial grid and only genuinely nearby pairs are tested.
//    The old all-pairs loop ran millions of tests per frame on the main thread.
// 3. COOLING. alpha decays to zero and the loop parks itself. Interaction
//    repaints without reheating (see the mousedown note). A layout that never
//    settles never stops costing CPU, and it also never stops drifting away
//    from whatever the reader was looking at.
// Tuned against the settled layout, not guessed: the old repulsion/centring pair
// packed 2.4k nodes into an rms radius of ~357px, i.e. tighter than the
// repulsion cutoff itself, so every grid cell held hundreds of nodes and the
// spatial index degenerated back toward all-pairs. Spreading the layout is both
// a legibility fix and a 4x speedup (37ms -> 9ms per physics frame).
const CUT=200, CUT2=CUT*CUT, REP=9000, MIN_D2=100, F_MAX=60, V_MAX=16, COOL=0.0025;
const CENTRE=0.0004;
// CUT doubles as the grid cell size, so it trades accuracy against bucket
// occupancy. Repulsion falls off as 1/d^2, and at the settled median spacing of
// ~30px the force beyond 200px is under 3% of the near-field force - but a
// cutoff of 380 put 222 nodes in the busiest cell and cost 23ms/frame against
// 3.8ms here. Measured, not guessed; re-measure if the corpus grows a lot.
const NB=[[0,0],[1,0],[-1,1],[0,1],[1,1]];   // each unordered cell pair once
const grid=new Map();
const gkey=(cx,cy)=>cx+','+cy;

function repulse(){
  grid.clear();
  for(const n of nodes){
    const k=gkey(Math.floor(n.x/CUT),Math.floor(n.y/CUT));
    const b=grid.get(k); if(b) b.push(n); else grid.set(k,[n]);
  }
  for(const [k,bucket] of grid){
    const c=k.split(','), cx=+c[0], cy=+c[1];
    for(const [ox,oy] of NB){
      const other=(ox===0&&oy===0)?bucket:grid.get(gkey(cx+ox,cy+oy));
      if(!other) continue;
      const same=other===bucket;
      for(let i=0;i<bucket.length;i++){
        const a=bucket[i];
        for(let j=same?i+1:0;j<other.length;j++){
          const b=other[j];
          const dx=b.x-a.x, dy=b.y-a.y;
          let d2=dx*dx+dy*dy;
          if(d2>CUT2) continue;
          if(d2<MIN_D2) d2=MIN_D2;          // hard floor: no singularity at d=0
          const d=Math.sqrt(d2), f=REP/d2;
          const fx=dx/d*f, fy=dy/d*f;
          a.fx-=fx; a.fy-=fy; b.fx+=fx; b.fy+=fy;
        }
      }
    }
  }
}

function springs(){
  for(const e of edges){
    const dx=e.t.x-e.s.x, dy=e.t.y-e.s.y;
    const d=Math.sqrt(dx*dx+dy*dy)||.01;
    const rest=e.kind==='interaction'?110:70;
    const f=Math.max(-F_MAX,Math.min(F_MAX,(d-rest)*0.012));
    const fx=dx/d*f, fy=dy/d*f;
    e.s.fx+=fx; e.s.fy+=fy; e.t.fx-=fx; e.t.fy-=fy;
  }
}

// Set during the build's second settling pass: pathways are pulled toward their
// system's anchor while targets and loci stay free and drift to wherever their
// edges put them, which lands them between the clusters they actually serve.
let groupMode=false;
const GROUP_PULL=${GROUP_PULL};

function integrate(){
  for(const n of nodes){
    if(groupMode){
      if(n.anchor){
        n.fx+=(n.anchor[0]-n.x)*GROUP_PULL*n.mass;
        n.fy+=(n.anchor[1]-n.y)*GROUP_PULL*n.mass;
      } else {
        // Only a token tether. Full centring here would drag every target and
        // locus into the middle of the ring and rebuild the blob we are trying
        // to get rid of; their edges are what should place them.
        n.fx-=n.x*CENTRE*0.12*n.mass; n.fy-=n.y*CENTRE*0.12*n.mass;
      }
    } else {
      n.fx-=n.x*CENTRE*n.mass; n.fy-=n.y*CENTRE*n.mass; // weak centring, mass-neutral
    }
    n.vx=(n.vx+n.fx/n.mass)*0.86;
    n.vy=(n.vy+n.fy/n.mass)*0.86;
    const sp=Math.hypot(n.vx,n.vy);
    if(sp>V_MAX){ const s=V_MAX/sp; n.vx*=s; n.vy*=s; }  // last line of defence
    if(n!==drag){ n.x+=n.vx*alpha; n.y+=n.vy*alpha; }
    if(!Number.isFinite(n.x)||!Number.isFinite(n.y)||Math.abs(n.x)>1e6||Math.abs(n.y)>1e6){
      const a=Math.random()*6.283, r=R0*Math.sqrt(Math.random());
      n.x=Math.cos(a)*r; n.y=Math.sin(a)*r; n.vx=n.vy=0;
    }
    n.fx=0; n.fy=0;
  }
}

// Repaint and, only when given an alpha, reheat. Every interaction calls this
// with no argument: a still layout must still repaint when the view or
// selection changes, but it must never resume the physics - reheating a frozen
// layout is what pulled the whole graph toward the middle on every node click.
// The one remaining reheat is the fallback for a payload that arrived without
// precomputed coordinates (kick(1) at the bottom of the script).
function kick(a){
  if(a) alpha=Math.max(alpha,a);
  dirty=true;
  if(!running){ running=true; requestAnimationFrame(step); }
}

// Frame the settled graph instead of leaving the reader at k=1 looking at the
// middle of something much larger than the viewport. Note: fitted is declared
// with the other early state, because resize() reads it and resize() runs during
// script evaluation, before this point in the file.
function fitView(pred){
  let x0=Infinity,y0=Infinity,x1=-Infinity,y1=-Infinity;
  for(const n of nodes){
    if(pred&&!pred(n)) continue;
    if(n.x<x0)x0=n.x; if(n.x>x1)x1=n.x;
    if(n.y<y0)y0=n.y; if(n.y>y1)y1=n.y;
  }
  if(!Number.isFinite(x0)||!Number.isFinite(x1)) return;
  const W=CSSW, H=CSSH;
  const k=Math.min(4,Math.max(.25,0.92*Math.min(W/Math.max(1,x1-x0),H/Math.max(1,y1-y0))));
  view.k=k; view.x=-((x0+x1)/2)*k; view.y=-((y0+y1)/2)*k;
  dirty=true;
}

function step(){
  const W=CSSW, H=CSSH;
  if(alpha>0){
    repulse(); springs(); integrate();
    alpha=Math.max(0,alpha-COOL); dirty=true;
    if(alpha===0&&!fitted){ fitted=true; fitView(); }
  }
  if(dirty){ drawFrame(W,H); dirty=false; }
  if(alpha>0) requestAnimationFrame(step); else running=false;
}
// getComputedStyle forces a style recalculation; doing it per frame is a
// needless cost in the hot path. Cache it and drop the cache when the theme
// actually changes.
const LABEL_CAP=140;              // roughly what fits a 1080p canvas without collapsing into a mat
let lastCounts={edges:0,nodes:0,labels:0};
let _ink=null;
function inkColor(){ if(_ink===null) _ink=getComputedStyle(document.body).color; return _ink; }
matchMedia('(prefers-color-scheme:dark)').addEventListener('change',()=>{_ink=null;kick();});

// Liang-Barsky segment-vs-box clip, writing the visible sub-segment into out.
// Submitted geometry is bounded by the viewport, so the rasteriser never builds
// a full-map chord to then throw most of it away - and the pixels it does draw
// are exactly what canvas-side clipping produced before (straight lines, butt
// caps). Roughly 10k interaction edges cross a zoomed-in view here, many of
// them 2000+ world px long; this is what keeps per-segment cost finite.
const CLIP=[0,0,0,0];
function clipSeg(x1,y1,x2,y2,bx0,by0,bx1,by1,out){
  let t0=0,t1=1;
  const dx=x2-x1, dy=y2-y1;
  const p=[-dx,dx,-dy,dy], q=[x1-bx0,bx1-x1,y1-by0,by1-y1];
  for(let i=0;i<4;i++){
    if(p[i]===0){ if(q[i]<0) return false; }
    else{
      const r=q[i]/p[i];
      if(p[i]<0){ if(r>t1) return false; if(r>t0) t0=r; }
      else      { if(r<t0) return false; if(r<t1) t1=r; }
    }
  }
  out[0]=x1+t0*dx; out[1]=y1+t0*dy; out[2]=x1+t1*dx; out[3]=y1+t1*dy;
  return true;
}

// c/sc parameterise the target context and its backing-store scale: the
// gesture path renders the same scene into a half-resolution buffer (see
// drawFrame) instead of duplicating this function.
function draw(W,H,c,sc){
  c.setTransform(sc,0,0,sc,0,0);
  c.clearRect(0,0,W,H);
  c.save();
  c.translate(W/2+view.x,H/2+view.y); c.scale(view.k,view.k);
  const ink=inkColor();

  // World-space viewport, with a margin so nodes just off-screen still anchor
  // their edges. Everything below is culled against this.
  const ik=1/view.k, pad=80*ik;
  const vx0=(-W/2-view.x)*ik-pad, vx1=(W/2-view.x)*ik+pad;
  const vy0=(-H/2-view.y)*ik-pad, vy1=(H/2-view.y)*ik+pad;
  const inView=(n)=>n.x>=vx0&&n.x<=vx1&&n.y>=vy0&&n.y<=vy1;

  // System headings sit under the graph in grouped mode: they are the thing
  // that makes a cluster identifiable without reading any node label.
  if(layoutMode==='system'&&labelMode!=='none'){
    c.globalAlpha=.5; c.fillStyle=ink; c.textAlign='center';
    c.font='600 '+Math.round(20*ik)+'px ui-sans-serif,system-ui,sans-serif';
    for(const [name,a] of Object.entries(SYS_ANCHOR)){
      if(a[0]<vx0||a[0]>vx1||a[1]<vy0||a[1]>vy1) continue;
      c.fillText(name.replace(/_/g,' '),a[0],a[1]-150);
    }
  }

  // Batch edges into a handful of paths keyed by style and quantised alpha.
  // Stroking them one at a time is the most expensive thing this canvas does,
  // and nearly all share a style. Alpha is quantised to 0.05, below the visible
  // threshold at these opacities. Segments are Liang-Barsky clipped to the
  // viewport before submission (see clipSeg).
  const batches=new Map();
  let drawnEdges=0;
  for(const e of edges){
    if(!edgeShown(e)) continue;
    if(hubN&&!(hubSet.has(e.s)&&hubSet.has(e.t))) continue;   // hub mode: only hub-to-hub edges
    if(!clipSeg(e.s.x,e.s.y,e.t.x,e.t.y,vx0,vy0,vx1,vy1,CLIP)) continue;
    const on=active(e.s)&&active(e.t), ix=e.kind==='interaction';
    let a=on?(ix?.30+(e.confidence??.4)*.45:.16):.04;
    const q=Math.round(a*20);
    const key=(ix?'i':'s')+q;
    let b=batches.get(key);
    if(!b){ b={alpha:q/20,ix,seg:[]}; batches.set(key,b); }
    b.seg.push(CLIP[0],CLIP[1],CLIP[2],CLIP[3]); drawnEdges++;
  }
  for(const b of batches.values()){
    c.globalAlpha=b.alpha;
    c.strokeStyle=b.ix?KIND_COLOR.pathway:ink;
    // Device-space width cap. lineWidth is in world units, so device width
    // used to be base*k: a hairline at the fitted zoom but a 5.6px rope at
    // k=4, which is what made deep zoom stroke ~17x the blended pixels of the
    // default view. Unchanged below k~1.15; past that the stroke stops
    // fattening at ~1.6 device px.
    c.lineWidth=Math.min(b.ix?1.4:.8, 1.6*ik);
    c.beginPath();
    for(let i=0;i<b.seg.length;i+=4){ c.moveTo(b.seg[i],b.seg[i+1]); c.lineTo(b.seg[i+2],b.seg[i+3]); }
    c.stroke();
  }

  let drawnNodes=0;
  for(const n of nodes){
    if(!drawable(n)||!inView(n)) continue;   // hub mode: non-hubs not drawn at all
    const on=active(n), r=radius(n);
    c.globalAlpha = on?1:.16;
    c.fillStyle = KIND_COLOR[n.kind];
    c.beginPath(); c.arc(n.x,n.y,r,0,7); c.fill();
    if(sel===n){ c.globalAlpha=1; c.strokeStyle=ink; c.lineWidth=2; c.stroke(); }
    drawnNodes++;
  }

  // Labels last, and rationed. Drawing one per node is what turned the middle of
  // the map into a grey mat: ~2.4k strings at 10px overlap into noise and cost
  // more than every node and edge combined. Walk them by importance and drop any
  // that would land on a cell already taken.
  if(labelMode!=='none'&&!(labelMode==='hubs'&&layoutMode==='system')){
    const cap=labelMode==='all'?1e9:LABEL_CAP;
    const cw=104*ik, ch=15*ik;                 // screen-space footprint, in world units
    const taken=new Set();
    let placed=0;
    c.font='10px ui-sans-serif,system-ui,sans-serif'; c.textAlign='center';
    for(const n of labelOrder){
      if(placed>=cap) break;
      if(!inView(n)) continue;
      const on=active(n);
      if(!on&&phenotype!=='all') continue;      // don't spend labels on dimmed nodes
      if(!drawable(n)) continue;                // hub mode: label only the hubs
      if(labelMode!=='all'){
        const key=Math.round(n.x/cw)+','+Math.round(n.y/ch);
        if(taken.has(key)) continue;
        taken.add(key);
      }
      const r=radius(n);
      c.globalAlpha=on?.85:.2; c.fillStyle=ink;
      const t=n.label.length>26?n.label.slice(0,25)+'…':n.label;
      c.fillText(t,n.x,n.y-r-3);
      placed++;
    }
    lastCounts={edges:drawnEdges,nodes:drawnNodes,labels:placed};
  } else {
    lastCounts={edges:drawnEdges,nodes:drawnNodes,labels:0};
  }
  c.restore(); c.globalAlpha=1;
}

// Gesture rendering. While a zoom or pan is actively producing events (and for
// GEST_MS after the last one), the scene is rendered into a half-resolution
// buffer and blitted up: 1/4 the blended pixels at any zoom or device ratio,
// which is what keeps a fast wheel gesture from queueing 100ms+ frames on the
// full backing store. One full-quality repaint fires once the gesture settles,
// so at rest the pixels are exactly what they always were.
let lowcv=null, lowctx=null, lastGesture=0, idleTO=0;
const GEST_MS=150;
function drawFrame(W,H){
  if(alpha>0 || performance.now()-lastGesture>=GEST_MS){ draw(W,H,ctx,SCALE); return; }
  if(!lowcv){ lowcv=document.createElement('canvas'); lowctx=lowcv.getContext('2d'); }
  const lw=Math.max(1,Math.round(cv.width/2)), lh=Math.max(1,Math.round(cv.height/2));
  if(lowcv.width!==lw||lowcv.height!==lh){ lowcv.width=lw; lowcv.height=lh; }
  draw(W,H,lowctx,SCALE/2);
  ctx.setTransform(1,0,0,1,0,0);
  ctx.clearRect(0,0,cv.width,cv.height);
  ctx.drawImage(lowcv,0,0,cv.width,cv.height);
  clearTimeout(idleTO);
  idleTO=setTimeout(()=>{ kick(); },GEST_MS+20);
}
function at(mx,my){
  const W=CSSW,H=CSSH;
  const x=(mx-W/2-view.x)/view.k, y=(my-H/2-view.y)/view.k;
  let best=null,bd=1e9;
  for(const n of nodes){ if(!drawable(n)) continue; const d=Math.hypot(n.x-x,n.y-y); if(d<radius(n)+6&&d<bd){bd=d;best=n;} }
  return best;
}
// Selecting a node must not move anything. It used to reheat the simulation
// here (kick(.25)), and reheat is gravity: the shipped layout is frozen early
// on purpose - the force model's actual equilibrium is the packed hairball the
// tuning notes warn about - so every reheat resumed the slow inward collapse,
// compounding with each node the reader clicked. Repaint once for the
// highlight ring and side panel and leave alpha wherever it was.
cv.addEventListener('mousedown',ev=>{
  const r=cv.getBoundingClientRect(); const n=at(ev.clientX-r.left,ev.clientY-r.top);
  if(n){ drag=n; sel=n; show(n); kick(); } else { drag='pan'; drag_={x:ev.clientX,y:ev.clientY,vx:view.x,vy:view.y}; kick(); }
});
let drag_=null;
addEventListener('mousemove',ev=>{
  if(!drag) return;
  lastGesture=performance.now();          // pan/drag frames may go half-res (drawFrame)
  const r=cv.getBoundingClientRect();
  if(drag==='pan'){ view.x=drag_.vx+(ev.clientX-drag_.x); view.y=drag_.vy+(ev.clientY-drag_.y); kick(); return; }
  const W=CSSW,H=CSSH;
  // Drag moves only the grabbed node; the rest of the graph stays exactly where
  // it is. No reheat - reheating restarts the global collapse (see the mousedown
  // note) - so dragging is deterministic: the node pins to the pointer and its
  // edges follow because they are drawn from node positions.
  drag.x=(ev.clientX-r.left-W/2-view.x)/view.k; drag.y=(ev.clientY-r.top-H/2-view.y)/view.k;
  drag.vx=drag.vy=0; kick();
});
addEventListener('mouseup',()=>{drag=null;});
// Zoom anchored on the cursor, not on the canvas centre. Scale-only zoom (the
// old behaviour) kept the world point at the centre of the viewport fixed, so
// whatever the reader was pointing at glided away from the mouse. Anchor
// instead on the world point under the cursor: p=(m-W/2-view.x)/k must map
// back to m after rescaling, which gives view.x'=(m-W/2)-(m-W/2-view.x)*k1/k0.
cv.addEventListener('wheel',ev=>{
  ev.preventDefault();
  lastGesture=performance.now();          // zoom frames may go half-res (drawFrame)
  const r=cv.getBoundingClientRect();
  const mx=ev.clientX-r.left, my=ev.clientY-r.top;
  const k1=Math.min(4,Math.max(.25,view.k*(ev.deltaY<0?1.1:1/1.1))), f=k1/view.k;
  view.x=mx-CSSW/2-(mx-CSSW/2-view.x)*f;
  view.y=my-CSSH/2-(my-CSSH/2-view.y)*f;
  view.k=k1;
  kick();
},{passive:false});
// Reset restores the shipped layout coordinates too, so nodes dragged out of
// place go home: applyLayout is the same coordinate swap + refit the layout
// select uses, for whichever layout mode is currently active.
document.getElementById('reset').onclick=()=>{applyLayout();};
document.getElementById('size').onchange=e=>{sizeBy=e.target.value;buildLabelOrder();kick();};

// Hub slider. Range tracks the corpus (0..pathway count) so it never saturates;
// hubSet is rebuilt only on input, since degree is static once settled.
const hubEl=document.getElementById('hub');
hubEl.max=nodes.filter(n=>n.kind==='pathway').length;
hubEl.oninput=()=>{ hubN=+hubEl.value; buildHubSet(); kick(); };

// Find. At least three characters - shorter prefixes ("do") would light up
// half the corpus and read as if the filter broke. Tokens are ANDed, so
// "dopamine a2a" narrows rather than widens. The view refit fires only when
// the filter turns on or off; re-framing on every keystroke is nauseating.
const qEl=document.getElementById('q'), qStat=document.getElementById('qstat');
let qWasActive=false;
qEl.oninput=()=>{
  const raw=qEl.value.toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();
  qTokens=raw.length>=3?raw.split(' ').filter((t)=>t):[];
  recomputeActive();
  let m=0; for(const n of nodes) if(n._vis) m++;
  qStat.textContent=qTokens.length?(m?m+' match'+(m===1?'':'es'):'no matches'):'';
  const active=qTokens.length>0;
  if(active!==qWasActive){ qWasActive=active; fitView(active?(n)=>n._vis:undefined); }
  kick();
};
// Ctrl+F / Cmd+F opens THIS find box, not the browser's find-in-page: the
// browser bar is useless here - the map is a canvas and none of its text is
// findable - while the panel is the only HTML worth searching. Selecting the
// stale query means the next keystrokes replace it. Escape clears and
// restores the full map.
addEventListener('keydown',(ev)=>{
  if((ev.ctrlKey||ev.metaKey)&&!ev.altKey&&(ev.key==='f'||ev.key==='F')){
    ev.preventDefault(); qEl.focus(); qEl.select();
  } else if(ev.key==='Escape'&&document.activeElement===qEl&&qEl.value){
    qEl.value=''; qEl.oninput();
  }
});

// Both layouts are precomputed, so switching is a coordinate swap and a refit -
// no resimulation, no settling animation.
function applyLayout(){
  for(const n of nodes){
    const p = layoutMode==='system' ? [n.gx,n.gy] : [n.ox,n.oy];
    n.x=p[0]; n.y=p[1]; n.vx=n.vy=n.fx=n.fy=0;
  }
  fitView(qTokens.length?(n=>n._vis):undefined); kick();
}
document.getElementById('layout').onchange=e=>{layoutMode=e.target.value;applyLayout();};
document.getElementById('show').onchange=e=>{showKinds=e.target.value;recomputeActive();kick();};
document.getElementById('edges').onchange=e=>{edgeMode=e.target.value;kick();};
document.getElementById('labels').onchange=e=>{labelMode=e.target.value;kick();};
for(const b of document.querySelectorAll('[data-ph]')) b.onclick=()=>{
  phenotype=b.dataset.ph;
  document.querySelectorAll('[data-ph]').forEach(x=>x.classList.toggle('on',x===b));
  recomputeActive(); kick();
};
const esc=s=>String(s??'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
// Highlight the query tokens in panel text. Works on the RAW string and escapes
// the pieces afterwards: highlighting after esc() could corrupt entities,
// because an alnum token like "camp" occurs inside every &amp;. This is safe
// because a token hit in the folded haystack is always a contiguous alnum run
// in the raw text, so the split below finds exactly what the filter matched.
// Tokens are [a-z0-9]+ by construction, so the alternation needs no escaping.
function hl(s){
  s=String(s??'');
  if(!qTokens.length) return esc(s);
  const re=new RegExp('('+qTokens.join('|')+')','ig');
  return s.split(re).map((p,i)=>i%2?'<mark>'+esc(p)+'</mark>':esc(p)).join('');
}
function show(n){
  if(n.kind!=='pathway'){
    const linked=edges.filter(e=>e.s===n||e.t===n).map(e=>(e.s===n?e.t:e.s)).filter(x=>x.kind==='pathway');
    side.innerHTML='<div class="k">'+esc(n.kind)+'</div><h2 style="margin:.2em 0;font-size:16px">'+hl(n.label)+'</h2>'+
      (n.name?'<div class="sub">'+hl(n.name)+'</div>':'')+
      '<div class="k">pathways converging here ('+linked.length+')</div><ul>'+
      linked.map(p=>'<li>'+hl(p.label)+' <span class="sig">'+esc(p.signature)+'</span></li>').join('')+'</ul>';
    return;
  }
  const eff=n.effects||{};
  const sig=Object.entries(eff).map(([k,v])=>'<span class="'+(v>0?'pos':v<0?'neg':'')+'">'+k+' '+(v>0?'+':'')+v+'</span>').join(' &middot; ');
  side.innerHTML=
   '<div class="k">pathway</div><h2 style="margin:.2em 0;font-size:16px">'+hl(n.label)+'</h2>'+
   '<div class="sub">'+hl(n.one_line)+'</div>'+
   '<div class="k">phenotype ratings</div><div class="sig">'+sig+'</div>'+
   '<div class="k">scores</div>'+
   '<span class="chip">composite '+n.composite+'</span><span class="chip">discovery '+n.discovery+'</span>'+
   '<span class="chip">translational '+n.translational+'</span><span class="chip">'+esc(n.evidence||'no evidence')+'</span>'+
   '<span class="chip">'+esc(n.mode)+'</span><span class="chip">acts on '+esc(n.component)+'</span>'+
   (n.chain?.length?'<div class="k">causal chain</div><ul>'+n.chain.map(c=>'<li>'+hl(c)+'</li>').join('')+'</ul>':'')+
   (n.circuit?'<div class="k">circuit</div><div>'+hl(n.circuit)+'</div>':'')+
   (n.symptom?'<div class="k">symptom link</div><div>'+hl(n.symptom)+'</div>':'')+
   (n.interventions?.length?'<div class="k">interventions</div>'+n.interventions.map(i=>'<span class="chip">'+hl(i)+'</span>').join(''):'')+
   (n.predictions?.length?'<div class="k">testable predictions</div><ul>'+n.predictions.map(p=>'<li>'+hl(p)+'</li>').join('')+'</ul>':'')+
   (n.risks?.length?'<div class="k">risks</div><ul>'+n.risks.map(r=>'<li>'+hl(r)+'</li>').join('')+'</ul>':'')+
   (n.counter?'<div class="k">strongest counter-argument</div><div>'+hl(n.counter)+'</div>':'')+
   '<div class="note">Hypothesis-generation for research. Not treatment guidance. Model recall: citations are verified against PubMed, the reasoning is not — every rating and score on this panel derives from model-recalled judgements.</div>';
}
recomputeActive();
// A prelaid page has nothing to settle: kick() with no argument paints once and
// parks. Without coordinates it reheats fully and settles in the browser.
kick(G.prelaid?0:1);
</script>`;
}
