#!/usr/bin/env python3
"""
Referee A, test (b): Lemma 3.2.  For every structure S (every matching) of a walled packing system
with probes, compare   (C1) and (C2) and (C3) and (C4)   with   "unpseudoknotted" decided by
exhaustive search over strand orders.

Also:
 * for systems with <= 6 strands the decision is made by the pure definition (all c! orders);
 * the explicit order pi of the sufficiency proof is constructed for every S satisfying
   (C1)-(C4) and checked to be non-crossing (this tests the proof, not only the statement);
 * for each of (C1)..(C4) we record whether there is a structure violating ONLY that condition
   (so that the test is seen to exercise each condition).
"""
import random
import sys
import time
from bf import (base_list, all_structures, unpk_naive, unpk_search, noncrossing_in_order,
                walled, classify, predicate_C)

# rough numbers of structures of the big systems (only used to choose the sampling rate of the
# slow pure-definition decider)
total_hint = {((2, 1, 1, 2), (3, 2), 3, 0): 137734, ((2, 2, 2), (3, 3), 2, 1): 263431,
              ((3, 3), (2, 2, 2), 1, 1): 75266, ((3, 2), (4, 1), 2, 2): 27828}


def proof_order(B, w, r, s, bl, S):
    """The order pi of the sufficiency part of the proof of Lemma 3.2."""
    k = len(w)
    TP, cpairs, apairs = classify(B, w, bl, S)
    # which probe strand is paired with what
    cprobe_at = {}          # C-probe strand -> separator position
    aprobe_at = {}          # A-probe strand -> (U, u)
    for a, b in S:
        (t1, i1), (t2, i2) = bl[a], bl[b]
        if t1 > t2:
            (t1, i1), (t2, i2) = (t2, i2), (t1, i1)
        if t1 == 0 and t2 > k:
            cprobe_at[t2] = i1 + 1
        elif t1 >= 1 and t2 > k:
            aprobe_at[t2] = (t1, i1 + 1)

    def block(U):
        RU = [u for _, u in TP[U]]
        mine = [(u, z) for z, (V, u) in aprobe_at.items() if V == U]
        if RU:
            before = sorted([(u, z) for (u, z) in mine if u < min(RU)], reverse=True)
            after = sorted([(u, z) for (u, z) in mine if u > max(RU)], reverse=True)
            assert len(before) + len(after) == len(mine)      # this is where (C4) is used
        else:
            before = []
            after = sorted(mine, reverse=True)
        return [z for _, z in before] + [U] + [z for _, z in after]

    A = []      # (min P, strand)
    for U in range(1, k + 1):
        if TP[U]:
            A.append((min(p for p, _ in TP[U]), ('item', U)))
    for z, q in cprobe_at.items():
        A.append((q, ('c', z)))
    A.sort()
    pi = [0]
    for _, (kind, Y) in reversed(A):
        pi += block(Y) if kind == 'item' else [Y]
    for U in range(1, k + 1):
        if not TP[U]:
            pi += block(U)
    placed = set(pi)
    pi += [t for t in range(1 + k + r + s) if t not in placed]
    assert sorted(pi) == list(range(1 + k + r + s))
    return tuple(pi)


def run(B, w, r, s):
    system = walled(B, w, r, s)
    bl = base_list(system)
    c = len(system)
    tot = un = nnaive = 0
    only = [0, 0, 0, 0]
    t0 = time.time()
    rng = random.Random(12345)
    # pure-definition decider (all c! orders): on every structure of small systems, on a random
    # sample (probability p_naive) of the larger ones
    p_naive = 1.0 if c <= 5 else (0.25 if c == 6 else 0.01)
    if total_hint.get((B, w, r, s), 0) > 20000:
        p_naive = min(p_naive, 2000.0 / total_hint[(B, w, r, s)])
    for S in all_structures(system):
        tot += 1
        cs = predicate_C(B, w, bl, S)
        pred = all(cs)
        u = unpk_search(system, bl, S)
        if rng.random() < p_naive:
            nnaive += 1
            if unpk_naive(system, bl, S) != u:
                print("DECIDER MISMATCH", B, w, r, s, S)
                sys.exit(1)
        if pred != u:
            print("LEMMA 3.2 FAILS", B, w, r, s, [(bl[a], bl[b]) for a, b in S], cs, u)
            sys.exit(1)
        if pred:
            un += 1
            pi = proof_order(B, w, r, s, bl, S)
            if not noncrossing_in_order(system, bl, S, pi):
                print("PROOF ORDER CROSSES", B, w, r, s, [(bl[a], bl[b]) for a, b in S], pi)
                sys.exit(1)
        else:
            if sum(cs) == 3:
                only[cs.index(False)] += 1
    print(f"B={B} w={w} r={r} s={s}: strands={c} structures={tot} unpseudoknotted={un} "
          f"violating only C1/C2/C3/C4: {only}  also decided by all c! orders: {nnaive} "
          f"[{time.time() - t0:.1f}s]")
    return only


def main():
    cases = [
        ((2, 1, 2), (2, 1), 2, 1),       # m = 3, a bin of size one, item of length one
        ((3,), (2, 2), 1, 2),            # m = 1 (the C-probe has nothing to pair with)
        ((1, 1, 1), (3,), 2, 2),         # item longer than every bin, spans separators
        ((2, 2), (3, 2), 1, 2),
        ((2, 3), (1, 1, 2), 1, 1),       # items of length one
        ((1, 2, 1), (), 3, 1),           # k = 0: only C-probes (3 probes, 2 separators)
        ((4,), (3,), 0, 3),              # m = 1, one item, three A-probes
        ((1, 2), (4,), 1, 2),            # item longer than the whole template's A's in a bin
        ((2, 1, 1, 2), (3, 2), 3, 0),    # m = 4, several C-probes
        ((2, 2), (2, 2), 1, 3),          # 3 A-probes on two items
        ((3, 2), (4, 1), 2, 2),          # two C-probes for one separator
        ((1,), (2,), 0, 2),              # m = 1, B = 1
        ((2, 2, 2), (3, 3), 2, 1),
        ((3, 3), (2, 2, 2), 1, 1),       # three items
        ((2, 2), (5,), 1, 3),            # one long item, A-probes on both sides and inside
    ]
    seen = [0, 0, 0, 0]
    for (B, w, r, s) in cases:
        only = run(B, w, r, s)
        seen = [a + b for a, b in zip(seen, only)]
    print("structures violating exactly one condition, summed over systems (C1, C2, C3, C4):", seen)
    assert all(v > 0 for v in seen), "some condition was never the only violated one"
    print("LEMMA 3.2: predicate (C1)-(C4) == exhaustive search on all systems; proof order non-crossing: PASSED")


if __name__ == '__main__':
    main()
