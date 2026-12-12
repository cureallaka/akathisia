"""Run records, the budget gate, and verified prices — shared by every akagrid job.

Everything a job must do before it spends money lives here so that no job
re-implements it differently:

  * `budget_gate(estimate)`   refuses to launch above AKAGRID_MAX_JOB_USD.
  * `RunRecord`               writes runs/<stamp>_<job>/record.json BEFORE launch
                              (status "launching") and finalizes it afterwards.
  * `MODAL_USD_PER_SEC`       per-second prices verified on modal.com/pricing.
  * `cureallaka_path()`       locates the main repo (sibling dir or env override)
                              so jobs can import its loaders instead of copying them.

Stdlib only. Never imports `modal`, so local dry runs and tests need no cloud.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

# Windows consoles default to cp1252; never let a memo character crash a run.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(errors="replace")
    except (AttributeError, ValueError):
        pass

ROOT = Path(__file__).resolve().parents[1]
RUNS_DIR = ROOT / "runs"
OUT_DIR = ROOT / "out"

# Per-second USD, modal.com/pricing, verified 2026-09-18. GPU strings are the
# exact identifiers Modal's `gpu=` parameter accepts (docs/guide/gpu).
MODAL_USD_PER_SEC = {
    "T4": 0.000164,
    "L4": 0.000222,
    "A10": 0.000306,
    "L40S": 0.000542,
    "A100-40GB": 0.000583,
    "A100-80GB": 0.000694,
    "RTX-PRO-6000": 0.000842,
    "H100": 0.001097,
    "H200": 0.001261,
    "B200": 0.001736,
    "B300": 0.001972,
}
MODAL_CPU_USD_PER_CORE_SEC = 0.0000131
MODAL_MEM_USD_PER_GIB_SEC = 0.00000222
PRICES_VERIFIED = "2026-09-18"


def gpu_rate(gpu: str) -> float:
    """USD/s for a Modal GPU string ("H100", "H100:2", "A100-80GB")."""
    base, _, count = gpu.partition(":")
    if base not in MODAL_USD_PER_SEC:
        raise SystemExit(
            f"unknown GPU {gpu!r}; known: {', '.join(MODAL_USD_PER_SEC)} "
            f"(add it to lib/runrec.py with a verified price first)"
        )
    return MODAL_USD_PER_SEC[base] * (int(count) if count else 1)


def gpu_usd_per_hour(gpu: str) -> float:
    return gpu_rate(gpu) * 3600


def max_job_usd() -> float:
    return float(os.environ.get("AKAGRID_MAX_JOB_USD", "5"))


def budget_gate(estimate_usd: float, what: str = "this job") -> None:
    """AGENTS.md rule 3: a job that estimates above the ceiling does not launch."""
    ceiling = max_job_usd()
    if estimate_usd > ceiling:
        raise SystemExit(
            f"REFUSING to launch {what}: estimate ${estimate_usd:.2f} > "
            f"AKAGRID_MAX_JOB_USD ${ceiling:.2f}. Raise the ceiling deliberately "
            f"(and say why in the run record's notes), or shrink the job."
        )


def utc_now() -> str:
    return _dt.datetime.now(_dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def stamp() -> str:
    return _dt.datetime.now(_dt.UTC).strftime("%Y%m%dT%H%M%SZ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def git_sha(repo: Path) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(repo), "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True, timeout=10,
        )
        return out.stdout.strip() or None
    except Exception:  # noqa: BLE001 - git absent or not a repo; the record says so
        return None


def _sibling(name: str, env: str) -> Path:
    override = os.environ.get(env)
    if override:
        return Path(override)
    return ROOT.parent / name


def cureallaka_path() -> Path:
    """The main repo. Sibling directory by default; AKAGRID_CUREALLAKA overrides."""
    p = _sibling("cureallaka", "AKAGRID_CUREALLAKA")
    if not (p / "pipeline" / "extract" / "profile_prompt.md").exists():
        raise SystemExit(f"cureallaka not found at {p} (set AKAGRID_CUREALLAKA)")
    return p


def akapath_path() -> Path:
    p = _sibling("akapath", "AKAGRID_AKAPATH")
    if not (p / "pathways").is_dir():
        raise SystemExit(f"akapath not found at {p} (set AKAGRID_AKAPATH)")
    return p


def redact(s: str, keep: int = 4) -> str:
    """Never echo a full identifier or content string into logs or records."""
    s = s.strip()
    return f"{s[:keep]}…[{len(s)} chars]" if len(s) > keep else "…"


class RunRecord:
    """One run directory, one record.json, written before anything is launched.

    Usage:
        rec = RunRecord("extraction-bench", platform="modal", gpu="L40S", ...)
        rec.write()                    # status "launching" — this is the launch gate
        ... run ...
        rec.finish(cost_actual_usd=…, status="ran", **measurements)

    `record.json` is tracked by git (numbers, hashes, paths — never content);
    `outputs/` beside it is gitignored because it may hold model output over
    patient text. Keep that split when adding fields.
    """

    #: fields a caller may never supply: they are this machine's clock reading,
    #: and a record whose timestamps came from the caller proves nothing about
    #: when the run happened (provenance fix 2026-09-21).
    CLOCK_FIELDS = ("started_at_utc", "ended_at_utc")

    def __init__(self, job: str, **fields):
        clash = [k for k in self.CLOCK_FIELDS if k in fields]
        if clash:
            raise SystemExit(
                f"REFUSING to build a run record with caller-supplied {clash}: these are "
                f"read from this machine's clock so the record can be trusted as evidence "
                f"of when the run happened. Record the intended value in `notes` instead."
            )
        self.stamp = stamp()
        self.dir = RUNS_DIR / f"{self.stamp}_{job}"
        self.outputs = self.dir / "outputs"
        self.path = self.dir / "record.json"
        self.data = {
            "job": job,
            "started_at_utc": utc_now(),
            "ended_at_utc": None,
            "akagrid_commit": git_sha(ROOT),
            "budget_usd": max_job_usd(),
            "prices_verified": PRICES_VERIFIED,
            "status": "launching",
        }
        self.data.update(fields)

    def write(self) -> Path:
        self.outputs.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        return self.path

    def update(self, **fields) -> None:
        self._refuse_clock_fields(fields)
        self.data.update(fields)
        self.write()

    def _refuse_clock_fields(self, fields: dict) -> None:
        clash = [k for k in self.CLOCK_FIELDS if k in fields]
        if clash:
            raise SystemExit(f"REFUSING to overwrite clock-derived {clash} in {self.path}")

    def finish(self, status: str = "ran", **fields) -> Path:
        self._refuse_clock_fields(fields)
        self.data.update(fields)
        self.data["ended_at_utc"] = utc_now()
        self.data["status"] = status
        return self.write()
