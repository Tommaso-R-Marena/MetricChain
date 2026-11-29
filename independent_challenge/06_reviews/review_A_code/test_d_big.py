#!/usr/bin/env python3
"""
Referee A, test (d-big): Proposition 4.2 by brute force on two larger systems (17.6 million
matchings each; about 5-8 minutes each).  No cache is used.

  python3 test_d_big.py 0     # B = (6, 3), w = (2, 2, 2, 3): a bin that takes three items exactly
  python3 test_d_big.py 1     # B = (3, 3, 3), w = (3, 3, 3): three bins (also in the authors' list)

LHS: all structures of the probe-free system are enumerated, unpseudoknottedness is decided by
exhaustive search over strand orders, b and a are evaluated literally from section 3.3.
RHS: the formula of Proposition 4.2 (Psi from its power-series definition).
"""
import sys
import time
from bf import base_list, all_structures, unpk_search, walled, core_b_a, ptrim
from test_d_prop42 import rhs_42

CASES = [((6, 3), (2, 2, 2, 3)), ((3, 3, 3), (3, 3, 3))]


def main():
    B, w = CASES[int(sys.argv[1])]
    t0 = time.time()
    system = walled(B, w, 0, 0)
    bl = base_list(system)
    m = len(B)
    tot = ncore = 0
    Q = []
    for S in all_structures(system):
        tot += 1
        if unpk_search(system, bl, S):
            ncore += 1
            b, a = core_b_a(B, w, bl, S)
            if b == m - 1 and a == 0:
                while len(Q) <= len(S):
                    Q.append(0)
                Q[len(S)] += 1
    rhs, nonzero, nmaps = rhs_42(B, w)
    ok = ptrim(Q) == rhs
    print(f"B={B} w={w}: {tot} structures, {ncore} core structures; Q(m-1,0) = {ptrim(Q)}; formula = {rhs}; "
          f"{nonzero}/{nmaps} maps with non-zero weight; {'OK' if ok else 'MISMATCH'} [{time.time() - t0:.0f}s]")
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
