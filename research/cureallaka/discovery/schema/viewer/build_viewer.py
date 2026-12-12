#!/usr/bin/env python3
"""Build the data file for the master-schema viewer (discovery/schema/viewer/).

Reads, never writes, the two places the schema lives:
  * graph/                         promoted nodes and edges (Gate 0 checked)
  * discovery/schema/g0/v2/staged  G0 v2 staged nodes and edges (panel-cleared, NOT promoted; box B1 unticked)
and, when present, the gitignored resolver caches (work/*ground-raw.jsonl, .cache/**/pmid, swarm/.cache)
for PubMed titles. No network, no model calls, no OpenEvidence prose: staged edges carry only
their triple, labels, PMID and bibliographic metadata. Deterministic: two runs write identical bytes.

  py -B discovery/schema/viewer/build_viewer.py          # writes viewer/data.js
  py -B discovery/schema/viewer/build_viewer.py --check  # exits 1 if data.js is stale
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]  # cureallaka/
GRAPH = ROOT / "graph"
STAGED = ROOT / "discovery" / "schema" / "g0" / "v2" / "staged"
TF = ROOT / "discovery" / "schema" / "g0" / "v3" / "staged" / "tf.jsonl"  # triple-faithfulness results, when the v3 pass has run
GROUND_RAWS = [ROOT / "discovery" / "schema" / "work" / "g0" / "ground-raw.jsonl",
               ROOT / "discovery" / "schema" / "work" / "ground-raw.jsonl"]
RESOLVER_CACHES = [ROOT / "discovery" / "schema" / ".cache" / "resolver" / "pmid",
                   ROOT / "discovery" / "schema" / ".cache" / "g0" / "resolver" / "pmid",
                   ROOT / "swarm" / ".cache" / "resolver" / "pmid"]
OUT = HERE / "data.js"

WINGS = [
    ("1", "Molecules", "receptors, transporters, channels, enzymes, signalling and iron-handling proteins"),
    ("2", "Cell types", "neuronal and glial populations and what changes in them"),
    ("3", "Circuits", "regions and the connections between them"),
    ("4", "Whole systems", "neurotransmitter and body-wide systems taken as a whole"),
    ("5", "Subjective experience", "the inner restlessness, dysphoria and urge to move"),
    ("6", "Motor signs", "the observable movements and how they are measured"),
    ("7", "Time course and persistence", "onset, dose effects, duration, and akathisia that outlasts the drug"),
    ("8", "Readouts", "measurements, scales, imaging and biomarkers"),
    ("9", "Drugs and targets", "drugs that cause or relieve akathisia and the target each acts through"),
]
FORMS = ["ACUTE", "TARDIVE", "WITHDRAWAL_EMERGENT", "PERSISTENT_POST_WITHDRAWAL", "CHRONIC_UNSPECIFIED",
         "MIXED", "UNCLASSIFIABLE", "DISAGREE", "NOT_LABELLED"]
STAGES = ["INDUCTION", "MAINTENANCE", "PERSISTENCE", "MIXED", "NOT_STATED", "NOT_APPLICABLE", "NOT_LABELLED"]
FM = re.compile(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", re.S)


def read_md(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    m = FM.match(text)
    if not m:
        return {}, text
    return (yaml.safe_load(m.group(1)) or {}), m.group(2)


def first_para(body: str) -> str | None:
    for block in re.split(r"\n\s*\n", body.strip()):
        b = block.strip()
        if b and not b.startswith("#"):
            return re.sub(r"\s+", " ", b)[:600]
    return None


def jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def kind_of_graph_type(t: str) -> str:
    return {"receptor": "PROTEIN", "compound": "COMPOUND", "mechanism": "MECHANISM", "readout": "READOUT",
            "phenotype": "PHENOTYPE", "circuit": "REGION", "celltype": "CELL_TYPE", "pathway": "PROCESS"}.get(t, (t or "OTHER").upper())


def main() -> int:
    nodes: dict[str, dict] = {}
    for p in sorted(GRAPH.glob("*/*.md")):
        if p.parent.name in ("edges", "_templates"):
            continue
        fm, body = read_md(p)
        nid = fm.get("id")
        if not nid:
            continue
        nodes[str(nid)] = {
            "id": str(nid), "label": fm.get("title") or str(nid), "kind": kind_of_graph_type(fm.get("type")),
            "gtype": fm.get("type"), "status": fm.get("status"), "aliases": fm.get("aliases") or [],
            "xref": fm.get("external_ids") or {}, "promoted": True, "staged": False, "wings": [],
            "local": False, "summary": first_para(body),
        }

    edges: list[dict] = []
    for p in sorted((GRAPH / "edges").glob("E-*.md")):
        fm, body = read_md(p)
        ver = fm.get("verification") or {}
        reg = ver.get("registration")
        grounding = []
        for g in fm.get("grounding") or []:
            if isinstance(g, dict):
                for k, v in g.items():
                    grounding.append({"scheme": str(k), "id": str(v)})
        pmids = [g["id"] for g in grounding if g["scheme"] == "pmid"]
        edges.append({
            "id": str(fm.get("id")), "src": "promoted", "from": str(fm.get("from")), "to": str(fm.get("to")),
            "relation": fm.get("relation"), "polarity": fm.get("polarity"), "epistemic": fm.get("epistemic"),
            "tier": fm.get("tier"), "form": fm.get("clinical_form") or "NOT_LABELLED",
            "stage": fm.get("causal_stage") if fm.get("causal_stage") in STAGES else ("NOT_LABELLED" if not fm.get("causal_stage") else "NOT_STATED"),
            "species": fm.get("model_system"), "scope": None, "claim_type": None,
            "effect_class": None, "pmids": pmids, "grounding": grounding,
            "wings": ["8"] if reg == "schema-wing8-pilot-v1" else [],
            "registration": reg, "panel_state": ver.get("panel_state"), "quote_status": ver.get("quote_check"),
            "asserted_by": fm.get("asserted_by"), "source_class": fm.get("source_class"),
            "human_evidence": fm.get("human_akathisia_evidence"), "provenance": fm.get("provenance"),
            "text": first_para(body), "load_bearing": None, "perturbation": None,
        })
        for end in (fm.get("from"), fm.get("to")):
            if end and str(end) not in nodes:
                nodes[str(end)] = {"id": str(end), "label": str(end), "kind": "OTHER", "promoted": True, "staged": False,
                                   "wings": [], "local": False, "missing_file": True}

    for n in jsonl(STAGED / "nodes.jsonl"):
        cur = nodes.get(n["id"])
        if cur:
            cur["staged"] = True
            cur["wings"] = sorted(set(cur["wings"]) | set(n.get("wings") or []))
            cur.setdefault("names_seen", n.get("names_seen") or [])
        else:
            nodes[n["id"]] = {
                "id": n["id"], "label": n.get("label") or (n.get("names_seen") or [n["id"]])[0], "kind": n.get("kind"),
                "names_seen": n.get("names_seen") or [], "promoted": False, "staged": True,
                "wings": sorted(n.get("wings") or []), "local": bool(n.get("local")),
            }

    tf = {r["edge_id"]: r for r in jsonl(TF)}
    for e in jsonl(STAGED / "edges.jsonl"):
        lab = e.get("labels") or {}
        edges.append({
            "id": e["edge_id"], "src": "staged", "from": e["from_id"], "to": e["to_id"], "relation": e["relation"],
            "polarity": e["polarity"], "epistemic": e["epistemic"], "tier": e.get("tier_cap"),
            "form": lab.get("clinical_form") or "NOT_LABELLED", "oe_form": e.get("oe_form"),
            "stage": e.get("oe_stage") or "NOT_LABELLED", "species": lab.get("species"), "scope": lab.get("scope"),
            "design": lab.get("design"), "claim_type": e.get("claim_type"), "effect_class": e.get("effect_class"),
            "perturbation": e.get("perturbation"), "pmids": [e["pmid"]] if e.get("pmid") else [],
            "grounding": [{"scheme": "pmid", "id": e["pmid"]}] if e.get("pmid") else [],
            "wings": sorted(e.get("wings") or []), "registration": e.get("registration"),
            "panel_state": e.get("panel_state"), "quote_status": e.get("quote_status"),
            "load_bearing": e.get("load_bearing"), "n_leads": len(e.get("lead_ids") or []), "runs": e.get("runs") or [],
            "panel": e.get("panel"), "text": None,
            "tf_state": (tf.get(e["edge_id"]) or {}).get("tf_state"),
            "tf_problem": (tf.get(e["edge_id"]) or {}).get("tf_problem"),
        })

    # wings for nodes from the edges that touch them (promoted wing-8 nodes get "8")
    touch: dict[str, set] = {}
    for e in edges:
        for end in (e["from"], e["to"]):
            touch.setdefault(end, set()).update(e["wings"])
    for nid, n in nodes.items():
        n["wings"] = sorted(set(n.get("wings") or []) | touch.get(nid, set()))
        n["degree"] = sum(1 for e in edges if e["from"] == nid or e["to"] == nid)

    pubs: dict[str, dict] = {}
    wanted = {p for e in edges for p in e["pmids"]}

    def take(pm: str, rec: dict | None) -> None:
        if pm in wanted and pm not in pubs and rec and rec.get("title"):
            pubs[pm] = {"title": rec.get("title"), "journal": rec.get("journal"), "year": rec.get("source_published"),
                        "authors": (rec.get("authors") or [])[:3], "n_authors": rec.get("author_count"),
                        "types": rec.get("publication_types") or []}

    # PubMed esummary records already fetched by the resolvers (gitignored caches; bibliographic only)
    for src in GROUND_RAWS:
        for r in jsonl(src):
            take(str(r.get("pmid") or ""), r.get("record"))
    for cache in RESOLVER_CACHES:
        for p in sorted(cache.glob("*.json")) if cache.exists() else []:
            try:
                j = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if isinstance(j, dict) and j.get("ok"):
                take(str(j.get("id") or p.stem), j.get("record"))

    edges.sort(key=lambda e: (e["src"] != "staged", e["id"]))
    node_list = sorted((n for n in nodes.values() if n["degree"] > 0 or n.get("staged")), key=lambda n: n["id"])
    data = {
        "banner": "Master schema of akathisia pathophysiology: promoted graph/ content plus G0 v2 staged edges. "
                  "Staged edges are panel-cleared and human-unverified, and are NOT in graph/ (box B1 unticked). "
                  "Not treatment guidance.",
        "generated_by": "discovery/schema/viewer/build_viewer.py",
        "sources": {
            "graph/edges": len(list((GRAPH / "edges").glob("E-*.md"))),
            "g0/v2/staged/edges.jsonl": sha(STAGED / "edges.jsonl"),
            "g0/v2/staged/nodes.jsonl": sha(STAGED / "nodes.jsonl"),
            "pubmed_titles_from_cache": bool(pubs),
            "g0/v3/staged/tf.jsonl": sha(TF) if TF.exists() else None,
        },
        "wings": [{"id": w, "name": n, "covers": c} for w, n, c in WINGS],
        "forms": FORMS, "stages": STAGES,
        "nodes": node_list, "edges": edges, "pubs": pubs,
    }
    text = ("// Generated by discovery/schema/viewer/build_viewer.py; do not edit by hand.\n"
            "// Staged edges are panel-cleared, human-unverified and not promoted. Not treatment guidance.\n"
            "window.SCHEMA = " + json.dumps(data, ensure_ascii=False, sort_keys=True, default=str) + ";\n")
    if "--check" in sys.argv:
        cur = OUT.read_bytes().decode("utf-8").replace("\r\n", "\n") if OUT.exists() else ""  # autocrlf-safe
        if cur != text:
            print("viewer/data.js is stale: re-run build_viewer.py", file=sys.stderr)
            return 1
        print("viewer/data.js is current")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(node_list)} nodes, {len(edges)} edges "
          f"({sum(e['src'] == 'staged' for e in edges)} staged), {len(pubs)} PubMed titles, {len(text) / 1e6:.2f} MB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
