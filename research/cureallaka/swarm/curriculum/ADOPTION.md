# Adoption record: `seeds-v1.json` (swarm curriculum r2, T0)


The ruling delegates v1's maintainer decision 1 (adopt the seeds) to the r2 worker session. It changes
who reviews; it relaxes no gate.

**What is adopted.** Each pin can be re-checked with the command beside it.

| Pin | Value | Check |
|---|---|---|
| artifact | `swarm/curriculum/seeds-v1.json` | built by `swarm/lib/curriculum.mjs` v1 (commit `ec7bbda`) |
| sha256 | `61f1435194343a048e651eaad24ac676ea75e9fe6098c5a6bf12d4a186969d0b` | `sha256sum swarm/curriculum/seeds-v1.json` |
| input commit | `a1557b3` (the last commit that changed `swarm/runs/C`) | the file's `input.commit` |
| seeds | 7,615, the file's `counts.seeds` | `node swarm/lib/curriculum.mjs --check` → identical |
| self-test | PASS | `node swarm/lib/selftest-curriculum.mjs` |

**Date and by whom.** 2026-10-14, by the r2 worker session (Claude Opus 5.5), under the delegation
above.

**Effect.** From this date `seeds-v1.json` is the input of record for r2. Adoption selects and ranks
nothing. Round 1's preregistration (`preregistration-passa-r1.json`) chooses which seeds a Pass-A
session sees, by a seeded stratified draw. The artifact stays byte-identical; a rebuild that
differs is a new artifact needing its own adoption.
