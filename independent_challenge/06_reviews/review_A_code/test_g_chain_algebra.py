#!/usr/bin/env python3
"""
Referee A, test (g): the chain  Proposition 3.4 -> Lemma 3.5 -> Proposition 4.2  at the shape of the
reduction (k = 3m, three items per bin), in exact arithmetic.  NOT a brute-force test: the table
Q(b, a) comes from the transfer computation of test (d2) (which is validated against brute force on
small systems), Z(r, s) is then DEFINED by the formula of Proposition 3.4.  What is checked is that
steps 3-4 of section 8 (the oracle answers Z(r, s), 0 <= r <= m-1, 0 <= s <= W, combined with the
coefficients kappa_{r,s}) return exactly the soft packing sum of Proposition 4.2, for W up to 18,
and how much cancellation the linear combination involves.
"""
from fractions import Fraction
from math import factorial
from bf import padd, pmul, ptrim, peval, binom, g_poly
from test_d2_transfer import transfer_table, rhs_42


def run(B, w, xs):
    m, W = len(B), sum(w)
    Q = transfer_table(B, w)
    assert all(0 <= b <= m - 1 and 0 <= a <= W for (b, a) in Q)
    target = Q.get((m - 1, 0), [])
    rhs, nexact = rhs_42(B, w)
    assert target == rhs
    for x in xs:
        Z = {}
        for r in range(m):
            for s in range(W + 1):
                z = Fraction(0)
                for (b, a), q in Q.items():
                    z += peval(q, x) * peval(g_poly(r, b), x) * peval(g_poly(s, a), x)
                Z[(r, s)] = z
        y = Fraction(0)
        yabs = Fraction(0)
        for r in range(m):
            for s in range(W + 1):
                kap = Fraction((-1) ** (m - 1 - r + s) * binom(m - 1, r), factorial(m - 1)) / x ** (m - 1) \
                    * sum(Fraction(binom(l, s), factorial(l)) / x ** l for l in range(s, W + 1))
                y += kap * Z[(r, s)]
                yabs += abs(kap * Z[(r, s)])
        assert y == peval(target, x), (B, w, x)
        print(f"B={B} w={w} x={x}: sum kappa Z = Q(m-1,0) = soft packing sum (exact); "
              f"cancellation sum|kappa Z| / Q(m-1,0) = {float(yabs / y):.3e}; exact maps: {nexact}")


def main():
    xs = (Fraction(1), Fraction(2), Fraction(1, 3), Fraction(27, 10))
    run((7, 7), (2, 2, 3, 2, 2, 3), xs)
    run((6, 6, 6), (2,) * 9, xs)
    run((5, 4), (2, 3, 4), xs)
    run((9,), (3, 3, 3), xs)
    print("TEST (g) PASSED")


if __name__ == '__main__':
    main()
