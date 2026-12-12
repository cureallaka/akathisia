# Target-browser data oddities — curation pass (2026-10-16, zero OpenEvidence asks)

**Scope:** read-only investigation of the three data oddities the target-browser build session flagged
(`SESSION-REPORT-2026-10-16.md` §4, "Recorded data oddities (on the page, not fixed away)"). This pass
pins each oddity to exact record/node/edge ids, re-derives its mechanism from the builder, and measures
consumer impact across the derived artifacts. **No banked record, graph, rating, citation file or builder
behavior was changed.** Scratch tracers used for the measurement were removed after the run; every number
below is re-derivable with the commands noted.

---

## Oddity 1 — a DRD3 accession inside DRD2's xref union

**Where it shows:** `targets.html` → group `protein|UNIPROT:P14416` ("Dopamine D2 receptor (DRD2)", 18
compounds) carries `"xrefs":{"UNIPROT":["P14416","P35462"],"HGNC":["3023","DRD2"],"GTOPDB":["215"]}` —
P35462 is **DRD3**, and "DRD2" in the HGNC list is a **gene symbol**, not the HGNC number (3023).

**Root cause (two independent contributors, both legitimate graph content):**

1. `pathways/graphs2/tesof.json` node `pn_d2d3r` — *"Striatal dopamine D2/D3 receptor
   (availability/expression)"*, kind `target_protein`, `primary_id: UniProt:P14416`,
   `xrefs: {"D3R": "UniProt:P35462"}` (t2-patched node; notes: chronic tesofensine lowers striatal
   D2/D3R availability). Snow modeled one **combined D2/D3 node**; the merge rule (kind family + first
   normalized CURIE) files it under DRD2, and the group's xref union then also carries the D3 accession.
   The accession is not wrong — the node genuinely spans both receptors.
2. `pathways/graphs2/mk677.json` node `pn_d2r` — *"Dopamine D2 receptor (DRD2)"*,
   `primary_id: UniProt:P14416`, `xrefs: {"gene": "HGNC:DRD2"}` (an ad-hoc xref key holding an
   HGNC-**symbol** CURIE). It merges into the same group and donates `HGNC:DRD2` → union entry "DRD2"
   next to the number 3023.

**How general is it:** 38 of the 978 merged groups carry more than one distinct UniProt accession in
their member union — mostly dual-entity nodes merged under their first CURIE (DRD2+DRD3 here; the
mutual MAPK1/MAPK3 "ERK1/2" pairs P21397↔P27338; GRIN2B Q13224 whose union also carries Q05586 from a
GluN1/GluN2B node). Separately, across the 1,320 target-ish node instances carrying an HGNC xref value,
the value shapes split **619 prefixed numbers** ("HGNC:3023" — normalize fine), **669 bare symbols**
("SLC6A4" — no colon, so `normCurie` drops them; those nodes keep their identity via `primary_id` or
stay label-only, exactly the "ad-hoc xref shapes fall to label-only" behavior the build session
recorded), and **34 non-CURIE descriptors** ("MAPK1/MAPK3", "EIF2B1-EIF2B5 complex…" — dropped).

**Consumer impact:** display/search only (`srch` already contains every member label and id, so search
is unaffected). No join key, roll-up, EPS bucket, dashboard matrix or MPR feature reads the group's
xref-union *display*; joins elsewhere key on per-node CURIEs, where the D3 accession is correctly
attributed to the node that carries it. Risk is limited to a consumer that keys on the union instead of
the merge key.

**Decision: leave as-is (documented).** The alternatives — a `mixed`/`xref_note` annotation on such
groups, or per-node xref hygiene — change derived schema surface or banked records and are maintainer calls.
If the maintainer ever wants it, the surgical fix is a builder-level annotation listing union accessions that
came from multi-entity nodes, not a data patch.

## Oddity 2 — the `superseded_by_p9_p10` edge type (hp3)

**Where:** `pathways/graphs2/hp3.json` edge `e21` (`n_chop → n_dystrophic`) carries
`"type": "superseded_by_p9_p10"` — not a token of the closed edge-type vocabulary — and
`"_retracted": {turn: "t4", …}`.

**Root cause (fully provenanced, not a defect to repair):** the t2 audit patch set `e21.type` to that
placeholder to mark "superseded by the p9/p10 apoptosis chain"; the t4 finalize pass then retracted the
whole edge because the explicit intermediate made the shortcut redundant — with the reason on record
quoting the invalid placeholder. The banked trail (`_rev` t2 → `_retracted` t4, same citation) is the
correction history working as designed; the type string is what the t2 patch actually wrote.

**Consumer impact:** cosmetic. The viewer and target browser render retracted edges struck-through
(`ret:1`); the string can also appear in the viewer's "Visible edges (CSV)" export when retracted edges
are visible. No scorer consumes edge `type` text.

**Decision: leave as-is (documented).** A "type hygiene" patch (setting a vocabulary-valid type on an
already-retracted edge) would rewrite banked bytes for zero semantic gain; that is a maintainer call, not
a curation default.

## Oddity 3 — the GRIN1 group's generic display label

**Where:** `targets.html` → group `protein|UNIPROT:Q05586` (GRIN1 as anchored by GtoPdb/HGNC 4584;
23 compounds, 60 edges) displays the label **"NMDA glutamate receptor (excitotoxicity)"** — a
functional phrasing from one member node — instead of a bare receptor name.

**Root cause (re-derived from the builder, not inspected by eye):** `build-targets.mjs` picks each
group's display label with `topFreq(labels)` = highest count, tie-break `localeCompare` ascending. The
Q05586 group's 23 member instances carry **23 distinct labels, every one count 1** (from "NMDA
receptor (GluN1/GluN2) + L-type Ca2+ channel" to "NMDAR GluN1 subunit (GRIN1)") — a total tie, so the
lexicographically smallest wins, which happens to be the tz650 `pn_nmdar` excitotoxicity phrasing
(`pathways/graphs2/tz650.json` node `pn_nmdar`, `primary_id: UniProt:Q05586`, notes: "DMS protects
dopaminergic neurons from NMDA excitotoxicity more potently than selegiline"). This is a **display
tie-break artifact**, not a merge error: the group's identity (kind family + CURIE) is correct, HGNC
4584/GtoPdb 455 are the right anchors, and search is unaffected (all 23 labels are in `srch`).

**How general:** 195 of 978 groups are all-tied the same way (every member label count 1). Re-running
label selection with a "frequency, then shortest, then locale" tie-break would change the display label
of **103 groups** — mostly for the better ("Tryptophan hydroxylase" instead of "5-HT synthesis
(tryptophan hydroxylase step)"; "P-glycoprotein (ABCB1)"; "PLCγ"), occasionally imperfectly ("AMPA
receptor (GluA1)" for a 7-member group). Measured with a scratch tracer over `graphs2`; numbers
re-derivable.

**Consumer impact:** the target browser's group list and the group header only. Condition roll-up, the
dashboard matrix, EPS buckets and MPR features match **graph node labels**, never the group display
label — unaffected.

**Decision: leave as-is (documented); the tie-break change is a maintainer decision.** It is a safe,
deterministic builder change, but it reshuffles 103 display labels in a shipped artifact, so it should
not ride along silently. Recorded here with the exact numbers so the maintainer can approve or drop it in
one line.

## Related pointer — the MPR lane's cited sources are superseded snapshots

The mechanistic-prior rank (`akathisia-mpr.html`, `pathways/rank/mpr/RULES.md`) reads, as frozen
read-only engines' sources, `SEALED-mechmap-comparator-2026-10-04/cleanslate/REPORT-v8.md` and
`.../lab/REPORT-v3-39.md`. Per that workspace's own metadata (`akathisia-dual-lab-run-metadata.md`)
and `thought-experiments/cross-arm-reconciliation.md` (2026-10-15), the **accepted live deliverables**
are `lab/deliverable/REPORT.md` (**v3.40**, "FULLY ACCEPTED" 2026-10-04; v3-39 is its last fully-gated
prior) and `cleanslate/deliverable/REPORT.md` (**v11**; the v8 archive slot holds superseded v10 text,
content unchanged by the 10-04 header-label fix). The MPR's RULES are frozen and deterministic; whether
to re-extract engine inputs from v3.40/v11 is a maintainer decision (v3.40 carries non-fatal revision
points; v11's delta is the header label). Documented here so the version drift is visible, not silently
repaired.

---

## What this pass changed

Nothing banked, nothing derived. Deliverables: this document, plus the handoff-closure and
consumer-note records in the session report addendum. Scratch tracers (`tmp-oddity-trace.mjs`,
`tmp-oddity-quant.mjs`, `tmp-hgnc-shapes.mjs`, `tmp-backup-delta.mjs`, `tmp-live-delta.mjs`) were
session-local and were deleted after the run; their outputs are summarized above.

*HYPOTHESIS LANE — mechanism research only; not evidence; not treatment guidance.*

## Erratum — Opus audit, 2026-10-16 (appended)

- **l.33**: P21397 / P27338 are the MAO-A / MAO-B pair; the ERK1/2 pair is P28482 / P27361.
- **l.34**: HGNC xref shapes are 1,339 nodes (622 prefixed numbers, 683 bare symbols, 34 other).
- **l.106–107**: the sealed reports sit under `deliverable/`:
  `SEALED-mechmap-comparator-2026-10-04/cleanslate/deliverable/REPORT-v8.md` and `.../lab/deliverable/REPORT-v3-39.md`.
- **l.108**: the reconciliation file is `thought-experiments/docs/cross-arm-reconciliation.md`.
- l.4 is right: the oddities come from the target-browser build in the session report's **§4**; the
  session report's l.376 wrongly says "Addendum 4" (a different section).
See `../AUDIT-2026-10-16.md`.
