"""Checks for the variant with indistinguishable strands (Part IV, Theorem 1-ind).

Tagged walled packing system: template A^{B_1} G ... G A^{B_m}; items T^{w_i} G^{i}
(i = 1..k; the tails G^i make the items pairwise different strands); r strands C;
s strands A.  A C-probe can pair with a separator or with a tag G.

Checked by exhaustive enumeration:
 (T1) the unpseudoknotted structures are exactly the sets of pairs satisfying
      (C1), (C2), (C3) and (C4'): no probe is paired with a base (U, u) of an item
      with min R_U < u < max R_U;
 (T2) with strands of equal sequence identified (probes of the same letter are
      interchangeable), the partition polynomial is
          sum over core structures S_0 of x^{|S_0|} * ghat_r(b(S_0) + Gamma) * ghat_s(a(S_0)),
      ghat_r(b) = sum_{i <= min(r, b)} C(b, i) x^i, Gamma = total number of tag G's;
 (T3) Q(m-1, 0) = x^{-(m-1+Gamma)} * sum_l (-1)^l x^{-l} * Zeq(m-1+Gamma, l), where
      Zeq(i, l) = Z(i,l) - Z(i-1,l) - Z(i,l-1) + Z(i-1,l-1), agrees with the direct
      enumeration of the saturated core structures.

Run:  python3 check_tagged.py      (about a minute)
"""
import sys
from fractions import Fraction
from itertools import permutations
from math import comb
from bpm_enum import layout, noncrossing_matchings, enumerate_structures
from check_lemma_C import all_structures


def predicate_tagged(strands, structure, n_items, wlen):
    """(C1), (C2), (C3), (C4') ; strand 0 template, 1..n_items items (T^w G^tag), rest probes."""
    P = {u: [] for u in range(1, n_items + 1)}
    cprobe_template = []
    probe_item = []
    for a, b in structure:
        (t1, i1), (t2, i2) = sorted((a, b))
        if t1 == 0 and 1 <= t2 <= n_items:
            P[t2].append((i1, i2))
        elif t1 == 0:
            cprobe_template.append(i1)
        else:
            probe_item.append((t1, i1))
    for u, lst in P.items():
        lst.sort()
        for (p, a), (p2, a2) in zip(lst, lst[1:]):
            if not a > a2:
                return False
    spans = sorted((min(p for p, _ in lst), max(p for p, _ in lst)) for lst in P.values() if lst)
    for (lo, hi), (lo2, hi2) in zip(spans, spans[1:]):
        if not hi < lo2:
            return False
    for q in cprobe_template:
        if any(lo < q < hi for lo, hi in spans):
            return False
    for (u, pos) in probe_item:
        lst = P[u]
        if lst and min(a for _, a in lst) < pos < max(a for _, a in lst):
            return False
    return True


def core_stats(template, items):
    """list of (|S_0|, b(S_0), a(S_0)) over core structures, from the definitions of 3.3"""
    strands = [template] + ["T" * w for w in items]
    seps = [i for i, ch in enumerate(template) if ch == "G"]
    out = []
    for S in enumerate_structures(strands):
        P = {}
        for a, b in S:
            (t1, i1), (t2, i2) = sorted((a, b))
            P.setdefault(t2, []).append((i1, i2))
        spans = [(min(p for p, _ in l), max(p for p, _ in l)) for l in P.values()]
        b_free = sum(1 for q in seps if not any(lo < q < hi for lo, hi in spans))
        a_free = 0
        for u, w in enumerate(items, start=1):
            if u not in P:
                a_free += w
            else:
                lo = min(a for _, a in P[u]); hi = max(a for _, a in P[u])
                a_free += lo + (w - 1 - hi)
        out.append((len(S), b_free, a_free))
    return out


def Z_indist(template, tagged_items, r, s):
    """partition polynomial with identical probes identified, by exhaustive enumeration"""
    strands = [template] + tagged_items + ["C"] * r + ["A"] * s
    k = len(tagged_items)
    seen = set()
    for perm in set(permutations(range(1, len(strands)))):
        cs = [t for t in perm if k < t <= k + r]
        as_ = [t for t in perm if t > k + r]
        if cs != sorted(cs) or as_ != sorted(as_):
            continue
        pos, letter, last = layout(strands, (0,) + perm)
        for mt in noncrossing_matchings(letter, True, pos):
            core, csites, asites = [], [], []
            for p, q in mt:
                a, b = sorted((pos[p], pos[q]))
                if b[0] <= k:
                    core.append((a, b))
                elif b[0] <= k + r:
                    csites.append(a)
                else:
                    asites.append(a)
            seen.add((frozenset(core), frozenset(csites), frozenset(asites)))
    poly = {}
    for core, cs_, as2 in seen:
        d = len(core) + len(cs_) + len(as2)
        poly[d] = poly.get(d, 0) + 1
    return [poly.get(d, 0) for d in range(max(poly) + 1)]


def ghat(r, b):
    return [comb(b, i) for i in range(min(r, b) + 1)]


def pmul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def padd(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def evalp(poly, x):
    return sum(Fraction(c) * x ** i for i, c in enumerate(poly))


def run():
    ok = True
    # (T1)
    for bins, items, r, s in [([2, 1], [2], 2, 1), ([1, 1], [1, 2], 2, 1), ([2, 2], [2, 2], 1, 1), ([3], [2, 1], 1, 2)]:
        template = "G".join("A" * B for B in bins)
        tagged = ["T" * w + "G" * (i + 1) for i, w in enumerate(items)]
        strands = [template] + tagged + ["C"] * r + ["A"] * s
        omega = set(enumerate_structures(strands).keys())
        pred = set(S for S in all_structures(strands) if predicate_tagged(strands, S, len(items), items))
        good = omega == pred
        ok &= good
        print(("OK  " if good else "FAIL"), "(T1) bins", bins, "items", items, "probes", (r, s),
              "| unpseudoknotted:", len(omega), "| predicate:", len(pred))
        sys.stdout.flush()
    # (T2), (T3)
    for bins, items in [([2, 1], [3]), ([1, 1], [1, 1]), ([2, 1], [2, 1])]:
        m, k, W = len(bins), len(items), sum(items)
        Gam = k * (k + 1) // 2
        template = "G".join("A" * B for B in bins)
        tagged = ["T" * w + "G" * (i + 1) for i, w in enumerate(items)]
        stats = core_stats(template, items)
        Z = {}
        good2 = True
        for r in range(m + Gam):
            for s in range(W + 1):
                Z[(r, s)] = trim(Z_indist(template, tagged, r, s))
                pred = [0]
                for (n0, b, a) in stats:
                    pred = padd(pred, pmul([0] * n0 + [1], pmul(ghat(r, b + Gam), ghat(s, a))))
                good2 &= (Z[(r, s)] == trim(pred))
        ok &= good2
        print(("OK  " if good2 else "FAIL"), "(T2) bins", bins, "items", items, "| Gamma =", Gam,
              "| systems compared:", (m + Gam) * (W + 1))
        sys.stdout.flush()
        direct = [0]
        for (n0, b, a) in stats:
            if b == m - 1 and a == 0:
                direct = padd(direct, [0] * n0 + [1])
        for x in [Fraction(2), Fraction(1), Fraction(2, 5)]:
            def Zv(r, s):
                return evalp(Z[(r, s)], x) if r >= 0 and s >= 0 else Fraction(0)
            i = m - 1 + Gam
            tot = Fraction(0)
            for l in range(W + 1):
                zeq = Zv(i, l) - Zv(i - 1, l) - Zv(i, l - 1) + Zv(i - 1, l - 1)
                tot += (-1) ** l * zeq / x ** l
            lhs = tot / x ** i
            rhs = evalp(direct, x)
            good3 = lhs == rhs
            ok &= good3
            print(("OK  " if good3 else "FAIL"), "(T3) bins", bins, "items", items, "x =", x, "|", lhs, "=", rhs)
            sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
