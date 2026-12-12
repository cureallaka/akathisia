#!/usr/bin/env node
// akaprobe self-tests. Zero dependencies, fail-loud.
// Run: node tools/test-probe.mjs

import { readFileSync, mkdtempSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";
import { asciiCheck, quoteCheck, validateCluster, validateProbe, validateAdjudication, probeGateErrors } from "./lib.mjs";

const here = dirname(fileURLToPath(import.meta.url));
let passed = 0, failed = 0;
function ok(name, cond, extra = "") {
  if (cond) { passed++; console.log(`  ok - ${name}`); }
  else { failed++; console.log(`  FAIL - ${name}${extra ? " :: " + extra : ""}`); }
}

// ---------- fixtures ----------
const clusterFixture = {
  schema: "akaprobe-cluster/v0",
  cluster_id: "testcluster",
  intervention_token: "testamine",
  form_split_available: false,
  source: "owner_commission",
  four_class: { positive: 12, negative: 7, neutral: 3, indeterminate: 4, conflicting: 1, confounded_reports: 2, named_users: 27, anon_users: 1, anon_four_class: { positive: 1, negative: 0, neutral: 0, indeterminate: 0 }, platforms: { facebook: 20, reddit: 8 } },
  power: "UNDERPOWERED",
  relief_class_preassigned: "R2-state-or-nutrient",
  class_disputed: false,
  causative_overlap: null,
  dose_pattern_narrated: null,
  latency_pattern_narrated: null,
  reproducibility_pattern_narrated: null,
  confounds: ["relief-base-inversion (A9)"],
  claims_narrative: ["Out of 27 named users who tried it, 12 reported relief, 7 reported no relief or worsening, 3 reported no change, and 4 were indeterminate."],
  episode_fields: { latency_narrated: null, reproducibility_narrated: null, habituation_narrated: null, note: "v0 selector is aggregate-only." },
  provenance: { source_files: [{ path: "fixture", sha256: "0".repeat(64) }], commission_log: "test fixture" },
};

const threadFixture = [
  { ts: "2026-11-27T10:00:00Z", role: "agent", turn: 1, model: "sackett", article_id: "art-aaa", text: "probe text" },
  { ts: "2026-11-27T10:05:00Z", role: "sackett", turn: 1, model: "sackett", article_id: "art-bbb", status: "completed",
    text: "Ranking.\n\n**1. Candidate Alpha blocking**\nBody text.\n\n**2. Candidate Beta activation**\nMore body.\n\nThe previous ranking was wrong: candidate Beta should not have been presented as the leading explanation. This correction rests on a primate experiment.\n\nWhat should be removed from the shortlist\n- **Candidate Gamma:** no demonstrated pathway; timing alone supplies no evidence.\n\nDiscriminating observable: reproducibility after repeated dosing would separate true pharmacology from expectancy.\n\n### References\n\n1. Fake Author. Fake Title. Fake Journal. 2020;1:2-3. doi:10.1234/fake.1\n2. Second Author. Another Title. 2021. doi:10.5678/fake.2\n" },
];

console.log("1. lib gates");
const ascii = asciiCheck("clean ascii text");
ok("asciiCheck passes clean text", ascii.ok);
const badDash = asciiCheck("en\u2013dash present");
ok("asciiCheck flags non-ascii", !badDash.ok);
const q = quoteCheck('he said "one two three four" verbatim');
ok("quoteCheck flags >=4-word quoted spans", !q.ok);
const q2 = quoteCheck('short "two words" ok');
ok("quoteCheck allows <4-word spans", q2.ok);
ok("gateProbeErrors rejects doc ids", probeGateErrors("has doc id rd_s:12345 in text").length === 1);
ok("gateProbeErrors rejects >5800 chars", probeGateErrors("a".repeat(5900)).length === 1);
ok("gateProbeErrors rejects hash-shaped strings", probeGateErrors("hash abcdef0123456789abcdef0123456789abcdef0123456789abcdef0123456789 here").length === 1);
ok("gateProbeErrors clean text has no errors", probeGateErrors("clean ascii probe text").length === 0);

console.log("2. schema validators");
let cErr = null; try { validateCluster(clusterFixture); } catch (e) { cErr = e.message; }
ok("validateCluster accepts fixture", cErr === null, cErr ?? "");
const badCluster = { ...clusterFixture, schema: "wrong" };
let cErr2 = null; try { validateCluster(badCluster); } catch (e) { cErr2 = e.message; }
ok("validateCluster rejects wrong schema const", cErr2 !== null);

console.log("3. compiler (deterministic + gates)");
const tmp = mkdtempSync(join(tmpdir(), "akaprobe-test-"));
// hygiene: an earlier fixture version routed compile into the wing; remove strays
const stray = join(here, "..", "probes", "testcluster");
rmSync(stray, { recursive: true, force: true });
const clusterPath = join(tmp, "cluster.json");
writeFileSync(clusterPath, JSON.stringify(clusterFixture), "utf8");
const r1 = spawnSync("node", [join(here, "compile.mjs"), "--cluster", clusterPath], { encoding: "utf8" });
ok("compile exits 0", r1.status === 0, (r1.stderr || r1.stdout || "").slice(0, 300));
const probeText1 = readFileSync(join(tmp, "probe-record.json"), "utf8");
const r2 = spawnSync("node", [join(here, "compile.mjs"), "--cluster", clusterPath, "--check"], { encoding: "utf8" });
ok("compile --check passes on rerun", r2.status === 0, (r2.stderr || "").slice(0, 300));
const rec = JSON.parse(probeText1);
ok("probe gates recorded all_four_classes_present", rec.gates.all_four_classes_present === true);
ok("probe text carries every class count", ["12", "7", "3", "4"].every((n) => rec.text.includes(n)));
ok("probe text has no HYPOTHESIS banner", !rec.text.includes("HYPOTHESIS"));
ok("probe text is ASCII", asciiCheck(rec.text).ok);

console.log("4. harvester (fixture thread)");
const convoDir = join(tmp, "convos", "akaprobe-testcluster");
const { mkdirSync } = await import("node:fs");
mkdirSync(convoDir, { recursive: true });
writeFileSync(join(convoDir, "thread.jsonl"), threadFixture.map((e) => JSON.stringify(e)).join("\n") + "\n", "utf8");
// harvest reads the shared OE root; point it at the fixture by env override? v0:
// harvest hardcodes OE_ROOT, so exercise its internals via a temp copy instead:
// we simulate by calling the tool against the fixture through a patched root.
const harvestSrc = readFileSync(join(here, "harvest.mjs"), "utf8");
const libUrl = "file:///" + here.replace(/\\/g, "/") + "/lib.mjs";
const patched = harvestSrc
  .replace('const OE_ROOT = "<home>/akathisia/<archive>/oe-convos";', `const OE_ROOT = ${JSON.stringify(tmp.replace(/\\/g, "/"))};`)
  .replace('from "./lib.mjs"', `from ${JSON.stringify(libUrl)}`);
const patchedPath = join(tmp, "tools", "harvest-patched.mjs");
mkdirSync(join(tmp, "tools"), { recursive: true });
writeFileSync(patchedPath, patched, "utf8");
// adjudication output goes to <wingroot>/probes/<cluster>/ - redirect by running
// from a copied wing? v0 test: run patched harvester with an env-free approach
// is complex; instead copy the wing's probes dir expectation: the patched tool
// writes to join(root, "probes", clusterId) where root is the patched file's
// parent's parent (tmp). So create the expected layout under tmp:
mkdirSync(join(tmp, "probes", "testcluster"), { recursive: true });
const h1 = spawnSync("node", [patchedPath, "--slug", "akaprobe-testcluster", "--cluster-id", "testcluster", "--probe-id", "probe-testcluster"], { encoding: "utf8" });
ok("harvest exits 0 on fixture", h1.status === 0, (h1.stderr || h1.stdout || "").slice(0, 400));
const adj = JSON.parse(readFileSync(join(tmp, "probes", "testcluster", "adjudication.json"), "utf8"));
ok("candidates extracted (2)", adj.candidates.length === 2, JSON.stringify(adj.candidates.map((c) => c.name)));
ok("correction extracted", adj.corrections.length === 1 && /previous ranking was wrong/.test(adj.corrections[0].text), JSON.stringify(adj.corrections));
ok("removal extracted with reason", adj.removals.length === 1 && adj.removals[0].name.includes("Gamma"));
ok("discriminator extracted", adj.discriminators.some((d) => /reproducibility after repeated dosing/.test(d)));
ok("citations extracted with PENDING validation", adj.citations.length === 2 && adj.citations.every((c) => c.validation === "PENDING"));
ok("citation doi parsed", adj.citations[0].doi === "10.1234/fake.1");
ok("verdict mechanism_established const false", adj.verdict.mechanism_established === false);
ok("thread slug pattern enforced", adj.thread.slug === "akaprobe-testcluster");
let aErr = null; try { validateAdjudication(adj); } catch (e) { aErr = e.message; }
ok("validateAdjudication accepts harvested record", aErr === null, aErr ?? "");
const h2 = spawnSync("node", [patchedPath, "--slug", "akaprobe-testcluster", "--cluster-id", "testcluster", "--probe-id", "probe-testcluster", "--check"], { encoding: "utf8" });
ok("harvest --check passes on rerun", h2.status === 0, (h2.stderr || "").slice(0, 300));

rmSync(tmp, { recursive: true, force: true });
console.log(`\n${passed} passed, ${failed} failed`);
if (failed) process.exit(1);
