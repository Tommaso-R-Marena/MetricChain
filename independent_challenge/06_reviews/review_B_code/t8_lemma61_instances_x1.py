#!/usr/bin/env python3
"""
t8_lemma61_instances_x1.py -- REVIEW_B: Lemma 5.5 on GENUINE instances of Lemma 6.1, at x = 1, including
the range j >= J in which the lemma is stated.

At x = 1 the weights are binomial coefficients (rho = 1/(1-z)):
        Psi_1(a, r; N) = C(N + a + 2r, a + 2r),
        omega(beta)    = prod_b r_b! * C(B + W_b - 2 r_b, W_b),      omega* = (6 * C(2B - 6, B))^m ,
so ln(omega(beta)/omega*) can be evaluated for astronomically large B with a high-precision Stirling
series (90-digit decimals).  This is the only x for which I can reach j >= J.

For each instance: the sizes of Lemma 6.1 are built from the graph (formulas of the statement); the
number n* of exact maps is compared with pm(G) * m! * prod (deg v - 1)!  (Lemma 6.1(b));  then
        R(j) = sum_{beta not exact} omega(beta)/omega*
is computed over ALL maps beta: [3m] -> [m] (dynamic programme over subsets, labelled items and bins) for
j on a logarithmic grid from 1 to 10^24, and at j = J for both choices of constants:
        J_tight : V' = V = 6, L' = ln(1/zeta) = ln 8, c_0 = 12 + 4 L' sqrt V'      (Lemma 5.5)
        J_sec8  : V^ = 6, L^ = 8, c_0 = 12 + 4 L^ V^ = 204                        (step 2 of §8, x = 1)
Checks: R decreases strictly on the grid after its maximum; R(j) < 1/2 for every grid j >= J_tight;
floor(Y/Phi^m) = n* there.  The high-precision evaluation is validated against exact integer arithmetic
(every bin weight at j = 1, 2, 3 against exact big-integer binomials; for the two toy instances also the
whole sum R(j) against exact rationals) and the Stirling series against exact factorials.
"""
from decimal import Decimal as D, getcontext
from collections import defaultdict
from fractions import Fraction as F
from itertools import permutations
from math import comb, factorial, exp, log, inf, sqrt
import sys, time

getcontext().prec = 90
PI = D("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899862803482534211706798")
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


LN2PI = (2 * PI).ln()
_lfact_cache = {}


def lfact(n):
    """ln n!  (exact for n < 300, Stirling series beyond; truncation error < 1/(1188 n^9))."""
    v = _lfact_cache.get(n)
    if v is not None:
        return v
    if n < 300:
        v = D(factorial(n)).ln()
    else:
        z = D(n)
        lz = z.ln()
        z2 = z * z
        z3 = z2 * z
        v = (z * lz - z + (LN2PI + lz) / 2 + 1 / (12 * z) - 1 / (360 * z3)
             + 1 / (1260 * z3 * z2) - 1 / (1680 * z3 * z2 * z2))
    _lfact_cache[n] = v
    return v


def lbinom(n, k):
    if k < 0 or k > n:
        return None
    if k == 0 or k == n:
        return D(0)
    return lfact(n) - lfact(k) - lfact(n - k)


def validate_stirling():
    worst = D(0)
    for n in [300, 301, 500, 1000, 5000, 20000]:
        worst = max(worst, abs(lfact(n) - D(factorial(n)).ln()))
    print(f"Stirling series vs exact ln n! for n in 300..20000: max abs error = {worst:.2e}")
    if worst > D("1e-18"):
        bad("Stirling series inaccurate")


def ln_ratio_exact(num, den):
    """ln(num/den) for huge positive integers, accurate to ~1e-15 relative (one big division, then log)."""
    k = max(0, den.bit_length() - num.bit_length() + 120)
    return log((num << k) // den) - k * log(2)


def lemma61_items(n, edges):
    R = n + 13
    Dd = 2 * n * R * (R + 1)
    B0 = 30 * Dd + 7
    degx = {i: 0 for i in range(1, n + 1)}
    degy = {j: 0 for j in range(1, n + 1)}
    out = []
    for (i, j) in edges:
        out.append(10 * Dd - i * R - j * R * R + 4)
        degx[i] += 1; degy[j] += 1
    for i in range(1, n + 1):
        out.append(10 * Dd + i * R + 1)
        out += [11 * Dd + i * R + 1] * (degx[i] - 1)
    for j in range(1, n + 1):
        out.append(10 * Dd + j * R * R + 2)
        out += [9 * Dd + j * R * R + 2] * (degy[j] - 1)
    degs = list(degx.values()) + list(degy.values())
    return out, B0, degs


def perfect_matchings(n, edges):
    E = set(edges)
    return sum(all((i + 1, p[i]) in E for i in range(n)) for p in permutations(range(1, n + 1)))


def make_lr(B0, m, j):
    """ln( r! C(B + W - 2r, W) / (6 C(2B - 6, B)) ) for a bin with r items of total size W = j*w."""
    B = j * B0
    lstar = D(6).ln() + lbinom(2 * B - 6, B)
    cache = {}

    def lr(r, w):
        key = (r, w)
        if key not in cache:
            W = j * w
            if B - 2 * r < 0:
                cache[key] = -inf
            else:
                cache[key] = float(D(factorial(r)).ln() + lbinom(B + W - 2 * r, W) - lstar)
        return cache[key]
    return lr


def logsumexp(vals):
    mx = max(vals)
    if mx == -inf:
        return -inf
    return mx + log(sum(exp(v - mx) for v in vals))


def R_of_j(sizes, B0, m, j):
    """(ln R(j), ln of the exact part / omega*)  by a DP over subsets; all maps beta are covered."""
    k = len(sizes)
    full = (1 << k) - 1
    _lfact_cache.clear()
    lr = make_lr(B0, m, j)
    cnt = [0] * (full + 1)
    wsum = [0] * (full + 1)
    for S in range(1, full + 1):
        low = S & (-S)
        i = low.bit_length() - 1
        cnt[S] = cnt[S ^ low] + 1
        wsum[S] = wsum[S ^ low] + sizes[i]
    lrs = [lr(cnt[S], wsum[S]) for S in range(full + 1)]
    states = {(full, True): 0.0}
    for b in range(m):
        new = defaultdict(list)
        for (mask, flag), val in states.items():
            if b == m - 1:
                subs = [mask]
            else:
                subs = []
                S = mask
                while True:
                    subs.append(S)
                    if S == 0:
                        break
                    S = (S - 1) & mask
            for S in subs:
                v = lrs[S]
                if v == -inf:
                    continue
                new[(mask ^ S, flag and wsum[S] == B0)].append(val + v)
        states = {key: logsumexp(vals) for key, vals in new.items()}
    return states.get((0, False), -inf), states.get((0, True), -inf)


def exact_R(sizes, B0, m, j):
    """exact rational R(j) at x = 1 by explicit enumeration (small instances / small j only)."""
    from itertools import product
    B = j * B0
    star = F(6 * comb(2 * B - 6, B)) ** m
    tot = F(0)
    nstar = 0
    for beta in product(range(m), repeat=len(sizes)):
        r = [0] * m; w = [0] * m
        for i, b in enumerate(beta):
            r[b] += 1; w[b] += sizes[i]
        if all(x == B0 for x in w):
            nstar += 1
            continue
        term = 1
        for b in range(m):
            if B - 2 * r[b] < 0:
                term = 0; break
            term *= factorial(r[b]) * comb(B + j * w[b] - 2 * r[b], j * w[b])
        tot += term
    return tot / star, nstar


def J_values(m, B0):
    V = 6.0; L = log(8.0)
    Lam = 8 * (B0 + 1) * V
    c0 = 12 + 4 * L * sqrt(V)
    Jt = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    c0s = 12 + 4 * 8 * 6
    Js = 4 * Lam ** 2 * c0s ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    # J is evaluated in floating point; the factor (1 + 1e-9) makes sure that the integer used is >= J
    return int(Jt * (1 + 1e-9)) + 1, int(Js * (1 + 1e-9)) + 1, Lam


INSTANCES = [
    ("two disjoint edges (n=2, m=2)", 2, [(1, 1), (2, 2)]),
    ("path x1y1, x1y2, x2y2 (n=2, m=3)", 2, [(1, 1), (1, 2), (2, 2)]),
    ("K_{2,2} (n=2, m=4)", 2, [(1, 1), (1, 2), (2, 1), (2, 2)]),
]
SMALL = [("toy instance m=2, B_0=7, sigma=(2,2,3,2,2,3)", [2, 2, 3, 2, 2, 3], 7, 2),
         ("toy instance m=3, B_0=7, sigma=(2,2,3)^3", [2, 2, 3] * 3, 7, 3)]

GRID = [1, 2, 3, 5, 10, 20, 50, 100, 200, 500]
e = 3
while e <= 24:
    GRID += [10 ** e, 2 * 10 ** e, 5 * 10 ** e]
    e += 1


def run(name, sizes, B0, m, nstar_expected):
    t0 = time.time()
    Jt, Js, Lam = J_values(m, B0)
    print(f"\n=== {name}: k = {len(sizes)}, B_0 = {B0}, m^k = {m**len(sizes)} maps; "
          f"J_tight = {Jt:.3e}, J_sec8 = {Js:.3e}, 1/Lambda = {1/Lam:.2e}")
    # validation 1: every bin weight at j = 1, 2, 3 against exact big-integer binomials
    k_ = len(sizes)
    pairs = set()
    for S in range(1 << k_):
        pairs.add((bin(S).count("1"), sum(sizes[i] for i in range(k_) if S >> i & 1)))
    worst = 0.0
    sample = sorted(pairs)
    if len(sample) > 150:
        sample = sample[:: len(sample) // 150]
    for j in (1, 2, 3):
        _lfact_cache.clear()
        lr = make_lr(B0, m, j)
        B = j * B0
        star = 6 * comb(2 * B - 6, B)
        for (r, w) in sample:
            if B - 2 * r < 0:                     # the bin cannot hold r items: weight 0 on both sides
                if lr(r, w) != -inf or comb(B + j * w - 2 * r, j * w) != 0:
                    bad("zero weight not recognised")
                continue
            ex = ln_ratio_exact(factorial(r) * comb(B + j * w - 2 * r, j * w), star)
            worst = max(worst, abs(lr(r, w) - ex) / max(1.0, abs(ex)))
    print(f"   bin weights by 90-digit Stirling series vs exact big-integer binomials at j = 1, 2, 3 "
          f"({len(sample)} of the {len(pairs)} pairs (r, W)): max relative difference of the logarithms = {worst:.1e}")
    if worst > 1e-12:
        bad("high-precision bin weights differ from exact ones")
    # validation 2 (toy instances only): the whole sum against exact rationals
    if B0 < 100 and m ** len(sizes) <= 20000:
        for j in (1, 2, 3):
            Rex, ns = exact_R(sizes, B0, m, j)
            lR, lex = R_of_j(sizes, B0, m, j)
            ok = abs(lR - (log(Rex.numerator) - log(Rex.denominator))) < 1e-9 and abs(exp(lex) - ns) < 1e-6
            if not ok:
                bad(f"high-precision DP != exact at j={j}")
        print(f"   whole sum R(j) by the DP agrees with exact rational arithmetic at j = 1, 2, 3 (n* = {ns})")
    rows = []
    grid = GRID if len(sizes) <= 9 else [1, 10, 100, 500, 1000, 2000, 5000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 9,
                                          10 ** 12, 10 ** 15, 10 ** 18, 10 ** 21, 10 ** 24]
    for j in sorted(set(grid + [Jt, Js])):
        lR, lex = R_of_j(sizes, B0, m, j)
        ns = exp(lex) if lex > -inf else 0.0
        if abs(ns - nstar_expected) > 1e-6 * max(1, nstar_expected):
            bad(f"n* = {ns} != expected {nstar_expected} at j={j}")
        rows.append((j, lR))
    imax = max(range(len(rows)), key=lambda i: rows[i][1])
    mono = all(rows[i + 1][1] < rows[i][1] for i in range(imax, len(rows) - 1))
    jemp = None
    for i in range(len(rows) - 1, -1, -1):
        if rows[i][1] < log(0.5):
            jemp = rows[i][0]
        else:
            break
    inrange = all(lR < log(0.5) for j, lR in rows if j >= Jt)
    print("   j: ln R(j)   " + "  ".join(f"{j:.0e}: {lR:.3g}" for j, lR in rows if j in
                                         (1, 10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 9, 10 ** 12, 10 ** 15, 10 ** 18, 10 ** 21, 10 ** 24)))
    lRt = dict(rows)[Jt]; lRs = dict(rows)[Js]
    print(f"   n* = {nstar_expected} (matches the DP at every j); max of R at j = {rows[imax][0]} (ln R = {rows[imax][1]:.2f}); "
          f"strictly decreasing afterwards on the grid: {mono}")
    print(f"   first grid j with R < 1/2 from there on: {jemp};  ln R(J_tight) = {lRt:.3e}, ln R(J_sec8) = {lRs:.3e};  "
          f"R < 1/2 at every grid j >= J_tight: {inrange}   [{time.time()-t0:.1f}s]")
    if not (mono and inrange and jemp is not None):
        bad("Lemma 5.5 not confirmed on this instance")
    # the proof's own bound at J_tight, for comparison
    k = 3 * m
    bound = k * log(m) + log(factorial(k)) - m * log(6) + 2 * k * log(Jt * B0) + m * log(4 / 3) \
        + 4 * m * log(8.0) * sqrt(6.0 * (Jt * B0 - 6)) - Jt / Lam
    print(f"   the proof's bound on ln R at J_tight (first line of the last display): {bound:.3e}")
    if lRt > bound:
        bad("true ratio exceeds the proof's bound at J")


def main():
    validate_stirling()
    for name, n, edges in INSTANCES:
        sizes, B0, degs = lemma61_items(n, edges)
        m = len(edges)
        assert len(sizes) == 3 * m and sum(sizes) == m * B0 and all(4 * s > B0 and 2 * s < B0 for s in sizes)
        pm = perfect_matchings(n, edges)
        expected = pm * factorial(m)
        for d in degs:
            expected *= factorial(d - 1)
        print(f"\n{name}: pm(G) = {pm}; Lemma 6.1(b) predicts n* = pm * m! * prod(deg-1)! = {expected}")
        run(name, sizes, B0, m, expected)

    for name, sizes, B0, m in SMALL:
        ns = exact_R(sizes, B0, m, 1)[1]
        run(name, sizes, B0, m, ns)

    print(f"\n{fails} failures, {time.time()-t00:.1f}s")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
