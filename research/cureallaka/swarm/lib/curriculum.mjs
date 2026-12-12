// curriculum.mjs -- swarm curriculum: Pass-C `experiment_needed` -> Pass-A seeds.
//
// Run from the repo root:
//   node swarm/lib/curriculum.mjs [--severity LIST] [--limit N] [--md N] [--out PATH] [--check]
//   node swarm/lib/curriculum.mjs --in swarm/runs/A/C/records --shape r3a [--out PATH] [--check]
//
// v2 (r4, 2026-10-16, repo constraint 6): adds --in PATH (an input directory; default unchanged,
// swarm/runs/C) and --shape r3a (the C-on-A adapter: a round record {id, response:{verdict,
// challenges[]}} is mapped to the verdict shape {slug: id, verdict, challenges} before the usual
// validation; duplicate ids fail exactly as duplicate slugs always have). Default invocations
// are byte-identical to v1: the artifact's `tool` field stays `swarm/lib/curriculum.mjs v1` and
// the input path stays `swarm/runs/C` unless --in is given; an r3a artifact records
// `swarm/lib/curriculum.mjs v2 (shape r3a)` and its --in path. The provenance commit is computed
// from the --in path when given.
//
// Reads every *.json verdict file in the source directory (read-only), copies each challenge's
// `experiment_needed` text byte-exact into one seed, dedupes on a normalised key, and writes
// swarm/curriculum/seeds-v1.json; with --md N it also writes seeds-v1.md, a launch sheet of the
// first N seeds. Brief: swarm/HANDOFF-2026-10-14.md section 6 (rules P1-P7); r4 extension brief:
// swarm/HANDOFF-2026-10-16.md T1.
//
// Deterministic (P1): no wall-clock time in any artifact. Provenance is the commit that last
// changed the source directory (not HEAD, which moves on every unrelated commit), with "-dirty"
// when the input has uncommitted changes. Seeds sort by slug in code-unit order, then challenge
// index. Ranks nothing (P3), schedules nothing, calls nothing: node: builtins only, and every
// write lands under swarm/curriculum/ (P7). --check rebuilds in memory and compares the bytes git
// stores (CRLF normalised to LF, as tools/export_manifest.py does under core.autocrlf=true).
//
// Exit codes: 0 built / identical; 1 --check found a difference or a missing file;
// 2 refused (bad flag, --out outside swarm/curriculum/, malformed input file); 3 internal error.

import { readdirSync, readFileSync, writeFileSync, mkdirSync, existsSync, realpathSync } from "node:fs";
import { join, resolve, relative, dirname, isAbsolute, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

export const TOOL = "swarm/lib/curriculum.mjs v1";
export const SOURCE_REL = "swarm/runs/C";
export const OUT_DIR_REL = "swarm/curriculum";
export const DEFAULT_OUT_REL = "swarm/curriculum/seeds-v1.json";
// The Skeptic's severity vocabulary (swarm/passes/falsify.mjs, the Pass-C output contract).
export const SEVERITIES = ["critical", "major", "minor"];
export const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");

export class UsageError extends Error {}
export class InputError extends Error {}

// Code-unit order: plain < / > comparison, never localeCompare.
export const cmp = (a, b) => (a < b ? -1 : a > b ? 1 : 0);

// P5 dedupe key: lowercase, every whitespace run collapsed to one space, ends trimmed.
// Used only to detect collisions; the emitted text is always the original (P2).
export const dedupeKey = (s) => s.toLowerCase().replace(/\s+/g, " ").trim();

// ---- input --------------------------------------------------------------------------------

// Every *.json file in sourceDir, parsed. A file that does not parse is a hard failure naming it.
export function loadRecords(sourceDir) {
  let names;
  try { names = readdirSync(sourceDir); }
  catch (e) { throw new InputError(`cannot list ${sourceDir}: ${e.message}`); }
  return names.filter((n) => n.endsWith(".json")).sort(cmp).map((file) => {
    let rec;
    try { rec = JSON.parse(readFileSync(join(sourceDir, file), "utf8")); }
    catch (e) { throw new InputError(`${file}: not valid JSON (${e.message})`); }
    return { file, rec };
  });
}

function validateRecord(file, rec) {
  const bad = (why) => { throw new InputError(`${file}: ${why}`); };
  const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
  if (!isObj(rec)) bad("top level is not an object");
  if (typeof rec.slug !== "string" || rec.slug === "") bad("slug is not a non-empty string");
  if (typeof rec.verdict !== "string" || rec.verdict === "") bad("verdict is not a non-empty string");
  if (!Array.isArray(rec.challenges)) bad("challenges is not an array");
  rec.challenges.forEach((c, i) => {
    if (!isObj(c)) bad(`challenge ${i} is not an object`);
    if (!SEVERITIES.includes(c.severity)) bad(`challenge ${i}: severity ${JSON.stringify(c.severity)} is not one of ${SEVERITIES.join(", ")}`);
    if ("experiment_needed" in c && typeof c.experiment_needed !== "string") bad(`challenge ${i}: experiment_needed is not a string`);
  });
}

// The commit that last changed sourceRel, 7 characters, "-dirty" if the input has
// uncommitted changes; "untracked" when git knows no commit for it, "unknown" when git fails.
export function inputCommit(root, sourceRel = SOURCE_REL) {
  const git = (...args) => execFileSync("git", ["-C", root, ...args],
    { encoding: "utf8", stdio: ["ignore", "pipe", "ignore"] }).trim();
  let sha, dirty;
  try { sha = git("log", "-1", "--format=%H", "--", sourceRel); } catch { return "unknown"; }
  if (sha === "") return "untracked";
  try { dirty = git("status", "--porcelain", "--", sourceRel); } catch { return "unknown"; }
  return sha.slice(0, 7) + (dirty === "" ? "" : "-dirty");
}

// ---- the r3a adapter (C-on-A round records -> verdict shape) --------------------------------

// A round record from a Pass-C-on-A run: {id, response:{verdict, challenges[]}} (the shape
// swarm/tools/run-c-r3.mjs writes). Mapped to the verdict shape {slug: id, verdict, challenges}
// so validateRecord and build() run unchanged. Anything else is a malformed input naming the file.
export function recordToVerdictShape(file, rec) {
  const bad = (why) => { throw new InputError(`${file}: ${why}`); };
  const isObj = (v) => v !== null && typeof v === "object" && !Array.isArray(v);
  if (!isObj(rec)) bad("top level is not an object");
  if (typeof rec.id !== "string" || rec.id === "") bad("id is not a non-empty string");
  if (!isObj(rec.response)) bad("response is not an object");
  return { slug: rec.id, verdict: rec.response.verdict, challenges: rec.response.challenges };
}

export function loadRecordsR3a(sourceDir) {
  let names;
  try { names = readdirSync(sourceDir); }
  catch (e) { throw new InputError(`cannot list ${sourceDir}: ${e.message}`); }
  return names.filter((n) => n.endsWith(".json")).sort(cmp).map((file) => {
    let rec;
    try { rec = JSON.parse(readFileSync(join(sourceDir, file), "utf8")); }
    catch (e) { throw new InputError(`${file}: not valid JSON (${e.message})`); }
    return { file, rec: recordToVerdictShape(file, rec) };
  });
}

// ---- build --------------------------------------------------------------------------------

const bump = (o, k) => { o[k] = (o[k] ?? 0) + 1; };
// Count maps in a fixed order: larger count first, ties in code-unit key order. Observed keys only.
const ordered = (o) => Object.fromEntries(Object.entries(o).sort((a, b) => b[1] - a[1] || cmp(a[0], b[0])));

// P5: the first seed per key (in P1 order) is kept with its original text; every collapsed
// seed's slug goes into the kept seed's also_in (unique, code-unit order). A duplicate inside the
// same record puts that record's own slug there.
function dedupe(list) {
  const firstByKey = new Map();
  const seeds = [];
  let deduped = 0;
  for (const s of list) {
    const k = dedupeKey(s.experiment_needed);
    const first = firstByKey.get(k);
    if (first) {
      deduped++;
      if (!first.also_in.includes(s.slug)) first.also_in.push(s.slug);
      continue;
    }
    const seed = { ...s, also_in: [] };
    firstByKey.set(k, seed);
    seeds.push(seed);
  }
  for (const s of seeds) s.also_in.sort(cmp);
  return { seeds, deduped };
}

// records: [{ file, rec }] in any order. severity: null (all) or a list from SEVERITIES.
// limit: null or an integer >= 0. counts always describe the full input; flags say what was applied.
// The severity filter runs before dedupe, so a kept severity is never lost to a collision with
// a filtered-out one; --limit cuts after filter, dedupe and the P1 sort.
export function build(records, { commit, severity = null, limit = null, tool = TOOL, source = SOURCE_REL } = {}) {
  if (severity !== null) {
    if (!Array.isArray(severity) || severity.some((s) => !SEVERITIES.includes(s))) throw new UsageError(`severity must be a list from ${SEVERITIES.join(",")}`);
    severity = [...new Set(severity)].sort(cmp); // flags never depend on the caller's order
  }
  if (limit !== null && !(Number.isSafeInteger(limit) && limit >= 0)) throw new UsageError("limit must be null or an integer >= 0");
  for (const { file, rec } of records) validateRecord(file, rec);
  const sorted = [...records].sort((a, b) => cmp(a.rec.slug, b.rec.slug) || cmp(a.file, b.file));
  for (let i = 1; i < sorted.length; i++) {
    if (sorted[i].rec.slug === sorted[i - 1].rec.slug) {
      throw new InputError(`${sorted[i - 1].file}, ${sorted[i].file}: duplicate slug ${JSON.stringify(sorted[i].rec.slug)}`);
    }
  }

  const counts = {
    records: 0, challenges: 0, seeds: 0, deduped: 0,
    absent_experiment_needed: 0, empty_experiment_needed: 0,
    evidence_id_non_null: 0,
    by_verdict: {}, by_severity: {},
  };
  const candidates = [];
  for (const { rec } of sorted) {
    counts.records++;
    bump(counts.by_verdict, rec.verdict);
    rec.challenges.forEach((c, i) => {
      counts.challenges++;
      bump(counts.by_severity, c.severity);
      if (c.evidence_id !== undefined && c.evidence_id !== null) counts.evidence_id_non_null++;
      if (!("experiment_needed" in c)) { counts.absent_experiment_needed++; return; }
      if (c.experiment_needed.trim() === "") { counts.empty_experiment_needed++; return; }
      candidates.push({
        id: `${rec.slug}#c${i}`,
        slug: rec.slug,
        verdict: rec.verdict,
        severity: c.severity,
        polarity: c.polarity ?? null,
        evidence_id: c.evidence_id ?? null,
        experiment_needed: c.experiment_needed,
        also_in: [],
      });
    });
  }
  const full = dedupe(candidates);
  counts.seeds = full.seeds.length;
  counts.deduped = full.deduped;
  counts.by_verdict = ordered(counts.by_verdict);
  counts.by_severity = ordered(counts.by_severity);

  let seeds = severity === null ? full.seeds : dedupe(candidates.filter((s) => severity.includes(s.severity))).seeds;
  if (limit !== null) seeds = seeds.slice(0, limit);

  return {
    tool,
    input: { source, commit, files: records.length },
    counts,
    flags: { severity: severity === null ? "all" : severity.join(","), limit },
    seeds,
  };
}

export const serialize = (artifact) => JSON.stringify(artifact, null, 2) + "\n";

// ---- launch sheet (P6) ----------------------------------------------------------------------

// The Skeptic's own text is the open question; the task is to draft the competing mechanisms it
// would discriminate. The origin line is context, never a thesis to defend.
export function renderMarkdown(artifact, n) {
  const { input, counts, flags } = artifact;
  const shown = artifact.seeds.slice(0, n);
  const L = [];
  L.push("# Pass-A launch sheet: curriculum seeds v1", "");
  L.push(`Generated by \`${TOOL}\` from \`${input.source}\` at input commit \`${input.commit}\`: ` +
    `${counts.records} verdict files, ${counts.challenges} challenges, ${counts.seeds} seeds ` +
    `(flags: severity ${flags.severity}, limit ${flags.limit === null ? "none" : flags.limit}).`);
  L.push(`This sheet shows ${shown.length} of the ${artifact.seeds.length} emitted seeds, in file order ` +
    "(slug, then challenge index). The order is not a ranking.");
  L.push(`Regenerate with \`node swarm/lib/curriculum.mjs --md ${n}\`; do not edit by hand.`, "");
  L.push("## How to use a seed", "");
  L.push("Each open question below is a Pass-C Skeptic's own `experiment_needed` text, quoted verbatim.");
  L.push("For one seed, a Pass-A session drafts the competing, mutually incompatible mechanisms that this");
  L.push("experiment would discriminate, per `agents/roles/scientist.md`: phenotype-first, across different");
  L.push("levels, and for each mechanism what it explains, what it fails to explain, and what observation");
  L.push("would kill it. The origin line is context only: it says where the question came from, and it is");
  L.push("not a thesis to defend or a model to support (`DISCOVERY_LAB.md` section 6).", "");
  L.push("Launching a session is a human decision. This file schedules nothing (`DISCOVERY_LAB.md` section 5).", "");
  for (const s of shown) {
    L.push(`## \`${s.id}\``, "");
    L.push(`Origin (context only): \`${s.slug}\`, verdict ${s.verdict}, severity ${s.severity}, ` +
      `polarity ${s.polarity ?? "none"}, evidence_id ${s.evidence_id === null ? "none" : "`" + s.evidence_id + "`"}` +
      (s.also_in.length ? `; also raised in ${s.also_in.map((x) => "`" + x + "`").join(", ")}.` : "."), "");
    L.push("Open question:", "");
    for (const line of s.experiment_needed.split("\n")) L.push(line === "" ? ">" : "> " + line);
    L.push("");
    L.push("Task: draft the competing mechanisms this experiment would discriminate, per `agents/roles/scientist.md`.", "");
  }
  return L.join("\n");
}

// ---- CLI ----------------------------------------------------------------------------------

export function parseArgs(argv) {
  const a = { severity: null, limit: null, md: 0, out: null, check: false, in: null, shape: null };
  const seen = new Set();
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    if (seen.has(flag)) throw new UsageError(`${flag} given twice`);
    seen.add(flag);
    if (flag === "--check") { a.check = true; continue; }
    if (!["--severity", "--limit", "--md", "--out", "--in", "--shape"].includes(flag)) throw new UsageError(`unknown argument ${JSON.stringify(flag)}`);
    const v = argv[++i];
    if (v === undefined) throw new UsageError(`${flag} needs a value`);
    if (flag === "--severity") {
      const list = v.split(",");
      const badOnes = list.filter((s) => !SEVERITIES.includes(s));
      if (badOnes.length) throw new UsageError(`--severity: ${badOnes.map((s) => JSON.stringify(s)).join(", ")} not in ${SEVERITIES.join(",")}`);
      a.severity = [...new Set(list)].sort(cmp);
    } else if (flag === "--limit" || flag === "--md") {
      if (!/^\d+$/.test(v) || !Number.isSafeInteger(Number(v))) throw new UsageError(`${flag} needs an integer >= 0, got ${JSON.stringify(v)}`);
      a[flag.slice(2)] = Number(v);
    } else if (flag === "--in") {
      if (v.trim() === "") throw new UsageError("--in needs a non-empty path");
      a.in = v;
    } else if (flag === "--out") {
      a.out = v;
    } else {
      if (v !== "r3a") throw new UsageError(`--shape must be r3a, got ${JSON.stringify(v)}`);
      a.shape = v;
    }
  }
  if (a.shape !== null && a.in === null) throw new UsageError("--shape r3a needs --in");
  return a;
}

// P7: the output must sit strictly inside <root>/swarm/curriculum/ and end in .json. Checked
// lexically, then against the real path of any existing parent directory (junction escape).
function confineOut(root, cwd, out) {
  const dir = resolve(root, OUT_DIR_REL);
  const p = out === null ? resolve(root, DEFAULT_OUT_REL) : resolve(cwd, out);
  const inside = (base, target) => {
    const rel = relative(base, target);
    return rel !== "" && !isAbsolute(rel) && rel.split(/[\\/]/)[0] !== "..";
  };
  if (!inside(dir, p) || !p.endsWith(".json")) return null;
  if (existsSync(dir) && existsSync(dirname(p))) {
    const realDir = realpathSync(dir), realParent = realpathSync(dirname(p));
    if (realParent !== realDir && !inside(realDir, realParent)) return null;
  }
  return p;
}

const lf = (buf) => Buffer.from(buf.toString("latin1").replace(/\r\n/g, "\n"), "latin1");

// Returns the exit code; never calls process.exit, so the self-test can drive it in-process.
export function main(argv, opts = {}) {
  const root = opts.root ?? REPO_ROOT;
  const cwd = opts.cwd ?? process.cwd();
  const say = opts.stdout ?? ((s) => console.log(s));
  const warn = opts.stderr ?? ((s) => console.error(s));
  const show = (p) => relative(root, p).split(sep).join("/");

  let args;
  try { args = parseArgs(argv); }
  catch (e) { if (e instanceof UsageError) { warn("curriculum: " + e.message); return 2; } throw e; }

  const outPath = confineOut(root, cwd, args.out);
  if (outPath === null) {
    warn(`curriculum: refused --out ${JSON.stringify(args.out)}: it must be a .json path under ${OUT_DIR_REL}/`);
    return 2;
  }
  const mdPath = outPath.slice(0, -".json".length) + ".md";

  let artifact;
  try {
    const sourceDir = args.in === null ? resolve(root, SOURCE_REL) : resolve(root, args.in);
    const relIn = relative(root, sourceDir).split(sep).join("/");
    if (args.in !== null && (relIn === "" || relIn.split(/[\\/]/)[0] === ".." || !relIn.startsWith("swarm/runs/"))) {
      warn(`curriculum: refused --in ${JSON.stringify(args.in)}: it must be a directory under swarm/runs/`);
      return 2;
    }
    const records = args.shape === "r3a" ? loadRecordsR3a(sourceDir) : loadRecords(sourceDir);
    artifact = build(records, {
      commit: inputCommit(root, relIn || SOURCE_REL), severity: args.severity, limit: args.limit,
      tool: args.shape === "r3a" ? "swarm/lib/curriculum.mjs v2 (shape r3a)" : TOOL,
      source: relIn || SOURCE_REL,
    });
  } catch (e) {
    if (e instanceof InputError) { warn("curriculum: malformed input: " + e.message); return 2; }
    throw e;
  }
  const outputs = [[outPath, serialize(artifact)]];
  if (args.md > 0) outputs.push([mdPath, renderMarkdown(artifact, args.md)]);

  const c = artifact.counts;
  const summary = `records ${c.records}, challenges ${c.challenges}, seeds ${c.seeds} ` +
    `(emitted ${artifact.seeds.length}), deduped ${c.deduped}, absent ${c.absent_experiment_needed}, ` +
    `empty ${c.empty_experiment_needed}, input commit ${artifact.input.commit}`;

  if (args.check) {
    let same = true;
    for (const [p, text] of outputs) {
      if (!existsSync(p)) { say(`MISSING    ${show(p)}`); same = false; continue; }
      const eq = Buffer.from(text, "utf8").equals(lf(readFileSync(p)));
      say(`${eq ? "identical" : "DIFFERENT"}  ${show(p)}`);
      if (!eq) same = false;
    }
    say(summary);
    return same ? 0 : 1;
  }

  mkdirSync(dirname(outPath), { recursive: true });
  for (const [p, text] of outputs) {
    writeFileSync(p, text, "utf8");
    say(`wrote ${show(p)}`);
  }
  say(summary);
  return 0;
}

if (import.meta.main) {
  try { process.exitCode = main(process.argv.slice(2)); }
  catch (e) { console.error(e && e.stack ? e.stack : String(e)); process.exitCode = 3; }
}
