#!/usr/bin/env python3
"""
Referee A -- brute-force library written from the definitions only
(PART_I section 1.1 = [DSW] Definitions 4, 5, 8).  Standard library only.

A system is a list of strings over ACGT.  Bases are numbered globally in the
canonical strand order 0..c-1; base_list(system)[a] = (strand, index0).
A structure is a tuple of pairs (a, b), a < b, of global base numbers, the two
letters complementary (A-T or C-G), every base in at most one pair.

Unpseudoknotted = there is an order pi of the strands such that, writing the
strands in a row in that order, no two pairs cross.

Three independent deciders are provided:
  unpk_naive   : tries ALL c! orders, checks all pairs of pairs (pure definition)
  unpk_search  : exhaustive insertion search over all linear orders of the
                 strands that carry at least one pair, pruned as soon as two
                 pairs whose four ends are already placed cross.  (Exhaustive:
                 every linear order arises from exactly one insertion sequence;
                 whether two pairs cross depends only on the relative order of
                 the strands carrying their ends.)
  both are compared against each other in test_a.
"""
from itertools import permutations

COMP = {('A', 'T'), ('T', 'A'), ('C', 'G'), ('G', 'C')}


def base_list(system):
    return [(t, i) for t, s in enumerate(system) for i in range(len(s))]


def all_structures(system):
    """Generate every structure (every matching of the complementarity graph)."""
    bl = base_list(system)
    n = len(bl)
    letters = [system[t][i] for (t, i) in bl]
    partners = [[b for b in range(a + 1, n) if (letters[a], letters[b]) in COMP]
                for a in range(n)]
    used = [False] * n
    cur = []

    def rec(a):
        while a < n and used[a]:
            a += 1
        if a == n:
            yield tuple(cur)
            return
        used[a] = True
        yield from rec(a + 1)            # a stays unpaired
        for b in partners[a]:
            if not used[b]:
                used[b] = True
                cur.append((a, b))
                yield from rec(a + 1)
                cur.pop()
                used[b] = False
        used[a] = False

    yield from rec(0)


def crossing_free(pp):
    """pp: list of (lo, hi), lo < hi (any totally ordered keys).  True iff no two cross."""
    n = len(pp)
    for i in range(n):
        a, b = pp[i]
        for j in range(i + 1, n):
            c, d = pp[j]
            if a < c:
                if c < b < d:            # a < c < b < d
                    return False
            else:
                if a < d < b:            # c < a < d < b
                    return False
    return True


def positions_in_order(system, bl, S, pi):
    off = {}
    p = 0
    for t in pi:
        off[t] = p
        p += len(system[t])
    pp = []
    for a, b in S:
        pa = off[bl[a][0]] + bl[a][1] + 1
        pb = off[bl[b][0]] + bl[b][1] + 1
        pp.append((pa, pb) if pa < pb else (pb, pa))
    return pp


def noncrossing_in_order(system, bl, S, pi):
    return crossing_free(positions_in_order(system, bl, S, pi))


def unpk_naive(system, bl, S):
    for pi in permutations(range(len(system))):
        if noncrossing_in_order(system, bl, S, pi):
            return True
    return False


def unpk_search(system, bl, S):
    if len(S) < 2:
        return True
    pr = [(bl[a], bl[b]) for a, b in S]
    cnt = {}
    for (t1, _), (t2, _) in pr:
        cnt[t1] = cnt.get(t1, 0) + 1
        cnt[t2] = cnt.get(t2, 0) + 1
    strands = sorted(cnt, key=lambda t: (-cnt[t], t))
    idx = {t: k for k, t in enumerate(strands)}
    act = [[] for _ in strands]
    for p in pr:
        act[max(idx[p[0][0]], idx[p[1][0]])].append(p)
    order = []
    ns = len(strands)

    def rec(k, active):
        if k == ns:
            return True
        t = strands[k]
        new = act[k]
        for posn in range(len(order) + 1):
            order.insert(posn, t)
            rank = {s: i for i, s in enumerate(order)}
            ok = True
            if new:
                allp = []
                for u, v in active:
                    ku = (rank[u[0]], u[1])
                    kv = (rank[v[0]], v[1])
                    allp.append((ku, kv) if ku < kv else (kv, ku))
                nold = len(allp)
                for u, v in new:
                    ku = (rank[u[0]], u[1])
                    kv = (rank[v[0]], v[1])
                    allp.append((ku, kv) if ku < kv else (kv, ku))
                # only pairs of pairs involving a new pair can have changed status
                for i in range(nold, len(allp)):
                    a, b = allp[i]
                    for j in range(i):
                        c, d = allp[j]
                        if a < c:
                            if c < b < d:
                                ok = False
                                break
                        else:
                            if a < d < b:
                                ok = False
                                break
                    if not ok:
                        break
            if ok and rec(k + 1, active + new):
                order.pop(posn)
                return True
            order.pop(posn)
        return False

    return rec(0, [])


def unpk_structures(system, decider=unpk_search):
    bl = base_list(system)
    for S in all_structures(system):
        if decider(system, bl, S):
            yield S


def Zcounts(system, decider=unpk_search):
    """N[k] = number of unpseudoknotted structures with k pairs."""
    n = sum(len(s) for s in system)
    N = [0] * (n // 2 + 1)
    for S in unpk_structures(system, decider):
        N[len(S)] += 1
    while len(N) > 1 and N[-1] == 0:
        N.pop()
    return N


# ---------------------------------------------------------------- walled packing systems (section 3.1)

def walled(B, w, r, s):
    """strand 0 = template, strands 1..k = items, then r C-probes, then s A-probes."""
    tau = 'G'.join('A' * b for b in B)
    return [tau] + ['T' * wi for wi in w] + ['C'] * r + ['A'] * s


def separators(B):
    """1-based positions of the separators in the template."""
    out = []
    p = 0
    for b in B[:-1]:
        p += b + 1
        out.append(p)
    return out


def classify(B, w, bl, S):
    """Return (TP, cpairs, apairs):
       TP[U] = list of (p, u) (1-based template position, 1-based item position), U = 1..k
       cpairs = list of separator positions paired with a C-probe
       apairs = list of (U, u) paired with an A-probe."""
    k = len(w)
    TP = {U: [] for U in range(1, k + 1)}
    cpairs = []
    apairs = []
    for a, b in S:
        (t1, i1), (t2, i2) = bl[a], bl[b]
        if t1 > t2:
            (t1, i1), (t2, i2) = (t2, i2), (t1, i1)
        if t1 == 0 and 1 <= t2 <= k:
            TP[t2].append((i1 + 1, i2 + 1))
        elif t1 == 0:
            cpairs.append(i1 + 1)
        else:
            assert 1 <= t1 <= k < t2
            apairs.append((t1, i1 + 1))
    return TP, cpairs, apairs


def predicate_C(B, w, bl, S):
    """(C1)-(C4) of Lemma 3.2, literally.  Returns tuple of four booleans."""
    TP, cpairs, apairs = classify(B, w, bl, S)
    c1 = True
    for U, lst in TP.items():
        for (p, u) in lst:
            for (p2, u2) in lst:
                if p < p2 and not (u > u2):
                    c1 = False
    items = [U for U in TP if TP[U]]
    c2 = True
    for U in items:
        for V in items:
            if U < V:
                PU = [p for p, _ in TP[U]]
                PV = [p for p, _ in TP[V]]
                if not (max(PU) < min(PV) or max(PV) < min(PU)):
                    c2 = False
    c3 = True
    for q in cpairs:
        for U in items:
            PU = [p for p, _ in TP[U]]
            if min(PU) < q < max(PU):
                c3 = False
    c4 = True
    for (U, u) in apairs:
        if TP[U]:
            RU = [uu for _, uu in TP[U]]
            if min(RU) < u < max(RU):
                c4 = False
    return (c1, c2, c3, c4)


def core_b_a(B, w, bl, S0):
    """b(S0), a(S0) of section 3.3, literally (S0 has only template-item pairs)."""
    TP, cpairs, apairs = classify(B, w, bl, S0)
    assert not cpairs and not apairs
    items = [U for U in TP if TP[U]]
    b = 0
    for q in separators(B):
        free = True
        for U in items:
            PU = [p for p, _ in TP[U]]
            if min(PU) < q < max(PU):
                free = False
        if free:
            b += 1
    a = 0
    for U in TP:
        wU = w[U - 1]
        RU = [u for _, u in TP[U]]
        if not RU:
            a += wU
        else:
            for u in range(1, wU + 1):
                if u not in RU and (u < min(RU) or u > max(RU)):
                    a += 1
    return b, a


# ---------------------------------------------------------------- tiny exact polynomial helpers

def padd(p, q):
    n = max(len(p), len(q))
    return [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]


def pmul(p, q):
    if not p or not q:
        return []
    out = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                out[i + j] += a * b
    return out


def pscale(c, p):
    return [c * a for a in p]


def ptrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def peval(p, x):
    v = 0
    for c in reversed(p):
        v = v * x + c
    return v


def binom(n, i):
    if i < 0 or n < 0 or i > n:
        return 0
    from math import comb
    return comb(n, i)


def falling(a, i):
    v = 1
    for t in range(i):
        v *= (a - t)
    return v


def g_poly(r, b):
    """g_r(b) = sum_i C(r,i) [b]_i x^i as a polynomial in x."""
    return ptrim([binom(r, i) * falling(b, i) for i in range(r + 1)]) or [0]
