#!/usr/bin/env python3
"""
Referee A, test (a): definitions, Lemma 2.1 (rotation), Lemma 2.2 (walls), and validation of the
two deciders against each other, on GENERIC systems (strands over ACGT, so pairs inside a strand
and pairs with both ends in the first strand occur) and on some walled systems.

Checks, for every structure S of every system:
 (R)  for every order pi: S is pi-non-crossing  <=>  S is pi'-non-crossing, pi' = rotation of pi
 (R') unpseudoknotted (all c! orders)  <=>  non-crossing for some order beginning with strand t,
      for every t
 (D)  unpk_naive == unpk_search
 (W)  if S contains a wall pattern (X, i1 < i2 < i3; i1, i3 paired into Y; i2 paired into Z;
      X, Y, Z pairwise different) then S is not unpseudoknotted
 (W-) [sanity of the hypothesis] the statement obtained by dropping "Y != Z ... pairwise different"
      or by allowing Z = X is reported if it would be false (it should be: counterexamples exist).
"""
import random
import sys
from itertools import permutations
from bf import (base_list, all_structures, noncrossing_in_order, unpk_naive, unpk_search, walled)


def wall_pattern(bl, S, require_distinct=True):
    partner = {}
    for a, b in S:
        partner[a] = b
        partner[b] = a
    # group bases by strand
    by = {}
    for g, (t, i) in enumerate(bl):
        by.setdefault(t, []).append(g)
    for X, gs in by.items():
        paired = [(bl[g][1], bl[partner[g]][0]) for g in gs if g in partner]   # (index in X, strand of partner)
        paired.sort()
        n = len(paired)
        for a in range(n):
            for b in range(a + 1, n):
                for c in range(b + 1, n):
                    Y1, Z, Y3 = paired[a][1], paired[b][1], paired[c][1]
                    if Y1 == Y3:
                        if require_distinct:
                            if Y1 != X and Z != X and Z != Y1:
                                return True
                        else:
                            if Z != Y1:
                                return True
    return False


def run_system(system, stats):
    bl = base_list(system)
    c = len(system)
    perms = list(permutations(range(c)))
    for S in all_structures(system):
        flags = {pi: noncrossing_in_order(system, bl, S, pi) for pi in perms}
        # (R)
        for pi in perms:
            pi2 = pi[1:] + pi[:1]
            if flags[pi] != flags[pi2]:
                print("ROTATION FAILS", system, S, pi)
                sys.exit(1)
        un = any(flags.values())
        # (R')
        for t in range(c):
            if un != any(v for pi, v in flags.items() if pi[0] == t):
                print("ROTATION' FAILS", system, S, t)
                sys.exit(1)
        # (D)
        if un != unpk_naive(system, bl, S) or un != unpk_search(system, bl, S):
            print("DECIDER MISMATCH", system, S)
            sys.exit(1)
        stats['structures'] += 1
        stats['unpk'] += un
        # (W)
        if wall_pattern(bl, S, True):
            stats['wall'] += 1
            if un:
                print("WALL LEMMA FAILS", system, S)
                sys.exit(1)
        elif wall_pattern(bl, S, False):
            stats['wall_weak'] += 1
            if un:
                stats['wall_weak_unpk'] += 1
                if stats['example_weak'] is None:
                    stats['example_weak'] = (list(system), [(bl[a], bl[b]) for a, b in S])


def main():
    random.seed(20261129)
    stats = dict(structures=0, unpk=0, wall=0, wall_weak=0, wall_weak_unpk=0, example_weak=None)
    systems = []
    # random generic systems: 3..5 strands, lengths 1..4, at most ~11 bases
    while len(systems) < 220:
        c = random.choice([3, 3, 4, 4, 5])
        maxlen = {3: 4, 4: 3, 5: 2}[c]
        sysm = [''.join(random.choice('ACGT') for _ in range(random.randint(1, maxlen))) for _ in range(c)]
        if sum(len(s) for s in sysm) <= 11:
            systems.append(sysm)
    # A/T-only systems make many pairs (more wall patterns)
    for _ in range(80):
        c = random.choice([3, 4, 4, 5])
        maxlen = {3: 4, 4: 3, 5: 2}[c]
        sysm = [''.join(random.choice('AT') for _ in range(random.randint(1, maxlen))) for _ in range(c)]
        systems.append(sysm)
    # hand-made systems with internal pairs in the first strand
    systems += [['ATAT', 'TA', 'AT'], ['AATT', 'TT', 'A', 'A'], ['ACGT', 'ACGT', 'T'], ['TATA', 'AT', 'TA', 'A'],
                ['GCAT', 'ATG', 'C', 'TA'], ['AAA', 'TT', 'T', 'T'], ['ATT', 'AAT', 'TA']]
    # some walled systems (<= 6 strands)
    systems += [walled((2, 1), (2, 1), 1, 1), walled((1, 1, 1), (3,), 2, 1), walled((3,), (2, 2), 0, 2),
                walled((2, 2), (1, 2), 1, 2), walled((1, 2, 1), (), 3, 0)]
    # a few generic systems with 6 strands (720 orders each)
    n6 = 0
    while n6 < 14:
        sysm = [''.join(random.choice('AT' if n6 % 2 else 'ACGT') for _ in range(random.randint(1, 2))) for _ in range(6)]
        if sum(len(s) for s in sysm) <= 9:
            systems.append(sysm)
            n6 += 1
    for sysm in systems:
        run_system(sysm, stats)
    print("systems:", len(systems), " max number of strands:", max(len(s) for s in systems))
    print("structures checked:", stats['structures'], " unpseudoknotted:", stats['unpk'])
    print("structures with a wall pattern (X,Y,Z pairwise different):", stats['wall'], "-> all pseudoknotted: OK")
    print("structures with only a degenerate wall pattern (Z = X or Y = X allowed):", stats['wall_weak'],
          " of which unpseudoknotted:", stats['wall_weak_unpk'])
    print("  example (shows 'pairwise different' is needed):", stats['example_weak'])
    print("ALL CHECKS (R), (R'), (D), (W) PASSED")


if __name__ == '__main__':
    main()
