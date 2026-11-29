"""Numerical illustration (exact rational arithmetic) of 'entropic magnification':
for the walled bin-packing system with all lengths multiplied by j, the total
weight of the non-exact assignments divided by the total weight of the exact ones,
at a fixed Boltzmann factor x.

Bin weight (Proposition S, items of length >= 2):
    Phi(r, W; B) = r! x^{2r} Psi(W - 2r, r; B - 2r),
    Psi(a, r; N) = [z^N] rho(z)^a (1-z)^{-(2r+1)},   rho(z) = 1 + x z/(1-z).

This script proves nothing; the bound is Lemma D of ../04_proofs.
Run:  python3 dominance_numerics.py
"""
from fractions import Fraction
from math import comb, factorial, log
from itertools import product
from functools import lru_cache


def make(x):
    x = Fraction(x)

    @lru_cache(maxsize=None)
    def coeff_rho_pow(a, n):
        # [z^n] rho(z)^a
        if n == 0:
            return Fraction(1)
        return sum(comb(a, i) * x ** i * comb(n - 1, i - 1) for i in range(1, min(a, n) + 1))

    @lru_cache(maxsize=None)
    def psi(a, r, N):
        if N < 0 or a < 0:
            return Fraction(0)
        return sum(coeff_rho_pow(a, n) * comb(N - n + 2 * r, 2 * r) for n in range(0, N + 1))

    def phi(r, W, B):
        if r == 0:
            return Fraction(1)
        return factorial(r) * x ** (2 * r) * psi(W - 2 * r, r, B - 2 * r)

    return phi


def ratio(bins0, items0, j, x):
    phi = make(x)
    bins = [j * b for b in bins0]
    items = [j * w for w in items0]
    m, k = len(bins), len(items)
    exact = Fraction(0)
    other = Fraction(0)
    n_exact = 0
    for beta in product(range(m), repeat=k):
        load = [0] * m
        cnt = [0] * m
        for i in range(k):
            load[beta[i]] += items[i]
            cnt[beta[i]] += 1
        w = Fraction(1)
        for b in range(m):
            w *= phi(cnt[b], load[b], bins[b])
        if load == bins:
            exact += w
            n_exact += 1
        else:
            other += w
    return n_exact, exact, other


if __name__ == "__main__":
    bins0, items0 = [5, 5], [2, 3, 2, 3]
    print("base instance: bins", bins0, "items", items0)
    for x in [Fraction(1, 2), 1, 2, 10]:
        print("x =", x)
        prev = None
        for j in [1, 2, 4, 8, 16, 32]:
            n_exact, ex, ot = ratio(bins0, items0, j, x)
            r = ot / ex
            lr = log(r.numerator) - log(r.denominator)
            print("   j = %3d   exact assignments: %d   (non-exact weight)/(exact weight) = %.3e   ln = %.3f" % (j, n_exact, float(r) if lr > -700 else 0.0, lr))
