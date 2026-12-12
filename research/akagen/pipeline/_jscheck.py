#!/usr/bin/env python3
"""_jscheck.py — pull <script> blocks out of a built HTML file so `node --check`
can syntax-check them. Utility, not part of the data pipeline."""
import json
import re
import sys
import tempfile
from pathlib import Path

html = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
blocks = re.findall(r"<script>([\s\S]*?)</script>", html)
paths = []
for i, b in enumerate(blocks):
    p = Path(tempfile.gettempdir()) / ("akagen_jscheck_%d.js" % i)
    p.write_text(b, encoding="utf-8")
    paths.append(str(p))
print(json.dumps(paths))
