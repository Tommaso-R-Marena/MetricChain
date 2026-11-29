#!/usr/bin/env python3
"""
Referee A, test (d): Lemma 4.1 and Proposition 4.2 as identities of polynomials in x.

LHS  Q(m-1, 0): from brute force.  Core structures = unpseudoknotted structures of the probe-free
     system S(B; w; 0, 0) found by exhaustive search over strand orders; b, a literally from
     section 3.3.  (For the systems of test (c) the same polynomial was also obtained from the
     probe systems through Lemma 3.5, i.e. without using the definitions of b and a.)
RHS  sum over all maps beta: [k] -> [m] of prod_b r_b! x^(2 r_b) Psi_x(W_b - 2 r_b, r_b; B_b - 2 r_b),
     Psi computed by explicit multiplication of truncated power series in z whose coefficients are
     polynomials in x (definition of Psi), and cross-checked against the closed form
     Psi_x(a, r; N) = sum_i C(a,i) C(N+2r, 2r+i) x^i   (referee's own evaluation).

Also: (L41) Lemma 4.1 up to z^12 for a <= 7;
      (NEG) negative controls: with an item of length one the formula must fail (hypothesis w_i >= 2).
"""
import sys
import time
from itertools import product
from math import factorial
from bf import padd, pmul, ptrim, binom
from zcache import core_table


def smul(f, g, N):
    out = [[] for _ in range(N + 1)]
    for i, a in enumerate(f):
        if not a:
            continue
        for j, b in enumerate(g):
            if i + j > N:
                break
            if b:
                out[i + j] = padd(out[i + j], pmul(a, b))
    return out


def Psi_series(a, r, N):
    if N < 0:
        return []
    assert a >= 0 and r >= 0
    rho = [[1]] + [[0, 1]] * N            # 1 + x z + x z^2 + ...
    inv = [[1]] * (N + 1)                 # 1/(1 - z)
    f = [[1]] + [[]] * N
    for _ in range(a):
        f = smul(f, rho, N)
    for _ in range(2 * r + 1):
        f = smul(f, inv, N)
    return ptrim(f[N])


def Psi_closed(a, r, N):
    if N < 0:
        return []
    return ptrim([binom(a, i) * binom(N + 2 * r, 2 * r + i) for i in range(a + 1)])


def rhs_42(B, w):
    m, k = len(B), len(w)
    total = []
    nonzero = 0
    for beta in product(range(m), repeat=k):
        term = [1]
        for b in range(m):
            items = [w[i] for i in range(k) if beta[i] == b]
            rb = len(items)
            Wb = sum(items)
            if Wb - 2 * rb < 0:
                return None               # formula not defined (an item of length one)
            ps = Psi_series(Wb - 2 * rb, rb, B[b] - 2 * rb)
            assert ps == Psi_closed(Wb - 2 * rb, rb, B[b] - 2 * rb)
            term = pmul(term, pmul([0] * (2 * rb) + [factorial(rb)], ps))
            if not term:
                break
        if ptrim(term):
            nonzero += 1
        total = padd(total, term)
    return ptrim(total), nonzero, m ** k


def rhs_42_ignoring_hypothesis(B, w):
    """Evaluate the formula with Psi(negative a) := 0, to see that it is wrong for items of length 1."""
    m, k = len(B), len(w)
    total = []
    for beta in product(range(m), repeat=k):
        term = [1]
        for b in range(m):
            items = [w[i] for i in range(k) if beta[i] == b]
            rb = len(items)
            Wb = sum(items)
            ps = Psi_series(Wb - 2 * rb, rb, B[b] - 2 * rb) if Wb - 2 * rb >= 0 else []
            term = pmul(term, pmul([0] * (2 * rb) + [factorial(rb)], ps))
        total = padd(total, term)
    return ptrim(total)


def lemma41():
    N = 12
    for a in range(0, 8):
        # sum_b Omega(a,b) z^b   vs   rho^a / (1-z)
        lhs = [ptrim([binom(a, j) * binom(b, j) for j in range(min(a, b) + 1)]) for b in range(N + 1)]
        rho = [[1]] + [[0, 1]] * N
        f = [[1]] + [[]] * N
        for _ in range(a):
            f = smul(f, rho, N)
        f = smul(f, [[1]] * (N + 1), N)
        assert [ptrim(c) for c in f] == lhs, a
    print("Lemma 4.1: verified up to z^12 for a = 0..7 (coefficients as polynomials in x)")


def main():
    lemma41()
    cases = [
        # (B, w, comment)
        ((2, 3), (2, 2), "m=2, different bins"),
        ((3, 2), (2, 3), "m=2, exact packing exists"),
        ((2, 2, 2), (2, 2), "m=3, fewer items than bins"),
        ((1, 2, 1), (3, 2), "m=3, bins of size one, item longer than every bin"),
        ((4,), (2, 3), "m=1"),
        ((5,), (2, 3), "m=1, exact"),
        ((7,), (2, 2, 2), "m=1, three items in one bin"),
        ((2, 1), (), "k=0"),
        ((2, 2, 3), (4, 2), "m=3, item longer than every bin, sum w != sum B"),
        ((2, 5), (4, 3), "sum w = sum B but no exact packing"),
        ((1, 3), (2, 2), "a bin of size one"),
        ((2, 2, 2, 2), (2, 2, 2), "m=4"),
        ((3, 2, 4), (2, 3, 2), "m=3, three different bins, exact packing exists"),
        ((4, 3, 2), (3, 2, 2), "m=3, three different bins, two-item bin possible"),
        ((4, 4), (2, 2, 2, 2), "m=2, four items, exact packings"),
        ((6, 2), (2, 2, 4), "m=2, three items can share a bin"),
        ((3, 5), (6, 2), "item longer than every bin"),
    ]
    for B, w, comment in cases:
        t0 = time.time()
        Q, nstruct, ncore = core_table(B, w)
        m = len(B)
        lhs = ptrim(Q.get((m - 1, 0), []))
        rhs, nonzero, nmaps = rhs_42(B, w)
        ok = lhs == rhs
        print(f"B={B} w={w} [{comment}]: {nstruct} structures, {ncore} core; Q(m-1,0) = {lhs}; "
              f"{nonzero}/{nmaps} maps beta with non-zero weight; {'OK' if ok else 'MISMATCH'} [{time.time() - t0:.1f}s]")
        if not ok:
            print("PROPOSITION 4.2 FAILS", B, w, lhs, rhs)
            sys.exit(1)
    print("PROPOSITION 4.2: identity of polynomials verified on all systems")
    # negative controls
    for B, w in [((2, 2), (1, 2)), ((3,), (1, 1)), ((2, 3), (2, 1, 2))]:
        Q, nstruct, ncore = core_table(B, w)
        m = len(B)
        lhs = ptrim(Q.get((m - 1, 0), []))
        assert rhs_42(B, w) is None
        rhs = rhs_42_ignoring_hypothesis(B, w)
        print(f"negative control (item of length one) B={B} w={w}: Q(m-1,0) = {lhs}, formula with Psi(a<0):=0 gives {rhs}"
              f" -> {'differs, as expected' if lhs != rhs else 'EQUAL (unexpected)'}")
    print("TEST (d) PASSED")


if __name__ == '__main__':
    main()
