#!/usr/bin/env python3
"""
Referee A, test (c2): the pipeline  brute-force Z(r, s)  ->  Lemma 3.5  ->  Proposition 4.2
for a bin that takes THREE items (the shape of the exact packings of the reduction), using only
the systems WITH probes (no use of the definitions of free separators / free T's, no use of
Lemma 3.2).

  B = (6,),   w = (2, 2, 2):  m = 1, W = 6, systems with s = 0..6 A-probes (up to 10 strands,
                              about 3.0 million structures in total)
  B = (3, 4), w = (2, 2, 2):  m = 2, W = 6, r = 0..1, s = 0..6 (up to 11 strands, about 7 million
                              structures in total)        [only with the argument "all"]

Expected by Proposition 4.2:  Q(0,0) = 3! x^6 Psi(0,3;0) = 6 x^6  for the first system.
"""
import sys
from fractions import Fraction
from bf import ptrim
from zcache import Zbf
from test_c_prop34_lemma35 import kappa, lmul_poly, ladd, lclean
from test_d_prop42 import rhs_42


def run(B, w):
    m, W = len(B), sum(w)
    Y = {}
    nstruct = 0
    for r in range(m):
        for s in range(W + 1):
            Z = Zbf(B, w, r, s)
            Y = ladd(Y, lmul_poly(kappa(m, W, r, s), Z))
    Y = lclean(Y)
    assert all(e >= 0 for e in Y), Y
    lhs = ptrim([Y.get(e, 0) for e in range(max(Y, default=-1) + 1)])
    rhs, nonzero, nmaps = rhs_42(B, w)
    ok = [Fraction(c) for c in rhs] == lhs
    print(f"B={B} w={w}: sum_(r,s) kappa Z_bruteforce(r,s) = {[int(c) for c in lhs]}; "
          f"formula of Proposition 4.2 = {rhs}; {'OK' if ok else 'MISMATCH'}")
    if not ok:
        sys.exit(1)


def main():
    run((6,), (2, 2, 2))
    if len(sys.argv) > 1 and sys.argv[1] == 'all':
        run((3, 4), (2, 2, 2))
    print("TEST (c2) PASSED")


if __name__ == '__main__':
    main()
