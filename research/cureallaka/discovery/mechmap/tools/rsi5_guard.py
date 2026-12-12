"""RSI-5 guard (HANDOFF-2026-10-13e §0 rule 6, §1.2, P4): tools/rsi1_guard.py's closed list (bridge-v1, gate-v2,
seats-v2 and registry/prompts/ stay closed), P4's four closed files, and an allow-list of hosts AND URL paths.

P4 closes `runs/P0/engagement/drugs.json` and `registry/affinity-v1.jsonl` (their drug sets reveal the evaluation-layer
lists) and `tools/panel/engagement.py` and `tools/panel/newdrugs.py`, which read them; their `__pycache__` files are
closed too, so neither module can be imported under this guard.

`install(urls=())` before reading or fetching: names from URLS_RSI5. A refused open raises PermissionError naming the
rule; a connection to a host outside the allowed set, or a urllib request whose URL matches none of the installed
patterns, raises PermissionError("RSI5_GUARD network ..."). `urls=()` refuses every name lookup and URL open. No
redirect to another host is ever admitted (§1.2 names none). Nothing is logged to disk.
`py -B discovery/mechmap/tools/rsi5_guard.py` runs its own check and prints PASS or FAIL.
"""
import fnmatch
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402  (its closed() only; its hook is never installed here)

MM = rsi1_guard.MM
_IDS50 = r"CHEMBL\d+(?:,CHEMBL\d+){0,49}"
_IDS10 = r"CHEMBL\d+(?:,CHEMBL\d+){0,9}"
_PAGE = r"(?:&limit=\d+)?(?:&offset=\d+)?"
_CHEMBL = r"https://www\.ebi\.ac\.uk/chembl/api/data/"
# §1.2: name -> (host, full-URL pattern). ChEMBL batches of at most 50 ids (targets 10); paging by limit/offset.
URLS_RSI5 = {
    "chembl_mechanism": ("www.ebi.ac.uk", _CHEMBL + r"mechanism\.json\?molecule_chembl_id__in=" + _IDS50 + _PAGE),
    # P4's affinity filter, no `only=`: Ki or Kd, Homo sapiens targets, pchembl_value present
    "chembl_activity": ("www.ebi.ac.uk", _CHEMBL + r"activity\.json\?molecule_chembl_id__in=" + _IDS50
                        + r"&standard_type__in=Ki,Kd&target_organism=Homo%20sapiens&pchembl_value__isnull=false"
                        + _PAGE),
    "chembl_target": ("www.ebi.ac.uk", _CHEMBL + r"target\.json\?target_chembl_id__in=" + _IDS10 + _PAGE),
    "chembl_document": ("www.ebi.ac.uk", _CHEMBL + r"document\.json\?document_chembl_id__in=" + _IDS50 + _PAGE),
    # resolve.py's protein step (Lookups' UniProt search), at most 10 requests in the cycle (counted by the caller)
    "uniprot_search": ("rest.uniprot.org", r"https://rest\.uniprot\.org/uniprotkb/search\?query=[^\s#]+"),
    # D-026 (orchestrator review of T2, rulings a and b), this cycle only; per-endpoint caps in rsi5_fetch.NAME_CAPS
    # (a) PubMed efetch, at most 200 PMIDs per request (passb.EFETCH, passb.TOOL), at most 20 requests
    "pubmed_efetch": ("eutils.ncbi.nlm.nih.gov", r"https://eutils\.ncbi\.nlm\.nih\.gov/entrez/eutils/efetch\.fcgi"
                      r"\?db=pubmed&retmode=xml&tool=akathisia-research-program&id=\d+(?:,\d+){0,199}"),
    # (a) ChEMBL molecules for REGISTRY first_approval (r1_chembl.candidates), at most 3 requests, inside the 250
    "chembl_molecule": ("www.ebi.ac.uk", _CHEMBL + r"molecule\.json\?molecule_chembl_id__in=" + _IDS50 + _PAGE),
    # (b) Complex Portal search by one member accession (resolve.Lookups.complexes' URL), at most 12 requests
    "complex_portal": ("www.ebi.ac.uk", r"https://www\.ebi\.ac\.uk/intact/complex-ws/search/[A-Z0-9]+(?:-\d+)?\?format=json"),
}
P4_CLOSED_FILES = (os.path.join(MM, "runs", "P0", "engagement", "drugs.json"),
                   os.path.join(MM, "registry", "affinity-v1.jsonl"))
PANEL = os.path.join(MM, "tools", "panel")
P4_CLOSED_MODULES = ("engagement", "newdrugs")
_STATE = {"installed": False, "hosts": set(), "patterns": []}


def closed(path):
    """The rule a path breaks, or None: rsi1_guard's list, then P4's."""
    why = rsi1_guard.closed(path)
    if why:
        return why
    p = rsi1_guard._norm(path)
    if p in {os.path.normcase(f) for f in P4_CLOSED_FILES}:
        return "P4 " + os.path.basename(p)
    head, name = os.path.split(p)
    if head in (os.path.normcase(PANEL), os.path.normcase(os.path.join(PANEL, "__pycache__"))):
        if any(fnmatch.fnmatch(name, m + ".*") for m in P4_CLOSED_MODULES):
            return "P4 tools/panel/" + name
    return None


def _host_ok(host):
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    return isinstance(host, str) and host.lower() in _STATE["hosts"]


def url_ok(url):
    return any(re.fullmatch(p, url or "") for p in _STATE["patterns"])


def _hook(event, args):
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = closed(args[0])
        if why:
            raise PermissionError("RSI5_GUARD evaluation layer: " + why)
    elif event in ("socket.getaddrinfo", "socket.gethostbyname"):
        if not _host_ok(args[0] if args else None):
            raise PermissionError("RSI5_GUARD network host %r" % (args[0] if args else None,))
    elif event == "urllib.Request":
        if not (args and url_ok(args[0])):
            raise PermissionError("RSI5_GUARD network url %r" % (args[0] if args else None,))


def install(urls=()):
    """Install once per process. `urls`: names from URLS_RSI5 (any other name is refused at install)."""
    bad = [u for u in urls if u not in URLS_RSI5]
    if bad:
        raise PermissionError("RSI5_GUARD urls not in §1.2: " + ", ".join(bad))
    if not _STATE["installed"]:
        _STATE["hosts"] = {URLS_RSI5[u][0] for u in urls}
        _STATE["patterns"] = [URLS_RSI5[u][1] for u in urls]
        sys.addaudithook(_hook)
        _STATE["installed"] = True
    else:  # a second install can only narrow
        _STATE["hosts"] &= {URLS_RSI5[u][0] for u in urls}
        _STATE["patterns"] = [p for p in _STATE["patterns"] if p in {URLS_RSI5[u][1] for u in urls}]


def _selfcheck():
    """Refusals only: every closed path is refused before any byte is read; with no urls, every lookup is refused."""
    install()
    refused = list(P4_CLOSED_FILES) + [os.path.join(PANEL, m + ".py") for m in P4_CLOSED_MODULES] + [
        os.path.join(MM, "registry", "bridge-v1.json"), os.path.join(MM, "registry", "thresholds-v1.json")]
    fails = []
    for p in refused:
        try:
            open(p, "rb").close()
            fails.append("opened " + os.path.relpath(p, MM))
        except PermissionError as e:
            if "RSI5_GUARD" not in str(e):
                fails.append("wrong refusal " + os.path.relpath(p, MM))
        except OSError:
            fails.append("not refused (missing) " + os.path.relpath(p, MM))
    for m in P4_CLOSED_MODULES:
        try:
            __import__("panel." + m)
            fails.append("imported panel." + m)
        except PermissionError:
            pass
        except ImportError as e:
            fails.append("import failed otherwise: %s" % e)
    import socket
    try:
        socket.getaddrinfo("www.ebi.ac.uk", 443)
        fails.append("lookup allowed")
    except PermissionError:
        pass
    ok = [u for u in ("https://www.ebi.ac.uk/chembl/api/data/mechanism.json?molecule_chembl_id__in=CHEMBL1,CHEMBL2",)
          if re.fullmatch(URLS_RSI5["chembl_mechanism"][1], u)]
    if len(ok) != 1:
        fails.append("pattern chembl_mechanism")
    print("FAIL " + "; ".join(fails) if fails else "PASS (%d paths and %d modules refused, network closed)"
          % (len(refused), len(P4_CLOSED_MODULES)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(_selfcheck())
