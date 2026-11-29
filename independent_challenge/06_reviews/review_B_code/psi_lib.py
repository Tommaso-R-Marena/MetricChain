#!/usr/bin/env python3
"""
psi_lib.py -- shared exact routines for REVIEW_B (referee's own code).

Everything here is written from the formulas in PART_I_fixed_temperature_hardness_BPM.md
(§4: definition of rho, Psi_x; §5.1: the random variable xi; §8: the formula for [z^n] rho^a).
Nothing was copied from 05_computation.  Python 3 standard library only.

Notation of the text:
    rho(z)        = 1 + x z/(1-z) = 1 + x z + x z^2 + ...
    Psi_x(a,r;N)  = [z^N] rho(z)^a (1-z)^{-(2r+1)}      (0 for N < 0)
    P_z(xi = 0)   = 1/rho(z),  P_z(xi = l) = x z^l / rho(z)  (l >= 1)
    mu(z)         = E_z xi = x z / ((1-z)(1-z+xz))
    V             = (1+sqrt x)(2+sqrt x)/sqrt x,  zeta = 1/(2(1+sqrt x)^2),  z_1 = 1/(1+sqrt x)
"""
from fractions import Fraction
from math import comb, log, sqrt, exp, inf


# ----------------------------------------------------------------------------------------------
# 1.  Psi by the definition: truncated power series over Q
# ----------------------------------------------------------------------------------------------
def series_mul(f, g, N):
    h = [Fraction(0)] * (N + 1)
    for i, fi in enumerate(f):
        if fi == 0:
            continue
        for j in range(0, N + 1 - i):
            gj = g[j]
            if gj != 0:
                h[i + j] += fi * gj
    return h


def psi_def(x, a, r, N):
    """Psi_x(a, r; N) straight from the definition (slow; reference implementation)."""
    if N < 0:
        return Fraction(0)
    x = Fraction(x)
    rho = [Fraction(1)] + [x] * N          # 1 + x z + x z^2 + ...
    f = [Fraction(1)] + [Fraction(0)] * N
    for _ in range(a):
        f = series_mul(f, rho, N)
    for _ in range(2 * r + 1):            # multiply by 1/(1-z)  == prefix sums
        acc = Fraction(0)
        g = []
        for c in f:
            acc += c
            g.append(acc)
        f = g
    return f[N]


# ----------------------------------------------------------------------------------------------
# 2.  Psi by the formula printed in §8 of the text
# ----------------------------------------------------------------------------------------------
def rho_pow_coeff_text(x, a, n):
    """[z^n] rho^a = sum_{i=1}^{min(a,n)} C(a,i) C(n-1,i-1) x^i  (n >= 1);  = 1 for n = 0."""
    if n == 0:
        return Fraction(1)
    x = Fraction(x)
    return sum(comb(a, i) * comb(n - 1, i - 1) * x ** i for i in range(1, min(a, n) + 1))


def psi_text(x, a, r, N):
    """Psi_x(a,r;N) = sum_{n=0}^{N} ([z^n] rho^a) C(N-n+2r, 2r)   (the formula used in §8)."""
    if N < 0:
        return Fraction(0)
    return sum(rho_pow_coeff_text(x, a, n) * comb(N - n + 2 * r, 2 * r) for n in range(N + 1))


# ----------------------------------------------------------------------------------------------
# 3.  Psi by the referee's own closed form (single sum), exact integers, fast
#     rho^a (1-z)^{-(2r+1)} = (1+(x-1)z)^a (1-z)^{-(a+2r+1)}
#     =>  Psi = sum_i C(a,i) (x-1)^i C(N-i+a+2r, a+2r)
# ----------------------------------------------------------------------------------------------
def psi_fast(p, q, a, r, N):
    """x = p/q (positive integers).  Returns (num, M) with Psi_x(a,r;N) = num / q**M, num integer."""
    if N < 0:
        return 0, 0
    M = min(a, N)
    d = p - q
    A = a + 2 * r
    T = comb(N + A, A) * q ** M
    total = T
    for i in range(M):
        if d == 0:
            break
        num = T * ((a - i) * (N - i) * d)
        den = (i + 1) * (N - i + A) * q
        T, rem = divmod(num, den)
        assert rem == 0
        total += T
    return total, M


def psi_fast_fraction(x, a, r, N):
    x = Fraction(x)
    num, M = psi_fast(x.numerator, x.denominator, a, r, N)
    return Fraction(num, x.denominator ** M)


def log_psi(p, q, a, r, N):
    """natural log of Psi_x(a,r;N), x = p/q; -inf if Psi = 0."""
    num, M = psi_fast(p, q, a, r, N)
    if num <= 0:
        assert num == 0
        return -inf
    return log(num) - M * log(q)


# ----------------------------------------------------------------------------------------------
# 4.  coefficients of rho^a by a three-term recurrence (referee's derivation):
#     (1+(x-2)z-(x-1)z^2) f' = a x f   =>
#     (n+1) c_{n+1} = (a x + (2-x) n) c_n + (x-1)(n-1) c_{n-1}
#     with C_n := c_n q^n :  (n+1) C_{n+1} = (a p + (2q-p) n) C_n + (p-q) q (n-1) C_{n-1}
# ----------------------------------------------------------------------------------------------
def rho_pow_coeffs_scaled(p, q, a, nmax):
    """generator of the integers C_n = q^n [z^n] rho^a, n = 0..nmax (x = p/q)."""
    Cm, C = 0, 1
    yield C
    for n in range(0, nmax):
        num = (a * p + (2 * q - p) * n) * C + (p - q) * q * (n - 1) * Cm
        Cn, rem = divmod(num, n + 1)
        assert rem == 0
        Cm, C = C, Cn
        yield C


def log_rho_pow_coeffs(p, q, a, nmax):
    """list of ln [z^n] rho^a, n = 0..nmax (floats; -inf where the coefficient is 0)."""
    lq = log(q)
    out = []
    for n, C in enumerate(rho_pow_coeffs_scaled(p, q, a, nmax)):
        out.append(log(C) - n * lq if C > 0 else -inf)
    return out


# ----------------------------------------------------------------------------------------------
# 5.  the quantities of §5
# ----------------------------------------------------------------------------------------------
def rho(x, z):
    return 1 + x * z / (1 - z)


def mu(x, z):
    return x * z / ((1 - z) * (1 - z + x * z))


def second_moment(x, z):
    """E_z xi^2 = x z (1+z) / (rho (1-z)^3)."""
    return x * z * (1 + z) / (rho(x, z) * (1 - z) ** 3)


def V_of(x):
    s = sqrt(x)
    return (1 + s) * (2 + s) / s


def zeta_of(x):
    return 1 / (2 * (1 + sqrt(x)) ** 2)


def z1_of(x):
    return 1 / (1 + sqrt(x))


def solve_mu(x, target, lo=None, hi=None):
    """the z in (0, z_1] with mu(z) = target (0 < target <= 1), by bisection (mu is increasing)."""
    lo = 0.0 if lo is None else lo
    hi = z1_of(x) if hi is None else hi
    for _ in range(200):
        mid = (lo + hi) / 2
        if mu(x, mid) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def logsumexp(vals):
    m = max(vals) if vals else -inf
    if m == -inf:
        return -inf
    return m + log(sum(exp(v - m) for v in vals))


def log_comb(n, k):
    if k < 0 or k > n:
        return -inf
    return log(comb(n, k))
