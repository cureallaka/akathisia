"""Pass B for the P2 store (HANDOFF-2026-10-05 P4, P10, P11): PubMed records, firewall routing,
context tags from MeSH, the quote rule, and the bounded Europe PMC full-text checks.

    py -B discovery/mechmap/tools/passb.py fetch      # online pass that fills every cache (T5 s1)

`fetch` runs the store pipeline (tools/store.py) with the network on, so every PubMed batch, Europe PMC
article and resolver lookup the offline build needs is cached; the outputs it writes are rebuilt by
`store.py build` (offline) right after.

PubMed: efetch POST, <= 200 PMIDs per request, sorted batches; parsed as tools/panel/pubmed.py parses
(title and AbstractText itertext; DescriptorName; PublicationType) plus PubDate. Routing (F3): side C
when the title, abstract or MeSH match the term list (mmlib.Firewall, the matcher firewall.py uses;
firewall.py route itself paces E-utilities at 0.4 s, under the brief's 2.5 s spacing, so it is not
called here). Quote rule (vocab-v2 quote_rule): NFKC, lower case, maximal [a-z0-9]+ runs, contiguous.
Europe PMC: /europepmc/webservices/rest/PMC<n>/fullTextXML; the quote is checked against <body> only;
evidence.licence from the record's <license> element.
"""
import re
import sys
import os
import unicodedata
import urllib.parse
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402
from mmlib import Firewall  # noqa: E402

EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
TOOL = "akathisia-research-program"
BATCH = 200
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/"
FW = Firewall()
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
RUN = re.compile(r"[a-z0-9]+")


# ---------------------------------------------------------------- the quote rule
def runs(text):
    return RUN.findall(unicodedata.normalize("NFKC", text or "").lower())


def quote_passes(quote, target):
    q, t = runs(quote), runs(target)
    if not q:
        return False
    return (" " + " ".join(q) + " ") in (" " + " ".join(t) + " ")


# ---------------------------------------------------------------- PubMed
def _pubdate(art):
    pd = art.find(".//Article/Journal/JournalIssue/PubDate")
    if pd is None:
        return None
    y = pd.findtext("Year")
    mo = pd.findtext("Month")
    d = pd.findtext("Day")
    if not y:
        md = pd.findtext("MedlineDate") or ""
        m = re.match(r"^(\d{4})(?:\s+([A-Za-z]{3}))?", md)
        if not m:
            return None
        y, mo, d = m.group(1), m.group(2), None
    month = 1
    if mo:
        month = int(mo) if mo.isdigit() else MONTHS.get(mo[:3].lower(), 1)
    day = int(d) if d and d.isdigit() else 1
    return f"{int(y):04d}-{month:02d}-{day:02d}"


def parse_pubmed(xml_text):
    out = {}
    root = ET.fromstring(xml_text.encode("utf-8"))
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID")
        t = art.find(".//ArticleTitle")
        title = "".join(t.itertext()) if t is not None else ""
        abstract = " ".join("".join(x.itertext()) for x in art.iter("AbstractText"))
        mesh = [dn.text or "" for dn in art.iter("DescriptorName")]
        pts = [p.text or "" for p in art.iter("PublicationType")]
        out[pmid] = {"title": title, "abstract": abstract, "mesh": mesh, "pubtypes": pts, "published": _pubdate(art)}
    return out


def pubmed_records(pmids, stats=None):
    """pmid -> record for every PMID PubMed returns; batches of <= 200 ids in the caller's order (first
    occurrence kept); stops at the E-utilities cap."""
    ids = list(dict.fromkeys(str(p) for p in pmids if str(p).isdigit()))
    out = {}
    for i in range(0, len(ids), BATCH):
        chunk = ids[i:i + BATCH]
        body = urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "tool": TOOL, "id": ",".join(chunk)})
        try:
            rec = net.post(EFETCH, body)
        except net.CapReached:
            if stats is not None:
                stats["pubmed_cap_reached_at_batch"] = i // BATCH
                stats["pubmed_unfetched"] = len(ids) - i
            break
        try:
            if rec["status"] != 200:
                raise ValueError("HTTP " + str(rec["status"]))
            out.update(parse_pubmed(rec["body"]))
        except (ValueError, ET.ParseError):  # a tool failure (rule 4): counted; its PMIDs stay unrouted
            if stats is not None:
                stats.setdefault("pubmed_failed_batches", 0)
                stats["pubmed_failed_batches"] += 1
    return out


def side(rec):
    """'C' when title, abstract or MeSH match the firewall term list, else 'B'."""
    return "C" if (FW.hits(rec["title"]) or FW.hits(rec["abstract"]) or FW.mesh_hits(rec["mesh"])) else "B"


# ---------------------------------------------------------------- P10 context tags
def tag_species(mesh, p10):
    ms = set(mesh)
    cell_line = any(d in ms for d in p10["cell_line_descriptors"])
    if cell_line:
        return "CELL_LINE_HUMAN" if "Humans" in ms else "CELL_LINE_NONHUMAN"
    classes = sorted({cls for cls, ds in p10["species"].items() if any(d in ms for d in ds)})
    return classes[0] if len(classes) == 1 else "NOT_STATED"


def tag_system(mesh, pubtypes, p10):
    ms, sysr = set(mesh), p10["system"]
    cell_line = any(d in ms for d in p10["cell_line_descriptors"])
    if cell_line:
        return "IN_VITRO_CELL_LINE"
    if any(d in ms for d in sysr["primary_culture_descriptors"]):
        return "PRIMARY_CULTURE"
    if any(d in ms for d in sysr["slice_descriptors"]):
        return "SLICE"
    if sysr["in_vivo_descriptor"] in ms:
        return "IN_VIVO"
    if "Humans" in ms and any(pt in set(pubtypes) for pt in sysr["clinical_pubtypes"]):
        return "HUMAN"
    return "NOT_STATED"


def tag_scope(mesh, p10):
    sc = p10["scope"]
    out = any(any(t in d for t in sc["out_terms"]) for d in mesh)
    keep = any(any(t in d for t in sc["keep_terms"]) for d in mesh)
    return "OUT_OF_SCOPE" if out and not keep else "IN_SCOPE"


# ---------------------------------------------------------------- Europe PMC
def europepmc(pmcid):
    """{'status', 'body', 'licence'} for PMC<n> (body = <body> text; None when absent)."""
    n = str(pmcid).upper()
    n = n if n.startswith("PMC") else "PMC" + n
    rec = net.get(EPMC + n + "/fullTextXML")
    if rec["status"] != 200:
        return {"status": rec["status"], "body": None, "licence": None}
    try:
        root = ET.fromstring(rec["body"].encode("utf-8"))
    except ET.ParseError:
        return {"status": "PARSE_ERROR", "body": None, "licence": None}
    body = root.find(".//body")
    text = " ".join(body.itertext()) if body is not None else None
    lic = None
    for el in root.iter():
        if el.tag.endswith("license"):
            lic = el.get("{http://www.w3.org/1999/xlink}href") or el.get("license-type")
            if not lic:
                lic = re.sub(r"\s+", " ", " ".join(el.itertext())).strip()[:80] or None
            break
    return {"status": 200, "body": text, "licence": lic}


def _alive(pidfile):
    try:
        pid = int(open(pidfile).read().strip())
    except (OSError, ValueError):
        return False
    try:
        out = subprocess_check(["tasklist", "/FI", f"PID eq {pid}"])
    except Exception:
        return True  # cannot tell: be conservative
    return str(pid) in out


def subprocess_check(cmd):
    import subprocess
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def main():
    a = sys.argv[1:]
    if a[:1] == ["fetch"]:
        import store
        work = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "work")
        mine = os.path.join(work, "passb.pid")
        for other in (os.path.join(work, "r2.pid"), mine):
            if _alive(other):
                sys.exit(f"a fetch driver is running ({os.path.basename(other)}); not starting")
        with open(mine, "w") as f:
            f.write(str(os.getpid()))
        try:
            store.main(["build", "--online"])
        finally:
            try:
                os.remove(mine)
            except OSError:
                pass
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
