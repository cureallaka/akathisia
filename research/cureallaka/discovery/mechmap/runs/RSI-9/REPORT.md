# Mechanism Map RSI-9 — report

Cycle RSI-9 (`../../HANDOFF-2026-10-19b.md`; loop decisions D-046, D-054). Every number is in the block below, the
standard output of `py -B discovery/mechmap/tools/rsi9_labels.py --check`, pasted by script and not typed. This prose
types no number.

**Scope: one label repair, no statement changed.** `../../store/rsi9/` is store/rsi8b with a single ontology term,
UBERON:0000955, given the kind REGION and its UBERON name, `brain`. The label of each VARIABLE entity placed in that term
is rebuilt by the store's own label rule, so "DRD2 expression in UBERON:0000955" now reads "DRD2 expression in brain".
`statements-b.jsonl` is store/rsi8b's, byte-identical. The statements that touch the term hold it as an id only (in
`context.region` and `object.id`) and carry no label, so none of them needs a change. Every other entity line is
byte-identical. Nothing else in the store was examined or changed.

**How.** `../../tools/rsi9_labels.py` reads the UBERON release that RSI-3 cached (`work/cache/rsi3/..._uberon-basic.obo`,
gitignored) with its own parser, which reads only `[Term]` stanzas and only their `id:` and `name:` lines. A single name
is taken from the file. The label rule is the one in `tools/r3b_store.py` and `tools/r3_store.py`, read to confirm it and
never imported. Before the swap the tool checks that the rule reproduces each repaired label exactly as it stood in
store/rsi8b, with the raw id standing in for the missing place label as r3b_store's `lab()` does. That fallback is how
the labels came to embed the raw id. The tool stops if the statements differ at all, or if the entity lines that differ
are not the term and its variables. `--check` rebuilds in memory and exits 1 on any difference. `manifest.json` records
each input's sha256, the label source and the rule. The label source entry gives the file's sha256, `final_url`,
release and fetch date, and the CC BY 3.0 attribution that `registry/licences-v7.json` asks for. No model call, no
network (an audit hook refuses sockets), $0.

**Consistency.** Two checks are reported, not gated (the `info` line). The rule reproduces every other VARIABLE label
in the store. Every other UBERON label in the store equals the name the same file gives that id. So the repaired label
comes from the source that the store's other region labels already match.

**What it leaves.** The brief's residual metric covers entity labels still null or still embedding a raw `UBERON:` or
`CL:` id. The block's `labels null or embedding` line gives that count before (store/rsi8b) and after (store/rsi9),
followed by the ids still affected after the repair. That list is empty. RSI-9 ran no precision check: M5 can now read
the label but has not been run on store/rsi9. No builder changed. RSI-9 did not examine why the term had no label (the
brief: label-less since r3d), nor whether a rebuild by an earlier builder would lose it again. The cache's meta has no
fetch-time field, so the manifest states the basis of the fetch date (Brief correction C2). The brief's count of the
store's other UBERON ids was corrected (C1); the ruling, kind REGION, stands. The store is inert and unwired, and
adoption is the orchestrator's decision. Not tagged, not pushed.

Recheck: run `py -B discovery/mechmap/tools/rsi9_labels.py --check` and compare its output with the block.

```text
statements: lines 2125 differing 0 (must 0); touching UBERON:0000955 17 {"context.region": 17, "object.id": 17}
entities: lines 797 differing 13 (must 13) {"REGION": 1, "VARIABLE": 12}
  line 18 UBERON:0000955: {"kind": null, "label": null} -> {"kind": "REGION", "label": "brain"}
  line 543 var:fam:FPLX:G_beta|UBERON:0000955|expression: {"label": "G_beta expression in UBERON:0000955"} -> {"label": "G_beta expression in brain"}
  line 544 var:fam:FPLX:G_i_alpha|UBERON:0000955|expression: {"label": "G_i_alpha expression in UBERON:0000955"} -> {"label": "G_i_alpha expression in brain"}
  line 545 var:fam:FPLX:G_q_alpha|UBERON:0000955|expression: {"label": "G_q_alpha expression in UBERON:0000955"} -> {"label": "G_q_alpha expression in brain"}
  line 546 var:fam:FPLX:G_s_alpha|UBERON:0000955|expression: {"label": "G_s_alpha expression in UBERON:0000955"} -> {"label": "G_s_alpha expression in brain"}
  line 552 var:fam:FPLX:PKA|UBERON:0000955|activity: {"label": "PKA activity in UBERON:0000955"} -> {"label": "PKA activity in brain"}
  line 595 var:uniprot:P07101|UBERON:0000955|expression: {"label": "TH expression in UBERON:0000955"} -> {"label": "TH expression in brain"}
  line 608 var:uniprot:P14416|UBERON:0000955|activity: {"label": "DRD2 activity in UBERON:0000955"} -> {"label": "DRD2 activity in brain"}
  line 609 var:uniprot:P14416|UBERON:0000955|density: {"label": "DRD2 density in UBERON:0000955"} -> {"label": "DRD2 density in brain"}
  line 610 var:uniprot:P14416|UBERON:0000955|expression: {"label": "DRD2 expression in UBERON:0000955"} -> {"label": "DRD2 expression in brain"}
  line 652 var:uniprot:P21728|UBERON:0000955|expression: {"label": "DRD1 expression in UBERON:0000955"} -> {"label": "DRD1 expression in brain"}
  line 664 var:uniprot:P21918|UBERON:0000955|expression: {"label": "DRD5 expression in UBERON:0000955"} -> {"label": "DRD5 expression in brain"}
  line 690 var:uniprot:P35462|UBERON:0000955|expression: {"label": "DRD3 expression in UBERON:0000955"} -> {"label": "DRD3 expression in brain"}
labels null or embedding a raw UBERON:/CL: id: rsi8b 13 rsi9 0 []
info: rule reproduces 399 of 399 other VARIABLE labels; other UBERON labels equal to obo 60 of 60
rsi9_labels --check: identical
```
