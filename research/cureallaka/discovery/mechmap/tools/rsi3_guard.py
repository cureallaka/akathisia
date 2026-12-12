"""RSI-3 guard (HANDOFF-2026-10-13c §0 rule 6, §1.2): tools/rsi1_guard.py's closed list (bridge-v1, gate-v2, seats-v2
and registry/prompts/ stay closed; rsi2_guard's read-only openings are NOT carried over), plus a host allow-list.

`install(hosts=())` before importing a builder or fetching. A refused open raises PermissionError naming the rule; a
connection to a host outside the allow-list raises PermissionError("RSI3_GUARD network <host>"). `hosts=()` refuses
every name lookup and URL open. `allow_redirect(origin, host)` admits one more host, only for an origin installed with
redirects=True (brief §1.2: "purl.obolibrary.org, with its redirects"). Nothing is logged to disk.
"""
import os
import sys
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402  (its closed() only; its hook is never installed here)

# §1.2: host -> may its downloads follow redirects to other hosts
HOSTS_RSI3 = {
    "storage.googleapis.com": False,
    "ftp.ebi.ac.uk": False,
    "purl.obolibrary.org": True,
    "raw.githubusercontent.com": False,
    "www.ebi.ac.uk": False,  # ChEBI's licence page only (Brief correction C2)
    "www.genenames.org": False,  # HGNC's licence page only, one request (orchestrator ruling for T2, S2)
}
_STATE = {"installed": False, "hosts": set(), "redirecting": set(), "redirected": []}


def _host_ok(host):
    if isinstance(host, bytes):
        host = host.decode("ascii", "replace")
    return isinstance(host, str) and host.lower() in _STATE["hosts"]


def _hook(event, args):
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = rsi1_guard.closed(args[0])
        if why:
            raise PermissionError("RSI3_GUARD evaluation layer: " + why)
    elif event in ("socket.getaddrinfo", "socket.gethostbyname"):
        if not _host_ok(args[0] if args else None):
            raise PermissionError("RSI3_GUARD network %r" % (args[0] if args else None,))
    elif event == "urllib.Request":
        host = urllib.parse.urlsplit(args[0]).hostname if args else None
        if not _host_ok(host):
            raise PermissionError("RSI3_GUARD network %r" % (host,))


def allow_redirect(origin, host):
    """Admit `host` as a redirect target of a download that started at `origin`; False if the origin may not."""
    if origin.lower() not in _STATE["redirecting"]:
        return False
    if host.lower() not in _STATE["hosts"]:
        _STATE["hosts"].add(host.lower())
        _STATE["redirected"].append((origin.lower(), host.lower()))
    return True


def redirected():
    return list(_STATE["redirected"])


def install(hosts=()):
    """Install once per process. `hosts`: names from HOSTS_RSI3 (any other name is refused at install)."""
    bad = [h for h in hosts if h not in HOSTS_RSI3]
    if bad:
        raise PermissionError("RSI3_GUARD hosts not in §1.2: " + ", ".join(bad))
    if not _STATE["installed"]:
        _STATE["hosts"] = {h.lower() for h in hosts}
        _STATE["redirecting"] = {h.lower() for h in hosts if HOSTS_RSI3[h]}
        sys.addaudithook(_hook)
        _STATE["installed"] = True
    else:  # a second install can only narrow
        _STATE["hosts"] &= {h.lower() for h in hosts}
        _STATE["redirecting"] &= {h.lower() for h in hosts}
