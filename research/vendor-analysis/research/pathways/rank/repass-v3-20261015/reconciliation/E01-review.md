# E01 — independent engineering implementation review

**Status: review-complete. This is not final build acceptance, scientific/clinical validation, or a claim that the actual page passed Chrome.**

Project: `<work>\<archive>\vendor-analysis`.

Read-only implementation audit of the staged, pre-final sources. The accompanying `E01-review.json` contains exact files read, source-byte hashes, checks, findings and limits. Findings below refer to those source bytes, **before subsequent parent fixes**. Parent acknowledged the visible-quote finding and plans a fix; that fix has not been reviewed here.

## Scope and checks actually performed

Fully read all five required contract/interface documents and all nine required source files, plus `family-plan.json`. The HTML's long lines were losslessly folded into the expressly permitted temporary `E01-source-reading.txt`, read completely, and the temporary removed. No truncated line was treated as fully read.

Foreground only, Node **v24.19.0**:

- Evidence units: **32 passed / 0 failed**.
- `node --check`: all **eight** required `.mjs` files passed.
- All nonempty HTML inline scripts parsed: **one**; this is not a browser test.
- `inspectFrozenInputs()` / `historicalBaseline()`: **119 records / 2650 raw items / 238 full graphs**, 119 packets, 119 lossless reading views and **446 backup files** verified. Inventory SHA256: `55d69b58f859cf95d86061e74ff4716d5faec1ae1e6f9a4b361f324d32ef0b69`.
- Historical baseline: **775 selected references / 691 unique items**, treated as historical units, not an invariance oracle.
- All **39** assigned first-pass reviews / 119 records / 2650 items passed historical structural/hash/quote/citation/enum validation. Strict cross-field errors remain in **para, dicaf, thn102**, consistent with the preserved-first-pass explanation. No automatic correction was made.
- Read-only `buildV3()` with missing `reconciled.json` rejected as expected; fingerprints of the three outputs were unchanged. Root rank data remained **v2**.
- Pure/in-memory helper probes reproduced the hidden-quote, citation-number and skip-hash issues below. An initial VM fixture omitted `R` and failed with `ReferenceError`; supplying the fixture globals resolved that setup error.
- An entirely in-memory assembly counterexample reproduced the record/report-hash binding gap. No project data was changed.

**Not run:** standalone build/browser test commands, because they write non-E01 reports; browser/server/CDP; final write; network; installation. No agents or background jobs were spawned. Only the two E01 deliverables remain changed.

## Findings

### E01-01 · HIGH — assembled family records are not checked against guarded reconstruction

**File:** `pathways/tools/assemble-rank-v3.mjs:24–29`.

Assembly checks that two generated artifacts repeat the family-review hash and that each materialized record matches a hash stored in the generated materialization report. It does **not** replay the reviewed patches or compare these artifacts to the materializer's guarded reconstruction. `addFile()` hashes both artifacts only afterward.

A schema-valid change to a materialized claim's canonical `study`, followed by changing its `report.recordDecisions[].recordSha256`, passes these checks with the family-review bytes unchanged. The in-memory probe confirmed all relevant comparisons and strict source/schema validation pass while the record differs from the reviewed reconstruction.

This does not bypass the separate final119-record global signoff, but it undermines the claim that the draft faithfully materializes independent family decisions.

**Recommendation:** extract an importable guarded reconstruction/check API; assembly must compare the entire records output **and report** to that reconstruction. Add a negative test changing a record plus its report hash without an authorized reviewer patch. Do not merely refresh fingerprints.

### E01-02 · HIGH — hidden text satisfies the browser's visible-quote assertion

**Files:** `pathways/tools/test-rank-v3-browser.mjs:50,65`; `akathisia-rank.html:168`.

The original UI places all quotes inside a closed `<details class="evidence cluster">`. The browser snapshot reads `.top-driver.textContent`, which includes collapsed descendants, and then asserts the quote is present. Thus it passes without demonstrating an actual visible quote. The pure helper probe confirmed the first quote appears after the closed-details opening.

**Recommendation:** put an escaped representative quote preview outside collapsed details; keep complete traces inside. Assert the preview's rendered `innerText` and layout visibility, not ancestor `textContent`, in the90 views. Open details separately and verify rendered source text/grade/citations and lazy context/excluded-provenance panels. Parent already acknowledged this finding; no child code edits were made.

### E01-03 · MEDIUM — browser cleanup can be misreported and does not gate success

**File:** `pathways/tools/test-rank-v3-browser.mjs:97–107`.

After synchronous `taskkill`, `browserStopped` immediately reads `child.exitCode`, although child exit delivery is asynchronous. No forced-kill result is checked and no confirmed-exit wait follows it. Profile removal failure is recorded, but `report.status` can remain `passed` and the command can still exit successfully.

**Recommendation:** create exit/close tracking before shutdown; check forced-kill results and await confirmed exit. Compute final cleanup flags afterward. A surviving browser or unremoved private profile should produce a failed/cleanup-failed report and nonzero exit. Test graceful and forced/error paths. This is a control-flow audit, not an exercised browser-cleanup claim.

### E01-04 · MEDIUM — write-approval and rollback acceptance tests do not exercise their named guards

**File:** `pathways/tools/test-rank-v3-build.mjs:68,111`.

The test named “write authorization” only checks hash format and an equality; it never invokes `writeBuild`. Its sole invocation elsewhere removes a record, exercising coverage rejection before output staging. Missing/wrong approval, stale accepted inputs, mutated API results and commit/rollback I/O failures are not directly tested.

**Recommendation:** after scientific acceptance, use disposable roots to reject absent/wrong approval, changed reviews/ledgers/reconciled bytes and mutated data/audit/beforeAfter. Inject staging/second-rename failures and assert all three prior outputs survive ordinary errors; test retained recovery backups after rollback failure. Never mutate live root outputs as fixtures.

The implementation itself does contain exact approval, rebuild/recompare and ordinary-I/O rollback guards; this finding is missing negative regression coverage, not a demonstrated implementation failure.

### E01-05 · MEDIUM — family helper can leave a partial pair

**File:** `pathways/tools/materialize-rank-v3-family.mjs:41–46`.

`writeNew()` stages and commits one file at a time. `-records.json` is committed before the `-materialization.json` destination is checked/written. If the second destination exists or its write/rename fails, the first remains committed, and a normal retry refuses it. `--check` compares only records, not the matching report.

**Recommendation:** preflight both paths, serialize and stage both exclusively before commit, then use ordinary-I/O rollback or one immutable bundle/commit marker. Check the report too. Preserve/version existing artifacts rather than silently overwriting them.

### E01-06 · MEDIUM — served-build identity check uses timestamp, not exact accepted output

**File:** `pathways/tools/test-rank-v3-browser.mjs:104`.

The alleged stale/different-build check compares only `version` and `generated`. Different payloads can share the builder's explicitly supported fixed `--generated` timestamp. The rest of the UI count assertions then use that served payload as their oracle. A wrong-root/stale v3 server with that timestamp is not excluded.

**Recommendation:** read-only pin the approved local final script bytes, `reconciledSha256` and local HTML before browser launch. Compare HTTP-fetched bytes and browser payload to that expected artifact, not just each other. Record the actual project-root/8765 target. Never start a replacement server, and never target DSH3080. Keep UI consistency distinct from scientific/source validation.

### E01-07 · LOW — selected citation labels contradict original indices

**File:** `akathisia-rank.html:103,133–145`.

Selected citations are reduced to a new array and rendered with new zero-based indices. A claim selecting original citation5 can show “Selected original citation indices:5” followed by citation `[0]`. The full original list and metadata survive; this is a display ambiguity, not lost data.

**Recommendation:** carry original indices into selected-list rendering, or omit numeric labels there. Add `[2,5]` and null-ID fixtures.

### E01-08 · LOW — skip navigation resets the selected evidence view

**File:** `akathisia-rank.html:15,184,246–247`.

The skip link's `#rankPanel` is processed by the view-hash handler. `readHash()` first resets all dimensions, fails to recognize the fragment as a state, and `syncHash(true)` replaces it. The pure probe changed withdrawal/animal/all/harm to acute/human/direct/benefit. Browser scenarios do not exercise the skip link or actual history back/forward traversal.

**Recommendation:** focus/scroll without changing the view hash, or distinguish non-view fragments before resetting dimensions. Test keyboard skip, malformed/unknown hashes and real back/forward navigation, preserving selected dimensions.

## Safeguards confirmed in source / permitted probes

- Exact corpus, raw-item, graph-file and zero-row coverage; original/packet/reading-view/backup hashes; final exact-record canonical hash signoff. Accepted ledger records reference original reviews without needing a circular ledger self-hash.
- Historical first-pass cross-field mistakes are preserved/disclosed, while final default validation is strict. No legacy-weight invariance or automatic state normalization was used.
- Same-study one-hop factual timing supports genuinely observed target/background/opposite anchors without giving them numeric support. Tests reject inferred anchors, chains/cycles, different studies and absent own endpoints. Guards are necessary vetoes, not scientific classifiers.
- Full raw objects, citations, graph IDs/paths, source grades and contexts remain traceable; grade/status are metadata, not weights/gates. Identical uncapped direct/all grouping retains complete members/sources and true maxima.
- Final `writeBuild()` binds explicit approval to reconciled bytes, revalidates/recompares, stages outputs and implements ordinary-I/O rollback. The disclosed three-file crash-atomicity limitation is appropriate.
- Preview defaults to actual project root on loopback **8765**, not DSH **3080**. CDP harness targets installed Chrome/Edge with private profile and explicitly loops **90** combinations. UI intentionally refuses legacyv2 data rather than falling back.

## Limits and next gate

No reconciled file/final accepted119 ledger existed during probes, and no final data was built. No scientific classifications or originals were edited; no external publication research was performed. Required source files were fully read, but this audit is **not** a fresh scientific rereview of all source publications or final family decisions.

Parent should apply/adjudicate engineering fixes, finish scientific global review and exact-record accepted ledger, then run final fail-closed build checks and the **actual served8765 page in installed Chrome/Edge**, including all90 views, visible source details, empty/unknown/search/hash/history cases and confirmed private-profile cleanup. No acceptance or clinical-validity claim is made here.
