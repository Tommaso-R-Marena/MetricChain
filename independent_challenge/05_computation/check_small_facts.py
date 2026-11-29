"""Small facts quoted in Parts I, III and IV, checked by enumeration.

 (F1) Z_x(A^{N-1}, T) = 1 + (N-1) x         (Part I, section 9: reading x from the oracle)
 (F2) the single strands TCAAAA and ATCG have the base-pair partition polynomials 1 + 4x and
      1 + 2x + x^2 (adjacent bases may pair), both equal to 9 at x = 2   (Part III, section III.3)
 (F3) stacking model, one strand, pseudoknots allowed: PF(CCGG) = PF(CCAGG) = PF(CCAAAGG) = 6 + theta
      (Part III, thermometer instance)
 (F4) stacking model at theta = 1: the number of structures of a strand is
      (sum_k C(nA,k) C(nT,k) k!) * (sum_k C(nC,k) C(nG,k) k!)            (Part IV, remark in IV.2)
 (F5) Lemma 4.1' of Part I: Psi_x(a, r; N) = sum_i C(a,i) C(N+2r, 2r+i) x^i, against the power series

Run:  python3 check_small_facts.py      (a few seconds)
"""
import sys
from math import comb, factorial
from itertools import product
from bpm_enum import partition_polynomial

COMP = {("A", "T"), ("T", "A"), ("C", "G"), ("G", "C")}


def all_matchings(s):
    """all sets of disjoint complementary pairs (i < j) of one strand: pseudoknots allowed"""
    n = len(s)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n) if (s[i], s[j]) in COMP]
    out = []

    def rec(k, used, cur):
        if k == len(pairs):
            out.append(frozenset(cur))
            return
        rec(k + 1, used, cur)
        i, j = pairs[k]
        if i not in used and j not in used:
            rec(k + 1, used | {i, j}, cur + [(i, j)])

    rec(0, frozenset(), [])
    return out


def stackings(S):
    return sum(1 for (i, j) in S if (i + 1, j - 1) in S)


def bps_polynomial(s):
    poly = {}
    for S in all_matchings(s):
        k = stackings(S)
        poly[k] = poly.get(k, 0) + 1
    return [poly.get(k, 0) for k in range(max(poly) + 1)]


def psi_series(a, r, N, deg):
    """coefficients in x of [z^N] rho(z)^a (1-z)^{-(2r+1)}, rho = 1 + x z/(1-z), by direct expansion"""
    # rho(z)^a = sum over a factors; coefficient of z^n in rho^a as polynomial in x
    # [z^n] rho^a = sum_i C(a,i) x^i C(n-1, i-1)  (n >= 1), 1 if n = 0   -- derived independently below
    res = [0] * (deg + 1)
    # direct multiplication of truncated power series with polynomial coefficients
    one = [[1]] + [[0] for _ in range(N)]                      # series 1
    rho = [[1]] + [[0, 1] for _ in range(N)]                   # 1 + x z + x z^2 + ...

    def mul(f, g):
        h = [[0] for _ in range(N + 1)]
        for i in range(N + 1):
            for j in range(N + 1 - i):
                fi, gj = f[i], g[j]
                prod_ = [0] * (len(fi) + len(gj) - 1)
                for u, cu in enumerate(fi):
                    if cu:
                        for v, cv in enumerate(gj):
                            prod_[u + v] += cu * cv
                hk = h[i + j]
                if len(hk) < len(prod_):
                    hk += [0] * (len(prod_) - len(hk))
                for u, cu in enumerate(prod_):
                    hk[u] += cu
        return h

    inv = [[1] for _ in range(N + 1)]                          # 1/(1-z)
    f = one
    for _ in range(a):
        f = mul(f, rho)
    for _ in range(2 * r + 1):
        f = mul(f, inv)
    c = f[N]
    return [c[i] if i < len(c) else 0 for i in range(deg + 1)]


def run():
    ok = True
    # (F1)
    for N in range(2, 9):
        poly = partition_polynomial(["A" * (N - 1), "T"])
        good = list(poly) == [1, N - 1]
        ok &= good
        print(("OK  " if good else "FAIL"), "(F1) N =", N, "polynomial", list(poly))
    # (F2)
    p1 = list(partition_polynomial(["TCAAAA"]))
    p2 = list(partition_polynomial(["ATCG"]))
    v1 = sum(c * 2 ** i for i, c in enumerate(p1))
    v2 = sum(c * 2 ** i for i, c in enumerate(p2))
    good = p1 == [1, 4] and p2 == [1, 2, 1] and v1 == v2 == 9
    ok &= good
    print(("OK  " if good else "FAIL"), "(F2) TCAAAA", p1, "ATCG", p2, "values at x=2:", v1, v2)
    # (F3)
    for s in ["CCGG", "CCAGG", "CCAAAGG"]:
        p = bps_polynomial(s)
        good = p == [6, 1]
        ok &= good
        print(("OK  " if good else "FAIL"), "(F3)", s, "stacking polynomial", p)
    # (F4)
    for s in ["ACGTACGT", "AATTCCGG", "ATATGC", "CCCGGAAT", "TTTTAACG", "GATTACA"]:
        nA, nC, nG, nT = (s.count(ch) for ch in "ACGT")
        pred = sum(comb(nA, k) * comb(nT, k) * factorial(k) for k in range(min(nA, nT) + 1)) * \
               sum(comb(nC, k) * comb(nG, k) * factorial(k) for k in range(min(nC, nG) + 1))
        cnt = len(all_matchings(s))
        good = cnt == pred
        ok &= good
        print(("OK  " if good else "FAIL"), "(F4)", s, "structures:", cnt, "formula:", pred)
    # (F5)
    n_checked = 0
    good = True
    for a, r, N in product(range(0, 6), range(0, 4), range(0, 8)):
        closed = [comb(a, i) * comb(N + 2 * r, 2 * r + i) for i in range(a + 1)]
        series = psi_series(a, r, N, a)
        good &= (closed == series)
        n_checked += 1
    ok &= good
    print(("OK  " if good else "FAIL"), "(F5) closed form of Psi against the power series:", n_checked, "triples (a, r, N)")
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
