"""P5p validation layer: the report (HANDOFF-2026-10-11 T4). Generated from runs/P5P/*.json; no typed number.

    py -B discovery/mechmap/engine/val1/report.py           # runs/P5P/metrics.json, REPORT.md's generated block and
                                                            #   registration-draft.json
    py -B discovery/mechmap/engine/val1/report.py --check   # exit 1 unless both regenerate byte for byte
    py -B discovery/mechmap/engine/val1/report.py registered [--check]   # P5o: runs/P5O/metrics.json and REPORT.md

metrics.json: counts read from roles.json, starts.json, candidates.json, n3-counts.json, coverage.json, slices.json,
va-frame.json and timings.json, each file's sha256 and bytes, the large files kept under MM/work/p5p/ (none so far), the
self-test totals (both self-tests run as subprocesses: engine/val1/selftest.py and engine/v8/selftest.py) and the
interpretations I9-n. REPORT.md: the prose outside the markers is kept as written; the block between them is
regenerated. No wall-clock time and no commit id, so an unchanged rerun is byte-identical.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

import val1path  # noqa: F401  (first: the import path)
from graph import MM, dumps_doc

RUN_DIR = os.path.join(MM, "runs", "P5P")
HERE = os.path.dirname(os.path.abspath(__file__))
INPUTS = ("roles.json", "starts.json", "candidates.json", "n3-counts.json", "coverage.json", "slices.json", "va-frame.json",
          "timings.json")
BEGIN, END = "<!-- BEGIN GENERATED (engine/val1/report.py) -->", "<!-- END GENERATED -->"
INTERPRETATIONS = [
    ("I9-1", "roles", "a ChEBI class stands only for start drugs (pass-2 start drugs and ADDED_START role drugs); it adds no start"),
    ("I9-2", "roles", "class membership from the drug's own has_role targets and is_a ancestors; roles inherited through is_a ancestors are not read"),
    ("I9-3", "roles", "precedence applied to every class role: a drug-level role outranks any class role it does not also hold"),
    ("I9-4", "trigger classes", "CALCIUM_CHANNEL_BLOCKER and OTHER:<id> only in ACUTE and ADAPTED (drug present)"),
    ("I9-5", "trigger classes", "a CAUSE start in a state with no class carries NONE: it counts in E_cause and adds no class"),
    ("I9-6", "starts", "the lasting-adaptation starts are UNLABELLED (never counted); their WITHDRAWAL_EMERGENT class is listed only"),
    ("I9-7", "starts", "added starts: Q1 ACUTE and Q2 ADAPTED, EARLY and LATE_WITHDRAWAL; basis every usable R1-ChEMBL statement from the drug and GtoPdb rows at DRD2 or ADORA2A; no lasting-adaptation start added"),
    ("I9-8", "trigger classes", "SSRI_SNRI's mechanism: a usable R1-ChEMBL INHIBITS or INHIBITS_TRANSPORT statement on SLC6A4 or SLC6A2"),
    ("I9-9", "shortlist, G5", "two trigger classes count only when witnessed by two distinct drugs"),
    ("I9-10", "N1", "the relation sign class is the statements' sign field, joined when parallel statements differ; source level is the node's own level"),
    ("I9-11", "N2", "a drug with no L1 target is in its own bin 0"),
    ("I9-12", "N3", "a candidate's study volume is log10(count + 1); the window widens to the kind's full range at most"),
    ("I9-13", "G1", "'some construct' read as a construct of the mapping set"),
    ("I9-14", "G4", "node sets exclude the starts and the constructs; one shortest exemplar per CAUSE drug"),
    ("I9-15", "G6", "PASS needs one exemplar with a stated onset and every stated onset at WEEKS or faster; FAIL when every exemplar has a MONTHS_PLUS onset"),
    ("I9-16", "time slice", "a MIXED new drug is reported apart and is outside the share; an ELEVATED one has sign +1"),
    ("I9-17", "time slice", "in a slice only facts IN_SLICE there seed a role; a held-out or EXCLUDED_PRIOR_MENTION drug takes no class role there"),
    ("I9-18", "statistic", "an exemplar is a shortest witness (fewest hops); among equal-hop paths the one the backward search reaches first"),
    ("I9-19", "timings", "t_stat_real includes the exemplars; the components-only time is recorded beside it"),
    ("I9-20", "statistic", "a node whose witness search passes engine v6's step bound is UNVERIFIED and never counts"),
    ("I9-21", "N3", "a candidate with no store entity record is named by the gene symbol runs/P5Q/expression.json registers"),
]


ROOT = os.path.normpath(os.path.join(MM, "..", ".."))
P = "discovery/mechmap/"
REGISTRATION_PATTERNS = [
    P + "registry/validation-v1.json", P + "registry/engine-x-v*.json", P + "registry/templates-v3.json",
    P + "registry/vocab-v3.json", P + "registry/gate-v2.json", P + "registry/routes-v4.json", P + "registry/seats-v2.json",
    P + "registry/hosts-v4.json", P + "registry/licences-v5.json", P + "registry/c-facts-v3.*", P + "registry/controls-v1.json",
    P + "registry/cutoffs-v1.json", P + "registry/heldout-rule-v1.json", P + "registry/newdrugs-v1.jsonl",
    P + "registry/nulls-v1.json", P + "registry/thresholds-v1.json", P + "registry/bridge-v1.json", P + "registry/vb-v2.json",
    P + "registry/prompts/**", P + "engine/**", P + "tools/panel/**", P + "store/r3e/**", P + "runs/P5Q/expression.json",
] + [P + "runs/P5P/" + n for n in INPUTS] + ["swarm/router.mjs"]


def registration_draft():
    """The paths and globs P5o passes to `register.py write P5O` (HANDOFF-2026-10-11 T4 s2): a list, not a
    registration. Each pattern's matched file count is recorded (register.py refuses a pattern that matches none)."""
    import glob
    rows = []
    for pat in REGISTRATION_PATTERNS:
        hits = [h for h in glob.glob(os.path.join(ROOT, pat), recursive=True) if os.path.isfile(h)
                and "__pycache__" not in h]
        rows.append({"pattern": pat, "files_matched_now": len(hits)})
    return {"label": "BUILD", "schema": "mechmap/p5p/registration-draft/v1", "status": "DRAFT: a list, not a registration",
            "command": "py -B discovery/mechmap/tools/register.py write P5O " + " ".join(REGISTRATION_PATTERNS),
            "patterns": rows,
            "not_in_the_brief_list": {"discovery/mechmap/SPEC.md": "registered by P5Q (v1.14 now); P5o decides",
                                      "discovery/mechmap/work/cache/gtopdb/": "the GtoPdb 2026.3 files (gitignored); their "
                                                                              "sha256 are in runs/P5P/starts.json and runs/P5Q/starts.json"},
            "note": "the counts (n_N1, n_N2) P5o registers come from runs/P5P/timings.json proposed"}


def load(name):
    with open(os.path.join(RUN_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def file_facts():
    out = {}
    for n in INPUTS:
        p = os.path.join(RUN_DIR, n)
        if os.path.exists(p):
            b = open(p, "rb").read().replace(bytes([13, 10]), bytes([10]))  # LF-normalised, as register.py hashes
            out[n] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
        else:
            out[n] = None
    return out


def selftests():
    out = {}
    for name, path in (("val1", os.path.join(HERE, "selftest.py")), ("v8", os.path.join(val1path.V8, "selftest.py"))):
        r = subprocess.run([sys.executable, "-B", path], capture_output=True, text=True, encoding="utf-8")
        line = (r.stdout.strip().splitlines() or [""])[-1]
        m = re.match(r"selftest (PASS|FAIL) \((\d+)", line)
        out[name] = {"status": m.group(1) if m else "ERROR", "checks": int(m.group(2)) if m else None, "exit": r.returncode}
    return out


def metrics(st=None):
    roles, starts = load("roles.json"), load("starts.json")
    m = {"label": "BUILD", "schema": "mechmap/p5p/metrics/v1", "registry": "validation-v1.json",
         "files": file_facts(), "large_files_in_work": {},
         "roles": roles["counts"], "starts": starts["counts"]}
    for key, name, pick in (("candidates", "candidates.json", lambda d: d["counts"]),
                            ("n3", "n3-counts.json", lambda d: {"counts": d["counts"], "rows": len(d["rows"]),
                                                                "rows_sha256": d["rows_sha256"]}),
                            ("coverage", "coverage.json", lambda d: d["counts"]),
                            ("slices", "slices.json", lambda d: d["cutoffs"]),
                            ("va_frame", "va-frame.json", lambda d: {"statements": d["statements"], "by_route": d["by_route"],
                                                                     "frame_sha256": d["frame_sha256"],
                                                                     "sample_drawn": d["sample_drawn"]}),
                            ("timings", "timings.json", lambda d: d)):
        p = os.path.join(RUN_DIR, name)
        m[key] = pick(load(name)) if os.path.exists(p) else None
    m["selftests"] = st if st is not None else selftests()
    m["interpretations"] = [{"id": i, "where": w, "reading": t} for i, w, t in INTERPRETATIONS]
    return m


def cell(x):
    return str(x).replace("|", chr(92) + "|")


def table(rows, head):
    out = ["| " + " | ".join(cell(h) for h in head) + " |", "|" + "---|" * len(head)]
    out += ["| " + " | ".join(cell(x) for x in r) + " |" for r in rows]
    return out


def block(m):
    L = [BEGIN, "", "Generated from runs/P5P/*.json by engine/val1/report.py. BUILD artefacts only: no vector value, gate "
         "verdict, null value, percentile or shortlist on real data.", ""]
    r = m["roles"]
    L += ["### Roles", ""] + table(sorted(r["role_drugs_by_role_and_start_status"].items()), ["role|start status", "drugs"])
    L += ["", f"UNRESOLVED: {len(r['unresolved'])}; MIXED_EVIDENCE: {', '.join(r['mixed_evidence']) or 'none'}; "
          f"class roles outranked: {', '.join(r['outranked']) or 'none'}", ""]
    L += table(sorted(r["class_members"].items()), ["class", "members"]) + [""]
    L += table(sorted(r["trigger_class_members_by_state"].items()), ["state|trigger class", "CAUSE drugs"]) + [""]
    s = m["starts"]
    L += ["### Starts", "", f"total {s['total']}, added {s['added']}", ""]
    c = m.get("candidates")
    if c:
        L += ["### Candidates by kind", ""] + table(sorted(c["by_kind"].items()), ["kind", "candidates"])
        L += ["", f"total {c['candidates']}; unverified (node, end, sign) triples {c['unverified_node_end_sign_triples']}", ""]
    n = m.get("n3")
    if n:
        L += ["### N3 counts", ""] + table(sorted(n["counts"].items()), ["status", "candidates"]) + [""]
    cv = m.get("coverage")
    if cv:
        L += ["### Coverage by role and state", ""] + table(sorted(cv.items()), ["role|state|status", "drugs"]) + [""]
    sl = m.get("slices")
    if sl:
        rows = []
        for cut, x in sorted(sl.items()):
            rc = x["records"]
            rows.append([cut, rc.get("records_kept"), rc.get("undated", 0), rc.get("after_cutoff", 0),
                         rc.get("kept_held_out_start_step", 0), x["usable"], x["held_out_units"]])
        L += ["### Time slices", ""] + table(rows, ["cutoff", "records kept", "undated", "after cutoff",
                                                     "held-out start steps kept", "usable", "held-out units"]) + [""]
        for cut, x in sorted(sl.items()):
            L += [f"{cut} held-out units by source|share|status: " +
                  "; ".join(f"{k} {v}" for k, v in sorted(x["held_out_by_source_share_status"].items()))]
        L += [""]
    va = m.get("va_frame")
    if va:
        L += ["### V-A frame (no sample drawn)", ""] + table(sorted(va["by_route"].items()), ["route", "statements"])
        L += ["", f"total {va['statements']}", ""]
    t = m.get("timings")
    if t:
        me, p = t["measured"], t["proposed"]
        rows = [["t_stat_real", me["t_stat_real"]["median_s"]], ["t_stat_real_components_only",
                                                                 me["t_stat_real_components_only"]["median_s"]],
                ["t_rewire_synth", me["t_rewire_synth"]["median_s"]], ["t_permutation", me["t_permutation"]["median_s"]]]
        rows += [[f"t_stat_slice {k}", v["median_s"]] for k, v in sorted(me["t_stat_slice"].items())]
        L += ["### Timings (median of 3, seconds) and PROPOSED counts", ""] + table(rows, ["measure", "seconds"])
        L += ["", f"t_network {p['t_network_s']} s; n_N1 by the rule {p['n_N1_rule']} -> {p['n_N1']} ({p['n_N1_status']}); "
              f"n_N2 {p['n_N2']} ({p['n_N2_status']})", ""]
    st = m["selftests"]
    L += ["### Self-tests", ""] + table([[k, v["status"], v["checks"]] for k, v in sorted(st.items())],
                                        ["self-test", "status", "checks"]) + [""]
    L += ["### Interpretations", ""] + table([[x["id"], x["where"], x["reading"]] for x in m["interpretations"]],
                                             ["id", "where", "reading"]) + ["", END]
    return "\n".join(L) + "\n"


def report_text(old, blk):
    if old and BEGIN in old and END in old:
        a, b = old.index(BEGIN), old.index(END) + len(END)
        rest = old[b:]
        if rest.startswith("\n"):
            rest = rest[1:]
        return old[:a] + blk + rest
    head = old if old else "# P5p — validation layer build (BUILD artefacts)\n\n"
    return head + ("" if head.endswith("\n\n") else "\n") + blk


def main(argv):
    if argv[:1] == ["registered"]:
        import report_p5o  # P5o: the registered report (runs/P5O/), report_p5o.py
        return report_p5o.main(argv[1:], selftests)
    check = "--check" in argv
    m = metrics()
    mt = dumps_doc(m)
    rp = os.path.join(RUN_DIR, "REPORT.md")
    old = open(rp, encoding="utf-8").read() if os.path.exists(rp) else ""
    rt = report_text(old, block(m))
    rd = dumps_doc(registration_draft())
    rdp = os.path.join(RUN_DIR, "registration-draft.json")
    if check:
        stale = []
        if not os.path.exists(rdp) or open(rdp, encoding="utf-8").read() != rd:
            stale.append("registration-draft.json")
        mp = os.path.join(RUN_DIR, "metrics.json")
        if not os.path.exists(mp) or open(mp, encoding="utf-8").read() != mt:
            stale.append("metrics.json")
        if old != rt:
            stale.append("REPORT.md")
        print("report --check: " + ("identical" if not stale else "STALE " + ", ".join(stale)))
        return 0 if not stale else 1
    with open(os.path.join(RUN_DIR, "metrics.json"), "w", encoding="utf-8", newline="\n") as f:
        f.write(mt)
    with open(rp, "w", encoding="utf-8", newline="\n") as f:
        f.write(rt)
    with open(rdp, "w", encoding="utf-8", newline=chr(10)) as f:
        f.write(rd)
    print("report: metrics.json, REPORT.md and registration-draft.json written; selftests", json.dumps(m["selftests"], sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
