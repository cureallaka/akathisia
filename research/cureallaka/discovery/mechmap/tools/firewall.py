"""The firewall (SPEC.md §5.2): F2 query checks and F3 source routing.

    py -B discovery/mechmap/tools/firewall.py check <file> [...]   # F2: any match -> exit 1 (run must stop)
    py -B discovery/mechmap/tools/firewall.py route <pmid> [...]   # F3: prints "<pmid> B|C" (title, abstract, MeSH)
    py -B discovery/mechmap/tools/firewall.py --selftest           # offline

`route` reads PubMed (eutils.ncbi.nlm.nih.gov), >= 0.4 s between requests, cached under
discovery/mechmap/work/cache/. It prints ids and sides only, never text.
"""
import hashlib
import os
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mmlib import MM, Firewall  # noqa: E402

CACHE = os.path.join(MM, "work", "cache")
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
FW = Firewall()


def fetch_xml(pmids):
    url = EFETCH + urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "tool": "akathisia-research-program", "id": ",".join(pmids)})
    path = os.path.join(CACHE, hashlib.sha256(url.encode("utf-8")).hexdigest() + ".xml")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        time.sleep(0.4)
        with urllib.request.urlopen(url, timeout=60) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    return ET.parse(path).getroot()


def route(pmids):
    """Map each PMID to 'C' (title/abstract/MeSH match the term list) or 'B'; missing records -> 'UNKNOWN'."""
    sides = {p: "UNKNOWN" for p in pmids}
    for i in range(0, len(pmids), 100):
        root = fetch_xml(pmids[i:i + 100])
        for art in root.iter("PubmedArticle"):
            pmid = art.findtext(".//MedlineCitation/PMID")
            title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
            abstract = " ".join("".join(t.itertext()) for t in art.iter("AbstractText"))
            mesh = [d.text or "" for d in art.iter("DescriptorName")]
            hit = FW.hits(title) or FW.hits(abstract) or FW.mesh_hits(mesh)
            sides[pmid] = "C" if hit else "B"
    return sides


def selftest():
    cases = [
        ("Akathisia after haloperidol", True), ("akathisic patients", True), ("ACATHISIA", True),
        ("akathesia (misspelt)", True), ("tasikinesia", True), ("neuroleptic-induced restlessness", True),
        ("restless legs syndrome and dopamine", False), ("extrapyramidal symptoms with risperidone", False),
        ("PDE10A hydrolyses cAMP in striatal neurons", False), ("psychomotor agitation", False),
    ]
    fails = [(t, want) for t, want in cases if bool(FW.hits(t)) != want]
    if FW.mesh_hits(["Akathisia, Drug-Induced"]) != ["Akathisia, Drug-Induced"]:
        fails.append(("MeSH descriptor", True))
    for t, want in fails:
        print(f"FAIL: {t!r} expected {'match' if want else 'clean'}")
    print("selftest PASS" if not fails else f"selftest FAIL ({len(fails)})")
    return len(fails)


def main():
    args = sys.argv[1:]
    if args == ["--selftest"]:
        sys.exit(1 if selftest() else 0)
    if len(args) >= 2 and args[0] == "check":
        dirty = 0
        for p in args[1:]:
            with open(p, encoding="utf-8") as f:
                h = FW.hits(f.read())
            if h:
                dirty += 1
                print(f"{p}: FIREWALL MATCH {','.join(h)}: this text may not be sent on the B side")
        print("clean" if not dirty else f"{dirty} file(s) matched")
        sys.exit(1 if dirty else 0)
    if len(args) >= 2 and args[0] == "route":
        for pmid, side in sorted(route(args[1:]).items(), key=lambda kv: int(kv[0])):
            print(pmid, side)
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
