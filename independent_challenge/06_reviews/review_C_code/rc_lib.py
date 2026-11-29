"""
rc_lib.py -- referee C's brute-force library (written from the definitions of Part I section 1.1 and
Part II; it shares no code with the authors' scripts or with referee A's / B's code).

Conventions
-----------
* A system is a tuple of non-empty strings over ACGT; strands are distinguishable (identified by index).
* Bases are numbered globally 0..n-1 in the order of the tuple ("native order"); base g belongs to strand
  strand_of[g]; first[t], last[t] are the global numbers of the first / last base of strand t.
* A structure is a set of unordered pairs of complementary bases, every base in at most one pair.
  Pairs inside a strand are allowed between any two complementary positions (the [DSW] convention),
  unless min_gap > 0 is passed to System (pair (i, j) inside a strand needs j - i > min_gap).
* crossing: literal transcription of Part I section 1.1.
"""
from itertools import permutations
from math import comb

COMPL = {('A', 'T'), ('T', 'A'), ('C', 'G'), ('G', 'C')}
BAR = {'A': 'T', 'T': 'A', 'C': 'G', 'G': 'C'}


def crosses_literal(pos, e1, e2):
    """Part I, 1.1: two distinct pairs {u,v}, {u',v'} cross in pi if, after naming them so that
    pos(u) < pos(v), pos(u') < pos(v') and pos(u) < pos(u'), we have pos(u) < pos(u') < pos(v) < pos(v')."""
    u, v = e1
    u2, v2 = e2
    if pos[u] > pos[v]:
        u, v = v, u
    if pos[u2] > pos[v2]:
        u2, v2 = v2, u2
    if pos[u] > pos[u2]:
        u, v, u2, v2 = u2, v2, u, v
    return pos[u] < pos[u2] < pos[v] < pos[v2]


class System:
    def __init__(self, strands, min_gap=0):
        self.strands = tuple(strands)
        assert all(len(w) > 0 for w in self.strands)
        self.c = len(self.strands)
        self.first = []
        self.last = []
        self.letter = []
        self.strand_of = []
        g = 0
        for t, w in enumerate(self.strands):
            self.first.append(g)
            for ch in w:
                self.letter.append(ch)
                self.strand_of.append(t)
                g += 1
            self.last.append(g - 1)
        self.n = g
        # all possible pairs (edges)
        self.edges = []
        for a in range(self.n):
            for b in range(a + 1, self.n):
                if (self.letter[a], self.letter[b]) in COMPL:
                    if self.strand_of[a] == self.strand_of[b] and b - a <= min_gap:
                        continue
                    self.edges.append((a, b))
        self.E = len(self.edges)
        self.edge_index = {e: i for i, e in enumerate(self.edges)}
        self._orders = None
        self._crossmasks = None

    # ---- orders -------------------------------------------------------------------------------
    def pos_of_order(self, order):
        """order: sequence of strand indices (all strands, or a subset).  Returns dict base -> position
        (1-based, as in Part I) for the bases of the listed strands."""
        pos = {}
        p = 0
        for t in order:
            for g in range(self.first[t], self.last[t] + 1):
                p += 1
                pos[g] = p
        return pos

    def all_orders(self):
        if self._orders is None:
            self._orders = list(permutations(range(self.c)))
        return self._orders

    def crossmasks(self):
        """for every order pi (ALL c! orders) and every possible pair e: bitmask of the possible pairs
        that cross e in pi (literal definition)."""
        if self._crossmasks is None:
            res = []
            for order in self.all_orders():
                pos = self.pos_of_order(order)
                masks = [0] * self.E
                for i in range(self.E):
                    ei = self.edges[i]
                    for j in range(i + 1, self.E):
                        ej = self.edges[j]
                        if ei[0] in ej or ei[1] in ej:
                            continue
                        if crosses_literal(pos, ei, ej):
                            masks[i] |= 1 << j
                            masks[j] |= 1 << i
                res.append(masks)
            self._crossmasks = res
        return self._crossmasks

    # ---- structures ---------------------------------------------------------------------------
    def structures(self):
        """generator of all structures, each as a tuple of edge indices (sorted)."""
        adj = [[] for _ in range(self.n)]
        for i, (a, b) in enumerate(self.edges):
            adj[a].append((b, i))
        used = [False] * self.n
        cur = []

        def rec(g):
            while g < self.n and used[g]:
                g += 1
            if g == self.n:
                yield tuple(cur)
                return
            # g unpaired
            used[g] = True
            yield from rec(g + 1)
            for (b, i) in adj[g]:
                if not used[b]:
                    used[b] = True
                    cur.append(i)
                    yield from rec(g + 1)
                    cur.pop()
                    used[b] = False
            used[g] = False

        yield from rec(0)

    def mask(self, S):
        m = 0
        for i in S:
            m |= 1 << i
        return m

    def noncrossing_orders(self, S):
        """list of indices (into all_orders()) of the orders for which S is non-crossing (literal, all c!)."""
        cm = self.crossmasks()
        m = self.mask(S)
        res = []
        for k, masks in enumerate(cm):
            ok = True
            for i in S:
                if masks[i] & m:
                    ok = False
                    break
            if ok:
                res.append(k)
        return res

    def is_unpseudoknotted_bf(self, S):
        cm = self.crossmasks()
        m = self.mask(S)
        for masks in cm:
            ok = True
            for i in S:
                if masks[i] & m:
                    ok = False
                    break
            if ok:
                return True
        return False

    def partner_map(self, S):
        tau = list(range(self.n))
        for i in S:
            a, b = self.edges[i]
            tau[a] = b
            tau[b] = a
        return tau

    # ---- complexes ----------------------------------------------------------------------------
    def complexes(self, S):
        """connected components of the graph on the bases with bonds and pairs as edges; each is a union
        of whole strands; returned as lists of strand indices."""
        parent = list(range(self.c))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for i in S:
            a, b = self.edges[i]
            ra, rb = find(self.strand_of[a]), find(self.strand_of[b])
            if ra != rb:
                parent[ra] = rb
        comp = {}
        for t in range(self.c):
            comp.setdefault(find(t), []).append(t)
        return list(comp.values())


# ---------- Proposition II.6, implemented exactly as written -----------------------------------------
def algo_II6(sysm, S, stats=None):
    """Part II, Proposition II.6.  Returns True (accept) / False (reject).
    stats: optional dict counting which rejection branch fired."""
    n = sysm.n
    tau = sysm.partner_map(S)
    for comp in sysm.complexes(S):
        succ = {}
        for Y in comp:
            nu = sysm.last[Y]
            q = tau[nu]                      # q_0
            i = 0
            while q != sysm.first[sysm.strand_of[q]]:
                if i == n - 1:               # q_0..q_{n-1} computed, none is a first base
                    if stats is not None:
                        stats['walk_too_long'] = stats.get('walk_too_long', 0) + 1
                    return False
                q = tau[q - 1]               # q_{i+1} = tau(pred(q_i))
                i += 1
            succ[Y] = sysm.strand_of[q]
        # is succ a cyclic permutation of the strands of the complex?
        order = [comp[0]]
        Y = succ[comp[0]]
        while Y != comp[0] and len(order) <= len(comp):
            order.append(Y)
            Y = succ.get(Y)
            if Y is None:
                break
        if Y != comp[0] or len(order) != len(comp) or set(order) != set(comp):
            if stats is not None:
                stats['not_cyclic'] = stats.get('not_cyclic', 0) + 1
            return False
        # test the pairs inside the complex in the order Y_1, succ(Y_1), ...
        pos = sysm.pos_of_order(order)
        inside = [sysm.edges[i] for i in S if sysm.strand_of[sysm.edges[i][0]] in succ]
        for a in range(len(inside)):
            for b in range(a + 1, len(inside)):
                if crosses_literal(pos, inside[a], inside[b]):
                    if stats is not None:
                        stats['crossing_in_tested_order'] = stats.get('crossing_in_tested_order', 0) + 1
                    return False
    return True


def succ_map(sysm, S):
    """the map succ of Lemma II.4 on all strands (walk uses S only); None if a walk fails."""
    n = sysm.n
    tau = sysm.partner_map(S)
    succ = {}
    for Y in range(sysm.c):
        q = tau[sysm.last[Y]]
        i = 0
        while q != sysm.first[sysm.strand_of[q]]:
            if i == n - 1:
                return None
            q = tau[q - 1]
            i += 1
        succ[Y] = sysm.strand_of[q]
    return succ


# ---------- faces (Part II, II.1) ----------------------------------------------------------------------
def faces(sysm, S, order):
    """order: a linear order of ALL strands (tuple of strand indices) for which S is non-crossing.
    Returns (cyc, face_of, nickface) where
      cyc      : list of bases in the cyclic order of pi (cyc[p] = base at cyclic position p, 0-based),
      face_of  : dict base -> face id, the face of the link l_p that FOLLOWS the base (p -> p+1),
      nickface : set of face ids that contain a nick."""
    cyc = []
    for t in order:
        cyc.extend(range(sysm.first[t], sysm.last[t] + 1))
    n = sysm.n
    where = {g: p for p, g in enumerate(cyc)}
    tau = sysm.partner_map(S)
    # sigma(p) = tau(p + 1)
    sigma = [where[tau[cyc[(p + 1) % n]]] for p in range(n)]
    face_id = [-1] * n
    nf = 0
    for p in range(n):
        if face_id[p] == -1:
            q = p
            while face_id[q] == -1:
                face_id[q] = nf
                q = sigma[q]
            nf += 1
    lastset = set(sysm.last)
    nickface = set()
    for p in range(n):
        if cyc[p] in lastset:
            nickface.add(face_id[p])
    face_of = {cyc[p]: face_id[p] for p in range(n)}
    return cyc, face_of, nickface


def exposed_set(sysm, S, order):
    """set of unpaired bases that are pi-exposed (lie on a nick-face), pi = order."""
    cyc, face_of, nickface = faces(sysm, S, order)
    tau = sysm.partner_map(S)
    return frozenset(g for g in range(sysm.n) if tau[g] == g and face_of[g] in nickface)


# ---------- polynomials in x as coefficient lists --------------------------------------------------
def padd(a, b):
    r = [0] * max(len(a), len(b))
    for i, v in enumerate(a):
        r[i] += v
    for i, v in enumerate(b):
        r[i] += v
    return r


def pmul(a, b):
    if not a or not b:
        return []
    r = [0] * (len(a) + len(b) - 1)
    for i, v in enumerate(a):
        if v:
            for j, w in enumerate(b):
                r[i + j] += v * w
    return r


def pstrip(a):
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def falling(a, i):
    r = 1
    for k in range(i):
        r *= (a - k)
    return r


def g_poly(r, e):
    """g_r(e) = sum_i C(r,i) [e]_i x^i"""
    return pstrip([comb(r, i) * falling(e, i) for i in range(r + 1)])


def Z_poly_bf(sysm):
    """Z_x(s) as a coefficient list, by brute force over all structures and ALL c! orders."""
    res = []
    for S in sysm.structures():
        if sysm.is_unpseudoknotted_bf(S):
            k = len(S)
            if len(res) <= k:
                res.extend([0] * (k + 1 - len(res)))
            res[k] += 1
    return res
