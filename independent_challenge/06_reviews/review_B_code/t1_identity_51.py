#!/usr/bin/env python3
"""
t1_identity_51.py -- REVIEW_B test (a).

(1) Four independent evaluations of Psi_x(a,r;N) agree exactly (rationals):
      psi_def   : truncated power-series arithmetic straight from the definition in §4
      psi_text  : the formula printed in §8  (sum_n ([z^n]rho^a) C(N-n+2r,2r), with the binomial sum)
      psi_fast  : referee's closed form  sum_i C(a,i)(x-1)^i C(N-i+a+2r, a+2r)
      recurrence: referee's three-term recurrence for [z^n] rho^a
(2) Identity (5.1):  Psi_x(a,r;N) = rho(z)^a z^{-N} E_z[ z^{N-S_a} C(N-S_a+2r,2r) ; S_a <= N ],
    where the law of S_a is obtained by convolving the law of xi a times (NOT from the coefficients
    of rho^a), in exact rational arithmetic, for several rational z in (0,1).
    Edge cases a = 0, N = 0, r = 0 are included and counted separately.
(3) [z^l] (1-z)^{-(2r+1)} = C(l+2r, 2r).
(4) Lemma 4.1 (used through Proposition 4.2): sum_b Omega_x(a,b) z^b = rho^a/(1-z).
(5) Lemma 4.1' (added to the text in version b46a308 and used in §8 for "Phi > 0" and for the running
    time):  Psi_x(a,r;N) = sum_{i=0}^{a} C(a,i) C(N+2r, 2r+i) x^i, and its instance
    Psi_x(B-6,3;B-6) = sum_i C(B-6,i) C(B,6+i) x^i  with constant term C(B,6).
"""
from fractions import Fraction as F
from math import comb
import sys, time
from psi_lib import (psi_def, psi_text, psi_fast_fraction, rho_pow_coeffs_scaled,
                     rho_pow_coeff_text, series_mul)

t0 = time.time()
fails = 0
checks = 0

XS = [F(1, 100), F(1, 7), F(1, 2), F(1), F(3, 2), F(5), F(40), F(271828, 100000)]

# ---- (1) four evaluations of Psi ---------------------------------------------------------------
n1 = 0
for x in XS:
    for a in range(0, 8):
        for r in range(0, 5):
            for N in range(-2, 10):
                v0 = psi_def(x, a, r, N)
                v1 = psi_text(x, a, r, N)
                v2 = psi_fast_fraction(x, a, r, N)
                if N >= 0:
                    cs = list(rho_pow_coeffs_scaled(x.numerator, x.denominator, a, N))
                    v3 = sum(F(cs[n], x.denominator ** n) * comb(N - n + 2 * r, 2 * r)
                             for n in range(N + 1))
                else:
                    v3 = F(0)
                n1 += 1
                if not (v0 == v1 == v2 == v3):
                    fails += 1
                    print("MISMATCH Psi", x, a, r, N, v0, v1, v2, v3)
checks += n1
print(f"(1) Psi_x(a,r;N): definition == text formula == closed form == recurrence : {n1} cases, "
      f"x in {[str(x) for x in XS]}, a<=7, r<=4, -2<=N<=9")

# a few larger cases, closed form vs text formula vs recurrence
n1b = 0
for x in [F(1, 3), F(1), F(7, 2)]:
    for (a, r, N) in [(30, 3, 30), (25, 6, 40), (40, 2, 17), (0, 5, 33), (33, 0, 33), (60, 3, 0)]:
        v1 = psi_text(x, a, r, N)
        v2 = psi_fast_fraction(x, a, r, N)
        cs = list(rho_pow_coeffs_scaled(x.numerator, x.denominator, a, N))
        v3 = sum(F(cs[n], x.denominator ** n) * comb(N - n + 2 * r, 2 * r) for n in range(N + 1))
        n1b += 1
        if not (v1 == v2 == v3):
            fails += 1
            print("MISMATCH Psi (larger)", x, a, r, N)
checks += n1b
print(f"    larger cases (a up to 60, N up to 40): {n1b} cases")


# ---- (2) identity (5.1) with the law of S_a from convolution -----------------------------------
def law_of_xi(x, z, N):
    """exact P_z(xi = l), l = 0..N (the tail beyond N is irrelevant for the event S_a <= N)."""
    rho = 1 + x * z / (1 - z)
    return [1 / rho] + [x * z ** l / rho for l in range(1, N + 1)], rho


n2 = 0
n2_edge = {"a=0": 0, "N=0": 0, "r=0": 0}
ZS = [F(1, 5), F(1, 3), F(1, 2), F(2, 3), F(9, 10)]
for x in [F(1, 7), F(1, 2), F(1), F(3, 2), F(5), F(40)]:
    for z in ZS:
        for N in range(0, 9):
            pmf, rho = law_of_xi(x, z, N)
            # sanity: total mass of xi is 1 (geometric tail added in closed form)
            tail = x * z ** (N + 1) / (1 - z) / rho
            assert sum(pmf) + tail == 1
            law = [F(1)] + [F(0)] * N            # law of S_0
            for a in range(0, 8):
                if a > 0:
                    law = series_mul(law, pmf, N)  # law of S_a restricted to {0..N}
                for r in range(0, 4):
                    rhs = rho ** a * z ** (-N) * sum(
                        law[n] * z ** (N - n) * comb(N - n + 2 * r, 2 * r) for n in range(N + 1))
                    lhs = psi_def(x, a, r, N)
                    n2 += 1
                    if a == 0: n2_edge["a=0"] += 1
                    if N == 0: n2_edge["N=0"] += 1
                    if r == 0: n2_edge["r=0"] += 1
                    if lhs != rhs:
                        fails += 1
                        print("MISMATCH (5.1)", x, z, a, r, N, lhs, rhs)
checks += n2
print(f"(2) identity (5.1), law of S_a by exact convolution: {n2} cases "
      f"(z in {[str(z) for z in ZS]}); edge cases covered: {n2_edge}")

# also the intermediate identity  [z^n] rho^a = rho(z)^a z^{-n} P_z(S_a = n)
n2b = 0
for x in [F(1, 3), F(2)]:
    for z in [F(1, 4), F(3, 5)]:
        N = 10
        pmf, rho = law_of_xi(x, z, N)
        law = [F(1)] + [F(0)] * N
        for a in range(0, 7):
            if a > 0:
                law = series_mul(law, pmf, N)
            for n in range(0, N + 1):
                n2b += 1
                if rho_pow_coeff_text(x, a, n) != rho ** a * z ** (-n) * law[n]:
                    fails += 1
                    print("MISMATCH coefficient identity", x, z, a, n)
checks += n2b
print(f"    [z^n]rho^a = rho(z)^a z^-n P_z(S_a = n): {n2b} cases")

# ---- (3) coefficients of (1-z)^{-(2r+1)} -------------------------------------------------------
n3 = 0
for r in range(0, 7):
    N = 25
    f = [F(1)] + [F(0)] * N
    for _ in range(2 * r + 1):
        acc = F(0); g = []
        for c in f:
            acc += c; g.append(acc)
        f = g
    for l in range(N + 1):
        n3 += 1
        if f[l] != comb(l + 2 * r, 2 * r):
            fails += 1
            print("MISMATCH (1-z)^-(2r+1)", r, l)
checks += n3
print(f"(3) [z^l](1-z)^-(2r+1) = C(l+2r,2r): {n3} cases")

# ---- (4) Lemma 4.1 ----------------------------------------------------------------------------
n4 = 0
for x in [F(1, 3), F(1), F(5, 2)]:
    for a in range(0, 8):
        N = 12
        rho = [F(1)] + [x] * N
        f = [F(1)] + [F(0)] * N
        for _ in range(a):
            f = series_mul(f, rho, N)
        acc = F(0); g = []
        for c in f:
            acc += c; g.append(acc)
        for b in range(N + 1):
            omega = sum(comb(a, j) * comb(b, j) * x ** j for j in range(0, min(a, b) + 1))
            n4 += 1
            if omega != g[b]:
                fails += 1
                print("MISMATCH Lemma 4.1", x, a, b)
checks += n4
print(f"(4) Lemma 4.1 (Omega_x generating function): {n4} cases")

# ---- (5) Lemma 4.1' ---------------------------------------------------------------------------
n5 = 0
for x in XS:
    for a in range(0, 8):
        for r in range(0, 5):
            for N in range(0, 10):
                closed = sum(comb(a, i) * comb(N + 2 * r, 2 * r + i) * x ** i for i in range(0, a + 1))
                n5 += 1
                if closed != psi_def(x, a, r, N):
                    fails += 1
                    print("MISMATCH Lemma 4.1'", x, a, r, N)
    for B in (6, 7, 8, 13, 30, 61):
        phi_psi = sum(comb(B - 6, i) * comb(B, 6 + i) * x ** i for i in range(0, B - 5))
        n5 += 1
        if phi_psi != psi_fast_fraction(x, B - 6, 3, B - 6) or phi_psi < comb(B, 6):
            fails += 1
            print("MISMATCH Psi_x(B-6,3;B-6) formula of §8", x, B)
checks += n5
print(f"(5) Lemma 4.1' (closed form) and the formula for Psi_x(B-6,3;B-6) in §8: {n5} cases")

print(f"\nTOTAL {checks} exact checks, {fails} failures, {time.time()-t0:.1f}s")
sys.exit(1 if fails else 0)
