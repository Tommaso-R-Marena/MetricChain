#!/usr/bin/env python3
"""
t3_bins.py -- REVIEW_B test (b): the per-bin inequalities in the proof of Lemma 5.5, on exact values.

For x = p/q and B_0 we take the smallest j with N = j B_0 - 6 >= 16 V (B_0+1)^2  (this is what the proof
of Lemma 5.5 actually needs for (5.2); it is far below J), put B = j B_0, eta = 2 sqrt(V/N), and solve
mu(z) = 1 - eta.  Then, with exact big-integer values of Psi_x and of the coefficients of rho^a:

  (5.2)      eta < 1,  eta <= 1/(2(B_0+1));   zeta <= z <= z_1;   E_z xi^2 <= V
  exact bin  E_b = Psi_x(N,3;N) z^N rho^-N   (two independent evaluations)
             P_z(|S_N - (1-eta)N| <= eta N) >= 3/4            (Chebyshev step)
             E_b >= (3/4) zeta^{4 sqrt(V N)}                     (5.4)
  overfull   for several (r_c, d):  a_c = B + d - 2 r_c,  N_c = B - 2 r_c
             t = d - eta a_c >= d/2
             ln P_z(S_{a_c} <= N_c)  <=  -t^2/(2 a_c V)  <=  -d^2/(8 (B+d) V)  <=  -j/Lambda
             E_c <= C(B, 2 r_c) P_z(S_{a_c} <= N_c) <= B^{2 r_c} P_z(...)
  other bins E_b <= B^{2 r_b}   (r_b >= 1, W_b <= B),   E_b = z^B  (r_b = 0)

Everything is in natural logs.
usage: python3 t3_bins.py [quick | main | extreme_large_x | extreme_small_x | x1e-4]   (default: main)
The "extreme" groups (x = 10^4 and x = 10^-3) handle integers of up to a million bits and are run
separately so that every run stays near ten minutes (extreme_large_x: 10.5 min on the referee's machine).
"""
from math import sqrt, log, ceil, inf, comb, exp
import sys, time
from psi_lib import (mu, rho, second_moment, V_of, zeta_of, z1_of, solve_mu, log_psi,
                     rho_pow_coeffs_scaled, logsumexp)

GROUP = sys.argv[1] if len(sys.argv) > 1 else "main"
QUICK = GROUP == "quick"
t00 = time.time()
fails = 0
TOL = 1e-7


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


def law_logs(p, q, a, nmax, z):
    """ln P_z(S_a = n), n = 0..nmax, from the exact integer recurrence for [z^n] rho^a."""
    x = p / q
    lq = log(q); lz = log(z); lr = log(rho(x, z))
    out = []
    for n, C in enumerate(rho_pow_coeffs_scaled(p, q, a, nmax)):
        out.append((log(C) - n * lq if C > 0 else -inf) + n * lz - a * lr)
    return out


def run(p, q, B0, rd_list):
    x = p / q
    V = V_of(x); zeta = zeta_of(x); z1 = z1_of(x)
    Nmin = ceil(16 * V * (B0 + 1) ** 2)
    j = -(-(Nmin + 6) // B0)
    B = j * B0
    N = B - 6
    eta = 2 * sqrt(V / N)
    z = solve_mu(x, 1 - eta)
    Lam = 8 * (B0 + 1) * V
    print(f"\nx = {p}/{q} = {x:g}, B_0 = {B0}:  V = {V:.4f}, zeta = {zeta:.4g}, z_1 = {z1:.6f}; "
          f"j = {j}, B = {B}, N = {N}, eta = {eta:.5f}, z = {z:.6f}, Lambda = {Lam:.1f}")
    if not (eta < 1 and eta <= 1 / (2 * (B0 + 1)) + 1e-15): bad("(5.2)")
    if not (zeta <= z <= z1): bad("zeta <= z <= z_1")
    if not second_moment(x, z) <= V: bad("E xi^2 <= V")
    if abs(mu(x, z) - (1 - eta)) > 1e-12: bad("mu(z) = 1 - eta")
    lz = log(z); lr = log(rho(x, z))

    # ---- exact bin -----------------------------------------------------------------------------
    t0 = time.time()
    lE1 = log_psi(p, q, N, 3, N) + N * lz - N * lr
    ll = law_logs(p, q, N, N, z)
    lE2 = logsumexp([ll[n] + (N - n) * lz + log(comb(N - n + 6, 6)) for n in range(N + 1)])
    lo = (1 - eta) * N - eta * N; hi = N
    lcheb = logsumexp([ll[n] for n in range(N + 1) if lo <= n <= hi])
    lbound54 = log(0.75) - 4 * sqrt(V * N) * log(1 / zeta)
    print(f"  exact bin: ln E_b = {lE1:.6f} (via Psi) = {lE2:.6f} (via law of S_N);  "
          f"P(|S_N-(1-eta)N| <= eta N) = {exp(lcheb):.6f} (>= 0.75);  "
          f"(5.4) lower bound ln = {lbound54:.1f}   [{time.time()-t0:.1f}s]")
    if abs(lE1 - lE2) > 1e-6 * max(1, abs(lE1)): bad("two evaluations of E_b differ")
    if exp(lcheb) < 0.75: bad("Chebyshev event has probability < 3/4")
    if lE1 < lbound54: bad("(5.4) violated")
    # mean / variance of S_N from the exact law (sanity of the law itself)
    mean = sum(n * exp(ll[n]) for n in range(N + 1))
    # (mass above N is missing; it is tiny only if eta N >> sd -- report it)
    mass = exp(logsumexp(ll))
    print(f"             P(S_N <= N) = {mass:.6f};  E[S_N; S_N<=N] = {mean:.2f} vs (1-eta)N = {(1-eta)*N:.2f}")

    # ---- overfull bins -------------------------------------------------------------------------
    print("  overfull bins:   r_c    d/j   feasible     t/d    ln P(S<=N_c)   -t^2/(2aV)   -d^2/(8(B+d)V)"
          "    -j/Lam    ln E_c     ln[C(B,2r)P]")
    for (rc, dj) in rd_list:
        d = dj * j
        a = B + d - 2 * rc
        Nc = B - 2 * rc
        feasible = (rc * B / 4 < B + d < rc * B / 2)
        t0 = time.time()
        ll = law_logs(p, q, a, Nc, z)
        lP = logsumexp(ll)
        t = d - eta * a
        b1 = -t * t / (2 * a * V)
        b2 = -d * d / (8 * (B + d) * V)
        b3 = -j / Lam
        lEc = log_psi(p, q, a, rc, Nc) + Nc * lz - a * lr
        lEc2 = logsumexp([ll[n] + (Nc - n) * lz + log(comb(Nc - n + 2 * rc, 2 * rc)) for n in range(Nc + 1)])
        lCP = log(comb(B, 2 * rc)) + lP
        print(f"                  {rc:4d} {dj:6d}   {str(feasible):8s} {t/d:7.4f}  {lP:13.3f}  {b1:11.3f}  "
              f"{b2:14.3f}  {b3:9.3f}  {lEc:9.3f}  {lCP:11.3f}   [{time.time()-t0:.1f}s]")
        if t < d / 2 - 1e-9: bad("t >= d/2")
        if lP > b1 + TOL: bad("Lemma 5.3 bound violated")
        if b1 > b2 + TOL: bad("-t^2/(2aV) <= -d^2/(8(B+d)V) violated")
        if b2 > b3 + TOL: bad("-d^2/(8(B+d)V) <= -j/Lambda violated")
        if abs(lEc - lEc2) > 1e-6 * max(1, abs(lEc)): bad("two evaluations of E_c differ")
        if lEc > lCP + TOL: bad("E_c <= C(B,2r) P violated")
        if lCP > 2 * rc * log(B) + lP + TOL: bad("C(B,2r) <= B^{2r}")

    # ---- other bins (not overfull): E_b <= B^{2 r_b} -----------------------------------------------
    worst = -inf
    for rb in [1, 2, 3, 5]:
        for frac in [0.25, 0.5, 0.9, 1.0]:
            Wb = max(2 * rb, int(frac * B))
            a = Wb - 2 * rb; Nb = B - 2 * rb
            lEb = log_psi(p, q, a, rb, Nb) + Nb * lz - a * lr
            worst = max(worst, lEb - 2 * rb * log(B))
            if lEb > 2 * rb * log(B) + TOL: bad(f"E_b <= B^(2r) violated r={rb} W={Wb}")
    lE0 = log_psi(p, q, 0, 0, B) + B * lz
    if abs(lE0 - B * lz) > 1e-9 or lE0 > 0: bad("empty bin: E_b = z^B <= 1")
    print(f"  non-overfull bins (r_b in 1,2,3,5; W_b = B/4, B/2, 0.9B, B): max ln(E_b / B^(2 r_b)) = {worst:.2f} (<= 0);"
          f"  empty bin: ln E_b = B ln z = {B*lz:.1f}")


if GROUP == "quick":
    CONFIGS = [(1, 1, 7), (1, 4, 7), (9, 1, 7)]
    RD = [(3, 1), (4, 2), (6, 7)]
elif GROUP == "main":
    CONFIGS = [(1, 1, 3), (1, 1, 7), (1, 1, 16), (1, 1, 20), (1, 1, 30), (2, 1, 7), (100, 1, 7),
               (1, 100, 7), (1, 4, 10), (10, 1, 13), (271828, 100000, 9)]
    RD = [(3, 1), (3, 2), (4, 1), (4, 3), (5, 2), (6, 7), (8, 14)]
elif GROUP == "extreme_large_x":
    CONFIGS = [(10000, 1, 6)]
    RD = [(3, 1), (4, 2), (6, 7)]
elif GROUP == "extreme_small_x":
    # x = 10^-3.  (x = 10^-4, B_0 = 6 needs N = 159162 and integers of ~2 million bits: one bin takes
    # ~6 minutes; that run was stopped by the 15-minute limit after the exact bin and one overfull bin,
    # both of which passed -- see t3_bins_x1e-4_PARTIAL_killed_at_15min.out.  Use "x1e-4" to repeat it.)
    CONFIGS = [(1, 1000, 6)]
    RD = [(3, 1), (4, 2), (6, 7)]
elif GROUP == "x1e-4":
    CONFIGS = [(1, 10000, 6)]
    RD = [(3, 1)]
else:
    raise SystemExit("unknown group")
for (p, q, B0) in CONFIGS:
    rd = [(rc, dj) for (rc, dj) in RD]
    run(p, q, B0, rd)

print(f"\n{fails} failures, {time.time()-t00:.1f}s")
sys.exit(1 if fails else 0)
