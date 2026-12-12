"""Embed the PubMed corpus and retrieve top-k abstracts per claim (Lane O, job 2, step 2).

Dense retrieval with an open-weight embedding model on a Modal GPU. The index
(float16 matrix + PMID list) lives on the `akagrid-lit` volume so later
searches — akapath citation backfill, akasynth source hunting — reuse it
without re-embedding.

Usage:
    py -m modal run jobs/lit_index/embed_index.py --corpus out/lit/<stamp>/corpus.jsonl --gold out/lit/<stamp>/gold.json [--k 50]
    py -m modal run jobs/lit_index/embed_index.py --search-index <index_name> --queries my_queries.json [--k 20]
    then:  py jobs/lit_index/eval_recall.py runs/<stamp>_lit-index

`--queries` is a JSON list of {"id": "...", "text": "..."}; gold.json entries
work as-is (their `claim` is the query text).

Environment (read on this machine only — values cross into the container as
function arguments, because Modal does not propagate env vars):
    AKAGRID_EMBED_MODEL  default Qwen/Qwen3-Embedding-0.6B (Apache-2.0, 1024-d, 32k ctx)
    AKAGRID_EMBED_GPU    default L4
    AKAGRID_MAX_JOB_USD  budget ceiling (default 5); a 50k-abstract index costs well under $1
    PYTHONUTF8=1         required on Windows (Modal's CLI output)

Module-level code also runs inside the container; local imports stay inside
local code paths.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import modal

MODEL = os.environ.get("AKAGRID_EMBED_MODEL", "Qwen/Qwen3-Embedding-0.6B")
GPU = os.environ.get("AKAGRID_EMBED_GPU", "L4")
ST_VERSION = "5.2.3"  # PyPI 2026-02-17, verified 2026-09-18; needs transformers 5.x
JOB = "lit-index"
TASK = ("Given a scientific claim about the mechanism, cause, or treatment of akathisia, "
        "retrieve the PubMed abstract that supports, tests, or contradicts it")
MAX_SEQ = 1024          # abstracts run ~300 tokens; 1024 keeps long structured ones intact
COLD_LOAD_S = 240       # torch import + 1.2 GB weight download on a cold cache
DOCS_PER_S = 40         # conservative L4 fp16 figure for ~300-token texts
EST_MARGIN = 1.25

lit_vol = modal.Volume.from_name("akagrid-lit", create_if_missing=True)
hf_cache = modal.Volume.from_name("akagrid-hf-cache", create_if_missing=True)

image = (
    modal.Image.debian_slim(python_version="3.12")
    .uv_pip_install(f"sentence-transformers=={ST_VERSION}", "huggingface_hub[hf_transfer]")
    .env({"HF_XET_HIGH_PERFORMANCE": "1", "HF_HUB_CACHE": "/hf-cache"})
)

app = modal.App("akagrid-lit-index", image=image)


def _load_model(model_id: str):
    import torch
    from sentence_transformers import SentenceTransformer

    m = SentenceTransformer(model_id, model_kwargs={"torch_dtype": torch.float16},
                            tokenizer_kwargs={"padding_side": "left"})
    m.max_seq_length = MAX_SEQ
    return m


@app.function(gpu=GPU, timeout=2 * 60 * 60, volumes={"/lit": lit_vol, "/hf-cache": hf_cache})
def build_index(corpus_name: str, index_name: str, model_id: str, batch_size: int = 64) -> dict:
    """Embed every record of /lit/corpus/<corpus_name> into /lit/index/<index_name>/."""
    import numpy as np

    t0 = time.monotonic()
    rows = [json.loads(line) for line in open(f"/lit/corpus/{corpus_name}", encoding="utf-8") if line.strip()]
    texts = [f"{r.get('title', '')}\n{r.get('abstract', '')}".strip() for r in rows]
    model = _load_model(model_id)
    t1 = time.monotonic()
    emb = model.encode(texts, batch_size=batch_size, normalize_embeddings=True,
                       convert_to_numpy=True, show_progress_bar=False)
    t2 = time.monotonic()
    out = Path("/lit/index") / index_name
    out.mkdir(parents=True, exist_ok=True)
    np.save(out / "emb.npy", emb.astype(np.float16))
    (out / "ids.json").write_text(json.dumps([r["pmid"] for r in rows]), encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({
        "model": model_id, "dim": int(emb.shape[1]), "n": len(rows), "corpus": corpus_name,
        "max_seq_length": MAX_SEQ, "normalized": True, "dtype": "float16",
    }), encoding="utf-8")
    lit_vol.commit()
    return {"n": len(rows), "dim": int(emb.shape[1]),
            "timing": {"model_load_s": round(t1 - t0, 1), "embed_s": round(t2 - t1, 1),
                       "container_total_s": round(time.monotonic() - t0, 1)}}


@app.function(gpu=GPU, timeout=30 * 60, volumes={"/lit": lit_vol, "/hf-cache": hf_cache})
def search(index_name: str, queries: list[dict], k: int, model_id: str) -> dict:
    """Top-k PMIDs per query by cosine similarity against a built index.

    A query may carry `true_pmid` (gold pairs); the result then says whether
    that PMID is in the index at all, so the evaluator can separate
    "not retrieved" from "not indexed".
    """
    import numpy as np
    import torch

    t0 = time.monotonic()
    lit_vol.reload()
    idx = Path("/lit/index") / index_name
    emb = torch.from_numpy(np.load(idx / "emb.npy")).to("cuda")
    ids = json.loads((idx / "ids.json").read_text(encoding="utf-8"))
    id_set = set(ids)
    model = _load_model(model_id)
    q_texts = [f"Instruct: {TASK}\nQuery:{q['text']}" for q in queries]
    q = model.encode(q_texts, batch_size=32, normalize_embeddings=True,
                     convert_to_tensor=True, show_progress_bar=False).to(emb.dtype)
    scores = q @ emb.T
    top = torch.topk(scores, k=min(k, emb.shape[0]), dim=1)
    results = []
    for qi, query in enumerate(queries):
        hits = [{"pmid": ids[j], "score": round(float(s), 4)}
                for s, j in zip(top.values[qi].tolist(), top.indices[qi].tolist())]
        row = {"id": query["id"], "hits": hits}
        if query.get("true_pmid"):
            row["true_pmid_indexed"] = query["true_pmid"] in id_set
        results.append(row)
    return {"index": index_name, "k": k, "n_indexed": len(ids), "results": results,
            "timing": {"container_total_s": round(time.monotonic() - t0, 1)}}


# --- local side ---------------------------------------------------------------

def _root() -> Path:
    """Repo root, computed only on the local side: inside the container this
    file is mounted at /root/<name>.py and has no third parent (measured
    2026-09-19, runs/20260919T034619Z_lit-index)."""
    return Path(__file__).resolve().parents[2]


@app.local_entrypoint()
def main(corpus: str = "", gold: str = "", queries: str = "", search_index: str = "", k: int = 50) -> None:
    sys.path.insert(0, str(_root()))
    from lib import runrec as rr

    if not corpus and not search_index:
        raise SystemExit("pass --corpus <corpus.jsonl> (build + search) or --search-index <name> (search only)")

    qlist: list[dict] = []
    gold_rows: list[dict] = []
    if gold:
        gold_rows = json.loads(Path(gold).read_text(encoding="utf-8"))
        qlist += [{"id": g["id"], "text": g["claim"], "true_pmid": g["pmid"]} for g in gold_rows]
    if queries:
        qlist += [{"id": q["id"], "text": q["text"]} for q in json.loads(Path(queries).read_text(encoding="utf-8"))]
    if not qlist:
        raise SystemExit("nothing to search: pass --gold and/or --queries")

    n_docs = 0
    index_name = search_index
    if corpus:
        cp = Path(corpus)
        n_docs = sum(1 for line in cp.open(encoding="utf-8") if line.strip())
        index_name = search_index or f"{cp.parent.name}_{MODEL.split('/')[-1]}"
    est_s = (COLD_LOAD_S + n_docs / DOCS_PER_S) + (COLD_LOAD_S if not corpus else 60)
    est = round(est_s * rr.gpu_rate(GPU) * EST_MARGIN, 3)
    rr.budget_gate(est, "literature index")

    rec = rr.RunRecord(
        JOB, platform="modal", gpu=GPU, model=MODEL, sentence_transformers=ST_VERSION,
        lane="O (open data)", inputs={"corpus": corpus or None, "n_docs": n_docs, "gold": gold or None,
                                     "queries": queries or None, "n_queries": len(qlist),
                                     "index": index_name, "k": k},
        params={"task_instruction": TASK, "max_seq_length": MAX_SEQ, "normalized": True},
        cost_estimate_usd=est, notes="build_index (if --corpus) then search; eval locally with eval_recall.py",
    )
    rec.write()
    print(f"index {index_name}: {n_docs} docs, {len(qlist)} queries on {GPU}; estimate ${est:.2f}; record {rec.path}")

    t0 = time.time()
    build = None
    try:
        if corpus:
            cp = Path(corpus)
            with lit_vol.batch_upload(force=True) as batch:
                batch.put_file(str(cp), f"/corpus/{index_name}.jsonl")
            build = build_index.remote(f"{index_name}.jsonl", index_name, MODEL)
            print(f"built: {build['n']} x {build['dim']} in {build['timing']['embed_s']}s "
                  f"(load {build['timing']['model_load_s']}s)")
        result = search.remote(index_name, qlist, k, MODEL)
    except BaseException as exc:  # noqa: BLE001 - also SystemExit/KeyboardInterrupt from the CLI; fail loudly, record, stop
        rec.finish(status="error", error=str(exc)[:2000], wall_seconds=round(time.time() - t0, 1))
        raise
    wall = time.time() - t0

    by_id = {g["id"]: g for g in gold_rows}
    for r in result["results"]:
        g = by_id.get(r["id"])
        if g:
            r.update(tier=g["tier"], true_pmid=g["pmid"], slug=g["slug"], entry=g["entry"])
    (rec.outputs / "topk.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    gpu_s = (build["timing"]["container_total_s"] if build else 0) + result["timing"]["container_total_s"]
    cost = gpu_s * rr.gpu_rate(GPU) + wall * rr.MODAL_CPU_USD_PER_CORE_SEC
    rec.finish(status="ran", cost_actual_usd=round(cost, 4), wall_seconds=round(wall, 1),
               n_indexed=result.get("n_indexed"),
               timing={"build": build["timing"] if build else None, "search": result["timing"]},
               cost_basis="container seconds x GPU rate + local wall x CPU rate; dashboard is authoritative")
    print(f"searched {len(qlist)} queries (k={k}) in {wall:.0f}s wall, cost ~ ${cost:.3f} (est ${est:.2f})")
    print(f"next: py jobs/lit_index/eval_recall.py {rec.dir}")


if __name__ == "__main__":
    sys.path.insert(0, str(_root()))
    import lib.runrec  # noqa: E402,F401  (console encoding safety)
    print(__doc__)
    raise SystemExit("run with: py -m modal run jobs/lit_index/embed_index.py --corpus <corpus.jsonl> --gold <gold.json>")
