#!/usr/bin/env python3
"""Fold atlas_v1.json into the viewer shell -> one self-contained HTML file.

    python pipeline/atlas/build_viewer.py                       # owner-local build
    python pipeline/atlas/build_viewer.py --public --out data/processed/atlas/public_build/atlas.html

Two build targets, deliberately different (plan s5.8):

  local   data/processed/atlas/atlas_local.html - carries user hashes on the
          constellation points so the maintainer can trace a point back to a
          profile on disk. Gitignored, never leaves the machine.
  public  hashes, per-user item counts and per-user confidence are stripped
          from every point; everything else in the atlas is already
          aggregate. The build directory MUST pass
          `python evaluation/gates/gate_privacy.py --target <dir>` before it
          goes anywhere, and a clean gate is a precondition, not a sign-off:
          whether a per-user point cloud with no identifiers meets the plan's
          "aggregates only in any shipped HTML" rule is a maintainer decision
          this script does not make (it prints the reminder instead).

No CDN, no network: the shell is plain HTML/CSS/JS and the data is inlined.
"""

import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SHELL = REPO_ROOT / "pipeline" / "atlas" / "viewer_shell.html"
DEFAULT_ATLAS = REPO_ROOT / "data" / "processed" / "atlas" / "atlas_v1.json"
DEFAULT_OUT = REPO_ROOT / "data" / "processed" / "atlas" / "atlas_local.html"

PUBLIC_POINT_KEYS_DROPPED = ("h", "n", "q")


def strip_for_public(atlas):
    """Remove every per-user identifier or per-user detail from the atlas."""
    c = atlas.get("constellation")
    if c:
        c["points"] = [{k: v for k, v in p.items() if k not in PUBLIC_POINT_KEYS_DROPPED}
                       for p in c["points"]]
    atlas["meta"]["build"] = "public"
    return atlas


def clean_build_dir(d):
    """Empty a DEDICATED build directory and nothing else (plan s13.1 item 1).

    Refuses unless `d` is strictly below the atlas directory and holds nothing
    but earlier viewer builds (*.html). The round-1 version emptied the parent
    of --out, so a custom --out placed directly in the atlas directory would
    have deleted atlas_v1.json and the local build.
    """
    atlas_dir = (REPO_ROOT / "data" / "processed" / "atlas").resolve()
    d = d.resolve()
    if d == atlas_dir or atlas_dir not in d.parents:
        raise SystemExit("--clean-dir refuses: {} is not a dedicated build directory "
                         "below {}".format(d, atlas_dir))
    if not d.exists():
        return
    stray = [p.name for p in d.iterdir() if p.is_dir() or p.suffix.lower() != ".html"]
    if stray:
        raise SystemExit("--clean-dir refuses: {} holds non-build files {}".format(d, stray))
    shutil.rmtree(d)


def build(atlas_path, out_path, public):
    atlas = json.loads(Path(atlas_path).read_text(encoding="utf-8"))
    atlas["meta"]["build"] = "local"
    if public:
        atlas = strip_for_public(atlas)
    payload = json.dumps(atlas, separators=(",", ":")).replace("</", "<\\/")
    build_info = json.dumps({
        "build": "public" if public else "local",
        "built_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "atlas_version": atlas["meta"].get("atlas_version"),
        "params_hash": atlas["meta"].get("params_hash"),
        "git_commit": atlas["meta"].get("git_commit"),
    })
    shell = SHELL.read_text(encoding="utf-8")
    if "/*__ATLAS_JSON__*/null" not in shell or "/*__BUILD__*/null" not in shell:
        raise SystemExit("viewer shell is missing its data markers")
    html = shell.replace("/*__ATLAS_JSON__*/null", payload).replace("/*__BUILD__*/null", build_info)
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    return out, len(atlas.get("constellation", {}).get("points", []))


def main():
    ap = argparse.ArgumentParser(description="Build the atlas viewer HTML")
    ap.add_argument("--atlas", default=str(DEFAULT_ATLAS))
    ap.add_argument("--out", default=None)
    ap.add_argument("--public", action="store_true",
                    help="strip per-user identifiers; build dir must then pass the privacy gate")
    ap.add_argument("--clean-dir", action="store_true",
                    help="with --public: empty the DEDICATED build directory first so the gate scans "
                         "only this build; refuses any directory that is the atlas dir itself or "
                         "holds anything but *.html")
    args = ap.parse_args()
    out = args.out or (str(REPO_ROOT / "data" / "processed" / "atlas" / "public_build" / "atlas.html")
                       if args.public else str(DEFAULT_OUT))
    if args.public and args.clean_dir:
        clean_build_dir(Path(out).parent)
    path, n_points = build(args.atlas, out, args.public)
    print("wrote", path, "({:.1f} MB, {} points, build={})".format(
        path.stat().st_size / 1e6, n_points, "public" if args.public else "local"))
    if args.public:
        print("REMINDER: run  python evaluation/gates/gate_privacy.py --target {}  before this "
              "leaves the machine; and the maintainer must rule on whether an identifier-free "
              "per-user point cloud satisfies 'aggregates only'.".format(path.parent))


if __name__ == "__main__":
    sys.exit(main())
