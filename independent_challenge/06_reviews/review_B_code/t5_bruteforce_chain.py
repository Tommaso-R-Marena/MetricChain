#!/usr/bin/env python3
"""
t5_bruteforce_chain.py -- REVIEW_B: is the chain used in §8 right?

      Y := sum_{r=0}^{m-1} sum_{s=0}^{W} kappa_{r,s} Z(r,s)      (step 4 of the algorithm, Lemma 3.5)
         =  sum_{beta:[k]->[m]} prod_b r_b! x^{2 r_b} Psi_x(W_b - 2 r_b, r_b; B_b - 2 r_b)   (Prop. 4.2)

Here Z(r,s) = Z_x(S(B; w; r, s)) is computed (brute_lib.py) by BRUTE FORCE FROM THE DEFINITIONS OF §1.1 ONLY:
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
import sys, time
from brute_lib import (enumerate_reduced, naive_Z_counts, falling, Z_from_counts, kappa,
                       soft_packing_sum)

MODE = sys.argv[1] if len(sys.argv) > 1 else "std"
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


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
