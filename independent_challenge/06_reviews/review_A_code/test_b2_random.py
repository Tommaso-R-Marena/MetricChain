#!/usr/bin/env python3
"""
Referee A, test (b2): Lemma 3.2 on RANDOM walled packing systems (random bins, items, numbers of
probes), every structure of every system: predicate (C1)-(C4) vs exhaustive search over strand
orders; the explicit order of the sufficiency proof is checked on every structure satisfying the
predicate.
"""
import random
import sys
import time
from bf import base_list, all_structures, unpk_search, noncrossing_in_order, walled, predicate_C, binom
from test_b_lemma32 import proof_order
from math import factorial


def n_structures(B, w, r, s):
    A = sum(B) + s
    T = sum(w)
    at = sum(binom(A, j) * binom(T, j) * factorial(j) for j in range(min(A, T) + 1))
    G = len(B) - 1
    cg = sum(binom(G, j) * binom(r, j) * factorial(j) for j in range(min(G, r) + 1))
    return at * cg


def main():
    rng = random.Random(3232)
    done = 0
    total = 0
    npred = 0
    t0 = time.time()
    shapes = set()
    while done < 250:
        m = rng.choice([1, 2, 2, 3, 3, 4])
        B = tuple(rng.randint(1, 3) for _ in range(m))
        k = rng.choice([0, 1, 1, 2, 2, 3])
        w = tuple(rng.randint(1, 4) for _ in range(k))
        r = rng.randint(0, 3)
        s = rng.randint(0, 3)
        if (B, w, r, s) in shapes:
            continue
        if n_structures(B, w, r, s) > 40000 or 1 + k + r + s > 9:
            continue
        shapes.add((B, w, r, s))
        system = walled(B, w, r, s)
        bl = base_list(system)
        for S in all_structures(system):
            total += 1
            pred = all(predicate_C(B, w, bl, S))
            u = unpk_search(system, bl, S)
            if pred != u:
                print("LEMMA 3.2 FAILS", B, w, r, s, [(bl[a], bl[b]) for a, b in S])
                sys.exit(1)
            npred += pred
            if pred and not noncrossing_in_order(system, bl, S, proof_order(B, w, r, s, bl, S)):
                print("PROOF ORDER CROSSES", B, w, r, s, [(bl[a], bl[b]) for a, b in S])
                sys.exit(1)
        done += 1
    print(f"{done} random walled systems, {total} structures ({npred} unpseudoknotted): predicate == exhaustive "
          f"search; proof order non-crossing whenever the predicate holds  [{time.time() - t0:.1f}s]")
    print("m values:", sorted({len(B) for (B, w, r, s) in shapes}), " k values:", sorted({len(w) for (B, w, r, s) in shapes}),
          " max strands:", max(1 + len(w) + r + s for (B, w, r, s) in shapes))
    print("TEST (b2) PASSED")


if __name__ == '__main__':
    main()
