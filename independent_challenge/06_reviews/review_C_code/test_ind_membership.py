"""
test_ind_membership.py -- referee C.  Test of the REPAIR proposed in the report for the gap
"the number of classes of unpseudoknotted structures (strands of equal sequence indistinguishable) is in #P".

Claim tested.  For S in Omega(s) and a complex K of S, let succ be the map of Lemma II.4 (Part II) and, for
a strand Y of K, code_Y(K) := (the words of Y, succ(Y), succ^2(Y), ...; the pairs of K written as
((slot, position), (slot, position)) with slot = index in this rotation).  code(K) := min_Y code_Y(K).
inv(S) := sorted list of code(K) over the complexes K.  Then
  (i)  inv(S) = inv(S')  <=>  S' = f(S) for a permutation f of the strands preserving sequences;
  (iii) [added after the authors inserted Corollary 10.1-ind] the Cauchy-Frobenius count: for every K,
       |Gamma_s| * #{classes with K pairs} = #{(gamma, S) : S in Omega(s), |S| = K, gamma.S = S}.
  (ii) the structure S_can(S) obtained from inv(S) by giving the slots, in order, the smallest unused strand
       index with the right word, lies in the class of S, and exactly one member S of every class has
       S = S_can(S).   (So "S in Omega(s), |S| = K, S = S_can(S)" is a polynomial-time predicate with exactly
       one witness per class: the number of classes with K pairs is in #P.)

The classes are computed literally (minimum over ALL sequence-preserving permutations of the strands).

usage: python3 test_ind_membership.py [seed] [nrandom]
"""
import sys
import random
import time
from itertools import permutations, product
from rc_lib import System, succ_map


def seq_perms(strands):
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


def tb(sysm, S):
    return frozenset(frozenset(((sysm.strand_of[a], a - sysm.first[sysm.strand_of[a]]),
                                (sysm.strand_of[b], b - sysm.first[sysm.strand_of[b]])))
                     for (a, b) in (sysm.edges[i] for i in S))


def invariant(sysm, S):
    succ = succ_map(sysm, S)
    pairs = tb(sysm, S)
    codes = []
    for comp in sysm.complexes(S):
        best = None
        for Y in comp:
            order = [Y]
            Z = succ[Y]
            while Z != Y:
                order.append(Z)
                Z = succ[Z]
            assert set(order) == set(comp)
            slot = {t: i for i, t in enumerate(order)}
            words = tuple(sysm.strands[t] for t in order)
            pp = []
            for e in pairs:
                (t1, i1), (t2, i2) = tuple(e)
                if t1 in slot:
                    pp.append(tuple(sorted(((slot[t1], i1), (slot[t2], i2)))))
            code = (words, tuple(sorted(pp)))
            if best is None or code < best:
                best = code
        codes.append(best)
    return tuple(sorted(codes))


def canonical_rep(sysm, inv):
    used = set()
    out = set()
    for (words, pp) in inv:
        assign = []
        for wd in words:
            t = min(t for t in range(sysm.c) if sysm.strands[t] == wd and t not in used)
            used.add(t)
            assign.append(t)
        for ((s1, i1), (s2, i2)) in pp:
            out.add(frozenset(((assign[s1], i1), (assign[s2], i2))))
    return frozenset(out)


def run(strands, cnt):
    sysm = System(strands)
    perms = seq_perms(strands)
    cls_of = {}
    inv_of = {}
    canon_count = {}
    for S in sysm.structures():
        if not sysm.is_unpseudoknotted_bf(S):
            continue
        P = tb(sysm, S)
        # literal class
        best = None
        for f in perms:
            img = tuple(sorted(tuple(sorted(((f[t1], i1), (f[t2], i2)))) for ((t1, i1), (t2, i2)) in map(tuple, P)))
            if best is None or img < best:
                best = img
        inv = invariant(sysm, S)
        cls_of[P] = best
        inv_of[P] = inv
        if canonical_rep(sysm, inv) == P:
            canon_count[best] = canon_count.get(best, 0) + 1
        cnt['structures'] += 1
    classes = set(cls_of.values())
    # (i): inv constant on classes and different on different classes
    m1 = {}
    for P in cls_of:
        m1.setdefault(cls_of[P], set()).add(inv_of[P])
    if any(len(v) != 1 for v in m1.values()):
        cnt['FAIL'] += 1
        print('FAIL: invariant not constant on a class', strands)
    if len({next(iter(v)) for v in m1.values()}) != len(classes):
        cnt['FAIL'] += 1
        print('FAIL: two classes with the same invariant', strands)
    # (ii)
    if set(canon_count) != classes or any(v != 1 for v in canon_count.values()):
        cnt['FAIL'] += 1
        print('FAIL: canonical representative', strands)
    # (iii) Cauchy-Frobenius count used in Corollary 10.1-ind (Part IV): for every K,
    #       |Gamma_s| * #classes with K pairs = #{(gamma, S): S in Omega(s), |S| = K, gamma.S = S}
    fixed = {}
    for P in cls_of:
        K = len(P)
        for f in perms:
            img = frozenset(frozenset(((f[t1], i1), (f[t2], i2))) for ((t1, i1), (t2, i2)) in map(tuple, P))
            if img == P:
                fixed[K] = fixed.get(K, 0) + 1
    percls = {}
    for c in classes:
        percls[len(c)] = percls.get(len(c), 0) + 1
    for K in set(fixed) | set(percls):
        cnt['Burnside checks'] += 1
        if fixed.get(K, 0) != len(perms) * percls.get(K, 0):
            cnt['FAIL'] += 1
            print('FAIL: Burnside count', strands, K)
    cnt['classes'] += len(classes)
    cnt['systems'] += 1
    if len(perms) > 1:
        cnt['systems with a non-trivial symmetry group'] += 1


FIXED = [
    ('AT', 'AT'), ('AT', 'AT', 'AT'), ('AAT', 'AAT', 'T', 'T'), ('A', 'A', 'T', 'T'), ('AT', 'TA', 'AT', 'TA'),
    ('ATAT', 'ATAT'), ('AA', 'AA', 'TT', 'TT'), ('A', 'TG', 'A'), ('AGA', 'TG', 'TGG', 'C', 'C', 'A'),
    ('ACGT', 'ACGT'), ('GC', 'GC', 'GC'), ('ATA', 'TAT', 'ATA', 'TAT'), ('AT', 'AT', 'CG', 'CG'),
    ('A', 'A', 'A', 'TTT'), ('AAGAA', 'TT', 'TT', 'C'), ('AAGAA', 'TT', 'TT', 'C', 'A'), ('TA', 'TA', 'TA', 'A'),
]


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 11
    nrand = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    cnt = {'structures': 0, 'classes': 0, 'systems': 0, 'FAIL': 0, 'systems with a non-trivial symmetry group': 0, 'Burnside checks': 0}
    t0 = time.time()
    for s in FIXED:
        run(s, cnt)
    rng = random.Random(seed)
    done = 0
    while done < nrand:
        # systems with repeated strands
        nd = rng.randint(1, 3)
        alphabet = rng.choice(['AT', 'AT', 'ACGT', 'CG', 'ATG'])
        distinct = [''.join(rng.choice(alphabet) for _ in range(rng.randint(1, 3))) for _ in range(nd)]
        strands = []
        for wd in distinct:
            strands.extend([wd] * rng.randint(1, 3))
        if len(strands) > 6 or sum(map(len, strands)) > 10:
            continue
        rng.shuffle(strands)
        sysm = System(tuple(strands))
        if sysm.E == 0 or sysm.E > 20:
            continue
        run(tuple(strands), cnt)
        done += 1
    print('=== test_ind_membership (seed %d, %d fixed + %d random systems) ===' % (seed, len(FIXED), nrand))
    for k, v in cnt.items():
        print('%-45s %d' % (k, v))
    print('time %.0f s' % (time.time() - t0))
    print('RESULT:', 'ALL AGREE' if cnt['FAIL'] == 0 else 'FAILURES')


if __name__ == '__main__':
    main()
