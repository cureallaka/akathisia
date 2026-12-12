#!/usr/bin/env python3
"""Build the append-only, offline akagen HYPOTHESIS graph.

Only consensus artifacts supply graph relationships. asks.json supplies optional
run metadata, never additional denominator members. Aggregate explains edges do
not imply run-specific support.

directions_by_run maps namespaced run IDs to sorted arrays of as-given values.
Scalar display fields come from the earliest source, with source-ID tie-breaking.
Observations retain differing source metadata without overwriting it.
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import tempfile


SCHEMA_VERSION = "akagen-graph/1.0"
GRAPH_ID = "akagen-primary"
LANE = "HYPOTHESIS"
DEFAULT_NAMESPACE = "akagen-ensemble"
MECHANISM_PREFIX = "akagen-mechanisms/v1:"
SYMPTOM_PREFIX = "akagen-symptoms/v1:"
TEMPLATE_MARKER = "/*__GRAPH_DATA__*/null"
DISCLAIMER = (
    "HYPOTHESIS: This graph contains source-reported, model-generated hypotheses. "
    "Run agreement measures model consistency, not biological validity, and may "
    "reflect shared model bias. Extractor agreement measures pipeline stability. "
    "Citations are retained as given and have not been verified. Graph proximity "
    "is a layout consequence, not evidence of causation. This is not medical "
    "advice or treatment guidance."
)

NODE_LIST_FIELDS = (
    "systems",
    "run_ids",
    "source_ids",
    "intervention_directions",
    "extractor_confirmed_run_ids",
)
DISPLAY_FIELDS = ("direction", "target", "tier_as_given", "test")
OBSERVATION_FIELDS = (
    "id",
    "name",
    "label",
    "slug",
    "system",
    "target",
    "runs",
    "n_runs",
    "direction",
    "direction_conflict",
    "directions",
    "intervention_directions",
    "tier",
    "n_claim_variants",
    "extractors",
    "extractor_confirmed_runs",
    "literature_anchored",
    "test",
)
TIMESTAMP_FIELDS = frozenset(
    {
        "generated_at",
        "generated_at_utc",
        "registered_at",
        "completed_at",
        "first_seen",
        "last_seen",
    }
)


class BuildError(ValueError):
    """An input, integrity, or artifact-building error."""


def _object(value, where):
    if not isinstance(value, dict):
        raise BuildError(f"{where}: expected a JSON object")
    return value


def _array(value, where):
    if not isinstance(value, list):
        raise BuildError(f"{where}: expected a JSON array")
    return value


def _text(value, where, *, nullable=False, nonempty=False):
    if value is None and nullable:
        return None
    if isinstance(value, bool):
        raise BuildError(f"{where}: expected a string")
    if isinstance(value, (int, float)):
        # tolerates older oe_ensemble.mjs manifests that wrote local run
        # numbers as integers; canonical form is a string
        value = str(value)
    if not isinstance(value, str):
        raise BuildError(f"{where}: expected a string")
    if nonempty and not value.strip():
        raise BuildError(f"{where}: expected a nonempty string")
    return value


def _strings(value, where):
    return [
        _text(item, f"{where}[{index}]", nonempty=True)
        for index, item in enumerate(_array(value, where))
    ]


def _boolean(value, where, *, nullable=False):
    if value is None and nullable:
        return None
    if not isinstance(value, bool):
        raise BuildError(f"{where}: expected a boolean")
    return value


def _timestamp(value, where):
    if value is None:
        return None
    _text(value, where, nonempty=True)
    try:
        datetime.fromisoformat(value)
    except ValueError as exc:
        raise BuildError(f"{where}: invalid ISO timestamp {value!r}") from exc
    # Preserve the supplied ISO representation for lexical min/max comparisons.
    return value


def _canonical_json(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
        allow_nan=False,
    )


def _unique_records(records):
    by_json = {_canonical_json(record): record for record in records}
    return [by_json[key] for key in sorted(by_json)]


def _reject_constant(value):
    raise BuildError(f"non-JSON numeric constant {value!r}")


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise BuildError(f"duplicate JSON object key {key!r}")
        result[key] = value
    return result


def _read_json(path):
    path = Path(path)
    try:
        raw = path.read_bytes()
    except FileNotFoundError as exc:
        raise BuildError(f"Missing required JSON file: {path}") from exc
    except OSError as exc:
        raise BuildError(f"Cannot read {path}: {exc}") from exc
    try:
        value = json.loads(
            raw.decode("utf-8-sig"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except (UnicodeError, ValueError) as exc:
        raise BuildError(f"Corrupt JSON in {path}: {exc}") from exc
    return _object(value, str(path)), raw


def _optional_json(path):
    path = Path(path)
    if not path.exists() and not path.is_symlink():
        return None
    return _read_json(path)[0]


def _diagnostic(code, entity_id, message, source_id=None):
    result = {"code": code, "entity_id": entity_id, "message": message}
    if source_id is not None:
        result["source_id"] = source_id
    return result


def load_source_manifest(run_dir):
    path = Path(run_dir) / "graph_source.json"
    manifest = _optional_json(path)
    namespace = (
        DEFAULT_NAMESPACE
        if manifest is None
        else manifest.get("namespace", DEFAULT_NAMESPACE)
    )
    return {
        "namespace": _text(
            namespace, f"{path}: namespace", nonempty=True
        )
    }


def load_consensus(run_dir):
    """Read immutable inputs and hash the exact consensus.json file bytes."""
    run_dir = Path(run_dir)
    path = run_dir / "consensus.json"
    consensus, raw = _read_json(path)
    manifest = load_source_manifest(run_dir)
    asks = _optional_json(run_dir / "asks.json")
    meta = _object(consensus.get("meta", {}), f"{path}: meta")
    generated_at = meta.get("generated_at")
    if generated_at is None:
        # Existing aggregate.py artifacts use this spelling.
        generated_at = meta.get("generated_at_utc")
    generated_at = _timestamp(generated_at, f"{path}: meta.generated_at")
    return {
        "consensus": consensus,
        "asks": asks,
        "source": {
            "id": hashlib.sha256(raw).hexdigest(),
            "namespace": manifest["namespace"],
            "path_hint": path.resolve().as_posix(),
            "generated_at": generated_at,
            "runs": 0,
        },
    }


def _systems(value, where):
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    return sorted(set(_strings(value, where)))


def _direction_values(value, where):
    values = value if isinstance(value, list) else [value]
    for index, item in enumerate(values):
        _text(item, f"{where}[{index}]", nullable=True)
    # A supplied null is preserved, but is not a known direction for conflict.
    return _unique_records(values)


def _directions(value, where, namespace=None):
    result = {}
    for run_id, direction in sorted(_object(value, where).items()):
        _text(run_id, f"{where}: run ID", nonempty=True)
        key = f"{namespace}/{run_id}" if namespace is not None else run_id
        result[key] = _direction_values(direction, f"{where}.{run_id}")
    return result


def _merge_text_records(records, where):
    by_text = defaultdict(list)
    for index, record in enumerate(records):
        context = f"{where}[{index}]"
        record = _object(record, context)
        text = _text(record.get("text"), f"{context}.text")
        refs = _array(record.get("refs"), f"{context}.refs")
        for ref_index, ref in enumerate(refs):
            ref = _object(ref, f"{context}.refs[{ref_index}]")
            _text(ref.get("label"), f"{context}.refs[{ref_index}].label")
        by_text[text].extend(refs)
    return [
        {"text": text, "refs": _unique_records(by_text[text])}
        for text in sorted(by_text)
    ]


def _normalize_text_records(record, field, where):
    result = []
    for index, item in enumerate(
        _array(record.get(field, []), f"{where}.{field}")
    ):
        context = f"{where}.{field}[{index}]"
        item = _object(item, context)
        text = _text(item.get("text"), f"{context}.text")
        if field == "why_quotes":
            labels = [_text(item.get("source"), f"{context}.source")]
        else:
            labels = _strings(item.get("sources", []), f"{context}.sources")
        result.append({"text": text, "refs": [{"label": label} for label in labels]})
    return _merge_text_records(result, f"{where}.{field}")


def _new_node(node_id, kind, label, source, record, record_path):
    return {
        "id": node_id,
        "kind": kind,
        "label": label,
        "aliases": [],
        "systems": [],
        "run_ids": [],
        "source_ids": [source["id"]],
        "direction": None,
        "direction_conflict": False,
        "directions_by_run": {},
        "target": None,
        "intervention_directions": [],
        "tier_as_given": None,
        "literature_anchored": None,
        "extractor_confirmed_run_ids": [],
        "test": None,
        "why_quotes": [],
        "citations": [],
        "first_seen": source["generated_at"],
        "last_seen": source["generated_at"],
        "observations": [
            {
                "source_id": source["id"],
                "record_path": record_path,
                "generated_at": source["generated_at"],
                "as_given": {
                    key: record[key]
                    for key in OBSERVATION_FIELDS
                    if key in record
                },
            }
        ],
    }


def _edge_id(source, target):
    identity = _canonical_json(["explains", source, target, ""])
    return "akagen-edges/v1:" + hashlib.sha256(identity.encode("utf-8")).hexdigest()


def _new_edge(source_node, target_node, source):
    return {
        "id": _edge_id(source_node, target_node),
        "kind": "explains",
        "source": source_node,
        "target": target_node,
        # Keep semantic endpoint order even though the v1 viewer is undirected.
        "directed": False,
        "attribution": "aggregate-only",
        "run_ids": None,
        "source_ids": [source["id"]],
        "first_seen": source["generated_at"],
        "last_seen": source["generated_at"],
    }


def _check_count(record, key, actual, where, diagnostics, source_id, entity_id):
    if key not in record:
        return
    supplied = record[key]
    if type(supplied) is not int or supplied < 0:
        raise BuildError(f"{where}.{key}: expected a nonnegative integer")
    if supplied != actual:
        diagnostics.append(
            _diagnostic(
                "run_count_mismatch", entity_id,
                f"{where}.{key} is {supplied}, but there are {actual} distinct "
                "explicit run IDs; the supplied count is not used.",
                source_id,
            )
        )


def _run_metadata(asks, local_runs, namespace, source, diagnostics):
    """Use asks only to enrich explicitly aggregated runs."""
    profile = None
    by_run = defaultdict(list)
    if asks is not None:
        profile = _text(asks.get("profile"), "asks.json.profile", nullable=True)
        for index, item in enumerate(_array(asks.get("asks", []), "asks.json.asks")):
            item = _object(item, f"asks.json.asks[{index}]")
            local_id = _text(
                item.get("run"), f"asks.json.asks[{index}].run", nonempty=True
            )
            if "status" in item:
                _text(item["status"], f"asks.json.asks[{index}].status", nullable=True)
            if "completed_at" in item:
                _timestamp(
                    item["completed_at"], f"asks.json.asks[{index}].completed_at"
                )
            by_run[local_id].append(item)

    runs = []
    unsuccessful = {
        "failed", "failure", "error", "pending", "queued", "running",
        "cancelled", "canceled", "timeout",
    }
    for local_id in sorted(local_runs):
        run_id = f"{namespace}/{local_id}"
        records = by_run.get(local_id, [])
        statuses = sorted(
            {item["status"] for item in records if item.get("status") is not None}
        )
        if statuses and all(status.lower() in unsuccessful for status in statuses):
            diagnostics.append(
                _diagnostic(
                    "asks_status_disagrees", run_id,
                    "Consensus explicitly includes this run, but asks.json "
                    f"reports only unsuccessful or unfinished statuses: {statuses!r}. "
                    "Consensus membership is retained.",
                    source["id"],
                )
            )
        completion_times = [
            item["completed_at"]
            for item in records
            if item.get("completed_at") is not None
        ]
        runs.append(
            {
                "id": run_id,
                "profile": profile,
                # Aggregation time is not necessarily a run's completion time.
                "completed_at": min(completion_times) if completion_times else None,
                "source_id": source["id"],
                "source_ids": [source["id"]],
            }
        )
    return runs


def normalize_consensus(loaded):
    """Translate a full consensus artifact into the v1 graph subset."""
    data = loaded["consensus"]
    source = dict(loaded["source"])
    source_id = source["id"]
    namespace = source["namespace"]
    where = source["path_hint"]
    diagnostics = []

    if "clusters" not in data:
        raise BuildError(
            f"{where}: missing full clusters array; reduced shape documents "
            "are not consensus artifacts"
        )
    clusters = _array(data["clusters"], f"{where}: clusters")
    symptoms = _array(data.get("symptoms", []), f"{where}: symptoms")
    summary = _object(data.get("summary", {}), f"{where}: summary")
    summary_runs = set(
        _strings(summary.get("runs", []), f"{where}: summary.runs")
    )
    local_runs = set(summary_runs)
    _check_count(
        summary, "n_runs", len(summary_runs), "summary",
        diagnostics, source_id, None,
    )

    if source["generated_at"] is None:
        diagnostics.append(
            _diagnostic(
                "missing_source_timestamp", None,
                "Source has neither meta.generated_at nor meta.generated_at_utc; "
                "unknown history dates remain null rather than using file or "
                "build timestamps.",
                source_id,
            )
        )

    nodes = {}
    cluster_pairs = set()
    symptom_pairs = set()
    explains_pointers = {}

    for index, symptom in enumerate(symptoms):
        context = f"{where}: symptoms[{index}]"
        symptom = _object(symptom, context)
        local_id = _text(symptom.get("id"), f"{context}.id", nonempty=True)
        node_id = SYMPTOM_PREFIX + local_id
        if node_id in nodes:
            raise BuildError(f"{context}: duplicate symptom ID {local_id!r}")
        label = _text(symptom.get("label", local_id), f"{context}.label")
        nodes[node_id] = _new_node(
            node_id, "symptom", label, source, symptom, f"/symptoms/{index}"
        )
        # Aggregate symptom membership does not supply symptom run attribution.
        for mechanism_index, mechanism in enumerate(
            _array(symptom.get("mechanisms", []), f"{context}.mechanisms")
        ):
            mechanism = _object(
                mechanism, f"{context}.mechanisms[{mechanism_index}]"
            )
            mechanism_id = _text(
                mechanism.get("id"),
                f"{context}.mechanisms[{mechanism_index}].id",
                nonempty=True,
            )
            symptom_pairs.add((MECHANISM_PREFIX + mechanism_id, node_id))

    for index, cluster in enumerate(clusters):
        context = f"{where}: clusters[{index}]"
        cluster = _object(cluster, context)
        local_id = _text(cluster.get("id"), f"{context}.id", nonempty=True)
        node_id = MECHANISM_PREFIX + local_id
        if node_id in nodes:
            raise BuildError(f"{context}: duplicate cluster ID {local_id!r}")
        if "runs" not in cluster:
            raise BuildError(
                f"{context}: missing runs array; run provenance cannot be "
                "synthesized from n_runs"
            )
        mentions = set(_strings(cluster["runs"], f"{context}.runs"))
        local_runs.update(mentions)
        confirmed = set(
            _strings(
                cluster.get("extractor_confirmed_runs", []),
                f"{context}.extractor_confirmed_runs",
            )
        )
        raw_directions = _object(cluster.get("directions", {}), f"{context}.directions")
        directions = _directions(raw_directions, f"{context}.directions", namespace)
        additional_ids = confirmed | set(raw_directions)
        local_runs.update(additional_ids)

        for run_id in sorted(additional_ids - mentions):
            diagnostics.append(
                _diagnostic(
                    "run_metadata_outside_mentions", node_id,
                    f"Run {namespace}/{run_id} occurs in per-run directions or "
                    "extractor confirmation but not cluster.runs. Its explicit "
                    "identity is registered; node mention membership is not inferred.",
                    source_id,
                )
            )

        label = _text(cluster.get("name", local_id), f"{context}.name")
        node = _new_node(
            node_id, "mechanism", label, source, cluster, f"/clusters/{index}"
        )
        node["systems"] = _systems(cluster.get("system"), f"{context}.system")
        node["run_ids"] = sorted(f"{namespace}/{run_id}" for run_id in mentions)
        node["extractor_confirmed_run_ids"] = sorted(
            f"{namespace}/{run_id}" for run_id in confirmed
        )
        node["directions_by_run"] = directions
        for field, input_field in (
            ("direction", "direction"),
            ("target", "target"),
            ("tier_as_given", "tier"),
            ("test", "test"),
        ):
            node[field] = _text(
                cluster.get(input_field), f"{context}.{input_field}", nullable=True
            )
        flag = _boolean(
            cluster.get("direction_conflict"), f"{context}.direction_conflict",
            nullable=True,
        )
        known_directions = {
            value
            for values in directions.values()
            for value in values
            if value is not None
        }
        node["direction_conflict"] = flag is True or len(known_directions) >= 2
        node["intervention_directions"] = sorted(
            set(
                _strings(
                    cluster.get("intervention_directions", []),
                    f"{context}.intervention_directions",
                )
            )
        )
        node["literature_anchored"] = _boolean(
            cluster.get("literature_anchored"), f"{context}.literature_anchored",
            nullable=True,
        )
        for field in ("why_quotes", "citations"):
            node[field] = _normalize_text_records(cluster, field, context)
        nodes[node_id] = node

        _check_count(
            cluster, "n_runs", len(mentions), f"clusters[{index}]",
            diagnostics, source_id, node_id,
        )
        for symptom_index, symptom_id in enumerate(
            _strings(cluster.get("explains", []), f"{context}.explains")
        ):
            target_id = SYMPTOM_PREFIX + symptom_id
            pair = (node_id, target_id)
            cluster_pairs.add(pair)
            explains_pointers.setdefault(
                target_id, f"/clusters/{index}/explains/{symptom_index}"
            )

    if "runs" in summary:
        for local_id in sorted(local_runs - summary_runs):
            diagnostics.append(
                _diagnostic(
                    "run_missing_from_summary", f"{namespace}/{local_id}",
                    "This run ID is explicitly present in cluster metadata but "
                    "absent from summary.runs; it is retained in the run registry.",
                    source_id,
                )
            )

    # A referenced symptom is source-supplied even if its descriptor is missing.
    # Keep the edge, materialize only that endpoint, and disclose the omission.
    for target_id in sorted({target for _, target in cluster_pairs} - set(nodes)):
        local_id = target_id.removeprefix(SYMPTOM_PREFIX)
        nodes[target_id] = _new_node(
            target_id, "symptom", local_id, source, {"id": local_id},
            explains_pointers[target_id],
        )
        diagnostics.append(
            _diagnostic(
                "missing_symptom_record", target_id,
                "cluster.explains references this symptom, but symptoms[] has "
                "no descriptor. The supplied ID is used as its display label.",
                source_id,
            )
        )

    for mechanism_id, symptom_id in sorted(cluster_pairs ^ symptom_pairs):
        if (mechanism_id, symptom_id) in cluster_pairs:
            message = (
                f"{mechanism_id} -> {symptom_id} appears in cluster.explains "
                "but not symptoms[].mechanisms. The cluster-supplied edge is retained."
            )
        else:
            message = (
                f"{mechanism_id} -> {symptom_id} appears in symptoms[].mechanisms "
                "but not cluster.explains. No edge is inferred from the reverse index."
            )
        diagnostics.append(
            _diagnostic("explains_mismatch", mechanism_id, message, source_id)
        )

    source["runs"] = len(local_runs)
    runs = _run_metadata(
        loaded["asks"], local_runs, namespace, source, diagnostics
    )
    return {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "graph_id": GRAPH_ID,
            "lane": LANE,
            "sources": [source],
            "runs": runs,
            "diagnostics": diagnostics,
        },
        "nodes": sorted(nodes.values(), key=lambda node: node["id"]),
        "edges": sorted(
            [_new_edge(start, end, source) for start, end in sorted(cluster_pairs)],
            key=lambda edge: edge["id"],
        ),
    }


def _source_rank(source_id, sources):
    timestamp = sources[source_id].get("generated_at")
    return (timestamp is None, timestamp or "", source_id)


def _record_rank(record, sources):
    source_ids = record.get("source_ids", [])
    if not source_ids and record.get("source_id") is not None:
        source_ids = [record["source_id"]]
    rank = min(
        (_source_rank(source_id, sources) for source_id in source_ids),
        default=(True, "", ""),
    )
    return (*rank, _canonical_json(record))


def _merge_sources(records):
    groups = defaultdict(list)
    for record in records:
        groups[record["id"]].append(record)
    result = {}
    for source_id in sorted(groups):
        group = sorted(groups[source_id], key=_canonical_json)
        namespaces = {record["namespace"] for record in group}
        if len(namespaces) != 1:
            raise BuildError(
                f"Identical consensus checksum {source_id} has conflicting "
                f"namespaces {sorted(namespaces)!r}. Resolve graph_source.json "
                "explicitly; identical artifacts cannot count as separate ensembles."
            )
        for field in ("generated_at", "runs"):
            values = {_canonical_json(record.get(field)) for record in group}
            if len(values) != 1:
                raise BuildError(
                    f"Source {source_id} has inconsistent persisted {field} metadata"
                )
        merged = dict(group[0])
        merged["path_hint"] = min(record["path_hint"] for record in group)
        result[source_id] = merged
    return result


def _history(records, source_ids, sources):
    dates = [
        record[field]
        for record in records
        for field in ("first_seen", "last_seen")
        if record.get(field) is not None
    ]
    dates.extend(
        sources[source_id]["generated_at"]
        for source_id in source_ids
        if sources[source_id].get("generated_at") is not None
    )
    return (min(dates), max(dates)) if dates else (None, None)


def _observations(node):
    if node.get("observations"):
        return node["observations"]
    # Preserve a compatible older base without pretending its merged summary
    # can be decomposed into original source observations.
    return [
        {
            "kind": "legacy-graph-summary",
            "source_ids": sorted(node.get("source_ids", [])),
            "generated_at": node.get("first_seen"),
            "as_given": {
                field: node[field]
                for field in (
                    "label", "aliases", "systems", "run_ids", "direction",
                    "direction_conflict", "directions_by_run", "target",
                    "intervention_directions", "tier_as_given",
                    "literature_anchored", "extractor_confirmed_run_ids", "test",
                )
                if field in node
            },
        }
    ]


def _merge_nodes(records, sources):
    groups = defaultdict(list)
    for record in records:
        groups[record["id"]].append(record)
    result = []

    for node_id in sorted(groups):
        group = sorted(groups[node_id], key=lambda node: _record_rank(node, sources))
        if len({node["kind"] for node in group}) != 1:
            raise BuildError(f"Node {node_id}: incompatible kinds across sources")
        node = dict(group[0])
        for field in NODE_LIST_FIELDS:
            node[field] = sorted(
                {value for record in group for value in record.get(field, [])}
            )

        labels = {record["label"] for record in group}
        labels.update(alias for record in group for alias in record.get("aliases", []))
        node["aliases"] = sorted(labels) if len(labels) > 1 else []

        directions = defaultdict(list)
        for record in group:
            for run_id, values in _directions(
                record.get("directions_by_run", {}), f"{node_id}.directions_by_run"
            ).items():
                directions[run_id].extend(values)
        node["directions_by_run"] = {
            run_id: _unique_records(directions[run_id])
            for run_id in sorted(directions)
        }
        known = {
            value
            for values in node["directions_by_run"].values()
            for value in values
            if value is not None
        }
        node["direction_conflict"] = (
            any(record.get("direction_conflict") is True for record in group)
            or len(known) >= 2
        )

        # Never replace disagreement with a modal direction or a recomputed tier.
        for field in DISPLAY_FIELDS:
            node[field] = group[0].get(field)
        anchored = [record.get("literature_anchored") for record in group]
        node["literature_anchored"] = (
            True if True in anchored else False if False in anchored else None
        )
        for field in ("why_quotes", "citations"):
            node[field] = _merge_text_records(
                [item for record in group for item in record.get(field, [])],
                f"{node_id}.{field}",
            )
        node["observations"] = _unique_records(
            [item for record in group for item in _observations(record)]
        )
        node["first_seen"], node["last_seen"] = _history(
            group, node["source_ids"], sources
        )
        result.append(node)
    return result


def _merge_edges(records, sources):
    groups = defaultdict(list)
    for record in records:
        groups[(record["source"], record["target"])].append(record)
    result = []
    for (start, end), group in sorted(groups.items()):
        group = sorted(group, key=lambda edge: _record_rank(edge, sources))
        edge = dict(group[0])
        edge.update(
            id=_edge_id(start, end),
            kind="explains",
            source=start,
            target=end,
            directed=False,
            attribution="aggregate-only",
            run_ids=None,
        )
        edge["source_ids"] = sorted(
            {source_id for record in group for source_id in record.get("source_ids", [])}
        )
        edge["first_seen"], edge["last_seen"] = _history(
            group, edge["source_ids"], sources
        )
        result.append(edge)
    return sorted(result, key=lambda edge: edge["id"])


def _merge_runs(records, sources, diagnostics):
    groups = defaultdict(list)
    for record in records:
        groups[record["id"]].append(record)
    runs = []
    for run_id in sorted(groups):
        group = sorted(groups[run_id], key=lambda run: _record_rank(run, sources))
        source_ids = set()
        profiles = set()
        for record in group:
            source_ids.update(record.get("source_ids", []))
            source_ids.add(record["source_id"])
            profiles.update(record.get("profiles", []))
            if record.get("profile") is not None:
                profiles.add(record["profile"])
        completion_times = [
            record["completed_at"]
            for record in group
            if record.get("completed_at") is not None
        ]
        run = dict(group[0])
        run.update(
            source_id=min(source_ids, key=lambda sid: _source_rank(sid, sources)),
            source_ids=sorted(source_ids),
            profile=next(
                (record["profile"] for record in group if record.get("profile") is not None),
                None,
            ),
            completed_at=min(completion_times) if completion_times else None,
        )
        if len(profiles) > 1:
            run["profiles"] = sorted(profiles)
            diagnostics.append(
                _diagnostic(
                    "run_profile_conflict", run_id,
                    f"Sources supply differing profiles: {sorted(profiles)!r}. "
                    "The earliest available profile is displayed; all are retained.",
                )
            )
        runs.append(run)
    return runs


def merge_graph(graphs):
    """Union normalized inputs and an optional accumulated base."""
    graphs = list(graphs)
    sources = _merge_sources(
        [source for graph in graphs for source in graph["meta"]["sources"]]
    )
    diagnostics = [
        diagnostic
        for graph in graphs
        for diagnostic in graph["meta"].get("diagnostics", [])
    ]
    runs = _merge_runs(
        [run for graph in graphs for run in graph["meta"]["runs"]],
        sources, diagnostics,
    )
    return {
        "meta": {
            "schema_version": SCHEMA_VERSION,
            "graph_id": GRAPH_ID,
            "lane": LANE,
            "disclaimer": DISCLAIMER,
            "runs_count": len(runs),
            "runs": runs,
            "sources": [sources[source_id] for source_id in sorted(sources)],
            "diagnostics": _unique_records(diagnostics),
        },
        "nodes": _merge_nodes(
            [node for graph in graphs for node in graph["nodes"]], sources
        ),
        "edges": _merge_edges(
            [edge for graph in graphs for edge in graph["edges"]], sources
        ),
    }


def _without_timestamps(value):
    if isinstance(value, dict):
        return {
            key: _without_timestamps(item)
            for key, item in value.items()
            if key not in TIMESTAMP_FIELDS
        }
    if isinstance(value, list):
        return [_without_timestamps(item) for item in value]
    return value


def canonicalize_graph(graph, generated_at=None):
    """Sort identities and hash canonical node/edge content without timestamps."""
    graph["nodes"] = sorted(graph["nodes"], key=lambda node: node["id"])
    graph["edges"] = sorted(graph["edges"], key=lambda edge: edge["id"])
    meta = graph["meta"]
    meta["sources"] = sorted(meta["sources"], key=lambda source: source["id"])
    meta["runs"] = sorted(meta["runs"], key=lambda run: run["id"])
    meta["diagnostics"] = sorted(
        _unique_records(meta.get("diagnostics", [])),
        key=lambda item: (
            item["code"], item.get("entity_id") or "",
            item.get("source_id") or "", item["message"], _canonical_json(item),
        ),
    )
    meta["runs_count"] = len(meta["runs"])
    meta["generated_at"] = generated_at or (
        datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    )
    semantic_content = _without_timestamps(
        {"nodes": graph["nodes"], "edges": graph["edges"]}
    )
    meta["content_hash"] = hashlib.sha256(
        _canonical_json(semantic_content).encode("utf-8")
    ).hexdigest()
    return graph


def _indexed_records(records, where):
    indexed = {}
    for index, record in enumerate(_array(records, where)):
        record = _object(record, f"{where}[{index}]")
        record_id = _text(record.get("id"), f"{where}[{index}].id", nonempty=True)
        if record_id in indexed:
            raise BuildError(f"{where}: duplicate ID {record_id!r}")
        indexed[record_id] = record
    return indexed


def _check_references(ids, registry, where):
    missing = set(ids) - set(registry)
    if missing:
        raise BuildError(f"{where}: unregistered IDs {sorted(missing)!r}")


def validate_graph(graph):
    """Validate the v1 subset using only the standard library."""
    graph = _object(graph, "graph")
    meta = _object(graph.get("meta"), "graph.meta")
    if meta.get("schema_version") != SCHEMA_VERSION:
        raise BuildError(
            f"Graph schema_version is {meta.get('schema_version')!r}; expected "
            f"{SCHEMA_VERSION!r}. Use --fresh to ignore the existing artifact."
        )
    if meta.get("graph_id") != GRAPH_ID:
        raise BuildError(
            f"Unexpected graph_id {meta.get('graph_id')!r}; use --fresh "
            "rather than merging a different graph."
        )
    if meta.get("lane") != LANE:
        raise BuildError("graph.meta.lane must be HYPOTHESIS")
    _text(meta.get("disclaimer"), "graph.meta.disclaimer", nonempty=True)
    _timestamp(meta.get("generated_at"), "graph.meta.generated_at")

    sources = _indexed_records(meta.get("sources"), "graph.meta.sources")
    for source_id, source in sources.items():
        if len(source_id) != 64 or any(c not in "0123456789abcdef" for c in source_id):
            raise BuildError(f"Source ID is not a lowercase SHA-256 digest: {source_id!r}")
        _text(source.get("namespace"), f"source {source_id}.namespace", nonempty=True)
        _text(source.get("path_hint"), f"source {source_id}.path_hint")
        _timestamp(source.get("generated_at"), f"source {source_id}.generated_at")
        if type(source.get("runs")) is not int or source["runs"] < 0:
            raise BuildError(f"source {source_id}.runs: expected a nonnegative integer")

    runs = _indexed_records(meta.get("runs"), "graph.meta.runs")
    if type(meta.get("runs_count")) is not int or meta["runs_count"] != len(runs):
        raise BuildError("graph.meta.runs_count must equal the distinct run registry size")
    for run_id, run in runs.items():
        _text(run.get("profile"), f"run {run_id}.profile", nullable=True)
        _timestamp(run.get("completed_at"), f"run {run_id}.completed_at")
        primary = _text(run.get("source_id"), f"run {run_id}.source_id", nonempty=True)
        source_ids = _strings(run.get("source_ids", []), f"run {run_id}.source_ids")
        _check_references([primary, *source_ids], sources, f"run {run_id}")
        _strings(run.get("profiles", []), f"run {run_id}.profiles")
        if not any(
            run_id.startswith(sources[sid]["namespace"] + "/")
            and len(run_id) > len(sources[sid]["namespace"]) + 1
            for sid in [primary, *source_ids]
        ):
            raise BuildError(f"Run {run_id!r} is not namespaced by its source")

    nodes = _indexed_records(graph.get("nodes"), "graph.nodes")
    for node_id, node in nodes.items():
        kind = node.get("kind")
        prefix = {"mechanism": MECHANISM_PREFIX, "symptom": SYMPTOM_PREFIX}.get(kind)
        if prefix is None or not node_id.startswith(prefix) or node_id == prefix:
            raise BuildError(f"Node {node_id!r} has an invalid kind-prefixed identity")
        _text(node.get("label"), f"node {node_id}.label")
        _strings(node.get("aliases", []), f"node {node_id}.aliases")
        for field in NODE_LIST_FIELDS:
            _strings(node.get(field), f"node {node_id}.{field}")
        if not node["source_ids"]:
            raise BuildError(f"Node {node_id}: missing source provenance")
        _check_references(node["source_ids"], sources, f"node {node_id}.source_ids")
        _check_references(node["run_ids"], runs, f"node {node_id}.run_ids")
        _check_references(
            node["extractor_confirmed_run_ids"], runs,
            f"node {node_id}.extractor_confirmed_run_ids",
        )
        for field in DISPLAY_FIELDS:
            _text(node.get(field), f"node {node_id}.{field}", nullable=True)
        _boolean(node.get("direction_conflict"), f"node {node_id}.direction_conflict")
        _boolean(
            node.get("literature_anchored"), f"node {node_id}.literature_anchored",
            nullable=True,
        )
        directions = _directions(
            node.get("directions_by_run"), f"node {node_id}.directions_by_run"
        )
        _check_references(directions, runs, f"node {node_id}.directions_by_run")
        for field in ("why_quotes", "citations"):
            _merge_text_records(
                _array(node.get(field), f"node {node_id}.{field}"),
                f"node {node_id}.{field}",
            )
        for field in ("first_seen", "last_seen"):
            _timestamp(node.get(field), f"node {node_id}.{field}")
        if (
            node.get("first_seen") is not None
            and node.get("last_seen") is not None
            and node["first_seen"] > node["last_seen"]
        ):
            raise BuildError(f"Node {node_id}: first_seen is after last_seen")
        for observation in _array(node.get("observations", []), f"node {node_id}.observations"):
            _object(observation, f"node {node_id}.observation")

    edges = _indexed_records(graph.get("edges"), "graph.edges")
    endpoint_pairs = set()
    for edge_id, edge in edges.items():
        start = _text(edge.get("source"), f"edge {edge_id}.source", nonempty=True)
        end = _text(edge.get("target"), f"edge {edge_id}.target", nonempty=True)
        _check_references([start, end], nodes, f"edge {edge_id}")
        if (
            edge.get("kind") != "explains"
            or edge.get("directed") is not False
            or edge.get("attribution") != "aggregate-only"
            or "run_ids" not in edge
            or edge["run_ids"] is not None
        ):
            raise BuildError(
                f"Edge {edge_id}: v1 requires an undirected, aggregate-only "
                "explains edge with run_ids: null"
            )
        if nodes[start]["kind"] != "mechanism" or nodes[end]["kind"] != "symptom":
            raise BuildError(f"Edge {edge_id}: expected mechanism-to-symptom endpoints")
        if (start, end) in endpoint_pairs:
            raise BuildError(f"Duplicate explains relationship: {start} -> {end}")
        endpoint_pairs.add((start, end))
        source_ids = _strings(edge.get("source_ids", []), f"edge {edge_id}.source_ids")
        _check_references(source_ids, sources, f"edge {edge_id}.source_ids")
        for field in ("first_seen", "last_seen"):
            _timestamp(edge.get(field), f"edge {edge_id}.{field}")

    for index, diagnostic in enumerate(
        _array(meta.get("diagnostics"), "graph.meta.diagnostics")
    ):
        context = f"graph.meta.diagnostics[{index}]"
        diagnostic = _object(diagnostic, context)
        _text(diagnostic.get("code"), f"{context}.code", nonempty=True)
        _text(diagnostic.get("entity_id"), f"{context}.entity_id", nullable=True)
        _text(diagnostic.get("message"), f"{context}.message")
        if diagnostic.get("source_id") is not None:
            _check_references([diagnostic["source_id"]], sources, context)

    return graph


def _safe_output_dir(out_dir):
    """Keep all writes inside the project containing pipeline/build_graph.py."""
    project_root = Path(__file__).resolve().parent.parent
    resolved = Path(out_dir).resolve()
    if not resolved.is_relative_to(project_root):
        raise BuildError(
            f"--out-dir must be inside the akagen project ({project_root}); "
            f"refusing to write to {resolved}"
        )
    return resolved


def _load_language_catalog(template_dir, report):
    """Display-only plain-words catalog, optional sibling of the template.

    The catalog carries UI wording only (AGENTS.md rule 4 keeps claims in the
    graph data). Missing file = no injection; the viewer falls back to as-given
    labels. A malformed catalog is a hard error, never a silent skip.
    """
    lang_path = Path(template_dir) / "graph_language.json"
    if not lang_path.exists():
        return None
    try:
        catalog = json.loads(lang_path.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise BuildError(f"Cannot parse display catalog {lang_path}: {exc}") from exc
    nodes = catalog.get("nodes") if isinstance(catalog, dict) else None
    if not isinstance(nodes, dict):
        raise BuildError(
            f"{lang_path}: display catalog must be an object with a 'nodes' object"
        )
    for node_id, entry in nodes.items():
        if not isinstance(node_id, str) or not node_id or not isinstance(entry, dict):
            raise BuildError(
                f"{lang_path}: nodes[{node_id!r}] must map a nonempty string id "
                f"to an object"
            )
        for key in ("label", "summary"):
            if entry.get(key) is not None and not isinstance(entry[key], str):
                raise BuildError(
                    f"{lang_path}: nodes[{node_id!r}].{key} must be a string or null"
                )
    return catalog


def write_artifacts_atomic(graph, report, out_dir, template_path=None):
    """Stage every output before individually atomic replacements.

    The JSON artifact is the authoritative accumulation state and is committed
    last. Filesystem rename is atomic per file, not a multi-file transaction.
    """
    out_dir = _safe_output_dir(out_dir)
    template_path = (
        Path(template_path)
        if template_path is not None
        else Path(__file__).resolve().with_name("graph_view.html")
    )
    try:
        template = template_path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise BuildError(f"Cannot read viewer template {template_path}: {exc}") from exc

    marker_count = template.count(TEMPLATE_MARKER)
    if marker_count != 1:
        raise BuildError(
            f"Viewer template {template_path} must contain exactly one "
            f"{TEMPLATE_MARKER!r} marker; found {marker_count}"
        )

    language_catalog = _load_language_catalog(template_path.parent, report)
    language_marker = "/*__GRAPH_LANGUAGE__*/null"
    if language_catalog is not None:
        if template.count(language_marker) != 1:
            raise BuildError(
                f"Viewer template {template_path} must contain exactly one "
                f"{language_marker!r} marker when a language catalog is present"
            )
        html_template = template.replace(
            language_marker, _canonical_json(language_catalog), 1
        )
        report = {**report, "language_catalog": {
            "nodes": len(language_catalog.get("nodes", {})),
            "schema_version": language_catalog.get("schema_version"),
        }}
    else:
        html_template = template
    compact = _canonical_json(graph)
    # Keep the required <\/ spelling for closing-tag sequences. Escape every
    # other '<' so source text cannot enter HTML script escaped/double-escaped
    # tokenizer states. ASCII serialization also escapes U+2028 and U+2029.
    payload = "<\\/".join(part.replace("<", "\\u003c") for part in compact.split("</"))
    html = html_template.replace(TEMPLATE_MARKER, payload, 1)
    artifacts = {
        "graph.html": html,
        "build_report.json": json.dumps(
            report, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False
        ) + "\n",
        "akagen_graph.json": json.dumps(
            graph, sort_keys=True, indent=2, ensure_ascii=True, allow_nan=False
        ) + "\n",
    }

    # Nothing has been written if template validation or serialization fails.
    out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".build-graph-", dir=out_dir) as staging:
        staging = Path(staging)
        for name in sorted(artifacts):
            with (staging / name).open("wb") as handle:
                handle.write(artifacts[name].encode("utf-8"))
                handle.flush()
                os.fsync(handle.fileno())
        for name in ("graph.html", "build_report.json", "akagen_graph.json"):
            os.replace(staging / name, out_dir / name)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Accumulate consensus artifacts into an offline HYPOTHESIS graph. "
            "Existing nodes and relationships are retained unless --fresh is used."
        )
    )
    parser.add_argument(
        "--run", type=Path, action="append", required=True, metavar="DIR",
        help="run directory containing consensus.json; repeat for multiple inputs",
    )
    parser.add_argument(
        "--fresh", action="store_true",
        help="ignore the existing accumulated graph",
    )
    parser.add_argument(
        "--out-dir", type=Path, default=Path("runs/graph"), metavar="DIR",
        help="output directory inside the akagen project (default: runs/graph)",
    )
    args = parser.parse_args(argv)

    try:
        out_dir = _safe_output_dir(args.out_dir)
        graphs = []
        base_path = out_dir / "akagen_graph.json"
        if not args.fresh and (base_path.exists() or base_path.is_symlink()):
            base, _ = _read_json(base_path)
            base_meta = base.get("meta")
            version = base_meta.get("schema_version") if isinstance(base_meta, dict) else None
            if version != SCHEMA_VERSION:
                raise BuildError(
                    f"{base_path}: schema_version {version!r} is incompatible with "
                    f"{SCHEMA_VERSION!r}. Use --fresh to ignore the existing artifact."
                )
            validate_graph(base)
            graphs.append(base)

        for run_dir in sorted({path.resolve() for path in args.run}, key=str):
            graphs.append(normalize_consensus(load_consensus(run_dir)))

        graph = canonicalize_graph(merge_graph(graphs))
        validate_graph(graph)

        counts = {
            "nodes": len(graph["nodes"]),
            "edges": len(graph["edges"]),
            "sources": len(graph["meta"]["sources"]),
            "runs": graph["meta"]["runs_count"],
            "diagnostics": len(graph["meta"]["diagnostics"]),
        }
        summary = {**counts, "out_dir": str(args.out_dir)}
        report = {
            "lane": LANE,
            "disclaimer": DISCLAIMER,
            "schema_version": SCHEMA_VERSION,
            "graph_id": GRAPH_ID,
            "generated_at": graph["meta"]["generated_at"],
            "content_hash": graph["meta"]["content_hash"],
            "counts": counts,
            "sources": graph["meta"]["sources"],
            "runs": graph["meta"]["runs"],
            "diagnostics": graph["meta"]["diagnostics"],
            "out_dir": str(args.out_dir),
        }
        write_artifacts_atomic(graph, report, out_dir)
    except (BuildError, OSError, UnicodeError) as exc:
        parser.error(str(exc))

    print(_canonical_json(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
