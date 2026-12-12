"""P5p validation layer (val1): the import path (HANDOFF-2026-10-11 §1.1; registry/validation-v1.json). Imported first
by every val1 module.

The layer builds on engine v8 (engine/v8/), and through it engines v1 to v7, imported unchanged; no earlier engine file
is changed. v8path puts engines v1-v8 on the import path; v8's run.py is loaded here as `run8` (its own name, so it never
shadows an earlier engine's run.py). This directory comes first on the path.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
V8 = os.path.normpath(os.path.join(HERE, "..", "v8"))
if V8 not in sys.path:
    sys.path.insert(0, V8)
import v8path  # noqa: E402  (engines v1-v8 on the path)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)

load = v8path.load
run2, run6, run7 = v8path.run2, v8path.run6, v8path.run7
run8 = load("run8", os.path.join(V8, "run.py"))
MM = os.path.normpath(os.path.join(HERE, "..", ".."))
