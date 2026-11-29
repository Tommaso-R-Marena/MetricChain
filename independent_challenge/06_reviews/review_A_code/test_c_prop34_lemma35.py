#!/usr/bin/env python3
"""
Referee A, test (c): Proposition 3.4 and Lemma 3.5.

For each (B, w):
  * Core structures = unpseudoknotted structures of the probe-free system (brute force), with
    b(S0), a(S0) computed literally from section 3.3  ->  Q(b, a) as polynomials in x.
  * For ALL 0 <= r <= m-1, 0 <= s <= W (and a few r > m-1): Z(r, s) by brute force over all
    structures of the system WITH probes (independent of Lemma 3.2 and of the definitions of
    free separators / free T's).
  * Proposition 3.4:  Z(r, s) == sum_{b,a} Q(b,a) g_r(b) g_s(a)   as polynomials in x.
  * Lemma 3.5:  sum_{r,s} kappa_{r,s} Z(r,s) == Q(m-1, 0)  exactly, as Laurent polynomials in x
    (kappa re-derived by the referee; coded from the referee's own derivation), and numerically
    (exact rationals) at x = 3/2, 2/7, 1.
  * power of the test: the same sum with a wrong sign convention must NOT give Q(m-1, 0).
"""
import sys
import time
from fractions import Fraction
from math import factorial
from bf import padd, pmul, ptrim, peval, binom, g_poly
from zcache import Zbf, core_table


def kappa(m, W, r, s, sign_variant=0):
    """Laurent polynomial {exponent: Fraction} of
       (-1)^(m-1-r+s) C(m-1,r)/((m-1)! x^(m-1)) * sum_{l=s}^{W} C(l,s)/(l! x^l)."""
    if sign_variant == 0:
        sg = (-1) ** (m - 1 - r + s)
    elif sign_variant == 1:
        sg = (-1) ** (m - 1 - r)            # wrong on purpose
    else:
        sg = (-1) ** (r + s)                # wrong on purpose unless m is odd
    out = {}
    for l in range(s, W + 1):
        e = -(m - 1 + l)
        out[e] = out.get(e, 0) + Fraction(sg * binom(m - 1, r) * binom(l, s), factorial(m - 1) * factorial(l))
    return out


def lmul_poly(L, p):
    out = {}
    for e, c in L.items():
        for i, a in enumerate(p):
            if a:
                out[e + i] = out.get(e + i, 0) + c * a
    return out


def ladd(L1, L2):
    out = dict(L1)
    for e, c in L2.items():
        out[e] = out.get(e, 0) + c
    return out


def lclean(L):
    return {e: c for e, c in L.items() if c != 0}


def run(B, w, extra_r=1):
    t0 = time.time()
    m = len(B)
    W = sum(w)
    Q, nstruct, ncore = core_table(B, w)
    print(f"B={B} w={w}: m={m} W={W}; probe-free system: {nstruct} structures, {ncore} core structures; "
          f"(b,a) classes: {sorted(Q)}")
    # sanity of the ranges of b and a
    assert all(0 <= b <= m - 1 and 0 <= a <= W for (b, a) in Q)
    Z = {}
    for r in range(0, m - 1 + extra_r + 1):
        for s in range(0, W + 1):
            if r > m - 1 and s > 1:
                continue                     # a few systems with more C-probes than separators
            Z[(r, s)] = Zbf(B, w, r, s)
    # ---- Proposition 3.4
    for (r, s), Zrs in Z.items():
        rhs = []
        for (b, a), q in Q.items():
            rhs = padd(rhs, pmul(q, pmul(g_poly(r, b), g_poly(s, a))))
        if ptrim(rhs) != ptrim(Zrs):
            print("PROPOSITION 3.4 FAILS", B, w, r, s, ptrim(Zrs), ptrim(rhs))
            sys.exit(1)
    print(f"   Proposition 3.4: identity of polynomials verified for {len(Z)} pairs (r, s)")
    # ---- Lemma 3.5
    target = ptrim(Q.get((m - 1, 0), []))
    verdicts = []
    for variant in (0, 1, 2):
        Y = {}
        for r in range(0, m):
            for s in range(0, W + 1):
                Y = ladd(Y, lmul_poly(kappa(m, W, r, s, variant), Z[(r, s)]))
        Y = lclean(Y)
        Ypoly_ok = all(e >= 0 for e in Y) and ptrim([Y.get(e, 0) for e in range(max(Y, default=-1) + 1)]) == target
        if variant == 0:
            if not Ypoly_ok:
                print("LEMMA 3.5 FAILS", B, w, Y, target)
                sys.exit(1)
        else:
            # variant 2 coincides with the true sign when m is odd; variant 1 when W = 0
            same_formula = (variant == 2 and m % 2 == 1) or (variant == 1 and W == 0)
            verdicts.append(f"variant {variant}: " + ("identical to the true formula here" if same_formula
                                                      else ("rejected" if not Ypoly_ok else "NOT rejected")))
    print(f"   Lemma 3.5: sum kappa_(r,s) Z(r,s) == Q(m-1,0) = {target} exactly (Laurent polynomial identity); "
          f"wrong-sign controls: {'; '.join(verdicts)}")
    # numerical form at fixed rational x
    for x in (Fraction(3, 2), Fraction(2, 7), Fraction(1)):
        y = Fraction(0)
        for r in range(0, m):
            for s in range(0, W + 1):
                kap = Fraction((-1) ** (m - 1 - r + s) * binom(m - 1, r), factorial(m - 1)) / x ** (m - 1) \
                    * sum(Fraction(binom(l, s), factorial(l)) / x ** l for l in range(s, W + 1))
                y += kap * peval(Z[(r, s)], x)
        assert y == peval(target, x), (B, w, x, y, peval(target, x))
    print(f"   Lemma 3.5 at x = 3/2, 2/7, 1 (exact rationals): OK   [{time.time() - t0:.1f}s]")
    return target


def main():
    cases = [
        ((2, 3), (2, 2)),          # m = 2, bins of different sizes
        ((2, 2, 2), (2, 2)),       # m = 3
        ((4,), (2, 3)),            # m = 1 (no separator; kappa has only r = 0)
        ((1, 2), (1, 2, 1)),       # items of length one, bin of size one
        ((1, 2, 1), (3, 2)),       # m = 3, an item longer than every bin
        ((3, 2), (2, 3)),          # m = 2, exact packing exists
        ((2, 1), ()),              # k = 0
    ]
    for B, w in cases:
        run(B, w)
    print("PROPOSITION 3.4 and LEMMA 3.5: PASSED on all systems")


if __name__ == '__main__':
    main()
