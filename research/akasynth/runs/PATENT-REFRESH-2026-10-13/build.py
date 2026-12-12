"""One-off build for the 2026-10-13 patent refresh. Deterministic; reads only registry output.

  python -I runs/PATENT-REFRESH-2026-10-13/build.py

Inputs:  sources/patents-refresh-2026-10-13.list, sources/patents-registry-2026-10-13.json,
         sources/patents.json (the 2026-08-29 nodes).
Outputs: sources/patents.json (existing nodes gain a `registry` block; new akathisia nodes appended),
         sources/patents-targets.json (DBH / ADCY5 lookups), runs/PATENT-REFRESH-2026-10-13/buckets.json.

Rules (also in docs/CURATION-LOG.md):
  1. Group the new numbers by Google Patents family ID. A group whose family ID already belongs to
     an existing node is attached to that node as equivalents; it never becomes a second node.
  2. A group enters patents.json if the word akathisia appears anywhere in a member's claims,
     abstract or description. Its akathisia_role is the mechanical label from the text.
  3. Otherwise it enters patents-targets.json if DBH or ADCY5 appears in a member's title,
     abstract or independent claims, counting only mentions that are not items in an isoform list
     ("ADCY1, ADCY2, ... ADCY10").
  4. Otherwise it is excluded and listed in buckets.json with the reason.
"""
import json, os, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
P = lambda *a: os.path.join(ROOT, *a)
DAY = "2026-10-13"
ORIGIN = "number surfaced by a PatSnap Eureka answer to an owner query, 2026-10-13; every field below is from the Google Patents page"


def read_sections(path):
    sec, out = None, {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line.startswith("# ") and not line.startswith("# Patent") and not line.startswith("# Numbers") and not line.startswith("# Only"):
            sec = line[2:]
            out.setdefault(sec, [])
        elif line and not line.startswith("#"):
            out[sec].append(line)
    return out


def rank(r):
    pn = r["pn"]
    granted = bool(re.search(r"(B\d?|C)$", pn))
    office = {"US": 0, "EP": 1, "WO": 2}.get(pn[:2], 3)
    en_original = (r["claims_text"]["lang"] or "").upper() == "EN" and not r["claims_text"]["translated_from"]
    matchable = pn[:2] in ("WO", "US", "EP", "CA", "JP", "CN")  # the offices tools/apply-refs.mjs can normalize
    return (not en_original, r["text_available"]["claims"] == 0, not matchable, not granted, office, pn)


def aka_label(members):
    best = None
    for r in members:
        for c in r["akathisia"]["claims"]:
            kind = "dependent" if c["dependent"] else "independent"
            cand = (0 if kind == "independent" else 1, r["pn"], c["num"], kind)
            best = min(best, cand) if best else cand
    if best:
        return f"claimed: {best[3]} claim {best[2]} of {best[1]}"
    d = max(members, key=lambda r: r["akathisia"]["description_hits"] + r["akathisia"]["abstract_hits"])
    n = d["akathisia"]["description_hits"] + d["akathisia"]["abstract_hits"]
    return f"described only: {n} mention(s) in {d['pn']} abstract/description; no claim names akathisia"


def dump(path, obj):
    """The 2026-08-29 house style: top-level keys indented, one node per line."""
    head = {k: v for k, v in obj.items() if k != "nodes"}
    lines = ["{"] + [f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},' for k, v in head.items()]
    lines.append('  "nodes": [')
    rows = ["    { " + json.dumps(n, ensure_ascii=False, separators=(", ", ": "))[1:-1] + " }" for n in obj["nodes"]]
    lines.append(",\n".join(rows))
    lines += ["  ]", "}"]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def year(s):
    return int(s[:4]) if s else None


def node_from(group, extra):
    rep = sorted(group, key=rank)[0]
    snips = [s for r in group for s in r["akathisia"]["description_snippets"]][:3]
    claim_quotes = [{"pn": r["pn"], **c} for r in group for c in r["akathisia"]["claims"]][:3]
    n = {
        "pn": rep["pn"],
        "equivalents": sorted(r["pn"] for r in group if r["pn"] != rep["pn"]),
        "assignee": "; ".join(rep["assignees"]) or None,
        "inventor": "; ".join(rep["inventors"]) or None,
        "filed": year(rep["filing_date"]),
        "priority": year(rep["priority_date"]),
        "status": rep["ifi_status"],
        "anticipated_expiration": rep["anticipated_expiration"],
        "title": rep["title"],
        "claim1": rep["claim1"],
        **extra,
        "origin": ORIGIN,
        "registry": {"checked": DAY, "family_id": rep["family_id"], "url": rep["url"]},
    }
    if claim_quotes:
        n["akathisia_claims"] = claim_quotes
    if snips:
        n["akathisia_description_snippets"] = snips
    psn = [s for r in group for s in r["akathisia"]["persistence_snippets"]][:3]
    if psn:
        n["akathisia_persistence_snippets"] = psn
    return n


def main():
    sections = read_sections(P("sources", "patents-refresh-2026-10-13.list"))
    reg = json.load(open(P("sources", "patents-registry-2026-10-13.json"), encoding="utf-8"))
    by_pn = {r["pn"]: r for r in reg["records"]}
    pj = json.load(open(P("sources", "patents.json"), encoding="utf-8"))
    existing = [n for n in pj["nodes"] if n.get("origin") != ORIGIN]  # idempotent re-run
    for n in existing:
        n.pop("equivalents_added", None)
    old_pns = {n["pn"] for n in existing}

    # Existing nodes: add the registry block, never touch the 2026-08-29 fields.
    fam_to_existing = {}
    for n in existing:
        r = by_pn.get(n["pn"])
        if not r:
            n["registry"] = {"checked": DAY, "found": False}
            continue
        ac = r["akathisia"]["claims"]
        n["registry"] = {
            "checked": DAY,
            "url": r["url"],
            "title": r["title"],
            "status": r["ifi_status"],
            "anticipated_expiration": r["anticipated_expiration"],
            "family_id": r["family_id"],
            "claims_text": r["text_available"]["claims"] > 0,
            "akathisia_in_claims": ("independent" if any(not c["dependent"] for c in ac) else "dependent") if ac else ("none" if r["text_available"]["claims"] else "no claims text"),
            "akathisia_claim_nums": [c["num"] for c in ac],
            "akathisia_description_hits": r["akathisia"]["description_hits"] + r["akathisia"]["abstract_hits"],
        }
        tr = r["claims_text"]["translated_from"] or r["description_text"]["translated_from"]
        if tr:
            n["registry"]["text_note"] = f"English text is Google's machine translation from {tr}; a zero count is weak"
        if r["family_id"]:
            fam_to_existing.setdefault(r["family_id"], n)

    buckets = {"akathisia_nodes": [], "attached_to_existing": [], "targets": [], "excluded": [], "missing": reg["missing"]}
    new_nodes, target_nodes = [], []
    for sec, pns in sections.items():
        if sec.startswith("Existing"):
            continue
        groups = {}
        for pn in pns:
            r = by_pn.get(pn)
            if r:
                groups.setdefault(r["family_id"] or pn, []).append(r)
        for fid, group in groups.items():
            members = [r["pn"] for r in group]
            aka = any(r["akathisia"]["claims"] or r["akathisia"]["description_hits"] or r["akathisia"]["abstract_hits"] for r in group)
            tgt = sorted({k for r in group for k, t in r["targets"].items() if t["title"] or t["abstract"] or t["independent_claims"]})
            has_text = any(r["text_available"]["claims"] or r["text_available"]["description"] for r in group)
            if fid in fam_to_existing:
                host = fam_to_existing[fid]
                host.setdefault("equivalents_added", []).extend(m for m in members if m not in old_pns)
                buckets["attached_to_existing"].append({"family_id": fid, "members": members, "attached_to": host["pn"]})
            elif aka:
                node = node_from(group, {"akathisia_role": aka_label(group), "query": sec})
                if tgt:
                    node["targets"] = tgt
                new_nodes.append(node)
                buckets["akathisia_nodes"].append({"family_id": fid, "members": members, "pn": node["pn"], "akathisia_role": node["akathisia_role"]})
            elif tgt:
                node = node_from(group, {"targets": tgt, "akathisia_role": "none: the word akathisia appears nowhere in the fetched text", "query": sec})
                target_nodes.append(node)
                buckets["targets"].append({"family_id": fid, "members": members, "pn": node["pn"], "targets": tgt})
            else:
                why = "no fetched text" if not has_text else "akathisia absent; DBH/ADCY5 not in the title, abstract or an independent claim (isoform-list items excluded)"
                buckets["excluded"].append({"family_id": fid, "members": members, "query": sec, "reason": why,
                                            "titles": sorted({r["title"] for r in group})})

    pj["refreshed"] = DAY
    pj["refresh_note"] = ("2026-10-13 refresh (docs/CURATION-LOG.md): every node now carries a `registry` block read from "
                          "Google Patents by tools/patent-registry.py; nodes with origin set were added that day. The "
                          "2026-08-29 fields (mechanism, compound, akathisia_role) are the original landscape-run wording "
                          "and are kept as written; where they disagree with `registry`, the registry block is the patent text.")
    pj["nodes"] = existing + new_nodes
    dump(P("sources", "patents.json"), pj)
    tj = {
        "note": ("Target-indexed patent lookups for DBH and ADCY5, the two targets the maintainer asked about on 2026-10-13. "
                 "These are NOT akathisia patents: none of them uses the word. They record which chemical matter and "
                 "which owners exist for each target. T5 at most, sponsor-conflicted, never evidence of anything about akathisia."),
        "generated": DAY,
        "rule": "family enters if DBH or ADCY5 is in a member's title, abstract or independent claims (isoform-list mentions do not count) and akathisia appears nowhere in its text",
        "nodes": target_nodes,
    }
    dump(P("sources", "patents-targets.json"), tj)
    with open(P("runs", "PATENT-REFRESH-2026-10-13", "buckets.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(buckets, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(json.dumps({k: len(v) for k, v in buckets.items()}))


if __name__ == "__main__":
    main()
