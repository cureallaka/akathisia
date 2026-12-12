"""Extraction fidelity and throughput benchmark — open-weight model on Modal (job 1).

Question: can a self-hosted open-weight model reproduce this project's profile
extraction on the v0.6.0 validation users well enough to become an extraction
lane of its own? The output is a decision memo, not a pipeline (see README.md
in this directory for the decision rule).

Everything that defines "the same extraction" is cureallaka's own code,
imported, never copied: the system prompt comes from run_calibration.py's
loader (everything after `## SYSTEM PROMPT`, sha logged); the user message is
the step-0 file verbatim (via the pack); parse repairs, int-ref resolution,
the diff metrics and both privacy pre-scans are the runner's functions.

Usage:
    py jobs/extraction_scale/bench_extract.py --estimate --pack out/packs/<stamp>     # local, $0
    py -m modal run jobs/extraction_scale/bench_extract.py --pack out/packs/<stamp> [--limit N]
    py jobs/extraction_scale/bench_extract.py --score runs/<stamp>_extract-bench       # local, $0

Environment:
    AKAGRID_BENCH_MODEL          HF model id (default Qwen/Qwen3-30B-A3B-Instruct-2507-FP8)
    AKAGRID_BENCH_GPU            Modal GPU string (default L40S; see README for the fit table)
    AKAGRID_BENCH_MAX_MODEL_LEN  context budget in tokens (default 65536)
    AKAGRID_BENCH_WARM=1         assume model weights are already on the cache volume
    AKAGRID_MAX_JOB_USD          budget ceiling (default 5)

Module-level code also runs inside the container (Modal imports this file
there), so it stays free of local imports; `lib` and cureallaka are imported
only in local code paths.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import modal

MODEL = os.environ.get("AKAGRID_BENCH_MODEL", "Qwen/Qwen3-30B-A3B-Instruct-2507-FP8")
GPU = os.environ.get("AKAGRID_BENCH_GPU", "L40S")
MAX_MODEL_LEN = int(os.environ.get("AKAGRID_BENCH_MAX_MODEL_LEN", "65536"))
# The runner's registry value for non-thinking arms (run_calibration.py MODELS).
MAX_TOKENS = 16000
# PyPI release 2026-09-09, verified 2026-09-18. Re-pin deliberately, in a commit.
VLLM_VERSION = "0.29.0"
JOB = "extract-bench"

# Cost model inputs — replaced by measurements after run 1 (see README).
COLD_LOAD_S = 420      # weight download (~31 GB FP8) + vLLM startup on a cold cache
WARM_LOAD_S = 150      # startup with weights already on the volume
PER_DOC_S = 10         # conservative serial figure; batching + prefix cache should beat it
EST_MARGIN = 1.25

hf_cache = modal.Volume.from_name("akagrid-hf-cache", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install(f"vllm=={VLLM_VERSION}", "huggingface_hub[hf_transfer]")
    .env({
        "HF_XET_HIGH_PERFORMANCE": "1",
        "HF_HUB_CACHE": "/hf-cache",
        "VLLM_LOGGING_LEVEL": "WARNING",
    })
)

app = modal.App("akagrid-extract-bench", image=image)


@app.function(gpu=GPU, timeout=3 * 60 * 60, volumes={"/hf-cache": hf_cache})
def extract_batch(docs: list[dict], system_prompt: str, max_tokens: int,
                  model_id: str, max_model_len: int) -> dict:
    """Run the locked prompt over the docs with the model's own chat template.

    One row per doc: raw output text, token counts, finish reason. Parsing and
    scoring happen locally afterwards with cureallaka's functions, not here.
    Docs whose prompt would not fit `max_model_len` with `max_tokens` of
    output are skipped and reported, never truncated (a cut prompt is a
    different extraction, not the same one on a smaller budget).

    `model_id` and `max_model_len` arrive as arguments: local environment
    variables do not reach the container (AGENTS.md, "Adding a job").
    """
    t_start = time.monotonic()
    from vllm import LLM, SamplingParams

    llm = LLM(
        model=model_id,
        max_model_len=max_model_len,
        gpu_memory_utilization=0.92,
        enable_prefix_caching=True,  # the ~7k-token system prompt is shared by every doc
        seed=0,
    )
    t_loaded = time.monotonic()
    tok = llm.get_tokenizer()

    convs, kept, skipped = [], [], []
    for d in docs:
        msgs = [{"role": "system", "content": system_prompt},
                {"role": "user", "content": d["text"]}]
        rendered = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
        n_prompt = len(tok.encode(rendered))
        if n_prompt + max_tokens > max_model_len:
            skipped.append({"user_hash": d["user_hash"], "prompt_tokens": n_prompt})
            continue
        convs.append(msgs)
        kept.append(d)

    sp = SamplingParams(temperature=0.0, max_tokens=max_tokens, seed=0)
    t_gen0 = time.monotonic()
    outs = []
    if convs:
        # enable_thinking=False is honoured by hybrid Qwen3 templates and ignored
        # by instruct-only ones, so the same call is correct for both.
        outs = llm.chat(convs, sp, chat_template_kwargs={"enable_thinking": False}, use_tqdm=False)
    t_gen1 = time.monotonic()

    rows = []
    for d, o in zip(kept, outs):
        c = o.outputs[0]
        rows.append({
            "user_hash": d["user_hash"],
            "platform": d["platform"],
            "output": c.text,
            "prompt_tokens": len(o.prompt_token_ids),
            "completion_tokens": len(c.token_ids),
            "finish_reason": c.finish_reason,
        })
    hf_cache.commit()
    return {
        "model": model_id,
        "max_model_len": max_model_len,
        "gpu": GPU,
        "vllm": VLLM_VERSION,
        "rows": rows,
        "skipped_oversize": skipped,
        "timing": {
            "model_load_s": round(t_loaded - t_start, 1),
            "generate_s": round(t_gen1 - t_gen0, 1),
            "container_total_s": round(time.monotonic() - t_start, 1),
        },
    }


# --- local side ---------------------------------------------------------------

def _root() -> Path:
    """Repo root, computed only on the local side: inside the container this
    file is mounted at /root/<name>.py and has no third parent (measured
    2026-09-19, runs/20260919T034619Z_lit-index)."""
    return Path(__file__).resolve().parents[2]


def _local():
    """Import the local helpers and cureallaka's runner; return a namespace."""
    sys.path.insert(0, str(_root()))
    from lib import runrec
    from lib.pack import pack_manifest, read_pack

    cure = runrec.cureallaka_path()
    sys.path.insert(0, str(cure / "pipeline" / "extract"))
    sys.path.insert(0, str(cure))
    import run_calibration as rc  # noqa: E402  (stdlib at import; anthropic only inside calls)
    from pipeline.aggregate.load_profiles import SCHEMA_KEYS  # noqa: E402

    class NS:
        pass

    ns = NS()
    ns.runrec, ns.read_pack, ns.pack_manifest = runrec, read_pack, pack_manifest
    ns.cure, ns.rc, ns.SCHEMA_KEYS = cure, rc, SCHEMA_KEYS
    return ns


def estimate_usd(n_docs: int, ns) -> float:
    load = WARM_LOAD_S if os.environ.get("AKAGRID_BENCH_WARM") else COLD_LOAD_S
    return round((load + n_docs * PER_DOC_S) * ns.runrec.gpu_rate(GPU) * EST_MARGIN, 3)


def model_safe() -> str:
    return MODEL.replace("/", "_")


def post_process(result: dict, docs_by_hash: dict, out_dir: Path, ns) -> dict:
    """Parse every output with the runner's sanctioned repairs; write profiles."""
    rc = ns.rc
    prof_dir = out_dir / "profiles"
    fail_dir = out_dir / "failed"
    prof_dir.mkdir(exist_ok=True)
    fail_dir.mkdir(exist_ok=True)
    totals = {"rows": 0, "parsed": 0, "parse_failure": 0, "truncated": 0,
              "fence_stripped": 0, "commas_stripped": 0,
              "int_refs_resolved": 0, "int_refs_unresolvable": 0,
              "schema_key_violations": 0, "prompt_tokens": 0, "completion_tokens": 0}
    for row in result["rows"]:
        totals["rows"] += 1
        totals["prompt_tokens"] += row["prompt_tokens"]
        totals["completion_tokens"] += row["completion_tokens"]
        profile, fence, commas = rc.parse_profile(row["output"])
        totals["fence_stripped"] += bool(fence)
        totals["commas_stripped"] += commas
        if row["finish_reason"] == "length":
            totals["truncated"] += 1
        if profile is None:
            totals["parse_failure"] += 1
            (fail_dir / f"{row['user_hash']}.txt").write_text(row["output"], encoding="utf-8")
            continue
        doc = json.loads(docs_by_hash[row["user_hash"]]["text"])
        # Mirror extract_one: the model's copies of identity fields are never authoritative.
        for field in ("user_hash", "platform", "identity_scope"):
            profile[field] = doc[field]
        resolved, unresolvable = rc.resolve_int_refs(profile, doc)
        totals["int_refs_resolved"] += resolved
        totals["int_refs_unresolvable"] += unresolvable
        totals["schema_key_violations"] += len(set(profile) - set(ns.SCHEMA_KEYS))
        totals["parsed"] += 1
        (prof_dir / f"{row['user_hash']}.{model_safe()}.json").write_text(
            json.dumps(profile, indent=2, ensure_ascii=False), encoding="utf-8")
    return totals


@app.local_entrypoint()
def main(pack: str, limit: int = 0) -> None:
    ns = _local()
    rr = ns.runrec
    rows = ns.read_pack(pack, limit)
    manifest = ns.pack_manifest(pack) or {}
    docs = [{"user_hash": r["user_hash"], "platform": r["platform"], "text": r["text"]} for r in rows]
    docs_by_hash = {r["user_hash"]: r for r in rows}
    system, version, status, sha = ns.rc.load_system_prompt()

    est = estimate_usd(len(docs), ns)
    rr.budget_gate(est, "extraction benchmark")
    rec = rr.RunRecord(
        JOB, platform="modal", gpu=GPU, model=MODEL, vllm=VLLM_VERSION,
        cureallaka_commit=rr.git_sha(ns.cure),
        prompt={"file": "pipeline/extract/profile_prompt.md", "version": version,
                "status": status, "sha256": sha, "marker": ns.rc.SYSTEM_PROMPT_MARKER},
        params={"temperature": 0.0, "seed": 0, "max_tokens": MAX_TOKENS,
                "max_model_len": MAX_MODEL_LEN, "enable_thinking": False,
                "prefix_caching": True},
        request_policy="system = prompt after marker, verbatim; user = step-0 file bytes, "
                       "verbatim; model chat template; no guided decoding; repairs = the "
                       "runner's fence strip + trailing-comma strip only",
        inputs={"pack": str(pack), "pack_created_utc": manifest.get("created_utc"),
                "pack_sets": manifest.get("selection", {}).get("sets"),
                "n_docs": len(docs),
                "platforms": {p: sum(1 for d in docs if d["platform"] == p)
                              for p in ("facebook", "reddit")}},
        egress="Lane P via pack; destination = our own vLLM container on Modal "
               "(no third-party model API). Authorization lineage in docs/DATA_EGRESS.md.",
        cost_estimate_usd=est,
        cost_model={"load_s": WARM_LOAD_S if os.environ.get("AKAGRID_BENCH_WARM") else COLD_LOAD_S,
                    "per_doc_s": PER_DOC_S, "margin": EST_MARGIN},
        notes="first live run of the benchmark skeleton; score locally with --score afterwards",
    )
    rec.write()
    print(f"launching {len(docs)} docs on {GPU} with {MODEL}; estimate ${est:.2f}; record {rec.path}")

    t0 = time.time()
    try:
        result = extract_batch.remote(docs, system, MAX_TOKENS, MODEL, MAX_MODEL_LEN)
    except BaseException as exc:  # noqa: BLE001 - also SystemExit/KeyboardInterrupt from the CLI; AGENTS.md rule 6: fail loudly, record, stop
        rec.finish(status="error", error=str(exc)[:2000], wall_seconds=round(time.time() - t0, 1))
        raise
    wall = time.time() - t0

    (rec.outputs / "raw_rows.json").write_text(
        json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    totals = post_process(result, docs_by_hash, rec.outputs, ns)
    container_s = result["timing"]["container_total_s"]
    cost = container_s * rr.gpu_rate(GPU) + wall * rr.MODAL_CPU_USD_PER_CORE_SEC
    rec.finish(
        status="ran",
        cost_actual_usd=round(cost, 4),
        cost_basis="container_total_s × GPU rate + local wall × CPU rate; Modal's dashboard is authoritative",
        wall_seconds=round(wall, 1),
        timing=result["timing"],
        totals=totals,
        skipped_oversize=len(result["skipped_oversize"]),
    )
    n = totals["rows"]
    gen = result["timing"]["generate_s"] or 1
    print(f"ran {n} docs: parsed {totals['parsed']}, failed {totals['parse_failure']}, "
          f"truncated {totals['truncated']}, oversize-skipped {len(result['skipped_oversize'])}")
    print(f"load {result['timing']['model_load_s']}s, generate {gen}s "
          f"({n / gen * 3600:.0f} docs/h), cost ≈ ${cost:.3f} (est ${est:.2f})")
    print(f"next: py jobs/extraction_scale/bench_extract.py --score {rec.dir}")


# --- scoring (local, $0) ------------------------------------------------------

REFERENCE_ARMS = ("stealth_ox-alpha", "z-ai_glm-5.3-flash")


def find_references(user_hash: str, platform: str, ns) -> dict[str, dict]:
    """Reference profiles for one user, labelled by source and arm."""
    cure = ns.cure
    tag = "fb" if platform == "facebook" else "rd"
    refs: dict[str, dict] = {}
    candidates = {
        "validation": cure / "data" / "processed" / f"validation_v060_{tag}" / "profiles_calibration",
        "workingset": (cure / "data" / "processed" / ("profiles_calibration" if tag == "fb" else "reddit/profiles_calibration")),
    }
    for source, d in candidates.items():
        for arm in REFERENCE_ARMS:
            p = d / f"{user_hash}.{arm}.json"
            if p.exists():
                try:
                    refs[f"{source}:{arm}"] = json.loads(p.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    pass
    return refs


def aggregate_diff(agg: dict, d: dict, rc) -> None:
    for array in rc.MATCH_ARRAYS:
        a = agg.setdefault(array, {"users": 0, "both": 0, "bench_only": 0, "ref_only": 0,
                                   "fields": {f: [0, 0] for f in rc.LOAD_BEARING[array]}})
        k = d[array]["keys"]
        a["users"] += 1
        a["both"] += k["both"]
        a["bench_only"] += k["batch_only"]
        a["ref_only"] += k["frontier_only"]
        for f, (pairs, dis) in d[array]["field_stats"].items():
            a["fields"][f][0] += pairs
            a["fields"][f][1] += dis
    cross = d.get("_cross_field")
    agg["cross_field_placements"] = agg.get("cross_field_placements", 0) + (
        len(cross) if isinstance(cross, (list, dict)) else 0)


def rates(agg: dict) -> dict:
    out = {}
    for array, a in agg.items():
        if not isinstance(a, dict):
            continue
        union = a["both"] + a["bench_only"] + a["ref_only"]
        out[array] = {
            "users": a["users"],
            "entity_match": round(a["both"] / union, 3) if union else None,
            "bench_only": a["bench_only"], "ref_only": a["ref_only"], "both": a["both"],
            "field_disagreement": {f: (round(dis / pairs, 3) if pairs else None)
                                   for f, (pairs, dis) in a["fields"].items()},
        }
    out["cross_field_placements"] = agg.get("cross_field_placements", 0)
    return out


def score(run_dir: Path) -> None:
    ns = _local()
    rc = ns.rc
    rec = json.loads((run_dir / "record.json").read_text(encoding="utf-8"))
    prof_dir = run_dir / "outputs" / "profiles"
    profiles = {p.name.split(".", 1)[0]: json.loads(p.read_text(encoding="utf-8"))
                for p in sorted(prof_dir.glob("*.json"))}
    if not profiles:
        raise SystemExit(f"no parsed profiles under {prof_dir}")
    rows = ns.read_pack(rec["inputs"]["pack"])
    docs = {r["user_hash"]: r for r in rows if r["user_hash"] in profiles}

    per_arm: dict[str, dict] = {}
    users_with_ref = 0
    detail = {}
    for uh, prof in profiles.items():
        refs = find_references(uh, docs[uh]["platform"], ns)
        users_with_ref += bool(refs)
        detail[uh] = {}
        for label, ref in refs.items():
            d = rc.diff_user(prof, ref)
            aggregate_diff(per_arm.setdefault(label, {}), d, rc)
            detail[uh][label] = d
    (run_dir / "outputs" / "diff_detail.json").write_text(
        json.dumps(detail, indent=1, ensure_ascii=False), encoding="utf-8")

    # Privacy: the runner's two pre-scans, over the benchmark's own outputs.
    raw = ns.cure / "data" / "raw"
    privacy = {}
    for platform, map_name in (("facebook", "pseudonym_map.json"), ("reddit", "pseudonym_map_reddit.json")):
        subset = {uh: p for uh, p in profiles.items() if docs[uh]["platform"] == platform}
        if not subset:
            continue
        result, err = rc.privacy_prescan(subset, raw / map_name)
        privacy[platform] = ({"flags": len(result["flags"]), "substring_only": len(result["substring_only"]),
                              "names_scanned": result["names_scanned"]} if result else {"skipped": err})
    verbatim = 0
    for uh, prof in profiles.items():
        surface = rc.scan_surface(json.loads(docs[uh]["text"]))
        if rc.verbatim_overlap(prof, surface):
            verbatim += 1
    privacy["verbatim_overlap_profiles"] = verbatim
    privacy["verbatim_ngram"] = rc.VERBATIM_NGRAM

    totals = rec.get("totals", {})
    timing = rec.get("timing", {})
    n_in = rec["inputs"]["n_docs"]
    gen_s = timing.get("generate_s") or 0
    cost = rec.get("cost_actual_usd") or 0
    scores = {
        "run": run_dir.name, "model": rec["model"], "gpu": rec["gpu"],
        "prompt": rec["prompt"],
        "intrinsic": {
            "docs_in": n_in, "rows": totals.get("rows"), "parsed": totals.get("parsed"),
            "schema_valid_rate": round(totals.get("parsed", 0) / n_in, 3) if n_in else None,
            "truncated": totals.get("truncated"), "oversize_skipped": rec.get("skipped_oversize"),
            "fence_stripped": totals.get("fence_stripped"), "commas_stripped": totals.get("commas_stripped"),
            "int_refs_unresolvable": totals.get("int_refs_unresolvable"),
            "schema_key_violations": totals.get("schema_key_violations"),
        },
        "throughput": {
            "generate_s": gen_s, "docs_per_hour": round(totals.get("rows", 0) / gen_s * 3600) if gen_s else None,
            "model_load_s": timing.get("model_load_s"),
        },
        "cost": {
            "usd_run": cost, "usd_per_doc": round(cost / totals["rows"], 4) if totals.get("rows") else None,
            "usd_full_corpus_projection": round(cost / totals["rows"] * 11795, 2) if totals.get("rows") else None,
            "note": "projection is per-doc cost × 11,795 at this batch size; larger batches amortize model load",
        },
        "agreement": {label: rates(agg) for label, agg in per_arm.items()},
        "users_with_reference": users_with_ref,
        "privacy": privacy,
    }
    (run_dir / "scores.json").write_text(json.dumps(scores, indent=2), encoding="utf-8")
    (run_dir / "memo.md").write_text(render_memo(scores), encoding="utf-8")
    print(f"scored {len(profiles)} profiles against {len(per_arm)} reference arm(s) -> {run_dir / 'memo.md'}")


def render_memo(s: dict) -> str:
    i, t, c = s["intrinsic"], s["throughput"], s["cost"]
    lines = [
        f"# Extraction benchmark memo — {s['run']}",
        "",
        "Numbers only; no patient text. Verdict is the maintainer's (constraint 12: the",
        "extraction model never grades itself; a frontier gate reviewer that is not an",
        "extraction arm reads the profiles against source before any lane opens).",
        "",
        f"- model: `{s['model']}` on {s['gpu']}",
        f"- prompt: v{s['prompt']['version']} ({s['prompt']['status']}), sha `{s['prompt']['sha256'][:16]}…`",
        "",
        "## Intrinsic",
        "",
        "| metric | value |", "|---|---:|",
        f"| docs in | {i['docs_in']} |",
        f"| schema-valid (parsed) | {i['parsed']} ({i['schema_valid_rate']}) |",
        f"| truncated at max_tokens | {i['truncated']} |",
        f"| oversize skipped | {i['oversize_skipped']} |",
        f"| fence strips / comma strips | {i['fence_stripped']} / {i['commas_stripped']} |",
        f"| unresolvable int refs | {i['int_refs_unresolvable']} |",
        f"| schema key violations | {i['schema_key_violations']} |",
        "",
        "## Throughput and cost",
        "",
        "| metric | value |", "|---|---:|",
        f"| model load (s) | {t['model_load_s']} |",
        f"| generate (s) | {t['generate_s']} |",
        f"| docs / hour | {t['docs_per_hour']} |",
        f"| cost this run (USD) | {c['usd_run']} |",
        f"| cost / doc (USD) | {c['usd_per_doc']} |",
        f"| full-corpus projection (USD) | {c['usd_full_corpus_projection']} |",
        "",
        f"_{c['note']}_",
        "",
        "## Agreement with reference arms (cureallaka diff_user; entity match on keys, field disagreement on load-bearing fields)",
        "",
    ]
    for label, arm in s["agreement"].items():
        lines += [f"### {label}", "", "| array | users | entity match | bench-only | ref-only | field disagreement |", "|---|---:|---:|---:|---:|---|"]
        for array, r in arm.items():
            if not isinstance(r, dict):
                continue
            fd = ", ".join(f"{f}={v}" for f, v in r["field_disagreement"].items())
            lines.append(f"| {array} | {r['users']} | {r['entity_match']} | {r['bench_only']} | {r['ref_only']} | {fd} |")
        lines += [f"", f"cross-field placements: {arm.get('cross_field_placements')}", ""]
    lines += [
        "Context (OX_WORKING_SET.md, Sonnet 4.6 vs Ox, prompt v0.5.0): interventions entity match",
        "61.9% Reddit / 57.1% Facebook; dechallenge direction disagreement 23.5% / 64.0%. Two strong",
        "models disagree a lot on messy Facebook histories; read the numbers above against that, not",
        "against 100%.",
        "",
        "## Privacy pre-scans (runner's functions over the benchmark outputs)",
        "",
        "```json", json.dumps(s["privacy"], indent=2), "```",
        "",
        "## Decision (README decision rule) — owner fills in",
        "",
        "- [ ] schema-valid rate ≥ the working-set extractor's on these users",
        "- [ ] entity match and field disagreement no worse than the reference arms' spread",
        "- [ ] privacy pre-scans: zero flags, or every flag adjudicated",
        "- [ ] gate reviewer read N profiles against source: findings recorded",
        "- [ ] verdict: OPEN a self-hosted lane / STOP / RE-RUN with (model, GPU) = …",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="local, $0 paths of the benchmark")
    ap.add_argument("--score", metavar="RUN_DIR", help="score a finished run against cureallaka references")
    ap.add_argument("--estimate", action="store_true", help="print the pre-launch cost estimate and exit")
    ap.add_argument("--pack", metavar="PACK", help="pack directory or shard (with --estimate)")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    if args.score:
        score(Path(args.score))
    elif args.estimate:
        if not args.pack:
            raise SystemExit("--estimate needs --pack")
        ns = _local()
        n = len(ns.read_pack(args.pack, args.limit))
        est = estimate_usd(n, ns)
        ceiling = ns.runrec.max_job_usd()
        print(f"{n} docs on {GPU} ({ns.runrec.gpu_usd_per_hour(GPU):.2f} $/h) with {MODEL}: "
              f"estimate ${est:.2f} vs ceiling ${ceiling:.2f} → {'OK' if est <= ceiling else 'REFUSED'}")
    else:
        print(__doc__)
        raise SystemExit("run with: py -m modal run jobs/extraction_scale/bench_extract.py --pack <pack>")
