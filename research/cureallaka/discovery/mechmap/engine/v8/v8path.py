"""P5q engine v8: the import path (HANDOFF-2026-10-08h P2). Imported first by every engine v8 module.

Engine v8 builds on engine v7 (engine/v7/), and through it engines v6 to v1, imported unchanged; no earlier engine file
is changed. v7path puts engines v1-v7 on the import path and loads v2's to v6's run.py and report.py (run2/report2 to
run6/report6); v7's run.py and report.py are loaded here as `run7` and `report7`, and v8's own run.py and report.py
are never imported by those names (v8's selftest and report load them as `run8` and `report8`). Every other engine v8
module has a name of its own (expression, graph8, search8).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V7 = os.path.normpath(os.path.join(HERE, "..", "v7"))
if V7 not in sys.path:
    sys.path.insert(0, V7)
import v7path  # noqa: E402  (engines v1-v7 on the path)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)  # this directory first

load = v7path.load
V5, V6 = v7path.V5, v7path.V6
run2, report2, run3, report3, run4, report4, run5, report5 = (v7path.run2, v7path.report2, v7path.run3, v7path.report3,
                                                              v7path.run4, v7path.report4, v7path.run5, v7path.report5)
run6, report6 = v7path.run6, v7path.report6
run7 = load("run7", os.path.join(V7, "run.py"))
report7 = load("report7", os.path.join(V7, "report.py"))
