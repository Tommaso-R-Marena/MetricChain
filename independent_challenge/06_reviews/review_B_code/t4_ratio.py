#!/usr/bin/env python3
"""
t4_ratio.py -- REVIEW_B test (c): the true ratio  R(j) = ( sum_{beta not exact} omega(beta) ) / omega*
for small instances of the setting 5.4, as a function of the scaling factor j.

Instances are multisets of sizes sigma (k = 3m items, sum = m B_0, B_0/4 < sigma_i < B_0/2).
omega(beta) = prod_b r_b! x^{2 r_b} Psi_x(W_b - 2 r_b, r_b; B - 2 r_b)   (Proposition 4.2 / 5.4),
Psi computed exactly (big integers), then logs.  The sum over ALL maps beta: [k] -> [m] is done by a
dynamic programme over the bins on "type count" vectors (items of equal size are interchangeable for
the weight; the multinomial multiplicities are included), with a flag "all bins so far exact"; all
terms are positive, so there is no cancellation.  For m = 2, 3 the DP is cross-checked against the
naive enumeration of all m^k maps.

Reported per instance and x:
  * R(j) on a grid of j; the smallest grid j after which R < 1/2 on the rest of the grid (j_emp);
  * the fitted decay rate of ln R, next to the proof's rate 1/Lambda and the heuristic Gaussian rate;
  * J of Lemma 5.5 (with V' = V, L' = ln(1/zeta), c_0 = 12 + 4 L' sqrt V'), for comparison;
  * at j_0 = the smallest j with N >= 16 V (B_0+1)^2 (where the proof's per-beta bound is claimed):
      max over non-exact beta of  ln prod_b E_b  vs  2k ln B - j/Lambda            (5.5)
      ln E_b(exact bin)  vs  ln(3/4) - 4 sqrt(VN) ln(1/zeta)                        (5.4)
      max over non-exact beta of ln(omega(beta)/omega*) vs the bound of the "Comparison" display.

usage: python3 t4_ratio.py [quick | part1 | part2 | part3 | part4 | bounds]
   part1..part4: R(j) tables (split so that each run stays below ten minutes; part4 = x = 10^4 and
   x = 10^-4 on the smallest instance); bounds: section 2 only;
   quick: a small subset of everything.
"""
from math import sqrt, log, exp, inf, comb, factorial, lgamma
from itertools import product
import sys, time
from psi_lib import (log_psi, V_of, zeta_of, z1_of, solve_mu, rho, mu, logsumexp)

GROUP = sys.argv[1] if len(sys.argv) > 1 else "quick"
QUICK = GROUP == "quick"
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


class Instance:
    def __init__(self, name, m, B0, sizes):
        self.name, self.m, self.B0 = name, m, B0
        self.sizes = sorted(sizes)
        assert len(sizes) == 3 * m and sum(sizes) == m * B0, name
        assert all(B0 / 4 < s < B0 / 2 for s in sizes), name
        self.types = sorted(set(sizes))
        self.counts = tuple(self.sizes.count(t) for t in self.types)
        self.k = 3 * m

    def fillings(self, rem):
        return product(*[range(c + 1) for c in rem])


def make_logf(inst, p, q, j):
    """ln of the bin weight r! x^{2r} Psi_x(W-2r, r; B-2r) as a function of (r, W/j), memoised."""
    B = j * inst.B0
    lx = log(p / q)
    cache = {}

    def lf(r, w):          # w = W/j  (in units of sigma)
        key = (r, w)
        if key not in cache:
            W = j * w
            cache[key] = lgamma(r + 1) + 2 * r * lx + log_psi(p, q, W - 2 * r, r, B - 2 * r)
        return cache[key]
    return lf


def dp_sum(inst, lf, mode="sum", extra=None):
    """Sum (or max) over all maps beta of prod_b g(r_b, w_b), split by exactness.
       Returns (ln value over exact maps, ln value over non-exact maps).
       g = exp(lf) by default; `extra(r, w)` is added to lf per bin if given.
       mode 'max' ignores multiplicities (max over single maps)."""
    m, B0, types = inst.m, inst.B0, inst.types
    states = {(inst.counts, True): 0.0}
    for b in range(m):
        new = {}
        for (rem, flag), val in states.items():
            fills = [rem] if b == m - 1 else inst.fillings(rem)
            for u in fills:
                r = sum(u)
                w = sum(ui * ti for ui, ti in zip(u, types))
                v = lf(r, w)
                if extra is not None:
                    v += extra(r, w)
                if v == -inf:
                    continue
                if mode == "sum":
                    mult = 0.0
                    for ri, ui in zip(rem, u):
                        mult += log(comb(ri, ui))
                    v += mult
                key = (tuple(ri - ui for ri, ui in zip(rem, u)), flag and (w == B0))
                tot = val + v
                if key in new:
                    new[key] = logsumexp([new[key], tot]) if mode == "sum" else max(new[key], tot)
                else:
                    new[key] = tot
        states = new
    zero = tuple(0 for _ in types)
    return states.get((zero, True), -inf), states.get((zero, False), -inf)


def count_exact(inst):
    m, B0, types = inst.m, inst.B0, inst.types
    states = {inst.counts: 1}
    for b in range(m):
        new = {}
        for rem, val in states.items():
            fills = [rem] if b == m - 1 else inst.fillings(rem)
            for u in fills:
                if sum(ui * ti for ui, ti in zip(u, types)) != B0:
                    continue
                mult = 1
                for ri, ui in zip(rem, u):
                    mult *= comb(ri, ui)
                key = tuple(ri - ui for ri, ui in zip(rem, u))
                new[key] = new.get(key, 0) + val * mult
        states = new
    return states.get(tuple(0 for _ in types), 0)


def naive(inst, lf):
    """enumerate all m^k maps explicitly (cross-check of the DP)."""
    m, k, B0 = inst.m, inst.k, inst.B0
    ex, non = [], []
    nstar = 0
    for beta in product(range(m), repeat=k):
        r = [0] * m; w = [0] * m
        for i, b in enumerate(beta):
            r[b] += 1; w[b] += inst.sizes[i]
        val = sum(lf(r[b], w[b]) for b in range(m))
        if all(wb == B0 for wb in w):
            ex.append(val); nstar += 1
        else:
            non.append(val)
    return logsumexp(ex), logsumexp(non), nstar


def ratio(inst, p, q, j):
    lf = make_logf(inst, p, q, j)
    lex, lnon = dp_sum(inst, lf)
    lstar = inst.m * lf(3, inst.B0)
    return lnon - lstar, lex - lstar, lf


def J_formula(m, B0, x):
    V = V_of(x); L = log(1 / zeta_of(x))
    Lam = 8 * (B0 + 1) * V
    c0 = 12 + 4 * L * sqrt(V)
    return 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2


INSTANCES = [
    Instance("A  m=2 B0=7  {2^4,3^2}", 2, 7, [2, 2, 3, 2, 2, 3]),
    Instance("A' m=2 B0=9  {3^6} (all equal)", 2, 9, [3] * 6),
    Instance("B  m=3 B0=7  {2^6,3^3}", 3, 7, [2, 2, 3] * 3),
    Instance("C  m=4 B0=7  {2^8,3^4}", 4, 7, [2, 2, 3] * 4),
    Instance("D  m=2 B0=16 {5^4,6^2}", 2, 16, [5, 5, 6] * 2),
    Instance("E  m=3 B0=16 {5^7,6,7} (no exact map)", 3, 16, [5] * 7 + [6, 7]),
    Instance("F  m=3 B0=20 {6^3,7^6}", 3, 20, [6, 7, 7] * 3),
    Instance("G  m=5 B0=7  {2^10,3^5}", 5, 7, [2, 2, 3] * 5),
    Instance("H  m=3 B0=13 {4^5,5^3,4? ...}", 3, 13, [4, 4, 5, 4, 4, 5, 4, 4, 5]),
]

def main():
    # ------------------------------------------------------------------------------------------------
    # 0. cross-check DP against naive enumeration
    # ------------------------------------------------------------------------------------------------
    print("cross-check of the DP against explicit enumeration of all m^k maps:")
    for inst in INSTANCES[:3] + INSTANCES[4:6]:
        for (p, q) in [(1, 1), (1, 3), (5, 1)]:
            for j in [1, 2, 5]:
                lf = make_logf(inst, p, q, j)
                a = dp_sum(inst, lf)
                b = naive(inst, lf)
                ns = count_exact(inst)
                ok = (ns == b[2]) and all(
                    (u == v == -inf) or abs(u - v) < 1e-9 * max(1, abs(u)) for u, v in zip(a, b[:2]))
                # exact part must equal n* omega*
                lstar = inst.m * lf(3, inst.B0)
                if ns > 0 and lstar > -inf and abs(a[0] - (log(ns) + lstar)) > 1e-9 * max(1, abs(a[0])):
                    ok = False
                if not ok:
                    bad(f"DP != naive for {inst.name} x={p}/{q} j={j}: {a} {b}")
        print(f"   {inst.name}: n* = {count_exact(inst)}  (m^k = {inst.m**inst.k})  ok")

    # ------------------------------------------------------------------------------------------------
    # 1. R(j) tables
    # ------------------------------------------------------------------------------------------------
    if GROUP == "quick":
        PLAN = [(INSTANCES[0], [(1, 1)]), (INSTANCES[2], [(1, 1)])]
    elif GROUP == "part1":
        PLAN = [
            (INSTANCES[0], [(1, 100), (1, 10), (1, 1), (271828, 100000), (10, 1), (100, 1)]),
            (INSTANCES[1], [(1, 100), (1, 1), (100, 1)]),
        ]
    elif GROUP == "part2":
        PLAN = [
            (INSTANCES[2], [(1, 10), (1, 1), (10, 1)]),
            (INSTANCES[3], [(1, 1), (5, 1)]),
            (INSTANCES[4], [(1, 10), (1, 1), (10, 1)]),
        ]
    elif GROUP == "part3":
        PLAN = [
            (INSTANCES[5], [(1, 1), (5, 1)]),
            (INSTANCES[6], [(1, 1), (4, 1)]),
            (INSTANCES[7], [(1, 1)]),
            (INSTANCES[8], [(1, 1), (1, 4)]),
        ]
    elif GROUP == "part4":
        # extreme x on the smallest instance; x = 10^-4 on a sparse grid (integers of ~10^6 bits)
        PLAN = [(INSTANCES[0], [(10000, 1), (1, 10000)])]
    else:
        PLAN = []
    SPARSE = {(1, 10000): [1, 2, 5, 20, 100, 500, 1500, 3000, 4500, 5000, 5500, 6000, 7000]}


    def grid(jmax):
        g = list(range(1, 41)) + list(range(45, 201, 5))
        j = 220
        while j <= jmax:
            g.append(j); j = int(j * 1.12) + 1
        return [j for j in g if j <= jmax]


    summary = []
    for inst, xs in PLAN:
        ns = count_exact(inst)
        for (p, q) in xs:
            x = p / q
            t0 = time.time()
            V = V_of(x); Lam = 8 * (inst.B0 + 1) * V
            gauss_rate = sqrt(x) / (2 * inst.B0)       # heuristic for a +-j transfer between two 3-item bins
            print(f"\n=== {inst.name}, x = {p}/{q}  (n* = {ns}, m^k = {inst.m**inst.k}); "
                  f"proof rate 1/Lambda = {1/Lam:.3e}, heuristic Gaussian rate sqrt(x)/(2 B_0) = {gauss_rate:.3e}")
            rows = []
            jmax = (8000 if GROUP == "part4" else 4000) if not QUICK else 400
            budget = (500 if GROUP == "part4" else 55) if not QUICK else 20
            for j in SPARSE.get((p, q), grid(jmax)) if GROUP == "part4" else grid(jmax):
                lR, lexr, lf = ratio(inst, p, q, j)
                # exact part must be n* omega*
                if ns > 0 and abs(lexr - log(ns)) > 1e-8: bad("exact part != n* omega*")
                if ns == 0 and lexr != -inf: bad("exact part should vanish")
                rows.append((j, lR))
                if lR < -60 or time.time() - t0 > budget:
                    break
            # threshold: smallest grid j such that R < 1/2 for all later grid points
            jemp = None
            for idx in range(len(rows) - 1, -1, -1):
                if rows[idx][1] < log(0.5):
                    jemp = rows[idx][0]
                else:
                    break
            # is R decreasing along the grid after its maximum?
            imax = max(range(len(rows)), key=lambda i: rows[i][1])
            mono = all(rows[i + 1][1] < rows[i][1] for i in range(imax, len(rows) - 1))
            # fitted rate from the last third of the rows
            i0 = max(imax, (2 * len(rows)) // 3)
            if i0 < len(rows) - 1:
                rate = -(rows[-1][1] - rows[i0][1]) / (rows[-1][0] - rows[i0][0])
            else:
                rate = float("nan")
            sel = rows[:: max(1, len(rows) // 14)] + [rows[-1]]
            print("   j: ln R(j)   " + "  ".join(f"{j}: {lR:.2f}" for j, lR in sel))
            Jf = J_formula(inst.m, inst.B0, x)
            print(f"   max of R on grid at j = {rows[imax][0]} (ln R = {rows[imax][1]:.2f}); decreasing after the max: {mono}; "
                  f"j_emp (R < 1/2 from here on) = {jemp}; fitted rate -dlnR/dj = {rate:.3e}; "
                  f"J(Lemma 5.5) = {Jf:.3e}   [{time.time()-t0:.1f}s, reached j = {rows[-1][0]}, B = {rows[-1][0]*inst.B0}]")
            if not mono: print("   (note: non-monotone on the grid after the maximum)")
            if jemp is None:
                print("   WARNING: R < 1/2 not reached within the budget")
            elif rate == rate and rate < 1 / Lam:
                bad("fitted decay rate is SLOWER than the proof's rate 1/Lambda")
            summary.append((inst.name, f"{p}/{q}", jemp, rate, 1 / Lam, gauss_rate, Jf))

    print("\nsummary: instance | x | j_emp | fitted rate | proof rate 1/Lambda | sqrt(x)/(2B_0) | J")
    for s in summary:
        print(f"   {s[0]:40s} | {s[1]:14s} | {str(s[2]):6s} | {s[3]:.3e} | {s[4]:.3e} | {s[5]:.3e} | {s[6]:.3e}")

    # ------------------------------------------------------------------------------------------------
    # 2. the proof's bounds at j_0 (smallest j with N >= 16 V (B_0+1)^2)
    # ------------------------------------------------------------------------------------------------
    print("\nproof's bounds at j_0 := min{ j : j B_0 - 6 >= 16 V (B_0+1)^2 }:")
    PLAN2 = [(INSTANCES[0], (1, 1)), (INSTANCES[2], (1, 1))] if QUICK else [] if GROUP != "bounds" else [
        (INSTANCES[0], (1, 1)), (INSTANCES[0], (1, 10)), (INSTANCES[0], (10, 1)),
        (INSTANCES[2], (1, 1)), (INSTANCES[2], (3, 1)), (INSTANCES[3], (1, 1)),
        (INSTANCES[4], (1, 1)), (INSTANCES[5], (2, 1))]
    for inst, (p, q) in PLAN2:
        t0 = time.time()
        x = p / q
        V = V_of(x); zeta = zeta_of(x)
        B0, m, k = inst.B0, inst.m, inst.k
        Nmin = 16 * V * (B0 + 1) ** 2
        j = int(-(-(Nmin + 6) // B0))
        B = j * B0; N = B - 6
        eta = 2 * sqrt(V / N); z = solve_mu(x, 1 - eta)
        Lam = 8 * (B0 + 1) * V
        lz = log(z); lr = log(rho(x, z)); lx = log(x)
        lf = make_logf(inst, p, q, j)
        # ln E_b = ln Psi + N_b ln z - a_b ln rho  = lf - ln r! - 2r ln x + (B-2r) ln z - (W-2r) ln rho

        def lnE_minus_lf(r, w):
            return -lgamma(r + 1) - 2 * r * lx + (B - 2 * r) * lz - (j * w - 2 * r) * lr
        lE_ex, lE_non = dp_sum(inst, lf, mode="max", extra=lnE_minus_lf)      # max over maps of sum_b ln E_b
        lE_exact_bin = lf(3, B0) + lnE_minus_lf(3, B0)
        b55 = 2 * k * log(B) - j / Lam
        b54 = log(0.75) - 4 * sqrt(V * N) * log(1 / zeta)
        # per-beta comparison bound: omega(beta)/omega* <= (prod r_b!/6^m) B^{2k} e^{-j/Lam} (4/3)^m zeta^{-4m sqrt(VN)}

        def minus_fact(r, w):
            return -lgamma(r + 1)
        _, lmax_non = dp_sum(inst, lf, mode="max", extra=minus_fact)          # max over non-exact of ln(omega/prod r_b!)
        lstar = m * lf(3, B0)
        lhs = lmax_non - (lstar - m * log(6))
        rhs = 2 * k * log(B) - j / Lam + m * log(4 / 3) + 4 * m * sqrt(V * N) * log(1 / zeta)
        lR = dp_sum(inst, lf)[1] - lstar
        # the bound on the sum, first line of the last display (with the actual number of maps and k!)
        rhs_sum = k * log(m) + lgamma(k + 1) - m * log(6) + rhs
        print(f"   {inst.name}, x={p}/{q}: j_0 = {j}, B = {B}, eta = {eta:.4f}")
        print(f"      (5.5)  max_nonexact ln prod_b E_b = {lE_non:.2f}  <=  2k ln B - j/Lam = {b55:.2f} : {lE_non <= b55}")
        print(f"      (5.4)  ln E_b(exact bin) = {lE_exact_bin:.3f}  >=  {b54:.1f} : {lE_exact_bin >= b54}")
        print(f"      per-beta: max_nonexact ln[(omega/prod r!)/(omega*/6^m)] = {lhs:.2f}  <=  {rhs:.1f} : {lhs <= rhs}")
        print(f"      sum: ln R(j_0) = {lR:.2f}  <=  {rhs_sum:.1f} : {lR <= rhs_sum}    [{time.time()-t0:.1f}s]")
        if not (lE_non <= b55 and lE_exact_bin >= b54 and lhs <= rhs and lR <= rhs_sum):
            bad("a bound of the proof is violated")

    print(f"\n{fails} failures, {time.time()-t00:.1f}s")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
