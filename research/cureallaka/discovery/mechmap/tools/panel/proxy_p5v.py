"""The P5V proxy review of the activity-marker genes (HANDOFF-2026-10-08c P1, T2; registry/engine-x-v4.json
`bridges.ACTIVITY_MARKER.proxy_review`). No model call: this module writes the items and reads the panel's verdicts.

Items: one per registered gene (engine-x-v4.json bridges.ACTIVITY_MARKER.genes) whose UniProt id runs/P5V/marker-ids.json
found MATCH (T1 s1; a MISMATCH drops the gene), in gene order; task readout-review-v2 (prompts/readout-review-v2.txt),
slots MEASURE "<GENE> expression in a cell population or brain region (for example c-Fos immunoreactivity)",
CONSTRUCT_NAME "neuronal activity", CONSTRUCT_DEFINITION "how strongly the neurons of that cell population or region are
activated or fire" (the registry's wording). The panel (panel-p5v.mjs --name proxy-review) runs them as r3-readouts-v2.json
combines the readout review: J1 on every item, J2 on J1's direction answers, S on a J2 content-filter abstention;
p3blib.enteredDirection gives the direction both agreed on.
Entry (engine-x-v4): a gene enters only when both return SAME_DIRECTION, i.e. its row is ENTERED with direction
SAME_DIRECTION. OPPOSITE_DIRECTION, NOT_ENTERED, a missing row or an unparseable answer: the gene does not enter.

    py -B discovery/mechmap/tools/panel/proxy_p5v.py items     # work/items/p5v-proxy-review.jsonl and
                                                                #   runs/P5V/proxy-review/items.jsonl (no text)
    py -B discovery/mechmap/tools/panel/proxy_p5v.py collect   # runs/P5V/proxy-review.json from the verdict table
    py -B discovery/mechmap/tools/panel/proxy_p5v.py --check   # exit 1 when a written file is stale
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, "..", ".."))
RUNS = os.path.join(MM, "runs", "P5V")
ITEMS_OUT = os.path.join(MM, "work", "items", "p5v-proxy-review.jsonl")
ROWS_OUT = os.path.join(RUNS, "proxy-review", "items.jsonl")
VERDICTS = os.path.join(RUNS, "proxy-review", "verdicts.jsonl")
RESULT = os.path.join(RUNS, "proxy-review.json")
MARKER_IDS = os.path.join(RUNS, "marker-ids.json")
TASK = "readout-review-v2"
MEASURE = "{GENE} expression in a cell population or brain region (for example c-Fos immunoreactivity)"
CONSTRUCT_NAME = "neuronal activity"
CONSTRUCT_DEFINITION = "how strongly the neurons of that cell population or region are activated or fire"
LABEL = "EXPLORATORY"


def registry(mm=MM):
    return json.load(open(os.path.join(mm, "registry", "engine-x-v4.json"), encoding="utf-8"))


def item_id(gene):
    return "PV-" + hashlib.sha256(("p5v-proxy:" + gene).encode("utf-8")).hexdigest()[:10]


def slots(gene):
    return {"MEASURE": MEASURE.replace("{GENE}", gene), "CONSTRUCT_NAME": CONSTRUCT_NAME, "CONSTRUCT_DEFINITION": CONSTRUCT_DEFINITION}


def build_items(reg, marker_ids):
    """(panel items with slots, tracked rows without text) for the genes whose id matched."""
    genes = reg["bridges"]["ACTIVITY_MARKER"]["genes"]
    matched = set(marker_ids["matched"])
    items, rows = [], []
    for order, gene in enumerate(g for g in sorted(genes) if g in matched):
        s = slots(gene)
        items.append({"item_id": item_id(gene), "task": TASK, "gene": gene, "uniprot": genes[gene], "order": order, "slots": s})
        rows.append({"label": LABEL, "item_id": item_id(gene), "task": TASK, "gene": gene, "uniprot": genes[gene], "order": order,
                     "slots_sha256": hashlib.sha256(json.dumps(s, sort_keys=True).encode("utf-8")).hexdigest()})
    return items, rows


def entered(row):
    """The engine-x-v4 entry rule on one verdict row (pure)."""
    return bool(row) and row.get("final_state") == "ENTERED" and row.get("direction") == "SAME_DIRECTION"


def seat_verdict(row, seat):
    s = (row or {}).get(seat) or {}
    return s.get("raw") or s.get("verdict") or ("UNPARSEABLE" if s.get("unparseable") else None)


def collect(items, verdicts):
    """runs/P5V/proxy-review.json: per gene the seats' verdicts and whether it entered; `entered` lists the genes."""
    by_item = {v["item_id"]: v for v in verdicts}
    genes = []
    for it in items:
        v = by_item.get(it["item_id"])
        genes.append({"gene": it["gene"], "uniprot": it["uniprot"], "item_id": it["item_id"], "judged": v is not None,
                      "j1": seat_verdict(v, "j1"), "j2": seat_verdict(v, "j2"), "s": seat_verdict(v, "s"),
                      "j2_filtered": bool(((v or {}).get("j2") or {}).get("filtered")),
                      "final_state": (v or {}).get("final_state"), "direction": (v or {}).get("direction"), "entered": entered(v)})
    return {"label": LABEL, "schema": "mechmap/p5v/proxy-review/v1", "registry": "engine-x-v4.json bridges.ACTIVITY_MARKER",
            "task": TASK, "rule": "J1, then J2 on J1's direction answers, S on a J2 abstention (r3-readouts-v2.json order); a gene "
                                  "enters only when both return SAME_DIRECTION",
            "items": len(items), "judged": sum(1 for g in genes if g["judged"]), "genes": genes,
            "entered": [g["gene"] for g in genes if g["entered"]], "not_entered": [g["gene"] for g in genes if not g["entered"]]}


def read_jsonl(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def jsonl(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False) + "\n" for r in rows)


def doc(obj):
    return json.dumps(obj, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def outputs(with_result):
    items, rows = build_items(registry(), json.load(open(MARKER_IDS, encoding="utf-8")))
    out = [(ITEMS_OUT, jsonl(items)), (ROWS_OUT, jsonl(rows))]
    if with_result:
        out.append((RESULT, doc(collect(items, read_jsonl(VERDICTS) if os.path.exists(VERDICTS) else []))))
    return out


def main(argv):
    if argv[:1] == ["--check"]:
        stale = [p for p, text in outputs(os.path.exists(RESULT))
                 if not os.path.exists(p) or open(p, encoding="utf-8").read() != text]
        print("proxy p5v --check: " + ("OK" if not stale else "STALE " + ", ".join(os.path.relpath(p, MM) for p in stale)))
        return 0 if not stale else 1
    if argv[:1] not in (["items"], ["collect"]):
        print(__doc__)
        return 2
    if argv[0] == "collect" and not os.path.exists(VERDICTS):
        print("BLOCKED: no verdict table (runs/P5V/proxy-review/verdicts.jsonl)")
        return 3
    for p, text in outputs(argv[0] == "collect"):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    if argv[0] == "collect":
        d = json.load(open(RESULT, encoding="utf-8"))
        print("judged", d["judged"], "of", d["items"], "entered", d["entered"], "not entered", d["not_entered"],
              "verdicts", [(g["gene"], g["j1"], g["j2"], g["s"], g["final_state"], g["direction"]) for g in d["genes"]])
    else:
        print("items", len(read_jsonl(ITEMS_OUT)), "genes", [r["gene"] for r in read_jsonl(ROWS_OUT)])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
