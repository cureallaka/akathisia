"""RSI-2 guard (HANDOFF-2026-10-13b §0 rule 8, Brief correction C2): tools/rsi1_guard.py's closed list, with the two
read-only inputs the rsi-v1 amendment (64de4e4, `read_only_inputs`) and the brief's code map name opened for reading
only, as an audit hook for the rest of the process.

`install(network=False)` before importing a builder. A refused open raises PermissionError naming the rule; a refused
socket raises PermissionError("RSI2_GUARD network"). Nothing is logged to disk.
Closed: everything rsi1_guard.closed() refuses (registry/ vb-v1, vb-v2, controls-v1, c-facts-*, cutoffs-v1,
heldout-rule-v1, newdrugs-*, nulls-v1, thresholds-v1, gate-v2, seats-v2, registry/prompts/; runs/*/vb.json, runs/P5O/,
runs/P6/; <work>/runs/p6/; any Downloads folder), except:
- registry/bridge-v1.json (construct names and definitions) and registry/prompts/readout-review-v2.txt (the readout
  review prompt): read only; any open for writing, appending, creating or truncating is refused. Listing
  registry/prompts/ stays refused.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi1_guard  # noqa: E402  (its closed() only; its hook is never installed here)

READ_ONLY = (os.path.join(rsi1_guard.REG, "bridge-v1.json"),
             os.path.join(rsi1_guard.REG, "prompts", "readout-review-v2.txt"))
_READ_ONLY = {os.path.normcase(os.path.abspath(p)) for p in READ_ONLY}
_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC
_STATE = {"installed": False, "network": True}


def _writes(mode, flags):
    if isinstance(mode, str):
        return any(c in mode for c in "wax+")
    return bool(isinstance(flags, int) and flags & _WRITE_FLAGS)


def closed(path, mode="r", flags=0):
    """The rule a path (opened with mode/flags) breaks, or None."""
    p = rsi1_guard._norm(path)
    if p in _READ_ONLY:
        return ("read-only input " + os.path.basename(p)) if _writes(mode, flags) else None
    return rsi1_guard.closed(path)


def _hook(event, args):
    if event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = closed(args[0], args[1] if len(args) > 1 else "r", args[2] if len(args) > 2 else 0)
        if why:
            raise PermissionError("RSI2_GUARD evaluation layer: " + why)
    elif event in ("os.listdir", "os.scandir") and args and isinstance(args[0], (str, bytes, os.PathLike)):
        why = rsi1_guard.closed(args[0])
        if why:
            raise PermissionError("RSI2_GUARD evaluation layer: " + why)
    elif not _STATE["network"] and event in rsi1_guard.NET_EVENTS:
        raise PermissionError("RSI2_GUARD network")


def install(network=False):
    """Install once per process; network=False also refuses every socket connection and name lookup."""
    _STATE["network"] = bool(network) and _STATE["network"]
    if not _STATE["installed"]:
        sys.addaudithook(_hook)
        _STATE["installed"] = True
