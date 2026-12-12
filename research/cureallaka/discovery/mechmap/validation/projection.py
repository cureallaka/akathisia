"""Expose the actual Graph8 record readings in the review input, read-only."""
import sys
import hashlib
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine/v8"))
import v8path  # noqa: F401,E402
from graph import edges_of  # noqa: E402
from graph2 import read_bare  # noqa: E402
from graph4 import read_measures  # noqa: E402
from graph5 import read_activity  # noqa: E402
from graph7 import population_of, SIGN_TEXT  # noqa: E402
from transmitter import sign_of  # noqa: E402

ENGINE = Path(__file__).resolve().parents[1] / "engine"
RULE_FILES = [ENGINE / "graph.py", ENGINE / "levels.py"] + [
    ENGINE / f"v{v}/graph{v}.py" for v in range(2, 9)] + [ENGINE / "v7/transmitter.py",
    Path(__file__), Path(__file__).with_name("engine_adapter.py")]
RULES_SHA256 = hashlib.sha256(json.dumps({p.relative_to(ENGINE.parent).as_posix():
    hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    for p in RULE_FILES}, sort_keys=True).encode("utf-8")).hexdigest()


def interpretation(record, classes=None):
    effective, activity, place = read_activity(record)
    effective, measures = read_measures(effective)
    effective, bare = read_bare(effective)
    edges = []
    for edge in edges_of(effective, "CLEARED"):
        fields = ("src", "dst", "relation", "sign", "state", "onset", "reversal",
                  "species", "ctx_place", "site", "reverse", "verification", "route")
        row = {k: getattr(edge, k) for k in fields}
        population = population_of(edge.src) if edge.relation == "PROJECTS_TO" else None
        transmitter = (classes or {}).get(population)
        sign = sign_of(transmitter) if transmitter else None
        row["transmitter_class"] = transmitter
        row["transmitter_sign"] = SIGN_TEXT.get(sign)
        edges.append(row)
    return {"version": "graph8-final-view/v1", "engine_rules_sha256": RULES_SHA256,
            "inferred_bridges_enabled": False,
            "effective_subject": effective["subject"],
            "effective_object": effective["object"], "activity_readings": activity,
            "measure_readings": measures, "bare_readings": list(bare), "place_set": place, "edges": edges,
            "association_context_only": record["relation"] in ("FORMS_COMPLEX", "EXPRESSED_IN")}
