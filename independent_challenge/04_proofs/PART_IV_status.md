# Part IV — Indistinguishable strands; what is resolved and what is not

Labels: **[P]** proved here, **[K]** quoted, **[X]** also checked by exhaustive computation,
**[L]** the named statement is machine-checked in Lean (`04_proofs/lean`, see `LEAN_REGISTER.md`).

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

**Theorem 1-ind [P].**  Theorems 1 and 1′ and Corollary 1.1 of Part I hold with `Z^ind_x` in place of
`Z_x`.

*Proof.*  Run the algorithm of Part I §8 with the tagged systems, `0 ≤ r ≤ m − 1 + Γ`, `0 ≤ s ≤ W`
(`Γ = 3m(3m+1)/2`), and `Y` computed by Lemma IV.3 instead of Lemma 3.5.  `Y = Q(m − 1, 0)` is the same
number as in Part I, so Proposition 4.2, Lemma 5.5 and Lemma 6.1 apply unchanged (Lemma 6.1 counts
maps from the `3m` items, which are distinct objects, to the bins).  For Theorem 1′ the error analysis
of Part I §9 goes through with `|κ| ≤ 4·X′^{m+Γ+W}` for the coefficients of Lemma IV.3.  ∎

([X]: `05_computation/check_tagged.py` — Lemma IV.1 on four systems, Proposition IV.2 on 47 systems,
Lemma IV.3 on three systems at three values of `x`.)

*Remark.*  The same tagged systems can be used in the distinguishable convention (with `g` in place of
`ĝ`), so one family of instances serves both conventions.

---

## IV.2 Answer to the frozen question

Notation of the frozen statement: (H1) = base-pair matching model, unpseudoknotted structures, unbounded
number of strands; (H2) = base-pair stacking model, one strand, pseudoknots allowed; `x` (or `θ`) the
Boltzmann factor `e^{δ/(k_B T)}`; "grey at `(T, M)`" = polynomial-time Turing reduction all of whose
oracle calls are at the same temperature and for the unmagnified model.

| | (R1) `#SSEL ≤ PF` | (R2) `dMFE ≤ dPF` | (R3) `PF ≤ dPF` |
|---|---|---|---|
| **(H1), every rational `x > 0`** | **grey** — Corollary 10.1 (via Theorem 1: `PF` is #P-hard at fixed `x`) | **grey** — Corollary 10.1 | **grey** — Corollary 10.1 |
| (H1), real `x` with polynomial-time approximations (e.g. `x = e^{1/(k_BT)}`, `1/(k_BT)` algebraic) | **grey**, with approximate oracles — Theorem 1′ | **grey** — Theorem 1′ and binary search | **grey** (PF as the list of level counts) |
| (H2), `θ` satisfying (TM) (e.g. `1/(k_B T)` non-zero algebraic) | **grey and instance-preserving** — Corollary III.3; application of Reinhart–De les Coves' technique, uses [DSW] Thm 32 only for the *hardness* statement | **grey**, instance-preserving | **grey**, instance-preserving |
| (H2), `θ` algebraic (e.g. rational `x`) | **open** | **open** | for rational `x`: grey in the sense "the exact rational value" (binary search, as in Corollary 10.1(a), valid for every integer-level model); open in the sense "all level counts" |
| settings where PF (magnified) is in P | trivial (all five problems are in P) | trivial | trivial |
| *every* integer-level energy model, `θ` satisfying (TM) | grey, instance-preserving (Cor. III.3) | grey | grey |
| *every* integer-level energy model, `θ` algebraic | **impossible** unless #P ⊆ FP (Theorem III.5) | **impossible** unless P = NP | for rational `θ`: grey in the sense "the exact rational value" |

In the terms of §8 of the frozen statement:

* **(P1) is achieved for (H1)**: all of (R1)–(R3), at every fixed temperature — indeed for every
  `x > 0`, including `x = 1` and `x < 1` — in both strand conventions.  The mechanism (probe strands and
  length scaling) does not use magnification, transcendence, or the reduction from 3-dimensional
  matching.
* **(P2) is achieved for (H2)**: at temperatures whose Boltzmann factor has a polynomial transcendence
  measure.  This is an application of a published technique and relies on [DSW] Theorem 32 for the
  hardness of counting.
* **(P4)**: the model-independent form of the question has a complete answer in terms of the arithmetic
  of the Boltzmann factor (Theorems III.2, III.5), up to transcendental numbers without a known measure.
* **Not achieved — the complete resolution.**  (R1)–(R3) in (H2) at algebraic Boltzmann factors are
  open.  We have no magnification-free reduction there and no evidence against one.

**The original question, "Can all red arrows be made grey?", is therefore not fully resolved.**
What is established: yes in the multi-strand setting at every temperature; yes for every model at
temperatures with a transcendental Boltzmann factor of the form `e^{algebraic}`; no for general energy
models at algebraic Boltzmann factors; unknown for the stacking model with pseudoknots at algebraic
Boltzmann factors.

---

## IV.3 Dependencies on results not proved here

| used in | statement | source | how inspected |
|---|---|---|---|
| Theorem 1, 1′, 1-ind | counting perfect matchings of bipartite graphs is #P-complete | Valiant 1979 | from memory; classical |
| Corollary 10.1(c) | — (dMFE ∈ NP follows from Proposition II.6) | — | — |
| Theorem III.2, Cor. III.3, III.4 | transcendence measure of `e^α` | Cijsouw 1974, Theorem 1 | statement read in the original |
| Theorem III.2 | LLL returns a vector within `2^{(M−1)/2}` of the shortest | Lenstra–Lenstra–Lovász 1982 | from memory; classical |
| Corollary III.4 (H2) | `#BPS` is #P-complete | [DSW] Theorem 32 | proof read; relies on [DSW] Lemma 31 and Garey–Johnson's reduction, not re-proved here |
| Theorem III.5 | counting unpseudoknotted structures of one strand is in P; #SAT is #P-complete; SAT is NP-complete | classical | from memory |

Theorem 1 does **not** depend on [DSW] Theorem 37 or on the reduction of Condon–Hajiaghayi–Thachuk.

---

## IV.4 What a specialist should check first

1. Lemma 3.2 (sufficiency) and Proposition 4.2 — the structure theory of walled packing systems; all
   later steps rest on them.  They are checked exhaustively on small systems only.
2. Lemma 5.5 — the only analytic step; its constants are far from optimal and were not optimised.
3. Whether Proposition 7.1 (the direct reduction from exact bin packing to the base-pair model with
   single-base "wall" strands) is already known; we did not find it.
4. Whether Theorem 1 (or the statement for `x = 1`: counting unpseudoknotted multi-strand structures is
   #P-hard) is already known; see `06_reviews/PRIOR_ART_ASSESSMENT.md`.
