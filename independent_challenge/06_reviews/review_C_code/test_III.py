"""
test_III.py -- referee C.  Part III checks by computation.

(a) small enumerations quoted in Part III:
      PF(CCGG) = 6 + theta, PF(CCAGG), PF(CCAAAGG) in the stacking model with pseudoknots
      ([DSW] Def. 9 with pairs written (i, j), i < j); (A, T): 1 + theta; TCAAAA vs ATCG at x = 2;
      the theta = 1 formula of the Remark in Part IV (number of all structures of one strand).
(b) Theorem III.5: the model M_theta is implemented literally; for small CNF formulas the level counts of
    ALL unpseudoknotted structures of the well-formed strand are enumerated and compared with the proof:
      sum_S X^{eps(S)} = 2^n q+(X) - (2^n - #SAT) q(X) + (|Omega| - 2^n kappa) X^{-1},
      N_{e*} = c * #SAT,  max level = e* iff satisfiable.
(c) Theorem III.2: the decoding algorithm with the parameters of the proof (M, G, Bd, H*, Phi, A, p*, p**),
    an exact-integer LLL (verified a posteriori to be LLL-reduced with exact rational Gram-Schmidt), on
    random count vectors and on real stacking-model instances, theta = e^alpha.  The constant C of (TM)
    (Cijsouw's C_4(alpha)) is NOT known explicitly; the demonstration uses an ASSUMED value of C.  This
    checks the construction (lattice, bounds, rounding, recovery), not the transcendence measure.

usage: python3 test_III.py
"""
import sys
import time
import random
from fractions import Fraction
from itertools import product, combinations
from math import comb, factorial, log
from rc_lib import System, pstrip

t_start = time.time()
FAILS = 0


def fail(msg):
    global FAILS
    FAILS += 1
    print('FAIL:', msg)


# ------------------------------------------------------------------------------------------------
# (a) enumerations
# ------------------------------------------------------------------------------------------------
def all_structures_single(strand, min_gap=0):
    """all structures (pseudoknots allowed) of one strand; pairs (i, j), i < j, 1-based, j - i > min_gap."""
    sysm = System((strand,), min_gap=min_gap)
    for S in sysm.structures():
        yield frozenset((a + 1, b + 1) for (a, b) in (sysm.edges[i] for i in S))


def bps(S):
    return sum(1 for (i, j) in S if (i + 1, j - 1) in S)


def bps_levels(strand, min_gap=0):
    lev = {}
    for S in all_structures_single(strand, min_gap):
        k = bps(S)
        lev[k] = lev.get(k, 0) + 1
    return lev


def part_a():
    print('--- (a) enumerations ---')
    for strand, gap in (('CCGG', 0), ('CCAGG', 0), ('CCAGG', 1), ('CCAAAGG', 0), ('CCAAAGG', 3)):
        lev = bps_levels(strand, gap)
        print('  stacking model, pseudoknots allowed, %-8s (pairs need j - i > %d): level counts %s'
              % (strand, gap, dict(sorted(lev.items()))))
        if lev != {0: 6, 1: 1}:
            fail('PF(%s) is not 6 + theta' % strand)
    # the reading in which pairs are unordered would make an adjacent pair (i, i+1) stack with itself:
    S_un = 0
    lev = {}
    for S in all_structures_single('CCGG'):
        sym = set(S) | {(j, i) for (i, j) in S}
        k = sum(1 for (i, j) in S if (i + 1, j - 1) in sym)
        lev[k] = lev.get(k, 0) + 1
    print('  (for comparison: if pairs were unordered, CCGG would have level counts %s -- not used by [DSW])'
          % dict(sorted(lev.items())))
    # base-pair model, unpseudoknotted
    for strands in (('A', 'T'), ('TCAAAA',), ('ATCG',), ('AAAA', 'T')):
        sysm = System(strands)
        Z = []
        for S in sysm.structures():
            if sysm.is_unpseudoknotted_bf(S):
                while len(Z) <= len(S):
                    Z.append(0)
                Z[len(S)] += 1
        val2 = sum(c * 2 ** k for k, c in enumerate(Z))
        print('  base-pair model, unpseudoknotted, %-12s: Z_x coefficients %s, value at x = 2: %d' % (strands, Z, val2))
        if strands == ('A', 'T') and Z != [1, 1]:
            fail('(A,T)')
        if strands == ('TCAAAA',) and Z != [1, 4]:
            fail('TCAAAA')
        if strands == ('ATCG',) and Z != [1, 2, 1]:
            fail('ATCG')
        if strands == ('AAAA', 'T') and Z != [1, 4]:
            fail('(A^{N-1},T)')
    # theta = 1, (H2): number of all structures of one strand
    rng = random.Random(3)
    for _ in range(40):
        L = rng.randint(1, 9)
        w = ''.join(rng.choice('ACGT') for _ in range(L))
        cnt = sum(1 for _ in all_structures_single(w))
        nA, nT, nC, nG = (w.count(ch) for ch in 'ATCG')
        f = (sum(comb(nA, k) * comb(nT, k) * factorial(k) for k in range(min(nA, nT) + 1)) *
             sum(comb(nC, k) * comb(nG, k) * factorial(k) for k in range(min(nC, nG) + 1)))
        if cnt != f:
            fail('theta=1 structure count for %s' % w)
    print('  number of all structures of a strand = (sum_k C(nA,k)C(nT,k)k!)(sum_k C(nC,k)C(nG,k)k!): 40 random strands OK')


# ------------------------------------------------------------------------------------------------
# (b) Theorem III.5
# ------------------------------------------------------------------------------------------------
def poly_mul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def unpk_structures_single(strand):
    """all unpseudoknotted structures of one strand (Definition 2 of [DSW]), as frozensets of 0-based pairs."""
    n = len(strand)
    comp = {('A', 'T'), ('T', 'A'), ('C', 'G'), ('G', 'C')}
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def rec(i, j):
        # all non-crossing structures on positions i..j-1, as tuple of frozensets
        if j - i <= 1:
            return (frozenset(),)
        res = list(rec(i + 1, j))          # i unpaired
        for k in range(i + 1, j):
            if (strand[i], strand[k]) in comp:
                for inner in rec(i + 1, k):
                    for outer in rec(k + 1, j):
                        res.append(inner | outer | {(i, k)})
        return tuple(res)

    return rec(0, n)


def model_M_theta(minpoly):
    """data of Step 1 for the minimal polynomial p (list of integer coefficients, low degree first)."""
    q = poly_mul([-1, 1], minpoly)
    if q[-1] < 0:
        q = [-c for c in q]                 # the degree of q belongs to supp q+
    qp = [max(c, 0) for c in q]
    qm = [max(-c, 0) for c in q]
    kappa = sum(qp)
    assert kappa == sum(qm) and kappa >= 1
    eplus = [e for e, c in enumerate(qp) for _ in range(c)]
    eminus = [e for e, c in enumerate(qm) for _ in range(c)]
    rho = (kappa - 1).bit_length()         # ceil(log2 kappa)
    return dict(q=q, qp=qp, qm=qm, kappa=kappa, eplus=eplus, eminus=eminus, rho=rho, epad=-1)


def eps_M(model, u, n, phi, S, t):
    """epsilon(S) for the well-formed strand u (GAC)^t, t = n + rho; S a frozenset of 0-based pairs."""
    L = len(u)
    d = [(L + 3 * i, L + 3 * i + 2) for i in range(t)]
    if not S <= set(d):
        return model['epad']
    a = tuple(1 if d[i] in S else 0 for i in range(n))
    iota = sum((1 if d[n + i] in S else 0) << i for i in range(model['rho']))
    if iota >= model['kappa']:
        return model['epad']
    return model['eplus'][iota] if phi(a) else model['eminus'][iota]


def part_b():
    print('--- (b) Theorem III.5: the model M_theta ---')
    thetas = [('theta = 2', [-2, 1]), ('theta = 1', [-1, 1]), ('theta = 3/2', [-3, 2]),
              ('theta = sqrt 2', [-2, 0, 1]), ('theta = golden ratio', [-1, -1, 1]), ('theta = 1/2', [-1, 2])]
    # small CNF formulas: (name, n, clauses) ; clause = list of (var, sign)
    formulas = [
        ('x1', 1, [[(0, 1)]]),
        ('x1 & ~x1', 1, [[(0, 1)], [(0, 0)]]),
        ('(x1|x2)', 2, [[(0, 1), (1, 1)]]),
        ('(x1|x2)&(~x1|~x2)', 2, [[(0, 1), (1, 1)], [(0, 0), (1, 0)]]),
        ('x1&x2&~x1', 2, [[(0, 1)], [(1, 1)], [(0, 0)]]),
        ('(x1|~x2)&(x2|x3)', 3, [[(0, 1), (1, 0)], [(1, 1), (2, 1)]]),
        ('x1&~x2&x3', 3, [[(0, 1)], [(1, 0)], [(2, 1)]]),
    ]
    encodings = ['A', 'AT', 'TTA', 'ATAT']     # arbitrary stand-ins for "the encoding u of phi" (letters A, T)
    nchecks = 0
    for (tname, mp) in thetas:
        model = model_M_theta(mp)
        estar = len(model['q']) - 1
        c_lead = model['qp'][estar]
        assert c_lead >= 1 and model['qm'][estar] == 0
        for fi, (fname, n, clauses) in enumerate(formulas):
            t = n + model['rho']
            if t > 5:
                continue

            def phi(a, clauses=clauses):
                return all(any(a[v] == sgn for (v, sgn) in cl) for cl in clauses)

            nsat = sum(1 for a in product((0, 1), repeat=n) if phi(a))
            u = encodings[fi % len(encodings)]
            strand = u + 'GAC' * t
            structs = unpk_structures_single(strand)
            omega = len(structs)
            # cross-check |Omega| against brute force (rc_lib) for the short ones
            if len(strand) <= 11:
                sysm = System((strand,))
                bfcount = sum(1 for S in sysm.structures() if sysm.is_unpseudoknotted_bf(S))
                if bfcount != omega:
                    fail('unpseudoknotted count of %s' % strand)
            lev = {}
            for S in structs:
                e = eps_M(model, u, n, phi, S, t)
                lev[e] = lev.get(e, 0) + 1
            # predicted: 2^n q+(X) - (2^n - nsat) q(X) + (omega - 2^n kappa) X^{-1}
            pred = {}
            for e, cc in enumerate(model['qp']):
                pred[e] = pred.get(e, 0) + (2 ** n) * cc
            for e, cc in enumerate(model['q']):
                pred[e] = pred.get(e, 0) - (2 ** n - nsat) * cc
            pred[-1] = pred.get(-1, 0) + omega - 2 ** n * model['kappa']
            pred = {e: v for e, v in pred.items() if v != 0}
            lev = {e: v for e, v in lev.items() if v != 0}
            nchecks += 1
            if lev != pred:
                fail('level counts of M_theta: %s, %s: %s vs %s' % (tname, fname, lev, pred))
            if lev.get(estar, 0) != c_lead * nsat:
                fail('N_{e*} != c #SAT: %s %s' % (tname, fname))
            if (max(lev) == estar) != (nsat > 0):
                fail('max level: %s %s' % (tname, fname))
        # q(theta) = 0 and q+(1) = q-(1)
        print('  %-22s q = %s, q+ = %s, q- = %s, kappa = %d, rho = %d, e* = %d, c = %d'
              % (tname, model['q'], model['qp'], model['qm'], model['kappa'], model['rho'], estar, c_lead))
    print('  level counts of ALL unpseudoknotted structures agree with the proof in %d (theta, formula) cases' % nchecks)


# ------------------------------------------------------------------------------------------------
# (c) Theorem III.2
# ------------------------------------------------------------------------------------------------
def lll_integral(basis):
    """Cohen, Algorithm 2.6.7 (integral LLL, delta = 3/4).  basis: list of integer row vectors, linearly
    independent.  Returns the reduced basis."""
    b = [list(v) for v in basis]
    n = len(b)

    def dot(u, v):
        return sum(x * y for x, y in zip(u, v))

    d = [0] * (n + 1)          # d[0] = 1, d[i] for i = 1..n
    d[0] = 1
    lam = [[0] * (n + 1) for _ in range(n + 1)]   # lam[i][j], 1-based
    B = [None] + b             # 1-based
    k = 2
    kmax = 1
    d[1] = dot(B[1], B[1])

    def red(k, l):
        if abs(2 * lam[k][l]) > d[l]:
            # q = nearest integer to lam[k][l] / d[l]
            qq = (2 * lam[k][l] + d[l]) // (2 * d[l])
            B[k] = [x - qq * y for x, y in zip(B[k], B[l])]
            lam[k][l] -= qq * d[l]
            for i in range(1, l):
                lam[k][i] -= qq * lam[l][i]

    def swap(k):
        B[k], B[k - 1] = B[k - 1], B[k]
        for j in range(1, k - 1):
            lam[k][j], lam[k - 1][j] = lam[k - 1][j], lam[k][j]
        lm = lam[k][k - 1]
        Bn = (d[k - 2] * d[k] + lm * lm) // d[k - 1]
        for i in range(k + 1, kmax + 1):
            t = lam[i][k]
            lam[i][k] = (d[k] * lam[i][k - 1] - lm * t) // d[k - 1]
            lam[i][k - 1] = (Bn * t + lm * lam[i][k]) // d[k]
        d[k - 1] = Bn

    while k <= n:
        if k > kmax:
            kmax = k
            for j in range(1, k + 1):
                u = dot(B[k], B[j])
                for i in range(1, j):
                    u = (d[i] * u - lam[k][i] * lam[j][i]) // d[i - 1]
                if j < k:
                    lam[k][j] = u
                else:
                    d[k] = u
                    assert u != 0
        while True:
            red(k, k - 1)
            if 4 * d[k] * d[k - 2] < 3 * d[k - 1] * d[k - 1] - 4 * lam[k][k - 1] * lam[k][k - 1]:
                swap(k)
                k = max(2, k - 1)
            else:
                for l in range(k - 2, 0, -1):
                    red(k, l)
                k += 1
                break
    return B[1:]


def is_lll_reduced(b):
    """exact check (rational Gram-Schmidt): size-reduced and Lovasz condition with delta = 3/4."""
    n = len(b)
    bs = []
    mu = [[Fraction(0)] * n for _ in range(n)]
    norms = []
    for i in range(n):
        v = [Fraction(x) for x in b[i]]
        for j in range(i):
            mu[i][j] = sum(Fraction(x) * y for x, y in zip(b[i], bs[j])) / norms[j]
            v = [x - mu[i][j] * y for x, y in zip(v, bs[j])]
        bs.append(v)
        norms.append(sum(x * x for x in v))
    for i in range(n):
        for j in range(i):
            if abs(mu[i][j]) > Fraction(1, 2):
                return False
    for i in range(1, n):
        if norms[i] < (Fraction(3, 4) - mu[i][i - 1] ** 2) * norms[i - 1]:
            return False
    return True


def exp_rational(alpha, bits):
    """a Fraction within 2^-bits of e^alpha (alpha a Fraction, |alpha| <= 4)."""
    assert abs(alpha) <= 4
    term = Fraction(1)
    s = Fraction(0)
    k = 0
    # remainder after K terms <= |alpha|^K/K! * 2 once K > 2|alpha|
    bound = Fraction(1, 2 ** (bits + 2))
    while True:
        s += term
        k += 1
        term = term * alpha / k
        if k > 2 * abs(alpha) + 2 and abs(term) * 2 < bound:
            break
    # truncate to a dyadic rational
    den = 2 ** (bits + 4)
    return Fraction((s.numerator * den) // s.denominator, den)


def ceil_log2_frac(x):
    """ceil(log2 x) for a positive Fraction / int."""
    x = Fraction(x)
    e = 0
    while Fraction(2) ** e < x:
        e += 1
    while e > -10000 and Fraction(2) ** (e - 1) >= x:
        e -= 1
    return e


def decode_params(K, h, C, theta_minus, theta_plus):
    """the parameters of the proof of Theorem III.2, as integer upper bounds."""
    D = 2 * K
    M = D + 2
    G = 2 * (D + 1) * 2 ** h + 3
    Bd = 2 ** ((M - 1 + 1) // 2) * G                      # >= 2^{(M-1)/2} G
    Hs = Bd * (2 ** h + 1)
    lnHs_ub = Hs.bit_length() * 0.6931471805599454        # >= ln H*
    expo_bits = int(C * D * D * (D + lnHs_ub) / 0.6931471805599453) + 2   # 2^expo_bits >= e^{C D^2 (D + ln H*)}
    T0 = max(theta_plus, Fraction(1))
    T0K = -((-(T0 ** K).numerator) // (T0 ** K).denominator)            # ceil
    A = (D + 5) * Bd * T0K * 2 ** expo_bits
    pstar = (A - 1).bit_length()                          # ceil(log2 A)
    p0 = 0
    while Fraction(1, 2 ** p0) > theta_minus / 2:
        p0 += 1
    T1 = max(2 * theta_plus, 2 / theta_minus, Fraction(1))
    pss = p0 + ceil_log2_frac(2 * A * K * T1 ** (K + 1))
    return dict(D=D, M=M, G=G, Bd=Bd, Hs=Hs, A=A, pstar=pstar, pss=pss)


def round_frac(x):
    x = Fraction(x)
    return (2 * x.numerator + x.denominator) // (2 * x.denominator)


def decode(K, h, z, theta_tilde, prm):
    """the algorithm of Theorem III.2.  Returns the list (N_{-K}, ..., N_K) or None."""
    D, A = prm['D'], prm['A']
    q = []
    for l in range(D + 1):
        e = l - K
        q.append(round_frac(A * theta_tilde ** e) if e != 0 else A)
    qz = round_frac(A * z)
    rows = []
    for l in range(D + 1):
        row = [0] * (D + 3)
        row[l] = 1
        row[D + 2] = q[l]
        rows.append(row)
    row = [0] * (D + 3)
    row[D + 1] = 1
    row[D + 2] = qz
    rows.append(row)
    red = lll_integral(rows)
    assert is_lll_reduced(red), 'LLL output is not reduced'
    v = red[0]
    a, y = v[:D + 1], v[D + 1]
    # the bounds claimed in the proof for the LLL vector
    norm2 = sum(x * x for x in v)
    info = dict(norm_ok=(norm2 <= prm['Bd'] ** 2), y=y)
    if y == 0:
        return None, info
    out = []
    for al in a:
        if (-al) % y != 0:
            return None, info
        out.append((-al) // y)
    return out, info


def part_c():
    print('--- (c) Theorem III.2: decoding one value (ASSUMED constant C; see docstring) ---')
    rng = random.Random(2026)
    cases = [
        # (alpha, theta_minus, theta_plus, C, K, h, trials)
        (Fraction(1), Fraction(27, 10), Fraction(28, 10), 1, 1, 4, 6),
        (Fraction(1), Fraction(27, 10), Fraction(28, 10), 1, 2, 6, 6),
        (Fraction(1), Fraction(27, 10), Fraction(28, 10), 1, 3, 8, 3),
        (Fraction(1, 3), Fraction(13, 10), Fraction(14, 10), 1, 2, 6, 4),
        (Fraction(-1, 2), Fraction(6, 10), Fraction(61, 100), 1, 2, 5, 4),
        (Fraction(1), Fraction(27, 10), Fraction(28, 10), 2, 2, 6, 2),
    ]
    for (alpha, tm, tp, C, K, h, trials) in cases:
        prm = decode_params(K, h, C, tm, tp)
        theta_hi = exp_rational(alpha, prm['pss'] + prm['pstar'] + 200)     # "true" theta, very precise
        assert tm <= theta_hi <= tp
        ok = 0
        t0 = time.time()
        for tr in range(trials):
            if tr == 0:
                N = [2 ** h] * (2 * K + 1)                 # extreme: all counts maximal
            elif tr == 1:
                N = [0] * (2 * K) + [1]                    # extreme: a single structure
            else:
                N = [rng.randint(0, 2 ** h) for _ in range(2 * K + 1)]
            Z = sum(Nk * theta_hi ** (k - K) for k, Nk in enumerate(N))
            # oracle answer: error just below 2^{-p*}, sign alternating
            err = Fraction(9, 10) * Fraction(1, 2 ** prm['pstar']) * (1 if tr % 2 == 0 else -1)
            z = Z + err
            # theta~: error just below 2^{-p**}
            theta_tilde = theta_hi + Fraction(9, 10) * Fraction(1, 2 ** prm['pss']) * (-1 if tr % 2 == 0 else 1)
            out, info = decode(K, h, z, theta_tilde, prm)
            if out == N and info['norm_ok']:
                ok += 1
            else:
                fail('decoding: alpha=%s K=%d h=%d N=%s out=%s info=%s' % (alpha, K, h, N, out, info))
        print('  theta = e^(%s), assumed C = %d, K = %d, h = %d: lattice rank %d, p* = %d bits, p** = %d bits; '
              'decoded %d/%d count vectors (errors 0.9*2^-p*, 0.9*2^-p**)   [%.1f s]'
              % (alpha, C, K, h, prm['M'], prm['pstar'], prm['pss'], ok, trials, time.time() - t0), flush=True)
    # real instances: stacking model with pseudoknots, parameters K = floor(n/2), h = ceil(n log2 n) as in III.1
    for strand in ('CCGG', 'CCGGCG', 'GGCACC'):
        n = len(strand)
        K = n // 2
        h = int(n * log(n, 2)) + 1
        lev = bps_levels(strand)
        N = [0] * (2 * K + 1)
        for k, cnt in lev.items():
            N[k + K] = cnt
        alpha = Fraction(1)
        prm = decode_params(K, h, 1, Fraction(27, 10), Fraction(28, 10))
        theta_hi = exp_rational(alpha, prm['pss'] + prm['pstar'] + 200)
        Z = sum(Nk * theta_hi ** (k - K) for k, Nk in enumerate(N))
        z = Z - Fraction(9, 10) * Fraction(1, 2 ** prm['pstar'])
        theta_tilde = theta_hi + Fraction(9, 10) * Fraction(1, 2 ** prm['pss'])
        t0 = time.time()
        out, info = decode(K, h, z, theta_tilde, prm)
        good = (out == N)
        if not good:
            fail('decoding real instance %s' % strand)
        print('  stacking model, strand %s (n = %d, K = %d, h = %d), theta = e, assumed C = 1: p* = %d bits; '
              'level counts %s recovered from one value: %s   [%.1f s]'
              % (strand, n, K, h, prm['pstar'], dict(sorted(lev.items())), good, time.time() - t0), flush=True)
    # what the proof predicts cannot work: an algebraic theta (here theta = 2) -- the same procedure returns
    # a wrong vector for some inputs because count vectors N and N + q give the same value
    K, h = 2, 6
    prm = decode_params(K, h, 1, Fraction(2), Fraction(2))
    theta = Fraction(2)
    wrong = 0
    tot = 0
    for tr in range(6):
        N = [rng.randint(0, 2 ** h) for _ in range(2 * K + 1)]
        Z = sum(Nk * theta ** (k - K) for k, Nk in enumerate(N))
        out, info = decode(K, h, Z, theta, prm)
        tot += 1
        if out != N:
            wrong += 1
    print('  control with the algebraic theta = 2 (exact value, exact theta): %d/%d count vectors NOT recovered '
          '(expected: (TM) fails)' % (wrong, tot))


# ------------------------------------------------------------------------------------------------
# (d) Lemma III.6: the numerical series bound
# ------------------------------------------------------------------------------------------------
def part_d():
    print('--- (d) Lemma III.6: the series ---')
    from math import exp
    for C in (4, 5, 8):
        s = 0.0
        for d in range(1, 60):
            inner = sum(H ** (d + 1 - C * d) for H in range(1, 20000))
            s += 2 * d * 3 ** (d + 1) * exp(-C * d * d) * inner
        qq = 3 * exp(-C)
        print('  C = %d: sum_d sum_H (3H)^{d+1} 2d e^{-Cd^2} H^{-Cd} ~ %.3e  <=  12q/(1-q)^2 = %.3e  <=  144 e^{-C} = %.3e'
              % (C, s, 12 * qq / (1 - qq) ** 2, 144 * exp(-C)))
        if not (s <= 12 * qq / (1 - qq) ** 2 <= 144 * exp(-C)):
            fail('Lemma III.6 series, C = %d' % C)


if __name__ == '__main__':
    part_a()
    part_b()
    part_d()
    part_c()
    print()
    print('time %.0f s' % (time.time() - t_start))
    print('RESULT:', 'ALL CHECKS PASSED' if FAILS == 0 else 'FAILURES: %d' % FAILS)
