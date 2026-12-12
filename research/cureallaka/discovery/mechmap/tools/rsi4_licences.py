"""RSI-4 T0 s6 (HANDOFF-2026-10-13d §1.1): registry/licences-v7.json = licences-v6.json plus UniChem.

    py -B discovery/mechmap/tools/rsi4_licences.py [--check]

The statement below is as the page states it (read once at T0, `tools/rsi4_fetch.py --licences`); the file version
and sha256 come from runs/RSI-4/sources.json. --check exits 1 when licences-v7.json is stale.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi4_guard as G  # noqa: E402

MM = os.path.normpath(os.path.join(HERE, ".."))
V6 = os.path.join(MM, "registry", "licences-v6.json")
V7 = os.path.join(MM, "registry", "licences-v7.json")
SOURCES = os.path.join(MM, "runs", "RSI-4", "sources.json")


def build():
    with open(V6, encoding="utf-8") as f:
        doc = json.load(f)
    with open(SOURCES, encoding="utf-8") as f:
        src = {r["key"]: r for r in json.load(f)["sources"]}

    def ver(k):
        return "%s sha256 %s (%s bytes, Last-Modified %s)" % (
            os.path.basename((src[k]["final_url"] or src[k]["url"]).rstrip("/")), src[k]["sha256"], src[k]["bytes"],
            src[k]["last_modified"])

    doc["sources"].append({
        "source": "UniChem whole-source mapping ChEMBL (src 1) to ChEBI (src 7)",
        "licence": "EMBL-EBI terms of use: no restriction beyond the original data owners' (here ChEMBL, CC BY-SA "
                   "3.0, and ChEBI, CC BY 4.0, both recorded above)",
        "verified": "VERIFIED (EMBL-EBI terms of use; no UniChem-specific licence page read)",
        "where": "https://www.ebi.ac.uk/about/terms-of-use/ (301 from /about/terms-of-use), read once at RSI-4 T0 "
                 "(2026-10-13): 'EMBL-EBI itself places no additional restrictions on the use or redistribution of "
                 "the data available via its Data Resources and Tools other than those provided by the original data "
                 "owners, unless otherwise specified in these Terms of Use'; it adds 'For some Data Resources and "
                 "Tools, additional specific terms and conditions and/or license agreements may apply'",
        "duties": "those of ChEMBL (attribution; share-alike on redistributed derived data) and ChEBI (attribution); "
                  "the repo stores only ids, counts and file sha256",
        "note": ver("unichem_src1src7") + "; terms page " + ver("terms_page") + "; one page per source (§1.2), so "
                "any UniChem-specific terms were not read"})
    doc["schema"] = "mechmap/licences/v7"
    doc["spec"] = doc["spec"] + "; HANDOFF-2026-10-13d.md (RSI-4) §1.1"
    doc["status"] = "DRAFT (RSI-4)"
    doc["supersedes"] = "licences-v6.json"
    doc["tool"] = "tools/rsi4_licences.py"
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


if __name__ == "__main__":
    G.install(urls=())
    text = build()
    if "--check" in sys.argv:
        with open(V7, encoding="utf-8") as f:
            same = f.read() == text
        print("rsi4_licences --check:", "identical" if same else "STALE")
        sys.exit(0 if same else 1)
    with open(V7, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(V7, MM), len(json.loads(text)["sources"]), "sources")
