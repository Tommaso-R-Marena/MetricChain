"""End-to-end check of Lemma 3.5 (reading off the saturated part from the partition
functions of the systems with r C-probes and s A-probes) on brute-force data.

For a small walled packing system the partition polynomials Z(r, s) of the systems
with r = 0..m-1 C-probes and s = 0..W A-probes are computed by exhaustive
enumeration of the full systems (probes included; no formula of the proofs is
used, only the symmetry between identical probes).  Then, at several rational x,
    sum_{r,s} kappa_{r,s}(x) Z(r,s)(x)
is compared with Q(m-1, 0)(x) obtained from a separate enumeration of the core
structures with all separators exposed and no exposed unpaired T.

Run:  python3 check_end_to_end.py        (a few minutes)
"""
import sys
from fractions import Fraction
from itertools import permutations
from math import comb, factorial
from bpm_enum import layout, noncrossing_matchings
from check_soft_packing import restricted_polynomial


def falling(a, i):
    out = 1
    for t in range(i):
        out *= (a - t)
    return out


def partition_polynomial_with_probes(template, items, r, s):
    """Z(r, s) as a coefficient list, strands distinguishable.  Identical probes are
    interchangeable, so only strand orders with the probes of each kind in increasing
    index order are tried and each structure found (with probes unlabelled) is
    counted [r]_i [s]_l times, i, l the numbers of paired C- and A-probes."""
    strands = [template] + ["T" * w for w in items] + ["C"] * r + ["A"] * s
    k = len(items)
    c = len(strands)
    seen = set()
    others = list(range(1, c))
    for perm in set(permutations(others)):
        cs = [t for t in perm if k < t <= k + r]
        as_ = [t for t in perm if t > k + r]
        if cs != sorted(cs) or as_ != sorted(as_):
            continue
        order = (0,) + perm
        pos, letter, last = layout(strands, order)
        for mt in noncrossing_matchings(letter, True, pos):
            core, csites, asites = [], [], []
            for p, q in mt:
                a, b = sorted((pos[p], pos[q]))
                if b[0] <= k:
                    core.append((a, b))
                elif b[0] <= k + r:
                    csites.append(a)
                else:
                    asites.append(a)
            seen.add((frozenset(core), frozenset(csites), frozenset(asites)))
    poly = {}
    for core, csites, asites in seen:
        d = len(core) + len(csites) + len(asites)
        poly[d] = poly.get(d, 0) + falling(r, len(csites)) * falling(s, len(asites))
    out = [0] * (max(poly) + 1)
    for d, v in poly.items():
        out[d] = v
    return out


def evalp(poly, x):
    return sum(Fraction(c) * x ** i for i, c in enumerate(poly))


def kappa(m, W, r, s, x):
    tot = sum(Fraction(comb(l, s), factorial(l)) / x ** l for l in range(s, W + 1))
    return Fraction((-1) ** (m - 1 - r + s) * comb(m - 1, r), factorial(m - 1)) / x ** (m - 1) * tot


def run():
    ok = True
    for bins, items in [([2, 2], [2, 2]), ([2, 1], [3]), ([3, 2], [3, 2])]:
        m, W = len(bins), sum(items)
        template = "G".join("A" * B for B in bins)
        Z = {}
        for r in range(m):
            for s in range(W + 1):
                Z[(r, s)] = partition_polynomial_with_probes(template, items, r, s)
        Yp, _ = restricted_polynomial(bins, items)
        for x in [Fraction(2), Fraction(1), Fraction(1, 3), Fraction(7, 5)]:
            lhs = sum(kappa(m, W, r, s, x) * evalp(Z[(r, s)], x) for r in range(m) for s in range(W + 1))
            rhs = evalp(Yp, x)
            good = (lhs == rhs)
            ok &= good
            print(("OK  " if good else "FAIL"), "bins", bins, "items", items, "x =", x,
                  "| sum kappa*Z =", lhs, "| Q(m-1,0) =", rhs)
            sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
