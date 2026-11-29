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

**IV.1.1 Tagged systems.**  For `B`, `w`, `r`, `s` as in Part I §3.1 the *tagged walled packing
system* `𝒮^tag(B; w; r, s)` has the template `τ = A^{B_1} G ⋯ G A^{B_m}`, the items
`U_i = T^{w_i} G^{i}` (`i = 1, …, k`), `r` strands `C` and `s` strands `A`.  The items are pairwise
different strands, different from `τ` and from the probes.  Put `Γ := 1 + 2 + ⋯ + k`, the number of tag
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

**Theorem 1-ind [P].**  Theorems 1 and 1′ of Part I, and the hardness statement of Corollary 1.1, hold
with `Z^ind_x` in place of `Z_x`.  (Whether counting the *classes* of unpseudoknotted structures is in
#P is not addressed: it would need a polynomial-time canonical representative of a class.)

*Proof.*  Run the algorithm of Part I §8 with the tagged systems, `0 ≤ r ≤ m − 1 + Γ`, `0 ≤ s ≤ W`
(`Γ = 3m(3m+1)/2`), and `Y` computed by Lemma IV.3 instead of Lemma 3.5.  `Y = Q(m − 1, 0)` is the same
number as in Part I, so Proposition 4.2, Lemma 5.5 and Lemma 6.1 apply unchanged (Lemma 6.1 counts
maps from the `3m` items, which are distinct objects, to the bins).  For Theorem 1′ the error analysis
of Part I §9 goes through with `|κ| ≤ 4·X′^{m+Γ+W}` for the coefficients of Lemma IV.3.  ∎

([X]: `05_computation/check_tagged.py` — Lemma IV.1 on four systems, Proposition IV.2 on 47 systems,
Lemma IV.3 on three systems at three values of `x`.)

*Remark.*  The same tagged systems can be used in the distinguishable convention (with `g` in place of
`ĝ`), so one family of instances serves both conventions.

**Corollary 10.1-ind [P].**  The three reductions of Corollary 10.1 exist in the indistinguishable
convention as well.

*Proof.*  `PF ≤ dPF` by the same binary search.  `dMFE` is the same problem in both conventions.  For
`#SSEL ≤ PF` we need the number of classes with `K` pairs to be computable in polynomial time with a
#P oracle: let `Γ_s` be the group of the permutations of the strands that preserve sequences (a product
of symmetric groups, of known order); by the lemma of Cauchy–Frobenius ("Burnside") the number of
classes is `|Γ_s|^{−1}` times the number of pairs `(γ, S)` with `γ ∈ Γ_s`, `S ∈ Ω(s)`, `|S| = K` and
`γ·S = S`, and that number is a #P function (Proposition II.6).  Then use Theorem 1-ind.  ∎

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
| (H1), `θ` with (TM) | also grey and instance-preserving (up to one call) | Corollary III.3 with [DSW] Theorem 37 | application of a published technique |
| **(H2), `θ` with (TM)**: every `T` with `1/(k_B T)` algebraic; Lebesgue-almost every `T` | **grey**, instance-preserving up to one call on the strand `CCGG` | Corollaries III.3, III.4, III.7 with [DSW] Theorem 32 | application of a published technique (Reinhart–De les Coves, Lemma 42) plus a standard metric lemma |
| **(H2), `θ` without (TM)**: a null set that contains every algebraic `θ > 1` (e.g. `x = 2`) | **open** ((R3) holds in the weak sense "the exact rational value" when `θ` is rational) | — | — |
| (H2), `θ = 1` (infinite temperature; not a temperature of the frozen statement) | (R1) **fails** unless #P ⊆ FP | remark below | elementary |
| every integer-level model with a fixed quantum, `θ` with (TM⁺) | grey, instance-preserving | Corollary III.3 | application of a published technique |
| every integer-level model, `θ` algebraic | (R1) **impossible** for some model unless #P ⊆ FP; (R2) unless P = NP | Theorem III.5 | elementary; the model is contrived |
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
* **(P4)**: the model-independent form of the question has a complete answer in terms of the arithmetic
  of the Boltzmann factor (Corollary III.3, Theorem III.5), up to transcendental numbers without a
  transcendence measure.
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

1. *Temperature given as a rational number* (with `k_B` and the energy unit rational, as in the exact
   SI values — the natural bit-model reading of "Input: … a temperature `T`").  Then every Boltzmann
   factor is `e^{rational}`, (TM⁺) holds, and **all three red arrows can be made grey, even
   instance-preserving, for every integer-level energy model with a fixed quantum** (Corollary III.3) —
   in particular in (H1) and (H2).  But this answer is an application of a recent published technique;
   it rests on the transcendence of `e`, needs partition-function values with `Θ(n³ log n)` correct
   bits, and gives no insight into the combinatorics.  It does not cover models whose energy quantum
   shrinks with the input size (the nearest-neighbour model with logarithmic precision), for which a
   transcendence measure uniform in the denominator would be needed.
2. *Boltzmann factor as an arbitrary real parameter* (the reading of the frozen statement, and the one
   in which a "completely different strategy" is a combinatorial statement).  Then: **yes in (H1) for
   every `x > 0`** (Theorems 1, 1′ — robust, combinatorial, exact for rational `x`); **yes in (H2) for
   almost every `θ`, open for algebraic `θ`**; and **no for general energy models at algebraic `θ`**
   (Theorem III.5), so that no model-independent magnification-free reduction can exist — the answer
   for a given model at an algebraic Boltzmann factor must use the structure of the model, as Part I
   does for the base-pair model.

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

Theorem 1 does **not** depend on [DSW] Theorem 37 or on the reduction of Condon–Hajiaghayi–Thachuk.

---

## IV.4 What a specialist should check first

1. Lemma 3.2 (sufficiency) and Proposition 4.2 — the structure theory of walled packing systems; all
   later steps rest on them.  They are checked exhaustively on small systems only (by the authors and,
   independently, by referee A).
2. Lemma 5.5 — the only analytic step; its constants are far from optimal and were not optimised.  It
   cannot be tested at the scale at which it is used: at computable sizes the non-exact assignments are
   not yet dominated, so the theorem rests on the proof of this lemma (referee B; partly in Lean).
3. Whether Theorem 1 (or the statement for `x = 1`: counting unpseudoknotted multi-strand structures is
   #P-hard) is already known; see `06_reviews/PRIOR_ART_ASSESSMENT.md` — in particular the thesis of
   A. Shalaby (Maynooth, defended November 2026) was not accessible.
4. Part II, Proposition II.6 (unpseudoknottedness is decidable in polynomial time), which is used for
   the membership statements in Corollary 10.1 and Corollary 1.1.
