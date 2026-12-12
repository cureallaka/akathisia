// selftest-curriculum.mjs -- self-contained proof for swarm/lib/curriculum.mjs (brief
// swarm/HANDOFF-2026-10-14.md T2, the ten fixtures of section 6, plus a malformed-input case).
//
// Run from anywhere: node swarm/lib/selftest-curriculum.mjs
//
// Fixtures live in memory or under swarm/.cache/curriculum-selftest/ (gitignored), wiped and
// rebuilt on every run; nothing tracked is read or written, except that check 9 reads the
// builder's own source, and two subprocess checks run the real CLI with flags it refuses.
//
//   1. verbatim extraction: unicode text with multiple internal spaces survives byte-exact
//   2. absent experiment_needed key: counted absent, no seed, no crash
//   3. empty and whitespace-only experiment_needed: counted empty
//   4. normalised duplicate across two records: one seed, first in P1 order, original text,
//      also_in carries the second slug, deduped 1
//   5. shuffled input order: byte-identical output
//   6. --severity and --limit give the deterministic slice; an invalid severity exits non-zero
//   7. --check: exit 0 identical, exit 1 after a single-byte mutation, no rewrite
//   8. write confinement: --out outside swarm/curriculum/ refused, nothing written
//   9. source audit: no fetch/http/https/net import or call in the builder
//  10. schema lock: every key set is exactly the section 6 schema
//  11. (extra) a malformed input file is a hard failure naming the file; duplicate slugs too

import { readFileSync, writeFileSync, mkdirSync, rmSync, existsSync, readdirSync, statSync, symlinkSync } from "node:fs";
import { join, resolve, dirname, relative, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { build, serialize, renderMarkdown, main, parseArgs } from "./curriculum.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const ROOT = resolve(HERE, "..", "..");
const SCRATCH = join(ROOT, "swarm", ".cache", "curriculum-selftest");

let failures = 0;
const check = (name, cond, detail) => {
  console.log((cond ? "PASS" : "FAIL") + "  " + name + (cond ? "" : "  -- " + detail));
  if (!cond) failures++;
};
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// ---- fixture helpers ----------------------------------------------------------------------

const ABSENT = Symbol("absent");
const ch = (text, severity = "major", extra = {}) => {
  const c = { attack_surface: "s", claim_targeted: "t", polarity: "MIXED", argument: "a", evidence_id: null, severity, ...extra };
  if (text !== ABSENT) c.experiment_needed = text;
  return c;
};
const rec = (slug, verdict, challenges) => ({
  file: slug + ".json",
  rec: { slug, pass: "C", tier: "mid", model: "m", cost: 0, verdict, challenges, summary: "", raw: "", timestamp: "2026-01-01T00:00:00.000Z" },
});

// A fixture repo root: <SCRATCH>/<name>/swarm/runs/C/<slug>.json. Returns the root.
function fixtureRoot(name, records, rawFiles = {}) {
  const root = join(SCRATCH, name);
  const src = join(root, "swarm", "runs", "C");
  mkdirSync(src, { recursive: true });
  for (const { file, rec: r } of records) writeFileSync(join(src, file), JSON.stringify(r, null, 2) + "\n", "utf8");
  for (const [file, text] of Object.entries(rawFiles)) writeFileSync(join(src, file), text, "utf8");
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

// ---- 1. verbatim extraction ---------------------------------------------------------------

const UNI = "  Measure ΔFosB  in the ventral   striatum — κ-opioid blockade, 5-HT₂A ✓, 𝛼-subunit;\tdose 2.5 mg/kg  ";
{
  const a = build([rec("uni", "WEAKENED", [ch(UNI)])], { commit: "test" });
  const s = a.seeds[0];
  check("1 verbatim: in-memory string identical", s && s.experiment_needed === UNI, JSON.stringify(s?.experiment_needed));
  check("1 verbatim: UTF-8 bytes identical", s && Buffer.from(s.experiment_needed, "utf8").equals(Buffer.from(UNI, "utf8")), "bytes differ");
  check("1 verbatim: survives serialize + parse", JSON.parse(serialize(a)).seeds[0].experiment_needed === UNI, "round trip changed it");
  // Through the disk: the source file spells non-ASCII as \u escapes, the CLI writes raw UTF-8.
  const root = fixtureRoot("f1", [], { "uni.json": JSON.stringify(rec("uni", "WEAKENED", [ch(UNI)]).rec).replace(/[\u0080-￿]/g, (c) => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0")) });
  const r = run(root, []);
  const disk = r.code === 0 ? JSON.parse(readFileSync(join(root, "swarm", "curriculum", "seeds-v1.json"), "utf8")) : null;
  check("1 verbatim: CLI build from an escaped source file", r.code === 0 && disk.seeds[0].experiment_needed === UNI, r.err || JSON.stringify(disk?.seeds[0]?.experiment_needed));
  check("1 verbatim: untrimmed (leading and trailing spaces kept)", disk && disk.seeds[0].experiment_needed.startsWith("  ") && disk.seeds[0].experiment_needed.endsWith("  "), "trimmed");
}

// ---- 2 and 3. absent, empty, whitespace-only ----------------------------------------------

{
  const a = build([rec("gaps", "INSUFFICIENT", [ch(ABSENT), ch(""), ch("  \t\n "), ch("Real question.")])], { commit: "test" });
  check("2 absent: counted absent 1", a.counts.absent_experiment_needed === 1, JSON.stringify(a.counts));
  check("2 absent: no seed for it, no crash", !a.seeds.some((s) => s.id === "gaps#c0"), JSON.stringify(a.seeds.map((s) => s.id)));
  check("3 empty: '' and whitespace-only counted empty 2", a.counts.empty_experiment_needed === 2, JSON.stringify(a.counts));
  check("3 empty: only the real question is a seed", same(a.seeds.map((s) => s.id), ["gaps#c3"]), JSON.stringify(a.seeds.map((s) => s.id)));
  check("2/3 challenges still counted 4", a.counts.challenges === 4 && a.counts.seeds === 1, JSON.stringify(a.counts));
}

// ---- 4. dedupe ----------------------------------------------------------------------------

const DUP_A = "Test X  in Y.";
const DUP_B = "test x in\tY. ";
const dupRecords = [
  rec("b-rec", "FALSIFIED", [ch(DUP_B, "critical")]),
  rec("a-rec", "WEAKENED", [ch("Unrelated first question."), ch(DUP_A)]),
  rec("c-rec", "WEAKENED", [ch(DUP_A.toUpperCase(), "minor")]),
];
{
  const a = build(dupRecords, { commit: "test" });
  const kept = a.seeds.filter((s) => s.experiment_needed.toLowerCase().startsWith("test x"));
  check("4 dedupe: one seed for the normalised text", kept.length === 1, JSON.stringify(kept));
  check("4 dedupe: first in P1 order kept (a-rec#c1)", kept[0]?.id === "a-rec#c1", kept[0]?.id);
  check("4 dedupe: original text, not the normalised key", kept[0]?.experiment_needed === DUP_A, JSON.stringify(kept[0]?.experiment_needed));
  check("4 dedupe: also_in carries the collapsed slugs, sorted", same(kept[0]?.also_in, ["b-rec", "c-rec"]), JSON.stringify(kept[0]?.also_in));
  check("4 dedupe: deduped counts 2, seeds 2 of 4 challenges", a.counts.deduped === 2 && a.counts.seeds === 2 && a.counts.challenges === 4, JSON.stringify(a.counts));
  const two = build(dupRecords.slice(0, 2), { commit: "test" });
  check("4 dedupe: two-record case, deduped 1, also_in [b-rec]", two.counts.deduped === 1 && same(two.seeds.find((s) => s.id === "a-rec#c1")?.also_in, ["b-rec"]), JSON.stringify(two.seeds));
  check("4 dedupe: other seeds carry also_in []", a.seeds.filter((s) => s !== kept[0]).every((s) => same(s.also_in, [])), "non-empty also_in");
}

// ---- 5. shuffled input order --------------------------------------------------------------

const mixed = [
  rec("zeta", "WEAKENED", [ch("Z one."), ch("Z two.", "critical")]),
  rec("Alpha", "INSUFFICIENT", [ch("Upper-case slug sorts first in code-unit order.", "minor")]),
  rec("alpha", "WEAKENED", [ch("Lower-case alpha."), ch(ABSENT)]),
  rec("ébauche", "FALSIFIED", [ch("Non-ASCII slug sorts last.", "critical", { evidence_id: "PMID:1", polarity: "CONTRADICTS" })]),
  rec("mid-1", "WEAKENED", [ch("M a.", "minor"), ch("M b."), ch("M c.", "critical")]),
  ...dupRecords,
];
{
  const base = serialize(build(mixed, { commit: "test" }));
  const perms = [[...mixed].reverse(), [...mixed.slice(3), ...mixed.slice(0, 3)], [mixed[4], mixed[0], mixed[6], mixed[2], mixed[7], mixed[1], mixed[5], mixed[3]]];
  check("5 shuffled: three permutations byte-identical", perms.every((p) => serialize(build(p, { commit: "test" })) === base), "output depends on input order");
  const order = JSON.parse(base).seeds.map((s) => s.id);
  check("5 shuffled: code-unit slug order, then index", same(order.slice(0, 4), ["Alpha#c0", "a-rec#c0", "a-rec#c1", "alpha#c0"]) && order.at(-1) === "ébauche#c0", JSON.stringify(order));
  const root = fixtureRoot("f5", mixed);
  const r1 = run(root, []);
  const b1 = readFileSync(join(root, "swarm", "curriculum", "seeds-v1.json"));
  const r2 = run(root, []);
  const b2 = readFileSync(join(root, "swarm", "curriculum", "seeds-v1.json"));
  check("5 shuffled: two CLI builds byte-identical, no wall-clock field", r1.code === 0 && r2.code === 0 && b1.equals(b2), r1.err + r2.err);
  const commit = JSON.parse(b1.toString("utf8")).input.commit;
  check("5 provenance: commit comes from git, not a clock", ["untracked", "unknown"].includes(commit), commit);
}

// ---- 6. --severity and --limit ------------------------------------------------------------

{
  const full = build(mixed, { commit: "test" });
  const slice = build(mixed, { commit: "test", severity: ["major", "critical"], limit: 3 });
  const expect = full.seeds.filter((s) => s.severity !== "minor").slice(0, 3).map((s) => s.id);
  check("6 slice: first 3 major/critical seeds in P1 order", same(slice.seeds.map((s) => s.id), expect), JSON.stringify(slice.seeds.map((s) => s.id)) + " vs " + JSON.stringify(expect));
  check("6 slice: counts stay the full recount", same(slice.counts, full.counts), "counts changed under filter");
  check("6 slice: flags record what was applied", same(slice.flags, { severity: "critical,major", limit: 3 }), JSON.stringify(slice.flags));
  check("6 slice: --limit 0 gives no seeds", build(mixed, { commit: "test", limit: 0 }).seeds.length === 0, "non-empty");
  const minorOnly = build(mixed, { commit: "test", severity: ["minor"] });
  check("6 slice: filter before dedupe keeps the minor duplicate (c-rec#c0)", minorOnly.seeds.some((s) => s.id === "c-rec#c0") && minorOnly.seeds.every((s) => s.severity === "minor"), JSON.stringify(minorOnly.seeds.map((s) => s.id)));
  check("6 parse: --severity major,critical normalises to critical,major", same(parseArgs(["--severity", "major,critical"]).severity, ["critical", "major"]), "not normalised");
  const root = fixtureRoot("f6", mixed);
  for (const bad of [["--severity", "severe"], ["--severity", "major,"], ["--severity", "MAJOR"], ["--limit", "-1"], ["--limit", "2.5"], ["--md", "x"], ["--bogus"], ["--limit"]]) {
    const r = run(root, bad);
    check(`6 refuse: ${bad.join(" ")} exits non-zero, nothing written`, r.code !== 0 && !existsSync(join(root, "swarm", "curriculum")), `code ${r.code}`);
  }
  const ok = run(root, ["--severity", "critical", "--limit", "2"]);
  const written = ok.code === 0 ? JSON.parse(readFileSync(join(root, "swarm", "curriculum", "seeds-v1.json"), "utf8")) : null;
  // Filter before dedupe: b-rec#c0 (critical) no longer collapses into a-rec#c1 (major).
  check("6 CLI: --severity critical --limit 2 writes the slice", written && same(written.seeds.map((s) => s.id), ["b-rec#c0", "mid-1#c2"]), ok.err + JSON.stringify(written?.seeds.map((s) => s.id)));
  check("6 slice: build() rejects an unknown severity and a negative limit", (() => {
    try { build(mixed, { commit: "test", severity: ["severe"] }); return false; } catch { /* expected */ }
    try { build(mixed, { commit: "test", limit: -1 }); return false; } catch { return true; }
  })(), "accepted");
  // The real CLI, as a subprocess: the refusal reaches the process exit code.
  const never = join(ROOT, "swarm", "curriculum", "_selftest-never.json");
  const sp = spawnSync(process.execPath, [join(HERE, "curriculum.mjs"), "--severity", "severe", "--out", never], { cwd: ROOT, encoding: "utf8" });
  check("6 CLI subprocess: invalid severity exits 2, nothing written", sp.status === 2 && !existsSync(never), `status ${sp.status} ${sp.stderr}`);
}

// ---- 7. --check ---------------------------------------------------------------------------

{
  const root = fixtureRoot("f7", mixed);
  const file = join(root, "swarm", "curriculum", "seeds-v1.json");
  const missing = run(root, ["--check"]);
  check("7 check: missing artifact exits 1", missing.code === 1 && /MISSING/.test(missing.out), `code ${missing.code}`);
  check("7 check: --check writes nothing", !existsSync(join(root, "swarm", "curriculum")), "created the output dir");
  run(root, ["--md", "2"]);
  check("7 check: identical exits 0", run(root, ["--check"]).code === 0, "not identical");
  check("7 check: --check --md 2 covers both files", run(root, ["--check", "--md", "2"]).code === 0, "md not identical");
  const good = readFileSync(file);
  const i = good.indexOf(Buffer.from('"records": ')) + 11;
  const mutated = Buffer.from(good);
  mutated[i] = mutated[i] === 0x39 ? 0x38 : mutated[i] + 1; // one digit, one byte
  writeFileSync(file, mutated);
  const r = run(root, ["--check"]);
  check("7 check: single-byte mutation exits 1", r.code === 1 && /DIFFERENT/.test(r.out), `code ${r.code}`);
  check("7 check: no rewrite after a failed check", readFileSync(file).equals(mutated), "file was rewritten");
  writeFileSync(file, Buffer.from(good.toString("latin1").replace(/\n/g, "\r\n"), "latin1"));
  check("7 check: a CRLF checkout of identical content exits 0 (brief C5)", run(root, ["--check"]).code === 0, "CRLF counted as different");
  const md = join(root, "swarm", "curriculum", "seeds-v1.md");
  writeFileSync(md, readFileSync(md, "utf8") + "x");
  check("7 check: a stale .md exits 1 under --md", run(root, ["--check", "--md", "2"]).code === 1, "stale md passed");
}

// ---- 8. write confinement -----------------------------------------------------------------

{
  const root = fixtureRoot("f8", mixed);
  mkdirSync(join(root, "swarm", "curriculum"), { recursive: true });
  const before = listAll(root);
  const outside = [
    join(root, "swarm", "runs", "C", "evil.json"),
    join(root, "swarm", "curriculum", "..", "evil.json"),
    join(root, "swarm", "curriculum-evil", "x.json"),
    join(root, "swarm", "curriculum"),
    join(root, "swarm", "curriculum", "x.txt"),
    join(root, "evil.json"),
    "../evil.json",
  ];
  for (const o of outside) {
    const r = run(root, ["--out", o]);
    check(`8 confine: --out ${relative(root, resolve(root, o)).split(sep).join("/") || "."} refused`, r.code === 2 && /refused/.test(r.err), `code ${r.code}`);
  }
  check("8 confine: nothing written by any refusal", same(listAll(root), before), JSON.stringify(listAll(root)));
  // A junction inside swarm/curriculum/ that points outside it is refused too.
  const target = join(root, "elsewhere");
  mkdirSync(target, { recursive: true });
  let linked = false;
  try { symlinkSync(target, join(root, "swarm", "curriculum", "jx"), "junction"); linked = true; } catch (e) { console.log("SKIP  8 confine: junction escape (cannot create a junction: " + e.code + ")"); }
  if (linked) {
    const r = run(root, ["--out", join(root, "swarm", "curriculum", "jx", "x.json")]);
    check("8 confine: junction escape refused, nothing written", r.code === 2 && readdirSync(target).length === 0, `code ${r.code}`);
  }
  const sub = run(root, ["--out", join(root, "swarm", "curriculum", "sub", "s.json")]);
  check("8 confine: a .json path under swarm/curriculum/ is allowed", sub.code === 0 && existsSync(join(root, "swarm", "curriculum", "sub", "s.json")), sub.err);
  const escape = join(SCRATCH, "escape.json");
  const sp = spawnSync(process.execPath, [join(HERE, "curriculum.mjs"), "--out", escape], { cwd: ROOT, encoding: "utf8" });
  check("8 CLI subprocess: --out outside swarm/curriculum/ exits 2, nothing written", sp.status === 2 && !existsSync(escape), `status ${sp.status} ${sp.stderr}`);
}

// ---- 9. source audit ----------------------------------------------------------------------

{
  const src = readFileSync(join(HERE, "curriculum.mjs"), "utf8");
  const specs = [...src.matchAll(/^\s*import\s[^;]*?from\s+["']([^"']+)["']/gm)].map((m) => m[1]);
  check("9 audit: imports found", specs.length > 0, "no import statements parsed");
  check("9 audit: every import is a node: builtin", specs.every((s) => s.startsWith("node:")), JSON.stringify(specs));
  check("9 audit: no network module", !/node:(https?|http2|net|tls|dgram|dns)\b/.test(src), "network module named");
  check("9 audit: no fetch", !/\bfetch\b/.test(src), "fetch present");
  check("9 audit: no http/https", !/\bhttps?\b/i.test(src), "http(s) present");
  check("9 audit: no net", !/\bnet\b/.test(src), "net present");
  check("9 audit: no require() or dynamic import()", !/\brequire\s*\(/.test(src) && !/\bimport\s*\(/.test(src), "require/import() present");
}

// ---- 10. schema lock ----------------------------------------------------------------------

{
  const SEED_KEYS = ["id", "slug", "verdict", "severity", "polarity", "evidence_id", "experiment_needed", "also_in"];
  const COUNT_KEYS = ["records", "challenges", "seeds", "deduped", "absent_experiment_needed", "empty_experiment_needed", "evidence_id_non_null", "by_verdict", "by_severity"];
  const lock = (label, a) => {
    check(`10 schema ${label}: top-level keys`, same(Object.keys(a), ["tool", "input", "counts", "flags", "seeds"]), JSON.stringify(Object.keys(a)));
    check(`10 schema ${label}: tool`, a.tool === "swarm/lib/curriculum.mjs v1", a.tool);
    check(`10 schema ${label}: input keys`, same(Object.keys(a.input), ["source", "commit", "files"]) && a.input.source === "swarm/runs/C", JSON.stringify(a.input));
    check(`10 schema ${label}: counts keys`, same(Object.keys(a.counts), COUNT_KEYS), JSON.stringify(Object.keys(a.counts)));
    const intMap = (o) => Object.values(o).every((v) => Number.isInteger(v) && v > 0);
    check(`10 schema ${label}: by_verdict / by_severity observed keys, positive integers`, intMap(a.counts.by_verdict) && intMap(a.counts.by_severity), JSON.stringify(a.counts));
    check(`10 schema ${label}: flags keys`, same(Object.keys(a.flags), ["severity", "limit"]), JSON.stringify(a.flags));
    check(`10 schema ${label}: every seed key set exactly the eight`, a.seeds.every((s) => same(Object.keys(s), SEED_KEYS)), JSON.stringify(a.seeds.find((s) => !same(Object.keys(s), SEED_KEYS))));
    check(`10 schema ${label}: id is slug#c<index>`, a.seeds.every((s) => /^.+#c\d+$/.test(s.id) && s.id.startsWith(s.slug + "#c")), "bad id");
    check(`10 schema ${label}: also_in is a sorted string array`, a.seeds.every((s) => Array.isArray(s.also_in) && s.also_in.every((x, i, xs) => typeof x === "string" && (i === 0 || xs[i - 1] < x))), "bad also_in");
  };
  const full = JSON.parse(serialize(build(mixed, { commit: "test" })));
  lock("full", full);
  lock("sliced", JSON.parse(serialize(build(mixed, { commit: "test", severity: ["critical"], limit: 1 }))));
  const text = serialize(build(mixed, { commit: "test" }));
  check("10 schema: 2-space indent, trailing newline", text === JSON.stringify(JSON.parse(text), null, 2) + "\n", "format differs");
  check("10 schema: no score/priority/weight/rank/confidence key anywhere (P3)", !/"(score|priority|weight|rank|confidence)[^"]*"\s*:/i.test(text), "ranking key present");
  // P6: the launch sheet quotes the Skeptic, frames the task per scientist.md, never "find evidence".
  const md = renderMarkdown(build(mixed, { commit: "test" }), 3);
  check("10 sheet: frames the task per agents/roles/scientist.md", md.includes("draft the competing mechanisms this experiment would discriminate, per `agents/roles/scientist.md`"), "framing missing");
  check("10 sheet: never says 'find evidence'", !/find evidence/i.test(md), "anchoring phrase present");
  check("10 sheet: quotes the first seed's text verbatim", md.includes("> " + full.seeds[0].experiment_needed), "quote missing");
}

// ---- 11. malformed input (extra) ----------------------------------------------------------

{
  const root = fixtureRoot("f11", mixed.slice(0, 2), { "broken.json": "{ \"slug\": \"broken\", " });
  const r = run(root, []);
  check("11 malformed: exits 2 and names the file", r.code === 2 && r.err.includes("broken.json"), `code ${r.code} ${r.err}`);
  check("11 malformed: no silent skip, nothing written", !existsSync(join(root, "swarm", "curriculum")), "wrote output");
  const badSev = fixtureRoot("f11b", [rec("odd", "WEAKENED", [ch("Q.", "moderate")])]);
  check("11 malformed: unknown severity exits 2 naming the file", (() => { const x = run(badSev, []); return x.code === 2 && x.err.includes("odd.json"); })(), "accepted");
  const dupSlug = fixtureRoot("f11c", [rec("same", "WEAKENED", [ch("Q1.")])], { "same-copy.json": JSON.stringify(rec("same", "WEAKENED", [ch("Q2.")]).rec) });
  check("11 malformed: duplicate slug exits 2", run(dupSlug, []).code === 2, "accepted");
}

// ---- 12. the r3a adapter (v2: --in + --shape, r4) ------------------------------------------

{
  // A C-on-A round record: {id, response:{verdict, challenges[]}} as run-c-r3.mjs writes them.
  const r3a = (id, verdict, challenges) => ({ id, response: { verdict, challenges } });
  const mkRoot = (name, records, rawFiles = {}) => {
    const root = join(SCRATCH, name);
    const src = join(root, "swarm", "runs", "A", "C", "records");
    mkdirSync(src, { recursive: true });
    for (const [file, r] of records) writeFileSync(join(src, file), JSON.stringify(r, null, 2) + "\n", "utf8");
    for (const [file, text] of Object.entries(rawFiles)) writeFileSync(join(src, file), text, "utf8");
    return root;
  };
  const good = [
    ["a--c1.json", r3a("alpha#c1", "WEAKENED", [ch("Q one."), ch("Q two.", "critical")])],
    ["b--c2.json", r3a("beta#c2", "FALSIFIED", [ch("Q three.", "critical", { evidence_id: "PMID:2" })])],
  ];
  const argv = ["--in", "swarm/runs/A/C/records", "--shape", "r3a"];
  const root = mkRoot("f12", good);
  const r = run(root, [...argv]);
  const disk = r.code === 0 ? JSON.parse(readFileSync(join(root, "swarm", "curriculum", "seeds-v1.json"), "utf8")) : null;
  check("12 r3a: builds through the adapter", r.code === 0, r.err);
  check("12 r3a: tool records v2 (shape r3a)", disk?.tool === "swarm/lib/curriculum.mjs v2 (shape r3a)", disk?.tool);
  check("12 r3a: input.source is the --in path", disk?.input.source === "swarm/runs/A/C/records", JSON.stringify(disk?.input));
  check("12 r3a: slug is the round id, id appends the challenge index",
    same(disk?.seeds.map((s) => s.id), ["alpha#c1#c0", "alpha#c1#c1", "beta#c2#c0"]) &&
    disk.seeds.every((s) => s.slug === s.id.replace(/#c\d+$/, "")), JSON.stringify(disk?.seeds.map((s) => s.id)));
  check("12 r3a: validateRecord still runs (an unknown severity is refused)", (() => {
    const badRoot = mkRoot("f12b", [["x--c1.json", r3a("x#c1", "WEAKENED", [ch("Q.", "moderate")])]]);
    const x = run(badRoot, [...argv]);
    return x.code === 2 && x.err.includes("x--c1.json");
  })(), "accepted");
  check("12 r3a: duplicate ids are duplicate slugs, exit 2", (() => {
    const dupRoot = mkRoot("f12c", [...good, ["a2--c1.json", r3a("alpha#c1", "WEAKENED", [ch("Q dup.")])]]);
    return run(dupRoot, [...argv]).code === 2;
  })(), "accepted");
  check("12 r3a: a record without response is malformed, naming the file", (() => {
    const noResp = mkRoot("f12d", [], { "bad.json": JSON.stringify({ id: "k#c1" }) + "\n" });
    const x = run(noResp, [...argv]);
    return x.code === 2 && x.err.includes("bad.json");
  })(), "accepted");
  check("12 r3a: --shape without --in exits 2", run(root, ["--shape", "r3a"]).code === 2, "accepted");
  check("12 r3a: an unknown shape exits 2", run(root, ["--in", "swarm/runs/A/C/records", "--shape", "nope"]).code === 2, "accepted");
  check("12 r3a: --in outside swarm/runs/ is refused", run(root, ["--in", "data/raw", "--shape", "r3a"]).code === 2, "accepted");
  check("12 r3a: --check on the built artifact exits 0", run(root, [...argv, "--check"]).code === 0, "not identical");
  check("12 default: the v1 tool field and input.source are unchanged by the extension", (() => {
    const d = build([rec("uni", "WEAKENED", [ch("Q.")])], { commit: "test" });
    return d.tool === "swarm/lib/curriculum.mjs v1" && d.input.source === "swarm/runs/C";
  })(), "default shape changed");
}

console.log(failures === 0 ? "PASS" : `FAIL (${failures} checks)`);
process.exitCode = failures === 0 ? 0 : 1;
