"""
test_IV.py -- referee C.  Part IV: tagged walled packing systems, Lemma IV.1, Proposition IV.2 (and the
Remark for distinguishable strands), Lemma IV.3 -- written from the definitions, before reading the
authors' check_tagged.py.

Z^ind is computed literally: enumerate all structures, keep the unpseudoknotted ones, identify two
structures when a permutation of the strands that preserves sequences carries one to the other
(ALL such permutations are applied; nothing about which strands are equal is assumed).

Unpseudoknottedness: for systems with <= MAXBF strands, literal brute force over ALL c! orders of the
strands that carry at least one pair (a strand without pairs can be inserted anywhere: inserting it shifts
later positions by a constant); for larger systems the algorithm of Proposition II.6, which test_II6.py
validates against brute force.  Which method was used is printed.

usage: python3 test_IV.py
"""
import sys
import time
from itertools import permutations, product
from math import comb, factorial
from fractions import Fraction
from rc_lib import System, crosses_literal, algo_II6, padd, pmul, pstrip, g_poly

MAXBF = 7
MAXPERMS = 300


class Counter(dict):
    def __missing__(self, k):
        return 0


def tagged_strands(B, w, r, s, tags=True):
    tau = 'G'.join('A' * b for b in B)
    items = ['T' * wi + ('G' * (i + 1) if tags else '') for i, wi in enumerate(w)]
    return (tau,) + tuple(items) + ('C',) * r + ('A',) * s


def unpk_bf_involved(sysm, S):
    """literal brute force over all orders of the strands that carry a pair."""
    pairs = [sysm.edges[i] for i in S]
    inv = sorted({sysm.strand_of[g] for e in pairs for g in e})
    for order in permutations(inv):
        pos = sysm.pos_of_order(order)
        ok = True
        for a in range(len(pairs)):
            for b in range(a + 1, len(pairs)):
                if crosses_literal(pos, pairs[a], pairs[b]):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return True
    return False


def sequence_preserving_perms(strands):
    """all permutations f of the strand indices with strands[f(t)] == strands[t]."""
    groups = {}
    for t, wd in enumerate(strands):
        groups.setdefault(wd, []).append(t)
    glist = list(groups.values())
    res = []
    for combo in product(*[list(permutations(g)) for g in glist]):
        f = {}
        for g, img in zip(glist, combo):
            for a, b in zip(g, img):
                f[a] = b
        res.append(f)
    return res


def one_base_invariant(strands, tb_pairs):
    """complete invariant of the class of a structure when all groups of equal strands (with >= 2 members)
    consist of one-base strands: the pairs not touching such a group, and for every such group (named by
    its letter) the sorted list of the partners of its members.  (Two structures with the same invariant
    differ by a permutation inside the groups, and conversely.)  A pair between two members of such
    groups is recorded by the two letters."""
    cnt = {}
    for wd in strands:
        cnt[wd] = cnt.get(wd, 0) + 1
    def grp(t):
        return strands[t] if (len(strands[t]) == 1 and cnt[strands[t]] >= 2) else None
    out = []
    for ((t1, i1), (t2, i2)) in tb_pairs:
        g1, g2 = grp(t1), grp(t2)
        if g1 is None and g2 is None:
            out.append(('P', (t1, i1), (t2, i2)))
        elif g1 is not None and g2 is None:
            out.append(('S', g1, (t2, i2)))
        elif g1 is None and g2 is not None:
            out.append(('S', g2, (t1, i1)))
        else:
            out.append(('SS',) + tuple(sorted((g1, g2))))
    return tuple(sorted(out, key=repr))


def analyse(B, w, r, s, counters, tags=True, check_C=True):
    """returns (Zdist, Zind) as coefficient lists; checks Lemma IV.1 on every structure."""
    strands = tagged_strands(B, w, r, s, tags)
    sysm = System(strands)
    m = len(B)
    k = len(w)
    ntau = len(strands[0])
    seps = set()
    p = 0
    for bi, b in enumerate(B):
        p += b
        if bi < m - 1:
            seps.add(p)      # 0-based position of the separator inside tau
            p += 1
    # identification of structures: literally by all sequence-preserving permutations when there are at
    # most MAXPERMS of them; otherwise (only if every group of equal strands with >= 2 members consists of
    # one-base strands) by the complete invariant one_base_invariant, which is cross-checked against the
    # literal method on every smaller system (classes2 below).
    groups = {}
    for wd in strands:
        groups[wd] = groups.get(wd, 0) + 1
    nperm = 1
    for wd, cnt in groups.items():
        nperm *= factorial(cnt)
    shortcut_ok = all(len(wd) == 1 for wd, cnt in groups.items() if cnt >= 2)
    if nperm <= MAXPERMS:
        perms = sequence_preserving_perms(strands)
    else:
        assert shortcut_ok
        perms = None
        counters['systems identified by the one-base invariant only'] += 1
    use_bf = sysm.c <= MAXBF
    Zd = []
    classes = set()
    classes2 = set()
    for S in sysm.structures():
        if use_bf:
            un = unpk_bf_involved(sysm, S)
        else:
            un = algo_II6(sysm, S)
        counters['structures (bf)' if use_bf else 'structures (algo II.6)'] += 1
        pairs = [sysm.edges[i] for i in S]
        if check_C and tags:
            # ---- Lemma IV.1: (C1), (C2), (C3), (C4')
            P = {u: [] for u in range(1, k + 1)}     # item strand index u -> list of (tau pos, item pos)
            cprobe_sep = []                          # tau positions of separators carrying a C-probe
            probe_on_item = []                       # (item, pos in item)
            for (a, b) in pairs:
                ta, tb = sysm.strand_of[a], sysm.strand_of[b]
                ia, ib = a - sysm.first[ta], b - sysm.first[tb]
                if ta > tb:
                    ta, tb, ia, ib = tb, ta, ib, ia
                if ta == 0 and 1 <= tb <= k:
                    P[tb].append((ia, ib))
                elif ta == 0 and tb > k:
                    assert strands[tb] == 'C' and ia in seps, 'unexpected pair type'
                    cprobe_sep.append(ia)
                elif 1 <= ta <= k and tb > k:
                    probe_on_item.append((ta, ia))
                else:
                    raise AssertionError('unexpected pair type %r' % ((strands[ta], strands[tb]),))
            ok = True
            for u in P:                              # (C1)
                lst = sorted(P[u])
                for x in range(len(lst) - 1):
                    if not lst[x][1] > lst[x + 1][1]:
                        ok = False
            us = [u for u in P if P[u]]
            for x in us:                             # (C2)
                for y in us:
                    if x < y:
                        px = [t[0] for t in P[x]]
                        py = [t[0] for t in P[y]]
                        if not (max(px) < min(py) or max(py) < min(px)):
                            ok = False
            for q in cprobe_sep:                     # (C3)
                for u in us:
                    px = [t[0] for t in P[u]]
                    if min(px) < q < max(px):
                        ok = False
            for (u, pos_u) in probe_on_item:         # (C4')
                if P[u]:
                    ru = [t[1] for t in P[u]]
                    if min(ru) < pos_u < max(ru):
                        ok = False
            counters['IV.1 checks'] += 1
            if ok != un:
                counters['IV.1 FAIL'] += 1
                print('LEMMA IV.1 FAILS', strands, pairs, 'C-conditions', ok, 'unpseudoknotted', un)
        if not un:
            continue
        kk = len(S)
        if len(Zd) <= kk:
            Zd.extend([0] * (kk + 1 - len(Zd)))
        Zd[kk] += 1
        # canonical form of the class
        tb_pairs = [((sysm.strand_of[a], a - sysm.first[sysm.strand_of[a]]),
                     (sysm.strand_of[b], b - sysm.first[sysm.strand_of[b]])) for (a, b) in pairs]
        if perms is not None:
            # literal: minimum over ALL sequence-preserving permutations of the strands
            best = None
            for f in perms:
                img = tuple(sorted(tuple(sorted(((f[t1], i1), (f[t2], i2)))) for ((t1, i1), (t2, i2)) in tb_pairs))
                if best is None or img < best:
                    best = img
            classes.add(best)
            if shortcut_ok:
                classes2.add(one_base_invariant(strands, tb_pairs))
        else:
            classes.add(one_base_invariant(strands, tb_pairs))
    if perms is not None and shortcut_ok:
        counters['cross-checks literal identification vs one-base invariant'] += 1
        if len(classes) != len(classes2):
            counters['one-base invariant cross-check FAIL'] += 1
            print('one-base invariant disagrees with literal identification', strands)
    Zi = []
    for cl in classes:
        kk = len(cl)
        if len(Zi) <= kk:
            Zi.extend([0] * (kk + 1 - len(Zi)))
        Zi[kk] += 1
    return pstrip(Zd), pstrip(Zi)


def core_data(B, w):
    """list of (|S0|, b(S0), a(S0)) for all core structures, from the definitions of Part I 3.3
    (pairs of type (I) = template A with item T, satisfying (C1), (C2))."""
    m = len(B)
    k = len(w)
    tau = 'G'.join('A' * b for b in B)
    Apos = [i for i, ch in enumerate(tau) if ch == 'A']
    seps = [i for i, ch in enumerate(tau) if ch == 'G']
    Ts = [(u, j) for u in range(k) for j in range(w[u])]
    out = []
    used = set()
    cur = []

    def rec(idx):
        if idx == len(Ts):
            yield list(cur)
            return
        yield from rec(idx + 1)
        for a in Apos:
            if a not in used:
                used.add(a)
                cur.append((a, Ts[idx]))
                yield from rec(idx + 1)
                cur.pop()
                used.discard(a)

    for S0 in rec(0):
        P = {u: [] for u in range(k)}
        for (a, (u, j)) in S0:
            P[u].append((a, j))
        ok = True
        for u in P:
            lst = sorted(P[u])
            for x in range(len(lst) - 1):
                if not lst[x][1] > lst[x + 1][1]:
                    ok = False
        us = [u for u in P if P[u]]
        for x in us:
            for y in us:
                if x < y:
                    px = [t[0] for t in P[x]]
                    py = [t[0] for t in P[y]]
                    if not (max(px) < min(py) or max(py) < min(px)):
                        ok = False
        if not ok:
            continue
        b = 0
        for q in seps:
            if not any(min(t[0] for t in P[u]) < q < max(t[0] for t in P[u]) for u in us):
                b += 1
        a_free = 0
        for u in range(k):
            if P[u]:
                ru = [t[1] for t in P[u]]
                a_free += sum(1 for j in range(w[u]) if j < min(ru) or j > max(ru))
            else:
                a_free += w[u]
        out.append((len(S0), b, a_free))
    return out


def ghat(r, e):
    return [comb(e, i) for i in range(0, min(r, e) + 1)]


def formula_ind(core, r, s, Gamma):
    tot = []
    for (n0, b, a) in core:
        tot = padd(tot, pmul([0] * n0 + [1], pmul(ghat(r, b + Gamma), ghat(s, a))))
    return pstrip(tot)


def formula_dist(core, r, s, Gamma):
    tot = []
    for (n0, b, a) in core:
        tot = padd(tot, pmul([0] * n0 + [1], pmul(g_poly(r, b + Gamma), g_poly(s, a))))
    return pstrip(tot)


def laurent_add(d, shift, coefs, sign=1):
    for i, v in enumerate(coefs):
        if v:
            d[i + shift] = d.get(i + shift, 0) + sign * v


def main():
    counters = Counter()
    t0 = time.time()
    print('--- Proposition IV.2 (indistinguishable) and Remark (distinguishable), Lemma IV.1 ---')
    systems = [
        # (B, w, list of (r, s))
        ((2,), (1,), [(0, 0), (1, 0), (0, 1), (1, 1), (2, 1), (2, 2), (3, 2)]),
        ((2,), (2,), [(1, 1), (2, 2), (1, 2), (3, 2)]),
        ((1, 1), (1,), [(1, 1), (2, 1), (2, 2), (3, 1)]),
        ((1, 1), (2,), [(1, 1), (2, 1), (2, 2), (3, 2)]),
        ((2, 1), (2,), [(2, 1), (2, 2), (3, 1)]),
        ((2, 2), (2,), [(1, 0), (2, 1), (2, 2)]),
        ((1, 1, 1), (2,), [(2, 1), (3, 1), (2, 2)]),
        ((1, 1, 1), (3,), [(2, 1), (3, 1)]),
        ((2,), (1, 1), [(0, 0), (1, 0), (1, 1), (2, 1), (2, 2), (3, 1)]),
        ((1, 1), (1, 1), [(1, 1), (2, 1), (2, 2), (3, 1)]),
        ((2, 1), (1, 2), [(1, 1), (2, 1), (2, 2)]),
        ((2, 2), (2, 2), [(1, 1), (2, 1)]),
        ((3,), (1, 2), [(1, 1), (2, 1), (2, 2)]),
        ((1, 2), (2, 1), [(1, 0), (0, 2), (2, 1)]),
        ((1, 1), (1, 1, 1), [(1, 1), (2, 0), (2, 1)]),
        ((2,), (1, 1, 1), [(1, 1), (2, 1)]),
        ((1, 1, 1), (1, 1), [(2, 1), (3, 0)]),
    ]
    for (B, w, rslist) in systems:
        core = core_data(B, w)
        k = len(w)
        Gamma = k * (k + 1) // 2
        for (r, s) in rslist:
            Zd, Zi = analyse(B, w, r, s, counters)
            fi = formula_ind(core, r, s, Gamma)
            fd = formula_dist(core, r, s, Gamma)
            counters['IV.2 systems'] += 1
            if Zi != fi:
                counters['IV.2 FAIL'] += 1
                print('PROPOSITION IV.2 FAILS', B, w, r, s, 'bf', Zi, 'formula', fi)
            if Zd != fd:
                counters['IV Remark (dist) FAIL'] += 1
                print('REMARK (distinguishable, tagged) FAILS', B, w, r, s, 'bf', Zd, 'formula', fd)
        print('  B=%s w=%s done (%d (r,s) pairs), %.0f s' % (B, w, len(rslist), time.time() - t0), flush=True)

    print()
    print('--- degenerate case: tau = "A" (m = 1, B_1 = 1) is equal to an A-probe ---')
    for (B, w, r, s) in [((1,), (1,), 0, 1), ((1,), (1,), 1, 1), ((1,), (2,), 0, 1), ((1,), (2,), 1, 2),
                         ((1,), (1, 1), 0, 1), ((1,), (1,), 0, 0), ((1,), (1,), 2, 0)]:
        core = core_data(B, w)
        k = len(w)
        Gamma = k * (k + 1) // 2
        Zd, Zi = analyse(B, w, r, s, counters, check_C=True)
        fi = formula_ind(core, r, s, Gamma)
        fd = formula_dist(core, r, s, Gamma)
        tag = 'agree' if Zi == fi else 'DIFFER'
        print('  B=%s w=%s r=%d s=%d strands=%s:  Z^ind brute force %s,  formula of Prop. IV.2 %s  -> %s;'
              '  distinguishable: bf %s formula %s -> %s'
              % (B, w, r, s, tagged_strands(B, w, r, s), Zi, fi, tag, Zd, fd, 'agree' if Zd == fd else 'DIFFER'))
        if Zi != fi:
            counters['degenerate-case counterexamples to Prop. IV.2 as stated'] += 1

    print()
    print('--- Lemma IV.3: Q(m-1,0) = x^{-(m-1+Gamma)} sum_l (-1)^l x^{-l} Z^=(m-1+Gamma, l), brute-force Z^ind ---')
    for (B, w) in [((2,), (2,)), ((2, 2), (2,)), ((1, 1), (2,)), ((2,), (1, 1)), ((2, 1), (2,)),
                   ((1, 1), (1, 1)), ((3,), (1, 2)), ((1, 1, 1), (2,)), ((2, 2), (2, 2))]:
        m = len(B)
        k = len(w)
        W = sum(w)
        Gamma = k * (k + 1) // 2
        core = core_data(B, w)
        Qtarget = []
        for (n0, b, a) in core:
            if b == m - 1 and a == 0:
                Qtarget = padd(Qtarget, [0] * n0 + [1])
        Qtarget = pstrip(Qtarget)
        cache = {}

        def Z(r, s):
            if r < 0 or s < 0:
                return []
            if (r, s) not in cache:
                cache[(r, s)] = analyse(B, w, r, s, counters, check_C=False)[1]
            return cache[(r, s)]

        i = m - 1 + Gamma
        lau = {}
        for l in range(0, W + 1):
            sign = (-1) ** l
            shift = -(m - 1 + Gamma) - l
            laurent_add(lau, shift, Z(i, l), sign)
            laurent_add(lau, shift, Z(i - 1, l), -sign)
            laurent_add(lau, shift, Z(i, l - 1), -sign)
            laurent_add(lau, shift, Z(i - 1, l - 1), sign)
        lau = {e: v for e, v in lau.items() if v != 0}
        tgt = {e: v for e, v in enumerate(Qtarget) if v != 0}
        counters['IV.3 systems'] += 1
        ok = (lau == tgt)
        if not ok:
            counters['IV.3 FAIL'] += 1
        print('  B=%s w=%s  (r up to %d, s up to %d, up to %d strands):  Q(m-1,0) = %s   identity %s   [%.0f s]'
              % (B, w, i, W, 1 + k + i + W, Qtarget, 'holds' if ok else 'FAILS: %r' % lau, time.time() - t0), flush=True)

    print()
    print('--- Lemma IV.3 as an algebraic identity for random Q(b,a) (exact rationals, random x) ---')
    import random
    rng = random.Random(1)
    for trial in range(300):
        m = rng.randint(1, 5)
        W = rng.randint(0, 6)
        Gamma = rng.randint(0, 7)
        Q = {(b, a): rng.randint(0, 9) for b in range(m) for a in range(W + 1)}
        x = Fraction(rng.randint(1, 9), rng.randint(1, 9))

        def Zf(r, s):
            if r < 0 or s < 0:
                return Fraction(0)
            return sum(Q[(b, a)] * sum(comb(b + Gamma, i) * x ** i for i in range(0, min(r, b + Gamma) + 1))
                       * sum(comb(a, l) * x ** l for l in range(0, min(s, a) + 1)) for (b, a) in Q)

        i = m - 1 + Gamma
        tot = Fraction(0)
        for l in range(W + 1):
            Zeq = Zf(i, l) - Zf(i - 1, l) - Zf(i, l - 1) + Zf(i - 1, l - 1)
            tot += (-1) ** l * x ** (-l) * Zeq
        tot *= x ** (-(m - 1 + Gamma))
        counters['IV.3 algebraic trials'] += 1
        if tot != Q[(m - 1, 0)]:
            counters['IV.3 FAIL'] += 1
            print('IV.3 algebra FAILS', m, W, Gamma)

    print()
    print('=== test_IV summary ===')
    for kx in sorted(counters):
        print('%-60s %d' % (kx, counters[kx]))
    print('time %.0f s' % (time.time() - t0))
    bad = sum(v for kx, v in counters.items() if 'FAIL' in kx)
    print('RESULT (excluding the degenerate case, reported separately):', 'ALL AGREE' if bad == 0 else 'FAILURES: %d' % bad)


if __name__ == '__main__':
    main()
