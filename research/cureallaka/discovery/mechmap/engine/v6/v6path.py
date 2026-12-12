"""P5s engine v6: the import path (HANDOFF-2026-10-08f P2). Imported first by every engine v6 module.

Engine v6 builds on engine v5 (engine/v5/), and through it engines v4, v3, v2 and v1, imported unchanged; no earlier
engine file is changed. v5path puts engines v1-v5 on the import path and loads v2's, v3's and v4's run.py and report.py
(run2/report2, run3/report3, run4/report4); v5's run.py and report.py are loaded here as `run5` and `report5`, and v6's
own run.py and report.py are never imported by those names (v6's selftest loads them as `run6` and `report6`). Every
other engine v6 module has a name of its own (graph6, search6).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V5 = os.path.normpath(os.path.join(HERE, "..", "v5"))
if V5 not in sys.path:
    sys.path.insert(0, V5)
import v5path  # noqa: E402  (engines v1-v5 on the path)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)  # this directory first

load = v5path.load
V4 = v5path.V4
run2, report2, run3, report3, run4, report4 = (v5path.run2, v5path.report2, v5path.run3, v5path.report3, v5path.run4,
                                               v5path.report4)
run5 = load("run5", os.path.join(V5, "run.py"))
report5 = load("report5", os.path.join(V5, "report.py"))
