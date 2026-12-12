"""Site equivalents v5 (HANDOFF-2026-10-06b P2; registry/va-v5.json `site_equivalents`; review-p2d P2D-D2). No model
call. Extends sites.py (P2c) through a subclass; sites.py keeps its bytes.

v5 = va-v3's equivalents plus the mature-chain position for a protein with a UniProt Signal feature: the site's
position minus the signal length, labelled `mature chain <acc>`. The Signal feature is read from one GET
https://rest.uniprot.org/uniprotkb/<acc>.json?fields=ft_signal per accession (cached through net). The signal length
is the feature's end when the entry has exactly one Signal feature, starting at 1, with both ends exact; any other
shape (none, several, a fuzzy end, a failed request) gives no mature-chain position (counted in `signal_failed` when
the request failed). The position is added only to a VERIFIED record and only when the site lies past the signal.
Its entry: {sequence: <acc>, species: HUMAN, residue, position: <n - L>, mismatches: 0, numbering: MATURE_CHAIN}.
SITE corruption: sites.corrupt_site, unchanged, now calling these equivalents, so a corrupted site avoids the
original's mature-chain position and its own mature-chain position avoids the original's list and the text.
Position rule (`position_named`, va-v5 calibration frame and prompt v5): the text names the site's residue type at
the site's own position or at one listed position (`<Res3><n>`, `<residue name> <n>`, `p<R><n>`, `<R><n>`, a hyphen
or space allowed between, as items_v2.residue_named but with the number read).
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import items_v2 as iv  # noqa: E402
import net  # noqa: E402
import sites as sx  # noqa: E402

SIGNAL_URL = "https://rest.uniprot.org/uniprotkb/{acc}.json?fields=ft_signal"
MATURE = "MATURE_CHAIN"


def signal_url(acc):
    return SIGNAL_URL.format(acc=acc)


def parse_signal(body):
    """The signal length from a UniProt JSON entry, or None (module docstring)."""
    try:
        d = json.loads(body)
    except (TypeError, ValueError):
        return None
    feats = [f for f in d.get("features") or [] if f.get("type") == "Signal"]
    if len(feats) != 1:
        return None
    loc = feats[0].get("location") or {}
    s, e = loc.get("start") or {}, loc.get("end") or {}
    if s.get("modifier", "EXACT") != "EXACT" or e.get("modifier", "EXACT") != "EXACT":
        return None
    if s.get("value") != 1 or not isinstance(e.get("value"), int) or e["value"] < 1:
        return None
    return e["value"]


class SitesV5(sx.Sites):
    """sites.Sites with the mature-chain position (module docstring)."""

    def __init__(self):
        super().__init__()
        self.signals = {}
        self.signal_failed = set()

    def signal_length(self, acc):
        base = acc.split("-")[0]
        if base not in self.signals:
            rec = net.get(signal_url(base), timeout=120)
            if rec["status"] != 200:
                self.signal_failed.add(base)
                self.signals[base] = None
            else:
                self.signals[base] = parse_signal(rec["body"])
        return self.signals[base]

    def equivalents(self, acc, site, symbol, signor_sequence=None):
        out = super().equivalents(acc, site, symbol, signor_sequence)
        if out["state"] == "VERIFIED":
            n = mature_position(site, self.signal_length(out["protein"]))
            if n is not None:
                out["positions"] = out["positions"] + [{"sequence": out["protein"], "species": "HUMAN",
                                                        "residue": site[0], "position": n, "mismatches": 0,
                                                        "numbering": MATURE}]
        return out


def mature_position(site, signal_len):
    """The site's mature-chain position, or None when there is no signal or the site lies within it."""
    if not signal_len:
        return None
    n = int(site[1:]) - signal_len
    return n if n >= 1 else None


def label(pos):
    if pos.get("numbering") == MATURE:
        return "mature chain " + pos["sequence"]
    return sx.label(pos)


def render(site, eq):
    """`<r><n> (also <r><m> in <label>, ...)` for a VERIFIED equivalents record, mature chain included."""
    own = int(site[1:])
    others = [p for p in eq["positions"]
              if not (p["species"] == "HUMAN" and p["sequence"] == eq["protein"] and p["position"] == own
                      and p.get("numbering") != MATURE)]
    if not others:
        return site
    return site + " (also " + ", ".join(f"{p['residue']}{p['position']} in {label(p)}" for p in others) + ")"


def positions_written(residue, text):
    """Every position at which the text names a residue of this type (module docstring's patterns)."""
    words = [w for w in (iv.AA3.get(residue), iv.RESIDUE.get(residue)) if w]
    rx_words = re.compile(r"(?<![A-Za-z])p?(?:" + "|".join(words) + r")[\s\-]*\(?(\d+)", re.IGNORECASE)
    rx_one = re.compile(r"(?<![A-Za-z0-9])p?" + residue + r"(\d+)(?![A-Za-z0-9])")
    t = text or ""
    return {int(m.group(1)) for m in rx_words.finditer(t)} | {int(m.group(1)) for m in rx_one.finditer(t)}


def position_named(site, eq, text):
    """True when the text names the site's residue type at its own position or at a listed one (eq may be None)."""
    allowed = {int(site[1:])} | {p["position"] for p in ((eq or {}).get("positions") or [])}
    return bool(positions_written(site[0], text) & allowed)
