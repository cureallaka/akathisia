#!/usr/bin/env python3
"""Render the offline human adjudication kit — one self-contained HTML page.

    python annotation/render_kit.py

Reads annotation/gold_sample.csv (hashes only); for each hash loads the
pseudonymised document (data/processed/{,reddit/}user_docs/<hash>.json) and
the profile STRICTLY through pipeline.aggregate.load_profiles.load_dir-shaped
records (numbers and enums only — the loader, not ad-hoc JSON reading); writes
annotation/kit/kit.html.

PRIVACY (hard rules, see annotation/GUIDELINES.md):
  - The kit necessarily shows patient text. Its output directory
    annotation/kit/ is GITIGNORED; this script and its output are never
    committed, printed, quoted or summarised by the agent.
  - The rendered page makes zero network requests: no external assets, no
    fonts, no CDNs. The export button produces CSV rows in
    annotation/adjudication_template.csv's columns, locally, in the browser.

The annotator decides the four fragile fields (GUIDELINES.md):
  outcome_class (positive/negative/neutral/indeterminate),
  causative_agent_status_at_time (ongoing/tapering/stopped/unknown),
  confounded_by_dechallenge (true/false),
  dechallenge direction (worsened/improved/unchanged/not_stated) —
each with confidence (high/medium/low) and a <=4-word fragment. The form
controls' allowed values are exactly GUIDELINES.md's.
"""

from __future__ import annotations

import csv
import html
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.aggregate import MODEL_SUFFIXES  # noqa: E402
from pipeline.aggregate.load_profiles import load_dir  # noqa: E402

GOLD = REPO_ROOT / "annotation" / "gold_sample.csv"
OUT = REPO_ROOT / "annotation" / "kit" / "kit.html"

# GUIDELINES.md's exact value sets.
FIELDS = [
    ("outcome_class", ["positive", "negative", "neutral", "indeterminate", "INSUFFICIENT"]),
    ("causative_agent_status_at_time", ["ongoing", "tapering", "stopped", "unknown", "INSUFFICIENT"]),
    ("confounded_by_dechallenge", ["true", "false", "INSUFFICIENT"]),
    ("dechallenge_direction", ["worsened", "improved", "unchanged", "not_stated", "INSUFFICIENT"]),
]
CONFIDENCES = ["high", "medium", "low", "not_rated"]

CSS = """
:root { color-scheme: dark; }
body { font-family: Georgia, serif; margin: 0; background: #121417; color: #e4e6ea; }
.bar { background: #0b0c0e; color: #e4e6ea; padding: .7rem 1.2rem; font-size: .9rem;
       border-bottom: 1px solid #2c3139; }
.bar strong { color: #ffd479; }
.wrap { max-width: 1100px; margin: 1rem auto 4rem; padding: 0 1rem; }
.user-block { background: #1a1d22; border: 1px solid #2c3139; border-radius: 6px;
              margin: 1.4rem 0; padding: 1rem 1.2rem; }
.user-block h2 { margin: 0 0 .4rem; font-size: 1.1rem; font-family: Consolas, monospace; }
.label-chip { display: inline-block; background: #2a2f37; border: 1px solid #3a404a;
              border-radius: 3px; padding: 0 .5rem; margin-left: .5rem;
              font-size: .8rem; }
.doc { background: #121417; border: 1px solid #2c3139; padding: .8rem 1rem;
       margin: .7rem 0; max-height: 30em; overflow-y: auto; }
.doc .item { border-bottom: 1px dashed #2c3139; padding: .5rem 0; }
.doc .ref { color: #8b949e; font-family: Consolas, monospace; font-size: .78rem; }
.doc .text { white-space: pre-wrap; margin: .3rem 0; }
.fields table { border-collapse: collapse; width: 100%; margin-top: .6rem; }
.fields th, .fields td { border: 1px solid #2c3139; padding: .35rem .5rem;
                         text-align: left; font-size: .88rem; vertical-align: top; }
.fields th { background: #22262c; }
.extracted { color: #9aa3ad; font-size: .82rem; }
input, select, textarea { background: #0f1114; color: #e4e6ea; border: 1px solid #3a404a;
                          border-radius: 4px; padding: .2rem .35rem; font-family: inherit; }
textarea { width: 100%; min-height: 2em; }
button { font-size: 1rem; padding: .5rem 1rem; background: #1f6feb; color: #fff;
         border: 1px solid #1f6feb; border-radius: 4px; cursor: pointer; }
"""

JS = """
function esc(s) {
  return String(s == null ? "" : s).replace(/[&<>\\"']/g, function (c) {
    return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c];
  });
}

// ---- CSV export (adjudication_template.csv columns; local only) ----
var COLUMNS = ["user_hash","field","value","confidence",
               "basis_fragment_or_paraphrase","annotator_id","notes"];

function collectRows() {
  var rows = [];
  var annotator = (document.getElementById("annotator_id").value || "").trim();
  document.querySelectorAll(".user-block").forEach(function (block) {
    var hash = block.getAttribute("data-user-hash");
    block.querySelectorAll("tr[data-field]").forEach(function (tr) {
      var field = tr.getAttribute("data-field");
      var value = (tr.querySelector("select") || {}).value || "";
      var conf = (tr.querySelector("select.conf") || {}).value || "";
      var basis = (tr.querySelector("input.basis") || {}).value || "";
      var notes = (tr.querySelector("input.notes") || {}).value || "";
      if (!value && !basis && !notes) { return; }  // skip untouched rows
      rows.push([hash, field, value, conf, basis, annotator, notes]);
    });
  });
  return rows;
}

function csvField(v) {
  v = String(v == null ? "" : v);
  if (/[",\\r\\n]/.test(v)) { return '"' + v.replace(/"/g, '""') + '"'; }
  return v;
}

function exportCsv() {
  var rows = collectRows();
  var lines = [COLUMNS.join(",")].concat(
    rows.map(function (r) { return r.map(csvField).join(","); }));
  var blob = new Blob([lines.join("\\r\\n") + "\\r\\n"], {type: "text/csv"});
  var a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "adjudications-" +
    new Date().toISOString().slice(0, 10) + ".csv";
  document.body.appendChild(a); a.click(); document.body.removeChild(a);
}
"""


def load_documents() -> dict[str, dict]:
    """user_hash -> parsed document JSON, from both corpora's user_docs dirs."""
    docs: dict[str, dict] = {}
    for d in (REPO_ROOT / "data" / "processed" / "user_docs",
              REPO_ROOT / "data" / "processed" / "reddit" / "user_docs"):
        if not d.is_dir():
            continue
        for p in d.glob("*.json"):
            docs.setdefault(p.stem, p)  # facebook wins if both exist
    out = {}
    for h, p in docs.items():
        try:
            out[h] = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            out[h] = None
    return out


def load_profiles_index() -> dict[str, dict]:
    """user_hash -> loader-cleaned profile record (numbers/enums only)."""
    import collections

    idx: dict[str, dict] = {}
    counters = collections.Counter()
    for platform, path in (
            ("facebook", REPO_ROOT / "data" / "processed" / "profiles_calibration"),
            ("reddit", REPO_ROOT / "data" / "processed" / "reddit" / "profiles_calibration")):
        if not path.is_dir():
            continue
        for rec in load_dir(path, MODEL_SUFFIXES, counters):
            idx.setdefault(rec["user_hash"], rec)
    return idx


def render_doc(doc: dict | None) -> str:
    if doc is None:
        return "<p class='ref'>[document missing on disk]</p>"
    parts = ["<div class='doc'>"]
    for item in doc.get("items") or []:
        ref = item.get("corpus_ref") or item.get("thread_ref") or ""
        text = item.get("text") or ""
        parts.append(
            f"<div class='item'><div class='ref'>{html.escape(str(ref))}</div>"
            f"<div class='text'>{html.escape(str(text))}</div></div>")
    parts.append("</div>")
    return "\n".join(parts)


def render_extracted(rec: dict | None) -> str:
    """The profile's extracted values for the four fragile fields — enum/count
    shaped by the loader, never free text."""
    if rec is None:
        return "<p class='extracted'>[no profile on disk]</p>"
    lines = []
    for e in rec.get("interventions") or []:
        lines.append("intervention: key={} outcome_class={} status_at_time={} "
                     "confounded={} comma_joined={}".format(
                         e["key"], e["outcome_class"], e["status_at_time"],
                         e["confounded"], e["comma_joined"]))
    for e in rec.get("dechallenges") or []:
        lines.append("dechallenge: key={} direction={}".format(
            e["key"], e["direction"]))
    for e in rec.get("exposures") or []:
        lines.append("exposure: key={} response={}".format(e["key"], e["response"]))
    if not lines:
        return "<p class='extracted'>[profile has no intervention/dechallenge/" \
               "exposure entries]</p>"
    return "<pre class='extracted'>" + html.escape("\n".join(lines)) + "</pre>"


def render_field_rows(hash_prefix: str) -> str:
    rows = []
    for field, allowed in FIELDS:
        opts = "".join(
            f'<option value="{html.escape(v)}">{html.escape(v)}</option>'
            for v in [""] + allowed)
        confs = "".join(
            f'<option value="{html.escape(c)}">{html.escape(c)}</option>'
            for c in [""] + CONFIDENCES)
        rows.append(
            f'<tr data-field="{html.escape(field)}">'
            f"<td>{html.escape(field)}</td>"
            f'<td><select>{opts}</select></td>'
            f'<td><select class="conf">{confs}</select></td>'
            f'<td><input class="basis" maxlength="40" '
            f'title="at most a 4-word verbatim fragment, or a paraphrase '
            f'(GUIDELINES rule 4)"></td>'
            f'<td><input class="notes"></td></tr>')
    return "\n".join(rows)


def render() -> str:
    with GOLD.open(encoding="utf-8", newline="") as f:
        gold = list(csv.DictReader(f))
    docs = load_documents()
    profiles = load_profiles_index()

    parts = [
        "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>",
        "<title>Akathisia annotation kit — LOCAL ONLY</title>",
        f"<style>{CSS}</style></head><body>",
        "<div class='bar'><strong>LOCAL ADJUDICATION KIT — never commit, never "
        "upload, never share.</strong> Patient text below; the kit and its "
        "exports stay on this machine. Adjudicate per annotation/GUIDELINES.md: "
        "all four fragile fields per profile, basis = at most a 4-word verbatim "
        "fragment or a paraphrase, INSUFFICIENT is a scored outcome. Export CSV "
        "when done and run annotation/ingest.py on the file. This page does not "
        "save as you go: keep the tab open until you have exported.</div>",
        "<div class='wrap'>",
        "<p>Annotator id: <input id='annotator_id' placeholder='e.g. owner-1'> "
        "<button onclick='exportCsv()'>Export CSV</button></p>",
    ]
    n_missing_doc = 0
    for row in gold:
        h = row["user_hash"]
        doc = docs.get(h)
        if doc is None:
            n_missing_doc += 1
        rec = profiles.get(h)
        parts.append(
            f"<div class='user-block' data-user-hash='{html.escape(h)}'>"
            f"<h2>{html.escape(h)}"
            f"<span class='label-chip'>platform: {html.escape(row['platform'])}"
            f"</span><span class='label-chip'>released label: "
            f"{html.escape(row['released_label'])}</span></h2>"
            + render_doc(doc)
            + "<div class='fields'><table><thead><tr><th>field</th><th>value"
              "</th><th>confidence</th><th>basis (≤4 words / paraphrase)"
              "</th><th>notes</th></tr></thead><tbody>"
            + render_field_rows(h)
            + "</tbody></table>"
            + "<details><summary class='extracted'>extracted values "
              "(loader-shaped)</summary>"
            + render_extracted(rec)
            + "</details></div></div>")
    parts.append("</div>")
    parts.append(f"<script>{JS}</script></body></html>")
    return "\n".join(parts), n_missing_doc


def main() -> int:
    text, n_missing = render()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"render_kit: wrote {OUT}")
    print(f"render_kit: missing documents: {n_missing}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
