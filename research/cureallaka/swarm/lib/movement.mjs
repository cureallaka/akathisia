// movement.mjs -- swarm curriculum r2: verdict-movement baseline and pending-trigger listing.
//
//   node swarm/lib/movement.mjs                 build swarm/curriculum/movement-r1.json
//   node swarm/lib/movement.mjs --check         rebuild in memory and compare (git-stored bytes)
//   node swarm/lib/movement.mjs --since STATE   list pending triggers against a recorded state; writes nothing
//   node swarm/lib/movement.mjs --out PATH      another .json path, which must sit under swarm/curriculum/
//
// For every seed that a Pass-A record answered (swarm/runs/A/records and pilot/records), the
// baseline maps the seed to its origin Pass-C challenge (slug, challenge index) and records what
// Pass C says about it today: verdict, severity, polarity, and the origin file's sha256. `events`
// starts empty and is append-ready for future verdict deltas. `c_snapshot` (slug -> sha256 of every
// swarm/runs/C file) is the recorded state that --since compares against: new, changed and removed
// verdict files are the "new evidence" triggers of DISCOVERY_LAB.md section 5, and changes that touch a
// seeded origin come back as event candidates in the events schema.
//
// Lists, never schedules: a human runs the passes a trigger names. Deterministic (no wall-clock time;
// code-unit order; 2-space JSON, trailing newline). Reads swarm/runs/A and swarm/runs/C; writes only
// under swarm/curriculum/. node: builtins only; no network. Brief: swarm/HANDOFF-2026-10-14b.md T3.
//
// Exit codes: 0 built / identical / listed; 1 --check different or missing; 2 refused or malformed input.

import { readdirSync, readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { join, resolve, relative, dirname, isAbsolute, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";

export const TOOL = "swarm/lib/movement.mjs v1";
export const RECORD_DIRS = ["swarm/runs/A/records", "swarm/runs/A/pilot/records"];
export const C_REL = "swarm/runs/C";
export const OUT_DIR_REL = "swarm/curriculum";
export const DEFAULT_OUT_REL = "swarm/curriculum/movement-r1.json";
export const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");

export class InputError extends Error {}
export const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);
const lf = (buf) => Buffer.from(buf.toString("latin1").replace(/\r\n/g, "\n"), "latin1");
const sha256 = (buf) => createHash("sha256").update(buf).digest("hex");
export const serialize = (obj) => JSON.stringify(obj, null, 2) + "\n";
const posix = (p) => p.split(sep).join("/");

function readJson(path, label) {
  try { return JSON.parse(readFileSync(path, "utf8")); }
  catch (e) { throw new InputError(`${label}: not valid JSON (${e.message})`); }
}

// The commit that last changed swarm/runs/C (7 chars, "-dirty" with uncommitted changes), as in
// swarm/lib/curriculum.mjs: HEAD would move on every unrelated commit.
export function inputCommit(root) {
  const git = (...a) => execFileSync("git", ["-C", root, ...a], { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
  let sha, dirty;
  try { sha = git("log", "-1", "--format=%H", "--", C_REL); } catch { return "unknown"; }
  if (sha === "") return "untracked";
  try { dirty = git("status", "--porcelain", "--", C_REL); } catch { return "unknown"; }
  return sha.slice(0, 7) + (dirty === "" ? "" : "-dirty");
}

// Every Pass-C verdict file now: slug -> { file, sha256, rec }.
export function loadC(root) {
  const dir = join(root, C_REL);
  if (!existsSync(dir)) throw new InputError(`${C_REL} does not exist`);
  const out = new Map();
  for (const name of readdirSync(dir).filter((n) => n.endsWith(".json")).sort(cmp)) {
    const buf = lf(readFileSync(join(dir, name)));
    let rec;
    try { rec = JSON.parse(buf.toString("utf8")); } catch (e) { throw new InputError(`${C_REL}/${name}: not valid JSON (${e.message})`); }
    const slug = typeof rec?.slug === "string" && rec.slug ? rec.slug : name.slice(0, -5);
    if (out.has(slug)) throw new InputError(`${C_REL}/${name}: duplicate slug ${JSON.stringify(slug)}`);
    out.set(slug, { file: `${C_REL}/${name}`, sha256: sha256(buf), rec });
  }
  return out;
}

// Pass-A records, deduped by seed id (the pilot and the round answer the same first seeds).
export function loadSeeds(root) {
  const bySeed = new Map();
  for (const d of RECORD_DIRS) {
    const dir = join(root, d);
    if (!existsSync(dir)) continue;
    for (const name of readdirSync(dir).filter((n) => n.endsWith(".json")).sort(cmp)) {
      const r = readJson(join(dir, name), `${d}/${name}`);
      const s = r?.seed;
      if (!s || typeof s.id !== "string" || typeof s.slug !== "string" || !s.id.startsWith(s.slug + "#c")) {
        throw new InputError(`${d}/${name}: no seed with id <slug>#c<index>`);
      }
      const idx = Number(s.id.slice(s.slug.length + 2));
      if (!Number.isInteger(idx) || idx < 0) throw new InputError(`${d}/${name}: bad challenge index in ${s.id}`);
      const cur = bySeed.get(s.id);
      if (cur) { cur.records.push(`${d}/${name}`); continue; }
      bySeed.set(s.id, { seed: s, index: idx, records: [`${d}/${name}`] });
    }
  }
  return bySeed;
}

export function build(root) {
  const c = loadC(root);
  const seeds = loadSeeds(root);
  const baseline = [...seeds.keys()].sort(cmp).map((id) => {
    const { seed, index, records } = seeds.get(id);
    const now = c.get(seed.slug);
    const ch = now && Array.isArray(now.rec.challenges) ? now.rec.challenges[index] : undefined;
    return {
      seed_id: id,
      slug: seed.slug,
      challenge_index: index,
      records: [...records].sort(cmp),
      at_seed: { verdict: seed.verdict ?? null, severity: seed.severity ?? null, polarity: seed.polarity ?? null },
      today: {
        c_file: now ? now.file : null,
        sha256: now ? now.sha256 : null,
        verdict: now ? now.rec.verdict ?? null : null,
        challenge_present: ch !== undefined,
        severity: ch ? ch.severity ?? null : null,
        polarity: ch ? ch.polarity ?? null : null,
        experiment_needed_matches_seed: ch ? ch.experiment_needed === seed.experiment_needed : false,
      },
    };
  });
  const c_snapshot = Object.fromEntries([...c.keys()].sort(cmp).map((k) => [k, c.get(k).sha256]));
  return {
    tool: TOOL,
    input: { records: RECORD_DIRS, c_source: C_REL, c_commit: inputCommit(root), c_files: c.size },
    counts: {
      record_files: baseline.reduce((n, b) => n + b.records.length, 0),
      seeds: baseline.length,
      origins_present: baseline.filter((b) => b.today.challenge_present).length,
      origins_missing: baseline.filter((b) => !b.today.challenge_present).length,
      verdict_differs_from_seed: baseline.filter((b) => b.today.verdict !== b.at_seed.verdict).length,
      text_differs_from_seed: baseline.filter((b) => b.today.challenge_present && !b.today.experiment_needed_matches_seed).length,
    },
    baseline,
    events: [],
    c_snapshot,
  };
}

// Pending section 5 triggers against a recorded state (any JSON with c_snapshot; a movement file
// also supplies its baseline). Event candidates use the events schema; nothing is appended.
export function since(root, state) {
  if (!state || typeof state.c_snapshot !== "object" || state.c_snapshot === null) throw new InputError("state file has no c_snapshot");
  const c = loadC(root);
  const before = state.c_snapshot;
  const added = [...c.keys()].filter((k) => !(k in before)).sort(cmp);
  const changed = [...c.keys()].filter((k) => k in before && before[k] !== c.get(k).sha256).sort(cmp);
  const removed = Object.keys(before).filter((k) => !c.has(k)).sort(cmp);
  const touched = new Set([...changed, ...removed]);
  const base = Array.isArray(state.baseline) ? state.baseline : [];
  const event_candidates = base.filter((b) => touched.has(b.slug)).map((b) => {
    const now = c.get(b.slug);
    const ch = now && Array.isArray(now.rec.challenges) ? now.rec.challenges[b.challenge_index] : undefined;
    return {
      seed_id: b.seed_id,
      slug: b.slug,
      kind: now ? "C_FILE_CHANGED" : "C_FILE_REMOVED",
      before: { sha256: b.today?.sha256 ?? null, verdict: b.today?.verdict ?? null, severity: b.today?.severity ?? null, polarity: b.today?.polarity ?? null },
      after: { sha256: now ? now.sha256 : null, verdict: now ? now.rec.verdict ?? null : null, severity: ch ? ch.severity ?? null : null, polarity: ch ? ch.polarity ?? null : null },
    };
  });
  const triggers = [];
  if (added.length || changed.length || removed.length) {
    triggers.push({
      trigger: "NEW_PASS_C_VERDICTS",
      section5_row: "new evidence: Pass-C verdict files differ from the recorded state",
      wakes: "a human reruns swarm/lib/curriculum.mjs (new seeds) and swarm/lib/movement.mjs (baseline), then appends any event candidates; nothing is scheduled",
      added: added.length, changed: changed.length, removed: removed.length,
    });
  }
  if (event_candidates.some((e) => e.before.verdict !== e.after.verdict)) {
    triggers.push({
      trigger: "SEEDED_ORIGIN_VERDICT_MOVED",
      section5_row: "a verdict on a seeded origin moved",
      wakes: "record the event; any re-run of a pass on that origin is a separate, preregistered decision",
      seeds: event_candidates.filter((e) => e.before.verdict !== e.after.verdict).map((e) => e.seed_id),
    });
  }
  return { tool: TOOL, mode: "since", c_commit: inputCommit(root), added, changed, removed, triggers, event_candidates };
}

function confineOut(root, cwd, out) {
  const dir = resolve(root, OUT_DIR_REL);
  const p = out === null ? resolve(root, DEFAULT_OUT_REL) : resolve(cwd, out);
  const r = relative(dir, p);
  if (r === "" || isAbsolute(r) || r.split(/[\\/]/)[0] === ".." || !p.endsWith(".json")) return null;
  return p;
}

export function main(argv, opts = {}) {
  const root = opts.root ?? REPO_ROOT;
  const cwd = opts.cwd ?? process.cwd();
  const say = opts.stdout ?? ((s) => console.log(s));
  const warn = opts.stderr ?? ((s) => console.error(s));
  const a = { check: false, since: null, out: null };
  for (let i = 0; i < argv.length; i++) {
    const f = argv[i];
    if (f === "--check") a.check = true;
    else if (f === "--since" || f === "--out") {
      const v = argv[++i];
      if (v === undefined) { warn(`movement: ${f} needs a value`); return 2; }
      a[f.slice(2)] = v;
    } else { warn(`movement: unknown argument ${JSON.stringify(f)}`); return 2; }
  }
  try {
    if (a.since !== null) {
      if (a.check || a.out !== null) { warn("movement: --since lists only; it takes no --check or --out"); return 2; }
      const state = readJson(resolve(cwd, a.since), a.since);
      say(serialize(since(root, state)).trimEnd());
      return 0;
    }
    const outPath = confineOut(root, cwd, a.out);
    if (outPath === null) { warn(`movement: refused --out ${JSON.stringify(a.out)}: it must be a .json path under ${OUT_DIR_REL}/`); return 2; }
    const text = serialize(build(root));
    const shown = posix(relative(root, outPath));
    if (a.check) {
      const eq = existsSync(outPath) && Buffer.from(text, "utf8").equals(lf(readFileSync(outPath)));
      say(`${existsSync(outPath) ? (eq ? "identical" : "DIFFERENT") : "MISSING  "}  ${shown}`);
      return eq ? 0 : 1;
    }
    mkdirSync(dirname(outPath), { recursive: true });
    writeFileSync(outPath, text, "utf8");
    say(`wrote ${shown}`);
    return 0;
  } catch (e) {
    if (e instanceof InputError) { warn("movement: malformed input: " + e.message); return 2; }
    throw e;
  }
}

if (import.meta.main) {
  try { process.exitCode = main(process.argv.slice(2)); }
  catch (e) { console.error(e?.stack ?? String(e)); process.exitCode = 3; }
}
