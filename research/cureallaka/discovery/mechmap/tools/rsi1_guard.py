"""RSI-1 guard (HANDOFF-2026-10-13 §0 rule 8, Brief correction C2): an audit hook that refuses to open or list any
evaluation-layer path, and optionally any network connection, for the rest of the process.

`install(network=False)` before importing a builder. A refused open raises PermissionError naming the rule; a refused
socket raises PermissionError("RSI1_GUARD network"). Nothing is logged to disk.
Closed (registry/rsi-v1.json `layers`, brief §0 rule 8): registry/ vb-v1, vb-v2, controls-v1, c-facts-*, cutoffs-v1,
heldout-rule-v1, newdrugs-*, nulls-v1, thresholds-v1, bridge-v1, gate-v2, seats-v2, registry/prompts/; runs/*/vb.json,
runs/P5O/, runs/P6/; <work>/runs/p6/; any Downloads folder.
"""
import fnmatch
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
REG = os.path.join(MM, "registry")
RUNS = os.path.join(MM, "runs")
REG_CLOSED = ("vb-v1.json", "vb-v2.json", "controls-v1.json", "c-facts-*", "cutoffs-v1.json", "heldout-rule-v1.json",
              "newdrugs-*", "nulls-v1.json", "thresholds-v1.json", "bridge-v1.json", "gate-v2*", "seats-v2*")
DIRS_CLOSED = (os.path.join(REG, "prompts"), os.path.join(RUNS, "P5O"), os.path.join(RUNS, "P6"),
               r"<work>\runs\p6")
NET_EVENTS = ("socket.connect", "socket.getaddrinfo", "socket.gethostbyname", "urllib.Request")
_STATE = {"installed": False, "network": True}


def _norm(p):
    return os.path.normcase(os.path.abspath(os.fsdecode(p)))


def closed(path):
    """The rule a path breaks, or None."""
    p = _norm(path)
    parts = p.split(os.sep)
    if "downloads" in parts:
        return "Downloads"
    for d in DIRS_CLOSED:
        d = os.path.normcase(d)
        if p == d or p.startswith(d + os.sep):
            return "closed folder " + os.path.basename(d)
    head, name = os.path.split(p)
    if head == os.path.normcase(REG) and any(fnmatch.fnmatch(name, g) for g in REG_CLOSED):
        return "registry/" + name
    if name == "vb.json" and os.path.dirname(head) == os.path.normcase(RUNS):
        return "runs/*/vb.json"
    return None


def _hook(event, args):
    if event in ("open", "os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = closed(args[0])
        if why:
            raise PermissionError("RSI1_GUARD evaluation layer: " + why)
    elif not _STATE["network"] and event in NET_EVENTS:
        raise PermissionError("RSI1_GUARD network")


def install(network=False):
    """Install once per process; network=False also refuses every socket connection and name lookup."""
    _STATE["network"] = bool(network) and _STATE["network"]
    if not _STATE["installed"]:
        sys.addaudithook(_hook)
        _STATE["installed"] = True
