"""Exhaustive checks of the structure theory of 'walled bin-packing' systems.

System: template  A^{B_1} G A^{B_2} G ... G A^{B_m}  and items  T^{w_1}, ..., T^{w_k}.
For a structure S of this core let b(S) be the number of exposed separators G and
a_T(S) the number of exposed unpaired T's.  The restricted polynomial is

    Y(x) = sum over S with b(S) = m-1 and a_T(S) = 0 of x^{|S|}.

Checked here, as identities between integer polynomials in x:

(S) Y(x) equals the 'soft packing' sum of Proposition S:
      sum over maps beta: items -> bins, orders of the items inside each bin, span
      lengths L_U and gaps, of  prod_U t(w_U, L_U),
    t(1,1) = x,  t(w, L) = x^2 * sum_j C(w-2, j) C(L-2, j) x^j  (w, L >= 2);
(W) with m-1 single-base strands C added, the number of structures in which every
    base is paired equals  (m-1)! * sum over exact packings beta of prod_b r_b!.

Run:  python3 check_soft_packing.py      (a few minutes)
"""
import sys
from math import comb, factorial
from itertools import product, permutations
from bpm_enum import enumerate_structures, exposure, poly_add, poly_mul, poly_trim


def omega(a, b):
    return [comb(a, j) * comb(b, j) for j in range(min(a, b) + 1)]


def t_weight(w, L):
    """polynomial weight of an item of length w covering a span of length L (None if impossible)"""
    if w == 1:
        return [0, 1] if L == 1 else None
    if L < 2:
        return None
    return poly_mul([0, 0, 1], omega(w - 2, L - 2))


def bin_weight(ws, B):
    """sum over span lengths and gaps for the items ws (in a fixed order) in a bin of size B"""
    r = len(ws)
    if r == 0:
        return [1]
    total = [0]

    def rec(i, used, acc):
        nonlocal total
        if i == r:
            free = B - used
            total = poly_add(total, [c * comb(free + r, r) for c in acc])
            return
        for L in range(1, B - used + 1):
            tw = t_weight(ws[i], L)
            if tw is None:
                continue
            rec(i + 1, used + L, poly_mul(acc, tw))

    rec(0, 0, [1])
    return total


def soft_packing_polynomial(bins, items):
    m, k = len(bins), len(items)
    total = [0]
    for beta in product(range(m), repeat=k):
        term = [1]
        for b in range(m):
            ws = [items[i] for i in range(k) if beta[i] == b]
            # the weight does not depend on the order of the items inside the bin
            term = poly_mul(term, [factorial(len(ws)) * c for c in bin_weight(ws, bins[b])])
        total = poly_add(total, term)
    return poly_trim(total)


def restricted_polynomial(bins, items):
    template = "G".join("A" * B for B in bins)
    strands = [template] + ["T" * w for w in items]
    res = enumerate_structures(strands)
    seps = [i for i, ch in enumerate(template) if ch == "G"]
    out = [0]
    for s, orders in res.items():
        exp = exposure(strands, s, orders[0])
        if not all((0, i) in exp for i in seps):
            continue
        if any(strands[t][i] == "T" for (t, i) in exp):
            continue
        k = len(s)
        if k >= len(out):
            out.extend([0] * (k - len(out) + 1))
        out[k] += 1
    return poly_trim(out), len(res)


def perfect_count_brute(bins, items):
    template = "G".join("A" * B for B in bins)
    strands = [template] + ["T" * w for w in items] + ["C"] * (len(bins) - 1)
    res = enumerate_structures(strands)
    nb = sum(len(s) for s in strands)
    return sum(1 for s in res if 2 * len(s) == nb), len(res)


def perfect_count_formula(bins, items):
    m, k = len(bins), len(items)
    tot = 0
    for beta in product(range(m), repeat=k):
        load = [0] * m
        cnt = [0] * m
        for i in range(k):
            load[beta[i]] += items[i]
            cnt[beta[i]] += 1
        if load == list(bins):
            p = 1
            for c in cnt:
                p *= factorial(c)
            tot += p
    return factorial(m - 1) * tot


def run():
    ok = True
    cases_S = [
        ([2, 2], [2, 2]),
        ([3, 3], [2, 1, 3]),
        ([3, 3], [3, 3]),
        ([2, 3], [2, 3]),
        ([4, 4], [2, 2, 2, 2]),
        ([3, 3, 3], [3, 3, 3]),
        ([4, 2], [3, 3]),
        ([5, 4], [4, 3, 2]),
        ([2, 2, 2], [2, 2, 2]),
    ]
    for bins, items in cases_S:
        brute, n = restricted_polynomial(bins, items)
        pred = soft_packing_polynomial(bins, items)
        good = brute == pred
        ok &= good
        print(("OK  " if good else "FAIL"), "(S) bins", bins, "items", items, "| core structures:", n,
              "| Y =", brute if good else (brute, pred))
        sys.stdout.flush()
    cases_W = [
        ([2, 2], [2, 2]),
        ([3, 3], [2, 1, 3]),
        ([3, 3], [3, 3]),
        ([2, 3], [2, 3]),
        ([3, 3], [2, 2, 2]),
        ([4, 4], [2, 2, 2, 2]),
        ([2, 2, 2], [2, 2, 2]),
        ([4, 2], [3, 3]),
        ([3, 2], [3, 1, 1]),
    ]
    for bins, items in cases_W:
        brute, n = perfect_count_brute(bins, items)
        pred = perfect_count_formula(bins, items)
        good = brute == pred
        ok &= good
        print(("OK  " if good else "FAIL"), "(W) bins", bins, "items", items, "| structures:", n,
              "| fully paired:", brute, "| formula:", pred)
        sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
