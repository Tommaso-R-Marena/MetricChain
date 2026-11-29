# Part I — The partition function of the base-pair model with many strands is #P-hard at every fixed temperature

Status of every statement: **[P]** paper proof given here in full; **[K]** quoted from the literature
(source named); **[X]** additionally checked by exhaustive computation (script named); **[L]** the
statement, or the named part of it, is machine-checked in Lean 4 with Mathlib (`04_proofs/lean`; the
exact correspondence is in `LEAN_REGISTER.md`).  Written by an AI session; read by no human.  Two AI
referee reports on this part are in `06_reviews/` (`REVIEW_A_combinatorics.md` for §1–§4, §6, §7;
`REVIEW_B_analysis.md` for §5, §8–§10); the changes made in response are listed in
`06_reviews/RESPONSE_TO_REVIEWS.md`.  Scripts named `05_computation/…` are the authors'; scripts named
`06_reviews/review_A_code/…` were written independently by referee A from the definitions.

*A caveat on the authors' scripts.*  The enumeration library `05_computation/bpm_enum.py` only tries
strand orders that begin with strand 0, i.e. it presupposes Lemma 2.1.  Referee A's library
(`review_A_code/bf.py`) does not: it tests all `c!` orders.

Conventions.  `ℕ = {0, 1, 2, …}`; `C(n, i)` is the binomial coefficient (zero unless `0 ≤ i ≤ n`);
`[a]_i = a(a−1)⋯(a−i+1)` is the falling factorial (`[a]_0 = 1`); `[z^N] f` is the coefficient of `z^N`
in a power series `f`; `[k] = {1, …, k}`.

Letters used with two meanings (each is unambiguous in its section): `s` is a system in §1 and the
number of A-probes from §3 on; `r` is the number of C-probes, and the number `r_b` of items in a bin in
§4–§5 and in `Ψ_x(a, r; N)`; `b` is a bin index and also the number `b(S_0)` of free separators; `a` is
the number `a(S_0)` of free T's and the first argument of `Ω_x`, `Ψ_x`; `Ω(s)` is a set of structures
and `Ω_x(a, b)` a polynomial; `x` is the Boltzmann factor and `x_i` are vertices in §6; `R_U` is a set
of positions and `R` an integer in §6.

---

## 1. Model and statements

**1.1 Systems and structures** ([DSW] Definitions 4, 5, 8).  A *system* is a finite sequence
`s = (s_1, …, s_c)` of non-empty words over `{A, C, G, T}`, the *strands*; strands are distinguishable
(strand `t` is identified by its index, as in [DSW]: "Each strand has a unique identifier").  The *bases*
are the pairs `(t, i)`, `1 ≤ t ≤ c`, `1 ≤ i ≤ |s_t|`; the *letter* of `(t, i)` is the `i`-th letter of
`s_t`.  Two bases are *complementary* if their letters are `{A, T}` or `{C, G}`.  A *structure* is a set
`S` of unordered pairs of complementary bases such that every base lies in at most one pair.

For a linear order `π = (t_1, …, t_c)` of the strand indices, put
`pos_π(t_a, i) = |s_{t_1}| + ⋯ + |s_{t_{a−1}}| + i` (the position of the base when the strands are
written in a row in the order `π`).  Two distinct pairs `{u, v}`, `{u′, v′}` *cross in `π`* if, after
naming them so that `pos_π(u) < pos_π(v)`, `pos_π(u′) < pos_π(v′)` and `pos_π(u) < pos_π(u′)`, we have
`pos_π(u) < pos_π(u′) < pos_π(v) < pos_π(v′)`.  `S` is *`π`-non-crossing* if no two of its pairs cross in
`π`, and *unpseudoknotted* if it is `π`-non-crossing for at least one `π`.  `Ω(s)` is the set of
unpseudoknotted structures of `s`.

In the base-pair matching model `ΔG(S) = −|S|`, so with `x = e^{1/(k_B T)}`

```
Z_x(s) = PF(s, T, BPM) = Σ_{S ∈ Ω(s)} x^{|S|}.
```

We allow every real `x > 0`; temperatures `0 < T < ∞` are `x > 1`, and `x = 1` counts the structures.

*Remark on pairs inside a strand.*  [DSW] allow a pair `(i, j)` for all `i < j`; Condon–Hajiaghayi–
Thachuk require `i < j − 1` inside a strand.  No strand of the systems used below contains two
complementary letters, so the two conventions give the same `Ω(s)` for them.

**Theorem 1 [P].**  Let `x > 0` be rational.  There is a polynomial-time algorithm that, given a
simple bipartite graph `G` with parts of equal size and given access to an oracle for the function
`s ↦ Z_x(s)`, outputs the number of perfect matchings of `G`.  Every system it submits to the oracle
consists of one strand over `{A, G}`, strands of the form `T^w`, and strands of length one (`C` or
`A`).  Consequently `s ↦ Z_x(s)` is #P-hard under polynomial-time Turing reductions.

(The last sentence uses Valiant's theorem that counting perfect matchings of bipartite graphs is
#P-complete, [K]: L. G. Valiant, *The complexity of computing the permanent*, Theoret. Comput. Sci. 8
(1979) 189–201 — cited from memory, not re-read.)

**Theorem 1′ [P].**  Let `x > 0` be a real number.  There is a polynomial `q` such that the following
task is #P-hard under polynomial-time Turing reductions: given a system `s` with `N` bases in total,
output an integer `a ≥ 0` such that `z := a/2^{q(N)+2}` satisfies `|z − Z_x(s)| ≤ 2^{−q(N)}·Z_x(s)`.
(That is: every function in #P can be computed in polynomial time with any oracle that solves this
task.  Such an `a` exists because `Z_x(s) ≥ 1`: round `Z_x(s)` to the nearest multiple of `2^{−q(N)−2}`.
The answer is required to be a dyadic rational with a prescribed denominator so that its length is
polynomial — `a ≤ 2^{q(N)+3} Z_x(s)` — as pointed out by referee B; "a rational `z`" alone would allow
answers of exponential length.)

In Theorem 1 the oracle returns the rational number `Z_x(s)` in lowest terms.

Theorem 1′ covers every temperature `0 < T < ∞` (`x = e^{1/(k_B T)}`), whatever the arithmetic nature of
`x`; no computability assumption on `x` is needed, because the reduction reads approximations of `x`
from the oracle (the system `(A^{N−1}, T)` has `Z_x = 1 + (N − 1)x`).

**Corollary 1.1 [P].**  Counting the unpseudoknotted secondary structures of a system (`x = 1`) is
#P-hard; since it is also in #P (unpseudoknottedness of a given structure is decidable in polynomial
time, Part II, Proposition II.6), it is #P-complete under polynomial-time Turing reductions.

The proofs are in §8–§9.  §2–§7 are the lemmas.

---

## 2. Two lemmas on crossings

**Lemma 2.1 (rotation) [P] [X] [L].**  Let `π = (t_1, …, t_c)` and `π′ = (t_2, …, t_c, t_1)`.  A structure is
`π`-non-crossing iff it is `π′`-non-crossing.  Hence, for any strand `t`, a structure is unpseudoknotted
iff it is `π`-non-crossing for some `π` that begins with `t`.

*Proof.*  Let `n` be the number of bases and `ℓ = |s_{t_1}|`.  Then `pos_{π′}(u) = pos_π(u) − ℓ` for the
bases outside `t_1` and `pos_{π′}(u) = pos_π(u) + n − ℓ` for the bases of `t_1`; that is, `pos_{π′}` is
`pos_π` followed by the cyclic shift `κ : p ↦ p − ℓ` (if `p > ℓ`), `p ↦ p + n − ℓ` (if `p ≤ ℓ`) of
`{1, …, n}`.  Take two disjoint pairs and let `p_1 < p_2 < p_3 < p_4` be their four positions in `π`.
The pairs cross in `π` iff they are `{p_1, p_3}` and `{p_2, p_4}`.  Let `e` be the number of the `p_i`
that are `≤ ℓ`.  Then `κ(p_{e+1}) < ⋯ < κ(p_4) < κ(p_1) < ⋯ < κ(p_e)`: the increasing list of the four
positions in `π′` is the list `(p_1, p_2, p_3, p_4)` rotated cyclically by `e` places.  A cyclic rotation
of the indices `1, 2, 3, 4` maps the pattern `{1,3},{2,4}` to itself and the patterns `{1,2},{3,4}` and
`{1,4},{2,3}` to one another.  So the pairs cross in `π′` iff they cross in `π`.  The last statement
follows by applying the first one repeatedly.  ∎

([X]: `06_reviews/review_A_code/test_a_rotation_walls.py` — every structure of 326 small systems
against **every** order of the strands.  [L]: `IMC.crosses_shift`, the invariance of the crossing
pattern of four positions under a cyclic shift.)

**Lemma 2.2 (walls) [P] [X] [L].**  Let `S` be a structure, `X`, `Y`, `Z` three pairwise different strands
and `i_1 < i_2 < i_3` three positions of `X`.  If `S` pairs `(X, i_1)` and `(X, i_3)` with bases of `Y`
and `(X, i_2)` with a base of `Z`, then `S` is not unpseudoknotted.

*Proof.*  Suppose `S` is `π`-non-crossing.  By Lemma 2.1 we may assume that `π` begins with `X`, so
`pos(X, i) = i` and every base of `Y` and of `Z` has a position larger than `|X|`.  Let `y_1, y_3` be
the positions of the partners of `(X, i_1)`, `(X, i_3)` and `z` that of the partner of `(X, i_2)`.  The
positions of `Y` form an interval that does not contain `z`.  If `z` is larger than all positions of
`Y`, then `i_1 < i_2 < y_1 < z`: the pairs `{i_1, y_1}` and `{i_2, z}` cross.  Otherwise `z` is smaller
than all positions of `Y`, and `i_2 < i_3 < z < y_3`: the pairs `{i_2, z}` and `{i_3, y_3}` cross.  ∎

([X]: `06_reviews/review_A_code/test_a_rotation_walls.py` — 4 141 wall patterns in generic systems, all
pseudoknotted; the hypothesis "pairwise different" is necessary (91 unpseudoknotted structures with
`Z = X`).  The authors' scripts exercise the lemma only inside walled systems.  [L]: `IMC.walls`, for
positions in the order that begins with `X`.)

*Remark (origin of the wall principle).*  Lemma 2.2 is the formal statement of an argument used by
Condon–Hajiaghayi–Thachuk in their reduction from 3-dimensional matching — a domain `G^E` of the
template bound to a separate strand `C^E` isolates what is on its two sides, "or a pseudoknot would
form" — and again by [DSW] (proof of their Lemma 39).  See §11.

---

## 3. Walled packing systems and their structures

**3.1 The system.**  Let `m ≥ 1`, `k ≥ 0`, `B_1, …, B_m ≥ 1`, `w_1, …, w_k ≥ 1`, `r, s ≥ 0` be integers.
The *walled packing system* `𝒮 = 𝒮(B; w; r, s)` has the strands

```
template    τ   = A^{B_1} G A^{B_2} G ⋯ G A^{B_m}        (m bins A^{B_b}, m − 1 separators G)
items       U_i = T^{w_i}                 (i = 1, …, k)
C-probes    c_1, …, c_r     (each the one-letter strand C)
A-probes    a_1, …, a_s     (each the one-letter strand A).
```

The only complementary pairs of bases are: (I) an `A` of the template with a `T` of an item; (II) a
separator with a C-probe; (III) an A-probe with a `T` of an item.  For a structure `S` and an item `U`
let `P_U ⊆ {1, …, |τ|}` be the set of positions of `τ` paired with bases of `U`, and `R_U ⊆ {1, …, w_U}`
the set of positions of `U` paired with bases of `τ` (`|P_U| = |R_U|`).

**Lemma 3.2 (characterisation) [P] [X].**  A structure `S` of `𝒮` is unpseudoknotted if and only if

* **(C1)** for every item `U` the pairs between `U` and `τ` are antiparallel: if `(τ, p)–(U, u)` and
  `(τ, p′)–(U, u′)` are in `S` and `p < p′`, then `u > u′`;
* **(C2)** for any two different items `U`, `V` with `P_U, P_V ≠ ∅`: `max P_U < min P_V` or
  `max P_V < min P_U`;
* **(C3)** no C-probe is paired with a separator at a position `q` with `min P_U < q < max P_U` for
  some item `U` with `P_U ≠ ∅`;
* **(C4)** no A-probe is paired with a base `(U, u)` with `min R_U < u < max R_U`, where `U` is an item
  with `R_U ≠ ∅`.

(Conditions (C3), (C4) say nothing about items with `P_U = R_U = ∅`.)

*Proof.*  *Necessity.*  Let `S` be `π`-non-crossing; by Lemma 2.1 let `π` begin with `τ`.
(C1): if `p < p′` and `u < u′`, then, the positions of `U` being larger than `|τ|` and increasing with
the index, `p < p′ < pos(U, u) < pos(U, u′)`, a crossing.
(C2): the sets `P_U`, `P_V` are disjoint.  Assume neither inequality holds; then, by disjointness,
`min P_V < max P_U` and `min P_U < max P_V`.  If `min P_U < min P_V`, then `min P_U < min P_V < max P_U`: Lemma 2.2 with
`X = τ`, `Y = U`, `Z = V` gives a contradiction.  If `min P_V < min P_U`, then
`min P_V < min P_U < max P_V`, and Lemma 2.2 with `Y = V`, `Z = U` does.
(C3): Lemma 2.2 with `X = τ`, `Y = U`, `Z` the C-probe.
(C4): Lemma 2.2 with `X = U`, `Y = τ`, `Z` the A-probe (the positions `min R_U < u < max R_U` of `U`).

*Sufficiency.*  Assume (C1)–(C4).  Let `𝒜` be the set of strands paired with `τ` (items with
`P_U ≠ ∅`, and C-probes paired with a separator).  For `Y ∈ 𝒜` let `I_Y` be the interval
`[min P_Y, max P_Y]` of positions of `τ` (a single point for a C-probe).  These intervals are pairwise
disjoint: for two items by (C2); for an item `U` and a C-probe at `q` because `q ∉ P_U` (a separator is
not an `A`) and, by (C3), `q` is not strictly between `min P_U` and `max P_U`; for two C-probes because
a base lies in at most one pair.  Number the elements of `𝒜` as `Y_1, …, Y_t` in increasing order of
their intervals.

For an item `U` define its *block* `Bl(U)`: the A-probes paired with bases `(U, u)`, `u < min R_U`, in
decreasing order of `u`; then `U`; then the A-probes paired with bases `(U, u)`, `u > max R_U`, in
decreasing order of `u`.  (If `R_U = ∅`, all A-probes paired with `U` are put after `U`, in decreasing
order of `u`.  By (C4) every A-probe paired with `U` is in `Bl(U)`.)  For a C-probe `Y`, `Bl(Y) = (Y)`.
Let `π` be the order

```
τ,  Bl(Y_t),  Bl(Y_{t−1}),  …,  Bl(Y_1),  the blocks of the items not in 𝒜,  the unpaired probes.
```

We check that no two pairs of `S` cross in `π`; positions are written as bases.

(a) Two pairs of the same item `U` with `τ`, at `p < p′`: by (C1) `p < p′ < (U, u′) < (U, u)`, nested.
(b) Pairs `(p_a, y_a)`, `(p_b, y_b)` of `Y_a`, `Y_b ∈ 𝒜`, `a < b`: `p_a < p_b` (disjoint ordered
    intervals) and `Bl(Y_b)` precedes `Bl(Y_a)`, so `p_a < p_b < y_b < y_a`, nested.
(c) A pair `(p, y)` of `Y_a ∈ 𝒜` with `τ` and a pair `e` of an A-probe with an item `V`; both ends of `e`
    lie in `Bl(V)`.  If `V = Y_b` with `b > a`, or `V = Y_b` with `b < a`, or `V ∉ 𝒜`, then `Bl(V)` lies
    entirely between `p` and `y`, or entirely after `y`, respectively entirely after `y`: no crossing.
    If `V = Y_a = U` and `y = (U, u′)`, `u′ ∈ R_U`: either `e = (z, (U, u))` with `u < min R_U ≤ u′` and
    `z` before `U`, so `p < z < (U, u) < (U, u′)`, nested; or `e = ((U, u), z)` with
    `u > max R_U ≥ u′` and `z` after `U`, so `p < (U, u′) < (U, u) < z`, disjoint.
(d) Two pairs of A-probes with the same item `U`, at `u < u″`.  Both probes before `U`: the probe of
    `u″` precedes that of `u`, so `z″ < z < (U, u) < (U, u″)`, nested.  Both after `U`:
    `(U, u) < (U, u″) < z″ < z`, nested.  One before and one after (only if `R_U ≠ ∅`): the one before
    is at `u < min R_U`, the one after at `u″ > max R_U`, so `z < (U, u) < (U, u″) < z″`, disjoint.
(e) Pairs of A-probes with different items lie in different blocks: disjoint.
All pairs of `S` are of the kinds considered (pairs of type (II) are pairs "of `Y_a` with `τ`").  ∎

([X]: `05_computation/check_lemma_C.py` compares the set described by (C1)–(C4) with the set found by
exhaustive search over all strand orders.)

**3.3 Core structures.**  A *core structure* is a set `S_0` of pairs of type (I), every base in at most
one pair, satisfying (C1) and (C2).  It does not involve the probes; the set `Core = Core(B; w)` of core
structures depends only on the template and the items.  For `S_0 ∈ Core` define

* the *free separators*: the separators at positions `q` such that for no item `U` with `P_U ≠ ∅` we
  have `min P_U < q < max P_U`; `b(S_0)` is their number (`0 ≤ b(S_0) ≤ m − 1`);
* the *free T's*: the bases `(U, u)` of the items `U` with `R_U ≠ ∅` such that `u < min R_U` or
  `u > max R_U` (such a base is unpaired in `S_0`), and all bases of the items `U` with `R_U = ∅`; `a(S_0)` is their number (`0 ≤ a(S_0) ≤ W := Σ_i w_i`).

**Proposition 3.4 (probes count free sites) [P] [X].**  For all `r, s ≥ 0`,

```
Z_x(𝒮(B; w; r, s)) = Σ_{S_0 ∈ Core} x^{|S_0|} · g_r(b(S_0)) · g_s(a(S_0)),
        g_r(b) := Σ_{i ≥ 0} C(r, i) [b]_i x^i .
```

*Proof.*  By Lemma 3.2, `S ∈ Ω(𝒮)` iff its set `S_0` of pairs of type (I) is a core structure, its pairs
of type (II) join C-probes to free separators of `S_0` (this is (C3)), and its pairs of type (III) join
A-probes to free T's of `S_0` (this is (C4), together with the fact that a base lies in at most one
pair: an A-probe cannot sit on a `T` paired in `S_0`).  Because a base lies in at most one pair, the
pairs of type (II) form an injective partial map from the C-probes to the free separators, and those
of type (III) an injective partial map from the A-probes to the free T's.  Conversely every injective partial map from the C-probes to the free separators and every
injective partial map from the A-probes to the free T's give such an `S`, and different choices give
different `S`.  The number of injective partial maps from `r` probes to `b` sites with exactly `i`
probes mapped is `C(r, i)[b]_i`.  ∎

([X]: `06_reviews/review_A_code/test_c_prop34_lemma35.py` — the statement as written, as an identity of
polynomials in `x`, for 86 systems with probes, `b`, `a` computed literally from 3.3.  The authors'
`05_computation/check_probes.py` checks the general form of the statement, Part II Theorem II.5, in
which "free" is replaced by "exposed"; four of its twelve systems are walled systems.)

**Lemma 3.5 (reading off the saturated part) [P] [X] [L].**  Let `Q(b, a) := Σ x^{|S_0|}` over the
`S_0 ∈ Core` with `b(S_0) = b`, `a(S_0) = a`, and write `Z(r, s) := Z_x(𝒮(B; w; r, s))`.  Then for
`m ≥ 1`

```
Q(m − 1, 0) = Σ_{r=0}^{m−1} Σ_{s=0}^{W} κ_{r,s} · Z(r, s),
κ_{r,s} := (−1)^{m−1−r+s} · C(m−1, r) / ((m−1)! · x^{m−1}) · Σ_{l=s}^{W} C(l, s) / (l! · x^l).
```

*Proof.*  For `i, l ≥ 0` put `Z^=(i, l) := Σ_{r ≤ i} Σ_{s ≤ l} (−1)^{i−r+l−s} C(i, r) C(l, s) Z(r, s)`.
By Proposition 3.4 and the binomial inversion `Σ_{r ≤ i} (−1)^{i−r} C(i, r) g_r(b) = [b]_i x^i`
(because `g_r(b) = Σ_i C(r, i)·([b]_i x^i)`),

```
Z^=(i, l) = Σ_{b, a} Q(b, a) · [b]_i x^i · [a]_l x^l .
```

Since `b ≤ m − 1` always, `[b]_{m−1} = (m−1)!` if `b = m − 1` and `0` otherwise.  Since `a ≤ W`,
`Σ_{l=0}^{W} (−1)^l [a]_l / l! = Σ_{l=0}^{a} (−1)^l C(a, l) = 1` if `a = 0` and `0` otherwise.  Hence

```
Σ_{l=0}^{W} (−1)^l / (l! x^l) · Z^=(m − 1, l) = (m−1)! · x^{m−1} · Q(m − 1, 0).
```

Substituting the definition of `Z^=` and collecting the coefficient of `Z(r, s)` gives the formula
(`(−1)^l (−1)^{m−1−r+l−s} = (−1)^{m−1−r+s}`).  ∎

([X]: `06_reviews/review_A_code/test_c_prop34_lemma35.py` — exact identity of Laurent polynomials in
`x` on brute-force `Z(r, s)` for 8 systems, two wrong-sign variants rejected; `05_computation/
check_end_to_end.py`.  [L]: `IMC.saturated_part` proves the identity in its two-step form — the
definition of `Z^=` and the displayed formula for `Σ_l (−1)^l/(l! x^l)·Z^=(m − 1, l)` — for an arbitrary
function `Q` on `{0..m−1} × {0..W}`; the collection of coefficients into `κ_{r,s}` is not formalised.)

*Remark (numerical conditioning).*  The identity is exact, but the terms `κ_{r,s} Z(r, s)` exceed
`Q(m − 1, 0)` by many orders of magnitude (referee A: a factor `7·10^{12}` at `x = 1` and `6·10^{19}`
at `x = 1/3` already for `B = (6, 6, 6)`, `w = (2, …, 2)`).  This is why Theorem 1 uses exact rational
arithmetic and Theorem 1′ needs an oracle with polynomially many correct bits.

---

## 4. The saturated part is a soft packing sum

From now on all items have length `w_i ≥ 2`.  Put

```
Ω_x(a, b) := Σ_{j ≥ 0} C(a, j) C(b, j) x^j          (a, b ≥ 0),
ρ(z) := 1 + x·z/(1 − z) = 1 + x z + x z² + ⋯,
Ψ_x(a, r; N) := [z^N] ρ(z)^a (1 − z)^{−(2r+1)}       (a, r ≥ 0;  Ψ_x(a, r; N) = 0 for N < 0).
```

**Lemma 4.1 [P].**  `Σ_{b ≥ 0} Ω_x(a, b) z^b = ρ(z)^a / (1 − z)` as formal power series, for every `a ≥ 0`.

*Proof.*  `Σ_b Σ_j C(a,j) C(b,j) x^j z^b = Σ_j C(a,j) x^j Σ_{b ≥ j} C(b,j) z^b
= Σ_j C(a,j) x^j z^j (1−z)^{−j−1} = (1−z)^{−1} (1 + x z/(1−z))^a`.  ∎

**Lemma 4.1′ (closed form) [P] [X].**  For `a, r, N ≥ 0`:
`Ψ_x(a, r; N) = Σ_{i=0}^{a} C(a, i) · C(N + 2r, 2r + i) · x^i`.  In particular `Ψ_x(a, r; N)` is a
polynomial in `x` of degree at most `a` with non-negative integer coefficients and constant term
`C(N + 2r, 2r)`.

*Proof.*  `ρ(z)^a (1 − z)^{−(2r+1)} = Σ_i C(a, i) x^i z^i (1 − z)^{−(i+2r+1)}` and
`[z^{N−i}] (1 − z)^{−(i+2r+1)} = C(N + 2r, i + 2r)` (zero if `i > N`).  ∎

(Pointed out by referee A; [X]: checked against the power-series definition in every evaluation of
`06_reviews/review_A_code/test_d_prop42.py`.)

For a map `β : [k] → [m]` (an *assignment* of the items to the bins) write
`r_b(β) = |β^{−1}(b)|` and `W_b(β) = Σ_{β(i) = b} w_i`.

**Proposition 4.2 (soft packing) [P] [X].**  Let all `w_i ≥ 2` and `m ≥ 1`.  Then

```
Q(m − 1, 0) = Σ_{β : [k] → [m]}  Π_{b=1}^{m}  r_b! · x^{2 r_b} · Ψ_x(W_b − 2 r_b, r_b; B_b − 2 r_b),
```

with `r_b = r_b(β)`, `W_b = W_b(β)`.

*Proof.*  Let `S_0 ∈ Core` with `b(S_0) = m − 1` and `a(S_0) = 0`.
(i) Every item `U` has `R_U ≠ ∅` (otherwise its `w_U ≥ 1` bases are free T's), and `min R_U = 1`,
`max R_U = w_U` (otherwise `(U, 1)` or `(U, w_U)` is a free T: it is unpaired and lies outside
`[min R_U, max R_U]`).  As `w_U ≥ 2`, the bases `(U, 1)` and `(U, w_U)` are paired with two different
template positions; by (C1) `(U, w_U)` is paired with `min P_U` and `(U, 1)` with `max P_U`, and
`L_U := max P_U − min P_U + 1 ≥ 2`.
(ii) No separator lies strictly between `min P_U` and `max P_U` (all separators are free).  The
elements of `P_U` are positions of `A`'s, so the interval `I_U = [min P_U, max P_U]` lies inside one
bin; call it `β(U)`.
(iii) By (C2) the intervals `I_U` are pairwise disjoint.
(iv) The remaining pairs of `U` join `j_U ≥ 0` of the `w_U − 2` bases `(U, u)`, `1 < u < w_U`, to `j_U`
of the `L_U − 2` template positions strictly inside `I_U` (they lie strictly inside by the definition
of `min P_U`, `max P_U`), and by (C1) the pairing between the two chosen sets is the order-reversing
bijection.

Conversely, choose: a map `β`; for every bin `b` a linear order of the items of `β^{−1}(b)`; pairwise
disjoint intervals `I_U` of length `L_U ≥ 2` inside the bins, the intervals inside a bin being arranged
from left to right in the chosen order; and for every item two sets of equal size `j_U` as in (iv).
Pairing `(U, w_U)` with `min I_U`, `(U, 1)` with `max I_U` and the chosen sets by the order-reversing
bijection gives a set `S_0` that satisfies (C1) (the pairs of `U` are order-reversing) and (C2) (the
`I_U` are disjoint), has all separators free (each `I_U` is inside a bin) and no free T
(`[min R_U, max R_U] = [1, w_U]`).  The two constructions are inverse to each other, and
`|S_0| = Σ_U (2 + j_U)`.

It remains to count.  Fix `β` and the orders (`Π_b r_b!` choices).  In bin `b`, with items
`V_1, …, V_r` from left to right (`r = r_b`), the intervals are determined by the numbers
`g_0, …, g_r ≥ 0` of template positions before, between and after them and by the numbers
`n_i := L_{V_i} − 2 ≥ 0`, subject to `Σ g_i + Σ n_i = B_b − 2r`.  For given `n_i` the number of choices
in (iv) for `V_i`, weighted by `x^{j}`, is `Ω_x(w_{V_i} − 2, n_i)`.  So the bin contributes

```
x^{2r} · Σ_{g_0+⋯+g_r+n_1+⋯+n_r = B_b − 2r}  Π_{i=1}^{r} Ω_x(w_{V_i} − 2, n_i)
  = x^{2r} · [z^{B_b − 2r}] (1 − z)^{−(r+1)} Π_{i=1}^{r} ρ(z)^{w_{V_i} − 2} (1 − z)^{−1}
  = x^{2r} · Ψ_x(W_b − 2r, r; B_b − 2r)
```

by Lemma 4.1 (for `r = 0` the bin contributes `1 = Ψ_x(0, 0; B_b)`).  The product over the bins and
the sum over `β` and the orders give the statement.  ∎

([X]: `06_reviews/review_A_code/test_d_prop42.py`, `test_d_big.py` — the statement as written (`b`, `a`
from 3.3, `Ψ_x` from its power-series definition), as an identity of polynomials in `x`, for 19 systems
by brute force (`m = 1, …, 4`, unequal bins, items longer than a bin, instances without exact packing,
up to 17.6 million matchings), and `test_d2_transfer.py` for 9 larger systems of the shape used in §8.
The hypothesis `w_i ≥ 2` is necessary: for `B = (2, 2)`, `w = (1, 2)`, `Q(1, 0) = 4x³`.
The authors' `05_computation/check_soft_packing.py`, check (S), compares the saturated part defined
through "exposure" (Part II) with an explicit sum over spans and gaps, on nine systems.)

---

## 5. Entropic magnification

Throughout this section `x > 0` is fixed and

```
V := (1 + √x)(2 + √x)/√x,        ζ := 1 / (2 (1 + √x)²),        z_1 := 1/(1 + √x).
```

**5.1 A probabilistic form of `Ψ_x`.**  For `z ∈ (0, 1)` let `ξ` be the random variable with values in
`ℕ` and `P_z(ξ = 0) = 1/ρ(z)`, `P_z(ξ = l) = x z^l/ρ(z)` for `l ≥ 1`, and let `S_a` be the sum of `a`
independent copies of `ξ` (`S_0 = 0`).  Then `[z^n] ρ(z)^a = ρ(z)^a z^{−n} P_z(S_a = n)`, and, since
`[z^l](1 − z)^{−(2r+1)} = C(l + 2r, 2r)`,

```
Ψ_x(a, r; N) = ρ(z)^a z^{−N} · E_z[ z^{N − S_a} · C(N − S_a + 2r, 2r) ;  S_a ≤ N ]      (N ≥ 0).      (5.1)
```

**Lemma 5.2 (moments) [P].**  (a) `E_z ξ = μ(z) := x z / ((1 − z)(1 − z + x z))`; `μ` is continuous on
`(0, 1)`, `μ(z) → 0` as `z → 0`, and `μ(z_1) = 1`.  (b) For `0 < z ≤ z_1`: `E_z ξ² ≤ V`.  (c) If
`0 < z ≤ z_1` and `μ(z) ≥ 1/2`, then `z ≥ ζ`.

*Proof.*  `ρ(z) = (1 − z + x z)/(1 − z)`.  (a) `E_z ξ = (x/ρ) Σ_{l ≥ 1} l z^l = x z/(ρ (1−z)²)`, which is
the formula.  At `z_1`: `1 − z_1 = √x/(1 + √x)`, `1 − z_1 + x z_1 = (√x + x)/(1 + √x) = √x`, so
`μ(z_1) = (x/(1+√x)) / ((√x/(1+√x))·√x) = 1`.  (b) `E_z ξ² = (x/ρ) Σ l² z^l = x z (1 + z)/(ρ (1−z)³)
≤ x z (1 + z)/(1 − z)³` because `ρ ≥ 1`; the bound increases with `z`, and at `z_1` it equals
`x · (1/(1+√x)) · ((2+√x)/(1+√x)) · (1+√x)³/x^{3/2} = V`.  (c) `1 − z + x z ≥ 1 − z`, so
`1/2 ≤ μ(z) ≤ x z/(1−z)²`, i.e. `z ≥ (1−z)²/(2x) ≥ (1−z_1)²/(2x) = 1/(2(1+√x)²)`.  ∎

**Lemma 5.3 (lower tail) [P] [L].**  Let `v > 0`, let `ξ_1, …, ξ_a ≥ 0` (`a ≥ 1`) be independent with the
same distribution and `E ξ² ≤ v`, and let `S = ξ_1 + ⋯ + ξ_a`.  For `t > 0`:
`P(S ≤ E S − t) ≤ exp(−t² / (2 a v))`.

([L]: `IMC.lower_tail`, in measure-theoretic form, for independent non-negative variables with
`E ξ_i² ≤ V`; identical distribution is not needed.)

*Proof.*  For `u ≥ 0`, `e^{−u} ≤ 1 − u + u²/2`.  So for `λ ≥ 0`:
`E e^{−λξ} ≤ 1 − λ Eξ + λ² Eξ²/2 ≤ exp(−λ Eξ + λ² v/2)`, and by Markov's inequality
`P(S ≤ ES − t) = P(e^{−λS} ≥ e^{−λ(ES − t)}) ≤ e^{λ(ES − t)} (E e^{−λξ})^a ≤ exp(−λ t + a λ² v/2)`.
Take `λ = t/(av)`.  ∎

**5.4 Setting.**  Let `m ≥ 1`, `k = 3m`, and let `σ_1, …, σ_k`, `B_0` be positive integers with
`Σ σ_i = m B_0` and `B_0/4 < σ_i < B_0/2` for all `i`.  For an integer `j ≥ 1` put `w_i = j σ_i`,
`B = j B_0` (all bins have the size `B`).  For `β : [k] → [m]` let

```
ω(β) := Π_{b=1}^{m} r_b! · x^{2 r_b} · Ψ_x(W_b − 2 r_b, r_b; B − 2 r_b)         (the weight of β),
```

so that `Q(m − 1, 0) = Σ_β ω(β)` by Proposition 4.2 (all `w_i ≥ 2` when `j σ_i ≥ 2`).  Call `β`
*exact* if `W_b(β) = B` for every bin `b`.  If `β` is exact then `r_b(β) = 3` for all `b`: a bin with
`r` items has `r·B/4 < W_b < r·B/2` (and `W_b = 0` if `r = 0`), so `W_b = B` forces `2 < r < 4`.
Hence every exact `β` has the same weight

```
ω* := ( 6 · x^6 · Ψ_x(B − 6, 3; B − 6) )^m .
```

**Lemma 5.5 (entropic magnification) [P].**  In the setting 5.4 let `V′ ≥ V` and `L′ ≥ ln(1/ζ)` be real
numbers and assume

```
j ≥ J := 4 Λ² c_0² m² B_0 + 40 Λ m²,     Λ := 8 (B_0 + 1) V′,     c_0 ≥ 12 + 4 L′ √V′ .
```

Then `Σ_{β not exact} ω(β) < ω*/2`.

*Proof.*  Write `V` for `V′` and `ζ` for `e^{−L′}` in this proof; all that is used of them is
`E_z ξ² ≤ V` for `0 < z ≤ z_1` (Lemma 5.2(b)), `z ≥ ζ` in the situation of Lemma 5.2(c),
`0 < ζ ≤ 1` and `ln(1/ζ) = L′`, and `V > 5` (indeed `(1 + √x)(2 + √x)/√x = 2/√x + 3 + √x ≥ 3 + 2√2`).

Put `N := B − 6` and `η := 2 √(V/N)`.  From `j ≥ 4Λ²c_0²m²B_0` with `Λ² = 64 (B_0+1)² V²`,
`c_0 ≥ 12` and `m, B_0 ≥ 1` we get `jB_0 ≥ 4·64·144·(B_0 + 1)² V² ≥ 16 V (B_0+1)² + 6` (as `V > 5`), so
`N ≥ 16 V (B_0 + 1)²` and `N > 4V`; hence

```
η < 1     and     η ≤ 1/(2 (B_0 + 1)).                                                         (5.2)
```

By Lemma 5.2(a) and the intermediate value theorem there is `z ∈ (0, z_1]` with `μ(z) = 1 − η`
(`1 − η > 0` by (5.2)); fix it.  As `η ≤ 1/2`, Lemma 5.2(c) gives `z ≥ ζ`, and by Lemma 5.2(b)
`E_z ξ² ≤ V`, so also `Var_z ξ ≤ V`.

For `β : [k] → [m]` and a bin `b` put `a_b := W_b − 2r_b ≥ 0` (every item has length `≥ 2`),
`N_b := B − 2r_b` and, when `N_b ≥ 0`,
`E_b := E_z[z^{N_b − S_{a_b}} C(N_b − S_{a_b} + 2r_b, 2r_b); S_{a_b} ≤ N_b]`.  If some `N_b < 0` then
`ω(β) = 0`.  (Under the hypothesis on `j` this does not occur: `Λ ≥ 16(3 + 2√2) > 93`, so
`B ≥ j ≥ 40Λm² > 6m ≥ 2r_b`.)  Otherwise, by (5.1),

```
ω(β) = ( Π_b r_b! x^{2 r_b} ) · ρ(z)^{Σ_b a_b} z^{−Σ_b N_b} · Π_b E_b
     = ( Π_b r_b! ) · x^{2k} · ρ(z)^{mB − 2k} z^{−(mB − 2k)} · Π_b E_b ,                        (5.3)
```

because `Σ_b r_b = k`, `Σ_b W_b = Σ_i w_i = mB`.  The factor `x^{2k} ρ^{mB−2k} z^{−(mB−2k)}` is the same
for all `β`.

*Exact `β`.*  Here `r_b = 3`, `a_b = N_b = N`.  `E_z S_N = (1 − η)N` and `Var_z S_N ≤ NV`, so by
Chebyshev's inequality `P_z(|S_N − (1 − η)N| ≤ ηN) ≥ 1 − NV/(ηN)² = 3/4`.  On this event `S_N ≤ N` and
`N − S_N ≤ 2ηN = 4√(VN)`; the binomial coefficient is `≥ 1` and `z ≥ ζ`.  Therefore

```
E_b ≥ (3/4) · ζ^{4√(VN)}      for every bin of an exact β.                                      (5.4)
```

*Non-exact `β` with all `N_b ≥ 0`.*  Since `Σ_b (W_b − B) = 0` and not all terms vanish, some bin `c`
has `d := W_c − B > 0`; `d` is a multiple of `j`, so `d ≥ j`.  For this bin `a_c = N_c + d`,
`E_z S_{a_c} = (1 − η) a_c`, and `S_{a_c} ≤ N_c` means `S_{a_c} ≤ E_z S_{a_c} − t` with
`t = (1 − η) a_c − N_c = d − η a_c`.  Now `a_c ≤ W_c = B + d` and, by (5.2),
`η (B + d) ≤ (B + d)/(2(B_0 + 1)) ≤ d/2`, the last step because `B = j B_0 ≤ d B_0`.  So `t ≥ d/2 > 0`
and Lemma 5.3 gives

```
P_z(S_{a_c} ≤ N_c) ≤ exp( − d² / (8 (B + d) V) ) ≤ exp( − j / (8 (B_0 + 1) V) ) = e^{−j/Λ},
```

using that `d²/(B + d)` increases with `d` and equals `j/(B_0 + 1)` at `d = j`.  In every bin with
`r_b ≥ 1`, `0 < z < 1` and `N_b − S_{a_b} ≥ 0` on the event, so
`E_b ≤ C(N_b + 2r_b, 2r_b) · P_z(S_{a_b} ≤ N_b) ≤ B^{2 r_b} · P_z(S_{a_b} ≤ N_b)`
(`N_b + 2r_b = B`); in a bin with `r_b = 0`, `E_b = z^{B} ≤ 1`.  Hence

```
Π_b E_b ≤ B^{2k} · e^{−j/Λ}      for every non-exact β.                                         (5.5)
```

*Comparison.*  By (5.3)–(5.5), and `Π_b r_b! ≤ k!`, for every non-exact `β`

```
ω(β)/ω* ≤ (k!/6^m) · B^{2k} · e^{−j/Λ} · (4/3)^m · ζ^{−4m√(VN)} .
```

There are at most `m^k` maps `β`.  With `k = 3m`, `k! ≤ (3m)^{3m}`, `N ≤ B = jB_0`,
`ln y ≤ 2√y` for `y > 0`, and `ln(3m) ≤ 3m`:

```
ln( Σ_{β not exact} ω(β)/ω* )
   ≤ 3m ln m + 3m ln(3m) + 6m ln(jB_0) + m ln(4/3) + 4m ln(1/ζ) √(V j B_0) − j/Λ
   ≤ 18 m² + m + (12 + 4 ln(1/ζ) √V) · m √(j B_0) − j/Λ
   ≤ 18 m² + m + c_0 m √(j B_0) − j/Λ .
```

From `j ≥ 4Λ²c_0²m²B_0` we get `c_0 m √(jB_0) ≤ j/(2Λ)`, and from `j ≥ 40Λm²` we get
`18m² + m + 1 ≤ 20 m² ≤ j/(2Λ)`.  So the logarithm is `≤ −1 < ln(1/2)`.  ∎

*Remarks.*  (1) Nothing but Chebyshev's inequality and an exponential Markov inequality is used; no
local limit theorem.  (2) The mechanism: at a fixed `x`, an item of true length `w` bound to a stretch
of the template of a different length keeps only a fraction `e^{−Θ((w − L)²/w)}` of its internal
pairings.  Scaling all lengths by `j` makes every wrong assignment pay `e^{−Θ(j)}` — the role played in
[DSW] by multiplying the energy by `j`.  (3) `J` is a polynomial in `m`, `B_0` whose coefficients depend
only on `x`; the lemma is stated with upper bounds `V′`, `L′` so that an algorithm working with
rational numbers can compute a valid `j`.

(4) *Numerical evidence and its limits (referee B).*  The conclusion of the lemma cannot be observed
in its own range by exact evaluation of `Ψ_x` or by enumeration: `J ≥ 10^{10}` for the smallest
instances of 5.4 and `J ≈ 10^{21}` or more for the instances produced by Lemma 6.1 (see (5) for what
can be done there).  What was computed, with exact integer arithmetic, in the setting and
with the normalisation of the lemma (`06_reviews/review_B_code/`, `t3`, `t4`, `t4b`): every step of the
proof ((5.2), the Chebyshev event, (5.4), `t ≥ d/2`, the three successive tail bounds, (5.5), the
comparison) at the smallest `j` allowed by (5.2), for `x ∈ [10^{−4}, 10^{4}]`; and the true ratio
`R(j) = Σ_{β not exact} ω(β)/ω*` over all maps `β` for nine instances and `j ≤ 6000`.  In those runs
`R(j)` first rises (to `e^{20}` for `m = 5`), then decays like `exp(−j√x/(2B_0))`, and falls below `1/2`
at a `j` between 1 and about 4500 depending on `x`, `m`, `B_0` — eight to twelve orders of magnitude
below `J`.  So the constant `J` is very wasteful, and a growing scaling factor is necessary.  The
authors' `05_computation/dominance_numerics.py` is an illustration on a system that is *not* an
instance of 5.4 (two items per bin) and with a different normalisation.

(5) *The conclusion evaluated at the scaling factor of the algorithm.*  Although brute force is
impossible there, the weights `ω(β)` can be bounded tightly at any size: by Lemma 4.1′,
`Ψ_x(a, r; N) = Σ_i t_i` with `t_i = C(a, i) C(N + 2r, 2r + i) x^i` unimodal in `i`
(`t_{i+1} ≥ t_i ⇔ (a − i)(N − i)x ≥ (i + 1)(2r + i + 1)`), so
`ln t_max ≤ ln Ψ_x(a, r; N) ≤ ln t_max + ln(min(a, N) + 1)`, where the index of the largest term is
found exactly and `ln t_max` is evaluated by Stirling's series in 60-digit arithmetic.
`05_computation/check_domination_at_threshold.py` does this for every map `β`, with `j` equal to the
scaling factor of §8 (`j ≈ 10^{11}` to `10^{35}`), for two instances of 5.4 and for the instance that
Lemma 6.1 produces for the graph with edges `u_1v_1, u_1v_2, u_2v_2`, at `x ∈ {1/2, 1, 2, 27/10, 10}`,
and for the instance of `K_{2,2}` at `x ∈ {1, 2}`.  In every case the upper bound obtained for
`ln(Σ_{β not exact} ω(β)/ω*)` is below `−10^{10}` (the lemma asserts `< ln(1/2)`), and the number of
exact maps is the predicted one (`6 = 1·3!` and `48 = 2·4!` for the two graphs), so that the last step
of the algorithm returns `pm(G)`.  For `x = 1` the bounds are cross-checked against the closed form
`Ψ_1(a, r; N) = C(N + a + 2r, N)`.  This is a numerical evaluation of the conclusion of the lemma, and
of the last step of §8, at the size at which they are used; the sum over `β` is taken from the formula
of Proposition 4.2, not from an oracle, and a numerical evaluation on a few instances is not a proof.
Referee B carried out the same kind of evaluation independently and before reading our script
(`06_reviews/review_B_code/`, `t8`: exact at `x = 1`; `t9`: the same bracket at rational `x ≠ 1`), for
the instances of Lemma 6.1 of three graphs with `n = 2` (two disjoint edges, the path, `K_{2,2}`), for
`x` from `1/100` to `100`, and over the whole range of `j` from `1` to beyond `J`: the numbers of exact
maps are `2`, `6`, `48`, the ratio falls below `1/2` at a `j` between `10^3` and `10^6` and stays there,
and at the seven parameter sets common to both computations the results agree to all printed digits.

---

## 6. From perfect matchings to exact packings

**Lemma 6.1 [P] [X].**  Let `G` be a bipartite graph with parts `{x_1, …, x_n}`, `{y_1, …, y_n}`, `n ≥ 1`,
edge set `E`, `m = |E|`, and every vertex of degree at least one.  Put

```
R := n + 13,      D := 2 n R (R + 1),      B_0 := 30 D + 7,
```

and define `3m` items with sizes

```
for every edge e = x_i y_j:        u_e          of size  10 D − i R − j R² + 4
for every vertex x_i:              one item     of size  10 D + i R + 1         ("actual")
                                   deg(x_i) − 1 items of size 11 D + i R + 1    ("dummy")
for every vertex y_j:              one item     of size  10 D + j R² + 2        ("actual")
                                   deg(y_j) − 1 items of size  9 D + j R² + 2   ("dummy").
```

Then (a) the sizes are positive integers, lie strictly between `B_0/4` and `B_0/2`, are bounded by
`12 D = O(n³)`, and sum to `m B_0`; (b) the number of maps `β` from the `3m` items to `m` labelled bins
with every bin receiving total size exactly `B_0` equals

```
pm(G) · m! · Π_{v vertex of G} (deg(v) − 1)! ,
```

where `pm(G)` is the number of perfect matchings of `G`.

*Proof.*  (a) `iR + jR² ≤ n(R + R²) = D/2`.  So `u_e ∈ [9.5 D, 10 D + 4]`, the `x`-items lie in
`[10 D, 11.5 D + 1]`, the `y`-items in `[9 D, 10.5 D + 2]`; all sizes are in `[9D, 11.5D + 1]`, and
`B_0/4 = 7.5D + 1.75 < 9D`, `B_0/2 = 15D + 3.5 > 11.5 D + 1` (as `D ≥ 2`).  The sum: the edge items give
`10Dm + 4m − Σ_e (iR + jR²)`; the `x`-items give `Σ_i deg(x_i)(iR + 1) + 10Dn + 11D(m − n)`; the
`y`-items give `Σ_j deg(y_j)(jR² + 2) + 10Dn + 9D(m − n)`.  As `Σ_i deg(x_i) i R = Σ_e iR`, likewise for
`y`, and `Σ_i deg(x_i) = Σ_j deg(y_j) = m`, the total is `10Dm + 4m + m + 2m + 20Dm = m(30D + 7)`.

(b) *Which sets of items have total size `B_0`.*  By (a) such a set has exactly three elements (two
have total `< B_0`, four have total `> B_0`).  `R` divides `D`, so modulo `R` the sizes are `4` (edge
items), `1` (`x`-items), `2` (`y`-items), and `B_0 ≡ 7`.  The residues of three items add up to a number
between `3` and `12`; as `R ≥ 14`, it is `≡ 7 (mod R)` only if it equals `7`, and among the multisets of
three elements of `{1, 2, 4}` only `{1, 2, 4}` has sum `7`.  So the set consists of one edge item
`u_e`, `e = x_i y_j`, one `x`-item of some `x_{i′}` with coefficient `c ∈ {10, 11}` of `D`, and one
`y`-item of some `y_{j′}` with coefficient `c′ ∈ {10, 9}`.  Its total is
`(10 + c + c′) D + (i′ − i) R + (j′ − j) R² + 7`, which equals `B_0` iff
`(c + c′ − 20) D + (i′ − i) R + (j′ − j) R² = 0`.  Since
`|(i′ − i) R + (j′ − j) R²| ≤ (n − 1)(R + R²) < D` and `c + c′ − 20 ∈ {−1, 0, 1}`, this forces
`c + c′ = 20` and `(i′ − i) + (j′ − j) R = 0`; as `|i′ − i| < R`, `j′ = j` and `i′ = i`.  So the sets
of total size `B_0` are exactly the *triples* `{u_e, an item of x_i, an item of y_j}`, `e = x_i y_j`,
in which both vertex items are actual (`c = c′ = 10`) or both are dummy (`c = 11`, `c′ = 9`).

*Counting.*  A map `β` with all bins exact partitions the items into `m` triples, one per bin.  Let
`M` be the set of edges whose triple is actual.  Every vertex has exactly one actual item, which lies
in exactly one triple, together with an edge item of an edge at that vertex; so `M` is a perfect
matching.  Conversely, given a perfect matching `M`, the triples are obtained by choosing, for every
vertex `v`, a bijection between its `deg(v) − 1` dummy items and its `deg(v) − 1` edges outside `M`
(`(deg(v) − 1)!` ways), and then the `m` triples are distributed over the `m` labelled bins in `m!`
ways.  Different choices give different maps `β`.  ∎

([X]: `06_reviews/review_A_code/test_e_lemma61.py` — all 273 graphs with `n ≤ 3` and 157 graphs with
`n = 4, 5, 6`, all subsets of total `B_0` enumerated; `05_computation/check_lemma_M.py` — 10 graphs,
subsets of at most five items (six items exceed `B_0`).  [L]: the arithmetic core — the bounds of (a),
the residue argument and the equation forcing `c + c′ = 20`, `i′ = i`, `j′ = j` — is
`IMC.size_bounds_*`, `IMC.residues_sum`, `IMC.residues_perm`, `IMC.triple_sum_iff`,
`IMC.length_eq_three`; the counting paragraph is not formalised.)

*Remark (status of Lemma 6.1).*  That counting the solutions of numerical partition problems with
polynomially bounded numbers is #P-hard is known: Garey–Johnson's reductions 3DM → 4-PARTITION →
3-PARTITION can be made to preserve the number of solutions up to a known factor ([DSW] Lemma 31 for
#4-PARTITION; Bosboom et al., *Path puzzles: discrete tomography with a path constraint is hard*,
Graphs Combin. 2020, for Numerical 3-/4-dimensional matching).  Lemma 6.1 is a variant of this chain —
directly from bipartite perfect matchings, for labelled bins, with an explicit factor and with the
bounds `B_0/4 < σ_i < B_0/2` that §5 needs.  It is proved here in full so that Theorem 1 does not depend
on a counting version that we have not verified in the form required; no novelty is claimed.

---

## 7. A by-product: a short proof that the count of maximum structures is #P-hard

**Proposition 7.1 [P] [X].**  Let `σ_1, …, σ_k ≥ 1` and `B_1, …, B_m ≥ 1` with `Σ σ_i = Σ B_b`.  In the
system `𝒮(B; σ; m − 1, 0)` (no A-probes) the number of **unpseudoknotted** structures in which every
base is paired — the unpseudoknotted structures with the maximum conceivable number `Σ B_b + m − 1` of
pairs — is

```
(m − 1)! · Σ_{β : [k] → [m] with W_b(β) = B_b for all b}  Π_b r_b(β)! .
```

*Proof.*  Let `S ∈ Ω` have every base paired.  Every separator is paired with a C-probe; by (C3) no
item `U` has a separator strictly inside `[min P_U, max P_U]`, so all partners of `U` lie in one bin
`β(U)` (every base of `U` is paired with a template `A`, as there are no A-probes).  All `A`'s of bin
`b` are paired, with `T`'s of items assigned to `b`, and all `T`'s of those items are paired inside
`b`: `W_b(β) = B_b`.  By (C2) the intervals `I_U` of the items of a bin are disjoint; as every position
of the bin is paired they are consecutive, with `|I_U| = σ_U`, and (C1) forces the pairing of `U` with
`I_U`.  So `S` is determined by `β`, the order of the items in each bin, and the bijection between the
C-probes and the separators; conversely each such datum gives a structure satisfying (C1)–(C4).  ∎

With Lemma 6.1 this gives a reduction, of a few lines, from counting perfect matchings to [DSW]'s
problem #MULTI-PKF-SSP (their Theorem 37), and with 3-PARTITION in place of Lemma 6.1 a proof that
deciding whether `c` strands have an unpseudoknotted structure with at least `K` pairs is NP-hard in
the strong sense (the theorem of Condon–Hajiaghayi–Thachuk).  Those theorems are theirs.  What is
recorded here is only that homopolymer strands and single-base "wall" strands suffice; every
ingredient is in the literature (§11): the wall is Condon–Hajiaghayi–Thachuk's trim domain with
`E = 1`, and reductions from numerical partition problems to structure prediction exist in
neighbouring settings (Lyngsø 2004 and [DSW] Theorem 32: one strand with pseudoknots, stacking model;
Boehmer–Berkemer–Will–Ponty 2024: several strands, a richer energy model).  Neither our search nor the
independent prior-art assessment found this particular reduction for the pure base-pair model; a
failed search is not a proof of novelty.

([X]: `06_reviews/review_A_code/test_f_prop71.py`, 12 systems; `05_computation/check_soft_packing.py`,
check (W).)

---

## 8. Proof of Theorem 1

Let `x > 0` be rational and let `G` be the input graph, a simple bipartite graph with parts of size `n`
and `m ≤ n²` edges.  If `n = 0`, output `1`.  If some vertex has degree `0`, output `0`.  Otherwise:

1. Compute the sizes `σ_1, …, σ_{3m}` and `B_0` of Lemma 6.1.
2. Compute rational numbers `V̂ ≥ V` and `L̂ ≥ ln(1/ζ)` — for instance, with `x̂ := max(x, 1/x) ≥ 1`:
   `V̂ := (1 + x̂)(2 + x̂) x̂` and `L̂ := 2(1 + x̂)²` (indeed `√x ≤ x̂`, `1/√x ≤ x̂`, and
   `ln(1/ζ) = ln(2(1 + √x)²) ≤ 2(1 + √x)²`).  Put `Λ := 8(B_0 + 1)V̂`, `c_0 := 12 + 4 L̂ V̂`
   (`≥ 12 + 4 L̂ √V̂` because `V̂ ≥ 1`) and let `j := 4Λ²c_0²m²B_0 + 40Λm²`, rounded up to an integer:
   the hypothesis of Lemma 5.5 holds with `V′ = V̂`, `L′ = L̂`.  Put `w_i := j σ_i`, `B := j B_0`,
   `W := Σ w_i = m B`.
3. For `0 ≤ r ≤ m − 1` and `0 ≤ s ≤ W` ask the oracle for `Z(r, s) := Z_x(𝒮((B, …, B); w; r, s))`.
4. Compute `Y := Σ_{r,s} κ_{r,s} Z(r, s)` with the coefficients of Lemma 3.5, and
   `Φ := 6 x^6 Ψ_x(B − 6, 3; B − 6)`.
5. Output `⌊Y/Φ^m⌋ / (m! · Π_v (deg(v) − 1)!)`.

*Correctness.*  By Lemma 3.5, `Y = Q(m − 1, 0)`; by Proposition 4.2 (all `w_i ≥ 2`),
`Y = Σ_β ω(β)`.  By Lemma 6.1(a) the hypotheses of 5.4 hold with `k = 3m`, and
the exact maps `β` for the scaled sizes are the exact maps for `(σ, B_0)`; let `n*` be their number.
By 5.4 and Lemma 5.5, `Y = n* Φ^m + Σ_{β not exact} ω(β)` with `0 ≤ Σ_{β not exact} ω(β) < Φ^m/2`
(`Φ > 0`, since `Ψ_x(B − 6, 3; B − 6) ≥ C(B, 6) > 0`: the term `i = 0` of Lemma 4.1′).  Hence
`⌊Y/Φ^m⌋ = n*`, and by Lemma 6.1(b) the output is `pm(G)`.

*Running time.*  `B_0 = O(n³)`; `J` is a polynomial in `m ≤ n²` and `B_0`; so `B`, `W` and the number
`m(W + 1)` of oracle calls are polynomial in `n`, and each system has `O(mB)` bases.  The numbers
`κ_{r,s}`, `Ψ_x(B − 6, 3; B − 6) = Σ_{i=0}^{B−6} C(B − 6, i) C(B, 6 + i) x^i` (Lemma 4.1′), and the
oracle's answers
(rationals of polynomial bit length, because `Z_x(s)` is a polynomial in `x` of degree at most half the
number of bases with non-negative integer coefficients, each at most the number of structures) are
handled in exact rational arithmetic in polynomial time.  ∎

*Proof of Corollary 1.1.*  Theorem 1 with `x = 1`.  ∎

---

## 9. Proof of Theorem 1′

Fix rationals `0 < x_− < x < x_+` and an integer `p_0` with `2^{−p_0} ≤ min(x − x_−, x_+ − x)`; these
depend only on `x` and are built into the reduction (nothing else about `x` is: `x` need not be
computable).  Put `X := max(1, x_+)`, `X′ := max(1, 1/x_−)`, `c_X := ⌈log_2(1 + X)⌉`.  Run the algorithm
of §8 with `x̂ := max(X, X′)` in step 2, so that Lemma 5.5 holds for the true `x`.  The queried systems
`𝒮((B, …, B); w; r, s)`, `r ≤ m − 1`, `s ≤ W = mB`, have between `mB` and `N_0 := 3mB + 2m` bases.

*Approximations of `x` from the oracle.*  The system `(A^{N−1}, T)` (two strands, `N ≥ 2` bases) has
the empty structure and `N − 1` structures with one pair, all unpseudoknotted: `Z_x = 1 + (N − 1)x`.
If `z_A` is the oracle's answer for it with relative accuracy `2^{−p′}`, then `x̃ := (z_A − 1)/(N − 1)`
satisfies `|x̃ − x| ≤ 2^{−p′}(1 + (N − 1)x)/(N − 1) ≤ 2^{−p′}(1 + X) ≤ 2^{−p′ + c_X}`.  We use `N = mB`.

Let `F := Y/Φ^m`, where `Y = Q(m−1, 0)` and `Φ = 6x^6 Ψ_x(B − 6, 3; B − 6)`.  By §8, `F ∈ [n*, n* + 1/2)`.
It suffices to compute a rational `F̃` with `|F̃ − F| < 1/4`: then `n* = ⌊F̃ + 1/4⌋`.  Let `p ≥ p_0`, let
`x̃` be a rational with `|x̃ − x| ≤ 2^{−p}` (so `x̃ ∈ [x_−, x_+]`), obtained as above from an answer of
relative accuracy `2^{−(p + c_X)}`, let `z_{r,s}` be the oracle's answers,
`|z_{r,s} − Z(r, s)| ≤ 2^{−p} Z(r, s)`, and put

```
Ỹ := Σ_{r,s} κ_{r,s}(x̃) z_{r,s},      Φ̃ := Φ evaluated at x̃,      F̃ := Ỹ/Φ̃^m,
```

where `κ_{r,s}(y)` and `Φ(y)` denote the expressions of Lemma 3.5 and §8 with `y` in place of `x`.
All of these are computed in exact rational arithmetic from `x̃` and the `z_{r,s}`.

*Bounds, for `y ∈ [x_−, x_+]`.*

(i) `0 < Z(r, s) ≤ Z_max := N_0! · X^{N_0}`: a system with at most `N_0` bases has at most `N_0!`
structures, each with at most `N_0/2` pairs.  Also `z_{r,s} ≤ 2 Z_max`.

(ii) `κ_{r,s}(y) = c · Σ_{l=s}^{W} (C(l, s)/l!) · y^{−(m−1+l)}` with `|c| = C(m−1, r)/(m−1)! ≤ 2^{m−1}`.
As `Σ_{l ≥ s} C(l, s)/l! = (1/s!) Σ_{l ≥ s} 1/(l − s)! ≤ e < 3` and `y^{−1} ≤ X′`:
`|κ_{r,s}(y)| ≤ K := 3·2^{m−1} X′^{m+W}` and `|κ′_{r,s}(y)| ≤ K′ := 3·2^{m−1} (m + W) X′^{m+W+1}`.

(iii) `Φ(y) = 6 y^6 Σ_{n=0}^{B−6} c_n(y) C(B − n, 6)`, `c_n(y) = [z^n] (1 + y z/(1−z))^{B−6}`, is a
polynomial in `y` of degree at most `B` with non-negative coefficients.  Since
`Σ_n c_n(y) 2^{−n} = (1 + y)^{B−6}`, `c_n(y) ≤ 2^{n}(1 + y)^{B−6}`, so
`Φ(y) ≤ Φ_max := 6 X^6 · B · B^6 · 2^{B} (1 + X)^{B}`.  The constant term of `Ψ` in `y` is `C(B, 6) ≥ 1`
(`B ≥ 6`), so `Φ(y) ≥ Φ_min := 6 X′^{−6}`.  For a polynomial `P` of degree `≤ B` with non-negative
coefficients, `0 ≤ P′(y) ≤ (B/y) P(y)`; hence `|Φ′(y)| ≤ B X′ Φ_max`.

*Errors.*  By the mean value theorem and (i)–(iii):

```
|Ỹ − Y| ≤ Σ_{r,s} ( |κ_{r,s}(x̃) − κ_{r,s}(x)| · z_{r,s} + |κ_{r,s}(x)| · |z_{r,s} − Z(r,s)| )
        ≤ m (W + 1) (2 K′ + K) Z_max · 2^{−p} =: E_1 · 2^{−p},
|Φ̃ − Φ| ≤ B X′ Φ_max · 2^{−p} =: E_2 · 2^{−p},
|Φ̃^{−m} − Φ^{−m}| = |Φ^m − Φ̃^m| / (Φ^m Φ̃^m) ≤ m Φ_max^{m−1} E_2 2^{−p} / Φ_min^{2m},
Y = F Φ^m ≤ (m^{3m} + 1) Φ_max^m        (n* is at most the number m^{3m} of maps β),
|F̃ − F| ≤ |Ỹ − Y| · Φ̃^{−m} + Y · |Φ̃^{−m} − Φ^{−m}|
        ≤ ( E_1 Φ_min^{−m} + (m^{3m} + 1) m Φ_max^{2m−1} E_2 Φ_min^{−2m} ) · 2^{−p} =: E_3 · 2^{−p}.
```

`log_2 E_3` is bounded by a polynomial `P_1(n)` in `n`, because `m ≤ n²`, `B`, `W`, `N_0` are polynomial
in `n`, and `X`, `X′` are constants.  Take `p := max(p_0, P_1(n) + 3)`; then `|F̃ − F| ≤ 1/8`.  All
numbers handled have bit length polynomial in `n`: the oracle's answers are dyadic rationals
`a/2^{q(N)+2}` with `a ≤ 2^{q(N)+3} Z_max`, `x̃` has `O(q(N) + log Z_max)` bits, and `κ_{r,s}(x̃)`,
`Φ(x̃)^m` are evaluated in exact rational arithmetic on numbers of polynomially many bits.  Every
queried system — including `(A^{mB−1}, T)` —
has at least `mB ≥ n` bases, so with a non-decreasing polynomial `q` such that
`q(n) ≥ max(p_0, P_1(n) + 3) + c_X` for all `n`, an oracle of relative accuracy `2^{−q(N)}` on systems
with `N` bases suffices: its answers on systems with `N ≥ n` bases have relative accuracy at most
`2^{−q(n)} ≤ 2^{−(p + c_X)}`.  ∎

*Remarks.*  (1) If `x` is rational, or if approximations of `x` are computable in polynomial time, the
query to `(A^{mB−1}, T)` is unnecessary.  (2) The proof bounds the required precision by a polynomial in
`n` evaluated at `N ≥ n`, which is wasteful.  Referee B derives from the definitions of `E_1`, `E_2`,
`E_3` that `log_2 E_3 ≤ N_0 log_2 N_0 + 3m log_2 m + C_x N_0`, so that Theorem 1′ holds with
`q(N) = O(N log N)`; we have not re-derived this and do not use it.

## 10. Consequences for the reductions of [DSW] in the setting (H1)

Let (H1) be the base-pair matching model for unpseudoknotted structures of an unbounded number of
strands, and fix a rational `x > 0`, i.e. a temperature and the unmagnified model.

**Corollary 10.1 [P, given the facts quoted].**  At every fixed rational `x > 0`, in the setting (H1):
`#SSEL ≤_T PF`, `dMFE ≤_T dPF` and `PF ≤_T dPF`, by reductions all of whose oracle calls are at the
same `x` (grey in the sense F2 of the frozen statement).

*Proof.*  Write `x = u/v` with positive integers `u`, `v`.  (a) `PF ≤_T dPF`: for a system with `N`
bases, `v^{⌊N/2⌋} Z_x(s)` is a positive integer `≤ N!·max(u, v)^{N}`; a binary search with the oracle
"is `Z_x(s) ≥ k`?" on rational thresholds finds it with polynomially many calls on the same `s`.
(With an approximate PF oracle in the sense of F3 the exact value is recovered by rounding
`v^{⌊N/2⌋}·z` to the nearest integer once the relative accuracy is below `1/(2·N!·max(u,v)^N)`.)  (b) `#SSEL ≤_T PF`: the number of
structures of `s` with exactly `K` pairs is a function in #P — a structure is a polynomial-size object
and unpseudoknottedness is decidable in polynomial time (Part II, Proposition II.6) — and by Theorem 1
every function in #P is computable in polynomial time with the oracle `Z_x`.  (c) `dMFE ≤_T dPF`:
dMFE is in NP ⊆ P^{#P}, and P^{#P} ⊆ P^{Z_x} ⊆ P^{dPF_x} by Theorem 1 and (a).  ∎

For every real `x > 0` the same holds, by Theorem 1′, with the oracles of F3 (approximate PF; rational
thresholds for dPF), where "computing PF" in `PF ≤_T dPF` means approximating it to any polynomial
number of bits (binary search on the interval `[1, N!·X^N]`, with a built-in rational `X ≥ max(1, x)`)
and then, through Theorem 1′ and (b), obtaining all level counts.  For an `x` that is not computable the
reductions depend on `x` only through finitely many built-in rational constants.  Reductions (b) and
(c) are generic consequences of hardness: they would hold for any function in FP^{#P}, respectively any
problem in P^{#P}, in place of #SSEL and dMFE.  So
in (H1) the three magnification-based reductions can be replaced by magnification-free ones at
**every** temperature `0 < T < ∞`.  These reductions are not instance-preserving: they query walled
packing systems, not the input strands.

**What this does not cover.**  The second hard setting of [DSW] (base-pair *stacking* model, one strand,
pseudoknots) — see Part III and Part IV.  The convention in which strands of equal sequence are
indistinguishable — see Part IV.  The nearest-neighbour model.

---

## 11. Relation to earlier work

Added after the independent prior-art assessment (`06_reviews/PRIOR_ART_ASSESSMENT.md`, which lists every
query and every source with the way it was inspected; we re-checked its key quotations against the
downloaded texts).  "Not found" below always means: not found by two bounded searches on 2026-11-29.
In particular the doctoral thesis of A. Shalaby (Maynooth, defended November 2026, not public) could
not be inspected.

**The statement.**  The closest published result is [DSW] Theorem 38: the same model and ensemble, with
the partition-function oracle queried at `N` different temperatures (their Theorem 22 and §3.5.2).
Their Future work 3 asks for the removal of this; the follow-up arXiv:2611.27945v2 does not address it.
A statement of #P-hardness of the multi-strand base-pair partition function at a fixed temperature, or
of counting all unpseudoknotted structures of an unbounded number of strands, was not found.
A. Shalaby and D. Woods (ICALP 2025, §1.3) ask whether "problems counting numbers of structures" are
#P-complete; [DSW] answer this for structures with a prescribed number of pairs, Corollary 1.1 for the
total number.

Two qualifications.  (i) For Boltzmann factors of the form `e^α`, `α ≠ 0` algebraic, fixed-temperature
hardness in (H1) is a corollary of [DSW] Theorems 37–38 and a published decoding technique (Part III);
what Theorem 1 adds is every other `x`, in particular rational `x` and `x = 1`, an exact oracle, and
independence from the reduction of Condon–Hajiaghayi–Thachuk.  (ii) In the *domain-level* model of
Demaine et al. (DNA 30, 2024) with one-domain strands and an arbitrary bipartite binding relation,
structures are the matchings of a bipartite graph, and hardness of that partition function at every
fixed temperature follows from classical results on the matching polynomial (Valiant 1979; see e.g.
A. Sinclair's lecture notes, "computing the matching polynomial at any fixed value λ ≠ 0 is #P-hard").
Demaine et al. state only the hardness of counting structures of a given energy (their Theorem 23).
So Theorem 1 is a fixed-temperature hardness result for a *sequence-level* model with the
non-crossing constraint, not the first such result for any abstraction of nucleic acids.

**The programme.**  Proving hardness at each fixed value of a parameter by modifying the instance,
instead of varying the parameter, is classical in counting complexity: Valiant 1979; Jerrum 1987
(monomer–dimer systems; "hard for any fixed rational number z other than 1 or −1" for the Ising
generating function); Jaeger–Vertigan–Welsh 1990 (Tutte polynomial).

**Walls (§2, §3, §7).**  The mechanism — a stretch of `G` on a template, bound to a separate strand of
`C`, isolates what lies on its two sides, because a strand pairing on both sides would create a
pseudoknot — is the trim / trim-complement device of Condon–Hajiaghayi–Thachuk (DNA 27, 2021:
`Trm = G^E`, strands `C^E`, separators `A^{6E}` with strands `T^{6E}`; "or a pseudoknot would form"),
used again in [DSW] Lemma 39.  Our walls are this device with `E = 1`.  What differs is what stands
between the walls (homopolymer bins and items instead of code-word domains) and that the occupancy of
the walls is *measured* by varying the number of wall strands.

**Numerical partition problems.**  Reductions from bin packing or `k`-PARTITION to structure prediction
exist for one strand with pseudoknots in the stacking model (Lyngsø 2004; [DSW] Theorem 32), for energy
barriers (Maňuch–Thachuk–Stacho–Condon: 3-PARTITION), and for multi-strand minimum free energy with
repeat strands `(CAG)^{s_i}` in an energy model with association and multiloop terms
(Boehmer–Berkemer–Will–Ponty, WABI 2024, Theorem 19; they write that their reduction "requires more
than the naive base pair maximization model").  Proposition 7.1 is a reduction of this family for the
pure base-pair model; it was not found in print.

**Probe strands (§3; Part II).**  Adding `k` auxiliary one-site particles, so that every configuration
is multiplied by a known function of its number of unsaturated sites, then varying `k` and inverting a
linear system, is Valiant's reduction "PERFECT MATCHINGS ≤ IMPERFECT MATCHINGS" (SIAM J. Comput. 8
(1979), reduction 6: `k` pendant nodes at every vertex, factor `(k+1)^r`); see also Jerrum 1987,
Reduction C, and, with a common pool of auxiliary vertices, Curticapean 2016 (apex vertices, factor
`k!`).  Proposition 3.4 and Part II, Theorem II.5 transpose this device to strands.  The differences:
strands cannot be attached to chosen bases, so there is one pool (falling factorials and binomial
inversion instead of powers and a Vandermonde system); and the non-crossing constraint decides which
unpaired bases a probe can reach (those on a loop containing a nick), which has no counterpart for
matchings.  No use of auxiliary strands for interpolation was found in the nucleic-acid literature.

**Length scaling (§5).**  Replacing a change of the weight by a change of the instance that makes the
wanted term dominate, and then truncating, is the blow-up technique of counting complexity: Valiant
1979 (chains simulate small probabilities; multiplicities `k^p`, `(k!)^i`), the standard proofs for
`s`–`t` paths and independent sets in the lecture notes of Sinclair and of Jerrum, and the
stretching/thickening operations of Jaeger–Vertigan–Welsh — a `k`-thickening is exactly [DSW]'s
magnification by `k`, performed on the instance.  In those cases the transformation gives an exact
identity.  For strands no such identity is available (scaling the lengths changes the structure space;
`03_research/FAILED_APPROACHES.md`, F1), and §5 replaces it by a domination estimate (Lemma 5.5).  The
name "entropic magnification" is a label for this instance of the blow-up technique, not a claim of a
new kind of technique.  The two-strand weight `Ω_x(a, b) = Σ_j C(a, j) C(b, j) x^j` is a homogeneous
pairing model of two strands of unequal lengths, studied in physics as the generalised
Poland–Scheraga model (Garel–Orland 2004; Giacomin–Khatib; Berger–Giacomin–Khatib — abstracts only
were read); we do not know whether the Gaussian cost of a length mismatch is stated there in the form
used here.

**What we regard as the contribution of Part I**, subject to all of the above: the combination — a
packing instance whose soft (non-extremal) structures can be summed exactly (Proposition 4.2), probes
that isolate the saturated part at a fixed temperature (Lemma 3.5), and the domination lemma that
makes exact packings win at every fixed `x > 0` (Lemma 5.5) — and the resulting Theorems 1, 1′ and
Corollary 1.1.
