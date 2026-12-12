"""P5r engine v7: the import path (HANDOFF-2026-10-08g P2). Imported first by every engine v7 module.

Engine v7 builds on engine v6 (engine/v6/), and through it engines v5 to v1, imported unchanged; no earlier engine file
is changed. v6path puts engines v1-v6 on the import path and loads v2's to v5's run.py and report.py (run2/report2 to
run5/report5); v6's run.py and report.py are loaded here as `run6` and `report6`, and v7's own run.py and report.py
are never imported by those names (v7's selftest and report load them as `run7` and `report7`). Every other engine v7
module has a name of its own (graph7, search7, transmitter).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V6 = os.path.normpath(os.path.join(HERE, "..", "v6"))
if V6 not in sys.path:
    sys.path.insert(0, V6)
import v6path  # noqa: E402  (engines v1-v6 on the path)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)  # this directory first

load = v6path.load
V5 = v6path.V5
run2, report2, run3, report3, run4, report4, run5, report5 = (v6path.run2, v6path.report2, v6path.run3, v6path.report3,
                                                              v6path.run4, v6path.report4, v6path.run5, v6path.report5)
run6 = load("run6", os.path.join(V6, "run.py"))
report6 = load("report6", os.path.join(V6, "report.py"))
