#!/usr/bin/env python3
"""
Referee A: comparison of the referee's brute force with numbers PRINTED in the authors' stored
outputs (05_computation/check_probes.out, check_lemma_C.out, check_soft_packing.out), copied here by
hand.  Written and run only after the referee's own tests (a)-(f) had passed.  No file of
05_computation is imported or read.

The authors enumerate, for every circular order of the strands, the non-crossing matchings; the
referee enumerates all matchings and searches for an order.  The authors' "saturated" polynomial
Y is defined through exposure (faces of the polymer graph with a nick); the referee's Q(m-1, 0)
through the definitions of section 3.3 of Part I.
"""
import sys
from zcache import Zbf, core_table
from bf import ptrim

ok = True

# partition polynomials of walled systems, check_probes.out
for B, w, r, s, exp in [
    ((2, 2), (2, 2), 1, 0, [1, 17, 76, 84, 18, 2]),
    ((2, 2), (2, 2), 0, 2, [1, 24, 168, 368, 186]),
    ((2, 2), (2, 2), 1, 2, [1, 25, 192, 528, 506, 138]),
    ((2, 2, 2), (2, 1), 2, 1, [1, 25, 197, 569, 562, 150]),
]:
    Z = Zbf(B, w, r, s)
    good = Z == exp
    ok &= good
    print("OK  " if good else "DIFF", "Z", B, w, "r =", r, "s =", s, Z)

# numbers of unpseudoknotted structures, check_lemma_C.out
for B, w, r, s, exp in [
    ((2, 2), (2, 2), 1, 1, 574), ((3,), (2, 2), 0, 2, 411), ((2, 1), (3,), 1, 2, 181),
    ((2, 2), (3, 1), 1, 1, 488), ((1, 1, 1), (2, 1), 2, 1, 405), ((3, 2), (2, 2), 1, 2, 2266),
    ((2, 2), (2, 2), 2, 0, 285), ((4,), (3,), 0, 3, 248),
]:
    n = sum(Zbf(B, w, r, s))
    good = n == exp
    ok &= good
    print("OK  " if good else "DIFF", "unpseudoknotted", B, w, "r =", r, "s =", s, n)

# (number of core structures, saturated polynomial), check_soft_packing.out, check (S)
# ((3,3,3; 3,3,3): 233638 core structures, [0,0,0,0,0,0,162,162,54,6] -- see test_d_big.py 1)
for B, w, exp, ncore in [
    ((2, 2), (2, 2), [0, 0, 0, 0, 2], 111),
    ((3, 3), (2, 1, 3), [0, 0, 0, 0, 0, 24, 4], 2875),
    ((3, 3), (3, 3), [0, 0, 0, 0, 18, 12, 2], 1681),
    ((2, 3), (2, 3), [0, 0, 0, 0, 6, 1], 428),
    ((4, 2), (3, 3), [0, 0, 0, 0, 14, 8], 1681),
    ((2, 2, 2), (2, 2, 2), [0, 0, 0, 0, 0, 0, 6], 3274),
]:
    Q, nstruct, nc = core_table(B, w)
    q = ptrim(Q.get((len(B) - 1, 0), []))
    good = (q == exp and nc == ncore)
    ok &= good
    print("OK  " if good else "DIFF", "Q(m-1,0)", B, w, q, "core structures:", nc)

print("ALL IDENTICAL TO THE AUTHORS' PRINTED NUMBERS" if ok else "SOME NUMBER DIFFERS")
sys.exit(0 if ok else 1)
