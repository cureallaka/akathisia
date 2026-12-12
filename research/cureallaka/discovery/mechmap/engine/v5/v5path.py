"""P5u engine v5: the import path (HANDOFF-2026-10-08e P2). Imported first by every engine v5 module.

Engine v5 builds on engine v4 (engine/v4/), and through it engines v3, v2 and v1, imported unchanged; no earlier engine
file is changed. v4path puts engine v1's, v2's, v3's and v4's directories on the import path and loads v2's run.py and
report.py as `run` and `report`, v3's as `run3` and `report3`; v4's run.py and report.py are loaded here as `run4` and
`report4` (the names v4's selftest uses), and v5's own run.py and report.py are never imported by those names (v5's
selftest loads them as `run5` and `report5`). Every other engine v5 module has a name of its own (graph5, search5).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.normpath(os.path.join(HERE, "..", "v4"))
if V4 not in sys.path:
    sys.path.insert(0, V4)
import v4path  # noqa: E402  (engines v1-v4 on the path; v2's run and report as `run` and `report`, v3's as run3, report3)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)  # this directory first

load = v4path.load
V3 = v4path.V3
run2, report2, run3, report3 = v4path.run2, v4path.report2, v4path.run3, v4path.report3
run4 = load("run4", os.path.join(V4, "run.py"))
report4 = load("report4", os.path.join(V4, "report.py"))
