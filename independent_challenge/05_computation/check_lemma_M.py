"""Exhaustive check of Lemma 6.1: from a bipartite graph to an exact-packing instance.

For small bipartite graphs it verifies
 (a) all sizes lie strictly between B0/4 and B0/2 and sum to m*B0;
 (b) the subsets of items with total size exactly B0 are exactly the intended triples
     (an edge item with an item of each endpoint, both 'actual' or both 'dummy');
 (c) the number of maps from the items to m labelled bins with all loads equal to B0
     equals  pm(G) * m! * prod_v (deg(v)-1)!.

Run:  python3 check_lemma_M.py
"""
import sys
from itertools import combinations, permutations, product
from math import factorial


def instance(n, edges):
    R = n + 13
    D = 2 * n * R * (R + 1)
    B0 = 30 * D + 7
    items = []   # (size, kind, data)
    degx = [0] * (n + 1)
    degy = [0] * (n + 1)
    for (i, j) in edges:
        degx[i] += 1
        degy[j] += 1
        items.append((10 * D - i * R - j * R * R + 4, "u", (i, j)))
    for i in range(1, n + 1):
        items.append((10 * D + i * R + 1, "x-actual", i))
        for _ in range(degx[i] - 1):
            items.append((11 * D + i * R + 1, "x-dummy", i))
    for j in range(1, n + 1):
        items.append((10 * D + j * R * R + 2, "y-actual", j))
        for _ in range(degy[j] - 1):
            items.append((9 * D + j * R * R + 2, "y-dummy", j))
    return items, B0, degx, degy


def perfect_matchings(n, edges):
    E = set(edges)
    return sum(1 for perm in permutations(range(1, n + 1)) if all((i, perm[i - 1]) in E for i in range(1, n + 1)))


def exact_maps(items, B0, m):
    """number of maps items -> m labelled bins with all loads B0, by exact-cover counting"""
    sizes = [s for s, _, _ in items]
    N = len(items)
    good_sets = []
    # by (a) only 3-subsets can have total B0; this is re-verified over ALL subsets of size <= 5
    for k in range(1, 6):
        for comb in combinations(range(N), k):
            if sum(sizes[i] for i in comb) == B0:
                good_sets.append(comb)
    # count partitions of the item set into good sets (unordered), then multiply by m!
    by_first = {}
    for g in good_sets:
        by_first.setdefault(g[0], []).append(g)

    def count(remaining):
        if not remaining:
            return 1
        first = min(remaining)
        tot = 0
        for g in by_first.get(first, []):
            if all(i in remaining for i in g):
                tot += count(remaining - set(g))
        return tot

    return count(frozenset(range(N))) * factorial(m), good_sets


def run():
    ok = True
    graphs = [
        (1, [(1, 1)]),
        (2, [(1, 1), (2, 2)]),
        (2, [(1, 1), (1, 2), (2, 1), (2, 2)]),
        (2, [(1, 1), (1, 2), (2, 1)]),
        (2, [(1, 1), (2, 1), (1, 2)]),
        (3, [(1, 1), (2, 2), (3, 3), (1, 2), (2, 3)]),
        (3, [(1, 1), (1, 2), (2, 1), (2, 2), (3, 3)]),
        (3, [(1, 2), (2, 3), (3, 1), (1, 1)]),
        (3, [(1, 1), (2, 1), (3, 1), (1, 2), (1, 3)]),
        (3, [(1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 1)]),
    ]
    for n, edges in graphs:
        items, B0, degx, degy = instance(n, edges)
        m = len(edges)
        sizes = [s for s, _, _ in items]
        a_ok = (len(items) == 3 * m and sum(sizes) == m * B0 and all(4 * s > B0 and 2 * s < B0 for s in sizes))
        cnt, good_sets = exact_maps(items, B0, m)
        # (b): every good set is an intended triple
        b_ok = True
        for g in good_sets:
            kinds = sorted(items[i][1] for i in g)
            if len(g) != 3:
                b_ok = False
                continue
            e = [items[i] for i in g if items[i][1] == "u"]
            xs = [items[i] for i in g if items[i][1].startswith("x")]
            ys = [items[i] for i in g if items[i][1].startswith("y")]
            if not (len(e) == 1 and len(xs) == 1 and len(ys) == 1):
                b_ok = False
                continue
            (i, j) = e[0][2]
            if not (xs[0][2] == i and ys[0][2] == j and xs[0][1].split("-")[1] == ys[0][1].split("-")[1]):
                b_ok = False
        # and every intended triple is a good set
        intended = 0
        for a in range(len(items)):
            if items[a][1] != "u":
                continue
            (i, j) = items[a][2]
            for b in range(len(items)):
                for c in range(len(items)):
                    kb, kc = items[b][1], items[c][1]
                    if kb.startswith("x") and kc.startswith("y") and items[b][2] == i and items[c][2] == j \
                            and kb.split("-")[1] == kc.split("-")[1]:
                        intended += 1
        b_ok &= (intended == len(good_sets))
        pm = perfect_matchings(n, edges)
        pred = pm * factorial(m)
        for d in degx[1:] + degy[1:]:
            pred *= factorial(d - 1)
        c_ok = (cnt == pred)
        good = a_ok and b_ok and c_ok
        ok &= good
        print(("OK  " if good else "FAIL"), "n =", n, "edges", edges, "| B0 =", B0, "| items:", len(items),
              "| sets of total B0:", len(good_sets), "| pm(G) =", pm, "| exact maps:", cnt, "| formula:", pred,
              "" if good else (a_ok, b_ok, c_ok))
        sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
