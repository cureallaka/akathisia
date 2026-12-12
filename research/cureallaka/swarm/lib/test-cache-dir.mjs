// test-cache-dir.mjs -- AKA_RESOLVER_CACHE selects the resolver cache root; unset keeps the default.
//   node swarm/lib/test-cache-dir.mjs
// Spawns node (no network: importing resolve.mjs makes no request) with and without the
// variable and asserts the exported RESOLVER_CACHE_DIR; a relative value must be refused.

import assert from "node:assert/strict";
import os from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const REPO = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const PROBE = "import('./swarm/lib/resolve.mjs').then(m=>console.log(m.RESOLVER_CACHE_DIR))";

function probe(value) {
  const env = { ...process.env };
  delete env.AKA_RESOLVER_CACHE;
  if (value !== undefined) env.AKA_RESOLVER_CACHE = value;
  return spawnSync(process.execPath, ["-e", PROBE], { cwd: REPO, env, encoding: "utf8" });
}

let passed = 0;
const def = probe(undefined);
assert.equal(def.status, 0, def.stderr);
assert.equal(path.resolve(def.stdout.trim()), path.resolve(REPO, "swarm", ".cache", "resolver"));
passed++;

const custom = path.join(os.tmpdir(), "aka-resolver-cache-test");
const set = probe(custom);
assert.equal(set.status, 0, set.stderr);
assert.equal(set.stdout.trim(), path.resolve(custom));
passed++;

const rel = probe("relative/cache");
assert.notEqual(rel.status, 0);
assert.match(rel.stderr, /must be an absolute path/);
passed++;

console.log(`test-cache-dir: ${passed} passed, 0 failed`);
