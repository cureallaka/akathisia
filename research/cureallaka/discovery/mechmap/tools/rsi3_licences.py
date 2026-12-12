"""RSI-3 T0 s6 (HANDOFF-2026-10-13c §1.1, P5): registry/licences-v6.json = licences-v5.json plus this cycle's sources.

    py -B discovery/mechmap/tools/rsi3_licences.py [--check]

The statements below are as each page or file states them (read once at T0, `tools/rsi3_fetch.py --licences`); file
versions and sha256 come from runs/RSI-3/sources.json. --check exits 1 when licences-v6.json is stale.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_guard as G  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
V5 = os.path.join(MM, "registry", "licences-v5.json")
V6 = os.path.join(MM, "registry", "licences-v6.json")
SOURCES = os.path.join(MM, "runs", "RSI-3", "sources.json")
READ = "read once at RSI-3 T0 (2026-10-13)"


def build():
    with open(V5, encoding="utf-8") as f:
        doc = json.load(f)
    with open(SOURCES, encoding="utf-8") as f:
        src = {r["key"]: r for r in json.load(f)["sources"]}

    def ver(*keys):
        return "; ".join("%s sha256 %s (%s bytes, Last-Modified %s)" % (
            os.path.basename(src[k]["final_url"] or src[k]["url"]), src[k]["sha256"], src[k]["bytes"],
            src[k]["last_modified"]) for k in keys)

    new = [
        {"source": "HGNC complete set", "licence": "CC0", "verified": "VERIFIED",
         "where": "https://www.genenames.org/about/license/ ('HGNC License Agreement'), read once at RSI-3 T2 "
                  "(2026-10-13; the orchestrator's T2 ruling allowed one request; Brief correction C2 had deferred "
                  "it): 'all data is released under the Creative Commons Public Domain (CC0) License . This means "
                  "that any form of reuse of the content is permitted'",
         "duties": "none (CC0); the repo still stores only ids, counts and file sha256",
         "note": ver("hgnc") + "; licence page " + ver("hgnc_licence")},
        {"source": "ChEBI flat files (names, database_accession)", "licence": "CC BY 4.0", "verified": "VERIFIED",
         "where": "https://www.ebi.ac.uk/chebi/about/ (301 from /chebi/aboutChebiForward.do), " + READ +
                  ": 'The data on this website is available under the Creative Commons License (CC BY 4.0), and "
                  "governed by EMBL-EBI's terms of use'",
         "duties": "attribution (ChEBI, release and file); the repo stores only ids, counts and file sha256",
         "note": ver("chebi_names", "chebi_xref") + "; the flat_files folder also lists a LICENSE file, not "
                 "requested (one licence page per source)"},
        {"source": "Cell Ontology (cl.obo)", "licence": "CC BY 4.0", "verified": "VERIFIED",
         "where": "the release file's own header, 'property_value: terms:license "
                  "http://creativecommons.org/licenses/by/4.0/', " + READ + "; no licence page on a §1.2 host "
                  "(Brief correction C2)",
         "duties": "attribution (Cell Ontology, release and file); the repo stores only ids, counts and file sha256",
         "note": ver("cl") + "; release v2026-06-08 via purl.obolibrary.org -> github.com -> "
                 "release-assets.githubusercontent.com"},
        {"source": "UBERON (uberon-basic.obo)", "licence": "CC BY 3.0", "verified": "VERIFIED",
         "where": "the release file's own header, 'property_value: dcterms-license "
                  "http://creativecommons.org/licenses/by/3.0/', " + READ + "; no licence page on a §1.2 host "
                  "(Brief correction C2)",
         "duties": "attribution (UBERON, release and file); the repo stores only ids, counts and file sha256",
         "note": ver("uberon") + "; release v2026-10-01 via purl.obolibrary.org -> github.com -> "
                 "release-assets.githubusercontent.com"},
    ]
    for s in doc["sources"]:
        if s["source"] == "FamPlex":
            s["note"] = (s["note"] + "; RSI-3 adds grounding_map.csv and entities.csv at the same commit (" +
                         ver("famplex_grounding_map", "famplex_entities") + "); LICENSE at the pinned commit "
                         "returned HTTP 404 (one request, RSI-3 T0), so the v5 verification stands")
    doc["sources"].extend(new)
    doc["schema"] = "mechmap/licences/v6"
    doc["spec"] = doc["spec"] + "; HANDOFF-2026-10-13c.md (RSI-3) §1.1 and P5"
    doc["status"] = "DRAFT (RSI-3)"
    doc["supersedes"] = "licences-v5.json"
    doc["tool"] = "tools/rsi3_licences.py"
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    G.install(hosts=())
    text = build()
    if "--check" in sys.argv:
        with open(V6, encoding="utf-8") as f:
            same = f.read() == text
        print("rsi3_licences --check:", "identical" if same else "STALE")
        sys.exit(0 if same else 1)
    with open(V6, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(V6, MM), len(json.loads(text)["sources"]), "sources")
