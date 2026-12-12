#!/usr/bin/env python
"""P6 report renderer (mechmap HANDOFF-2026-10-12b T5).

Regenerates runs/P6/REPORT.md from runs/P6/counts.json and runs/P6/overlap.json.
Every number in the document is produced here from those artifacts (COMMON RULES
rule 8); the fixed prose section carries no typed statistical numbers and no
comparator content (brief section 0 rule 8).

Usage:
    py -B runs/P6/render_report.py            # (re)write REPORT.md
    py -B runs/P6/render_report.py --check    # exit 1 when the file is stale
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LABS = ("lab", "cleanslate")
LABELS = ("MENTIONED_SAME_SIGN", "MENTIONED_OPPOSITE_SIGN", "MENTIONED_UNSIGNED", "NOT_MENTIONED")

PROSE = """## What the comparison shows, and what it does not

The two named reports were read under the maintainer's P6-ACCESS grant, after the seal had been verified; the paths read are recorded in the unseal record. The comparison is descriptive: it reports where the comparator and the registered run P5o overlap and diverge, using ids, labels and counts. It scores nothing and ranks nothing.

Standing and disclosures: the comparator's independence is partial, as `registry/sealed.json`'s `standing` field describes it — OpenEvidence was load-bearing in both labs and also informed this program's design, the labs and this program draw on the same model families and literature, and cleanslate's seed list came from a sister project's retrieval. The 2026-10-06 exposure of the orchestration session stands unchanged in `registry/sealed-exposures.json`. Agreement is not evidence. Divergence is not a refutation. Neither side is ground truth.

Claim-level descriptions of the comparator reports stay in the private claim lists, outside every repo (content firewall, brief §0 rule 8).

Where the substance lives: the private claim lists (path in `registry/unseal-2026-10-12.json` and in the worker's final report) hold the claim-level comparison; the comparator-only entity names stay private, with their counts in the tables above; `runs/P6/overlap.json` carries every candidate row, including the unmentioned ones.
"""


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def build(counts, overlap):
    L = []
    L.append("# P6 — the comparator comparison (P6-COMPARISON)")
    L.append("")
    L.append("<!-- BEGIN GENERATED (runs/P6/render_report.py from runs/P6/counts.json + runs/P6/overlap.json) -->")
    L.append("")
    L.append("Seal: verified OK before any file was opened (`runs/P6/seal-verify.json`; `registry/unseal-2026-10-12.json`).")
    L.append("")
    L.append("### Claims and entity mentions (private claim lists, measured here)")
    L.append("")
    m = counts["entity_mentions"]
    L.append(md_table(
        ["measure", "lab", "cleanslate"],
        [
            ["claims", counts["claims"]["lab"], counts["claims"]["cleanslate"]],
            ["claims with a mapped entity", counts["claims_with_mapped_entity"]["lab"], counts["claims_with_mapped_entity"]["cleanslate"]],
            ["claims with only unmapped entities", counts["claims_only_unmapped_entities"]["lab"], counts["claims_only_unmapped_entities"]["cleanslate"]],
            ["entity mentions, total", m["lab"]["total"], m["cleanslate"]["total"]],
            ["entity mentions, mapped EXACT", m["lab"]["mapped_exact"], m["cleanslate"]["mapped_exact"]],
            ["entity mentions, mapped RELATED", m["lab"]["mapped_related"], m["cleanslate"]["mapped_related"]],
            ["entity mentions, unmapped", m["lab"]["unmapped"], m["cleanslate"]["unmapped"]],
        ],
    ))
    L.append("")
    co = counts["comparator_only_entities"]
    L.append("COMPARATOR_ONLY entities (names stay private): lab %d, cleanslate %d, union %d." % (co["lab"], co["cleanslate"], co["union"]))
    L.append("")
    L.append("### P5o candidates under ALL_M1 — overlap labels")
    L.append("")
    cl = counts["candidate_labels"]["ALL_M1"]
    L.append(md_table(
        ["label", "lab", "cleanslate"],
        [[lab_label, cl["lab"][lab_label], cl["cleanslate"][lab_label]] for lab_label in LABELS]
        + [
            ["candidates in the mapping set", cl["candidates"], ""],
            ["candidates mentioned by either lab", cl["candidates_mentioned_by_either_lab"], ""],
            ["candidates with mixed same/opposite signs in a lab", cl["candidates_with_mixed_signs_in_a_lab"], ""],
        ],
    ))
    L.append("")
    L.append("Every candidate's P5o standing is null (shortlist answer NO_CANDIDATE); the failure reasons are copied from `runs/P5O/shortlist.json`. Rows below: the candidates mentioned by either lab (the full %d-row table is `runs/P6/overlap.json`)." % cl["candidates"])
    L.append("")
    cands = overlap["candidates"]["ALL_M1"]
    rows = []
    for cid in sorted(cands):
        r = cands[cid]
        if r["lab"]["mentions"] == 0 and r["cleanslate"]["mentions"] == 0:
            continue
        rows.append([
            cid,
            "%s (%d/%d/%d)" % (r["lab"]["label"], r["lab"]["sr_same"], r["lab"]["sr_opposite"], r["lab"]["sr_unsigned"]),
            "%s (%d/%d/%d)" % (r["cleanslate"]["label"], r["cleanslate"]["sr_same"], r["cleanslate"]["sr_opposite"], r["cleanslate"]["sr_unsigned"]),
            ", ".join(r["p5o"]["failing"]) or "-",
        ])
    L.append(md_table(["candidate id", "lab (same/opposite/unsigned)", "cleanslate (same/opposite/unsigned)", "P5o failure reasons"], rows))
    L.append("")
    L.append("### V-B reference links — asserted or not")
    L.append("")
    L.append(md_table(["link", "lab", "cleanslate"], [[vid, v["lab"], v["cleanslate"]] for vid, v in overlap["vb_links"].items()]))
    L.append("")
    L.append("### Registered pilot chains (PILOT-SYNTHESIS-2026-10-08.md, EXPLORATORY)")
    L.append("")
    L.append(md_table(["chain", "as registered", "lab", "cleanslate"], [[cid, v["title"], v["lab"], v["cleanslate"]] for cid, v in overlap["chains"].items()]))
    L.append("")
    L.append("### Gap-register categories (runs/P5O/gaps.json)")
    L.append("")
    L.append(md_table(
        ["category", "lab", "cleanslate"],
        [[cat, "%s (%d claims)" % (v["lab"]["verdict"], v["lab"]["claims"]), "%s (%d claims)" % (v["cleanslate"]["verdict"], v["cleanslate"]["claims"])] for cat, v in overlap["gap_categories"].items()],
    ))
    L.append("")
    L.append("<!-- END GENERATED -->")
    L.append("")
    L.append(PROSE.rstrip())
    L.append("")
    return "\n".join(L)


def main():
    check = "--check" in sys.argv
    counts = json.load(open(os.path.join(HERE, "counts.json"), encoding="utf-8"))
    overlap = json.load(open(os.path.join(HERE, "overlap.json"), encoding="utf-8"))
    doc = build(counts, overlap)
    path = os.path.join(HERE, "REPORT.md")
    if check:
        with open(path, "rb") as f:
            disk = f.read().decode("utf-8")
        if disk != doc:
            print("STALE: REPORT.md differs from a fresh render")
            return 1
        print("OK: REPORT.md regenerates byte-identically")
        return 0
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    print("wrote %s (%d bytes)" % (path, len(doc.encode("utf-8"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())