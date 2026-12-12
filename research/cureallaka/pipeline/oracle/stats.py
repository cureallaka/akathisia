#!/usr/bin/env python3
"""Exact tests for the corpus oracle. Stdlib only (math.comb).

binom_tail  - exact one-sided binomial tail. Summed in Decimal at 60 digits
              because at n in the thousands p**i underflows a float long
              before the tail is negligible; the result is then a float.
fisher_exact_2x2 - two-sided Fisher: sum of the hypergeometric probabilities
              of every table (margins fixed) whose probability is <= the
              observed table's, relative tolerance 1e-9. All tables share
              the denominator comb(n, c1), so the comparison is on exact
              integers.
sign_test   - re-exported from pipeline.aggregate.within_user (not re-implemented).
"""

import sys
from decimal import Decimal, localcontext
from fractions import Fraction
from math import comb
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from pipeline.aggregate.within_user import sign_test  # noqa: E402,F401

TOLERANCE_PPB = 1  # 1e-9 relative, as an integer ratio over 10**9


def binom_tail(k, n, p, tail):
    """P(X >= k) for tail 'greater', P(X <= k) for tail 'less'; X ~ Bin(n, p)."""
    if tail not in ("greater", "less"):
        raise ValueError("tail must be 'greater' or 'less'")
    if not (0 <= k <= n):
        raise ValueError("need 0 <= k <= n")
    if not (0.0 <= p <= 1.0):
        raise ValueError("need 0 <= p <= 1")
    idx = range(k, n + 1) if tail == "greater" else range(0, k + 1)
    if p == 0.0:
        return 1.0 if 0 in idx else 0.0
    if p == 1.0:
        return 1.0 if n in idx else 0.0
    with localcontext() as ctx:
        ctx.prec = 60
        pd = Decimal(p)
        qd = Decimal(1) - pd
        total = Decimal(0)
        for i in idx:
            total += Decimal(comb(n, i)) * pd ** i * qd ** (n - i)
        return min(1.0, float(total))


def fisher_exact_2x2(a, b, c, d):
    """Two-sided exact p for [[a, b], [c, d]]."""
    if min(a, b, c, d) < 0:
        raise ValueError("negative cell")
    r1, r2, c1 = a + b, c + d, a + c
    n = r1 + r2
    lo, hi = max(0, c1 - r2), min(r1, c1)

    def num(x):
        return comb(r1, x) * comb(r2, c1 - x)

    obs = num(a)
    total = 0
    for x in range(lo, hi + 1):
        v = num(x)
        if v * 10 ** 9 <= obs * (10 ** 9 + TOLERANCE_PPB):
            total += v
    return min(1.0, float(Fraction(total, comb(n, c1))))
