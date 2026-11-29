#!/usr/bin/env python3
"""
t5_bruteforce_chain.py -- REVIEW_B: is the chain used in §8 right?

      Y := sum_{r=0}^{m-1} sum_{s=0}^{W} kappa_{r,s} Z(r,s)      (step 4 of the algorithm, Lemma 3.5)
         =  sum_{beta:[k]->[m]} prod_b r_b! x^{2 r_b} Psi_x(W_b - 2 r_b, r_b; B_b - 2 r_b)   (Prop. 4.2)

Here Z(r,s) = Z_x(S(B; w; r, s)) is computed by BRUTE FORCE FROM THE DEFINITIONS OF §1.1 ONLY:
all sets of complementary pairs with every base in at most one pair, and "unpseudoknotted" decided by
searching for a strand order pi without crossing pairs.  Lemmas 2.1, 2.2, 3.2 and Propositions 3.4, 4.2
are NOT used by the enumerator.  Two elementary facts are used to keep it feasible:
  (i)  strands without any pair can be deleted (they do not change the relative order of the others);
  (ii) the one-letter probe strands of the same letter are interchangeable (relabelling strands maps
       structures to structures and orders to orders), so we enumerate "reduced" structures (which
       T's / G's carry a probe) and multiply by the number [s]_i [r]_i' of injective labellings.
Both are validated below against a fully naive enumeration (labelled probes, ALL strand orders, no
pruning) on the smallest systems.

usage: python3 t5_bruteforce_chain.py [quick|full]
"""
from fractions import Fraction as F
from itertools import permutations, product
from math import comb, factorial
import sys, time
from psi_lib import psi_def

MODE = sys.argv[1] if len(sys.argv) > 1 else "std"
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


COMPL = {("A", "T"), ("T", "A"), ("C", "G"), ("G", "C")}


def template(Bs):
    return "G".join("A" * b for b in Bs)


# ------------------------------------------------------------------------------------------------
# unpseudoknottedness from the definition
# ------------------------------------------------------------------------------------------------
def crosses(a, b, c, d):
    """pairs {a,b}, {c,d} given by positions; definition of §1.1."""
    if a > b: a, b = b, a
    if c > d: c, d = d, c
    if a > c: a, b, c, d = c, d, a, b
    return a < c < b < d


def noncrossing_in_order(order, lengths, pairs):
    off = {}
    pos = 0
    for s in order:
        off[s] = pos
        pos += lengths[s]
    P = [(off[s] + i, off[t] + j) for ((s, i), (t, j)) in pairs]
    for x in range(len(P)):
        for y in range(x + 1, len(P)):
            if crosses(P[x][0], P[x][1], P[y][0], P[y][1]):
                return False
    return True


def unpseudoknotted_naive(lengths, pairs):
    """try ALL orders of ALL strands (no reduction, no pruning)."""
    strands = list(range(len(lengths)))
    for order in permutations(strands):
        if noncrossing_in_order(order, lengths, pairs):
            return True
    return False


def unpseudoknotted(lengths, pairs):
    """exists an order of the strands without crossing?  Strands without pairs are dropped (fact (i));
    the order is built by inserting the remaining strands one at a time at every possible place
    (every permutation is generated exactly once); a partial order containing two crossing pairs is
    abandoned, which is safe because later insertions do not change relative positions."""
    deg = {}
    for (s, i), (t, j) in pairs:
        deg[s] = deg.get(s, 0) + 1
        deg[t] = deg.get(t, 0) + 1
    involved = sorted(deg, key=lambda s: -deg[s])
    order = []

    def ok():
        placed = set(order)
        act = [pr for pr in pairs if pr[0][0] in placed and pr[1][0] in placed]
        return noncrossing_in_order(order, lengths, act)

    def rec(idx):
        if idx == len(involved):
            return True
        s = involved[idx]
        for where in range(len(order) + 1):
            order.insert(where, s)
            if ok() and rec(idx + 1):
                order.pop(where)
                return True
            order.pop(where)
        return False
    return rec(0)


# ------------------------------------------------------------------------------------------------
# reduced enumeration of the structures of S(B; w; r, s) for all r <= m-1, s <= W at once
# ------------------------------------------------------------------------------------------------
def enumerate_reduced(Bs, ws):
    """returns dict {(size, nG, nT): number of unpseudoknotted reduced structures}."""
    tau = template(Bs)
    Apos = [i for i, c in enumerate(tau) if c == "A"]
    Gpos = [i for i, c in enumerate(tau) if c == "G"]
    Tb = [(1 + i, u) for i, w in enumerate(ws) for u in range(w)]     # strand index 1+i, base u
    k = len(ws)
    counts = {}
    total = 0

    core = []          # list of ((0, p), (item strand, u))
    probeT = []        # list of (item strand, u)
    usedA = set()

    def finish():
        nonlocal total
        for gsub in product([0, 1], repeat=len(Gpos)):
            lengths = [len(tau)] + list(ws)
            pairs = list(core)
            nxt = 1 + k
            for tb in probeT:
                lengths.append(1)
                pairs.append(((nxt, 0), tb))
                nxt += 1
            nG = 0
            for g, bit in zip(Gpos, gsub):
                if bit:
                    lengths.append(1)
                    pairs.append(((0, g), (nxt, 0)))
                    nxt += 1
                    nG += 1
            total += 1
            if unpseudoknotted(lengths, pairs):
                key = (len(pairs), nG, len(probeT))
                counts[key] = counts.get(key, 0) + 1

    def rec(i):
        if i == len(Tb):
            finish()
            return
        tb = Tb[i]
        rec(i + 1)                                   # unpaired
        probeT.append(tb); rec(i + 1); probeT.pop()  # paired with an A-probe
        for p in Apos:                               # paired with a template A
            if p not in usedA:
                usedA.add(p); core.append(((0, p), tb))
                rec(i + 1)
                core.pop(); usedA.discard(p)
    rec(0)
    return counts, total


def falling(n, i):
    v = 1
    for t in range(i):
        v *= (n - t)
    return v


def Z_from_counts(counts, r, s, x):
    return sum(c * falling(r, nG) * falling(s, nT) * x ** size for (size, nG, nT), c in counts.items())


def kappa(m, W, r, s, x):
    """Lemma 3.5."""
    return (F((-1) ** (m - 1 - r + s) * comb(m - 1, r), factorial(m - 1)) / x ** (m - 1)
            * sum(F(comb(l, s), factorial(l)) / x ** l for l in range(s, W + 1)))


def soft_packing_sum(Bs, ws, x):
    """right-hand side of Proposition 4.2, Psi by the definition (power series)."""
    m, k = len(Bs), len(ws)
    tot = F(0)
    for beta in product(range(m), repeat=k):
        term = F(1)
        for b in range(m):
            items = [ws[i] for i in range(k) if beta[i] == b]
            rb, Wb = len(items), sum(items)
            term *= factorial(rb) * x ** (2 * rb) * psi_def(x, Wb - 2 * rb, rb, Bs[b] - 2 * rb)
            if term == 0:
                break
        tot += term
    return tot


# ------------------------------------------------------------------------------------------------
# fully naive enumeration (labelled probes, all orders) for validation of the reduced enumerator
# ------------------------------------------------------------------------------------------------
def naive_Z_counts(Bs, ws, r, s):
    """number of unpseudoknotted structures of S(B; w; r, s) by size; everything labelled, all orders."""
    tau = template(Bs)
    strands = [tau] + ["T" * w for w in ws] + ["C"] * r + ["A"] * s
    lengths = [len(t) for t in strands]
    bases = [(t, i) for t in range(len(strands)) for i in range(lengths[t])]
    letter = {b: strands[b[0]][b[1]] for b in bases}
    by_size = {}
    n_struct = 0
    used = set()
    pairs = []

    def rec(idx):
        nonlocal n_struct
        if idx == len(bases):
            n_struct += 1
            if unpseudoknotted_naive(lengths, pairs):
                by_size[len(pairs)] = by_size.get(len(pairs), 0) + 1
            return
        b = bases[idx]
        rec(idx + 1)                      # b not paired with a later base
        if b in used:
            return
        for jdx in range(idx + 1, len(bases)):
            c = bases[jdx]
            if c not in used and (letter[b], letter[c]) in COMPL:
                used.add(b); used.add(c); pairs.append((b, c))
                rec(idx + 1)
                pairs.pop(); used.discard(b); used.discard(c)

    # the recursion above would revisit "b unpaired" for b already used; do it properly:
    def rec2(idx):
        nonlocal n_struct
        if idx == len(bases):
            n_struct += 1
            if unpseudoknotted_naive(lengths, pairs):
                by_size[len(pairs)] = by_size.get(len(pairs), 0) + 1
            return
        b = bases[idx]
        if b in used:
            rec2(idx + 1)
            return
        rec2(idx + 1)                     # b stays unpaired
        for jdx in range(idx + 1, len(bases)):
            c = bases[jdx]
            if c not in used and (letter[b], letter[c]) in COMPL:
                used.add(b); used.add(c); pairs.append((b, c))
                rec2(idx + 1)
                pairs.pop(); used.discard(b); used.discard(c)
    rec2(0)
    return by_size, n_struct


print("validation of the reduced enumerator against the fully naive one (labelled probes, all orders):")
VAL = [((2,), (2,), 0, 2), ((3,), (2,), 0, 2), ((2, 2), (2, 2), 1, 1), ((2, 2), (2, 2), 1, 2),
       ((3, 2), (3, 2), 1, 1), ((2, 1, 2), (2, 2), 2, 1)]
if MODE == "quick":
    VAL = VAL[:3]
for Bs, ws, r, s in VAL:
    t0 = time.time()
    by_size, n_struct = naive_Z_counts(Bs, ws, r, s)
    counts, _ = enumerate_reduced(Bs, ws)
    red = {}
    for (size, nG, nT), c in counts.items():
        v = c * falling(r, nG) * falling(s, nT)
        if v:
            red[size] = red.get(size, 0) + v
    ok = (red == by_size)
    print(f"   B={Bs} w={ws} r={r} s={s}: {n_struct} structures, unpseudoknotted by size {dict(sorted(by_size.items()))}"
          f"  reduced enumerator agrees: {ok}   [{time.time()-t0:.1f}s]")
    if not ok:
        bad(f"reduced != naive for {Bs} {ws} {r} {s}: {red} vs {by_size}")

print("\nchain  sum_{r,s} kappa_{r,s} Z(r,s)  ==  sum_beta prod_b r_b! x^{2r_b} Psi_x(...)   (exact rationals):")
SYSTEMS = [((2,), (2,)), ((4,), (3,)), ((5,), (2, 2)), ((5,), (4,)), ((2, 2), (2, 2)), ((3, 2), (2, 2)),
           ((4, 2), (2, 2)), ((3, 3), (3, 2)), ((2, 3), (3, 2)), ((2, 2, 2), (2, 2)), ((6,), (3, 3))]
if MODE != "quick":
    SYSTEMS += [((3, 3), (3, 3)), ((2, 2, 2), (2, 2, 2)), ((6,), (2, 2, 2)), ((4, 3), (2, 2, 2))]
if MODE == "full":
    SYSTEMS += [((3, 2, 2), (2, 2, 2)), ((4, 4), (4, 3))]
XS = [F(1, 3), F(1), F(2), F(7, 2)]
for Bs, ws in SYSTEMS:
    t0 = time.time()
    m, W = len(Bs), sum(ws)
    counts, total = enumerate_reduced(Bs, ws)
    res = []
    allok = True
    for x in XS:
        Y = sum(kappa(m, W, r, s, x) * Z_from_counts(counts, r, s, x)
                for r in range(m) for s in range(W + 1))
        Q = soft_packing_sum(Bs, ws, x)
        res.append((Y, Q))
        if Y != Q:
            allok = False
    print(f"   B={Bs} w={ws}: {total} reduced structures, {sum(counts.values())} unpseudoknotted; "
          f"Y(x) at x={[str(x) for x in XS]} = {[str(y) for y, _ in res]}  == soft packing sum: {allok}"
          f"   [{time.time()-t0:.1f}s]")
    if not allok:
        bad(f"chain fails for B={Bs}, w={ws}: {[(str(y), str(q)) for y, q in res]}")

print(f"\n{fails} failures, {time.time()-t00:.1f}s")
sys.exit(1 if fails else 0)
