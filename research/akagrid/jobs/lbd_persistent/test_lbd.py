"""Synthetic checks for lbd.py: a 30-document corpus whose A-B-C links are known by construction.

    py -B jobs/lbd_persistent/test_lbd.py

Construction (thresholds from params_v1.json: B support >= 5, B-C support >= 5,
>= 2 B-paths, A_strict co-occurrence <= 2):
  docs 1-10   A (1-8 are Q1 with a persistence term = A_strict; 9-10 are Q2 = A_broad only)
              each indexed B1, B2, B3, Humans; docs 1-3 also C3 and Zdecoy
  docs 11-15  B1, C1          docs 16-20  B2, C1          docs 21-25  B3, C1
              (docs 11-12, 16-17, 21-22 also C3, so C3-B support is 3 + 2 = 5 for each B)
  docs 26-30  B1, C2, Akathisia, Drug-Induced; doc 30 is Q1 without a persistence term
Expected: kept B = {B1, B2, B3}; C1 has 3 paths (a C-term); C2 has 1 path (not);
C3 has 3 paths but meets A_strict in 3 documents (excluded); Zdecoy has support 3
(< 5, never a B); Humans is not in the family; verdict CONTINUE. Removing C1 from
docs 21-25 leaves C1 with 2 paths and the verdict STOP.
"""

from __future__ import annotations

import json
import math
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import lbd  # noqa: E402

PARAMS = json.loads((HERE / "params_v1.json").read_text(encoding="utf-8"))
FAMILY = {"B1", "B2", "B3", "C1", "C2", "C3", "Zdecoy", "Akathisia, Drug-Induced"}


def corpus(drop_c1_from_b3: bool = False):
    records, tags = {}, {}
    for i in range(1, 31):
        p = str(i)
        mesh = set()
        title, abstract = "a study", ""
        if i <= 10:
            mesh |= {"B1", "B2", "B3", "Humans"}
            if i <= 3:
                mesh |= {"C3", "Zdecoy"}
            if i <= 8:
                tags[p] = ["Q1"]
                abstract = ["Akathisia persisted after withdrawal.", "Chronic akathisia.",
                            "Tardive akathisia", "after stopping the drug", "post-withdrawal course",
                            "protracted course", "on DISCONTINUATION", "persistent symptoms"][i - 1]
            else:
                tags[p] = ["Q2"]
        elif i <= 15:
            mesh |= {"B1", "C1"}
        elif i <= 20:
            mesh |= {"B2", "C1"}
        elif i <= 25:
            mesh |= {"B3"} | (set() if drop_c1_from_b3 else {"C1"})
        else:
            mesh |= {"B1", "C2", "Akathisia, Drug-Induced"}
            if i == 30:
                tags[p] = ["Q1"]
                abstract = "acute akathisia in the emergency department"
        if i in (11, 12, 16, 17, 21, 22):
            mesh.add("C3")
        records[p] = {"title": title, "abstract": abstract, "mesh": mesh}
    return records, tags


def run(drop=False):
    records, tags = corpus(drop)
    strict, broad = lbd.a_sets(records, tags, PARAMS["a_sets"]["persistence_regex"])
    docs = {p: r["mesh"] for p, r in records.items()}
    return strict, broad, lbd.lbd(docs, broad, strict, broad, FAMILY, PARAMS), lbd.lbd(docs, strict, strict, broad, FAMILY, PARAMS)


class TestLBD(unittest.TestCase):
    def test_haldane_hand_computed(self):
        # B1 under A_broad: a=10 (A with B1), b=0, c=10 (not-A with B1), d=10.
        lor, se, lo, hi = lbd.haldane(10, 0, 10, 10)
        self.assertAlmostEqual(lor, math.log(21), places=12)            # (10.5*10.5)/(0.5*10.5) = 21
        self.assertAlmostEqual(se, math.sqrt(3 / 10.5 + 2), places=12)  # 1/10.5 * 3 + 1/0.5
        self.assertAlmostEqual(lor, 3.044522437723423, places=12)
        self.assertAlmostEqual(se, 1.5118578920369088, places=12)
        self.assertAlmostEqual(lo, 3.044522437723423 - 1.96 * 1.5118578920369088, places=12)
        self.assertGreater(lo, 0)
        # B2: a=10, b=0, c=5, d=15 -> ln(10.5*15.5 / (0.5*5.5))
        self.assertAlmostEqual(lbd.haldane(10, 0, 5, 15)[0], math.log(10.5 * 15.5 / (0.5 * 5.5)), places=12)

    def test_a_sets(self):
        strict, broad, _, _ = run()
        self.assertEqual(strict, {str(i) for i in range(1, 9)})   # doc 30 is Q1 but acute only
        self.assertEqual(broad, {str(i) for i in range(1, 11)})

    def test_b_terms(self):
        _, _, broad_res, _ = run()
        self.assertEqual(set(broad_res["b_kept"]), {"B1", "B2", "B3"})
        self.assertEqual(broad_res["b_kept"]["B1"]["support_a"], 10)
        self.assertEqual(broad_res["b_kept"]["B1"]["support_not_a"], 10)
        self.assertEqual(broad_res["b_kept"]["B1"]["lor"], round(math.log(21), 4))
        self.assertNotIn("Zdecoy", broad_res["b_kept"])   # support 3 < 5
        self.assertNotIn("Humans", broad_res["b_kept"])   # not in the family

    def test_c_terms_and_verdict(self):
        _, _, broad_res, strict_res = run()
        self.assertEqual(set(broad_res["c_terms"]), {"C1"})           # C2: 1 path; C3: A_strict 3 > 2
        c1 = broad_res["c_terms"]["C1"]
        self.assertEqual([r["b"] for r in c1["paths"]], ["B1", "B2", "B3"])
        self.assertEqual([r["support_b_c"] for r in c1["paths"]], [5, 5, 5])
        self.assertEqual(c1["a_strict_c"], 0)
        self.assertEqual(c1["paths"][0]["pmids_b_c"], ["15", "14", "13", "12", "11"])
        self.assertEqual(c1["paths"][0]["pmids_a_b"], ["10", "9", "8", "7", "6"])
        self.assertEqual(lbd.verdict(broad_res), "CONTINUE")
        self.assertEqual(set(strict_res["c_terms"]), {"C1"})
        self.assertNotIn("Akathisia, Drug-Induced", broad_res["c_terms"])   # A-defining, excluded

    def test_c3_excluded_only_by_a_strict_novelty(self):
        records, tags = corpus()
        strict, broad = lbd.a_sets(records, tags, PARAMS["a_sets"]["persistence_regex"])
        relaxed = json.loads(json.dumps(PARAMS))
        relaxed["c_terms"]["max_a_strict_cooccurrence_docs"] = 3
        res = lbd.lbd({p: r["mesh"] for p, r in records.items()}, broad, strict, broad, FAMILY, relaxed)
        self.assertEqual(res["c_terms"]["C3"]["n_paths"], 3)
        self.assertEqual(res["c_terms"]["C3"]["a_strict_c"], 3)

    def test_stop_the_line(self):
        _, _, broad_res, _ = run(drop=True)
        self.assertEqual(broad_res["c_terms"]["C1"]["n_paths"], 2)
        self.assertEqual(broad_res["n_c_ge3_paths"], 0)
        self.assertEqual(lbd.verdict(broad_res), "STOP")

    def test_deterministic_render(self):
        s1 = {"a_counts": {"A_strict": 8, "A_broad": 10}, "stop_the_line": {"verdict": "CONTINUE", "c_terms_ge3_paths": 1}}
        _, _, b, st = run()
        s1["results"] = {"A_strict": st, "A_broad": b}
        self.assertEqual(lbd.render_md(s1), lbd.render_md(json.loads(lbd.dump(s1))))


if __name__ == "__main__":
    unittest.main(verbosity=1)
