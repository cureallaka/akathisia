"""Resolution v6 for RSI-4 (HANDOFF-2026-10-13d §7 T2, pinned rules P1 and P5; Brief correction C3 and the
orchestrator's notes for T2). No model call, no network: importing tools/rsi3_resolve.py installs tools/rsi3_guard.py
with no host, and this module installs tools/rsi4_guard.py with no URL.

Resolver6 is tools/rsi3_resolve.py's Resolver5 (resolution v5.1, imported unchanged) through the hook RSI-3's API card
names (runs/RSI-3/REPORT.md, "RSI-4 hook", way (b)): it overrides `_v5` and touches only an outcome v5 leaves UNRESOLVED
with class DRUG_VIA_CHEBI_ONLY. That hit's ChEBI ids (v5's, from the name's own key) go through the bridge
(tools/rsi4_bridge.py's work/rsi4/ files, refused unless runs/RSI-4/bridge.json records their sha256) and are classed
by rsi4_bridge.classify, the one rule bridge.json counts with:
- UNIQUE_PARENT: one ChEBI id, at least one UniChem ChEMBL id, all with molecule records, their parents collapsing to one
  id -> RESOLVED to that chembl: parent via RSI4_UNICHEM (P1); labelled as the hook labels (its matched key, DRUG);
- SEVERAL_PARENTS -> AMBIGUOUS over the chembl: parents (P1);
- SHORT_SYNONYM (P5): a key of 3 characters or fewer whose bridge would give one of those two -> UNRESOLVED class
  SHORT_SYNONYM, adding no label; `without_rule` records what v6 would have decided (as RSI-3's R-SHORT-ALIAS);
- any other class (SEVERAL_CHEBI, NO_UNICHEM_ROW, NO_CHEMBL_RECORD, or a short key the bridge would not decide) returns
  v5's outcome and hit unchanged: unresolved, class DRUG_VIA_CHEBI_ONLY (orchestrator: those classes are counted, the
  outcomes left unresolved). The class is counted from the hits with rsi4_bridge.classify, as bridge.json counts it.
- STEREO_SHADOW (R-STEREO-SHADOW, the orchestrator's T3c ruling 1; after P5): a key the bridge would decide, when
  another ChEBI id has a names.tsv name whose key equals it once one leading stereo or isomer descriptor (STEREO_LEAD)
  is removed -> AMBIGUOUS class STEREO_SHADOW over the ChEBI ids (its own and the shadowing ones), adding no label;
  `without_rule` records what v6 would have decided. ('AMPA' is chebi:28812's synonym, and chebi:34018 is '(S)-AMPA'.)
So v6 with an empty bridge is v5 (tools/rsi4_selftest.py part B). A changed outcome's hit replaces v5's in `v5_hits`:
{sources: [chebi, unichem], key, state, id, cands, cls, bridge: <class>, chebi: [ChEBI id]} (+ without_rule, shadow).
No stereo or isomer descriptor is dropped to make a match: the bridge maps v5's ChEBI id, never a name, and
STEREO_LEAD is removed only to block one (P1's stereo clause).
"""
import gzip
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rsi3_resolve as rs5  # noqa: E402  (installs rsi3_guard with no host)
import rsi3_store as rs3s  # noqa: E402
import rsi1_store as r4s  # noqa: E402
import rsi4_bridge as rbr  # noqa: E402
import rsi4_guard  # noqa: E402

rsi4_guard.install(urls=())
rb = rs5.rb
VERSION = "rsi4-resolution-v6"  # v5.1 + the ChEBI -> ChEMBL bridge (P1, P5)
VIA = "RSI4_UNICHEM"
SHORT_SYNONYM = "SHORT_SYNONYM"
STEREO_SHADOW = "STEREO_SHADOW"
DECIDES = ("UNIQUE_PARENT", "SEVERAL_PARENTS")
WORK_FILES = ("chebi-chembl.json", "molecules.json")
# One leading stereo or isomer descriptor (R-STEREO-SHADOW). RSI-1's STEREO_RX forms (tools/rsi1_resolve.py l66 =
# tools/rsi1_diagnose.py l299), anchored at the start: (+) (-) (−) (–) (±) (+/-) (--) (R) (S) (R,S); a bare ±; D- L- R- S-
# before a letter; levo, dextro. Added for the forms the ruling lists that STEREO_RX lacks: (RS), DL-, and the
# spelled-out (±), rac- and 'racemic '. Case-insensitive, as STEREO_RX.
STEREO_LEAD = re.compile(r"^\s*(?:\(\s*(?:[+\-−–±]|\+\s*/\s*[-−]|--|[RS]|[RS]\s*,\s*[RS]|RS)\s*\)\s*-?|±\s*-?"
                         r"|(?:DL|[DLRS])\s*-(?=\s*[A-Za-z])|(?:levo|dextro)\s*-?|rac\s*-|racemic\s+)\s*", re.I)
STEREO_LEAD_TEXT = ("RSI-1 STEREO_RX forms anchored at the start ((+) (-) (−) (–) (±) (+/-) (--) (R) (S) (R,S), bare ±, "
                    "D-/L-/R-/S- before a letter, levo, dextro) + the ruling's (RS), DL-, rac-, 'racemic '; case-insensitive")


def shadow_of(names):
    """key -> {ChEBI id} over (name, ChEBI id) pairs, for the names that lose one leading descriptor (STEREO_LEAD); the
    key is r3_resolve.key of the rest, as the name index keys a name."""
    sh = {}
    for n, eid in names:
        m = STEREO_LEAD.match(n)
        k = rs5.rr.key(n[m.end():]) if m else ""
        if k and k != rs5.rr.key(n):
            sh.setdefault(k, set()).add(eid)
    return sh


def chebi_names():
    """(name, ChEBI id) from the RSI-3 names.tsv cache, chosen exactly as tools/rsi3_sources.py chebi() indexes them
    (English rows; the name with tags removed and the ASCII name). Refused unless runs/RSI-3/sources.json's sha256."""
    with open(rs5.rs3.SOURCES_JSON, encoding="utf-8") as f:
        src = {r["key"]: r for r in json.load(f)["sources"]}
    path = rs5.rs3.cached(src, "chebi_names")
    want = src["chebi_names"].get("sha256")
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            raise SystemExit("the cached names.tsv is not the file runs/RSI-3/sources.json records")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        head = f.readline().rstrip("\n").split("\t")
        for line in f:
            r = dict(zip(head, line.rstrip("\n").split("\t")))
            if r.get("language_code") == "en":
                for n in {rs5.rs3.TAG.sub("", r.get("name", "")), r.get("ascii_name", "")}:
                    if n:
                        yield n, "chebi:" + r["compound_id"]


class Bridge:
    """`to` chebi:N -> [chembl:CHEMBLn] (UniChem), `mols` CHEMBLn -> {parent, pref_name, molecule_type} (ChEMBL
    records) and `shadow` key -> {ChEBI id} (shadow_of over names.tsv); Bridge() is the empty bridge."""

    def __init__(self, to=None, mols=None, shadow=None):
        self.to, self.mols, self.shadow = dict(to or {}), dict(mols or {}), dict(shadow or {})

    @classmethod
    def load(cls):
        with open(rbr.OUT, encoding="utf-8") as f:
            want = json.load(f)["work_files"]
        got = []
        for n in WORK_FILES:
            with open(os.path.join(rbr.WORK, n), "rb") as f:
                raw = f.read()
            if rbr.sha(raw) != want[n]["sha256"]:
                raise SystemExit("work/rsi4/%s is not the file runs/RSI-4/bridge.json records (rsi4_bridge.py --check)" % n)
            got.append(json.loads(raw.decode("utf-8")))
        return cls(*got, shadow_of(chebi_names()))

    def shadowing(self, hit):
        """The other ChEBI ids whose descriptor-bearing names shadow the hit's key (R-STEREO-SHADOW)."""
        return sorted(self.shadow.get(hit["key"], set()) - set(hit["cands"]))

    def classify(self, hit):
        """(class, class without P5 or None, parents or None): rsi4_bridge.classify."""
        return rbr.classify(hit, self.to, self.mols)


class Resolver6(rs5.Resolver5):
    """Resolver5 with the bridge step on its DRUG_VIA_CHEBI_ONLY outcomes (module docstring). Set `bridge` and, as for
    Resolver5, `sources` before resolving."""
    bridge = None

    def _v5(self, o, name, kind, abbrevs):
        out, hit = super()._v5(o, name, kind, abbrevs)
        if not hit or hit["cls"] != rs5.DRUG_CHEBI:
            return out, hit
        if self.bridge is None:
            raise RuntimeError("Resolver6 has no Bridge")
        cls, would, parents = self.bridge.classify(hit)
        if (would or cls) not in DECIDES:
            return out, hit
        new = rb.decided({"chembl:" + p for p in parents}, VIA)
        base = {"sources": ["chebi", "unichem"], "key": hit["key"], "chebi": list(hit["cands"]), "bridge": cls}
        if cls == SHORT_SYNONYM:
            return rb.Out("UNRESOLVED", cls=SHORT_SYNONYM), dict(base, state="UNRESOLVED", id=None, cands=sorted(new.cands),
                                                                  cls=SHORT_SYNONYM,
                                                                  without_rule={"state": new.state, "id": new.id})
        shadow = self.bridge.shadowing(hit)
        if shadow:
            ids = sorted(set(hit["cands"]) | set(shadow))
            return (rb.Out("AMBIGUOUS", None, ids, VIA, cls=STEREO_SHADOW),
                    dict(base, state="AMBIGUOUS", id=None, cands=ids, cls=STEREO_SHADOW, shadow=shadow,
                         without_rule={"state": new.state, "id": new.id}))
        if new.state == "RESOLVED":
            self._label(new.id, "chebi_chembl", hit["key"])
        return new, dict(base, state=new.state, id=new.id, cands=sorted(new.cands), cls=None)


def store_class(bridge):
    """Resolver6 over the RSI-3 store's admission step (rsi3_store.Resolver5S), bound to a bridge."""
    return type("Resolver6S", (Resolver6, rs3s.Resolver5S), {"bridge": bridge})


def build_rsi3(bridge, out, store_out, runs_out, names_root, cap_dir, sources=None):
    """tools/rsi3_store.py build, unchanged, with store_class(bridge) in Resolver5S's place."""
    with r4s.patched(rs3s, Resolver5S=store_class(bridge)):
        return rs3s.build(out, store_out, runs_out, names_root=names_root, cap_dir=cap_dir, sources=sources)
