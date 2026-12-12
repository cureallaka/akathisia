"""Shared helpers for the Mechanism Map tools: registry loading, the firewall matcher, statement ids."""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
MM = os.path.normpath(os.path.join(HERE, ".."))
REG = os.path.join(MM, "registry")


def load_registry(name):
    with open(os.path.join(REG, name), encoding="utf-8") as f:
        return json.load(f)


class Firewall:
    """The F1 term list as compiled patterns (SPEC.md §5.2)."""

    def __init__(self, terms=None):
        terms = terms or load_registry("terms-v1.json")
        self.version = terms["schema"]
        self.patterns = [(p["id"], re.compile(p["regex"], re.IGNORECASE)) for p in terms["patterns"]]
        self.mesh = {m["name"].lower() for m in terms["mesh_descriptors"]}

    def hits(self, text):
        """Ids of the patterns that match the text (empty list = clean)."""
        return [pid for pid, rx in self.patterns if text and rx.search(text)]

    def mesh_hits(self, headings):
        return [h for h in headings if h.lower() in self.mesh]


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def stmt_id(s):
    """Content id: the same claim read twice from the same sentence is the same statement."""
    ev = s.get("evidence") or {}
    core = [s.get("subject"), s.get("relation"), s.get("object"), s.get("context"), s.get("system_state"),
            ev.get("pmid") or ev.get("doi") or ev.get("db_record"), ev.get("quote")]
    return "S-" + hashlib.sha256(canonical(core).encode("utf-8")).hexdigest()[:16]
