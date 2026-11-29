# Part II — General tools: faces, exposure, probe strands, recognition, deletion

Labels as in Part I: **[P]** proved here, **[K]** quoted, **[X]** also checked by exhaustive computation.
Part I does not depend on this part except for Proposition II.6 (used in Corollary 10.1(b)).  The model
is that of Part I §1.1: systems of distinguishable strands, structures, orders `π`, `Ω(s)`.

The objects of this part (polymer graph, loops, exterior loops, the uniqueness of the strand order of a
connected structure) are classical: Dirks, Bois, Schaeffer, Winfree, Pierce, SIAM Review 49 (2007),
§2.1 and Theorem 2.1, [K] — known to us through the quotations in [DSW] and in the MetricChain archive,
not read in the original.  They are re-proved here in the form needed, so that nothing rests on a
source we did not read.  What we have not found in the literature is Theorem II.5 (probe strands); see
`../06_reviews/PRIOR_ART_ASSESSMENT.md`.

---

## II.1 Faces

Fix a system `s` with `n` bases and an order `π`.  Identify the bases with their positions, read
cyclically: `ℤ_n = {1, …, n}` with `n + 1 = 1`.  For `p ∈ ℤ_n` the *link* `ℓ_p` joins `p` and `p + 1`; it
is a *nick* if `p` is the last base of its strand (so there are `c` nicks, one after each strand,
including the one joining the last strand to the first) and a *bond* otherwise.  For `a ≠ b` in `ℤ_n`
let `[a, b)` denote the cyclic interval `{a, a+1, …, b−1}`.

Let `S` be `π`-non-crossing.  By Lemma 2.1 of Part I this property, and everything below, is invariant
under rotations of `π`; in cyclic terms, two disjoint pairs `{a, b}`, `{c, d}` do not cross iff `c` and
`d` lie both in `[a, b)` or both in `[b, a)`.  Let `τ(p)` be the partner of `p` if `p` is paired and
`τ(p) = p` otherwise, and let

```
σ : ℤ_n → ℤ_n,    σ(p) := τ(p + 1).
```

`σ` is a bijection (`τ` is an involution).  The cycles of `σ`, regarded as sets of links
`{ℓ_p : p in the cycle}`, are the *faces* of `S` in `π`.  A face is a *nick-face* if it contains a nick.
(`σ` walks along a face: after the link `ℓ_p` it arrives at `p + 1`, crosses the pair of `p + 1` if
there is one, and continues with the next link.)  An unpaired base `q` *lies on* the face of `ℓ_q`
(which also contains `ℓ_{q−1}`, since `σ(q − 1) = q`).

**Lemma II.1 [P].**  Let `S` be `π`-non-crossing and `{a, b} ∈ S`.  Then `σ([a, b)) = [a, b)`.

*Proof.*  Let `p ∈ [a, b)`, `q = p + 1 ∈ [a+1, b]`.  If `q = b` then `σ(p) = a`.  If `q ≠ b` is unpaired,
`σ(p) = q ∈ [a, b)`.  If `q ≠ b` is paired with `q′`, then `q′ ∉ {a, b}` and, the pairs not crossing,
`q′ ∈ [a, b)` like `q`.  So `σ` maps the finite set `[a, b)` into itself, hence onto.  ∎

Say that a pair `{a, b} ∈ S` *separates* two links `ℓ_p`, `ℓ_{p′}` if exactly one of `p`, `p′` is in
`[a, b)`.

**Lemma II.2 (faces = classes of unseparated links) [P].**  Let `S` be `π`-non-crossing.  Two links lie
on the same face iff no pair of `S` separates them.

*Proof.*  "Only if" is Lemma II.1.  "If": induction on `|S|`.  For `S = ∅`, `σ(p) = p + 1` has one
cycle.  Let `{a, b} ∈ S` and let `ℓ_p`, `ℓ_{p′}` be separated by no pair; by symmetry `p, p′ ∈ [a, b)`.
Form the diagram with the `b − a` positions `a+1, …, b−1, ⋆` in this cyclic order and the pairs
`S′ = {pairs of S with both ends in [a+1, b−1]}` (every pair of `S` other than `{a, b}` has both ends
in `[a+1, b−1]` or none, as it does not cross `{a, b}`); `S′` is non-crossing and `|S′| < |S|`.  Its
links are `ℓ′_q` (`q ∈ [a+1, b−1]`, where `ℓ′_{b−1}` joins `b − 1` to `⋆`) and `ℓ′_⋆` (joining `⋆` to
`a + 1`).  Let `ι(a) = ⋆` and `ι(q) = q` for `q ∈ [a+1, b−1]`.  Then `σ′ ∘ ι = ι ∘ σ` on `[a, b)`: for
`p ∈ [a, b−2]`, both sides equal `τ(p + 1)`, the partners inside `[a+1, b−1]` being the same in `S` and
`S′`; for `p = b − 1`, `σ(b−1) = τ(b) = a`, `ι(a) = ⋆`, and `σ′(b − 1) = τ′(⋆) = ⋆`.  So `ι` carries the
faces of `S` inside `[a, b)` to the faces of `S′`.  A pair `{c, d} ∈ S′`, `c < d` in `[a+1, b−1]`,
separates `ι(p)`, `ι(p′)` in the small diagram iff exactly one of them is in `{c, …, d−1}`, iff it
separates `ℓ_p`, `ℓ_{p′}` in the large one.  By induction `ι(p)`, `ι(p′)` lie on one face of `S′`.  ∎

**Lemma II.3 (a face with two nicks disconnects) [P].**  Let `S` be `π`-non-crossing and suppose that
a face contains two different nicks `ℓ_ν`, `ℓ_{ν′}`.  Then no bond and no pair joins a position of
`[ν+1, ν′+1)` to a position of `[ν′+1, ν+1)`.  Consequently, if the graph on the bases whose edges are
the bonds and the pairs of `S` is connected, every face contains at most one nick.

*Proof.*  Both intervals are unions of whole strands, so no bond joins them.  If a pair `{a, b}` had
`a ∈ [ν+1, ν′+1)` and `b ∈ [ν′+1, ν+1)`, then `ν′ ∈ [a, b)` and `ν ∉ [a, b)`: the pair would separate
the two nicks, contradicting Lemma II.2.  ∎

---

## II.2 Complexes and the uniqueness of the strand order

For a structure `S` of `s`, the *complexes* are the connected components of the graph on the bases
with the bonds and the pairs of `S` as edges; each is a union of whole strands.  `S` is unpseudoknotted
iff its restriction to each complex is (restrict an order; conversely concatenate orders of the
complexes — there are no pairs between different complexes).

**Lemma II.4 (successor walk) [P].**  Let `S` be a structure of `s` with a single complex, and
`π`-non-crossing.  For a strand `Y` with last base `ν` define, using `S` only, the sequence
`q_0 := τ(ν)` and, as long as `q_i` is not the first base of its strand,
`q_{i+1} := τ(pred(q_i))`, where `pred(q)` is the base before `q` on its strand.  Then some `q_i`, with
`i < n`, is the first base of a strand `Y′`, and `Y′` is the strand that follows `Y` in `π`
(cyclically).  In particular the cyclic order of the strands is the same in all orders `π` for which
`S` is non-crossing.

*Proof.*  From `σ(p′) = τ(p′ + 1)` we get `σ^{−1}(p) = τ(p) − 1`.  Let `p_0 = ν` and
`p_{i+1} = σ^{−1}(p_i) = τ(p_i) − 1`; this runs through the face of the nick `ℓ_ν` and returns to `ν`
after `T ≤ n` steps: `τ(p_{T−1}) − 1 = ν`, i.e. `τ(p_{T−1})` is the first base of the strand after `Y`.
So there is a least `i ≤ T − 1` such that `τ(p_i)` is the first base of a strand `Y′`.  For `l < i`,
`τ(p_l)` is not a first base, so `τ(p_l) − 1 = pred(τ(p_l))`; by induction `q_l = τ(p_l)` for `l ≤ i`.
Now `ℓ_{p_{i+1}}`, the link before the first base of `Y′`, is a nick on the face of `ℓ_ν`.  By
Lemma II.3 that face has only one nick, so `p_{i+1} = ν`: `Y′` follows `Y`.  ∎

This re-proves, in the form needed, the uniqueness part of the representation theorem of Dirks et al.

---

## II.3 Exposure and probe strands

Let `S ∈ Ω(s)` be `π`-non-crossing.  An unpaired base `q` is *`π`-exposed* if it lies on a nick-face,
and *`π`-hidden* otherwise.

**Lemma II.5a (exposure is intrinsic) [P] [X].**  Whether an unpaired base `q` is `π`-exposed does not
depend on the order `π` for which `S` is non-crossing.  It is exposed iff, in the complex `K` of `q`
taken alone with its (unique) cyclic strand order, `q` lies on a face containing a nick.

*Proof.*  Let `π_K` be the order induced by `π` on the strands of `K`, and `S_K` the pairs inside `K`.
(i) If `q` is hidden in `(K, π_K)`, its face there consists of bonds `ℓ_p`.  Consecutive bases of a
strand are consecutive in every order, so the same `ℓ_p` are links of `π`, and `σ_π(p) = τ(p + 1) =
σ_{π_K}(p)` on them; the same cycle is a face in `π`, without nick: `q` is `π`-hidden.
(ii) If `q` is exposed in `(K, π_K)`, let `ℓ_ν` be a nick on its face there, `ν` the last base of a
strand of `K`.  In `π`, `ℓ_ν` is a nick.  No pair of `S_K` separates `ℓ_q` and `ℓ_ν` in `π`, because
"`q ∈ [a, b)`" depends only on the cyclic order of the three bases `a, q, b` of `K`, which is the same
in `π` and `π_K`, and they are unseparated in `π_K` (Lemma II.1).  No pair `{c, d}` of another complex
separates them either: a strand of `K` is an interval containing neither `c` nor `d`, and the pairs of
`K` do not cross `{c, d}`, so all bases of `K` lie in one of the open arcs of `{c, d}`; then `q` and
`ν` are both in `[c, d)` or both in `[d, c)`.  By Lemma II.2, `ℓ_q` and `ℓ_ν` are on one face of `π`:
`q` is `π`-exposed.
By Lemma II.4 the cyclic order `π_K` does not depend on `π`, and faces are invariant under rotation.  ∎

So we may speak of the *exposed* unpaired bases of `S ∈ Ω(s)`.  For a letter `L` let `e_L(S)` be the
number of exposed unpaired bases of `S` with letter `L`.

**Lemma II.5b (hypothetical probes) [P].**  Let `S ∈ Ω(s)`, let `q_1, …, q_i` be distinct unpaired
bases of `S`, and let `s⁺` be `s` with `i` additional strands `z_1, …, z_i` of length one.  The set of
pairs `S ∪ {{z_l, q_l} : l ≤ i}` is non-crossing for some order of `s⁺` if and only if every `q_l` is
exposed in `S`.  (Complementarity of the letters plays no role in this statement.)

*Proof.*  "Only if."  Let it be non-crossing for `π⁺`; fix `l`, remove all `z_{l′}`, `l′ ≠ l`, and let
`π` be `π⁺` without the new strands.  The strand `z_l` stands between two consecutive strands of `π`,
i.e. just after the last base `ν` of a strand; `ℓ_ν` is a nick of `π`.  Let `{a, b} ∈ S`.  The pair
`{z_l, q_l}` does not cross it, so `z_l` and `q_l` are in the same open arc of `{a, b}`: if
`q_l ∈ [a, b)` then `z_l` stands between `a` and `b`, i.e. `ν ∈ [a, b)`, and likewise for `[b, a)`.  So
no pair of `S` separates `ℓ_{q_l}` and `ℓ_ν`; by Lemma II.2 they are on one face, and `q_l` is
`π`-exposed, hence exposed.

"If."  Let `S` be `π`-non-crossing.  For every nick-face `F` choose one of its nicks, `ℓ_{ν_F}`.  Insert
each `z_l` just after `ν_F`, `F` the face of `q_l`; if several `z_l` are inserted after the same `ν`,
put them in the order of decreasing cyclic distance from `ν` to `q_l` (the `z_l` whose `q_l` is met
last when going forward from `ν` comes first).  We check the pairs:
* `{z_l, q_l}` and `{a, b} ∈ S`: `ℓ_{ν_F}` and `ℓ_{q_l}` are on one face, so unseparated by `{a, b}`;
  hence `z_l` and `q_l` are in the same arc of `{a, b}` — no crossing.
* `{z_l, q_l}` and `{z_{l′}, q_{l′}}` with the same face, `z_l` before `z_{l′}`: going forward from
  `ν` one meets `z_l, z_{l′}, q_{l′}, q_l` in this order (by the choice of the order) — nested.
* `{z_l, q_l}` and `{z_{l′}, q_{l′}}` with different faces `F ≠ F′`: by Lemma II.2 some `{a, b} ∈ S`
  separates the faces; then `z_l`, `q_l` are in one open arc of `{a, b}` and `z_{l′}`, `q_{l′}` in the
  other — no crossing.  ∎

**Theorem II.5 (probe strands) [P] [X].**  Let `s` be a system, `L_1, …, L_h` letters no two of which
are complementary (repetitions excluded), `r_1, …, r_h ≥ 0`, and `s⁺` the system `s` with `r_t`
additional one-letter strands `L_t` for each `t`.  Write `L̄` for the letter complementary to `L`.  Then

```
Z_x(s⁺) = Σ_{S ∈ Ω(s)} x^{|S|} · Π_{t=1}^{h} g_{r_t}( e_{L̄_t}(S) ),        g_r(e) = Σ_{i ≥ 0} C(r, i) [e]_i x^i .
```

*Proof.*  A probe can be paired only with a base of `s` (two probes are never complementary).  For
`S⁺ ∈ Ω(s⁺)` let `S` be its set of pairs inside `s`; `S ∈ Ω(s)` (remove the probes from the order).
By Lemma II.5b, the sets `S⁺` with a given `S` correspond exactly to the injective partial maps from
the probes to the exposed unpaired bases of `S` that send a probe `L_t` to a base with letter `L̄_t`;
the targets of different probe letters are different letters, so the choices for the different `t` are
independent, and for each `t` there are `C(r_t, i)[e_{L̄_t}(S)]_i` partial maps with `i` probes
used.  ∎

(The admissible sets of probe letters are the four singletons and `{A, C}`, `{A, G}`, `{T, C}`,
`{T, G}`; so `h ≤ 2`.  With complementary probe letters the formula is false — `s = (G)` with probes
`A`, `T` has `Z = 1 + x` — and Remark (1) below is the replacement.)

Proposition 3.4 of Part I is the special case of walled packing systems (proved there directly from
Lemma 3.2 without faces).  [X]: `05_computation/check_probes.py`, twelve systems, including systems
with pairs inside strands, hidden bases, and structures that are non-crossing in several orders; the
script also checks Lemma II.5a on every structure.

*Remarks.*  (1) If two probe letters are complementary, probes may also pair with each other; such
pairs form separate complexes, and `Z_x(s + r·L + r′·L̄) = Σ_l C(r, l) C(r′, l) l! x^l ·
Z^∘(r − l, r′ − l)`, where `Z^∘` is given by the formula of the theorem.
(2) In words: at a fixed temperature, the partition functions of a system with `0, 1, …, R` added
single-base strands determine, by inverting the triangular relation above, the partition function
restricted to the structures with exactly `e` exposed unpaired bases of the complementary letter, for
every `e ≤ R`.  This is the restriction used in Part I, where exposure can be read off explicitly.
(3) Hidden bases cannot be probed by any added strand: a hidden base lies on a face without nick, and
a pair from an added strand into that face crosses one of the pairs bounding it.  That is why Part I
needs a construction in which the relevant unpaired bases are exposed.

---

## II.4 Recognition

**Proposition II.6 (unpseudoknottedness is decidable in polynomial time) [P].**  There is a
polynomial-time algorithm that decides, for a system `s` and a structure `S`, whether `S ∈ Ω(s)`.
Consequently, for every `K`, the number of `S ∈ Ω(s)` with `|S| = K` is a function in #P of `(s, K)`,
and "is there `S ∈ Ω(s)` with `|S| ≥ K`" is in NP.

*Proof.*  Compute the complexes.  For each complex `K′` with strands `Y_1, …, Y_t` compute, for every
strand, the walk of Lemma II.4 (it uses `S` only); if a walk makes `n` steps without reaching a first
base, reject.  Otherwise it defines a map `succ` on the strands of `K′`; if `succ` is not a cyclic
permutation of them, reject.  Otherwise test whether the pairs inside `K′` are non-crossing in the
order `Y_1, succ(Y_1), succ²(Y_1), …`; reject if not.  Accept if no complex is rejected.
If the algorithm accepts, each complex is non-crossing in an explicit order, so `S ∈ Ω(s)`.  If
`S ∈ Ω(s)`, each complex is non-crossing in some order; by Lemma II.4 every walk ends within `n` steps
and `succ` is the cyclic successor map of that order, so the tested order is a rotation of it and the
test succeeds (Lemma 2.1 of Part I).  The #P and NP statements follow.  ∎

*Remarks (referee C).*  (1) The branch "a walk makes `n` steps without reaching a first base" never
fires, for any structure: `q ↦ τ(pred(q))` is injective on the bases that are not first bases, and
`q_0 = τ(ν)` is not in its image, so the `q_i` are pairwise distinct.  For the same reason `succ` is
always a permutation of the strands.  The other two tests are needed.  (2) The algorithm, implemented
as written, was compared with the literal definition (all `c!` orders) on 3 686 072 structures of
61 455 systems, without disagreement (`06_reviews/review_C_code/test_II6.py`).

---

## II.5 Deletion (known; recorded for completeness)

In this section pairs inside a strand are allowed between any two complementary positions `i < j`
(the convention of [DSW]).  For a base `c` of `s` let `s ∖ c` be the system with `c` removed from its
strand (the strand is dropped if it had length one).

**Lemma II.7 [P].**  `Z_x(s ∖ c) = Σ_{S ∈ Ω(s), c unpaired} x^{|S|}`.

*Proof.*  Orders of `s ∖ c` and of `s` correspond (if the strand of `c` disappears, insert it
anywhere), and removing or inserting an unpaired position does not change which pairs cross.  ∎

(With the convention that adjacent bases of a strand cannot pair, the lemma fails: deleting `c` can
make two paired bases adjacent.)

**Corollary II.8 [P].**  Let `𝓜` be the set of bases of `s` with letter `A` or `C`; every possible
pair contains exactly one base of `𝓜`.  For every `d ≥ 0`,
`Σ_{D ⊆ 𝓜, |D| = d} Z_x(s ∖ D) = Σ_{S ∈ Ω(s)} x^{|S|} · C(|𝓜| − |S|, d)`.  In particular
`Σ_{c ∈ 𝓜} Z_x(s ∖ c) = |𝓜| · Z_x(s) − x · (d/dx) Z_x(s)`: the mean number of base pairs at a given
temperature is determined by `|𝓜| + 1` partition functions at the same temperature.

*Proof.*  `Z_x(s ∖ D)` sums over the structures in which all of `D` is unpaired; a structure `S` has
`|𝓜| − |S|` unpaired bases in `𝓜`, hence is counted for `C(|𝓜| − |S|, d)` sets `D`.  ∎

The corollary is the familiar fact that the probability of a base being unpaired is a ratio of
constrained partition functions.  It gives the `d`-th factorial moment of the number of pairs with
`O(n^d)` oracle calls at the same temperature — all moments of bounded order, but not the level counts,
which would need `d` up to `n/2`.  If each `D` is chosen at random, including every base of `𝓜`
independently with probability `π_0`, then `E Z_x(s ∖ D) = Z_{x(1−π_0)}(s)`: deleting bases at random
*raises* the temperature on average.  This is the precise sense in which removing magnification is
hard — lowering the temperature needs the signed inverse of this average, with exponentially many
terms — and why Part I needs a different mechanism.
