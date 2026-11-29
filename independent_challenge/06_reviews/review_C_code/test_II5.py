"""
test_II5.py -- referee C.  Part II: Lemma II.5a, Lemma II.5b, Theorem II.5, Remarks (1), (3),
Lemma II.7, Corollary II.8, by brute force (ALL strand orders, literal crossing test).

usage: python3 test_II5.py [seed] [nrandom]
"""
import sys
import random
import time
from itertools import permutations, combinations, product
from math import comb, factorial
from rc_lib import (System, BAR, crosses_literal, faces, exposed_set, succ_map,
                    padd, pmul, pstrip, g_poly, Z_poly_bf)


class Counter(dict):
    def __missing__(self, k):
        return 0


def unpk_generic(lengths, pairs):
    """lengths: list of strand lengths; pairs: list of ((t,i),(t',i')) 0-based.  Brute force, all orders."""
    c = len(lengths)
    for order in permutations(range(c)):
        off = {}
        p = 0
        for t in order:
            off[t] = p
            p += lengths[t]
        pos = {}
        for e in pairs:
            for (t, i) in e:
                pos[(t, i)] = off[t] + i + 1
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


def exposure_data(sysm):
    """for every S in Omega(s): (S, exposed set), checking Lemma II.5a on the way.
    Returns list of (S, frozenset exposed) and the number of checks."""
    out = []
    nchecks = 0
    fails = 0
    for S in sysm.structures():
        nc = sysm.noncrossing_orders(S)
        if not nc:
            continue
        sets = set()
        for k in nc:
            sets.add(exposed_set(sysm, S, sysm.all_orders()[k]))
            nchecks += 1
        if len(sets) != 1:
            fails += 1
            print('LEMMA II.5a FAILS (depends on order):', sysm.strands, [sysm.edges[i] for i in S])
        ex = next(iter(sets))
        # second statement: complex K of q taken alone with its unique cyclic strand order
        succ = succ_map(sysm, S)
        for comp in sysm.complexes(S):
            order = [comp[0]]
            Y = succ[comp[0]]
            while Y != comp[0]:
                order.append(Y)
                Y = succ[Y]
            sub = System(tuple(sysm.strands[t] for t in order))
            # translate pairs
            tr = {}
            g = 0
            for t in order:
                for h in range(sysm.first[t], sysm.last[t] + 1):
                    tr[h] = g
                    g += 1
            subS = tuple(sub.edge_index[tuple(sorted((tr[sysm.edges[i][0]], tr[sysm.edges[i][1]])))]
                         for i in S if sysm.strand_of[sysm.edges[i][0]] in comp)
            exK = exposed_set(sub, subS, tuple(range(sub.c)))
            exK_back = frozenset(h for h in tr if tr[h] in exK)
            ex_in_comp = frozenset(h for h in ex if sysm.strand_of[h] in comp)
            nchecks += 1
            if exK_back != ex_in_comp:
                fails += 1
                print('LEMMA II.5a (complex alone) FAILS:', sysm.strands, [sysm.edges[i] for i in S], comp)
        out.append((S, ex))
    return out, nchecks, fails


def formula_II5(sysm, data, probes):
    """probes: dict letter -> r.  Returns sum_S x^|S| prod_t g_{r_t}(e_{bar L_t}(S)) as coefficient list."""
    total = []
    for S, ex in data:
        term = [0] * len(S) + [1]
        for L, r in probes.items():
            e = sum(1 for g in ex if sysm.letter[g] == BAR[L])
            term = pmul(term, g_poly(r, e))
        total = padd(total, term)
    return pstrip(total)


def test_theorem(strands, counters, max_total_strands=6, max_probes=3):
    sysm = System(strands)
    data, nchecks, fails = exposure_data(sysm)
    counters['II.5a checks'] += nchecks
    counters['II.5a FAIL'] += fails
    counters['II.5a structures'] += len(data)
    counters['II.5a hidden unpaired bases seen'] += sum(
        1 for S, ex in data for g in range(sysm.n) if sysm.partner_map(S)[g] == g and g not in ex)
    c = sysm.c
    budget = min(max_probes, max_total_strands - c)
    if budget <= 0:
        return
    # ---- Theorem II.5: admissible letter sets (no two complementary)
    letter_sets = [('A',), ('T',), ('C',), ('G',), ('A', 'C'), ('A', 'G'), ('T', 'C'), ('T', 'G')]
    for ls in letter_sets:
        for rs in product(range(0, budget + 1), repeat=len(ls)):
            if sum(rs) == 0 or sum(rs) > budget or 0 in rs:
                continue
            probes = dict(zip(ls, rs))
            plus = tuple(strands) + tuple(L for L, r in probes.items() for _ in range(r))
            lhs = pstrip(Z_poly_bf(System(plus)))
            rhs = formula_II5(sysm, data, probes)
            counters['II.5 identities checked'] += 1
            if lhs != rhs:
                counters['II.5 FAIL'] += 1
                print('THEOREM II.5 FAILS:', strands, probes, lhs, rhs)
    # ---- Remark (1): complementary probe letters
    for (L, Lb) in (('A', 'T'), ('C', 'G')):
        for r in range(1, budget):
            for r2 in range(1, budget - r + 1):
                plus = tuple(strands) + (L,) * r + (Lb,) * r2
                lhs = pstrip(Z_poly_bf(System(plus)))
                rhs = []
                for l in range(0, min(r, r2) + 1):
                    zc = formula_II5(sysm, data, {L: r - l, Lb: r2 - l})
                    coef = comb(r, l) * comb(r2, l) * factorial(l)
                    rhs = padd(rhs, [0] * l + [coef * v for v in zc])
                rhs = pstrip(rhs)
                counters['Remark (1) identities checked'] += 1
                if lhs != rhs:
                    counters['Remark (1) FAIL'] += 1
                    print('REMARK (1) FAILS:', strands, L, r, Lb, r2, lhs, rhs)


def test_II5b(strands, counters, imax=2):
    """Lemma II.5b: S + {z_l, q_l} unpseudoknotted in s+  <=>  all q_l exposed."""
    sysm = System(strands)
    data, _, _ = exposure_data(sysm)
    lengths = [len(w) for w in strands]
    for S, ex in data:
        tau = sysm.partner_map(S)
        unpaired = [g for g in range(sysm.n) if tau[g] == g]
        base_pairs = [((sysm.strand_of[a], a - sysm.first[sysm.strand_of[a]]),
                       (sysm.strand_of[b], b - sysm.first[sysm.strand_of[b]]))
                      for (a, b) in (sysm.edges[i] for i in S)]
        for i in range(1, imax + 1):
            if sysm.c + i > 6:
                break
            for qs in combinations(unpaired, i):
                pairs = list(base_pairs)
                for l, q in enumerate(qs):
                    pairs.append(((sysm.c + l, 0), (sysm.strand_of[q], q - sysm.first[sysm.strand_of[q]])))
                bf = unpk_generic(lengths + [1] * i, pairs)
                pred = all(q in ex for q in qs)
                counters['II.5b checks'] += 1
                if bf != pred:
                    counters['II.5b FAIL'] += 1
                    print('LEMMA II.5b FAILS:', strands, [sysm.edges[k] for k in S], qs, bf, pred)
        # Remark (3): a hidden base cannot be paired with a base of ANY added strand (here: length 2 and 3,
        # either position), letters ignored
        if sysm.c + 1 <= 5:
            for q in unpaired:
                if q in ex:
                    continue
                for L in (2, 3):
                    for zpos in range(L):
                        pairs = list(base_pairs) + [((sysm.c, zpos), (sysm.strand_of[q], q - sysm.first[sysm.strand_of[q]]))]
                        counters['Remark (3) checks'] += 1
                        if unpk_generic(lengths + [L], pairs):
                            counters['Remark (3) FAIL'] += 1
                            print('REMARK (3) FAILS:', strands, [sysm.edges[k] for k in S], q, L, zpos)


def test_deletion(strands, counters):
    """Lemma II.7 and Corollary II.8 (convention: any i<j inside a strand may pair)."""
    sysm = System(strands)
    omega = [S for S in sysm.structures() if sysm.is_unpseudoknotted_bf(S)]
    Z = pstrip(Z_poly_bf(sysm))

    def delete(D):
        new = []
        for t, w in enumerate(sysm.strands):
            w2 = ''.join(ch for i, ch in enumerate(w) if sysm.first[t] + i not in D)
            if w2:
                new.append(w2)
        return tuple(new)

    for cbase in range(sysm.n):
        lhs = pstrip(Z_poly_bf(System(delete({cbase})))) if delete({cbase}) else [1]
        rhs = []
        for S in omega:
            if sysm.partner_map(S)[cbase] == cbase:
                rhs = padd(rhs, [0] * len(S) + [1])
        counters['II.7 checks'] += 1
        if lhs != pstrip(rhs):
            counters['II.7 FAIL'] += 1
            print('LEMMA II.7 FAILS:', strands, cbase, lhs, rhs)
    M = [g for g in range(sysm.n) if sysm.letter[g] in 'AC']
    for d in range(0, min(3, len(M)) + 1):
        lhs = []
        for D in combinations(M, d):
            s2 = delete(set(D))
            lhs = padd(lhs, pstrip(Z_poly_bf(System(s2))) if s2 else [1])
        rhs = []
        for S in omega:
            rhs = padd(rhs, [0] * len(S) + [comb(len(M) - len(S), d)])
        counters['II.8 checks'] += 1
        if pstrip(lhs) != pstrip(rhs):
            counters['II.8 FAIL'] += 1
            print('COROLLARY II.8 FAILS:', strands, d, lhs, rhs)
    # derivative form
    lhs = []
    for cb in M:
        s2 = delete({cb})
        lhs = padd(lhs, pstrip(Z_poly_bf(System(s2))) if s2 else [1])
    rhs = padd([len(M) * v for v in Z], [-k * v for k, v in enumerate(Z)])
    counters['II.8 derivative checks'] += 1
    if pstrip(lhs) != pstrip(rhs):
        counters['II.8 FAIL'] += 1
        print('COROLLARY II.8 (derivative) FAILS:', strands)


FIXED = [
    ('AAGAA', 'TT', 'TT'), ('AAGAAGA', 'TT', 'T'), ('AGA', 'T', 'T'), ('ATAT', 'TA'), ('AATT', 'AT'),
    ('GAATTC', 'A'), ('ACGT', 'ACGT'), ('AATCGTT',), ('ATCGAT', 'CG'), ('TTAA', 'TA', 'A'),
    ('GATC', 'GATC', 'T'), ('AAT', 'ATT'), ('CATG', 'CA', 'TG'), ('ATTA', 'TAAT'), ('AT', 'AT', 'AT'),
    ('TAGCTA',), ('AAGAA', 'TTGG', 'TG'), ('GGAACC', 'TT'), ('GAC', 'GTC', 'A'), ('AGTC', 'GACT'),
    ('ATGCAT', 'T'), ('TATA', 'TATA'), ('CGCG', 'GC', 'A'), ('AATTAA', 'TT'), ('ACA', 'TGT', 'ACA'),
]


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    nrand = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    counters = Counter()
    t0 = time.time()
    systems = list(FIXED)
    rng = random.Random(seed)
    while len(systems) < len(FIXED) + nrand:
        c = rng.randint(1, 3)
        total = rng.randint(max(c, 4), 8)
        cuts = sorted(rng.sample(range(1, total), c - 1))
        lens = [b - a for a, b in zip([0] + cuts, cuts + [total])]
        alphabet = rng.choice(['ACGT', 'AT', 'ATC', 'ATG', 'AATTCG', 'CG'])
        strands = tuple(''.join(rng.choice(alphabet) for _ in range(L)) for L in lens)
        if System(strands).E == 0 or System(strands).E > 16:
            continue
        systems.append(strands)
    for k, s in enumerate(systems):
        test_theorem(s, counters)
        test_II5b(s, counters, imax=(3 if len(s) <= 2 else 2))
        if sum(map(len, s)) <= 7:
            test_deletion(s, counters)
        counters['systems'] += 1
        if (k + 1) % 10 == 0:
            print('  [%d systems, %.0f s]' % (k + 1, time.time() - t0), flush=True)
    print()
    print('=== test_II5 summary (seed %d, %d fixed + %d random systems) ===' % (seed, len(FIXED), nrand))
    for k in sorted(counters):
        print('%-45s %d' % (k, counters[k]))
    print('time %.0f s' % (time.time() - t0))
    bad = sum(v for k, v in counters.items() if 'FAIL' in k)
    print('RESULT:', 'ALL AGREE' if bad == 0 else 'FAILURES: %d' % bad)


if __name__ == '__main__':
    main()
