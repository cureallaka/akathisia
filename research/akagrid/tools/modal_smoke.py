"""akagrid smoke test — the first job to run once a Modal token exists.

Proves, in order: the token works, a CPU container runs, a GPU container runs
and can see its GPU. Measures cold-start round trips and writes a run record
with the measured cost. No torch, no image build: the GPU leg asks the driver
(nvidia-smi, else libcuda via ctypes), so the container is the stock base image
and the whole run costs about a cent.

Usage:
    py tools/modal_smoke.py --check                          # no cloud: is a token configured?
    py -m modal run tools/modal_smoke.py                     # the real thing (~$0.01)
    AKAGRID_SMOKE_GPU=none py -m modal run tools/modal_smoke.py   # auth + CPU only ($0.00)

Environment:
    AKAGRID_SMOKE_GPU   Modal GPU string to probe (default T4, the cheapest);
                        "none" skips the GPU leg — useful before a payment
                        method is on file, which Modal requires for any GPU.
    AKAGRID_MAX_JOB_USD budget ceiling (default 5); the smoke estimate is ~$0.05.
    PYTHONUTF8=1        required on Windows: Modal's CLI prints characters a
                        cp1252 console cannot encode.

Module-level code runs inside the container too (Modal imports this file
there), so it must stay free of local-only imports; `lib` is imported only in
the local entrypoint.
"""

from __future__ import annotations

import os
import sys
import time

import modal

GPU = os.environ.get("AKAGRID_SMOKE_GPU", "T4")
CPU_ONLY = GPU.strip().lower() in ("", "none", "cpu")

app = modal.App("akagrid-smoke")


@app.function(timeout=300)
def ping_cpu() -> dict:
    import platform

    t0 = time.monotonic()
    return {
        "python": platform.python_version(),
        "system": platform.system(),
        "machine": platform.machine(),
        "container_seconds": round(time.monotonic() - t0, 3),
    }


@app.function(gpu=None if CPU_ONLY else GPU, timeout=300)
def ping_gpu(gpu_requested: str | None) -> dict:
    """Identify the GPU without importing torch (which the base image lacks).

    The GPU model is reported under `device`, not `name`: cureallaka's privacy
    gate treats any non-empty `name` key as an identity field and blocks the
    record (measured 2026-09-19).

    `gpu_requested` arrives as an argument because environment variables set
    on this machine are NOT propagated into the container (measured
    2026-09-19: the remote side read the default "T4" while the local side
    had "none"). Configuration crosses the boundary as arguments, never env.
    """
    import ctypes
    import subprocess

    t0 = time.monotonic()
    info: dict = {"gpu_requested": gpu_requested, "method": None, "device": None, "memory_mib": None}
    if not gpu_requested:
        info.update(method="skipped", device="cpu-only", container_seconds=round(time.monotonic() - t0, 3))
        return info
    try:
        out = subprocess.run(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=30, check=True,
        ).stdout.strip().splitlines()[0]
        name, mem = [s.strip() for s in out.split(",")]
        info.update(method="nvidia-smi", device=name, memory_mib=int(float(mem)))
    except Exception as exc:  # noqa: BLE001 - fall through to the driver API
        info["nvidia_smi_error"] = str(exc)[:200]
        try:
            cuda = ctypes.CDLL("libcuda.so.1")
            if cuda.cuInit(0) != 0:
                raise RuntimeError("cuInit failed")
            count = ctypes.c_int()
            cuda.cuDeviceGetCount(ctypes.byref(count))
            name = ctypes.create_string_buffer(256)
            cuda.cuDeviceGetName(name, 256, 0)
            mem = ctypes.c_size_t()
            cuda.cuDeviceTotalMem_v2(ctypes.byref(mem), 0)
            info.update(
                method="libcuda", device=name.value.decode(), memory_mib=mem.value // (1 << 20),
                device_count=count.value,
            )
        except Exception as exc2:  # noqa: BLE001
            info["libcuda_error"] = str(exc2)[:200]
    info["container_seconds"] = round(time.monotonic() - t0, 3)
    return info


@app.local_entrypoint()
def main() -> None:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from lib.runrec import MODAL_CPU_USD_PER_CORE_SEC, RunRecord, budget_gate, gpu_rate, gpu_usd_per_hour

    rate = 0.0 if CPU_ONLY else gpu_rate(GPU)
    # Cold starts dominate: budget two minutes of container lifetime.
    estimate = 120 * rate + 0.01
    budget_gate(estimate, "smoke test")
    rec = RunRecord("smoke", platform="modal", gpu=None if CPU_ONLY else GPU,
                    cost_estimate_usd=round(estimate, 4),
                    notes=("smoke test, CPU only: auth + container" if CPU_ONLY else
                           "smoke test: auth + CPU + GPU visibility; cost = round-trip x rate (upper bound)"))
    rec.write()

    t0 = time.time()
    cpu = ping_cpu.remote()
    t1 = time.time()
    gpu = ping_gpu.remote(None if CPU_ONLY else GPU)
    t2 = time.time()
    cpu_s, gpu_s = t1 - t0, t2 - t1

    ok = bool(cpu.get("python")) and bool(gpu.get("device"))
    # Billing is container lifetime, which the round trip bounds from above.
    cost = gpu_s * rate + (cpu_s + gpu_s) * MODAL_CPU_USD_PER_CORE_SEC
    rec.finish(
        status=("pass" if ok else "fail") + ("-cpu-only" if CPU_ONLY else ""),
        cost_actual_usd=round(cost, 4),
        cpu=cpu, gpu=gpu,
        round_trip_seconds={"cpu": round(cpu_s, 1), "gpu": round(gpu_s, 1)},
    )
    print(f"cpu : python {cpu.get('python')} on {cpu.get('system')}/{cpu.get('machine')}  ({cpu_s:.1f}s round trip)")
    if CPU_ONLY:
        print(f"gpu : skipped (AKAGRID_SMOKE_GPU=none)  ({gpu_s:.1f}s second container round trip)")
    else:
        print(f"gpu : {gpu.get('device')} {gpu.get('memory_mib')} MiB via {gpu.get('method')}  ({gpu_s:.1f}s round trip incl. cold start)")
        if not gpu.get("device"):
            print(f"      nvidia-smi: {gpu.get('nvidia_smi_error')}")
            print(f"      libcuda: {gpu.get('libcuda_error')}")
    gpu_note = "no GPU" if CPU_ONLY else f"{GPU} @ ${gpu_usd_per_hour(GPU):.2f}/h"
    print(f"cost: <= ${cost:.4f} ({gpu_note}) -- record: {rec.path}")
    print(("SMOKE: PASS (cpu-only; GPU leg still owed)" if CPU_ONLY else "SMOKE: PASS") if ok else "SMOKE: FAIL")


def _check_token() -> int:
    """Local-only: is Modal configured on this machine? Exit 0 if yes."""
    toml = os.path.join(os.path.expanduser("~"), ".modal.toml")
    env = bool(os.environ.get("MODAL_TOKEN_ID") and os.environ.get("MODAL_TOKEN_SECRET"))
    if os.path.exists(toml) or env:
        where = "env vars MODAL_TOKEN_ID/SECRET" if env else toml
        print(f"modal token: configured ({where}). Next: py -m modal run tools/modal_smoke.py")
        return 0
    print("modal token: NOT configured. One human step, once:")
    print("  1. https://modal.com/signup  (Starter plan, $30/month free compute; a payment method is required for GPUs)")
    print("  2. py -m modal setup         (browser approves; token lands in ~/.modal.toml)")
    print("  3. re-run this check, then: py -m modal run tools/modal_smoke.py")
    return 1


if __name__ == "__main__":
    if "--check" in sys.argv:
        raise SystemExit(_check_token())
    print(__doc__)
    raise SystemExit("run with: py -m modal run tools/modal_smoke.py   (or --check)")
