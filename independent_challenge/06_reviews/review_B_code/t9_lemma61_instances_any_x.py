#!/usr/bin/env python3
"""
t9_lemma61_instances_any_x.py -- REVIEW_B: Lemma 5.5 on genuine instances of Lemma 6.1 at rational x != 1,
INCLUDING the stated range j >= J, by rigorous two-sided bounds.

By Lemma 4.1' (text, version b46a308; checked in t1 against the definition)

        Psi_x(a, r; N) = sum_{i=0}^{min(a,N)} T_i ,      T_i = C(a, i) C(N + 2r, 2r + i) x^i  >= 0 .

T_{i+1}/T_i = x (a-i)(N-i) / ((i+1)(2r+i+1)) is decreasing in i, so (T_i) is unimodal and

        T_max  <=  Psi_x(a, r; N)  <=  (min(a,N) + 1) T_max ,

where the maximising i is found EXACTLY (integer bisection on p (a-i)(N-i) <= q (i+1)(2r+i+1), x = p/q)
and ln T_max is evaluated with a 90-digit Stirling series.  This gives, for every map beta,

        ln(omega(beta)/omega*)  <=  sum_b [ ln r_b! + 2 r_b ln x + ln(min(a_b,N_b)+1) + ln T_max(b) ]
                                     - m [ ln 6 + 6 ln x + ln T_max(B-6, 3, B-6) ]

(and the analogous lower bound), hence rigorous bounds  R_low(j) <= R(j) <= R_up(j)  on
R(j) = sum_{beta not exact} omega(beta)/omega*  over ALL maps (DP over subsets as in t8).  The slack
between the two is at most a factor (B+1)^{2m}; it is irrelevant once j is beyond ~10^5, where
ln R ~ -rate * j.

Checked: R_up(j) < 1/2 at every grid j >= J_tight(x) (J with V' = V, L' = ln(1/zeta),
c_0 = 12 + 4 L' sqrt V') and at J_sec8(x) (the constants of step 2 of §8);  at x = 1 the bracket contains
the exact value of t8.  Validation: bracket against exact Psi (big integers) at j = 1.
"""
from decimal import Decimal as D, getcontext
from collections import defaultdict
from fractions import Fraction as F
from math import comb, factorial, exp, log, inf, sqrt
import sys, time
import t8_lemma61_instances_x1 as T8          # lfact / lbinom / lemma61_items / logsumexp (definitions only)
from psi_lib import psi_fast, V_of, zeta_of

if __name__ != "__main__":
    raise SystemExit
getcontext().prec = 90
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


def argmax_i(p, q, a, r, N):
    """smallest i in [0, min(a,N)] with T_{i+1} <= T_i, i.e. p (a-i)(N-i) <= q (i+1)(2r+i+1)."""
    lo, hi = 0, min(a, N)
    while lo < hi:
        mid = (lo + hi) // 2
        if p * (a - mid) * (N - mid) <= q * (mid + 1) * (2 * r + mid + 1):
            hi = mid
        else:
            lo = mid + 1
    return lo


def ln_Tmax(p, q, lx, a, r, N):
    i = argmax_i(p, q, a, r, N)
    return T8.lbinom(a, i) + T8.lbinom(N + 2 * r, 2 * r + i) + i * lx


def make_bounds(p, q, B0, m, j):
    B = j * B0
    lx = (D(p) / D(q)).ln()
    star_low = D(6).ln() + 6 * lx + ln_Tmax(p, q, lx, B - 6, 3, B - 6)
    star_up = star_low + D(B - 5).ln()
    cache = {}

    def b(r, w):
        key = (r, w)
        if key not in cache:
            W = j * w
            a, N = W - 2 * r, B - 2 * r
            if N < 0:
                cache[key] = (-inf, -inf)
            elif r == 0:
                cache[key] = (float(-star_up), float(-star_low))
            else:
                low = D(factorial(r)).ln() + 2 * r * lx + ln_Tmax(p, q, lx, a, r, N)
                up = low + D(min(a, N) + 1).ln()
                cache[key] = (float(low - star_up), float(up - star_low))
        return cache[key]
    return b


def R_bounds(sizes, B0, m, p, q, j):
    k = len(sizes)
    full = (1 << k) - 1
    T8._lfact_cache.clear()
    b = make_bounds(p, q, B0, m, j)
    cnt = [0] * (full + 1); wsum = [0] * (full + 1)
    for S in range(1, full + 1):
        low = S & (-S); i = low.bit_length() - 1
        cnt[S] = cnt[S ^ low] + 1; wsum[S] = wsum[S ^ low] + sizes[i]
    bs = [b(cnt[S], wsum[S]) for S in range(full + 1)]
    out = []
    for side in (0, 1):
        states = {(full, True): 0.0}              # flag: all bins so far exact (only non-exact maps are wanted)
        for bin_ in range(m):
            new = defaultdict(list)
            for (mask, flag), val in states.items():
                if bin_ == m - 1:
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
                    v = bs[S][side]
                    if v == -inf:
                        continue
                    new[(mask ^ S, flag and wsum[S] == B0)].append(val + v)
            states = {key: T8.logsumexp(vals) for key, vals in new.items()}
        out.append(states.get((0, False), -inf))
    return out[0], out[1]


def J_values(m, B0, x):
    V = V_of(x); L = log(1 / zeta_of(x))
    Lam = 8 * (B0 + 1) * V
    c0 = 12 + 4 * L * sqrt(V)
    Jt = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    xh = max(x, 1 / x)
    Vh = (1 + xh) * (2 + xh) * xh; Lh = 2 * (1 + xh) ** 2
    Lams = 8 * (B0 + 1) * Vh; c0s = 12 + 4 * Lh * Vh
    Js = 4 * Lams ** 2 * c0s ** 2 * m ** 2 * B0 + 40 * Lams * m ** 2
    # J is evaluated in floating point; the factor (1 + 1e-9) makes sure that the integer used is >= J
    return int(Jt * (1 + 1e-9)) + 1, int(Js * (1 + 1e-9)) + 1, Lam


# ---- validation of the bracket against exact Psi at j = 1 (two disjoint edges) --------------------
sizes, B0, degs = T8.lemma61_items(2, [(1, 1), (2, 2)])
worst_gap = 0.0
for (p, q) in [(1, 2), (1, 1), (5, 1)]:
    lx = (D(p) / D(q)).ln()
    for (r, w) in [(3, B0), (3, B0 + 15), (2, 19000), (4, 38000), (1, sizes[0]), (6, 2 * B0)]:
        a, N = w - 2 * r, B0 - 2 * r
        num, M = psi_fast(p, q, a, r, N)
        exact = log(num) - M * log(q)
        low = float(ln_Tmax(p, q, lx, a, r, N))
        up = low + log(min(a, N) + 1)
        worst_gap = max(worst_gap, up - low)
        if not (low - 1e-6 <= exact <= up + 1e-6):
            bad(f"bracket does not contain exact ln Psi: x={p}/{q} r={r} w={w}")
print(f"T_max <= Psi <= (min(a,N)+1) T_max verified against exact big-integer Psi at j = 1 "
      f"(18 cases, B_0 = {B0}); width of the bracket in ln: <= {worst_gap:.1f}")

GRID_SHORT = [1, 10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 8, 10 ** 10, 10 ** 13, 10 ** 16, 10 ** 19,
              10 ** 22, 10 ** 25, 10 ** 28, 10 ** 31]

PLAN = [
    ("two disjoint edges (n=2, m=2)", 2, [(1, 1), (2, 2)],
     [(1, 100), (1, 2), (1, 1), (2, 1), (271828, 100000), (5, 1), (100, 1)]),
    ("path x1y1, x1y2, x2y2 (n=2, m=3)", 2, [(1, 1), (1, 2), (2, 2)], [(1, 2), (2, 1), (5, 1)]),
    ("K_{2,2} (n=2, m=4)", 2, [(1, 1), (1, 2), (2, 1), (2, 2)], [(2, 1)]),
]
if len(sys.argv) > 1 and sys.argv[1] == "quick":
    PLAN = [(PLAN[0][0], PLAN[0][1], PLAN[0][2], [(1, 1), (2, 1)])]

for name, n, edges, xs in PLAN:
    sizes, B0, degs = T8.lemma61_items(n, edges)
    m = len(edges)
    for (p, q) in xs:
        t0 = time.time()
        x = p / q
        Jt, Js, Lam = J_values(m, B0, x)
        grid = sorted(set([j for j in GRID_SHORT] + [Jt, Js]))
        if len(sizes) > 9:
            grid = sorted(set([1, 100, 10 ** 4, 10 ** 6, 10 ** 10, 10 ** 16, 10 ** 22, 10 ** 28, Jt, Js]))
        rows = []
        for j in grid:
            lo, up = R_bounds(sizes, B0, m, p, q, j)
            rows.append((j, lo, up))
        first = None
        for j, lo, up in reversed(rows):
            if up < log(0.5):
                first = j
            else:
                break
        ok = all(up < log(0.5) for j, lo, up in rows if j >= Jt)
        d = {j: (lo, up) for j, lo, up in rows}
        print(f"\n=== {name}, x = {p}/{q}: B_0 = {B0}, {m**len(sizes)} maps; J_tight = {Jt:.3e}, J_sec8 = {Js:.3e}, "
              f"1/Lambda = {1/Lam:.2e}")
        print("   j: [ln R_low, ln R_up]   " + "  ".join(
            f"{j:.0e}: [{lo:.3g}, {up:.3g}]" for j, lo, up in rows if j in (1, 100, 10 ** 4, 10 ** 6, 10 ** 10, 10 ** 16, 10 ** 22)))
        print(f"   first grid j from which R_up < 1/2: {first};  ln R_up(J_tight) = {d[Jt][1]:.3e}, "
              f"ln R_up(J_sec8) = {d[Js][1]:.3e};  R_up < 1/2 at every grid j >= J_tight: {ok}   [{time.time()-t0:.1f}s]")
        if not ok or first is None:
            bad("Lemma 5.5 not confirmed")
        if not all(lo <= up + 1e-9 for j, lo, up in rows):
            bad("R_low > R_up")
        if (p, q) == (1, 1) and m == 2:
            # compare with the exact evaluation of t8 at x = 1
            for j in (1, 100, 10 ** 6, Jt):
                ex = T8.R_of_j(sizes, B0, m, j)[0]
                lo, up = d[j] if j in d else R_bounds(sizes, B0, m, 1, 1, j)
                if not (lo - 1e-6 * abs(ex) - 1e-6 <= ex <= up + 1e-6 * abs(ex) + 1e-6):
                    bad(f"bracket does not contain the exact x = 1 value at j={j}")
            print("   at x = 1 the bracket contains the exact value computed in t8 (j = 1, 100, 10^6, J_tight)")

print(f"\n{fails} failures, {time.time()-t00:.1f}s")
sys.exit(1 if fails else 0)
