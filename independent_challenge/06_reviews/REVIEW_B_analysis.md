# Review B — the analytic lemma, the reduction and its consequences (Part I §5, §8, §9, §10)

Referee: an AI session with an adversarial brief (find errors, gaps, hidden assumptions; assume the
proof is wrong until every step has been checked).  Not a human expert; agreement between AI referees
is not peer review.

**Object.**  `04_proofs/PART_I_fixed_temperature_hardness_BPM.md`, §5 (5.1, Lemmas 5.2, 5.3, setting
5.4, Lemma 5.5), §8 (Theorem 1), §9 (Theorem 1′), §10 (Corollary 10.1), and Corollary 1.1.  The
statements of §2–§4 and §6 (Lemma 3.5, Lemma 4.1′, Proposition 4.2, Lemma 6.1) were taken as given
(referee A checks their proofs); I checked that they are used with their hypotheses satisfied.

**Version.**  The review was started on commit `255ac96` (655 lines).  While my tests were running the
file was replaced by commit `b46a308` (842 lines, sha256 `00e83775810f…09d95c2e`).  I diffed the two
versions and re-checked every changed passage in my scope: Lemma 5.3 (`a ≥ 1` added), §8 (positivity
of `Φ` and the running time now through Lemma 4.1′), §9 (rewritten: `x` no longer assumed computable,
an approximation of `x` is read from the oracle), the statements of Theorem 1′ and Corollary 1.1, and
the last paragraph of §10.  **All verdicts and line numbers in §0–§4 refer to `b46a308`.**

A first draft of this report (without §3.4 and §5) was on disk when the authors committed `ae69dcb`
("Referee B received and addressed") and `79f6390`; those commits change Part I in response to that
draft and cite it.  **§5 (Addendum)** records what I checked in the current version `79f6390`
(890 lines, sha256 `09fe96c6a918…c3e9bddf`): the repairs, the two new remarks after Lemma 5.5, and two
sentences that quote the draft and are superseded by this final report.

**Method.**  Every step was re-derived by hand.  Independently I wrote my own code
(`06_reviews/review_B_code/`, Python standard library, from the formulas in the text;
`05_computation/` was opened only after my first round of tests was complete; ten test scripts,
0 failures) and re-ran Lean on the three Lean files in my scope.

## 0. Summary

**No FATAL finding.  No MAJOR finding.**  I found no mathematical error in §5, §8, §9, §10.

* §5 is correct line by line, for every `x > 0` (no step needs `x > 1`, `x ≥ 1` or rational `x`), every
  `m ≥ 1` and every admissible `B_0`.  Every inequality and every constant of Lemma 5.5 checks.
* The algorithm of §8 is a legitimate polynomial-time Turing reduction for a fixed rational `x`; the
  output formula is right; `Φ > 0` is justified; #P-hardness follows from Valiant's theorem.
* The error analysis of §9 is correct, has no circularity, and the new device (reading `x̃` from the
  oracle's answer on `(A^{mB−1}, T)`) is correct, so Theorem 1′ holds for every real `x > 0`.
* Corollary 10.1 (a), (b), (c) are correct; (b) and Corollary 1.1 (membership in #P) are complete once
  Part II, Proposition II.6 is granted.
* Two MINOR points: (1) in Theorem 1′/§9 the length of the oracle's answers is not controlled, so the
  sentence "all numbers handled have bit length polynomial in `n`" and the parenthesis "with any oracle
  that solves this task" need a one-line convention; (2) the only `[X]` evidence cited for Lemma 5.5
  (`dominance_numerics.py`) is not an instance of setting 5.4 and uses a different normalisation.
* Seven NOTES (constants extremely conservative; `q(N) = O(N log N)` suffices; degenerate input `n = 0`;
  notation; scope remarks).
* In the current version `79f6390` both MINOR points and the notes are repaired, correctly (§5).  What
  remains to fix there is small: two sentences that quote a draft of this report and are superseded
  by §3.4, one overstatement in the new Remark (5) of §5, and one false accuracy claim in the
  docstring of the authors' new script (§5.2).

How far the numerical evidence goes.  Every *step* of the proof of Lemma 5.5 was checked on exact
numbers at `j ≈ 10^3`–`10^4`.  Its *conclusion* was checked (a) from the empirical threshold up to
`j = 6 000` on nine small instances of setting 5.4 for `x ∈ [10^{−4}, 10^4]`, and (b) **in its stated
range `j ≥ J`** on three instances of Lemma 6.1 with two vertices on each side (`B_0 = 28 807`:
two disjoint edges, a path, `K_{2,2}`; `J ≈ 10^{21}`–`10^{50}`): exactly at `x = 1`, where `Ψ` is a
single binomial coefficient, and by rigorous two-sided bounds at `x ∈ {1/100, 1/2, 2, 2.71828, 5, 100}`.
There `ln(Σ_{β not exact} ω(β)/ω*)` is between `−2.6·10^{18}` and `−7·10^{48}` at `j = J`.  For larger
graphs the lemma rests on the paper proof (plus Lean for Lemma 5.3 and for the last inequality).

---

## 1. Verdict table

"correct" = I re-derived it and found nothing wrong; numerical support is named in brackets
(`t1`…`t9` are the scripts of `review_B_code/`).

| # | statement / step (lines of `b46a308`) | verdict | justification |
|---|---|---|---|
| 1 | 5.1, identity (5.1) (373–380) | **correct** | `E_z u^ξ = ρ(zu)/ρ(z)`, so `P_z(S_a = n) = z^n [z^n]ρ^a / ρ(z)^a`; convolve with `[z^l](1−z)^{−(2r+1)} = C(l+2r, 2r)`.  Edge cases: `a = 0` gives `C(N+2r,2r)` on both sides; `N = 0` gives `1 = ρ^a·P(S_a = 0)`; `r = 0` gives `Σ_{n≤N}[z^n]ρ^a`.  [`t1`: 8 640 exact rational cases with the law of `S_a` obtained by convolution, not from `ρ^a`; 1 080 / 960 / 2 160 of them with `a = 0` / `N = 0` / `r = 0`.] |
| 2 | Lemma 5.2 (a) (382–388) | **correct** | `Σ l z^l = z/(1−z)²`; `1 − z_1 = √x/(1+√x)`, `1 − z_1 + x z_1 = √x`; continuity and `μ → 0` are immediate from the formula (the proof does not say so; nothing is missing).  Valid for all `x > 0`.  [`t2`; Lean `IMC.mu_z1`.] |
| 3 | Lemma 5.2 (b) (388–390) | **correct** | `Σ l² z^l = z(1+z)/(1−z)³`; `ρ ≥ 1` holds for every `x > 0` (also `x < 1`); the bound is increasing in `z` and equals `V` at `z_1`.  [`t2`: `x ∈ [10^{−6}, 10^6]`, 6 400 grid points, `max E ξ²/V = 0.999`; Lean `second_moment_bound_*`.] |
| 4 | Lemma 5.2 (c) (390–391) | **correct** | Uses only `xz ≥ 0` and `z ≤ z_1`; valid for all `x > 0`.  [`t2`: `μ^{−1}(1/2)/ζ ≥ 2.001` on the grid; Lean `z_lower_bound`.] |
| 5 | Lemma 5.3 (393–402) | **correct** | `e^{−u} ≤ 1 − u + u²/2` (`u ≥ 0`) is applied to `u = λξ ≥ 0`: non-negativity of `ξ` is used exactly here.  Independence is needed (product of Laplace transforms) and available (`S_a` is by definition a sum of independent copies).  Only `E ξ² ≤ V` is used of `V`, so the lemma holds verbatim with any larger constant.  [`t2`: 7 071 exact tail events with the tightest admissible `V = E ξ²`; smallest slack `ln(bound/P) = 0.0055`.  Lean `IMC.lower_tail` re-checked by me: it is this statement, without identical distribution.] |
| 6 | 5.4: exact ⇒ `r_b = 3`, common weight `ω*` (404–419) | **correct** | After scaling, `B/4 < w_i < B/2` strictly, so `rB/4 < W_b < rB/2` and `W_b = B` forces `r = 3`; the weight of a bin depends on its items only through `(r_b, W_b)`.  This is the **only** place where `B_0/4 < σ_i < B_0/2` is used in §5. |
| 7 | Lemma 5.5, (5.2) (434–440) | **correct** | `j ≥ 4Λ²c_0²m²B_0`, `c_0 ≥ 12`, `m, B_0 ≥ 1` give `jB_0 ≥ 36 864 (B_0+1)²V²`; then `N = jB_0 − 6 ≥ 16V(B_0+1)²` and `N > 4V`.  (`V > 5` is more than needed; `V ≥ 1` suffices.) |
| 8 | — existence of `z`, `z ≥ ζ`, `E_z ξ² ≤ V` (442–444) | **correct** | IVT on `(0, z_1]` with `0 < 1 − η < 1 = μ(z_1)`; `η ≤ 1/4`, so `μ(z) ≥ 1/2` and (c) applies; the true `V`, `ζ` are dominated by `V′`, `e^{−L′}`. |
| 9 | — identity (5.3), common prefactor (446–457) | **correct** | Product of (5.1) over the bins with one `z`; `Σ_b a_b = Σ_b N_b = mB − 2k` for every `β`.  A bin with `r_b = 0`: `a_b = 0`, `Ψ_x(0,0;B) = 1`, `E_b = z^B`.  `a_b ≥ 0` because `w_i = jσ_i ≥ 2`.  `N_b < 0` gives `ω(β) = 0` by the convention of §4 — and cannot happen at all for `j ≥ J` (`B = jB_0 ≥ 40Λm²B_0 > 6m ≥ 2r_b`). |
| 10 | — Chebyshev step and (5.4) (459–465) | **correct** | `Var ≤ NV`, `η²N = 4V` ⇒ probability `≥ 3/4`; on the event `0 ≤ N − S_N ≤ 4√(VN)`, `C(·,6) ≥ 1`, `1 > z ≥ ζ`.  (That `ζ ≤ 1` is used; it is not in the list "all that is used", see Note 6.)  [`t3`: exact probability of the event `≥ 0.966` in 14 cases; exact `ln E_b ∈ [−4 589, +20.6]` against lower bounds `∈ [−114 502, −799]`.] |
| 11 | — overfull bin, `d ≥ j`, `t ≥ d/2` (467–471) | **correct** | `Σ_b (W_b − B) = j(Σσ_i − mB_0) = 0`; `W_c − B` is a multiple of `j`; `a_c − N_c = d`; `η(B+d) ≤ (B+d)/(2(B_0+1)) ≤ d/2 ⇔ B ≤ dB_0 ⇔ j ≤ d`.  [`t3`: `t/d ≥ 0.5000` in all 84 overfull bins.] |
| 12 | — tail bound (472–478) | **correct** | Lemma 5.3 with `a = a_c ≥ d ≥ 1`, `t ≥ d/2`, `a_c ≤ B + d`, and `E_z ξ² ≤ V ≤ V′` at the chosen `z ≤ z_1`; `d²/(B+d)` is increasing.  [`t3`: exact `ln P(S_{a_c} ≤ N_c) ≤ −t²/(2a_cV) ≤ −d²/(8(B+d)V) ≤ −j/Λ` in all 84 cases, `x ∈ [10^{−4}, 10^4]`; tightest case `−4.64` against `−2.33`.] |
| 13 | — (5.5) incl. the binomial factor (478–485) | **correct** | `z^{N_b − S} ≤ 1`, `C(N_b − S + 2r_b, 2r_b) ≤ C(B, 2r_b) ≤ B^{2r_b}`; `Σ r_b = k`.  [`t3`, `t4 bounds`.] |
| 14 | — comparison and final estimate (487–504) | **correct** | `Π r_b! ≤ k!`; at most `m^k` maps; `ln(3m) ≤ 3m`, `ln y ≤ 2√y`; `c_0m√(jB_0) ≤ j/(2Λ)` and `18m²+m+1 ≤ 20m² ≤ j/(2Λ)`; result `≤ e^{−1} < 1/2`.  [`t6`: the four lines of the display in 80-digit arithmetic for 6 000 parameter sets at `j ≥ J`; Lean `IMC.final_estimate` re-checked; `t8`, `t9`: the conclusion itself at `j ≥ J` on three instances of Lemma 6.1, seven values of `x`.] |
| 15 | — the statement for `m = 1` | **correct (vacuous)** | One bin, every `β` is exact, the sum is empty and `0 < ω*/2` because `ω* > 0` (`B ≥ 6`). |
| 16 | §8 step 2: `V̂ ≥ V`, `L̂ ≥ ln(1/ζ)`, `c_0` (637–642) | **correct** | `√x ≤ x̂`, `1/√x ≤ x̂` in both cases `x ≥ 1`, `x < 1`; `ln y ≤ y`; `V̂ ≥ 1`.  [`t6`: 2 394 rational `x`.] |
| 17 | §8 correctness, `Φ > 0`, output (648–653) | **correct** | `Y = Q(m−1,0)` (Lemma 3.5, `m ≥ 1`) `= Σ_β ω(β)` (Prop. 4.2, all `w_i ≥ 2`, equal bins) `= n*Φ^m + (rest)`, `0 ≤ rest < Φ^m/2` (all weights are `≥ 0` because `x > 0`; Lemma 5.5).  `Φ ≥ 6x^6 C(B,6) > 0` by Lemma 4.1′.  Division by `m!·Π(deg v − 1)!` is Lemma 6.1(b).  [`t5`: `Σκ_{r,s}Z(r,s) = Σ_β ω(β)` on 17 systems with `Z` by brute force from the definitions; `t4`: `⌊Y/Φ^m⌋ = n*` as soon as `R < 1`; `t8`: `n* = 2, 6, 48 = pm·m!·Π(deg v − 1)!` on three instances of Lemma 6.1.] |
| 18 | §8 running time (655–661) | **correct** | `B_0 = Θ(n³)`, `j = Θ(B_0³m²) = O(n^{13})`, `B = O(n^{16})`, `W = O(n^{18})`, `m(W+1) = O(n^{20})` queries of `≤ 3mB + 2m` bases; all rationals have polynomial bit length.  Polynomial, with astronomically large constants (Note 5). |
| 19 | Theorem 1: Turing reduction at fixed `x`; #P-hardness | **correct** | `x` enters only through hard-wired rational constants.  Valiant: the permanent of 0/1 matrices (= perfect matchings of bipartite graphs with equal parts) is #P-complete under polynomial-time Turing reductions; composition gives the claim. |
| 20 | Corollary 1.1 (77–79, 663) | **correct**, membership **given Prop. II.6** | Hardness: Theorem 1 at `x = 1` (nothing in §5 degenerates at `x = 1`: `V = 6`, `ζ = 1/8`, `z_1 = 1/2`). |
| 21 | §9, `x̃` from the oracle (675–678) | **correct** | `(A^{N−1}, T)` has `Z = 1 + (N−1)x`; the error of `x̃` is the error of `z_A` divided by `N−1`, hence `≤ 2^{−q}(1/(N−1) + x) ≤ 2^{−q}(1+X)`.  [`t6`: `Z` by brute force over all strand orders; observed error of `x̃` at most `0.73·2^{−p}`.] |
| 22 | §9 (i) (695–696) | **correct** | Matchings on `≤ N_0` points number at most `N_0!`; `Z ≥ 1`. |
| 23 | §9 (ii) (698–700) | **correct** | `Σ_{l≥s} C(l,s)/l! = e/s!`; derivative term by term.  [`t6`: 5 460 exact checks of (ii), (iii).] |
| 24 | §9 (iii) (702–707) | **correct** | `ρ_y(1/2) = 1 + y`; degree `≤ B`, non-negative coefficients, `Φ ≥ 6y^6C(B,6)`; `P′ ≤ (B/y)P`. |
| 25 | §9 error propagation (709–719) | **correct** | Each line re-derived; `x̃ ∈ [x_−, x_+]` so (ii), (iii) apply on the whole segment.  [`t6`: adversarial perturbations on six brute-forced systems; whole pipeline for three `m = 1` instances of 5.4.] |
| 26 | §9 choice of `p`; one polynomial `q(N)`; no circularity (721–727) | **correct** | `B`, `j`, the queries and `E_3` do not depend on `p`; `q` non-decreasing, every query has `N ≥ mB ≥ n`.  The statement of Theorem 1′ follows (and can be sharpened, Note 4). |
| 27 | §9 "all numbers handled have bit length polynomial in `n`" (722–723); Theorem 1′ "any oracle that solves this task" (70–71) | **gap (minor)** | True only if the oracle's answers have polynomially bounded length; the task as defined does not bound them, and `x̃` is now derived from an answer.  Finding 1. |
| 28 | Corollary 10.1 (a) (741–743) | **correct** | `q^{⌊N/2⌋}Z_x(s)` is a positive integer `≤ N!·max(p,q)^{⌊N/2⌋}`; binary search on thresholds `M/q^{⌊N/2⌋}`, `O(N log N)` calls on the same `s`. |
| 29 | Corollary 10.1 (b) (743–746) | **correct given Prop. II.6** | Witness = a canonically encoded structure with `K` pairs, checked by II.6; then #P ⊆ FP^{Z_x} by Theorem 1.  Complete. |
| 30 | Corollary 10.1 (c) (746–747) | **correct** | dMFE ∈ NP for this model (certificate: the structure **and** an order `π`; II.6 is not even needed); NP ⊆ P^{#P} ⊆ P^{Z_x} ⊆ P^{dPF_x}. |
| 31 | §10, every real `x` (749–754) | **correct** | A dPF oracle with rational thresholds gives `Z_x` to any polynomial number of bits (needs the a-priori bound `1 ≤ Z ≤ N!·X^N`, `X` a hard-wired rational); then Theorem 1′. |

---

## 2. Findings

### Finding 1 — MINOR — Theorem 1′ and §9: the length of the oracle's answers is not controlled

*Where.*  Statement of Theorem 1′, lines 68–71 ("…with any oracle that solves this task"); §9, lines
677, 691 and 722–723 ("All numbers handled have bit length polynomial in `n`").  The same gap is in F3
of the frozen statement.

*What is wrong.*  The task is "output a rational `z` with `|z − Z_x(s)| ≤ 2^{−q(N)} Z_x(s)`".  Every
rational in an interval is allowed, so an oracle that solves the task may return fractions whose
numerators and denominators have, say, `2^N` digits.  Then (a) the reduction cannot read the answer in
polynomial time; (b) in version `b46a308`, `x̃ = (z_A − 1)/(mB − 1)` inherits the length of `z_A` and is
raised to powers up to `m + W` in `κ_{r,s}(x̃)` and to `B·m` in `Φ(x̃)^m`.  So the sentence in lines
722–723 is not justified, and the parenthesis in the statement is false as written under the usual
convention (and under [DSW] Definition 19: "polynomial time outside of those subroutine calls").  This
is a matter of definition, not of mathematics: with answers of polynomial length everything in §9 is
polynomial (`x̃` has `O(|z_A| + log(mB))` bits; `κ_{r,s}(x̃)`, `Φ(x̃)^m` have `O((m+W)|x̃|)` bits).

*Repair* (either one):
1. Put the bound into the task: "output a dyadic rational `z = a/2^{q(N)+2}` with
   `|z − Z_x(s)| ≤ 2^{−q(N)} Z_x(s)`".  Such a `z` always exists because `Z_x(s) ≥ 1` (round the true
   value to the grid: error `≤ 2^{−q(N)−3} ≤ 2^{−q(N)} Z`), its numerator has at most
   `q(N) + 2 + log₂(N!·X^N)` bits, and the proof of §9 is unchanged.
2. Or state the convention: "an oracle for the task returns rationals of bit length polynomial in `N`"
   (equivalently: the running time of the reduction includes the time to read the answers).

For Theorem 1 the corresponding convention is harmless and standard (the function value `Z_x(s)` is
one rational number; say "in lowest terms").

### Finding 2 — MINOR — the `[X]` evidence cited for Lemma 5.5 does not test the lemma's setting

*Where.*  Line 514 ("[X], illustration only: `05_computation/dominance_numerics.py`"); also
`LEAN_REGISTER.md`, row "Lemma 5.5: the assembly", column "independent evidence".

*What is wrong.*  The script uses bins `[5, 5]` and items `[2, 3, 2, 3]`.  That is not an instance of
setting 5.4: there are `2m`, not `3m`, items; an exact bin holds two items; and `3 > B_0/2 = 2.5`.  It
prints (non-exact weight)/(total exact weight) `= R/n*`, not the quantity
`R = Σ_{β not exact} ω(β)/ω*` of the lemma, and stops at `j = 32`.  Multiplying its numbers by
`n* = 4`: at `x = 1/2` the lemma's ratio would be `1.98, 3.38, 2.62, 1.51, 0.71, 0.22` for `j = 1, 2, 4, 8, 16, 32` — above `1/2`
until `j = 32`.  The tag says "illustration only", which is honest, but a reader of the register will
take it for evidence about Lemma 5.5.  (I reproduced the script's numbers with my own code; they are
right for what they compute.)

*Repair.*  Cite a computation in the setting of the lemma and with its normalisation.  §3.3 and §3.4
below are two: nine instances of setting 5.4 with exact `Ψ` and every map `β`
(`review_B_code/t4_ratio.py`, `t4b_all_j.py`, `t3_bins.py`), and three instances of Lemma 6.1 up to and
beyond `j = J` (`t8_lemma61_instances_x1.py`, `t9_lemma61_instances_any_x.py`).

### Finding 3 — NOTE — degenerate inputs of the algorithm of §8

*Where.*  Lines 633–634.  For `n = 0` (the empty graph, one perfect matching) there is no vertex of
degree 0, the algorithm goes on with `m = 0`, and Lemma 6.1 (`n ≥ 1`), the template (`m ≥ 1`) and
Lemma 3.5 are undefined.  *Repair:* "if `n = 0` output 1".  The running-time paragraph uses `m ≤ n²`,
i.e. a simple graph; say so (the reduction stays polynomial in `n + m` for multigraphs).

### Finding 4 — NOTE — Theorem 1′: the precision can be stated in `N`, and it is only `O(N log N)`

*Where.*  Lines 721–727.  The proof bounds `log₂ E_3` by a polynomial `P_1(n)` in the number of
vertices and then takes a non-decreasing `q` with `q(n) ≥ max(p_0, P_1(n)+3) + c_X`, used at `N ≥ n`.
This is correct but wasteful: `P_1` has degree about 19 in `n`, and it is then evaluated at
`N ≈ n^{18}`.  Directly: the walled systems have `2mB + m − 1 ≤ N ≤ N_0 = 3mB + 2m` bases, the system
`(A^{mB−1}, T)` has `N_A = mB`, and from the definitions of `E_1`, `E_2`, `E_3`

```
log2 E_3  ≤  N_0 log2 N_0 + 3m log2 m + C_x · N_0 ,        C_x depending on x_−, x_+ only
```

(the term `N_0 log₂ N_0` is `log₂ N_0!` in `Z_max`; `K`, `K′`, `Φ_max^{2m}`, `Φ_min^{−2m}` contribute
`O(N_0)`).  Since `N_0 ≤ 3.4·N_A`, Theorem 1′ holds with `q(N) = 4N⌈log₂ N⌉ + C′_x N`, hence with a
quadratic polynomial.  Numerically (`t7`, 60 rows, five ranges of `x`, `n ≤ 30`): `p ≈ 1.51·N log₂ N`
for the walled systems and `p + c_X ≤ 3.12·N_A log₂ N_A` for the binding query `(A^{mB−1}, T)`.
(Querying `(A^{3mB−1}, T)` instead would remove the factor 2 between the two.)  Also: the walled
systems have at least `2mB + m − 1`, not `mB`, bases (line 673 — harmless).

### Finding 5 — NOTE — the constant `J` is correct but extremely conservative; consequences

No error.  For the record, because it limits what can be verified:

* *Sizes.*  With the constants of §8 at `x = 1` (`V̂ = 6`, `L̂ = 8`, `c_0 = 204`): the single-edge graph
  (`n = m = 1`, `B_0 = 12 607`) gets `j ≈ 7.7·10^{20}`, `B ≈ 9.7·10^{24}`, and `≈ 10^{25}` oracle calls
  on systems of `≈ 3·10^{25}` bases; `K_{2,2}` gets `j ≈ 1.5·10^{23}`, `7·10^{28}` calls; at `x = 5` the
  single edge already needs `j ≈ 8·10^{28}`.  The rational bounds of step 2 make `j` grow like
  `x̂^{16}` (`V̂ ~ x̂³`, `c_0 ~ 8x̂^5`): at `x = 100` or `1/100` two disjoint edges get `j ≈ 2·10^{50}`,
  against `J ≈ 10^{22}` with the true `V`, `ζ`.  Asymptotically `O(n^{20})` calls of `O(n^{18})` bases.
  So Theorem 1 cannot be run, and Lemma 5.5 can be observed in its own range only where `Ψ` can be
  evaluated without summing its terms (§3.4).
* *Where the slack is.*  (i) (5.4): the exact `ln E_b` of an exact bin is between `−4 589` (`x = 10^4`)
  and `+20.6` (`x = 10^{−4}`) in my runs, e.g. `−7.17` at `x = 1`, `B_0 = 7`, against the bound
  `−1 598`; this `e^{−Θ(√N)}` loss is what forces the term `4Λ²c_0²m²B_0`.  It is inherent in
  avoiding a local limit theorem: a bound `P_{z_1}(S_N = N) ≥ c/√N` would give `J = O(Λ m²
  log(mB_0Λ))`, i.e. `Θ(B_0m²)` up to a logarithm instead of `Θ(B_0³m²)`.  (ii) `V` against the true
  second moment: `E_{z_1}ξ² = V/(1+√x)` and `Var_{z_1}ξ = 2/√x` exactly, so for large `x` the
  proof's rate `1/Λ` *decreases* like `1/√x` while the true rate *increases* like `√x`.
  (iii) `t ≥ d/2`.
* *What the truth looks like* (§3.3): the ratio decays like `exp(−j√x/(2B_0))` and drops below `1/2`
  at some `j_emp ≤ 438` in all 24 runs with `x ∈ [10^{−2}, 10^2]` (`j_emp = 43` for the smallest
  instance at `x = 1`), eight to twelve orders of magnitude below `J`.
* *But a growing threshold is necessary.*  At small `j` the non-exact assignments dominate by far
  (`R(2) ≈ 10^9` for `m = 5`, `B_0 = 7`, `x = 1`), and `j_emp` grows with `m`, with `B_0` and like
  `1/√x` as `x → 0` (`43`, `≤ 438`, between `3 000` and `4 500` for `x = 1, 10^{−2}, 10^{−4}`).  A
  reader should not conclude from Remark (2) that a bounded scaling factor might do.

### Finding 6 — NOTE — notation and wording in §5 and §9

* Lemma 5.3 uses the letter `V` for a generic bound, although `V` is fixed "throughout this section"
  (line 367); the proof of Lemma 5.5 then re-binds `V := V′`, `ζ := e^{−L′}` (line 430).  Everything is
  consistent, but state Lemma 5.3 with a neutral letter (`E ξ² ≤ v`).
* Line 430–432, "all that is used of them is …": two more properties are used — `ζ ≤ 1` (so that
  `ζ^{N−S_N} ≥ ζ^{4√(VN)}` in (5.4)) and `ln(1/ζ) = L′` in the last display.  Both hold
  (`L′ ≥ ln(1/ζ) > ln 2`).
* Line 448–449: add that `N_b < 0` does not occur under the hypothesis (`B ≥ 3 700 m² > 6m`); the case
  distinction is then visibly harmless.
* `N` is `B − 6` in §5, the number of bases in Theorem 1′ and §10(a), and the size of the auxiliary
  system in §9.  In lines 677–678 "relative accuracy `2^{−q}`" uses `q` as a number while `q` is the
  polynomial of the theorem; in §10(a) `p/q` is `x` while `p` is the precision and `q` the polynomial
  of §9.  Rename two of them.

### Finding 7 — NOTE — §10: what the three reductions are

All three statements are true.  (b) and (c) are generic consequences of hardness: they hold for *every*
problem in FP^{#P} resp. P^{#P} in place of #SSEL and dMFE, and say nothing specific about those two
problems beyond "they are not harder than #P".  The text now says the reductions are not
instance-preserving (lines 753–754); it should also say that (b) and (c) are generic in this sense.
Two clauses are missing: (i) for rational `x = u/v` in the oracle model F3 (approximate PF) the exact
value is recovered by rounding `v^{⌊N/2⌋}·z` to the nearest integer once the relative accuracy `ε`
of the oracle satisfies `ε·N!·max(u,v)^N < 1/2`; (ii) the binary search of
line 750 needs the a-priori bounds `1 ≤ Z_x(s) ≤ N!·X^N` with a hard-wired rational `X ≥ max(1, x)`.
For uncomputable `x` the reductions are non-uniform in `x` only through finitely many rational
constants (`x_−`, `x_+`, `p_0`, the coefficients of `q`), which is what "fixed `x`" allows.

### Finding 8 — NOTE — the header of Part I cites this report before it existed

Lines 6–9 of `b46a308` say that two referee reports "are in `06_reviews/`", name
`REVIEW_B_analysis.md`, and say that "the changes made in response are listed in
`RESPONSE_TO_REVIEWS.md`".  When that version was committed this report had not been written and no
response to it could exist.  Make the sentence true at the time of each commit.

### Finding 9 — NOTE — hidden assumptions (none of them wrong; listed so that they are visible)

| assumption | where it is needed | status |
|---|---|---|
| `x > 0` | non-negativity of all weights (`⌊Y/Φ^m⌋`), `ρ ≥ 1`, `ξ` a probability law | stated |
| `x` rational | only Theorem 1 (exact arithmetic, exact oracle) and §10(a) | stated |
| `x > 1`, `x ≥ 1`, `x ≠ 1` | **nowhere** in §5, §8, §9, §10 | — |
| `m ≥ 2` | nowhere; `m = 1` works (Lemma 5.5 vacuous, `κ_{0,s}` well defined) | — |
| `n ≥ 1`, no isolated vertex | Lemma 6.1; second one handled by the first line of §8, first one not | Finding 3 |
| simple graph (`m ≤ n²`) | only the size bounds in terms of `n` | unstated |
| `j ≥ 2` (so `w_i ≥ 2`), `B ≥ 6`, `B ≥ 6m` | Prop. 4.2, `ω* > 0`, `N_b ≥ 0` | implied by `j ≥ J` |
| all bins of equal size, `k = 3m`, `B_0/4 < σ_i < B_0/2`, `Σσ_i = mB_0` | 5.4 / Lemma 5.5 (the third only for "exact ⇒ three items", the fourth only for "some bin is overfull") | stated; supplied by Lemma 6.1(a) |
| strands distinguishable (items of equal length are different strands) | the factor `Π(deg v − 1)!·m!` and `Π r_b!` | stated in §1.1; Part IV for the other convention |
| oracle answers of polynomial length | §9 | Finding 1 |
| Part II, Prop. II.6 | Corollary 1.1 (membership), Corollary 10.1(b) | stated; outside this review |
| Valiant's theorem | Theorem 1, 1′ | cited from memory by the authors; the citation is right |

---

## 3. What I verified numerically, and what I did not

All code is in `06_reviews/review_B_code/` (`README.md` there lists files, sizes, run times and the
commands).  Exact integer / rational arithmetic in §3.1–§3.3 and §3.5, with floating point only for
logarithms of exact integers and for the root `z` of `μ(z) = 1 − η`; §3.4 uses a 90-digit Stirling
series, validated against exact integers.  **0 failures in every script.**

### 3.1 Identities (exact)

* `t1` — 16 548 exact rational checks.  `Ψ_x(a,r;N)` evaluated five ways agrees: power-series
  definition; the double binomial sum of §8 in version `255ac96`; Lemma 4.1′; my closed form
  `Σ_i C(a,i)(x−1)^i C(N−i+a+2r, a+2r)`; my three-term recurrence for `[z^n]ρ^a` (Appendix A.2).
  Identity (5.1) with the law of `S_a` computed by convolving the law of `ξ` (`x ∈ {1/7, 1/2, 1, 3/2,
  5, 40}`, `z ∈ {1/5, 1/3, 1/2, 2/3, 9/10}`, `a ≤ 7`, `r ≤ 3`, `N ≤ 8`).  Lemma 4.1.  The formula
  for `Ψ_x(B−6,3;B−6)` used in §8 and `Ψ ≥ C(B,6)`.
* `t5` — the chain used in step 4 of §8, `Σ_{r,s} κ_{r,s} Z(r,s) = Σ_β Π_b r_b!x^{2r_b}Ψ_x(…)`, with
  `Z(r,s)` obtained by **brute force from the definitions of §1.1** (all sets of complementary pairs;
  "unpseudoknotted" by search over strand orders; no lemma of the text used): 17 systems, up to 3 bins,
  3 items, 8 T's, 3 173 888 reduced structures, at `x = 1/3, 1, 2, 7/2`.  The reduced enumerator
  (probes unlabelled, unpaired strands dropped) is validated on 6 systems against a fully naive one
  (labelled probes, all `c!` orders, no pruning).  Included: `B = (6)`, `w = (2,2,2)` and
  `B = (4,3)`, `w = (2,2,2)`.  This overlaps with referee A's and the authors' tests and agrees with
  both.

### 3.2 Lemmas 5.2, 5.3 and the per-bin inequalities of Lemma 5.5

* `t2` — Lemma 5.2 for 16 values of `x` from `10^{−6}` to `10^6` (moments by direct summation against
  the closed forms; `E ξ² ≤ V` on 6 400 points; (c)); exact checks with rational `√x`; Lemma 5.3
  on 7 071 exact tail events with the tightest admissible `V`.
* `t3` — for 14 pairs `(x, B_0)` (`x ∈ {10^{−4}, 10^{−3}, 10^{−2}, 1/4, 1, 2, 2.71828, 10, 10^2, 10^4}`,
  `B_0 ∈ {3, 6, 7, 9, 10, 13, 16, 20, 30}`) I took the smallest `j` with `N = jB_0 − 6 ≥
  16V(B_0+1)²` — what the proof needs for (5.2); far below `J` — and computed with exact big integers
  (`B` up to 159 168, integers of up to two million bits): (5.2); `ζ ≤ z ≤ z_1`; the exact probability
  of the Chebyshev event (`≥ 0.966`); `E_b` of the exact bin in two independent ways; for overfull
  bins with `r_c ∈ {3,4,5,6,8}`, `d/j ∈ {1,2,3,7,14}` the exact `P_z(S_{a_c} ≤ N_c)` against the
  three successive bounds, `t ≥ d/2`, and `E_c ≤ C(B,2r_c)P`; `E_b ≤ B^{2r_b}` for non-overfull bins.
  The run for `x = 10^{−4}` is **incomplete** (stopped by a 15-minute limit after the exact bin and
  one overfull bin, both passing); `x = 10^{−3}` was run in full instead.

### 3.3 The true ratio `R(j) = Σ_{β not exact} ω(β)/ω*`

`t4`, `t4b` — nine instances of setting 5.4, every map `β : [3m] → [m]` (dynamic programme over the
bins, cross-checked against explicit enumeration of all `m^k` maps for `m ≤ 3`), exact `Ψ`.

| instance | `x` | `max_j R` | `j_emp` (`R < 1/2` from here on) | measured rate `−dln R/dj` | `√x/(2B_0)` | proof's rate `1/Λ` | `J` |
|---|---|---|---|---|---|---|---|
| `m=2`, `B_0=7`, `σ = 2^4 3^2` | `10^{−4}` | `e^{3.4}` (`j≈20`) | in `(3000, 4500]` | `7.19·10^{−4}` | `7.14·10^{−4}` | `7.7·10^{−5}` | `5·10^{13}` |
| same | `10^{−2}` | `e^{3.3}` | `≤ 438` | `7.21·10^{−3}` | `7.14·10^{−3}` | `6.8·10^{−4}` | `2·10^{11}` |
| same | `1` | `e^{2.7}` (`j=2`) | `43` (all `j ≤ 400` scanned) | `7.19·10^{−2}` | `7.14·10^{−2}` | `2.6·10^{−3}` | `1.7·10^{10}` |
| same | `10^2` | `e^{0.2}` | `4` | `0.69` | `0.71` | `1.2·10^{−3}` | `7·10^{11}` |
| same | `10^4` | `e^{−4.5}` (`j=1`) | `1` | `3.6` | `7.1` | `1.5·10^{−4}` | `8·10^{14}` |
| `m=3`, `B_0=7` | `1` | `e^{8.0}` | `111` (all `j ≤ 300`) | `7.19·10^{−2}` | `7.14·10^{−2}` | `2.6·10^{−3}` | `4·10^{10}` |
| `m=4`, `B_0=7` | `1` | `e^{14.0}` | `≤ 190` | `7.19·10^{−2}` | `7.14·10^{−2}` | `2.6·10^{−3}` | `7·10^{10}` |
| `m=5`, `B_0=7` (`3·10^{10}` maps) | `1` | `e^{20.7}` | `≤ 277` | `7.19·10^{−2}` | `7.14·10^{−2}` | `2.6·10^{−3}` | `1.1·10^{11}` |
| `m=2`, `B_0=16`, `σ = 5^4 6^2` | `1` | `e^{2.7}` | `≤ 90` | `3.13·10^{−2}` | `3.125·10^{−2}` | `1.2·10^{−3}` | `1.8·10^{11}` |
| `m=3`, `B_0=16`, `σ = 5^7 6 7` (**no exact map**) | `1` | `e^{8.2}` | `≤ 277` | `3.13·10^{−2}` | `3.125·10^{−2}` | `1.2·10^{−3}` | `4·10^{11}` |
| `m=3`, `B_0=20`, `σ = 6^3 7^6` | `1` | `e^{7.9}` | `≤ 311` | `2.50·10^{−2}` | `2.50·10^{−2}` | `9.9·10^{−4}` | `8·10^{11}` |

(26 (instance, `x`) pairs in all; `≤` means "first grid point"; grid: every `j ≤ 40`, steps of 5 to
200, then ratio 1.12; reached `j ≤ 6 000`, `B ≤ 54 260`.)  In every run `R` rises to a maximum at
`j ≤ 20`, then decreases strictly on the grid — and at **every** integer `j` in the six runs of `t4b`
— and the measured rate exceeds the proof's rate `1/Λ` by a factor 9 to 24 000.  In the instance
without exact map, `Y/Φ^m → 0`, as it must.  At the smallest `j` allowed by (5.2) (`t4 bounds`, eight
pairs) the true `ln R` is between `−30` and `−223`, (5.5) holds with `max_β ln Π_b E_b ≤ −31` against
a bound `≥ +102`, and the "Comparison" bound holds for every `β`.

### 3.4 Genuine instances of Lemma 6.1, up to and beyond `j = J`

The instances of Lemma 6.1 have `B_0 ≥ 12 607`, far beyond the exact method of §3.3.  Two devices make
them accessible.

* `t8` — **`x = 1`, exact.**  At `x = 1`, `Ψ_1(a,r;N) = C(N+a+2r, a+2r)`, so
  `ω(β)/ω* = Π_b r_b!·C(B+W_b−2r_b, W_b) / (6·C(2B−6, B))^m`, which a 90-digit Stirling series evaluates
  for any `B` (validated against exact big-integer binomials at `j = 1, 2, 3` and, on two toy
  instances, against the exact rational `R(j)`).  Sum over **all** maps `β` by a dynamic programme over
  subsets.  Instances built from the formulas of Lemma 6.1 for `n = 2` (`R = 15`, `D = 960`,
  `B_0 = 28 807`): two disjoint edges (`m = 2`, 64 maps), the path `x_1y_1, x_1y_2, x_2y_2` (`m = 3`,
  19 683 maps), `K_{2,2}` (`m = 4`, `1.7·10^7` maps).  Results: the number of exact maps is `2`, `6`,
  `48` `= pm(G)·m!·Π(deg v − 1)!`, as Lemma 6.1(b) says; `R(1) = e^{1.7}, e^{4.5}, e^{8.2}`; `R` is
  strictly decreasing on the grid (`j = 1, 2, 3, 5, 10, …, 5·10^{24}`; 18 points for `K_{2,2}`); `R < 1/2` from the grid points
  `j = 500, 1 000, 2 000` on; the decay rate is `3.91·10^{−3}` per unit `j`
  `= 15²/(2B_0)` (the smallest non-zero deviation of a triple from `B_0` is `R = 15`); and at
  `j = J ≈ 9·10^{20}, 2·10^{21}, 4·10^{21}` (true `V`, `ζ`) `ln R = −3.6·10^{18}, −8.1·10^{18},
  −1.4·10^{19}`, below the proof's own bound (`−4.6·10^{14}, −1.0·10^{15}, −1.8·10^{15}`) as it must
  be.  Likewise at the `j` of step 2 of §8.  The toy instances of §3.3 at `j = J ≈ 10^{10}`:
  `ln R = −1.2·10^9`, `−2.8·10^9`.
* `t9` — **rational `x ≠ 1`, rigorous bracket.**  By Lemma 4.1′, `Ψ_x(a,r;N) = Σ_i T_i` with
  `T_i = C(a,i)C(N+2r,2r+i)x^i ≥ 0` and `T_{i+1}/T_i` decreasing, so
  `T_max ≤ Ψ ≤ (min(a,N)+1)·T_max`; the maximising `i` is found by exact integer bisection.  This gives
  `R_low(j) ≤ R(j) ≤ R_up(j)` over all maps (bracket checked against exact `Ψ` at `j = 1` and against
  the exact `x = 1` values of `t8`).  For two disjoint edges and
  `x ∈ {1/100, 1/2, 1, 2, 271828/100000, 5, 100}`, the path and `x ∈ {1/2, 2, 5}`, `K_{2,2}` and
  `x = 2`: `R_up(j) < 1/2` at every grid point `j ≥ J` (grid `10^0 … 10^{31}`, for `K_{2,2}` to
  `10^{28}`, and both values of `J`),
  with `ln R_up(J)` between `−2.6·10^{18}` and `−1.4·10^{21}` for the true constants and down to
  `−7·10^{48}` for the constants of §8; the bracket is below `1/2` from `j = 10^3`–`10^6` on, and the
  rate is `15²√x/(2B_0)` for every `x` tried.

So for these three graphs and these `x` the conclusion of Lemma 5.5 holds in its stated range; at
`x = 1` the exponent is about 8 000 times larger than the proof guarantees (40 times on the toy
instances).

### 3.5 §8 and §9

* `t6` — step 2 of §8 for 2 394 rational `x ∈ [1/399, 399]`; the last display of Lemma 5.5 (first line
  without any simplification, then the three printed lines) at `j = J, 1.0000001·J, 2J, 1000J` for
  1 500 random `(m, B_0, x, V′, L′, c_0)`, `m ≤ 1000`, `B_0 ≤ 10^6`, `x ∈ [10^{−4}, 10^4]`, 80-digit
  decimals; the sizes produced by the algorithm for `n ≤ 100`; 5 460 exact checks of §9 (ii), (iii);
  §9 simulated on six brute-forced systems with `x̃` read from the answer on `(A^{N−1}, T)` and
  adversarially perturbed answers: `|Ỹ − Y| ≤ E_1 2^{−p}` (observed `≤ 2^{22}·2^{−p}` against
  `E_1 ≥ 2^{79}`), and for the three `m = 1` instances of setting 5.4 (`B = (6)`, `w = (2,2,2)` at
  `x = 1` and `27/10`; `B = (7)`, `w = (2,2,3)`) the whole pipeline returns `n* = 1` for every
  `p ≥ 17` (the proof asks for `p = 97`–`99`).
* `t7` — `log₂ E_3` for the parameters of §8 (Finding 4).
* Lean — `lake env lean` on `IMC/LowerTail.lean`, `IMC/Moments.lean`, `IMC/FinalEstimate.lean`
  against the existing build cache: exit status 0, no message, no `sorry`; `Audit.lean` prints only
  `propext`, `Classical.choice`, `Quot.sound` for the nine statements.  I compared the Lean statements
  with the text: `lower_tail` is Lemma 5.3 (more general); `final_estimate` is the implication of
  lines 503–504; `Moments.lean` is the algebra of Lemma 5.2 with `r = √x`.  Nothing under
  `04_proofs/lean` was written by me.

### 3.6 What I did NOT verify

* **Lemma 5.5 for `j ≥ J` beyond the cases of §3.4**: only three graphs with `n = 2` (and two toy
  instances at `x = 1`), seven values of `x`.  For `n ≥ 3` the number of maps (`≥ 9^{27}` for
  `K_{3,3}`) is beyond my subset DP.  The per-step checks of §3.2 use exact `Ψ` only up to
  `B = 159 168`.
* **Instances of Lemma 6.1 with exact `Ψ` at `x ≠ 1`**: §3.4 uses a bracket there, which is rigorous
  but not sharp below `j ≈ 10^4`; the exact threshold `j_emp` of those instances is known to me only
  at `x = 1`.
* **An end-to-end run of the algorithm of §8 with more than one bin** and an oracle computed from the
  definitions (12 or more T's are beyond brute force).  The two halves are checked separately:
  `Y = Σ_β ω(β)` by brute force on small systems (`t5`), `⌊Σ_β ω(β)/Φ^m⌋ = n*` on instances of 5.4
  (`t4`).
* The proofs of §2–§4, §6 (referee A); Part II, Proposition II.6; Valiant's theorem; the quotations
  of [DSW] (I used the frozen statement).
* A from-scratch Lean build; irrational `x` in exact arithmetic (I used rational stand-ins such as
  `271828/100000`; nothing in the proofs depends on rationality).
* The `x = 10^{−4}` per-bin run is partial (§3.2).
* Floating point enters §3.4 only after the 90-digit evaluation of each bin weight (sums of
  logarithms of size up to `10^{49}` in doubles); this cannot affect the sign of `ln R − ln(1/2)` at
  the values found, but it is not interval arithmetic.

---

## 4. Things that surprised me

1. **The text changed under review.**  Theorem 1′ was strengthened from "poly-time computable `x`" to
   "every real `x`" by reading `x̃` off the oracle's answer for `(A^{mB−1}, T)`.  I expected a hole in
   so cheap a trick and found none: the three accuracy requirements (`p_0`, `p`, `p + c_X`) are
   consistent and nothing circular is introduced.  It does make Finding 1 matter more.
2. **How far `J` is from the truth** — ten orders of magnitude on the smallest instances, and
   `7·10^{20}` for a single edge (`10^{50}` at `x = 100` with the constants of §8).  The proof is
   elementary because it is wasteful, and the price is that the main lemma can be observed in its own
   range only through a closed form (`x = 1`) or a bracket (§3.4).  (5.4) alone loses a factor
   `e^{1590}` at `x = 1`, `B_0 = 7`.
3. **Unscaled instances are dominated by the wrong assignments** — `R ≈ e^{20}` for `m = 5` at
   `j = 2` — and `R(j)` first *increases*.  The scaling is not a technical convenience.
4. **The measured decay rate is `d²√x/(2B_0)` to within 1 %** (`d` = the smallest non-zero deviation
   of a triple from `B_0`, in units of `j`: `d = 1` in my toy instances, `d = R = 15` in the instances
   of Lemma 6.1 with `n = 2`) in every instance whose cheapest error is a single transfer between two
   three-item bins.  A two-line Gaussian heuristic
   (`Var_{z_1}ξ = 2/√x`, both bins pay) predicts the true constant; the proof's constant has the
   opposite monotonicity in `x` for large `x`.
5. **`E_b` of an exact bin exceeds 1 for small `x`** (`e^{6.9}` at `x = 10^{−2}`, `e^{20.6}` at
   `10^{−4}`): `E_b` is an expectation of `z^{…}·C(…, 6)`, not a probability.  The proof never treats it
   as one; I checked.
6. **Lemma 5.3 is nearly tight somewhere**: slack `0.55 %` at `x = 10^{−2}`, `a = 1`.  A sloppier
   constant in its proof would have been caught.
7. **The precision of Theorem 1′ is tiny relative to the systems**: about `3N log₂ N` bits.
8. **The authors' own illustration of Lemma 5.5 is not an instance of it** (Finding 2).

---

## Appendix A.  Re-derivations

**A.1  (5.1).**  For `z ∈ (0,1)`, `Σ_l P_z(ξ = l)u^l = (1 + x zu/(1 − zu))/ρ(z) = ρ(zu)/ρ(z)` for
`|u| < 1/z`.  Hence `Σ_n P_z(S_a = n)u^n = ρ(zu)^a/ρ(z)^a` and `P_z(S_a = n) = z^n[z^n]ρ^a/ρ(z)^a`.
Then `Ψ_x(a,r;N) = Σ_{n=0}^{N} [z^n]ρ^a · C(N−n+2r, 2r) = ρ(z)^a z^{−N} Σ_{n ≤ N} P_z(S_a = n)
z^{N−n} C(N−n+2r, 2r)`.

**A.2  Two formulas used by my code (not in the text).**  `ρ(z) = (1 + (x−1)z)/(1−z)`, so
`Ψ_x(a,r;N) = [z^N](1+(x−1)z)^a(1−z)^{−(a+2r+1)} = Σ_i C(a,i)(x−1)^i C(N−i+a+2r, a+2r)`.  And
`f = ρ^a` satisfies `(1 + (x−2)z − (x−1)z²)f′ = axf`, i.e. with `c_n = [z^n]ρ^a`:
`(n+1)c_{n+1} = (ax + (2−x)n)c_n + (x−1)(n−1)c_{n−1}`, `c_0 = 1`, `c_1 = ax`.  Both agree with the
definition and with Lemma 4.1′ on all cases of `t1`.

**A.3  Exact moments at `z_1`.**  `ρ(z_1) = 1 + √x`; `E_{z_1}ξ = 1`;
`E_{z_1}ξ² = V/ρ(z_1) = (2 + √x)/√x`; `Var_{z_1}ξ = 2/√x`.  Heuristic for Finding 5: a
non-exact `β` that moves weight `d` from one three-item bin to another costs
`≈ exp(−2·d²/(2N·Var)) = exp(−d²√x/(2N))`, i.e. `exp(−j√x/(2B_0))` for `d = j`.  At
`x = 1` this is exact to first order: `ω ∝ Π_b r_b!·C(B + W_b − 2r_b, W_b)` and
`C(M+B−j, M)C(M+B+j, M)/C(M+B, M)² = Π_{i=1}^{j} (B−j+i)(M+B+i)/((M+B−j+i)(B+i)) ≈ e^{−j²/(2B)}`
with `M = B − 6`.

**A.4  `N_b ≥ 0` under the hypothesis.**  `Λ = 8(B_0+1)V′ ≥ 16·(3+2√2) > 93`, so
`B = jB_0 ≥ 40Λm²B_0 > 3 700 m² > 6m ≥ 2r_b`.

**A.5  The precision bound of Finding 4.**  `log₂ Z_max ≤ N_0log₂ N_0 + N_0log₂ X`;
`log₂(2K′+K) ≤ m + 2 + log₂(2(m+W)+1) + (m+W+1)log₂ X′`;
`log₂ Φ_max = log₂ 6 + 6log₂ X + 7log₂ B + B(1+log₂(1+X))`, so
`(2m−1)log₂ Φ_max + log₂ E_2 ≤ 2mlog₂Φ_max + log₂(BX′) = O(mB)`;
`log₂(m^{3m}+1) ≤ 3mlog₂ m + 1`; `2mlog₂(1/Φ_min) ≤ 12mlog₂ X′`.  With `m, W, mB ≤ N_0`:
`log₂ E_3 ≤ N_0log₂ N_0 + 3mlog₂ m + C_xN_0`.

---

## 5. Addendum — the version `79f6390` (changes made in response to a draft of this report)

I diffed `b46a308` against `79f6390` and re-checked every changed line in my scope.  Line numbers in
this section refer to `79f6390`.

### 5.1 Status of the findings

| finding | what changed | my check |
|---|---|---|
| 1 (answer length) | Theorem 1′ (68–75) now asks for an integer `a ≥ 0` with `z = a/2^{q(N)+2}`; Theorem 1: "in lowest terms" (77); §9 (758–762) states the lengths | **resolved.**  Existence: rounding `Z ≥ 1` to the grid costs `≤ 2^{−q−3} ≤ 2^{−q}Z`.  Length: `z ≤ 2Z`, so `a ≤ 2^{q(N)+3}Z`.  `x̃ = (z_A − 1)/(mB − 1)` then has `O(q + log Z_max)` bits and `κ_{r,s}(x̃)`, `Φ(x̃)^m` polynomially many.  The error analysis is unchanged. |
| 2 (`[X]` evidence for Lemma 5.5) | the `[X]` line is replaced by Remarks (4), (5) (522–550) | **resolved, with two corrections needed** — see 5.2. |
| 3 (`n = 0`, simple graph) | Theorem 1 (59), §8 (669–670) | **resolved.** |
| 4 (`q(N) = O(N log N)`) | recorded as Remark (2) of §9 (768–772), not used | fine. |
| 5 (`J` conservative) | recorded in Remark (4) | fine (no change was required). |
| 6 (notation) | Lemma 5.3 with `v` (399–409); the list "all that is used" (437–439); "`N_b < 0` does not occur" (456–457); `2^{−p′}` in §9; `x = u/v` in §10 | **resolved**; the added inequality `B ≥ j ≥ 40Λm² > 6m` is right (`Λ > 93`). |
| 7 (§10) | rounding for an approximate oracle (786–787); a-priori interval for the binary search (795); "generic consequences" (797–799) | **resolved**; `ε·v^{⌊N/2⌋}Z ≤ ε·N!·max(u,v)^N < 1/2` is what is needed. |
| 8 (header) | — | true as of the commit that contains this file. |
| 9 (hidden assumptions) | simple graph, `n ≥ 1`, answer length now stated | **resolved.** |

No new error was introduced by these changes.

### 5.2 Two sentences that quote the draft and are no longer right, and two small inaccuracies

1. **Remark (4), line 522–523**, attributes to me: "The conclusion of the lemma cannot be observed in
   its own range".  `RESPONSE_TO_REVIEWS.md`, section B, says: "It could not, and nobody can, test
   Lemma 5.5 numerically in the range `j ≥ J`".  Both come from the draft.  They are superseded by
   §3.4 of this report (`t8`: exact at `x = 1`; `t9`: rigorous bracket at `x ≠ 1`; both up to and
   beyond `j = J`, on instances of Lemma 6.1) and by the authors' own Remark (5), which follows
   Remark (4) and says the opposite.  *Repair:* in Remark (4) write "cannot be observed by exact
   evaluation of `Ψ` (`J ≥ 10^{10}`); see (5)", and correct the sentence of the response.
2. **Remark (5), lines 542–544**: "for two instances of 5.4 and for the instances that Lemma 6.1
   produces for the graph with edges `u_1v_1, u_1v_2, u_2v_2` and for `K_{2,2}`, at
   `x ∈ {1/2, 1, 2, 27/10, 10}`".  For `K_{2,2}` the script runs only `x = 1` and `x = 2`
   (`xs = … if m <= 3 else [F(1), F(2)]`; the stored output has two lines for `K_{2,2}`).  Say so.
3. **`05_computation/check_domination_at_threshold.py`, docstring**: "Stirling's series … (error far
   below 1e-30 for n ≥ 30; exact below)".  With the four correction terms used, the truncation error
   is about `1/(1188 n^9)`: `4·10^{−17}` at `n = 30`, below `10^{−30}` only for `n ≳ 1000`.  The results
   are not affected (all arguments are `≥ 10^{11}`, except in the final "for comparison" line, which
   is printed to four decimals), but the sentence is false; use exact factorials below `n ≈ 2000`
   or correct the claim.  (My `t8` uses exact factorials below 300 and measures the error:
   `4.3·10^{−26}`.)

### 5.3 The authors' new computation against mine

`check_domination_at_threshold.py` (which I read after `t8`, `t9` were finished) uses the same
bracket `t_max ≤ Ψ ≤ (min(a,N)+1)t_max` as my `t9`, at the single value `j = ⌈J⌉` of step 2 of §8, and
prints an upper bound of `ln R`.  I checked the code (bisection predicate, treatment of empty bins and of
bins with `B < 2r_b`, the lower bound for `ω*`) and found it correct.  Its numbers agree with mine to
all printed digits wherever the parameters coincide (my `j` is larger by a factor `1 + 10^{−9}`, to be
safely `≥ J` in floating point):

| instance | `x` | `j` | authors (upper bound of `ln R`) | this report |
|---|---|---|---|---|
| toy `m = 2`, `B_0 = 7` | 1 | `6.873·10^{11}` | `−4.9387·10^{10}` | `−4.939·10^{10}` (`t8`, exact) |
| toy `m = 3`, `B_0 = 7` | 1 | `1.546·10^{12}` | `−1.1112·10^{11}` | `−1.111·10^{11}` (`t8`, exact) |
| path, `B_0 = 28 807` | 1 | `8.252·10^{22}` | `−3.2227·10^{20}` | `−3.223·10^{20}` (`t8`, exact) |
| path | 2 | `9.606·10^{25}` | `−5.3051·10^{23}` | `−5.305·10^{23}` (`t9`, upper bound) |
| path | 1/2 | `9.606·10^{25}` | `−2.6526·10^{23}` | `−2.653·10^{23}` (`t9`) |
| `K_{2,2}` | 1 | `1.467·10^{23}` | `−5.7293·10^{20}` | `−5.729·10^{20}` (`t8`, exact) |
| `K_{2,2}` | 2 | `1.708·10^{26}` | `−9.4314·10^{23}` | `−9.431·10^{23}` (`t9`) |

My runs add: the graph with two disjoint edges; `x = 1/100`, `2.71828`, `5`, `100`; the exact value
(not only an upper bound) at `x = 1`; the lower bound `R_low`; and the whole range of `j` from 1 to
`10^{24}`–`10^{31}`, which shows where the ratio actually crosses `1/2` and that it is monotone
afterwards.  Remark (5)'s closing caveat — the sum over `β` is taken from the formula of
Proposition 4.2, not from an oracle, and a few instances are not a proof — applies to §3.4 as well.
