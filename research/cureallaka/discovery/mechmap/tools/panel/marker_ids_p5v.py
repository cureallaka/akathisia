"""P5V T1 s1 (HANDOFF-2026-10-08c §7 T1): check the six activity-marker genes' UniProt ids (engine-x-v4.json
`bridges.ACTIVITY_MARKER.genes`) by gene name against rest.uniprot.org, under network profile P5V (net_p5v.py; cached,
1 request/s, at most 100). A gene matches when the reviewed human entries whose primary gene name is exactly that gene
are one accession, the registered one. Writes runs/P5V/marker-ids.json (ids, enums and counts only).

    py -B discovery/mechmap/tools/panel/marker_ids_p5v.py            # live where the cache misses
    py -B discovery/mechmap/tools/panel/marker_ids_p5v.py --check    # offline; exit 1 unless the file regenerates
"""
import json
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
import net_p5v  # noqa: E402
net = net_p5v.net

OUT = os.path.join(MM, "runs", "P5V", "marker-ids.json")
SEARCH = "https://rest.uniprot.org/uniprotkb/search?query="


def url_for(gene):
    q = f"gene_exact:{gene} AND organism_id:9606 AND reviewed:true"
    return SEARCH + urllib.parse.quote(q, safe="") + "&fields=accession,gene_primary&format=tsv"


def build():
    reg = json.load(open(os.path.join(MM, "registry", "engine-x-v4.json"), encoding="utf-8"))
    genes = reg["bridges"]["ACTIVITY_MARKER"]["genes"]
    rows = []
    for gene, uid in sorted(genes.items()):
        rec = net.request("GET", url_for(gene))
        status = rec.get("status")
        accs = []
        if status == 200:
            for line in rec["body"].splitlines()[1:]:
                parts = line.split("\t")
                if len(parts) >= 2 and parts[1].strip().upper() == gene:
                    accs.append(parts[0].strip())
        found = sorted(set(accs))
        outcome = "MATCH" if found == [uid.split(":", 1)[1]] else ("TOOL_FAILURE" if status != 200 else "MISMATCH")
        rows.append({"gene": gene, "registered": uid, "found": ["uniprot:" + a for a in found], "http_status": status,
                     "outcome": outcome})
    return {"label": "EXPLORATORY", "schema": "mechmap/p5v/marker-ids/v1", "registry": "engine-x-v4.json",
            "rule": "reviewed human UniProtKB entries whose primary gene name is exactly the gene; MATCH when they are one "
                    "accession, the registered one; a MISMATCH drops the gene (brief correction)",
            "genes": rows, "matched": sorted(r["gene"] for r in rows if r["outcome"] == "MATCH")}


def main(argv):
    check = "--check" in argv
    if check:
        net.set_offline(True)
    net_p5v.install()
    text = json.dumps(build(), indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    if check:
        cur = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else None
        print("marker-ids --check: " + ("identical" if cur == text else "STALE"))
        return 0 if cur == text else 1
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    d = json.loads(text)
    print("genes", len(d["genes"]), "matched", d["matched"], "outcomes", sorted({r["gene"]: r["outcome"] for r in d["genes"]}.items()),
          "live", net.STATS["live"], "cached", net.STATS["cached"], "p5v counts", net_p5v.counts())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
