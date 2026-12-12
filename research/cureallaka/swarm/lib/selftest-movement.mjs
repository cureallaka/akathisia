// selftest-movement.mjs -- self-contained proof for swarm/lib/movement.mjs (brief
// swarm/HANDOFF-2026-10-14b.md T3: schema, determinism, dedupe, confinement, no-network, plus the
// --since trigger listing and --check).
//
// Run from anywhere: node swarm/lib/selftest-movement.mjs
//
// Fixture repo roots live under swarm/.cache/movement-selftest/ (gitignored), wiped every run.
// Nothing tracked is read or written except movement.mjs's own source (check 5).

import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync, readdirSync, statSync } from "node:fs";
import { join, resolve, dirname, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { build, since, main, serialize } from "./movement.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "..", "..");
const SCRATCH = join(ROOT, "swarm", ".cache", "movement-selftest");

let failures = 0;
const check = (name, cond, detail) => {
  console.log((cond ? "PASS" : "FAIL") + "  " + name + (cond ? "" : "  -- " + detail));
  if (!cond) failures++;
};
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// ---- fixtures -----------------------------------------------------------------------------

const cRec = (slug, verdict, texts, sev = "major") => ({
  slug, pass: "C", verdict, summary: "", raw: "", timestamp: "2026-01-01T00:00:00.000Z",
  challenges: texts.map((t) => ({ attack_surface: "s", claim_targeted: "t", polarity: "MIXED", argument: "a", evidence_id: null, severity: sev, experiment_needed: t })),
});
const aRec = (slug, idx, verdict, text, round = "r1") => ({
  id: `${slug}#c${idx}`, pass: "A", round,
  seed: { id: `${slug}#c${idx}`, slug, verdict, severity: "major", polarity: "MIXED", evidence_id: null, experiment_needed: text, also_in: [], stratum: "x" },
  status: "OK", response: { outcome: "COMPETING_MECHANISMS", mechanisms: [] },
});
const C_BASE = [cRec("alpha", "WEAKENED", ["A0.", "A1."]), cRec("beta", "INSUFFICIENT", ["B0."]), cRec("gamma", "FALSIFIED", ["G0.", "G1.", "G2."])];
const A_BASE = [aRec("alpha", 1, "WEAKENED", "A1."), aRec("gamma", 2, "FALSIFIED", "G2."), aRec("beta", 0, "INSUFFICIENT", "B0.")];

function fixture(name, { c = C_BASE, a = A_BASE, pilot = [], order = "forward" } = {}) {
  const root = join(SCRATCH, name);
  const cDir = join(root, "swarm", "runs", "C");
  const aDir = join(root, "swarm", "runs", "A", "records");
  const pDir = join(root, "swarm", "runs", "A", "pilot", "records");
  for (const d of [cDir, aDir, pDir]) mkdirSync(d, { recursive: true });
  const cs = order === "reverse" ? [...c].reverse() : c;
  const as = order === "reverse" ? [...a].reverse() : a;
  for (const r of cs) writeFileSync(join(cDir, r.slug + ".json"), JSON.stringify(r, null, 2) + "\n");
  for (const r of as) writeFileSync(join(aDir, r.id.replace("#c", "--c") + ".json"), JSON.stringify(r, null, 2) + "\n");
  for (const r of pilot) writeFileSync(join(pDir, r.id.replace("#c", "--c") + ".json"), JSON.stringify(r, null, 2) + "\n");
  return root;
}
const run = (root, argv) => {
  const out = [], err = [];
  const code = main(argv, { root, cwd: root, stdout: (s) => out.push(s), stderr: (s) => err.push(s) });
  return { code, out: out.join("\n"), err: err.join("\n") };
};
const listAll = (dir) => {
  const acc = [];
  const walk = (d) => { for (const n of readdirSync(d)) { const p = join(d, n); statSync(p).isDirectory() ? walk(p) : acc.push(relative(dir, p).split(sep).join("/")); } };
  walk(dir);
  return acc.sort();
};

rmSync(SCRATCH, { recursive: true, force: true });
mkdirSync(SCRATCH, { recursive: true });

// 1. schema ----------------------------------------------------------------------------------
{
  const m = build(fixture("f1"));
  check("1 schema: top-level keys", same(Object.keys(m), ["tool", "input", "counts", "baseline", "events", "c_snapshot"]), JSON.stringify(Object.keys(m)));
  check("1 schema: input keys", same(Object.keys(m.input), ["records", "c_source", "c_commit", "c_files"]), JSON.stringify(Object.keys(m.input)));
  check("1 schema: counts keys", same(Object.keys(m.counts), ["record_files", "seeds", "origins_present", "origins_missing", "verdict_differs_from_seed", "text_differs_from_seed"]), JSON.stringify(Object.keys(m.counts)));
  check("1 schema: baseline entry keys", m.baseline.every((b) => same(Object.keys(b), ["seed_id", "slug", "challenge_index", "records", "at_seed", "today"])), JSON.stringify(Object.keys(m.baseline[0])));
  check("1 schema: today keys", same(Object.keys(m.baseline[0].today), ["c_file", "sha256", "verdict", "challenge_present", "severity", "polarity", "experiment_needed_matches_seed"]), JSON.stringify(Object.keys(m.baseline[0].today)));
  check("1 schema: events starts empty, append-ready", Array.isArray(m.events) && m.events.length === 0, JSON.stringify(m.events));
  check("1 schema: c_snapshot covers every C file", same(Object.keys(m.c_snapshot), ["alpha", "beta", "gamma"]) && Object.values(m.c_snapshot).every((h) => /^[0-9a-f]{64}$/.test(h)), JSON.stringify(m.c_snapshot));
  check("1 schema: baseline in code-unit seed order", same(m.baseline.map((b) => b.seed_id), ["alpha#c1", "beta#c0", "gamma#c2"]), JSON.stringify(m.baseline.map((b) => b.seed_id)));
  check("1 schema: no score/rank/weight key anywhere", !/"(score|rank|weight|priority|confidence)[^"]*"\s*:/i.test(serialize(m)), "ranking key present");
  check("1 baseline: today mirrors the origin challenge", m.baseline.every((b) => b.today.challenge_present && b.today.experiment_needed_matches_seed && b.today.verdict === b.at_seed.verdict), JSON.stringify(m.baseline));
}

// 2. determinism -----------------------------------------------------------------------------
{
  const a = serialize(build(fixture("f2a")));
  const b = serialize(build(fixture("f2b", { order: "reverse" })));
  check("2 determinism: file creation order does not change the bytes", a === b, "differs");
  const r = fixture("f2c");
  run(r, []);
  const first = readFileSync(join(r, "swarm", "curriculum", "movement-r1.json"));
  run(r, []);
  check("2 determinism: two CLI builds byte-identical, no wall-clock field", first.equals(readFileSync(join(r, "swarm", "curriculum", "movement-r1.json"))) && !/"20\d\d-\d\d-\d\dT/.test(first.toString("utf8")), "differs or carries a timestamp");
}

// 3. dedupe ----------------------------------------------------------------------------------
{
  const m = build(fixture("f3", { pilot: [aRec("alpha", 1, "WEAKENED", "A1.", "r1-pilot")] }));
  const e = m.baseline.filter((b) => b.seed_id === "alpha#c1");
  check("3 dedupe: a seed in the round and the pilot is one baseline entry", e.length === 1, String(e.length));
  check("3 dedupe: it lists both record files, sorted", same(e[0]?.records, ["swarm/runs/A/pilot/records/alpha--c1.json", "swarm/runs/A/records/alpha--c1.json"]), JSON.stringify(e[0]?.records));
  check("3 dedupe: counts.seeds 3, record_files 4", m.counts.seeds === 3 && m.counts.record_files === 4, JSON.stringify(m.counts));
}

// 4. confinement -----------------------------------------------------------------------------
{
  const r = fixture("f4");
  mkdirSync(join(r, "swarm", "curriculum"), { recursive: true });
  const before = listAll(r);
  for (const o of [join(r, "swarm", "runs", "C", "x.json"), join(r, "swarm", "curriculum", "..", "x.json"), join(r, "swarm", "curriculum-x", "m.json"), join(r, "swarm", "curriculum", "m.txt"), "../m.json"]) {
    const x = run(r, ["--out", o]);
    check(`4 confine: --out ${relative(r, resolve(r, o)).split(sep).join("/")} refused`, x.code === 2 && /refused/.test(x.err), `code ${x.code}`);
  }
  check("4 confine: nothing written by any refusal", same(listAll(r), before), JSON.stringify(listAll(r)));
  const ok = run(r, ["--out", join(r, "swarm", "curriculum", "sub", "m.json")]);
  check("4 confine: a .json path under swarm/curriculum/ is allowed", ok.code === 0 && existsSync(join(r, "swarm", "curriculum", "sub", "m.json")), ok.err);
}

// 5. no network ------------------------------------------------------------------------------
{
  const src = readFileSync(join(HERE, "movement.mjs"), "utf8");
  const specs = [...src.matchAll(/^\s*import\s[^;]*?from\s+["']([^"']+)["']/gm)].map((m) => m[1]);
  check("5 audit: every import is a node: builtin", specs.length > 0 && specs.every((s) => s.startsWith("node:")), JSON.stringify(specs));
  check("5 audit: no fetch, http(s), net, require() or import()", !/\bfetch\b|\bhttps?\b|\bnet\b|node:(http2|tls|dgram|dns)\b|\brequire\s*\(|\bimport\s*\(/i.test(src), "network or dynamic import present");
}

// 6-10. --since -------------------------------------------------------------------------------
{
  const r = fixture("f6");
  run(r, []);
  const stateFile = join(r, "swarm", "curriculum", "movement-r1.json");
  const state = JSON.parse(readFileSync(stateFile, "utf8"));
  const quiet = since(r, state);
  check("6 since: unchanged inputs list no trigger", quiet.triggers.length === 0 && !quiet.added.length && !quiet.changed.length && !quiet.removed.length && !quiet.event_candidates.length, JSON.stringify(quiet));

  writeFileSync(join(r, "swarm", "runs", "C", "delta.json"), JSON.stringify(cRec("delta", "WEAKENED", ["D0."])) + "\n");
  const added = since(r, state);
  check("7 since: a new C file is listed and wakes NEW_PASS_C_VERDICTS", same(added.added, ["delta"]) && added.triggers.some((t) => t.trigger === "NEW_PASS_C_VERDICTS" && t.added === 1), JSON.stringify(added));
  check("7 since: a new unseeded file makes no event candidate", added.event_candidates.length === 0, JSON.stringify(added.event_candidates));

  writeFileSync(join(r, "swarm", "runs", "C", "beta.json"), JSON.stringify(cRec("beta", "FALSIFIED", ["B0."], "critical")) + "\n");
  const moved = since(r, state);
  const ev = moved.event_candidates.find((e) => e.seed_id === "beta#c0");
  check("8 since: a seeded origin's verdict move is an event candidate", ev && ev.kind === "C_FILE_CHANGED" && ev.before.verdict === "INSUFFICIENT" && ev.after.verdict === "FALSIFIED" && ev.after.severity === "critical", JSON.stringify(ev));
  check("8 since: it wakes SEEDED_ORIGIN_VERDICT_MOVED for that seed", moved.triggers.some((t) => t.trigger === "SEEDED_ORIGIN_VERDICT_MOVED" && same(t.seeds, ["beta#c0"])), JSON.stringify(moved.triggers));

  rmSync(join(r, "swarm", "runs", "C", "gamma.json"));
  const gone = since(r, state);
  check("9 since: a removed seeded origin is listed as C_FILE_REMOVED", same(gone.removed, ["gamma"]) && gone.event_candidates.some((e) => e.seed_id === "gamma#c2" && e.kind === "C_FILE_REMOVED" && e.after.sha256 === null), JSON.stringify(gone));

  const before = listAll(r);
  const cli = run(r, ["--since", stateFile]);
  check("10 since: the CLI prints JSON, exits 0 and writes nothing", cli.code === 0 && JSON.parse(cli.out).mode === "since" && same(listAll(r), before), `code ${cli.code}`);
  check("10 since: refuses a state without c_snapshot", (() => { writeFileSync(join(r, "bad-state.json"), "{}"); return run(r, ["--since", join(r, "bad-state.json")]).code === 2; })(), "accepted");
  check("10 since: refuses --since with --check", run(r, ["--since", stateFile, "--check"]).code === 2, "accepted");
}

// 11. --check --------------------------------------------------------------------------------
{
  const r = fixture("f11");
  const file = join(r, "swarm", "curriculum", "movement-r1.json");
  check("11 check: missing artifact exits 1", run(r, ["--check"]).code === 1, "not 1");
  run(r, []);
  check("11 check: identical exits 0", run(r, ["--check"]).code === 0, "not identical");
  const good = readFileSync(file);
  writeFileSync(file, Buffer.from(good.toString("latin1").replace(/\n/g, "\r\n"), "latin1"));
  check("11 check: a CRLF checkout of identical content exits 0", run(r, ["--check"]).code === 0, "CRLF counted as different");
  const mutated = Buffer.from(good);
  const i = good.indexOf(Buffer.from('"seeds": ')) + 9;
  mutated[i] = mutated[i] === 0x39 ? 0x38 : mutated[i] + 1;
  writeFileSync(file, mutated);
  check("11 check: single-byte mutation exits 1, no rewrite", run(r, ["--check"]).code === 1 && readFileSync(file).equals(mutated), "rewritten or passed");
}

// 12-13. missing origin, malformed input -------------------------------------------------------
{
  const m = build(fixture("f12", { a: [...A_BASE, aRec("alpha", 7, "WEAKENED", "A7.")] }));
  const e = m.baseline.find((b) => b.seed_id === "alpha#c7");
  check("12 origin: a challenge index past the file is challenge_present false", e && e.today.challenge_present === false && m.counts.origins_missing === 1, JSON.stringify(e));
  const r = fixture("f13");
  writeFileSync(join(r, "swarm", "runs", "A", "records", "broken.json"), "{ \"seed\": ");
  const x = run(r, []);
  check("13 malformed: a broken record exits 2 naming the file", x.code === 2 && x.err.includes("broken.json"), `code ${x.code} ${x.err}`);
  const r2 = fixture("f13b");
  writeFileSync(join(r2, "swarm", "runs", "C", "zzz.json"), "not json");
  const y = run(r2, []);
  check("13 malformed: a broken C file exits 2 naming the file", y.code === 2 && y.err.includes("zzz.json"), `code ${y.code} ${y.err}`);
  check("13 malformed: nothing written on refusal", !existsSync(join(r, "swarm", "curriculum")) && !existsSync(join(r2, "swarm", "curriculum")), "wrote output");
}

console.log(failures === 0 ? "PASS" : `FAIL (${failures} checks)`);
process.exitCode = failures === 0 ? 0 : 1;
