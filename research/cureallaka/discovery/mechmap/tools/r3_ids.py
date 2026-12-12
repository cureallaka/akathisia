"""Re-check the registered regions and cell populations of registry/r3-slice-v1.json against OLS4 (HANDOFF-2026-10-06b
§1.3, F4; r3-slice-v1 resolution.ids_checked: "P3a re-checks every row"). No model call.

One GET https://www.ebi.ac.uk/ols4/api/ontologies/<uberon|cl>/terms?obo_id=<id> per row, through net (profile P3A,
cached). A row is OK when OLS4 returns exactly one term whose label equals the registered label (exact string) and
that is not obsolete; else LABEL_MISMATCH, OBSOLETE, NOT_FOUND or LOOKUP_FAILED. Writes runs/P3A/slice-ids-check.json
(ids, labels, states; no text from any paper). The resolver uses only OK rows.

    py -B discovery/mechmap/tools/r3_ids.py            # offline (cache misses are errors)
    py -B discovery/mechmap/tools/r3_ids.py --fetch    # online (profile P3A); writes the file
    py -B discovery/mechmap/tools/r3_ids.py --check    # exit 1 when the file is stale
"""
import json
import os
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
import net_p3a  # noqa: E402
from mmlib import load_registry  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(MM, "runs", "P3A", "slice-ids-check.json")
OLS = "https://www.ebi.ac.uk/ols4/api/ontologies/{ont}/terms?obo_id={oid}"


def ols_url(oid):
    ont = oid.split(":", 1)[0].lower()
    return OLS.format(ont=ont, oid=urllib.parse.quote(oid, safe=":"))


def parse_terms(body):
    try:
        d = json.loads(body)
    except (TypeError, ValueError):
        return None
    return ((d.get("_embedded") or {}).get("terms")) or []


def judge(row, rec):
    """(state, OLS4 label or None) for one registered row and its cached response record."""
    if rec is None or rec.get("status") != 200:
        return "LOOKUP_FAILED", None
    terms = parse_terms(rec["body"])
    if terms is None:
        return "LOOKUP_FAILED", None
    terms = [t for t in terms if t.get("obo_id") == row["id"]]
    if len(terms) != 1:
        return "NOT_FOUND", None
    t = terms[0]
    if t.get("is_obsolete"):
        return "OBSOLETE", t.get("label")
    return ("OK" if t.get("label") == row["label"] else "LABEL_MISMATCH"), t.get("label")


def build(slice_reg=None, fetch=None):
    sl = slice_reg or load_registry("r3-slice-v1.json")
    res = sl["resolution"]
    fetch = fetch or (lambda u: net.get(u, timeout=120))
    rows = []
    for kind, key in (("REGION", "regions"), ("CELL_POPULATION", "cell_populations")):
        for row in res[key]:
            try:
                rec = fetch(ols_url(row["id"]))
            except net.ToolFailure:
                rec = None
            state, got = judge(row, rec)
            rows.append({"kind": kind, "id": row["id"], "label": row["label"], "ols4_label": got, "state": state})
    by = {}
    for r in rows:
        by[r["state"]] = by.get(r["state"], 0) + 1
    return {"schema": "mechmap/p3a/slice-ids-check/v1", "registry": "r3-slice-v1.json", "rows": rows,
            "by_state": dict(sorted(by.items())), "n": len(rows)}


def text_of(doc):
    return json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def ok_ids(path=OUT):
    """The ids the resolver may use (state OK)."""
    with open(path, encoding="utf-8") as f:
        return {r["id"] for r in json.load(f)["rows"] if r["state"] == "OK"}


def main():
    args = sys.argv[1:]
    net_p3a.install()
    net.set_offline("--fetch" not in args)
    doc = build()
    txt = text_of(doc)
    if "--check" in args:
        ok = os.path.exists(OUT) and open(OUT, encoding="utf-8").read().replace("\r\n", "\n") == txt
        print("slice-ids-check --check: " + ("OK" if ok else "STALE"))
        sys.exit(0 if ok else 1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print(json.dumps(doc["by_state"]), "n", doc["n"], "requests", net_p3a.counts())


if __name__ == "__main__":
    main()
