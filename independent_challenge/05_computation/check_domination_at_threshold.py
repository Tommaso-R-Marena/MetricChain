"""The conclusion of Lemma 5.5 of Part I, and the last step of the algorithm of Part I section 8,
evaluated numerically AT THE SCALING FACTOR j THAT THE ALGORITHM ACTUALLY USES (j ~ 1e10 .. 1e30).

Brute force is impossible at this size, but the weights of Proposition 4.2 can be bounded tightly:

    Psi_x(a, r; N) = sum_{i=0}^{min(a,N)} t_i,     t_i = C(a, i) C(N + 2r, 2r + i) x^i      (Lemma 4.1')

and (t_i) is unimodal, with  t_{i+1} >= t_i  <=>  (a - i)(N - i) x >= (i + 1)(2r + i + 1).  The index of
the largest term is found exactly by binary search with integer arithmetic (x rational), and

    ln t_max  <=  ln Psi_x(a, r; N)  <=  ln t_max + ln(min(a, N) + 1).

ln t_max is evaluated through ln n!: exactly (60-digit logarithm of the exact factorial) for n < 2000,
and by Stirling's series with four correction terms for n >= 2000, whose truncation error is about
1/(1188 n^9) < 1e-32 there.  For every map beta : items -> bins this gives an upper bound
for ln omega(beta), and a lower bound for ln omega* (the weight of an exact map).  The script prints

    U := ln( sum_{beta not exact} [upper bound of omega(beta)] ) - [lower bound of ln omega*],

an upper bound for ln( sum_{beta not exact} omega(beta) / omega* ), which Lemma 5.5 asserts to be
< ln(1/2).  If U < ln(1/2) then  floor(Y / Phi^m)  equals the number n* of exact maps, which the
script also counts; for the instance of Lemma 6.1 it must equal pm(G) * m! * prod (deg - 1)!.

For x = 1 there is a closed form, Psi_1(a, r; N) = C(N + a + 2r, N); it is used as a cross-check of
the bounds.

What this is: a numerical evaluation (60-digit decimal arithmetic, not a proof) of the conclusion of
Lemma 5.5 at the size at which Theorem 1 uses it, for a few instances and a few rational x.
What this is not: a test of Proposition 4.2, Lemma 3.5 or of the oracle; the sum over beta is computed
from the formula of Proposition 4.2.

Run:  python3 check_domination_at_threshold.py        (about four minutes; most of it is the 4^12 maps of K_{2,2})
"""
import sys
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product
from math import factorial

getcontext().prec = 60
PI = D("3.14159265358979323846264338327950288419716939937510582097494")
_cache = {}


def lnfact(n):
    v = _cache.get(n)
    if v is None:
        if n < 2000:
            v = D(factorial(n)).ln()
        else:
            x = D(n)
            v = (x * x.ln() - x + (2 * PI * x).ln() / 2 + 1 / (12 * x) - 1 / (360 * x ** 3)
                 + 1 / (1260 * x ** 5) - 1 / (1680 * x ** 7))
        _cache[n] = v
    return v


def lnbinom(n, k):
    return lnfact(n) - lnfact(k) - lnfact(n - k)


def logsumexp(vals):
    m = max(vals)
    return m + sum((v - m).exp() for v in vals).ln()


_psi_cache = {}


def ln_psi_bounds(a, r, N, x):
    """(lower, upper) bounds for ln Psi_x(a, r; N); a, r, N >= 0, x a positive Fraction."""
    key = (a, r, N, x)
    if key in _psi_cache:
        return _psi_cache[key]
    xn, xd = x.numerator, x.denominator
    top = min(a, N)
    # smallest i in [0, top] with t_{i+1} < t_i (or i = top): that i is the index of the largest term
    lo, hi = 0, top
    while lo < hi:
        mid = (lo + hi) // 2
        if (a - mid) * (N - mid) * xn < (mid + 1) * (2 * r + mid + 1) * xd:
            hi = mid
        else:
            lo = mid + 1
    i = lo
    lnx = (D(xn) / D(xd)).ln()
    ln_tmax = lnbinom(a, i) + lnbinom(N + 2 * r, 2 * r + i) + i * lnx
    res = (ln_tmax, ln_tmax + D(top + 1).ln())
    _psi_cache[key] = res
    return res


def algorithm_j(m, B0, x):
    """the scaling factor of Part I, section 8, step 2"""
    xh = max(x, 1 / x)
    Vh = (1 + xh) * (2 + xh) * xh
    Lh = 2 * (1 + xh) ** 2
    Lam = 8 * (B0 + 1) * Vh
    c0 = 12 + 4 * Lh * Vh
    J = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    return -((-J.numerator) // J.denominator)          # ceiling


def analyse(sizes, B0, m, j, x):
    k = len(sizes)
    B = j * B0
    lnx = (D(x.numerator) / D(x.denominator)).ln()
    n_exact = 0
    uppers = []
    for beta in product(range(m), repeat=k):
        r = [0] * m
        w = [0] * m
        for i, b in enumerate(beta):
            r[b] += 1
            w[b] += sizes[i]
        if all(wb == B0 for wb in w):
            n_exact += 1
            continue
        if any(B < 2 * rb for rb in r):
            continue
        up = D(0)
        for b in range(m):
            up += lnfact(r[b]) + 2 * r[b] * lnx + ln_psi_bounds(j * w[b] - 2 * r[b], r[b], B - 2 * r[b], x)[1]
        uppers.append(up)
    lo_star, up_star = ln_psi_bounds(B - 6, 3, B - 6, x)
    ln_star_lower = m * (D(6).ln() + 6 * lnx + lo_star)
    if x == 1:                                            # cross-check with the closed form
        exact = lnbinom(2 * B - 6, B - 6)
        assert lo_star <= exact + D("1e-25") and exact <= up_star + D("1e-25")
    U = logsumexp(uppers) - ln_star_lower if uppers else None
    return n_exact, U


def lemma61_sizes(n, edges):
    R = n + 13
    Dd = 2 * n * R * (R + 1)
    B0 = 30 * Dd + 7
    degx = [0] * (n + 1)
    degy = [0] * (n + 1)
    sizes = []
    for (i, jj) in edges:
        degx[i] += 1
        degy[jj] += 1
        sizes.append(10 * Dd - i * R - jj * R * R + 4)
    for i in range(1, n + 1):
        sizes.append(10 * Dd + i * R + 1)
        sizes += [11 * Dd + i * R + 1] * (degx[i] - 1)
    for jj in range(1, n + 1):
        sizes.append(10 * Dd + jj * R * R + 2)
        sizes += [9 * Dd + jj * R * R + 2] * (degy[jj] - 1)
    return sizes, B0, len(edges)


def run():
    ok = True
    half = D("0.5").ln()
    cases = [
        ("setting 5.4: m = 2, B0 = 7, sizes 2,2,3,2,2,3", [2, 2, 3, 2, 2, 3], 7, 2, 12),
        ("setting 5.4: m = 3, B0 = 7, sizes (2,2,3) x 3", [2, 2, 3] * 3, 7, 3, 540),
    ]
    s, B0, m = lemma61_sizes(2, [(1, 1), (1, 2), (2, 2)])
    cases.append(("Lemma 6.1, graph u1v1, u1v2, u2v2: pm = 1, expected exact maps 1 * 3! * 1 = 6 (B0 = %d)" % B0, s, B0, m, 6))
    s, B0, m = lemma61_sizes(2, [(1, 1), (1, 2), (2, 1), (2, 2)])
    cases.append(("Lemma 6.1, graph K_{2,2}: pm = 2, expected exact maps 2 * 4! * 1 = 48 (B0 = %d)" % B0, s, B0, m, 48))
    for name, sizes, B0, m, expected in cases:
        assert sum(sizes) == m * B0 and all(4 * sz > B0 and 2 * sz < B0 for sz in sizes)
        print(name)
        xs = [F(1), F(2), F(1, 2), F(10), F(27, 10)] if m <= 3 else [F(1), F(2)]
        for x in xs:
            j = algorithm_j(m, B0, x)
            n_exact, U = analyse(sizes, B0, m, j, x)
            good = (U is not None) and U < half and n_exact == expected
            ok &= good
            print(("   OK  " if good else "   FAIL"),
                  "x = %-5s j = %.3e  exact maps = %d  upper bound of ln(sum non-exact / omega*) = %.4e"
                  % (x, j, n_exact, U))
            sys.stdout.flush()
    # far below the threshold the ratio is not small (x = 1, closed form)
    B = 2 * 7
    vals = []
    star = 2 * (D(6).ln() + lnbinom(2 * B - 6, B - 6))
    for beta in product(range(2), repeat=6):
        r = [beta.count(0), beta.count(1)]
        w = [sum(sz for sz, b in zip([2, 2, 3, 2, 2, 3], beta) if b == bb) for bb in range(2)]
        if all(wb == 7 for wb in w) or any(B < 2 * rb for rb in r):
            continue
        vals.append(sum(lnfact(r[b]) + lnbinom(B + 2 * w[b] - 2 * r[b], B - 2 * r[b]) for b in range(2)))
    lnR = logsumexp(vals) - star
    print("for comparison: m = 2, B0 = 7, x = 1, j = 2: ln(sum non-exact / omega*) = %.4f  (> ln 1/2: scaling is needed)" % lnR)
    ok &= lnR > half
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
