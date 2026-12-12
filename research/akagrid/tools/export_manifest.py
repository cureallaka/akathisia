"""Generate akagrid's EXPORT.json (wing-export/v1) and the README spend line; --check for both.

    py -B tools/export_manifest.py           # write EXPORT.json and the README spend span
    py -B tools/export_manifest.py --check   # exit 1 if either is stale

EXPORT.json lists the only files other wings may import next round (HANDOFF-2026-09-25
T5, Appendix A.4). sha256 and bytes are taken over the file with CRLF normalised to LF,
which is the git blob a consumer reads at a pinned sha (this checkout runs autocrlf).
Serialised with sort_keys, no timestamps, so an unchanged tree regenerates byte for byte.
The README spend line sits between <!--spend--> and <!--/spend--> and is recomputed from
every runs/*/record.json (sum of cost_actual_usd).
"""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "EXPORT.json"
README = ROOT / "README.md"
FORBIDDEN = {"name", "user", "username", "author", "author_name", "authorname", "profile", "avatar",
             "display_name", "permalink", "user_hash"}
LBD_RUN = "runs/20260928T061221Z_lbd-persistent"
GEO_RUN = "runs/20260928T061554Z_geo-withdrawal"
NEXT = "(next round)"


def blob(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def artifacts() -> list[dict]:
    out = []

    def add(path: Path, aid: str, schema: str, records: int, lane: str, consumers: list[str], description: str):
        b = blob(path)
        out.append({"id": aid, "path": rel(path), "schema": schema, "sha256": hashlib.sha256(b).hexdigest(),
                    "bytes": len(b), "records": records, "lane": lane, "consumers": consumers,
                    "description": description})

    for job in ("lit_index", "lbd_persistent"):
        for p in sorted((ROOT / "jobs" / job).glob("*.py")):
            add(p, f"code-{job}-{p.stem}", "python-module", 1, "code",
                [f"any wing vendoring it at a pinned sha {NEXT}"], f"akagrid job module jobs/{job}/{p.name} (stdlib or modal)")
    add(ROOT / "jobs/lbd_persistent/queries_v1.json", "lbd-queries-v1", "akagrid/lbd-queries/v1",
        len(json.loads(blob(ROOT / "jobs/lbd_persistent/queries_v1.json"))["sub_queries"]), "registry",
        [f"akapath intake {NEXT}", f"cureallaka program_check {NEXT}"],
        "pre-registered PubMed sub-queries Q1-Q6 of the persistence corpus (records = sub-queries)")
    add(ROOT / "jobs/lbd_persistent/params_v1.json", "lbd-params-v1", "akagrid/lbd-params/v1", 1, "registry",
        [f"akapath intake {NEXT}", f"cureallaka program_check {NEXT}"],
        "pre-registered A-B-C literature-based-discovery parameters and stop-the-line rule")
    scores = json.loads(blob(ROOT / LBD_RUN / "scores.json"))
    n_c = sum(r["n_c_terms"] for r in scores["results"].values())
    add(ROOT / LBD_RUN / "scores.json", "lbd-scores-20260928T061221Z", "akagrid/lbd-scores/v1", n_c, "literature",
        [f"akapath intake {NEXT}"],
        "A-B-C counts, kept B-terms and C-term paths with PMIDs, both A-sets (records = C-terms over both A-sets); not evidence, not a ranking")
    add(ROOT / LBD_RUN / "candidates.md", "lbd-candidates-20260928T061221Z", "akagrid/lbd-candidates-md/v1", n_c,
        "literature", [f"akapath intake {NEXT}"],
        "generated table of scores.json (lbd.py --check); records = C-terms over both A-sets")
    ds = json.loads(blob(ROOT / GEO_RUN / "datasets.json"))
    add(ROOT / GEO_RUN / "datasets.json", "geo-datasets-20260928T061554Z", "akagrid/geo-withdrawal-datasets/v1",
        len(ds["series"]), "literature", [f"cureallaka P2 decision (maintainer) {NEXT}"],
        "GEO series from the pre-registered withdrawal search with PRESENT/UNCLEAR/ABSENT verdicts (records = series)")
    for p in sorted(ROOT.glob("runs/*/record.json")):
        add(p, f"run-record-{p.parent.name}", "akagrid/run-record/v1", 1, "registry",
            [f"cureallaka program_check {NEXT}"], "run record: numbers, hashes, paths; no content")
    return sorted(out, key=lambda a: a["path"])


def manifest() -> dict:
    return {"schema": "wing-export/v1", "wing": "akagrid", "generator": "tools/export_manifest.py",
            "check": "py -B tools/export_manifest.py --check", "artifacts": artifacts()}


def dump(m: dict) -> str:
    return json.dumps(m, indent=1, sort_keys=True, ensure_ascii=False) + "\n"


def forbidden_keys(obj, path="") -> list[str]:
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in FORBIDDEN:
                hits.append(f"{path}.{k}")
            hits += forbidden_keys(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += forbidden_keys(v, f"{path}[{i}]")
    return hits


def spend_line() -> str:
    fs = sorted(glob.glob(str(ROOT / "runs" / "*" / "record.json")))
    total = sum(float(json.loads(Path(f).read_text(encoding="utf-8")).get("cost_actual_usd") or 0) for f in fs)
    return f"<!--spend-->Measured spend: **${total:.4f}**, {len(fs)} records (`runs/*/record.json`).<!--/spend-->"


SPAN = re.compile(r"<!--spend-->.*?<!--/spend-->")


def readme_text() -> str:
    text = README.read_bytes().decode("utf-8")
    if len(SPAN.findall(text)) != 1:
        raise SystemExit("README.md: expected exactly one <!--spend-->...<!--/spend--> span")
    return SPAN.sub(lambda _: spend_line(), text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    m = manifest()
    bad = forbidden_keys(m)
    if bad:
        raise SystemExit(f"EXPORT.json would carry forbidden keys: {bad}")
    warn = []
    for a in m["artifacts"]:
        if a["path"].endswith(".json"):
            warn += [f"{a['path']}: {k}" for k in forbidden_keys(json.loads(blob(ROOT / a["path"])))]
    text, readme = dump(m), readme_text()
    if args.check:
        ok_e = EXPORT.exists() and blob(EXPORT) == text.encode("utf-8")
        ok_r = README.read_bytes().decode("utf-8") == readme
        print(f"EXPORT.json: {'identical' if ok_e else 'STALE'}; README spend line: {'identical' if ok_r else 'STALE'}")
        for w in warn:
            print(f"note: identity-shaped key in an exported artifact: {w}")
        return 0 if (ok_e and ok_r) else 1
    EXPORT.write_text(text, encoding="utf-8", newline="\n")
    README.write_bytes(readme.encode("utf-8"))
    print(f"EXPORT.json: {len(m['artifacts'])} artifacts; {spend_line()}")
    for w in warn:
        print(f"note: identity-shaped key in an exported artifact: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
