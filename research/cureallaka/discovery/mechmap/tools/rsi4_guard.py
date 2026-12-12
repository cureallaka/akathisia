"""RSI-4 guard (HANDOFF-2026-10-13d §0 rule 6, §1.2): tools/rsi1_guard.py's closed list (bridge-v1, gate-v2, seats-v2
and registry/prompts/ stay closed), plus an allow-list of hosts AND URL paths.

`install(urls=())` before fetching: names from URLS_RSI4. A refused open raises PermissionError naming the rule; a
connection to a host outside the allowed set, or a urllib request whose URL matches none of the installed patterns,
raises PermissionError("RSI4_GUARD network ..."). `urls=()` refuses every name lookup and URL open. No redirect to
another host is ever admitted (§1.2 names none). Nothing is logged to disk.
"""
import os
import re
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402  (its closed() only; its hook is never installed here)

# §1.2: name -> (host, full-URL pattern)
URLS_RSI4 = {
    "unichem_src1src7": ("ftp.ebi.ac.uk", r"https://ftp\.ebi\.ac\.uk/pub/databases/chembl/UniChem/data/"
                                          r"wholeSourceMapping/src_id1/src1src7\.txt\.gz"),
    "chembl_molecules": ("www.ebi.ac.uk", r"https://www\.ebi\.ac\.uk/chembl/api/data/molecule\.json\?"
                                          r"molecule_chembl_id__in=CHEMBL\d+(?:,CHEMBL\d+){0,49}(?:&limit=\d+)?"),
    "terms_page": ("www.ebi.ac.uk", r"https://www\.ebi\.ac\.uk/about/terms-of-use/?"),
    # T3c only (the orchestrator's widened box, §10 Brief corrections C4): ChEBI's primary names, once
    "chebi_compounds": ("ftp.ebi.ac.uk", r"https://ftp\.ebi\.ac\.uk/pub/databases/chebi/flat_files/compounds\.tsv\.gz"),
}
_STATE = {"installed": False, "hosts": set(), "patterns": []}


def _host_ok(host):
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    return isinstance(host, str) and host.lower() in _STATE["hosts"]


def url_ok(url):
    return any(re.fullmatch(p, url or "") for p in _STATE["patterns"])


def _hook(event, args):
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = rsi1_guard.closed(args[0])
        if why:
            raise PermissionError("RSI4_GUARD evaluation layer: " + why)
    elif event in ("socket.getaddrinfo", "socket.gethostbyname"):
        if not _host_ok(args[0] if args else None):
            raise PermissionError("RSI4_GUARD network host %r" % (args[0] if args else None,))
    elif event == "urllib.Request":
        if not (args and url_ok(args[0])):
            raise PermissionError("RSI4_GUARD network url %r" % (args[0] if args else None,))


def install(urls=()):
    """Install once per process. `urls`: names from URLS_RSI4 (any other name is refused at install)."""
    bad = [u for u in urls if u not in URLS_RSI4]
    if bad:
        raise PermissionError("RSI4_GUARD urls not in §1.2: " + ", ".join(bad))
    if not _STATE["installed"]:
        _STATE["hosts"] = {URLS_RSI4[u][0] for u in urls}
        _STATE["patterns"] = [URLS_RSI4[u][1] for u in urls]
        sys.addaudithook(_hook)
        _STATE["installed"] = True
    else:  # a second install can only narrow
        _STATE["hosts"] &= {URLS_RSI4[u][0] for u in urls}
        _STATE["patterns"] = [p for p in _STATE["patterns"] if p in {URLS_RSI4[u][1] for u in urls}]
