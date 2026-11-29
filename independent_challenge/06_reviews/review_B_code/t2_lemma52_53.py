#!/usr/bin/env python3
"""
t2_lemma52_53.py -- REVIEW_B: Lemma 5.2 (moments) and Lemma 5.3 (lower tail).

Lemma 5.2
  (a) E_z xi = mu(z) = x z/((1-z)(1-z+xz));  mu(z_1) = 1 at z_1 = 1/(1+sqrt x)
  (b) E_z xi^2 <= V = (1+sqrt x)(2+sqrt x)/sqrt x  for 0 < z <= z_1
  (c) 0 < z <= z_1 and mu(z) >= 1/2  ==>  z >= zeta = 1/(2(1+sqrt x)^2)
  plus the remark in the proof of Lemma 5.5:  V >= 3 + 2 sqrt 2 > 5 for every x > 0.
Lemma 5.3
  xi_i >= 0 iid, E xi^2 <= V  ==>  P(S <= ES - t) <= exp(-t^2/(2 a V)).
  Tested with the *tightest* admissible V (= E_z xi^2), which is the strongest form, on exact
  distributions of S_a (coefficients of rho^a in exact integers, then floats).

Checked for x from 1e-6 to 1e6, i.e. on both sides of x = 1.
"""
from fractions import Fraction as F
from math import sqrt, exp, log, inf, isclose
import sys, time
from psi_lib import (mu, rho, second_moment, V_of, zeta_of, z1_of, solve_mu,
                     log_rho_pow_coeffs, logsumexp)

t0 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("FAIL:", msg)


# ---------------- exact part: x = t^2 with rational t --------------------------------------------
n = 0
for t in [F(1, 1000), F(1, 10), F(1, 3), F(1, 2), F(1), F(4, 3), F(2), F(3), F(10), F(1000)]:
    x = t * t
    z1 = 1 / (1 + t)
    V = (1 + t) * (2 + t) / t
    zeta = 1 / (2 * (1 + t) ** 2)
    m1 = x * z1 / ((1 - z1) * (1 - z1 + x * z1))
    if m1 != 1: bad(f"mu(z_1) != 1 for x={x}")
    rho1 = 1 + x * z1 / (1 - z1)
    if rho1 != 1 + t: bad("rho(z_1) != 1+sqrt x")
    bound_at_z1 = x * z1 * (1 + z1) / (1 - z1) ** 3
    if bound_at_z1 != V: bad(f"x z(1+z)/(1-z)^3 at z_1 != V for x={x}")
    if V != 2 / t + 3 + t: bad("V != 2/sqrt x + 3 + sqrt x")
    if not V * V > 25: bad("V <= 5")
    # (c): the last step of the proof, (1-z_1)^2/(2x) = zeta
    if (1 - z1) ** 2 / (2 * x) != zeta: bad("(1-z_1)^2/(2x) != zeta")
    n += 6
print(f"exact (rational sqrt x): mu(z_1)=1, rho(z_1)=1+sqrt x, bound(z_1)=V, V=2/sqrt x+3+sqrt x, "
      f"V>5, (1-z_1)^2/(2x)=zeta : {n} checks")

# ---------------- numerical part ----------------------------------------------------------------
XS = [1e-6, 1e-4, 1e-2, 0.1, 0.25, 0.5, 0.9, 1.0, 1.1, 2.0, 2.718281828459045, 4.0, 10.0,
      1e2, 1e4, 1e6]
nb = 0
worst_b = 0.0
worst_c = inf
min_V = inf
for x in XS:
    z1 = z1_of(x); V = V_of(x); zeta = zeta_of(x)
    min_V = min(min_V, V)
    if not isclose(mu(x, z1), 1.0, rel_tol=1e-9): bad(f"mu(z1) x={x}")
    # (a),(b): moments by brute-force summation of the law of xi, vs closed forms; bound <= V
    prev = 0.0
    for i in range(1, 401):
        z = z1 * i / 400
        r_ = rho(x, z)
        # direct summation (geometric decay; sum until negligible)
        m_dir = 0.0; s_dir = 0.0; mass = 1 / r_
        l = 1; term = x * z / r_
        while term > 1e-300 and l < 10 ** 6:
            mass += term; m_dir += l * term; s_dir += l * l * term
            term *= z; l += 1
        if not isclose(mass, 1.0, rel_tol=1e-9): bad(f"mass x={x} z={z}")
        if not isclose(m_dir, mu(x, z), rel_tol=1e-8, abs_tol=1e-300): bad(f"mean x={x} z={z} {m_dir} {mu(x,z)}")
        if not isclose(s_dir, second_moment(x, z), rel_tol=1e-8, abs_tol=1e-300): bad(f"2nd moment x={x} z={z}")
        ratio = second_moment(x, z) / V
        worst_b = max(worst_b, ratio)
        if ratio > 1 + 1e-12: bad(f"E xi^2 > V at x={x}, z={z}")
        if mu(x, z) < prev - 1e-15: bad(f"mu not increasing x={x}")
        prev = mu(x, z)
        nb += 1
    # (c): z_half := mu^{-1}(1/2);  need z_half >= zeta  (mu increasing => all z with mu>=1/2 are >= z_half)
    zh = solve_mu(x, 0.5)
    worst_c = min(worst_c, zh / zeta)
    if zh < zeta * (1 - 1e-12): bad(f"(c) fails x={x}: z_half={zh} zeta={zeta}")
print(f"numerical: {len(XS)} values of x in [1e-6, 1e6], {nb} (x,z) grid points: "
      f"moments match closed forms; max E xi^2 / V = {worst_b:.6f} (<= 1 required); "
      f"min z_half/zeta = {worst_c:.4f} (>= 1 required); min V = {min_V:.6f} (3+2sqrt2 = {3+2*sqrt(2):.6f})")

# how lossy is V?  (E xi^2 at z_1 equals V/rho(z_1) = V/(1+sqrt x))
print("  note: E_{z_1} xi^2 = V/(1+sqrt x) exactly; Var_{z_1} xi = 2/sqrt x.  x: V, E xi^2(z_1), Var(z_1)")
for x in [1e-4, 1e-2, 1.0, 1e2, 1e4]:
    z1 = z1_of(x)
    print(f"    x={x:g}: V={V_of(x):.4g}, E xi^2={second_moment(x, z1):.4g}, Var={second_moment(x, z1)-1:.4g}")

# ---------------- Lemma 5.3 on exact laws of S_a -------------------------------------------------
n53 = 0
worst = inf   # min over cases of  ln(bound) - ln(P)   (must be >= 0)
worst_case = None
for (p, q) in [(1, 100), (1, 4), (1, 1), (4, 1), (100, 1)]:
    x = p / q
    z1 = z1_of(x)
    for zname, z in [("z1", z1), ("0.9z1", 0.9 * z1), ("0.5z1", 0.5 * z1),
                     ("mu=1/2", solve_mu(x, 0.5)), ("mu=0.05", solve_mu(x, 0.05))]:
        m = mu(x, z); m2 = second_moment(x, z); lr = log(rho(x, z)); lz = log(z)
        for a in [1, 2, 5, 20, 100, 400]:
            ES = a * m
            nmax = int(ES) + 1
            lc = log_rho_pow_coeffs(p, q, a, nmax)
            # cumulative log-probabilities
            cum = -inf
            for nn in range(0, nmax + 1):
                lp = lc[nn] + nn * lz - a * lr
                cum = logsumexp([cum, lp])
                t = ES - nn
                if t <= 0:
                    break
                lb = -t * t / (2 * a * m2)
                n53 += 1
                if lb - cum < worst:
                    worst = lb - cum; worst_case = (x, zname, a, nn)
                if cum > lb + 1e-9:
                    bad(f"Lemma 5.3 violated x={x} z={zname} a={a} n={nn}: lnP={cum} lnbound={lb}")
print(f"Lemma 5.3 (with V := E xi^2, the tightest admissible value): {n53} tail events, "
      f"min [ln bound - ln P] = {worst:.3e} at {worst_case} (>= 0 required)")

# the inequality used in the proof:  e^{-u} <= 1 - u + u^2/2 for u >= 0
ok = all(exp(-u) <= 1 - u + u * u / 2 + 1e-16 for u in [i / 1000 for i in range(0, 50001)])
if not ok: bad("e^-u <= 1-u+u^2/2")
print("e^{-u} <= 1 - u + u^2/2 on u in [0,50] (grid 0.001):", ok)

print(f"\n{fails} failures, {time.time()-t0:.1f}s")
sys.exit(1 if fails else 0)
