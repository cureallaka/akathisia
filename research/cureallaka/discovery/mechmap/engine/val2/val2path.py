"""P5n validation layer (val2): the import path (HANDOFF-2026-10-12 §1.1, P4). Imported first by every val2 module.

val2 builds on val1 (engine/val1/), imported unchanged, and through it engines v1 to v8; no earlier engine file is
changed. val1path puts val1 and engines v1-v8 on the import path; this directory then comes first.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VAL1 = os.path.normpath(os.path.join(HERE, "..", "val1"))
if VAL1 not in sys.path:
    sys.path.insert(0, VAL1)
import val1path  # noqa: E402  (val1 and engines v1-v8 on the path)

if HERE in sys.path:
    sys.path.remove(HERE)
sys.path.insert(0, HERE)

load = val1path.load
run2, run6, run7, run8 = val1path.run2, val1path.run6, val1path.run7, val1path.run8
MM = val1path.MM
