# Part IV — Indistinguishable strands; what is resolved and what is not

Labels: **[P]** proved here, **[K]** quoted, **[X]** also checked by exhaustive computation,
**[L]** the named statement is machine-checked in Lean (`04_proofs/lean`, see `LEAN_REGISTER.md`).
Written by an AI session; read by no human.  An AI referee report on Parts II–IV is
`06_reviews/REVIEW_C_parts_II_IV.md`.

---

## IV.1 The convention in which strands of equal sequence are indistinguishable

[DSW] define structures on strands with unique identifiers (Part I §1.1) and, in the proof of their
Theorem 37, also discuss the convention in which strands with the same sequence are indistinguishable.
In that convention two structures are identified when one is carried to the other by a permutation of
strands that preserves sequences; write `Ω^ind(s)` for the set of classes and
`Z^ind_x(s) := Σ_{[S] ∈ Ω^ind(s)} x^{|S|}`.

In the walled packing systems of Part I items of equal length are identical strands, and the count of
classes of structures with unattached identical items is not given by Proposition 3.4.  This is
avoided by making all items different.

**IV.1.1 Tagged systems.**  For `B`, `w`, `r`, `s` as in Part I §3.1, **with `|τ| ≥ 2`** (that is,
`m ≥ 2` or `B_1 ≥ 2`), the *tagged walled packing system* `𝒮^tag(B; w; r, s)` has the template
`τ = A^{B_1} G ⋯ G A^{B_m}`, the items `U_i = T^{w_i} G^{i}` (`i = 1, …, k`), `r` strands `C` and `s`
strands `A`.  The items are pairwise different strands, different from `τ` and from the probes, and
`τ` is different from the probes because `|τ| ≥ 2`.  (Without this assumption the template `τ = A` is
the same strand as an A-probe and Proposition IV.2 is false: for `B = (1)`, `w = (1)`, `r = 0`, `s = 1`
there are two labelled structures with one pair, but one class: `Z^ind = 1 + x`, against `1 + 2x` from
the formula; found by referee C.  In Theorem 1-ind, `B = jB_0` is huge.)  Put `Γ := 1 + 2 + ⋯ + k`, the number of tag
`G`'s.  Complementary pairs: (I) template `A` – item `T`; (II) separator – C-probe; (III) A-probe –
item `T`; (IV) C-probe – tag `G`.  `P_U`, `R_U` are defined as before (`R_U ⊆ {1, …, w_U}`).

**Lemma IV.1 [P] [X].**  A structure of `𝒮^tag` is unpseudoknotted iff (C1), (C2), (C3) of Lemma 3.2
hold and

* **(C4′)** no probe (of either kind) is paired with a base `(U, u)` with `min R_U < u < max R_U`.

Since the tag of `U` occupies the positions `u > w_U ≥ max R_U`, (C4′) never forbids a pair of type
(IV).

*Proof.*  As for Lemma 3.2.  Necessity of (C4′) is Lemma 2.2 with `X = U`, `Y = τ`, `Z` the probe; that
lemma does not involve letters.  For sufficiency use the same order, the block of an item `U`
consisting of the probes (of both kinds) paired with bases `(U, u)`, `u < min R_U`, in decreasing order
of `u`, then `U`, then the probes paired with bases `(U, u)`, `u > max R_U`, in decreasing order of `u`
(all probes of `U` after `U` if `R_U = ∅`); cases (a)–(e) of the proof of Lemma 3.2 apply verbatim,
since they use only the positions.  ∎

The core structures (pairs of type (I) satisfying (C1), (C2)) are those of the untagged system, with
the same `b(S_0)`, `a(S_0)`, `Q(b, a)`.  The sites available to C-probes are the free separators and
all `Γ` tag `G`'s; the sites available to A-probes are the free T's.

**Proposition IV.2 [P] [X].**  With `ĝ_r(e) := Σ_{i=0}^{min(r, e)} C(e, i) x^i`,

```
Z^ind_x(𝒮^tag(B; w; r, s)) = Σ_{S_0 ∈ Core} x^{|S_0|} · ĝ_r(b(S_0) + Γ) · ĝ_s(a(S_0)) .
```

*Proof.*  The only strands with equal sequences are the C-probes among themselves and the A-probes
among themselves.  A class of structures is therefore given by a core structure `S_0`, the set of
G-sites (free separators and tag `G`'s) carrying a C-probe, of size at most `r`, and the set of free
T's carrying an A-probe, of size at most `s`; by Lemma IV.1 every such triple occurs.  ∎

**Lemma IV.3 [P] [X].**  Put `Z(r, s) := Z^ind_x(𝒮^tag(B; w; r, s))`, `Z(r, s) := 0` if `r < 0` or
`s < 0`, and `Z^=(i, l) := Z(i, l) − Z(i−1, l) − Z(i, l−1) + Z(i−1, l−1)`.  Then for `m ≥ 1`

```
Q(m − 1, 0) = x^{−(m−1+Γ)} · Σ_{l=0}^{W} (−1)^l x^{−l} · Z^=(m − 1 + Γ, l) .
```

*Proof.*  `ĝ_r(e) − ĝ_{r−1}(e) = C(e, r) x^r` for `r ≥ 0` (with `ĝ_{−1} := 0`), so
`Z^=(i, l) = Σ_{b,a} Q(b, a) C(b + Γ, i) x^i C(a, l) x^l`.  As `b ≤ m − 1`, `C(b + Γ, m − 1 + Γ)` is `1` if
`b = m − 1` and `0` otherwise; and `Σ_{l=0}^{W} (−1)^l C(a, l) = [a = 0]` for `a ≤ W`.  ∎

**Lemma IV.4 (canonical representatives; due to referee C) [P] [X].**  There is a polynomial-time map
`S ↦ S_can(S)` on `Ω(s)` such that `S_can(S)` lies in the class of `S`, and `S_can(S) = S_can(S′)` if
and only if `S` and `S′` are in the same class.  Hence the number of classes with `K` pairs equals
`#{S ∈ Ω(s) : |S| = K, S = S_can(S)}`, a function in #P.

*Proof.*  The map `succ` of Part II, Lemma II.4 is defined from `S` alone, so
`succ_{f(S)} ∘ f = f ∘ succ_S` for every sequence-preserving permutation `f` of the strands; on each
complex of `S ∈ Ω(s)` it is a cyclic permutation of the strands of the complex.  For a complex `K` and
a strand `Y` of `K` let `code_Y(K)` be the list of the words of `Y, succ(Y), succ²(Y), …` together
with the pairs of `K` written as `((slot, position), (slot, position))`, where the slot of a strand
is its index in this list; let `code(K)` be the smallest `code_Y(K)` over the strands `Y` of `K` (in a
fixed total order of codes), and `inv(S)` the sorted list of the codes of the complexes of `S`.  If
`S′ = f(S)`, then `code_Y(K) = code_{f(Y)}(f(K))`, so `inv` is constant on classes.  Conversely, if
`inv(S) = inv(S′)`, pair up the complexes of `S` and `S′` with equal codes and map the strands slot by
slot: this is a sequence-preserving bijection of the strands that carries `S` to `S′`.  Define
`S_can(S)` from `inv(S)` by giving the slots, in order, the smallest unused strand index with the
required word.  All steps are polynomial.  ∎

([X]: `06_reviews/review_C_code/test_ind_membership.py` — 317 systems with repeated strands, 22 860
unpseudoknotted structures, 7 089 classes computed literally: `inv` separates exactly the classes and
exactly one member of each class is its own canonical representative.  We re-read the proof and found
it correct; it is the referee's, and **no independent referee has read it**: a referee cannot referee
his own lemma.  Only the word "complete" in Theorem 1-ind depends on it; the hardness statements and
the reductions of Corollary 10.1-ind do not.)

**Theorem 1-ind [P].**  Theorems 1 and 1′ and Corollary 1.1 of Part I hold with `Z^ind_x` in place of
`Z_x` (membership in #P of the count of classes by Lemma IV.4).

*Proof.*  Run the algorithm of Part I §8 with the tagged systems, `0 ≤ r ≤ m − 1 + Γ`, `0 ≤ s ≤ W`
(`Γ = 3m(3m+1)/2`; only `r ∈ {m − 2 + Γ, m − 1 + Γ}` is needed), and `Y` computed by Lemma IV.3 instead
of Lemma 3.5.  `Y = Q(m − 1, 0)` is the same number as in Part I, so Proposition 4.2, Lemma 5.5 and
Lemma 6.1 apply unchanged (Lemma 6.1 counts maps from the `3m` items, which are distinct objects, to
the bins).  For Theorem 1′ the error analysis of Part I §9 goes through with the following changes:
the coefficient of `Z(i′, s)` in Lemma IV.3 is `±x^{−(m−1+Γ)−s}(1 + x^{−1}[s < W])`, so
`|κ| ≤ 2X′^{m+Γ+W}` and `|κ′| ≤ 2(m + Γ + W)X′^{m+Γ+W+1}`; the systems have at most
`3mB + 2m + 2Γ` bases; `Z^ind ≤ Z` keeps bound (i); the system `(A^{N−1}, T)` has two different
strands, so it is read in the same way.  The queried systems now consist of one strand over `{A, G}`,
strands `T^w G^i` and strands of length one.  ∎

([X]: `06_reviews/review_C_code/test_IV.py` — Lemma IV.1 on 39 396 structures of 58 tagged systems;
Proposition IV.2 on 58 systems with the classes formed literally by all sequence-preserving
permutations of the strands; Lemma IV.3 as an exact identity on brute-force values for 9 systems.  The
authors' `05_computation/check_tagged.py` — Lemma IV.1 on four systems, Proposition IV.2 on 47 systems,
Lemma IV.3 on three systems — forms the classes by the triple of the proof (core, set of C-sites, set
of A-sites) and therefore tests which triples occur, not the identification; it could not have seen
the degenerate case `τ = A`.)

*Remark.*  The same tagged systems can be used in the distinguishable convention (with `g` in place of
`ĝ`), so one family of instances serves both conventions.

**Corollary 10.1-ind [P].**  The three reductions of Corollary 10.1 exist in the indistinguishable
convention as well.

*Proof.*  `PF ≤ dPF` by the same binary search.  `dMFE` is the same problem in both conventions.  For
`#SSEL ≤ PF` we need the number of classes with `K` pairs to be computable in polynomial time with a
#P oracle: let `Γ_s` be the group of the permutations of the strands that preserve sequences (a product
of symmetric groups, of known order); by the lemma of Cauchy–Frobenius ("Burnside") the number of
classes is `|Γ_s|^{−1}` times the number of pairs `(γ, S)` with `γ ∈ Γ_s`, `S ∈ Ω(s)`, `|S| = K` and
`γ·S = S`, and that number is a #P function (Proposition II.6).  (Lemma IV.4 gives the same more
directly.)  Then use Theorem 1-ind.  For real `x` use the paragraph after Corollary 10.1 with
Theorem 1′ in its `Z^ind` form.  ∎

---

## IV.2 Answer to the frozen question

Notation of the frozen statement: (H1) = base-pair matching model, unpseudoknotted structures, unbounded
number of strands; (H2) = base-pair stacking model, one strand, pseudoknots allowed; `x` (or `θ`) the
Boltzmann factor `e^{δ/(k_B T)}`; "grey at `(T, M)`" = polynomial-time Turing reduction all of whose
oracle calls are at the same temperature and for the unmagnified model; (R1) `#SSEL ≤ PF`, (R2)
`dMFE ≤ dPF`, (R3) `PF ≤ dPF`.  (TM), (TM⁺) are the hypotheses of Part III: (TM) holds for `θ = e^α`,
`α ≠ 0` algebraic — in particular whenever `1/(k_B T)` is rational — and for Lebesgue-almost every `θ`;
it fails for every algebraic `θ`.

| setting, temperature | (R1), (R2), (R3) | by | kind of result |
|---|---|---|---|
| **(H1), every `x > 0`** (every `0 < T < ∞`, and also `x ≤ 1`) | **grey** (not instance-preserving) | Theorem 1 (rational `x`, exact oracle), Theorem 1′ (real `x`, approximate oracle), Corollary 10.1; both strand conventions (Theorem 1-ind) | new construction; two AI referee reports, exhaustive checks, partial Lean formalisation |
| (H1), `θ` with (TM) | also grey and instance-preserving (up to one call); for a generic `θ` an existence statement only — the constant `C` cannot be named | Corollary III.3 ([DSW] Theorem 37 is needed only for the hardness of PF) | application of a published technique |
| **(H2), `θ` with (TM)**: every `T` with `1/(k_B T)` algebraic; Lebesgue-almost every `T` | **grey**, instance-preserving up to one call on the strand `CCAGG`; for a generic `θ` an existence statement only | Corollaries III.3, III.4, III.7 ([DSW] Theorem 32 is needed only for the hardness of PF) | application of a published technique (Reinhart–De les Coves, Lemma 42) plus a standard metric lemma |
| **(H2), `θ` without (TM)**: a null set that contains every algebraic `θ > 1` (e.g. `x = 2`) | **open** ((R3) holds in the weak sense "the exact rational value" when `θ` is rational) | — | — |
| (H2), `θ = 1` (infinite temperature; not a temperature of the frozen statement) | (R1) **fails** unless #P ⊆ FP | remark below | elementary |
| every integer-level model with a fixed quantum, `θ` with (TM⁺) | grey, instance-preserving | Corollary III.3 | application of a published technique |
| every integer-level model, `θ` algebraic | (R1) **impossible** for some model unless #P ⊆ FP; (R2) unless P = NP; unconditionally impossible for reductions that use the model only through the oracle | Theorem III.5 and Remark (4) after it | elementary; the model is contrived |
| settings where the magnified PF is in P | trivial (all five problems are in P) | [DSW] Corollary 26 | — |

*Remark (`θ = 1` in (H2)).*  With pseudoknots allowed, every set of disjoint complementary pairs of the
strand is a structure, so the number of structures is
`(Σ_k C(n_A, k) C(n_T, k) k!)·(Σ_k C(n_C, k) C(n_G, k) k!)` (`n_A`, … the numbers of letters), computable in
polynomial time, while counting the structures with a given number of stackings is #P-complete ([DSW]
Theorem 32).  So in (H2), unlike (H1), fixed-`θ` hardness cannot hold for every `θ > 0`; a proof for
algebraic `θ > 1` must use `θ ≠ 1`.  (In (H1) the point `x = 1` is #P-hard, Corollary 1.1.)

In the terms of §8 of the frozen statement:

* **(P1) is achieved for (H1)**: all of (R1)–(R3), at every fixed temperature — indeed for every real
  `x > 0`, including `x = 1` and `x < 1` — in both strand conventions.  The mechanism (probe strands and
  length scaling) does not use magnification, transcendence, or the reduction from 3-dimensional
  matching.  This is the new mathematics of this investigation.
* **(P2) is achieved for (H2)**, in a strong form: at every temperature with `1/(k_B T)` algebraic and at
  Lebesgue-almost every temperature.  This is an application of a published technique and relies on
  [DSW] Theorem 32 for the hardness of counting; we claim no new idea in it.
* **(P4)**: the model-independent form of the question has an answer for *integer-level models with a
  fixed quantum*: yes when the Boltzmann factor satisfies (TM⁺) (Corollary III.3); no, conditionally,
  when it is algebraic (Theorem III.5).  Not covered: models whose levels do not lie in a lattice `δ·ℤ`
  (incommensurable loop energies; the symmetry term of the nearest-neighbour model in general), models
  whose quantum depends on the input size, non-computable `θ` with (TM) for models without a thermometer
  instance, and transcendental `θ` without (TM).  This is a dichotomy for one class of models, not the
  characterisation of all pairs (temperature, class of models) asked for in §7 of the frozen statement.
* **Not achieved — the complete resolution.**  The frozen target is "(R1)–(R3) in (H1) and (H2) for
  every `T > 0`".  In (H2) the temperatures whose Boltzmann factor is algebraic (and the other `θ`
  without (TM)) are not covered.  We have no magnification-free reduction there and no evidence
  against one; `03_research/FAILED_APPROACHES.md`, section D, records what was tried and one structural
  obstacle (F17: for packing instances in (H2) the wanted structures are a super-exponentially small
  fraction of every sum we can access at fixed `θ`, so the domination argument of Part I has no
  analogue).

**Conjecture (not proved here).**  For every real `θ > 0`, `θ ≠ 1`, approximating `PF(·, T, BPS)` for one
strand with pseudoknots to polynomially many bits is #P-hard.  (Reasons: it holds for all `θ` with (TM)
— a set of full measure; a polynomial-time algorithm at an algebraic `θ ≠ 1` would have to exploit the
arithmetic of `θ`, as the contrived model of Theorem III.5 does and as nothing in the stacking model
suggests; `θ = 1` is the only point where the sum collapses to a closed form.  This is an expectation,
not evidence.)

**The original question, "Can all red arrows be made grey?", is therefore not fully resolved.**

How much is resolved depends on how "temperature" is formalised, and we state both readings.

1. *A fixed rational temperature, and an energy quantum `δ` such that `δ/(k_B T)` is rational* (for
   instance `δ` rational in kcal/mol and `T` rational in kelvin, `k_B` being rational with the exact SI
   values).  Then the Boltzmann factor is `e^{rational}`, (TM⁺) holds, and **for each such fixed `T` all
   three red arrows can be made grey, even instance-preserving, for every integer-level energy model
   with that quantum** (Corollary III.3) — in particular in (H1) and (H2).  Four caveats.  (a) This is an
   application of a recent published technique; it rests on the transcendence of `e` and gives no
   insight into the combinatorics.  (b) It is a statement for each fixed `T`: the constant
   `C_4(δ/(k_B T))` of Cijsouw's theorem is built into the reduction, and nothing is claimed about the
   dependence of the running time on the bit length of `T` if `T` is part of the input.  (c) The
   reduction uses partition-function values with `Θ(n³ log n)` correct bits (an upper bound for this
   method, with the unknown `C_4` as a factor).  (d) The hypothesis is on `δ/(k_B T)`, not on `T`: for
   every temperature there are integer-level models, with another quantum, for which the reduction
   fails unless #P ⊆ FP (Remark (5) after Theorem III.5).  It also does not cover models whose energy
   quantum shrinks with the input size (the nearest-neighbour model with logarithmic precision), for
   which a transcendence measure uniform in the denominator would be needed.
2. *Boltzmann factor as an arbitrary real parameter* (the reading of the frozen statement, and the one
   in which a "completely different strategy" is a combinatorial statement).  Then: **yes in (H1) for
   every `x > 0`** (Theorems 1, 1′ — robust, combinatorial, exact for rational `x`); **yes in (H2) for
   almost every `θ`, open for algebraic `θ`**; and **no for general energy models at algebraic `θ`,
   unless #P ⊆ FP** (Theorem III.5) — and unconditionally no for reductions that use the model only
   through the oracle (Remark (4) after Theorem III.5).  So the answer for a given model at an algebraic
   Boltzmann factor must use the structure of the model, as Part I does for the base-pair model.

---

## IV.3 Dependencies on results not proved here

| used in | statement | source | how inspected |
|---|---|---|---|
| Theorem 1, 1′, 1-ind | counting perfect matchings of bipartite graphs is #P-complete | Valiant 1979 | from memory; classical |
| Corollary 10.1(c) | — (dMFE ∈ NP follows from Proposition II.6) | — | — |
| Theorem III.2, Cor. III.3, III.4, III.7 | transcendence measure of `e^α` | Cijsouw 1974, Theorem 1 | statement read in the original |
| Theorem III.2 | LLL returns a vector within `2^{(M−1)/2}` of the shortest | Lenstra–Lenstra–Lovász 1982 | from memory; classical |
| Corollary III.4, III.7 (H2) | `#BPS` is #P-complete | [DSW] Theorem 32 | proof read; relies on [DSW] Lemma 31 and Garey–Johnson's reduction, not re-proved here |
| Theorem III.5 | counting unpseudoknotted structures of one strand is in P; #SAT is #P-complete; SAT is NP-complete | classical | from memory |
| (TM⁺); Theorem III.5(1) and Remark (2) | real algebraic numbers and `e^α` can be approximated in polynomial time; Liouville's inequality | classical | from memory |
| Part III §III.1 | fewer than `n!` structures | [DSW] Lemma 21 | statement read |
| Corollary 10.1-ind | the lemma of Cauchy–Frobenius | classical | from memory |

Theorem 1 does **not** depend on [DSW] Theorem 37 or on the reduction of Condon–Hajiaghayi–Thachuk.

---

## IV.4 What a specialist should check first

1. Lemma 3.2 (sufficiency) and Proposition 4.2 — the structure theory of walled packing systems; all
   later steps rest on them.  They are checked exhaustively on small systems only (by the authors and,
   independently, by referee A).
2. Lemma 5.5 — the only analytic step; its constants are far from optimal and were not optimised.  It
   cannot be tested by enumeration at the scale at which it is used: at enumerable sizes the non-exact
   assignments are not yet dominated.  Its conclusion was evaluated numerically at that scale from the
   formula of Proposition 4.2 (`05_computation/check_domination_at_threshold.py`, and independently
   by referee B), but the theorem rests on the proof of this lemma (referee B; partly in Lean).
3. Whether Theorem 1 (or the statement for `x = 1`: counting unpseudoknotted multi-strand structures is
   #P-hard) is already known; see `06_reviews/PRIOR_ART_ASSESSMENT.md` — in particular the thesis of
   A. Shalaby (Maynooth, defended November 2026) was not accessible.
4. Part II, Proposition II.6 (unpseudoknottedness is decidable in polynomial time), which is used for
   the membership statements in Corollary 10.1 and Corollary 1.1.
