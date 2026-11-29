"""
test_II6.py -- referee C.  Proposition II.6 (and Lemmas II.2, II.3, II.4) of Part II against brute force.

For every structure S of every test system:
  bf   := S is pi-non-crossing for at least one of ALL c! strand orders (literal crossing test, Part I 1.1)
  algo := the algorithm of Proposition II.6, implemented exactly as written (rc_lib.algo_II6)
and bf == algo is required.

Additionally, with the option --lemmas (default on for small systems), for every S and every order pi for
which S is non-crossing:
  Lemma II.2 : two links are on the same face  <=>  no pair separates them;
  Lemma II.3 : if S has a single complex, every face has at most one nick;
               in general: a face with two nicks nu, nu' => no pair between [nu+1,nu'+1) and [nu'+1,nu+1);
  Lemma II.4 : for every complex K, succ restricted to K is the cyclic successor map of the order induced
               by pi on K (in particular the cyclic order is the same for all such pi).

usage:  python3 test_II6.py [exhaustive|random|special|all] [seed] [nrandom]
"""
import sys
import random
import time
from itertools import product, combinations_with_replacement
from rc_lib import System, algo_II6, succ_map, faces

LETTERS = 'ACGT'


def check_lemmas(sysm, S, nc_orders, counters):
    """S non-crossing for the orders nc_orders (indices into all_orders())."""
    n = sysm.n
    tau = sysm.partner_map(S)
    comps = sysm.complexes(S)
    succ = succ_map(sysm, S)
    assert succ is not None
    pairs = [sysm.edges[i] for i in S]
    for k in nc_orders:
        order = sysm.all_orders()[k]
        cyc, face_of, nickface = faces(sysm, S, order)
        where = {g: p for p, g in enumerate(cyc)}
        fid = [face_of[cyc[p]] for p in range(n)]
        # ---- Lemma II.2
        # separation signature of link p: for each pair {a,b}: is p in [a,b) (cyclic)?
        sig = []
        for p in range(n):
            s = []
            for (a, b) in pairs:
                pa, pb = where[a], where[b]
                # p in [pa, pb) cyclically
                s.append(((p - pa) % n) < ((pb - pa) % n))
            sig.append(tuple(s))
        for p in range(n):
            for p2 in range(p + 1, n):
                same_face = fid[p] == fid[p2]
                unsep = sig[p] == sig[p2]
                counters['II.2 checks'] += 1
                if same_face != unsep:
                    counters['II.2 FAIL'] += 1
                    print('LEMMA II.2 FAILS', sysm.strands, pairs, order, p, p2)
        # ---- Lemma II.3
        lastset = set(sysm.last)
        nicks = [p for p in range(n) if cyc[p] in lastset]
        for i1 in range(len(nicks)):
            for i2 in range(len(nicks)):
                if i1 == i2:
                    continue
                nu, nu2 = nicks[i1], nicks[i2]
                if fid[nu] != fid[nu2]:
                    continue
                counters['II.3 two-nick faces'] += 1
                # interval [nu+1, nu2+1) and its complement
                I = set()
                p = (nu + 1) % n
                while p != (nu2 + 1) % n:
                    I.add(p)
                    p = (p + 1) % n
                for (a, b) in pairs:
                    if (where[a] in I) != (where[b] in I):
                        counters['II.3 FAIL'] += 1
                        print('LEMMA II.3 FAILS', sysm.strands, pairs, order)
        if len(comps) == 1:
            # every face at most one nick
            seen = {}
            for p in nicks:
                seen[fid[p]] = seen.get(fid[p], 0) + 1
            counters['II.3 connected checks'] += 1
            if any(v > 1 for v in seen.values()):
                counters['II.3 FAIL'] += 1
                print('LEMMA II.3 (connected) FAILS', sysm.strands, pairs, order)
        # ---- Lemma II.4 (per complex, order induced by pi)
        for comp in comps:
            induced = [t for t in order if t in comp]
            for idx, Y in enumerate(induced):
                counters['II.4 checks'] += 1
                if succ[Y] != induced[(idx + 1) % len(induced)]:
                    counters['II.4 FAIL'] += 1
                    print('LEMMA II.4 FAILS', sysm.strands, pairs, order, comp, Y, succ)


def run_system(strands, counters, stats, do_lemmas=True, max_struct=None):
    sysm = System(strands)
    nstruct = 0
    for S in sysm.structures():
        nstruct += 1
        if max_struct is not None and nstruct > max_struct:
            counters['systems truncated'] += 1
            break
        if do_lemmas:
            nc = sysm.noncrossing_orders(S)
            bf = len(nc) > 0
        else:
            bf = sysm.is_unpseudoknotted_bf(S)
        al = algo_II6(sysm, S, stats)
        counters['structures'] += 1
        if bf:
            counters['unpseudoknotted (bf)'] += 1
        ncomp = len(sysm.complexes(S))
        if ncomp > 1:
            counters['structures with >= 2 complexes'] += 1
        if any(sysm.strand_of[sysm.edges[i][0]] == sysm.strand_of[sysm.edges[i][1]] for i in S):
            counters['structures with an intra-strand pair'] += 1
        if bf != al:
            counters['DISAGREEMENTS'] += 1
            print('DISAGREEMENT: system', strands, 'pairs', [sysm.edges[i] for i in S], 'bf', bf, 'algo', al)
        if do_lemmas and bf:
            check_lemmas(sysm, S, nc, counters)
    counters['systems'] += 1
    counters['systems with %d strands' % sysm.c] += 1


class Counter(dict):
    def __missing__(self, k):
        return 0


def all_words(maxlen):
    for L in range(1, maxlen + 1):
        for w in product(LETTERS, repeat=L):
            yield ''.join(w)


def exhaustive(counters, stats):
    """all multisets of strands (as sorted tuples) over ACGT with
       c = 1: length <= 7;  c = 2: total length <= 6;  c = 3: total <= 5;  c = 4: total <= 5 (each <= 2);
    plus all systems over the two-letter alphabet {A,T} (max. pairing) with c <= 5, total length <= 8."""
    t0 = time.time()
    words = list(all_words(7))
    # one strand
    for w in words:
        run_system((w,), counters, stats)
    # two strands, total <= 6
    w5 = [w for w in words if len(w) <= 5]
    for i, a in enumerate(w5):
        for b in w5[i:]:
            if len(a) + len(b) <= 6:
                run_system((a, b), counters, stats)
    # three strands, total <= 5
    w3 = [w for w in words if len(w) <= 3]
    for a, b, c in combinations_with_replacement(w3, 3):
        if len(a) + len(b) + len(c) <= 5:
            run_system((a, b, c), counters, stats)
    # four strands, each <= 2, total <= 5
    w2 = [w for w in words if len(w) <= 2]
    for tup in combinations_with_replacement(w2, 4):
        if sum(map(len, tup)) <= 5:
            run_system(tup, counters, stats)
    print('  [ACGT exhaustive part done, %.0f s]' % (time.time() - t0), flush=True)
    # two-letter alphabet AT: many pairs, many pseudoknots
    at = [''.join(w) for L in range(1, 6) for w in product('AT', repeat=L)]
    for c in range(2, 6):
        for tup in combinations_with_replacement(at, c):
            if sum(map(len, tup)) <= 8:
                run_system(tup, counters, stats, do_lemmas=(c <= 4))
    print('  [AT exhaustive part done, %.0f s]' % (time.time() - t0), flush=True)


def random_systems(counters, stats, seed, nsys):
    rng = random.Random(seed)
    t0 = time.time()
    done = 0
    while done < nsys:
        c = rng.randint(2, 6)
        total = rng.randint(max(c, 6), 11)
        # random composition of total into c positive parts
        cuts = sorted(rng.sample(range(1, total), c - 1))
        lens = [b - a for a, b in zip([0] + cuts, cuts + [total])]
        mode = rng.random()
        if mode < 0.4:
            alphabet = 'ACGT'
        elif mode < 0.7:
            alphabet = rng.choice(['AT', 'CG'])
        elif mode < 0.85:
            alphabet = rng.choice(['ATC', 'ATG', 'CGA', 'CGT'])
        else:
            alphabet = 'AATTCG'
        strands = tuple(''.join(rng.choice(alphabet) for _ in range(L)) for L in lens)
        sysm = System(strands)
        if sysm.E == 0:
            continue
        if sysm.E > 26:      # keep the bitmask tables and the number of structures manageable
            continue
        run_system(strands, counters, stats, do_lemmas=(c <= 4 and total <= 9), max_struct=6000)
        done += 1
        if done % 100 == 0:
            print('  [%d random systems, %.0f s, %d structures]' % (done, time.time() - t0, counters['structures']),
                  flush=True)


SPECIAL = [
    # disconnected polymer graphs, strands with no pairs, strands paired only with themselves,
    # identical strands, single strand, hairpins inside strands
    ('ATAT',), ('GCGCAT',), ('AATT', 'AATT'), ('AATT', 'AATT', 'AATT'), ('AT', 'AT', 'AT', 'AT'),
    ('A', 'T', 'A', 'T', 'A', 'T'), ('AT', 'CG', 'AT', 'CG'), ('ACGT', 'ACGT'), ('ACGT', 'ACGT', 'A'),
    ('AAT', 'ATT', 'C', 'G'), ('ATA', 'TAT', 'ATA'), ('AATT', 'CCGG', 'AC'), ('AA', 'TT', 'AA', 'TT'),
    ('A', 'A', 'T', 'T', 'AT'), ('AAA', 'T', 'T', 'T'), ('AGA', 'T', 'T', 'C'), ('AGAGA', 'TT', 'T', 'C', 'C'),
    ('ATTA', 'TAAT'), ('AT', 'TA', 'AT'), ('GGAACC', 'TT'), ('GAC', 'GAC', 'GAC'), ('TATA', 'A', 'T', 'A', 'T'),
    ('AAAA', 'TT', 'TT'), ('AAAA', 'T', 'T', 'T', 'T'), ('ATAT', 'ATAT', 'AT'), ('C', 'G', 'C', 'G', 'C', 'G'),
    ('AC', 'GT', 'AC', 'GT', 'A'), ('ATG', 'CAT', 'ATG', 'C'), ('A', 'T', 'C', 'G', 'AT', 'CG'),
]


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 20261129
    nrand = int(sys.argv[3]) if len(sys.argv) > 3 else 600
    counters = Counter()
    stats = {}
    t0 = time.time()
    if what in ('special', 'all'):
        for s in SPECIAL:
            run_system(s, counters, stats)
        print('special systems done: %d systems, %d structures, %.0f s' %
              (counters['systems'], counters['structures'], time.time() - t0), flush=True)
    if what in ('exhaustive', 'all'):
        exhaustive(counters, stats)
        print('exhaustive part done: %d systems, %d structures, %.0f s' %
              (counters['systems'], counters['structures'], time.time() - t0), flush=True)
    if what in ('random', 'all'):
        random_systems(counters, stats, seed, nrand)
    print()
    print('=== test_II6 summary (mode %s, seed %d, nrandom %d) ===' % (what, seed, nrand))
    for k in sorted(counters):
        print('%-45s %d' % (k, counters[k]))
    print('rejection branches of the algorithm:', stats)
    print('time %.0f s' % (time.time() - t0))
    bad = counters['DISAGREEMENTS'] + counters['II.2 FAIL'] + counters['II.3 FAIL'] + counters['II.4 FAIL']
    print('RESULT:', 'ALL AGREE' if bad == 0 else 'FAILURES: %d' % bad)


if __name__ == '__main__':
    main()
