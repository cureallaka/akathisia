"""P5z engine v3: the import path (HANDOFF-2026-10-08b P2). Imported first by every engine v3 module.

Engine v3 builds on engine v2 (engine/v2/) and engine v1 (engine/), imported unchanged; no v1 or v2 file is changed.
Engines v1, v2 and v3 each have a run.py and a report.py, so v2's are loaded here under their own names, `run` and
`report` (the names v2's report.py and selftest.py import them by), and v3's are never imported by those names
(v3's selftest loads them as `run3` and `report3`). Every other engine v3 module has a name of its own (graph3,
states3, starts3, search3).
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.normpath(os.path.join(HERE, "..", "v2"))
ENGINE = os.path.normpath(os.path.join(HERE, ".."))
for _p in (ENGINE, V2, HERE):  # this directory first, then v2's, then engine v1's
    if _p in sys.path:
        sys.path.remove(_p)
    sys.path.insert(0, _p)


def load(name, path):
    """The module at `path`, imported once under `name`."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


run2 = load("run", os.path.join(V2, "run.py"))
report2 = load("report", os.path.join(V2, "report.py"))
