"""Exhaustive enumeration of unpseudoknotted multi-strand secondary structures
(base pair matching model of Ducloz-Shalaby-Woods, Definitions 4, 5, 8).

A *system* is a list of strands (strings over ACGT); strands are distinguishable
(strand t, position i).  A structure is a set of base pairs between complementary
bases (A-T, C-G), each base in at most one pair; it is unpseudoknotted if for some
ordering of the strands the concatenation has no two crossing pairs.

Everything here is brute force and exact (Python integers).  It is meant for small
systems only and is used to test the lemmas of ../04_proofs, never to prove them.
"""
from itertools import permutations

COMP = {("A", "T"), ("T", "A"), ("C", "G"), ("G", "C")}


def layout(strands, order):
    """Positions on the circle for a given order of strand indices.
    Returns (pos, letter, last) where pos[p] = (t, i), letter[p] its base and
    last[p] is True when p is the last base of its strand (a nick follows p)."""
    pos, letter, last = [], [], []
    for t in order:
        s = strands[t]
        for i, ch in enumerate(s):
            pos.append((t, i))
            letter.append(ch)
            last.append(i == len(s) - 1)
    return pos, letter, last


def noncrossing_matchings(letter, same_strand_adjacent_ok=True, pos=None):
    """All non-crossing partial matchings of complementary letters on a line,
    as lists of (p, q), p < q.  Every matching is produced exactly once."""
    n = len(letter)
    out = []
    stack = []
    pairs = []

    def rec(p):
        if p == n:
            if not stack:
                out.append(tuple(pairs))
            return
        # p unpaired
        rec(p + 1)
        # p opens
        stack.append(p)
        rec(p + 1)
        stack.pop()
        # p closes the top of the stack
        if stack:
            q = stack[-1]
            if (letter[q], letter[p]) in COMP:
                if same_strand_adjacent_ok or not (pos is not None and pos[q][0] == pos[p][0] and p == q + 1):
                    stack.pop()
                    pairs.append((q, p))
                    rec(p + 1)
                    pairs.pop()
                    stack.append(q)

    rec(0)
    return out


def enumerate_structures(strands, same_strand_adjacent_ok=True):
    """Dictionary: structure (frozenset of ((t,i),(t',i')) with the two bases sorted)
    -> list of strand orders (tuples starting with strand 0) for which it is
    non-crossing.  All circular orders are tried (strand 0 first)."""
    c = len(strands)
    res = {}
    for perm in permutations(range(1, c)):
        order = (0,) + perm
        pos, letter, last = layout(strands, order)
        for m in noncrossing_matchings(letter, same_strand_adjacent_ok, pos):
            key = frozenset(tuple(sorted((pos[p], pos[q]))) for p, q in m)
            res.setdefault(key, []).append(order)
    return res


def exposure(strands, structure, order):
    """For a structure that is non-crossing in the given order, the set of unpaired
    bases (t, i) lying on a face of the polymer graph that contains a nick."""
    pos, letter, last = layout(strands, order)
    n = len(pos)
    index = {b: p for p, b in enumerate(pos)}
    partner = {}
    for a, b in structure:
        partner[index[a]] = index[b]
        partner[index[b]] = index[a]
    exposed = set()
    for p in range(n):
        if p in partner:
            continue
        # walk around the face that contains the unpaired base p
        has_nick = False
        cur = p
        steps = 0
        while True:
            if last[cur]:
                has_nick = True
            nxt = (cur + 1) % n
            steps += 1
            assert steps <= 2 * n + 2
            if nxt == p:
                break
            if nxt in partner:
                cur = partner[nxt]
            else:
                cur = nxt
        if has_nick:
            exposed.add(pos[p])
    return exposed


def poly_add(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                out[i + j] += x * y
    return out


def poly_trim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    return a


def partition_polynomial(strands, **kw):
    """Coefficient list N_0, N_1, ... : number of unpseudoknotted structures with k pairs."""
    res = enumerate_structures(strands, **kw)
    out = [0]
    for s in res:
        k = len(s)
        if k >= len(out):
            out.extend([0] * (k - len(out) + 1))
        out[k] += 1
    return out
