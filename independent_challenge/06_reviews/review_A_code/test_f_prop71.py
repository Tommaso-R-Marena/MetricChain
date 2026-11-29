#!/usr/bin/env python3
"""
Referee A, test (f): Proposition 7.1.  In S(B; sigma; m-1, 0) with sum sigma = sum B, the number of
unpseudoknotted structures with every base paired (= sum B + m - 1 pairs) equals
        (m-1)! * sum_{beta exact} prod_b r_b(beta)! .
LHS: brute force over all structures (coefficient of x^(sum B + m - 1) of Z).
"""
import sys
from itertools import product
from math import factorial
from zcache import Zbf


def formula(B, sig):
    m, k = len(B), len(sig)
    tot = 0
    for beta in product(range(m), repeat=k):
        ok = True
        term = 1
        for b in range(m):
            items = [sig[i] for i in range(k) if beta[i] == b]
            if sum(items) != B[b]:
                ok = False
                break
            term *= factorial(len(items))
        if ok:
            tot += term
    return factorial(m - 1) * tot


def main():
    cases = [
        ((2, 3), (2, 3)),
        ((3, 3), (1, 2, 3)),
        ((2, 2, 2), (2, 2, 2)),
        ((4, 2), (2, 2, 2)),
        ((3, 2, 1), (1, 1, 2, 2)),
        ((4,), (1, 3)),
        ((2, 2), (1, 3)),          # no exact packing
        ((2, 2), (4,)),            # one item as long as the template's A's: cannot bridge a walled separator
        ((1, 1, 1, 1), (1, 1, 2)),
        ((3, 1, 2), (3, 1, 1, 1)),
        ((2, 2, 2), (3, 3)),       # no exact packing
        ((5, 2), (2, 2, 3)),
    ]
    for B, sig in cases:
        assert sum(B) == sum(sig)
        m = len(B)
        N = Zbf(B, sig, m - 1, 0)
        top = sum(B) + m - 1
        lhs = N[top] if top < len(N) else 0
        rhs = formula(B, sig)
        print(f"B={B} sigma={sig}: fully paired unpseudoknotted structures = {lhs}; formula = {rhs}; "
              f"{'OK' if lhs == rhs else 'MISMATCH'}")
        if lhs != rhs:
            sys.exit(1)
    print("PROPOSITION 7.1: PASSED")


if __name__ == '__main__':
    main()
