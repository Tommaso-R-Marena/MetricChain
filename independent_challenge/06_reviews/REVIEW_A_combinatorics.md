# Review A — combinatorial part of Part I (§1–§4, §6, §7)

Reviewed file: `04_proofs/PART_I_fixed_temperature_hardness_BPM.md` (the 656-line version on disk on
2026-11-29, about 06:45–07:30 UTC).  Scope: §1 (model), §2 (Lemmas 2.1, 2.2), §3 (Lemma 3.2, §3.3,
Proposition 3.4, Lemma 3.5), §4 (Lemma 4.1, Proposition 4.2), §6 (Lemma 6.1), §7 (Proposition 7.1).
§5 and §8–§10 were read only where they use these statements.  Written by an AI referee session; read
by no human.

**Bottom line.**  I tried to break every statement in scope, by reading each proof line by line and by
brute force written from the definitions.  I found **no error and no gap that affects any statement**:
no FATAL finding, no MAJOR finding.  I found three MINOR points (two wordings of statements, and status
tags `[X]` that name scripts which do not test the statement as written) and some NOTES.  Every
computational test I ran agreed with the statements exactly (integer / rational arithmetic).  What I
could not check is listed in §3.3 below.

All code is in `06_reviews/review_A_code/` (Python standard library only).  I did not read the authors'
scripts in `05_computation/` until my own tests (a)–(f) had passed; the comparison afterwards is in §3.2.

---

## 1. Verdict table

| # | Statement | Verdict | One-line justification |
|---|---|---|---|
| 1 | §1.1 model = [DSW] Defs 4, 5, 8 | **correct** | Checked against the source text (lines 320–353, 389–391, fn. 4 at 453–455): strands carry a unique identifier, structure = set of A–T / C–G pairs with every base in at most one pair, unpseudoknotted = some order of the strands in a row is non-crossing (Def. 2 is exactly "no `i<k<j<l`"); BPM structures need not be connected; `PF = Σ x^{|S|}`. |
| 2 | §1.1 remark on pairs inside a strand | **correct** | No strand of a walled system contains two complementary letters (template over `{A,G}`, items `T^w`, one-letter probes), so intra-strand conventions cannot matter.  (The description of the Condon–Hajiaghayi–Thachuk convention was not checked against their paper; it is not used.) |
| 3 | Lemma 2.1 (rotation) | **correct** | `pos_{π′} = κ∘pos_π` with `κ` a cyclic shift; the four ranks are rotated by `e ∈ {0,…,4}` and `{13,24}` is invariant under rotation of `1234`.  The argument covers pairs with both ends (or all four ends) in the first strand.  Brute force over all `c!` orders: 47 990 structures, no exception. |
| 4 | Lemma 2.2 (walls) | **correct** | Both cases of the proof produce a crossing; "pairwise different" is used exactly twice (positions of `Y`, `Z` are behind `X`; `z` is outside the interval of `Y`) and is necessary (91 counterexamples if `Z = X` is allowed).  Brute force: 4 141 wall patterns in generic systems, all pseudoknotted. |
| 5 | §3.1, list (I)–(III) of complementary pairs | **correct** | Letters: template `A`,`G`; items `T`; probes `C`, `A`. |
| 6 | Lemma 3.2, necessity | **correct** | (C1) direct; (C2) both sub-cases are genuine wall patterns with `τ, U, V` pairwise different and cover all non-separated pairs of sets (also when `|P_U| = 1`); (C3), (C4) are wall patterns with three different strands. |
| 7 | Lemma 3.2, sufficiency | **correct** | The eight kinds of pairs of pairs (I-I same item, I-I different items, I-II, II-II, I-III, II-III, III-III same item, III-III different items) are all covered by (a)–(e) and each is nested or disjoint in the stated order.  The stated order was built and tested on every structure satisfying (C1)–(C4) in 265 systems (≈ 0.3 million structures): never a crossing. |
| 8 | §3.3 (core structures, free separators, free T's, bounds) | **correct** | "Free T" is exactly the set of sites (C4) permits (for `R_U ≠ ∅`: `u ∉ R_U` and not `min R_U < u < max R_U` ⇔ `u < min R_U` or `u > max R_U`; for `R_U = ∅`: all).  `0 ≤ b ≤ m−1`, `0 ≤ a ≤ W` trivially (asserted in the tests). |
| 9 | Proposition 3.4 | **correct** | (C1), (C2) involve only `S_0`; (C3) only `S_0` and type-(II) pairs; (C4) only `S_0` and type-(III) pairs; so `Ω` is in bijection with (core, partial injection C-probes → free separators, partial injection A-probes → free T's).  Verified as an identity of polynomials in `x` for 86 systems `(B, w, r, s)`, including `r > m−1`. |
| 10 | Lemma 3.5 (coefficients `κ_{r,s}`) | **correct** | Re-derived independently (Appendix A.1), same formula, same sign `(−1)^{m−1−r+s}`.  Verified exactly, as an identity of Laurent polynomials in `x`, on brute-force `Z(r,s)` for 8 systems (`m = 1, 2, 3`). |
| 11 | Lemma 4.1 | **correct** | `Σ_{b≥j} C(b,j) z^b = z^j (1−z)^{−j−1}`.  Verified to `z^12`, `a ≤ 7`. |
| 12 | Proposition 4.2 (soft packing) | **correct** | Steps (i)–(iv), the converse, the count of gaps (`r+1` gaps, `r` inner lengths, total `B_b − 2r`), the factor `r_b!`, the case `r_b = 0` and the generating function are right.  Verified as an identity of polynomials in `x` on 19 systems by brute force (up to 17.6 million matchings each; `m = 1,…,4`; bins of different sizes; items longer than a bin; no exact packing) and on 9 larger systems of the shape used in the reduction by a transfer computation. |
| 13 | Lemma 6.1 (a) | **correct** | All arithmetic redone by hand (Appendix A.3) and by machine for 430 graphs. |
| 14 | Lemma 6.1 (b) | **correct** | Residues mod `R`, uniqueness of triples and the count redone by hand; machine check for all 273 graphs with `n ≤ 3` and 157 graphs with `n = 4, 5, 6`, with *all* subsets of total `B_0` enumerated. |
| 15 | Proposition 7.1 | **correct** (read "unpseudoknotted structures") | Proof is complete; the statement omits the word "unpseudoknotted" (Finding 2).  Brute force on 12 systems. |
| 16 | Uses in §5.4 and §8 of the above | **consistent** | Exact `β` ⇒ three items per bin ⇒ weight `(3!·x^6·Ψ_x(B−6,3;B−6))^m`; the expansion of `Ψ` in §8 and the bound `Ψ ≥ C(B,6)` agree with the closed form of Appendix A.2; `w_i = jσ_i ≥ 2` holds. |

---

## 2. Findings

No FATAL finding.  No MAJOR finding.

**Finding 1 — MINOR — empty sets in (C3), (C4) and in "free separator".**
Location: Lemma 3.2, statement of (C3) and (C4) (lines 121–123); §3.3, definition of free separators
(lines 178–179).  `min P_U`, `max P_U`, `min R_U`, `max R_U` are used for "some item `U`" / "every
item `U`" without excluding `P_U = ∅` (resp. `R_U = ∅`).  The intended reading (the condition is void
for such `U`) is the one the proofs use — the sufficiency proof treats `R_U = ∅` separately, and §3.3
lists "all bases of the items `U` with `R_U = ∅`" as free T's — and with that reading everything is
correct.  With another convention (e.g. `min ∅ = +∞`, `max ∅ = −∞`) the statement would also be
correct, but with `min ∅ = −∞`, `max ∅ = +∞` it would be false, so the convention should be stated.
*Repair:* write "for some item `U` with `P_U ≠ ∅`" in (C3), "with `R_U ≠ ∅`" in (C4), and "for every
item `U` with `P_U ≠ ∅`" in §3.3.

**Finding 2 — MINOR — Proposition 7.1 is stated for "structures", proved for unpseudoknotted ones.**
Location: lines 514–520.  The statement counts "the number of structures in which every base is
paired"; the proof begins "Let `S ∈ Ω`".  As written (all structures) the statement is false: for
`B = (2, 3)`, `σ = (2, 3)` there are `5!·1 = 120` structures with every base paired, one of which is
unpseudoknotted; the formula gives 1.  *Repair:* "the number of **unpseudoknotted** structures in which
every base is paired".  (The intended meaning is clear from the section title and from the use made
of the proposition.)

**Finding 3 — MINOR — some `[X]` tags name scripts that do not test the statement as written.**
The header of Part I defines `[X]` as "additionally checked by exhaustive computation (script named)".
After finishing my own tests I read the scripts:

* *Lemma 2.2* (line 94) names `check_soft_packing.py` (W) and `check_lemma_C.py`.  Neither tests
  Lemma 2.2 (a statement about three arbitrary strands); they test Proposition 7.1 and Lemma 3.2 on
  walled systems, which only exercises the instances `X = τ` or `X` = an item.
* *Lemma 2.1* has no `[X]` tag, correctly — but note that the authors' library
  `bpm_enum.enumerate_structures` only tries orders that begin with strand 0, i.e. **all** the authors'
  enumerations presuppose Lemma 2.1.
* *Proposition 4.2* (lines 294–295): check (S) compares (LHS) the structures with all separators and no
  `T` "exposed" in the sense of Part II (faces of the polymer graph containing a nick), not the
  quantities `b(S_0)`, `a(S_0)` of §3.3, with (RHS) an explicit sum over span lengths and gaps
  (`bin_weight`), not the expression with `Ψ_x`.  So neither the definitions of §3.3 nor the
  generating-function step of the proof is exercised by it.
* *Proposition 3.4* (line 198): `check_probes.py` tests the Part II statement with "exposure"; four of
  its twelve systems are walled systems.
* *Lemma 6.1* (lines 507–508): the script enumerates the subsets of at most 5 items, not "all subsets"
  (harmless: six items exceed `B_0`), and counts the exact maps by an exact-cover count times `m!`.
* *Lemma 3.5* is tagged `[P]` only although `check_end_to_end.py` tests it (3 systems, 4 values of `x`).

None of this hides an error: my tests check Lemma 2.1 and Lemma 2.2 directly on generic systems
(all `c!` orders), Proposition 3.4 and Proposition 4.2 literally as stated (definitions of §3.3; `Ψ_x`
from its power-series definition), and on the 18 numbers where the authors' printed outputs and my
brute force overlap they are identical (§3.2).  *Repair:* either correct the tags or cite direct tests
(`review_A_code/test_a_rotation_walls.py`, `test_c_prop34_lemma35.py`, `test_d_prop42.py` can serve).

**Finding 4 — NOTE — necessity of (C2), order of two sentences.**  Lines 128–129: "so `min P_V < max
P_U` and `min P_U < max P_V`.  The sets `P_U`, `P_V` are disjoint."  The negation of (C2) gives only
`≤`; strictness is the disjointness stated in the next sentence.  Swap the sentences.

**Finding 5 — NOTE — Proposition 3.4, proof.**  "its pairs of type (II) join C-probes to free separators
of `S_0` (this is (C3))": that the map probes → separators is *injective* also uses "a base lies in at
most one pair", which the proof mentions only for type (III).  Trivial.

**Finding 6 — NOTE — distinguishable strands are essential, and the instances are full of identical
strands.**  Every count in scope uses distinguishability: `C(r,i)[b]_i` in Proposition 3.4, `r_b!` in
Proposition 4.2, `m!·Π(deg v − 1)!` in Lemma 6.1 (all dummy items of one vertex have the same size,
hence are identical strands `T^w`), `(m−1)!·Π r_b!` in Proposition 7.1.  This is the convention §1.1
declares and the primary convention of [DSW] ("unique identifier"), so nothing is wrong; but none of
Proposition 3.4, 4.2, 6.1(b), 7.1 is true as written under the other convention that [DSW] also
mention in the proof of their Theorem 37 (identical strands indistinguishable).  Part I says Part IV
treats that convention; I did not read Part IV.

**Finding 7 — NOTE — which hypotheses are really needed (answers to the "hidden assumptions" question).**
* *all bins equal:* not used anywhere in §2–§4, §7 (all tests include unequal bins); used, as declared,
  from 5.4 on and in Lemma 6.1.
* *items of length ≥ 2:* needed for Proposition 4.2 and declared there; for an item of length one the
  expression is undefined (`Ψ_x` with `a = −1`) and setting it to 0 gives a wrong value (negative
  controls in test (d): e.g. `B = (2,2)`, `w = (1,2)`: `Q(1,0) = 4x³`, formula `0`).  Lemma 3.2,
  Proposition 3.4, Lemma 3.5, Proposition 7.1 hold with items of length one (tested).  In §8,
  `w_i = jσ_i ≥ 9D ≥ 2`.
* *`k ≥ 1`:* not needed (`k = 0` tested: `Q(m−1,0) = 1`).
* *`x ≠ 1`:* not needed; only `x ≠ 0` (division by `x^{m−1+l}` in `κ`).
* *`B_b ≥ 1`:* not used by Lemma 3.2 or Proposition 4.2 (a bin of size 1 simply takes no item of length
  ≥ 2; tested).
* *intra-strand convention:* irrelevant (row 2 of the table).
* *simple graph in Lemma 6.1:* implicit in "bipartite graph … edge set `E`".
* *"pairwise different" in Lemma 2.2:* necessary.

**Finding 8 — NOTE — closed form of `Ψ_x`.**  `ρ(z)^a = Σ_i C(a,i) x^i z^i (1−z)^{−i}` gives
`Ψ_x(a, r; N) = Σ_{i=0}^{a} C(a, i)·C(N + 2r, 2r + i)·x^i` (zero for `N < 0`).  This is simpler than the
double sum in the running-time paragraph of §8, makes `Ψ_x(B−6,3;B−6) ≥ C(B,6)` and the polynomial
degree `≤ a` in `x` evident, and was checked against the power-series definition in every evaluation
of test (d).

**Finding 9 — NOTE — heavy cancellation in Lemma 3.5.**  The identity is exact, but the terms
`κ_{r,s} Z(r,s)` exceed the result by large factors already for tiny systems: for `B = (6,6,6)`,
`w = (2,…,2)` (`W = 18`), `Σ|κ_{r,s} Z(r,s)| / Q(m−1,0)` is `7·10^12` at `x = 1`, `5·10^9` at `x = 2`
and `6·10^19` at `x = 1/3` (test (g)).  Irrelevant for §8 (exact rational arithmetic); it is the reason
why §9 needs relative accuracy `2^{−poly}` — for the referee of §9.

**Finding 10 — NOTE — notation.**  Several letters are used twice inside the scope: `s` (the system in
§1; the number of A-probes from §3 on), `r` (number of C-probes; `r = r_b` inside the proof of
Proposition 4.2 and in `Ψ_x(a, r; N)`), `b` (bin index; `b(S_0)`; second argument of `Ω_x(a, b)`), `a`
(`a(S_0)`; first argument of `Ω_x`, `Ψ_x`), `Ω` (`Ω(s)` and `Ω_x(a,b)`), `n` (number of bases in Lemma
2.1; `n_i` in Proposition 4.2; number of vertices in §6), `x` (Boltzmann factor; vertices `x_i`), `R`
(`R_U`; the modulus in §6).  No statement is ambiguous once read in context, but the proof of
Proposition 4.2 changes the meaning of `r` in mid-proof.

---

## 3. Computation

### 3.1 What was verified (all outcomes: exact agreement)

Brute force, from the definitions of §1.1 only (`review_A_code/bf.py`): every structure (every matching
of the complementarity graph) of a system is generated; it is declared unpseudoknotted iff some order
of the strands is non-crossing.  Two deciders: `unpk_naive` (all `c!` orders, all pairs of pairs — the
literal definition) and `unpk_search` (exhaustive insertion search over all linear orders of the
strands that carry a pair, pruned when two pairs with all four ends placed cross).  They were compared
on every structure of test (a) and on 17 000 structures of test (b): no disagreement.

| test | file | what | size | result |
|---|---|---|---|---|
| (a) | `test_a_rotation_walls.py` | Lemma 2.1: for every structure and **every** order `π`, non-crossing in `π` ⇔ in the rotated order; unpseudoknotted ⇔ non-crossing for some order beginning with `t`, for each `t`.  Lemma 2.2 on generic systems.  Deciders against each other. | 326 systems (random words over `ACGT` or `AT`, 3–6 strands, ≤ 11 bases, with pairs inside strands; 7 hand-made; 5 walled), 47 990 structures, all `c!` orders each | pass; 4 141 structures with a wall pattern, all pseudoknotted; 91 unpseudoknotted structures with a degenerate pattern (`Z = X`), so "pairwise different" is needed |
| (b) | `test_b_lemma32.py` | Lemma 3.2: predicate (C1)–(C4) vs exhaustive search, every structure; the order `π` of the sufficiency proof is constructed and tested on every structure satisfying the predicate | 15 walled systems with probes, 541 367 structures, 85 672 unpseudoknotted; includes `m = 1`; `k = 0`; `m = 4`; bins of size 1; items of length 1; an item longer than every bin (`B=(1,1,1)`, `w=(3)`; `B=(2,2)`, `w=(5)`); more C-probes than separators; A-probes on items with `R_U = ∅`, with a single template pair, on both sides | pass; structures violating exactly one of (C1)…(C4): 61 457 / 14 171 / 35 392 / 4 627 (each condition is exercised alone) |
| (b2) | `test_b2_random.py` | same on random walled systems | 250 systems (`m ≤ 4`, `k ≤ 3`, `r, s ≤ 3`, up to 9 strands), 809 152 structures | pass |
| (c) | `test_c_prop34_lemma35.py` | Proposition 3.4 as a polynomial identity: brute-force `Z(r,s)` of the system *with* probes vs `Σ Q(b,a) g_r(b) g_s(a)`, `Q` from the brute-force core structures with `b`, `a` literally from §3.3.  Lemma 3.5: `Σ κ_{r,s} Z(r,s) = Q(m−1,0)` exactly as Laurent polynomials, and at `x = 3/2, 2/7, 1`; two wrong-sign variants of `κ` are rejected | `(B; w)` = `(2,3;2,2)`, `(2,2,2;2,2)`, `(4;2,3)`, `(1,2;1,2,1)`, `(1,2,1;3,2)`, `(3,2;2,3)`, `(2,1;∅)`; all `0 ≤ r ≤ m−1` (+ some `r = m`), `0 ≤ s ≤ W`; 86 systems with probes, up to 9 strands | pass |
| (c2) | `test_c2_triple_pipeline.py` | brute-force `Z(r,s)` → Lemma 3.5 → Proposition 4.2 with **three items in one bin**, using only the systems with probes (no use of §3.3) | `B=(6)`, `w=(2,2,2)`: `s = 0..6`, up to 10 strands, 3.0 million structures → `6x^6`; `B=(3,4)`, `w=(2,2,2)`: `r ≤ 1`, `s ≤ 6`, up to 11 strands, 16.4 million structures → `18x^6` | pass (first system); second: see the note at the end of §3.1 |
| (d) | `test_d_prop42.py`, `test_d_big.py` | Lemma 4.1 (to `z^12`, `a ≤ 7`).  Proposition 4.2 as a polynomial identity: `Q(m−1,0)` from brute force (definitions of §3.3) vs the formula with `Ψ_x` computed from its power-series definition and cross-checked with the closed form | 19 systems: `m = 1` (`(4;2,3)`, `(5;2,3)`, `(7;2,2,2)`), `m = 2` (`(2,3;2,2)`, `(3,2;2,3)`, `(2,5;4,3)` no exact packing, `(1,3;2,2)`, `(4,4;2,2,2,2)`, `(6,2;2,2,4)`, `(3,5;6,2)` item longer than every bin, `(6,3;2,2,2,3)`), `m = 3` (`(2,2,2;2,2)`, `(1,2,1;3,2)`, `(2,2,3;4,2)`, `(3,2,4;2,3,2)`, `(4,3,2;3,2,2)`, `(3,3,3;3,3,3)`), `m = 4` (`(2,2,2,2;2,2,2)`), `k = 0`; up to 17 572 114 structures per system | pass.  Negative controls with an item of length one fail, as they should |
| (d2) | `test_d2_transfer.py` | Proposition 4.2 at the shape of the reduction.  LHS by a left-to-right transfer computation that generates all sets of pairs satisfying (C1), (C2) with the statistics `(|S_0|, b, a)` of §3.3; first validated against brute force (all `(b,a)` classes) on the 27 systems of the cache | `(7,7; 2,2,3,2,2,3)` (setting 5.4, `B_0 = 7`), `(14,14; 4,4,6,4,4,6)` (the same scaled by `j = 2`), `(13,13; 5,4,4,5,4,4)`, `(6,6,6; 2^9)`, `(11,11,11; 3,4,4,3,4,4,3,4,4)` (setting 5.4, `m = 3`), `(10,7,12; …9 items)`, `(5,9,4,6; …7 items)`, `(21; 7,6,8)`, `(7,7; 4,4,6,4,4,6)` | pass (polynomials of degree up to 33, up to `6·10^16` structures) |
| (e) | `test_e_lemma61.py` | Lemma 6.1 (a) and (b): all subsets of total `B_0` (search pruned only by the partial sum) vs the predicted triples; number of exact maps vs `pm(G)·m!·Π(deg v−1)!`, by exact cover × `m!`, and by literal assignment of items to labelled bins for `m ≤ 4` | all 1 + 7 + 265 bipartite graphs with `n ≤ 3` and minimum degree ≥ 1; 7 chosen graphs with `n = 4, 5, 6` (cycles, `K_{4,4}` minus a matching, a double star with `pm = 0`); 150 random graphs with `n = 4, 5`, `m ≤ 11`; 41 graphs with `pm = 0` | pass |
| (f) | `test_f_prop71.py` | Proposition 7.1: number of fully paired unpseudoknotted structures (brute force) vs the formula | 12 systems, `m ≤ 4`, including items of length one, no exact packing, one item as long as the whole template | pass |
| (g) | `test_g_chain_algebra.py` | (not brute force) exact arithmetic of the chain Prop. 3.4 → Lemma 3.5 → Prop. 4.2 for `W` up to 18 at `x = 1, 2, 1/3, 27/10`; size of the cancellation | `(7,7; 2,2,3,2,2,3)`, `(6,6,6; 2^9)`, `(5,4; 2,3,4)`, `(9; 3,3,3)` | pass |

Worked by hand as a sanity check of the tests: `B = (2,3)`, `w = (2,2)`: only the two maps with one item
per bin contribute, `x²Ψ(0,1;0)·x²Ψ(0,1;1) = x²·3x²`, total `6x⁴` (brute force: `6x⁴`).  `B = (3,2)`,
`w = (2,3)`: `3x⁴ + x⁴(3 + x) = 6x⁴ + x⁵` (brute force: the same).  `B = (6,3)`, `w = (2,2,2,3)`:
`6x⁶·x²(3+x) + 3·6x⁶·3x² = 72x⁸ + 6x⁹` (brute force over 17.6 million matchings: the same).

Note on (c2), second system: see the last line of this report section 3.4 for its status at the time of
writing.

### 3.2 Comparison with the authors' scripts (done after my tests)

* Run with `python3 -B` (no file of `05_computation/` written), `check_lemma_C.py`, `check_lemma_M.py`,
  `check_probes.py`, `check_soft_packing.py`, `check_end_to_end.py` reproduce their stored `.out` files
  byte for byte.
* 18 numbers printed in those outputs were recomputed with my brute force (different algorithm: they
  enumerate non-crossing matchings for each circular order; I enumerate all matchings and search for an
  order): the four partition polynomials of walled systems in `check_probes.out`, the eight counts of
  unpseudoknotted structures in `check_lemma_C.out`, and six pairs (number of core structures,
  saturated polynomial) of `check_soft_packing.out`, plus `(3,3,3; 3,3,3)` with 233 638 core structures
  and `162x⁶ + 162x⁷ + 54x⁸ + 6x⁹`.  All identical.  In particular the saturated polynomial defined
  through "exposure" (authors) and the one defined through §3.3 (mine) coincide on these systems.
* Differences in coverage are described in Finding 3.

### 3.3 What was NOT verified

* Nothing was verified beyond the sizes listed: Lemmas 2.1, 2.2, 3.2 by machine only up to 9 strands
  and about 21 bases; Proposition 4.2 by brute force up to 9 `A`'s and 9 `T`'s, by the transfer
  computation up to 33 + 33 bases; Lemma 6.1 by machine up to `n = 6`, `m = 12`.  For general
  parameters I rely on my reading of the proofs, which I found complete.  In particular nothing was
  (or could be) computed at the size at which §8 uses the statements (`j` of the order of
  `m²B_0³·V̂²…`).
* §5 (Lemma 5.2, 5.3, 5.5), §8, §9, §10: not reviewed, except the uses listed in row 16.
* Valiant's theorem and the description of the Condon–Hajiaghayi–Thachuk convention: not checked.
* Part II ("exposure"), Part III, Part IV (indistinguishable strands), the Lean files: not read.
* The source paper was consulted through the text conversion only (not the PDF).
* The transfer computation of (d2) and the algebra of (g) are not brute force: (d2) trusts Lemma 3.2
  for the description of core structures (tested separately in (b), (b2)) and was validated against
  brute force on 27 small systems.

### 3.4 How to re-run

```
cd independent_challenge/06_reviews/review_A_code
rm -f zcache.json                      # cache of brute-force results; delete to recompute everything
for t in test_a_rotation_walls test_b_lemma32 test_b2_random test_c_prop34_lemma35 test_d_prop42 \
         test_d2_transfer test_e_lemma61 test_f_prop71 test_g_chain_algebra test_c2_triple_pipeline; do
    python3 $t.py; done                # each < 2 min of CPU; test_d2 must come after test_c/test_d (it validates against the cache)
python3 test_d_big.py 0; python3 test_d_big.py 1     # about 5 min of CPU each (11 min wall on the shared machine)
python3 test_c2_triple_pipeline.py all               # about 10 min of CPU
```

Stored outputs: `out_*.txt` in the same directory.

---

## 4. Things that surprised me

1. I expected at least one off-by-one in Proposition 4.2 (gaps, the `2r` positions taken by the two
   forced end pairs, `r_b!`) or a sign slip in `κ_{r,s}`; there is none.  The formula survived 19
   brute-force systems, three of them with 17.6 million matchings, including the uncomfortable cases
   (bin of size one, item longer than every bin, three and four items in a bin, no exact packing — where
   `Q(m−1,0)` is *not* zero, e.g. `30x⁴ + 36x⁵ + 5x⁶` for `B = (2,5)`, `w = (4,3)`: the saturated part
   really is "soft").
2. The authors' own enumerations all fix strand 0 in front, i.e. assume Lemma 2.1, and their test of
   Proposition 4.2 uses neither the definitions of §3.3 nor `Ψ_x` (Finding 3).  The statements as
   written turned out to be right anyway.
3. The number of core structures does not depend on where the separators are ((C1), (C2) do not mention
   them): `(3,2,4; 2,3,2)` and `(4,3,2; 3,2,2)` both have 50 752.  Only the statistic `b` sees the
   separators.
4. `Ψ_x` has a one-line closed form (Finding 8).
5. The size of the cancellation in Lemma 3.5 (Finding 9): thirteen to twenty digits are lost at
   `W = 18`.

---

## Appendix A.  Hand re-derivations

**A.1  The coefficients of Lemma 3.5.**  `Z(r,s) = Σ_{b,a} Q(b,a) g_r(b) g_s(a)` with
`g_r(b) = Σ_i C(r,i) f_i(b)`, `f_i(b) = [b]_i x^i`.  Binomial inversion: `f_i(b) = Σ_{r≤i} (−1)^{i−r}
C(i,r) g_r(b)`.  Hence `D(i,l) := Σ_{r≤i} Σ_{s≤l} (−1)^{i−r+l−s} C(i,r) C(l,s) Z(r,s) = Σ_{b,a} Q(b,a)
[b]_i x^i [a]_l x^l`.  With `i = m−1`: `[b]_{m−1} = (m−1)!·[b = m−1]` because `0 ≤ b ≤ m−1`.  Then
`Σ_{l=0}^{W} (−1)^l D(m−1,l)/(l! x^l) = (m−1)! x^{m−1} Σ_a Q(m−1,a) Σ_{l=0}^{W} (−1)^l C(a,l)
= (m−1)! x^{m−1} Q(m−1,0)` because `0 ≤ a ≤ W`.  The coefficient of `Z(r,s)` on the left is
`(−1)^{m−1−r} C(m−1,r) Σ_{l=s}^{W} (−1)^l (−1)^{l−s} C(l,s)/(l! x^l)
= (−1)^{m−1−r+s} C(m−1,r) Σ_{l=s}^{W} C(l,s)/(l! x^l)`; dividing by `(m−1)! x^{m−1}` gives exactly the
`κ_{r,s}` of the text.

**A.2  `Ψ_x`.**  `ρ^a (1−z)^{−(2r+1)} = Σ_i C(a,i) x^i z^i (1−z)^{−(i+2r+1)}` and
`[z^{N−i}](1−z)^{−(i+2r+1)} = C(N+2r, i+2r)`; so `Ψ_x(a,r;N) = Σ_i C(a,i) C(N+2r, 2r+i) x^i`.  For a bin
with `r` items: `(Σ_g z^g)^{r+1} Π_i (Σ_n Ω_x(w_i−2, n) z^n) = (1−z)^{−(r+1)} Π_i ρ^{w_i−2}(1−z)^{−1}
= ρ^{W_b−2r}(1−z)^{−(2r+1)}`, coefficient of `z^{B_b−2r}`: as in the text.

**A.3  Lemma 6.1.**  `iR + jR² ≤ nR(R+1) = D/2`.  Edge items in `[9.5D + 4, 10D + 4 − R − R²]`;
`x`-items in `[10D + R + 1, 11D + nR + 1] ⊂ [10D, 11.5D + 1]`; `y`-items in
`[9D + R² + 2, 10D + nR² + 2] ⊂ [9D, 10.5D + 2]`.  `B_0/4 = 7.5D + 1.75 < 9D` and
`B_0/2 = 15D + 3.5 > 11.5D + 1`; `11.5D + 1 ≤ 12D` as `D ≥ 420`.  Number of items `m + Σdeg(x_i) +
Σdeg(y_j) = 3m`.  Sum: `(10D+4)m − Σ_e(iR+jR²) + [Σ_e iR + m + 10Dn + 11D(m−n)] + [Σ_e jR² + 2m + 10Dn +
9D(m−n)] = m(30D + 7)`.  A set of total `B_0` has three elements (`2·B_0/2`, `4·B_0/4`).  `R | D`;
residues mod `R`: 4, 1, 2, and `B_0 ≡ 7`; three residues sum to a number in `[3, 12]`, `R ≥ 14`, so the
sum is 7, and `{1,2,4}` is the only multiset of three elements of `{1,2,4}` with sum 7 (the others give
3, 4, 5, 6, 6, 8, 9, 10, 12).  Then `(c + c′ − 20)D + (i′−i)R + (j′−j)R² = 0` with
`|(i′−i)R + (j′−j)R²| ≤ (n−1)R(R+1) < D` forces `c + c′ = 20`, i.e. `(c,c′) ∈ {(10,10), (11,9)}`, and
`(i′−i) = −(j′−j)R` with `|i′−i| < R` forces `i′ = i`, `j′ = j`.  Count: the edges whose triple is
"actual" form a perfect matching (each vertex has exactly one actual item); given the matching, a
bijection dummies ↔ non-matching edges at every vertex (`(deg v − 1)!`), then `m!` for the labelled
bins; distinct data give distinct maps.
