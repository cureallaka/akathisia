"""P5v engine v4: the import path (HANDOFF-2026-10-08c P2). Imported first by every engine v4 module.

Engine v4 builds on engine v3 (engine/v3/), and through it engines v2 and v1, imported unchanged; no v1, v2 or v3 file
is changed. v3path puts engine v1's, v2's and v3's directories on the import path and loads v2's run.py and report.py
under the names `run` and `report`; v3's run.py and report.py are loaded here as `run3` and `report3` (the names v3's
selftest uses), and v4's own run.py and report.py are never imported by those names (v4's selftest loads them as
`run4` and `report4`). Every other engine v4 module has a name of its own (graph4, search4, queue4).
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V3 = os.path.normpath(os.path.join(HERE, "..", "v3"))
if V3 not in sys.path:
    sys.path.insert(0, V3)
import v3path  # noqa: E402  (engine v1, v2 and v3 on the path; v2's run and report as `run` and `report`)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)  # this directory first

load = v3path.load
run2, report2 = v3path.run2, v3path.report2
run3 = load("run3", os.path.join(V3, "run.py"))
report3 = load("report3", os.path.join(V3, "report.py"))
