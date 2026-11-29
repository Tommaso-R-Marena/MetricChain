#!/usr/bin/env python3
"""
Referee A, test (d2): Proposition 4.2 on systems of the SHAPE used by the reduction (k = 3m items,
three items per bin in the exact packings, all bins equal) and on other systems too large for the
enumeration of all matchings.

Method (different from the brute force of test (d) and from the proof of Proposition 4.2):
a transfer computation that scans the template from left to right and builds every set of
template-item pairs satisfying (C1) and (C2) (= every core structure, by Lemma 3.2 which test (b)
checks by brute force), keeping the full statistics (|S0|, b(S0), a(S0)) of section 3.3:

  state  = (set of items already used, last used item U, last used position u of U,
            number c of separators passed since the last pair of U, b so far, a so far)
  at an A of the template: skip | pair with (U, u'), u' < u  [antiparallel, (C1)] |
                           pair with (V, v), V unused        [U is closed for ever, (C2)]
  at a separator: c += 1 (or b += 1 if no item is open)
  a separator is NOT free iff the open item gets a further pair after it;
  free T's of an item: the w_U - (first used u) bases above its first pair, the (last used u) - 1
  bases below its last pair; all bases of unused items.

The transfer computation is first validated against the brute-force core tables (all (b, a)
classes, exact polynomials) of every system in the cache, then used for the large systems.
"""
import sys
import time
from itertools import product
from math import factorial
from bf import padd, pmul, ptrim, binom
from zcache import core_table, _load


def transfer_table(B, w, only_saturated=False):
    """dict {(b, a): polynomial in x} over all sets of pairs satisfying (C1), (C2).
    only_saturated=True: partial structures that can no longer end with b = m-1 and a = 0 are
    dropped (a never decreases; a separator once non-free stays non-free), so only the entry
    (m-1, 0) of the result is meaningful."""
    k = len(w)
    template = []
    for i, bsz in enumerate(B):
        template += ['A'] * bsz
        if i < len(B) - 1:
            template.append('G')
    # state: (mask, U, u, c, b, a) -> poly ; U = -1 if no item used yet
    states = {(0, -1, 0, 0, 0, 0): [1]}
    for ch in template:
        new = {}

        def add(key, poly):
            if key in new:
                new[key] = padd(new[key], poly)
            else:
                new[key] = poly

        for (mask, U, u, c, b, a), poly in states.items():
            if ch == 'G':
                if U < 0:
                    add((mask, U, u, c, b + 1, a), poly)
                else:
                    add((mask, U, u, c + 1, b, a), poly)
                continue
            # skip this A
            add((mask, U, u, c, b, a), poly)
            shifted = [0] + poly
            # continue the open item with a smaller position (the c separators passed are not free)
            if U >= 0 and not (only_saturated and c > 0):
                for u2 in range(1, u):
                    add((mask, U, u2, 0, b, a), shifted)
            # start a new item
            for V in range(k):
                if mask >> V & 1:
                    continue
                b2, a2 = b, a
                if U >= 0:
                    b2 += c                 # separators after the last pair of U are free
                    a2 += u - 1             # bases of U below its last pair are free
                if only_saturated and a2 > 0:
                    continue
                for v in range(1, w[V] + 1):
                    a3 = a2 + (w[V] - v)
                    if only_saturated and a3 > 0:
                        continue
                    add((mask | (1 << V), V, v, 0, b2, a3), shifted)
        states = new
    out = {}
    for (mask, U, u, c, b, a), poly in states.items():
        if U >= 0:
            b += c
            a += u - 1
        for V in range(k):
            if not mask >> V & 1:
                a += w[V]
        out[(b, a)] = padd(out.get((b, a), []), poly)
    return {key: ptrim(p) for key, p in out.items() if ptrim(p)}


def Psi_closed(a, r, N):
    if N < 0:
        return []
    return ptrim([binom(a, i) * binom(N + 2 * r, 2 * r + i) for i in range(a + 1)])


def rhs_42(B, w):
    m, k = len(B), len(w)
    total = []
    exact = 0
    for beta in product(range(m), repeat=k):
        term = [1]
        is_exact = True
        for b in range(m):
            items = [w[i] for i in range(k) if beta[i] == b]
            rb, Wb = len(items), sum(items)
            if Wb != B[b]:
                is_exact = False
            ps = Psi_closed(Wb - 2 * rb, rb, B[b] - 2 * rb)
            if not ps:
                term = []
                break
            term = pmul(term, pmul([0] * (2 * rb) + [factorial(rb)], ps))
        exact += is_exact
        if term:
            total = padd(total, term)
    return ptrim(total), exact


def main():
    # 1. validation against brute force
    cache = _load()
    nval = 0
    for key in sorted(cache):
        if not key.startswith('Core|'):
            continue
        _, Bs, ws = key.split('|')
        B, w = eval(Bs), eval(ws)
        bf_tab, _, _ = core_table(B, w)
        bf_tab = {kk: ptrim(v) for kk, v in bf_tab.items()}
        if transfer_table(B, w) != bf_tab:
            print("TRANSFER COMPUTATION DISAGREES WITH BRUTE FORCE", B, w)
            sys.exit(1)
        if transfer_table(B, w, True).get((len(B) - 1, 0), []) != bf_tab.get((len(B) - 1, 0), []):
            print("PRUNED TRANSFER COMPUTATION DISAGREES WITH BRUTE FORCE", B, w)
            sys.exit(1)
        nval += 1
    print(f"transfer computation == brute force (all (b,a) classes) on the {nval} cached systems")
    # 2. large systems
    cases = [
        ((7, 7), (2, 2, 3, 2, 2, 3), "setting 5.4 with m=2, B0=7"),
        ((7, 7), (4, 4, 6, 4, 4, 6), "items longer: no bin can take three, exact impossible"),
        ((14, 14), (4, 4, 6, 4, 4, 6), "setting 5.4 scaled by j=2"),
        ((6, 6, 6), (2,) * 9, "m=3, k=9, B0=6"),
        ((11, 11, 11), (3, 4, 4, 3, 4, 4, 3, 4, 4), "setting 5.4 with m=3, B0=11"),
        ((10, 7, 12), (3, 4, 4, 3, 5, 3, 3, 2, 2), "m=3, different bins, k=9"),
        ((5, 9, 4, 6), (2, 3, 4, 2, 5, 2, 3), "m=4, different bins, k=7"),
        ((21,), (7, 6, 8), "m=1, one exact triple"),
        ((13, 13), (5, 4, 4, 5, 4, 4), "setting 5.4 with m=2, B0=13"),
    ]
    for B, w, comment in cases:
        t0 = time.time()
        tab = transfer_table(B, w, only_saturated=True)
        m = len(B)
        lhs = tab.get((m - 1, 0), [])
        rhs, nexact = rhs_42(B, w)
        ok = lhs == rhs
        print(f"B={B} w={w} [{comment}]: exact maps: {nexact}; "
              f"Q(m-1,0) counts {sum(lhs)} structures, degree {len(lhs) - 1}; {'OK' if ok else 'MISMATCH'} "
              f"[{time.time() - t0:.1f}s]")
        if not ok:
            print("PROPOSITION 4.2 FAILS", B, w)
            print(lhs)
            print(rhs)
            sys.exit(1)
    print("TEST (d2) PASSED")


if __name__ == '__main__':
    main()
