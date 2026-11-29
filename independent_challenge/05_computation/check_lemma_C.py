"""Exhaustive check of Lemma 3.2 (characterisation of the unpseudoknotted structures
of a walled packing system by the conditions (C1)-(C4)) and of Lemma 2.2 (walls).

For each test system:
  * every structure (every set of complementary pairs with each base in at most one
    pair, crossing or not) is generated;
  * the predicate (C1)-(C4) is evaluated on it;
  * independently, the set of unpseudoknotted structures is found by trying all
    strand orders (bpm_enum.enumerate_structures);
  * the two sets must coincide.

Run:  python3 check_lemma_C.py
"""
import sys
from itertools import combinations, permutations
from bpm_enum import enumerate_structures

COMPL = {"A": "T", "T": "A", "C": "G", "G": "C"}


def all_structures(strands):
    """all sets of complementary pairs, each base in at most one pair (no crossing test)"""
    bases = [(t, i) for t, s in enumerate(strands) for i in range(len(s))]
    letter = {b: strands[b[0]][b[1]] for b in bases}
    out = []

    def rec(idx, used, cur):
        if idx == len(bases):
            out.append(frozenset(cur))
            return
        b = bases[idx]
        rec(idx + 1, used, cur)  # b not the smaller end of a pair
        if b in used:
            return
        for j in range(idx + 1, len(bases)):
            c = bases[j]
            if c in used or letter[c] != COMPL[letter[b]]:
                continue
            used.add(b); used.add(c); cur.append((b, c))
            rec(idx + 1, used, cur)
            cur.pop(); used.discard(b); used.discard(c)

    rec(0, set(), [])
    return out


def predicate_C(strands, structure, n_items):
    """(C1)-(C4) for the system: strand 0 = template, strands 1..n_items = items,
    the rest single-base probes (C or A)."""
    P = {u: [] for u in range(1, n_items + 1)}   # item -> list of (template pos, item pos)
    cprobe_at = []                               # template positions paired with C-probes
    aprobe_at = []                               # (item, pos) paired with A-probes
    for a, b in structure:
        (t1, i1), (t2, i2) = a, b
        if t1 > t2:
            (t1, i1), (t2, i2) = (t2, i2), (t1, i1)
        if t1 == 0 and 1 <= t2 <= n_items:
            P[t2].append((i1, i2))
        elif t1 == 0:
            cprobe_at.append(i1)
        else:
            assert 1 <= t1 <= n_items and t2 > n_items
            aprobe_at.append((t1, i1))
    # C1
    for u, lst in P.items():
        lst.sort()
        for (p, a), (p2, a2) in zip(lst, lst[1:]):
            if not a > a2:
                return False
    # C2
    spans = [(min(p for p, _ in lst), max(p for p, _ in lst)) for lst in P.values() if lst]
    spans.sort()
    for (lo, hi), (lo2, hi2) in zip(spans, spans[1:]):
        if not hi < lo2:
            return False
    # C3
    for q in cprobe_at:
        for lo, hi in spans:
            if lo < q < hi:
                return False
    # C4
    for (u, pos) in aprobe_at:
        lst = P[u]
        if lst:
            lo = min(a for _, a in lst)
            hi = max(a for _, a in lst)
            if lo < pos < hi:
                return False
    return True


def run():
    ok = True
    cases = [
        ([2, 2], [2, 2], 1, 1),
        ([3], [2, 2], 0, 2),
        ([2, 1], [3], 1, 2),
        ([2, 2], [3, 1], 1, 1),
        ([1, 1, 1], [2, 1], 2, 1),
        ([3, 2], [2, 2], 1, 2),
        ([2, 2], [2, 2], 2, 0),
        ([4], [3], 0, 3),
    ]
    for bins, items, r, s in cases:
        template = "G".join("A" * B for B in bins)
        strands = [template] + ["T" * w for w in items] + ["C"] * r + ["A"] * s
        omega = set(enumerate_structures(strands).keys())
        allS = all_structures(strands)
        pred = set(S for S in allS if predicate_C(strands, S, len(items)))
        good = (omega == pred)
        ok &= good
        print(("OK  " if good else "FAIL"), "bins", bins, "items", items, "C-probes", r, "A-probes", s,
              "| all structures:", len(allS), "| unpseudoknotted:", len(omega), "| satisfying (C1)-(C4):", len(pred))
        sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
