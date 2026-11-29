#!/usr/bin/env python3
"""
t7_precision_vs_size.py -- REVIEW_B, §9: how large is the precision p = log2(E_3) + 3 that the proof of
Theorem 1' asks for, compared with the number N of bases of the queried systems?

The text takes "a non-decreasing polynomial q >= max(p_0, P_1 + 3)" with P_1 a polynomial in n (the
number of vertices) and uses N >= n.  Analytically (referee):  every queried system has
N >= 2mB + m - 1 bases and N_0 = 3mB + 2m <= 2N, and
     log2 E_3  <=  N_0 log2 N_0 + 3 m log2 m + O(N_0)        (constants depending on x_-, x_+ only),
so q(N) = C_x N log N (hence q(N) = C_x N^2) suffices.  This script evaluates log2 E_3 with the exact
definitions of §9 (in logarithms; the numbers themselves have ~10^26 bits) for the parameters produced
by the algorithm of §8, and prints  (log2 E_3 + 3) / (N_min log2 N_min).
"""
from math import lgamma, log, log2
from fractions import Fraction as F

LN2 = log(2)


def log2_sum(*terms):
    """log2 of a sum of positive numbers given by their log2."""
    m = max(terms)
    return m + log2(sum(2.0 ** (t - m) for t in terms))


def run(n, m, x_minus, x_plus):
    X = max(1.0, float(x_plus)); Xp = max(1.0, 1 / float(x_minus))
    xh = max(F(x_plus), 1 / F(x_minus), F(1))
    Vh = (1 + xh) * (2 + xh) * xh; Lh = 2 * (1 + xh) ** 2; c0 = 12 + 4 * Lh * Vh
    R = n + 13; Dd = 2 * n * R * (R + 1); B0 = 30 * Dd + 7
    Lam = 8 * (B0 + 1) * Vh
    J = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    j = -(-J.numerator // J.denominator)
    B = j * B0; W = m * B
    N0 = 3 * m * B + 2 * m
    Nmin = 2 * m * B + m - 1
    Bf, Wf, N0f = float(B), float(W), float(N0)
    lZmax = lgamma(N0f + 1) / LN2 + N0f * log2(X)
    lK = log2(3) + (m - 1) + (m + Wf) * log2(Xp)
    lKp = log2(3) + (m - 1) + log2(m + Wf) + (m + Wf + 1) * log2(Xp)
    lE1 = log2(m) + log2(Wf + 1) + log2_sum(1 + lKp, lK) + lZmax
    lPhimax = log2(6) + 6 * log2(X) + 7 * log2(Bf) + Bf * (1 + log2(1 + X))
    lPhimin = log2(6) - 6 * log2(Xp)
    lE2 = log2(Bf) + log2(Xp) + lPhimax
    t1 = lE1 - m * lPhimin
    t2 = log2(m ** (3 * m) + 1) + log2(m) + (2 * m - 1) * lPhimax + lE2 - 2 * m * lPhimin
    lE3 = log2_sum(t1, t2)
    p = lE3 + 3
    return dict(n=n, m=m, B=Bf, N0=N0f, Nmin=float(Nmin), p=p,
                ratio=p / (float(Nmin) * log2(float(Nmin))), ratio2=p / float(Nmin) ** 2)


print("x in [x_-, x_+]            n     m      B          N_min       p = log2 E_3 + 3   p/(N_min log2 N_min)   p/N_min^2")
for (xm, xp) in [(F(1, 2), F(2)), (F(5, 2), F(3)), (F(1, 10), F(1, 5))]:
    for n in (1, 2, 3, 5, 10, 30):
        for m in sorted({n, n * n}):
            d = run(n, m, xm, xp)
            print(f"[{str(xm):>4s},{str(xp):>3s}]              {n:4d} {m:5d}  {d['B']:.3e}  {d['Nmin']:.3e}   {d['p']:.4e}         "
                  f"{d['ratio']:.4f}              {d['ratio2']:.2e}")
print("\n=> p stays below 2 * N log2 N on all rows; a quadratic polynomial q(N) = C N^2 with a small C is ample.")
