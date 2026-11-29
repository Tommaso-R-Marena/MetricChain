#!/usr/bin/env python3
"""
Referee A, test (e): Lemma 6.1 (perfect matchings -> exact packings).

For every bipartite graph with n <= 3 and minimum degree >= 1 (1 + 7 + 265 graphs), and for some
graphs with n = 4, 5:
 (a) the 3m sizes are positive integers, B0/4 < size < B0/2 strictly, size <= 12 D, sum = m B0;
 (b1) ALL subsets of items of total size B0 are enumerated (no assumption on their cardinality;
      depth-first search pruned only by "partial sum > B0") and compared with the list of triples
      {u_e, item of x_i, item of y_j}, e = x_i y_j, both actual or both dummy;
 (b2) the number of maps beta: items -> m labelled bins with every bin of total exactly B0 is
      computed (i) literally, by assigning item after item (pruned when a bin overflows), for
      m <= 4, and (ii) as m! * (number of partitions of the item set into subsets of total B0)
      for all graphs, and compared with pm(G) * m! * prod_v (deg(v) - 1)!;
      pm(G) is computed by brute force over permutations.
"""
import random
import sys
from itertools import permutations, product
from math import factorial


def build(n, edges):
    R = n + 13
    D = 2 * n * R * (R + 1)
    B0 = 30 * D + 7
    degx = {i: 0 for i in range(1, n + 1)}
    degy = {j: 0 for j in range(1, n + 1)}
    for (i, j) in edges:
        degx[i] += 1
        degy[j] += 1
    items = []
    for (i, j) in edges:
        items.append((10 * D - i * R - j * R * R + 4, ('e', i, j)))
    for i in range(1, n + 1):
        items.append((10 * D + i * R + 1, ('x', i, 'actual', 0)))
        for t in range(degx[i] - 1):
            items.append((11 * D + i * R + 1, ('x', i, 'dummy', t)))
    for j in range(1, n + 1):
        items.append((10 * D + j * R * R + 2, ('y', j, 'actual', 0)))
        for t in range(degy[j] - 1):
            items.append((9 * D + j * R * R + 2, ('y', j, 'dummy', t)))
    return items, B0, D, R, degx, degy


def pm_count(n, edges):
    E = set(edges)
    return sum(1 for p in permutations(range(1, n + 1)) if all((i, p[i - 1]) in E for i in range(1, n + 1)))


def exact_subsets(sizes, B0):
    """All subsets (as tuples of indices) of total exactly B0; pruning only on the partial sum."""
    out = []
    n = len(sizes)

    def rec(start, chosen, tot):
        if tot == B0:
            out.append(tuple(chosen))
            # sizes are positive, so no superset can also have total B0
            return
        for i in range(start, n):
            if tot + sizes[i] <= B0:
                chosen.append(i)
                rec(i + 1, chosen, tot + sizes[i])
                chosen.pop()

    rec(0, [], 0)
    return out


def count_partitions(nitems, subsets):
    """Number of partitions of {0..nitems-1} into members of `subsets`."""
    by_first = {}
    for sub in subsets:
        by_first.setdefault(min(sub), []).append(sub)
    used = [False] * nitems

    def rec():
        i = 0
        while i < nitems and used[i]:
            i += 1
        if i == nitems:
            return 1
        tot = 0
        for sub in by_first.get(i, []):
            if all(not used[j] for j in sub):
                for j in sub:
                    used[j] = True
                tot += rec()
                for j in sub:
                    used[j] = False
        return tot

    return rec()


def count_maps_literal(sizes, m, B0):
    """Number of maps beta: items -> [m] with all bin totals == B0, by direct assignment."""
    load = [0] * m
    n = len(sizes)

    def rec(i):
        if i == n:
            return 1 if all(l == B0 for l in load) else 0
        tot = 0
        for b in range(m):
            if load[b] + sizes[i] <= B0:
                load[b] += sizes[i]
                tot += rec(i + 1)
                load[b] -= sizes[i]
        return tot

    return rec(0)


def check_graph(n, edges, literal_limit=4, stats=None):
    m = len(edges)
    items, B0, D, R, degx, degy = build(n, edges)
    sizes = [s for s, _ in items]
    labels = [l for _, l in items]
    # (a)
    assert len(items) == 3 * m
    assert all(isinstance(s, int) and s > 0 for s in sizes)
    assert all(4 * s > B0 and 2 * s < B0 for s in sizes), "not strictly between B0/4 and B0/2"
    assert all(s <= 12 * D for s in sizes)
    assert sum(sizes) == m * B0
    assert D % R == 0 and R >= 14
    # (b1)
    subs = exact_subsets(sizes, B0)
    predicted = set()
    for a, la in enumerate(labels):
        if la[0] != 'e':
            continue
        _, i, j = la
        for b, lb in enumerate(labels):
            if lb[0] == 'x' and lb[1] == i:
                for c, lc in enumerate(labels):
                    if lc[0] == 'y' and lc[1] == j and lb[2] == lc[2]:
                        predicted.add(tuple(sorted((a, b, c))))
    if set(tuple(sorted(sb)) for sb in subs) != predicted:
        print("LEMMA 6.1 (b): exact subsets differ from the predicted triples", n, edges)
        sys.exit(1)
    # (b2)
    pm = pm_count(n, edges)
    pred = pm * factorial(m)
    for v in list(degx.values()) + list(degy.values()):
        pred *= factorial(v - 1)
    parts = count_partitions(len(items), subs)
    if parts * factorial(m) != pred:
        print("LEMMA 6.1 (b): count mismatch", n, edges, parts * factorial(m), pred)
        sys.exit(1)
    lit = None
    if m <= literal_limit:
        lit = count_maps_literal(sizes, m, B0)
        if lit != pred:
            print("LEMMA 6.1 (b): literal count mismatch", n, edges, lit, pred)
            sys.exit(1)
    if stats is not None:
        stats['graphs'] += 1
        stats['with_pm'] += (pm > 0)
        stats['literal'] += (lit is not None)
        stats['max_m'] = max(stats['max_m'], m)
        stats['max_pm'] = max(stats['max_pm'], pm)
    return pm, pred, len(subs)


def main():
    stats = dict(graphs=0, with_pm=0, literal=0, max_m=0, max_pm=0)
    # all graphs with n <= 3, minimum degree >= 1
    for n in (1, 2, 3):
        cells = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
        cnt = 0
        n4 = 0
        for mask in range(1, 1 << len(cells)):
            edges = [cells[t] for t in range(len(cells)) if mask >> t & 1]
            if len({i for i, _ in edges}) == n and len({j for _, j in edges}) == n:
                # literal count of the maps for all graphs with m <= 4
                lim = 3
                if len(edges) == 4 and n4 < 10**9:
                    lim = 4
                    n4 += 1
                check_graph(n, edges, literal_limit=lim, stats=stats)
                cnt += 1
        print(f"n = {n}: all {cnt} bipartite graphs with minimum degree >= 1 checked")
    # n = 4, 5: selected and random graphs
    rng = random.Random(61)
    special = [
        (4, [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 1)]),                  # 8-cycle, pm = 2
        (4, [(i, j) for i in range(1, 5) for j in range(1, 5) if i != j]),                      # K44 minus a matching, pm = 9
        (4, [(1, 1), (2, 1), (3, 1), (4, 1), (1, 2), (1, 3), (1, 4)]),                          # double star, pm = 0
        (4, [(1, 1), (2, 2), (3, 3), (4, 4)]),                                                  # perfect matching only
        (5, [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5), (5, 5), (5, 1)]),  # 10-cycle
        (5, [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (1, 5), (2, 4), (3, 1)]),
        (6, [(1, 1), (2, 2), (3, 3), (4, 4), (5, 5), (6, 6), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 1)]),  # 12-cycle
    ]
    for n, edges in special:
        pm, pred, nsub = check_graph(n, edges, stats=stats)
        print(f"n = {n}, m = {len(edges)}: pm = {pm}, exact maps = {pred}, exact subsets = {nsub}: OK")
    nrand = 0
    while nrand < 150:
        n = rng.choice([4, 4, 4, 5])
        cells = [(i, j) for i in range(1, n + 1) for j in range(1, n + 1)]
        mm = rng.randint(n, min(len(cells), 11))
        edges = sorted(rng.sample(cells, mm))
        if len({i for i, _ in edges}) == n and len({j for _, j in edges}) == n:
            check_graph(n, edges, stats=stats)
            nrand += 1
    print(f"random graphs with n in (4, 5), m <= 11: {nrand} checked")
    print("totals:", stats)
    print("LEMMA 6.1: PASSED")


if __name__ == '__main__':
    main()
