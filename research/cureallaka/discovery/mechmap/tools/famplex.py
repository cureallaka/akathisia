"""FamPlex at the pinned commit (HANDOFF-2026-10-05 F8, SPEC v1.1 families; licence CC0-1.0).

The three files are fetched once each through net.py (raw.githubusercontent.com, cap 3) and read
from the cache afterwards. relations.csv rows are `NS,ID,isa|partof,NS,ID`; entities.csv lists one
FPLX name per line; equivalences.csv rows are `NS,ID,FPLX_name`.

    py -B discovery/mechmap/tools/famplex.py closure PKA [G_i_alpha ...]   # HGNC symbols, counts
"""
import csv
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import net  # noqa: E402

COMMIT = "e19b3a971f2bc64b3bcdb99fce223c020448a966"
BASE = f"https://raw.githubusercontent.com/sorgerlab/famplex/{COMMIT}/"
FILES = ("relations.csv", "entities.csv", "equivalences.csv")


def _text(name):
    rec = net.get(BASE + name, tries=1)
    if rec["status"] != 200:
        raise net.ToolFailure(f"FamPlex {name}: HTTP {rec['status']}")
    return rec["body"]


class FamPlex:
    def __init__(self, texts=None):
        """texts: {file name: text} for offline fixtures; default = the pinned files via net.py."""
        texts = texts or {n: _text(n) for n in FILES}
        self.sizes = {n: len(texts[n].encode("utf-8")) for n in FILES}
        self.entities = {r[0].strip() for r in csv.reader(io.StringIO(texts["entities.csv"])) if r and r[0].strip()}
        self.children = {}  # (NS, ID) parent -> [(NS, ID, rel)]
        for r in csv.reader(io.StringIO(texts["relations.csv"])):
            if len(r) >= 5 and r[2] in ("isa", "partof"):
                self.children.setdefault((r[3], r[4]), []).append((r[0], r[1], r[2]))
        self.equiv = []  # (NS, ID, FPLX name)
        for r in csv.reader(io.StringIO(texts["equivalences.csv"])):
            if len(r) >= 3:
                self.equiv.append((r[0], r[1], r[2]))

    def has(self, name):
        return name in self.entities

    def closure(self, name):
        """Sorted HGNC symbols reachable from FPLX:<name> through isa/partof (members of members)."""
        out, seen, stack = set(), set(), [("FPLX", name)]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            for ns, i, _rel in self.children.get(node, []):
                if ns == "HGNC":
                    out.add(i)
                elif ns == "FPLX":
                    stack.append((ns, i))
        return sorted(out)

    def signor_to_fplx(self, signor_id):
        hits = sorted({f for ns, i, f in self.equiv if ns == "SIGNOR" and i == signor_id})
        return hits[0] if len(hits) == 1 else None

    def fplx_to_signor(self, name):
        return sorted({i for ns, i, f in self.equiv if ns == "SIGNOR" and f == name})

    def signor_rows(self):
        return sum(1 for ns, _i, _f in self.equiv if ns == "SIGNOR")


def main():
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "closure":
        fp = FamPlex()
        print("sizes", fp.sizes, "signor_equivalences", fp.signor_rows())
        for n in a[1:]:
            c = fp.closure(n)
            print(n, "in_entities" if fp.has(n) else "NOT_IN_ENTITIES", len(c), ",".join(c), "signor", ",".join(fp.fplx_to_signor(n)))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
