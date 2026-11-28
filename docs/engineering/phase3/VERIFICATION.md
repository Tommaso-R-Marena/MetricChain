# Phase III — verification of the multistate rare-event certificate: corrected statements and proofs

*Computational Research Division, directive D-13 (`../DIRECTIVES.md`), 2026-11-28/29.  This note supersedes,
for every statement it restates, `../phase2/MBAR_INTEGRATION.md` (preserved unchanged at the tag
`snapshot/phase2-mbar-collaboration`, commit `2d0255f`, apart from a pointer at its head).  Written by the AI
session that wrote the Phase II note, after three independent examinations of it.  No human has read it.
Nothing here is a statement about a molecule.*

## 0. Outcome

**Who examined what.**

| examiner | independence | what it did | report |
|---|---|---|---|
| Referee A (AI, fresh context) | did not read the implementation | re-derived every proof; attacked each statement by *exact enumeration* on small discrete models (no Monte Carlo) | `reviews/REFEREE_A_MATHEMATICS.md`, programs `experiments/eng/phase3/referee_a/` |
| Referee B (AI, fresh context, a different model) | wrote a reference implementation from the note alone before opening the code | tested the library against it on random and protocol inputs; rebuilt the Phase II defect; reproduced the headline numbers with its own code and seeds | `reviews/REFEREE_B_IMPLEMENTATION.md`, programs `experiments/eng/phase3/referee_b/` |
| Division 9 (certified-MBAR division) with its own AI referee | separate session, separate code; did not run ours | re-derived Theorem M1; re-implemented it; reproduced the numbers; tried to break it on six models of its referee's design | its branch at `3d145b3`: `docs/mbar/phase3/MATHEMATICS_PHASE3.md` part E, `PHASE3_REPORT.md` §3, message MBAR-MSG-0004 |

**What they found.**  No examiner found an error in the proof of Theorem M1, a certified value below the
exact one, or an interval end that fails to be an outer bound.  The headline numbers were reproduced twice
with independent code (§9).  Six things had to be corrected, and are corrected here:

1. **The ends of the free-energy intervals were not *proven* outer bounds** (both referees, independently,
   and this division's own re-reading).  The inequality was right; the numerical step that evaluates it
   rested on an unproven assumption.  No failure was observed in 2 602 + 432 checks, but a certificate may
   not rest on that.  Repaired by Lemma F (§5) and a new routine; the Phase II numbers move by less than
   `4·10⁻⁵` in the unsafe direction (§5.4).
2. **Theorem M1 used two hypotheses that its statement did not contain** (referee A): validation counts
   fixed before the validation draws, and weights built with the proportions of the draws that enter the
   product.  Without either the bound is false (exact counterexamples).  Restated in §2.
3. **Remark 3 of the Phase II note was false** for the lower envelope (referee A).  Corrected in §2.4; with
   Theorem M1″ the lower envelope is no longer needed for an upper bound.
4. **Proposition M3 was overstated** (referee A): its headline is not a theorem, and one of its
   "consequences" is false.  Restated in §8.
5. **The heuristic "a supremum, not a variance"** of §4 of the Phase II note is half right (referee A):
   the supremum term is a provable floor, and a variance term is missing.  §6.
6. **The Phase II comparison flattered the certificate**: its target-only comparator was not the strongest
   one (this division, and Division 9 independently).  Against the Clopper–Pearson bound the advantage is
   ×1.5–2.1 and ×13–51, not ×3–8 and ×55–220.  Reported in `REPORT.md`.

**What is new** (each with a proof below): Theorem M1″, which needs only the *upper* envelope *on the event*
(found by Division 9 as its Proposition E5 for a sampled target without an energy envelope; extended here
to the envelope class and to observables bounded below); Theorem M1′ for a target that no state samples
(umbrella-sampling data); Lemma F, the proven floor behind the interval ends; a corollary for a sampler
confined to a region; and Proposition B, the bound `B` for biases in a collective variable.

**Status of every statement.**  "Checked" means re-derived by the named examiner; "tested" names the
numerical evidence.

| statement | proof | checked by | tested |
|---|---|---|---|
| Lemma 0 (the class bound is a root) | §1, 6 lines | referee A (row 1) | single-state case, exact |
| Theorem M1 (corrected) | §2 | referee A (A/B with the repairs adopted here), Division 9 and its referee | exact enumeration: 23 scenarios + 300 random configurations, never above `α_f + δ`; 893 + 3 800 + about 47 000 simulated certificates on independent draws without a wrong value (§9) |
| Theorem M1″ (one-sided) | §3 | **this division only** for the class version; Division 9's referee for the special case `λ = υ = 1` | experiment H: 4 800 paired certificates, none wrong; Division 9: 3 600, none wrong |
| Theorem M1′ (unsampled target) | §4 | **this division only** | none with a ground truth (experiment E has none): **untested** |
| Corollary R (confined sampler) | §4.3 | **this division only** | experiment D2 / IIDR (the unfavourable half: wrong in 99.5 %) |
| Theorem R (region) | §5.1 | referee A; Division 9 (its Theorem B1, machine-checked for finite support) | exact: largest miss probability `0.21 α` |
| Lemma F (floor) and inequality (∗) | §5.2 | **this division only**; referee A and referee B each give a different, independently valid repair | 434 ends against boundary points of the region: no violation; against the Phase II routine: never looser |
| Proposition B | §6 | **this division only** | used in experiment E |
| Proposition M2 | Phase II note §5 | referee A (A); Division 9 (its T11) | 5 945 cases, all sign patterns |
| Proposition M3 (restated) | §8 | referee A | exact |

Three of the new statements have been checked by nobody but their author.  They are short, but they are
unrefereed.

## 1. Setting

`X` is the configuration space with a reference measure `μ`.  State `j` has an unnormalised density
`q_j ≥ 0`, known pointwise, with `Z_j = ∫q_j dμ ∈ (0, ∞)` unknown; `p_j = q_j/Z_j`, `f*_j = −ln Z_j`.

*The class.*  For the target state `k` and constants `0 < λ ≤ 1 ≤ υ` (an energy error of at most `ε` is
`λ = e^{−ε}`, `υ = e^{ε}`; `Γ = υ/λ`), `𝒫` is the set of probability densities proportional to `w·q_k` with
`λ ≤ w ≤ υ` measurable.  For a bounded measurable observable `s`, `V⁺ = sup_{p∈𝒫} E_p s` and

    ψ_τ(x) = υ (s(x) − τ)₊ − λ (τ − s(x))₊ ,        Ψ_k(τ) = ∫ q_k ψ_τ dμ .

(Measured averages enter the Phase II theory through a multiplier `η`; then `s` is replaced by
`f − η·φ + h_R(η)` and everything below is unchanged.  They are not used in Phase III.)

**Lemma 0.**  `Ψ_k` is continuous and strictly decreasing, `V⁺` is its unique root, and `Ψ_k(τ) ≤ 0` implies
`V⁺ ≤ τ`.  For an event, `s = 1_A`: `V⁺ = υP/(υP + λ(1 − P))`, `P = P_k(A)`.

*Proof.*  `d/dτ Ψ_k = −∫q_k(υ1_{s>τ} + λ1_{s<τ}) < 0`.  For `p ∝ w q_k` in the class,
`w(s − τ) ≤ ψ_τ` pointwise, so `(E_p s − τ)∫w q_k ≤ Ψ_k(τ)`: if `Ψ_k(τ) ≤ 0` then `E_p s ≤ τ` for all `p`.
`Ψ_k` is positive below `inf s` and negative above `sup s`, so it has a root `τ*`; the weight `w = υ` on
`{s > τ*}`, `λ` elsewhere gives `E_p s − τ* = Ψ_k(τ*)/∫wq_k = 0`.  For `s = 1_A`,
`Ψ_k/Z_k = υ(1−τ)P − λτ(1−P)`.  ∎

*Sampling.*  `S` is the set of pooled states, `n_j ≥ 1` the number of **validation** draws of state `j ∈ S`,
`N = Σ_{j∈S} n_j`, `s_j = n_j/N`, `m = Σ_{j∈S} s_j p_j` the sampling mixture.  Hypotheses, named for later
reference:

* **(H1) independence.**  The validation draws `x_{j,i}`, `j ∈ S`, `i ≤ n_j`, are mutually independent, and
  `x_{j,i}` has the law `p_j` exactly.
* **(H2) pilot.**  The pool `S`, the counts `n_j`, the bets, the number `B`, the lower end `τ_lo` and the
  reference point `f′` of the region are fixed before the validation draws, or are functions of data
  independent of them.  In particular **the counts may depend on a pilot but not on the validation draws**,
  and the split into pilot and validation part does not depend on the values of the draws.
* **(H3) proportions.**  Every weight below (`W⁰`, `ω_j`, `π_j`) is computed with the proportions `s_j` **of
  the draws that enter the product** (respectively the region).
* **(H4) exact evaluation.**  The `q_j` are evaluated exactly at the draws; suprema over `X` are suprema.
* **(H5) intervals.**  `[a_j, b_j] ⊂ [−∞, ∞]`, `j ∈ S`, are random intervals for differences of
  `h_j = f*_j − f⁰_j` that hold jointly with probability at least `1 − α_f`.  They may be functions of the
  same validation draws.

(H2) for the counts and (H3) are the two hypotheses that the Phase II statement omitted (referee A, F2).
Without (H3): exact probability of a wrong value 0.62 and 0.79 at `δ = 0.05`.  Without the counts being
fixed: 0.1946 against `δ = 0.1880` in a two-branch scheme — small, but the bound is false, and "run each
window until it looks converged" is exactly such a scheme.  Our experiments satisfy both (the code was
checked for it by referee B, its finding F6.3), with one exception that was caught and corrected before any
result existed: the first version of the public-data replay took the thinning stride from the whole series.

## 2. Theorem M1, as corrected

Target `k ∈ S`.  With a centre `f⁰` (any numbers; in practice a fit) put, where `m > 0`,

    W_k = p_k/m = W⁰·ρ,   W⁰ = e^{f⁰_k}q_k / Σ_{j∈S} s_j e^{f⁰_j} q_j,   ρ = 1/Σ_{j∈S} ω_j e^{h_j − h_k},
    ω_j = s_j e^{f⁰_j} q_j / Σ_{r∈S} s_r e^{f⁰_r} q_r .

If `a_j ≤ h_j − h_k ≤ b_j` for all `j ∈ S` (`a_k = b_k = 0`), then
`ρ_lo := 1/Σ_j ω_j e^{b_j} ≤ ρ ≤ ρ_hi := 1/Σ_j ω_j e^{a_j}` pointwise (conventions `e^{−∞} = 0`, and a term with
`ω_j = 0` is zero), and `W⁰ρ_hi ≤ 1/s_k`.  Put `L = λW⁰ρ_lo`, `U = υW⁰ρ_hi` and

    z_τ = W_k ψ_τ ,        z̄_τ = U (s − τ)₊ − L (τ − s)₊ .

**Theorem M1.**  Assume (H1)–(H5) with the intervals of (H5) for `h_j − h_k`, bets `λ_r ∈ [0, 1/B]`,
`r = 1…R`, and `τ_lo ≤ τ_hi`.  The procedure: **abstain** if `sup_{x∈X} U(x)(s(x) − τ_lo)₊ > B`; otherwise
return the smallest `τ̂ ∈ [τ_lo, τ_hi]` with `mean_r Π_n (1 − λ_r z̄_{τ̂}(x_n)) ≥ 1/δ` (product over the
validation draws), or nothing if there is none.  Then

    P( a value is returned and τ̂ < V⁺ )  ≤  α_f + δ .

*Proof.*  Condition on the pilot.  Let `G` be the event that the intervals hold, `τ° = V⁺`.  If `τ° < τ_lo`,
every returned value exceeds `τ°`.  Otherwise `Ψ_k(τ°) = 0` (Lemma 0).

(a) *Identity.*  `Σ_n E z_τ(x_n) = Σ_j n_j∫p_j W_k ψ_τ = N∫m·(p_k/m)·ψ_τ = N Ψ_k(τ)/Z_k`; this uses (H3) and
`m > 0` wherever `p_k > 0` (`k ∈ S`).

(b) *Enclosure.*  On `G`: `L ≤ λW_k` and `υW_k ≤ U`, hence `z_τ ≤ z̄_τ` pointwise for every `τ`.

(c) Two cases, decided by the model and the pilot alone.  *Case 1:* `sup_x υW_k(s − τ_lo)₊ > B`.  Then on
`G` the supremum of the abstention rule exceeds `B` and nothing is returned; a value can be returned only
on `G^c`, which has probability at most `α_f`.  *Case 2:* `sup_x υW_k(s − τ_lo)₊ ≤ B`.  Then
`z_{τ°} ≤ υW_k(s − τ_lo)₊ ≤ B` everywhere, so every factor of
`𝒲 := mean_r Π_n(1 − λ_r z_{τ°}(x_n))` is non-negative, and by (H1) and the fixed counts of (H2)

    E 𝒲 = mean_r Π_j (1 − λ_r e_j)^{n_j} ≤ mean_r (1 − λ_r Σ_j s_j e_j)^N = mean_r (1 − λ_r Ψ_k(τ°)/Z_k)^N = 1 ,

`e_j = E_{p_j} z_{τ°}`, by the weighted inequality between the geometric and the arithmetic mean and (a).
Markov: `P(𝒲 ≥ 1/δ) ≤ δ`.  On `G` without abstention the computed factors `1 − λ_r z̄_τ(x_n)` are
non-negative (`z̄_τ ≤ U(s − τ_lo)₊ ≤ B`), at most `1 − λ_r z_τ(x_n)` by (b), and non-decreasing in `τ`.  So a
returned `τ̂ < τ°` implies that the computed mean at `τ°` is at least `1/δ`, hence `𝒲 ≥ 1/δ`.

Both cases: `P(returned, τ̂ < V⁺) ≤ P(G^c) + δ ≤ α_f + δ`.  ∎

### 2.1 What the proof uses, and what it does not (referee A, m4, m6, m8)

* The intervals may come from the same validation draws as the product: the comparison variable `𝒲` is
  built from the true weights and the pilot only, and the data-dependent envelope enters through the
  pointwise inequality (b).  Confirmed exactly in every scenario of referee A, and by Division 9.
* `τ̂` is chosen from the data without any multiplicity: monotonicity reduces every `τ` to the one level `τ°`.
* The centre `f⁰` and `τ_lo` **may** be chosen on the validation draws (they re-parametrise a valid region
  and decide where a search starts).  The reference point `f′` of the region, the bets, `B` and the pool
  may **not**.
* **The guarantee is joint, not conditional.**  It bounds `P(returned and wrong)`.  The error rate *among
  returned values* is bounded only by `(α_f + δ)/P(returned)`; referee A constructed an example in which a
  value is returned with probability 0.0047 and every returned value is wrong.  **Abstaining and then
  repeating with another `B`, other bets or more draws is not covered.**
* For `B`, the proof uses two different things: a bound on the *true* `z_{τ°}` over the whole space (Case 2)
  and a bound on the *computed* `z̄` at the sampled points.  The abstention rule over the whole space gives
  both on `G`.  A `B` taken from the draws gives neither: exact probability of a wrong value 0.21–0.29 at
  `δ = 0.05`.

### 2.2 Levels, pools, envelopes (unchanged remarks, checked by referee A)

Sub-mixtures: the theorem holds for the pool of any subset of the sampled states that contains `k`, with
the proportions of that subset; the intervals may come from all states; the pilot may choose the subset.
The levels `α_f` and `δ` add without any independence.  The effective envelope ratio at `x` is
`Γρ_hi(x)/ρ_lo(x)`.

### 2.3 Remark 3 of the Phase II note, corrected

Phase II said that where the target dominates the mixture both `ρ_lo` and `ρ_hi` are close to one however
wide the intervals.  True for `ρ_hi` (`ρ_hi ≤ 1/ω_k` for any intervals, even unbounded).  **False for
`ρ_lo`**: `ρ_lo ≥ 1/(1 + (1 − ω_k)(e^{max_j b_j} − 1))`, which is close to one only when
`(1 − ω_k)e^{max_j b_j} ≪ 1` (referee A: `ω_k = 0.99` and intervals of `±5` give `ρ_lo = 0.40`).  The lower
envelope carries the bulk of the sample in an upper certificate, so in Theorem M1 the bulk is *not* protected
against wide intervals.  Theorem M1″ removes the lower envelope from upper bounds altogether.

## 3. Theorem M1″: an upper bound needs only the upper envelope, and only where the observable is positive

*Origin.*  Division 9's Proposition E5 (post hoc in its Phase III): for an event, a sampled target and no
energy envelope, the summand `W_k1_A − τ` may replace `W_k(1_A − τ)`, because `W_k` has mean one under the
mixture.  Its proof was checked line by line here and is correct.  The statement below extends it to the
class `𝒫` and to any observable bounded below, which Division 9 lists as not worked out.

Let `c ≤ inf_x s(x)` be a known lower bound of the observable (`c = 0` for an event) and `τ_lo ≥ c`.  Since
`ψ_τ = (υ − λ)(s − τ)₊ + λ(s − τ)`, put

    g_τ = (υ − λ)(s − τ)₊ + λ(s − c)  ≥ 0 ,       z″_τ = W_k g_τ − λ(τ − c) ,       z̄″_τ = U⁰ g_τ − λ(τ − c) ,

with `U⁰ = W⁰ρ_hi` (the upper envelope of `W_k` itself, without `υ`).  For an event with `c = 0`:
`z̄″_τ = U⁰·1_A·(υ − (υ − λ)τ) − λτ`, and for `λ = υ = 1` it is `U⁰1_A − τ`.

**Theorem M1″.**  Assume (H1)–(H5) as in Theorem M1, with only the lower ends `a_j` of the intervals needed.
The procedure: abstain if `sup_{x∈X} U⁰(x) g_{τ_lo}(x) > B`; otherwise return the smallest
`τ̂ ∈ [τ_lo, τ_hi]` with `mean_r Π_n(1 − λ_r z̄″_{τ̂}(x_n)) ≥ 1/δ`.  Then
`P(a value is returned and τ̂ < V⁺) ≤ α_f + δ`.  **The envelope enters only through `U⁰` at draws with
`s > c`** — for an event, only at the draws that fall in the event.

*Proof.*  (a″) `Σ_n E W_k(x_n) = N∫m·(p_k/m) = N`, because `k ∈ S` and (H3).  Hence
`Σ_n E z″_τ(x_n) = N(E_{p_k} g_τ − λ(τ − c)) = N((υ−λ)E_{p_k}(s−τ)₊ + λ(E_{p_k}s − τ)) = NΨ_k(τ)/Z_k`: the same mean
as the summand of Theorem M1.  (b″) On `G`, `W_k ≤ U⁰` and `g_τ ≥ 0`, so `z″_τ ≤ z̄″_τ`.  (c″) `g_τ` is
non-increasing in `τ` and `−λ(τ − c) ≤ 0` for `τ ≥ τ_lo ≥ c`, so `z̄″_τ ≤ U⁰g_{τ_lo}` and `z″_τ ≤ W_k g_{τ_lo}`
for `τ ≥ τ_lo`; the factors `1 − λ_r z̄″_τ` are non-decreasing in `τ`.  The proof of Theorem M1 now applies
verbatim with `z″`, `z̄″` and `sup_x W_k g_{τ_lo}` in the two cases.  ∎

*Remarks.*
1. The two summands differ by `z_τ − z″_τ = −λ(τ − c)(W_k − 1)`, a term of mean zero: Theorem M1 carries a
   control variate whose coefficient needs the lower envelope everywhere.  Neither summand dominates the
   other as a test.  For a rare event the one-sided summand is better even with exact free energies
   (experiment H: the oracle's logarithmic excess falls by 23–28 % on the ladder); for an event of
   probability 0.27 the summand of Theorem M1 is slightly better with exact free energies and the two are
   equal within 1 % when certified.
2. The declared bound and the abstention rule are those of Theorem M1 for an event (`B ≥ υ sup_A U⁰`), so
   the two procedures can share pilot, intervals, `B` and bets (as experiment H does).  Taking the smaller
   of the two certified values would need the level `δ` twice; the pilot may choose between them.
3. *Lower bounds* (not implemented, not tested).  The same identity gives for the lower end `V⁻` of an
   event the summand `L⁰1_A(λ + (υ − λ)τ) − υτ` with `L⁰ = W⁰ρ_lo`: only the *lower* envelope on the event,
   and no supremum `B` at all, since the summand is bounded below by `−υτ`.

## 4. Theorem M1′: a target that no state samples

Umbrella sampling usually has no unbiased window: the target `k ∉ S`, with `q_k` known pointwise
(`q_j = q_k e^{−b_j}`).  Its free energy relative to the sampled states is not constrained by the label
likelihood, so `W_k = p_k/m` is not enclosed by the intervals.  The certificate needs only the *sign* of
`Ψ_k`, and that survives an unknown positive factor.

Choose a reference state `r ∈ S` (the pilot may choose it) and a constant `c₀ > 0`, and put, where `m > 0`,

    W̃⁰ = c₀ q_k / Σ_{j∈S} s_j e^{f⁰_j} q_j ,     ρ = 1/Σ_{j∈S} ω_j e^{h_j − h_r} ,     W̃ := W̃⁰ρ = c₀e^{h_r}·q_k/m ,

`ω_j` as in §2.  With intervals `a_j ≤ h_j − h_r ≤ b_j` (`a_r = b_r = 0`): `ρ_lo ≤ ρ ≤ ρ_hi`,
`L = λW̃⁰ρ_lo`, `U = υW̃⁰ρ_hi`, `z_τ = W̃ψ_τ`, `z̄_τ = U(s − τ)₊ − L(τ − s)₊`.

**Theorem M1′.**  Assume (H1)–(H5) with the intervals of (H5) for `h_j − h_r`, and the **coverage
condition**: `m > 0` `μ`-almost everywhere on `{q_k (s − τ_lo)₊ > 0}`.  Then the procedure of Theorem M1
with these `L`, `U` satisfies `P(a value is returned and τ̂ < V⁺) ≤ α_f + δ`.

*Proof.*  `m = Σ_j s_j e^{f⁰_j}q_j e^{h_j} = (Σ_j s_j e^{f⁰_j}q_j)·e^{h_r}/ρ`, which gives `W̃ = C q_k/m` with
`C = c₀e^{h_r} > 0`, a constant given the pilot.  For `τ ≥ τ_lo`,

    Σ_n E z_τ(x_n) = N C ∫_{m>0} q_k ψ_τ dμ ≥ N C Ψ_k(τ) ,

because on `{m = 0}` the coverage condition leaves only the non-positive part `−λq_k(τ − s)₊` of the
integrand.  At `τ° = V⁺ ≥ τ_lo` the sum is therefore non-negative, the factors `1 − λ_r e_j` lie in `[0, ∞)`
with `Σ_j s_j(1 − λ_r e_j) ≤ 1`, and the inequality of the means gives `E 𝒲 ≤ 1` as before.  The enclosure
(b) and the two cases are unchanged.  ∎

### 4.1 Remarks

1. With `k ∈ S` and `r = k` this is Theorem M1.  Unlike Theorem M1, a part of the *bulk* that the mixture
   does not cover makes the bound conservative instead of void.
2. **The one-sided form is not available here.**  Theorem M1″ rests on `E_m W_k = 1`, which needs the
   normalisation of the target relative to the sampled states — exactly what an unsampled target lacks.
   Both envelopes are needed, and the lower one is not protected against wide intervals (§2.3).  A campaign
   designed for the certificate should therefore *sample the target itself* (`PROPOSAL.md`).
3. The reference `r` matters: the certified value involves the widths of the differences between the
   states that carry the event and `r`, and between the states that carry the bulk and `r`.  A reference
   among the states that carry the bulk (or the event) avoids paying both.
4. **Untested against a ground truth.**  The only data on which Theorem M1′ was run (experiment E) have
   none.  Its proof has been read by nobody but its author.

### 4.2 The confined sampler (missed region)

**Corollary R.**  Let `R ⊂ X` be measurable with `P_j(R) > 0`, and suppose the draws of **every** pooled
state `j` are independent draws of `p_j(·|R)`.  Then the procedures of Theorems M1, M1′ and M1″, run with
the unrestricted densities `q_j`, are valid procedures for the model `{q_j1_R}`: their statements hold with
`V⁺` replaced by the class bound `V⁺_R` of the restricted target `p_k(·|R)`.  Consequently, for an event
`A` and `Γ = 1`: with probability at least `1 − α_f − δ` a returned value satisfies

    τ̂ ≥ P_k(A | R) ,   hence   P_k(A) ≤ τ̂ + P_k(R^c) ,   and   P_k(A) ≤ τ̂   if   A ⊂ R .

*Proof.*  At points of `R` the densities `q_j` and `q_j1_R` coincide, so every quantity computed at the
draws is that of the restricted model, whose free energies `−ln∫_R q_j` the region covers; the supremum of
the abstention rule over `X` is at least the supremum over `R`, so the rule is at least as strict as the
restricted model requires.  `P_k(A) = P_k(A∩R) + P_k(A∖R) ≤ P_k(A|R) + P_k(R^c)`, and `P_k(A) ≤ P_k(A|R)` if
`A ⊂ R`.  ∎

So an upper bound for an event **inside** the sampled region errs on the safe side (by the factor
`1/P_k(R)`), and for an event that reaches **outside** it nothing is certified: the allowance `P_k(R^c)` is
an input that no sample can estimate.  Experiment D2 shows the unfavourable half at full strength: with the
target confined to the left well, every method — the certificate included — returned a wrong upper bound
for the right well in 96–100 % of the runs, without abstaining.

When only *some* states are confined (as in D2, where the windows were sampled correctly), the label
likelihood is misspecified and **no theorem applies**; the measured behaviour was the same (D2 against its
independent-draw control IIDR).

## 5. The free-energy region and its proven ends

### 5.1 The region (Theorem B1 of Division 9; re-derived by us in Phase II and by referee A)

For draws with labels `y_n` (the state each came from), `π_j(f; x) = s_j e^{f_j}q_j(x)/Σ_r s_r e^{f_r}q_r(x)` and

    ℓ(f) = −(1/N) Σ_n ln π_{y_n}(f; x_n) = (1/N) Σ_n ln Σ_j s_j e^{f_j} q_j(x_n) − s·f + const .

**Theorem R.**  Under (H1), (H2) for the counts and for `f′`, and (H3): the region
`C_α = {f : ℓ(f) < ℓ(f′) + ln(1/α)/N}` contains `f*` with probability at least `1 − α`.

*Proof.*  `T = Π_n π_{y_n}(f′; x_n)/π_{y_n}(f*; x_n) = e^{N(ℓ(f*) − ℓ(f′))}`.  `E T = Π_j b_j^{n_j}` with
`b_j = E_{p_j}[π_j(f′)/π_j(f*)]`, and since `π_j(f*; x) = s_jp_j(x)/m(x)`,
`Σ_j s_j b_j ≤ ∫m Σ_j π_j(f′; x) dμ = 1`.  The inequality of the means gives `E T ≤ 1`; Markov.  ∎

`C_α` is open, convex and invariant under `f ↦ f + c·1`; a difference `f_j − f_k` has a supremum on it that
is not attained and **can be infinite** (when the sample does not connect the two states).  The region is
conservative: referee A's largest exact miss probability was `0.21α`.  With the reference point fitted on
the *same* draws the coverage is lost as the number of states grows (referee A: `1.18α`–`1.51α` at five
states), which is why the pilot is needed.

### 5.2 The ends: inequality (∗) and Lemma F

For a contrast `c` with `c·1 = 0`, any `θ > 0`, any point `y`, and any number `D ≥ 0` with
`inf_f [ℓ(f) − θc·f] ≥ ℓ(y) − θc·y − D`:

    sup_{f∈C_α} c·f  ≤  c·y + ( κ − ℓ(y) + D )/θ ,        κ = ℓ(f′) + ln(1/α)/N .                  (∗)

*Proof.*  For `f ∈ C_α`: `ℓ(f) − θc·f ≥ ℓ(y) − θc·y − D`, so `θc·f ≤ ℓ(f) − ℓ(y) + θc·y + D < κ − ℓ(y) + θc·y + D`.  ∎

Phase II used (∗) with `D` taken from an assumption that was never proved — that the minimiser lies
within a fixed distance of the point where the solver stops, and that the Newton decrement bounds the
remaining decrease.  Both referees identified this (their findings F1), referee A from the description and
referee B from the code.  The following lemma supplies `D`.

**Lemma F.**  Let `g(f) = ℓ(f) − d·f` with `d·1 = 0`, let `y` be any point, fix a coordinate `i₀`, and let
`G = Σ_{i≠i₀} |∂_i g(y)|` and `Λ` the smallest eigenvalue of the Hessian of `ℓ` at `y` with row and column `i₀`
removed.  If `2G < Λ`, then

    inf_f g(f)  ≥  g(y) − D_F ,      D_F = G r* − (Λ/2)(e^{−r*} + r* − 1) ,      r* = −ln(1 − 2G/Λ) .

(`D_F ≈ G²/Λ` for small `G`: the deficit is of second order in the residual gradient.)

*Proof.*  (i) *A third-derivative bound.*  For one draw, `t ↦ ln Σ_j s_j e^{f_j + te_j}q_j(x_n)` is the cumulant
generating function of `e_J`, `J` distributed as `π(f; x_n)`; its second derivative is a variance and its
third a third central moment, and `|e_J − E e_J| ≤ osc(e) := max_j e_j − min_j e_j`.  So `φ(t) = g(y + te)`
satisfies `|φ‴| ≤ r φ″` with `r = osc(e)`.  (ii) Then `(φ″e^{rt})′ ≥ 0`, so `φ″(t) ≥ φ″(0)e^{−rt}` for `t ≥ 0`, and
integrating twice, `φ(1) ≥ φ(0) + φ′(0) + φ″(0)(e^{−r} + r − 1)/r²`.  (iii) `g` is invariant under
`f ↦ f + c·1`, so every point is `y + e` with `e_{i₀} = 0` up to a constant.  Then `|e_i| ≤ r`, so
`φ′(0) ≥ −Gr`; and `φ″(0) = e′(∇²ℓ)e ≥ Λ‖e‖² ≥ Λr²/2`, because the two components that realise the
oscillation, one of which may be `e_{i₀} = 0`, have squares summing to at least `r²/2`.  Hence
`g(y + e) ≥ g(y) − Gr + (Λ/2)(e^{−r} + r − 1) =: g(y) + h(r)`.  (iv) `h` is convex with `h(0) = 0` and
`h′(r) = −G + (Λ/2)(1 − e^{−r})`, minimal at `r*` when `2G < Λ`.  ∎

Lemma F needs no information about where the minimiser is and no a-priori bound on the region.  The two
referees each proposed a different repair, both valid as far as we checked: referee A a tangent-plane
bound closed by a self-bounding estimate of the region's diameter; referee B a Fenchel-dual bound from an
exactly feasible dual point.  Three independent proofs of the same number is the evidence that the
inequality was never the problem.

### 5.3 The routine

`src/metricchain_eng/certinf/lrregion.py`.  For each end: the tilted minimiser `y(θ)` of `ℓ − θc·f` is
followed by Newton iterations from the fit; `θ` is found by a one-dimensional root search for
`ℓ(y(θ)) = κ` (bracketing, then regula falsi), parametrised so that the tilted target `s + θc` stays
positive; at each point the iterate is polished until the gradient stops shrinking and (∗) is evaluated
with `D = D_F`.  The reported end is the smallest value of (∗) found.  **Only (∗) and Lemma F are needed
for validity**; the search decides tightness only, and an end is reported only at a point where `2G < Λ`
was verified (otherwise the end is `∞`).  The Phase II routine searched a fixed grid of 41 multipliers
within a factor `e^{±2.5}` of a quadratic guess and rejected fits farther than 40 from the reference, which
made it loose or infinite on small or weakly overlapping samples (referee B, F2: 75 of 206 finite ends
more than one unit too wide, 70 of 276 infinite where a finite end exists).

**What is not proven.**  The evaluation in floating point: `ℓ`, its gradient, the eigenvalue and the final
sum are computed in double precision with explicit margins, without directed rounding or interval
arithmetic.  The same holds for the product test and the envelopes.

### 5.4 Evidence

* 434 ends on 60 random problems (2–7 states, 5 to 5 000 draws per state, weak overlap included), each
  compared with 150 points on the boundary of the region: no violation, no infinite end; the gap between
  the reported end and the largest value found at a point of the region is at most `2.9·10⁻⁴`.
* Against the Phase II routine on the same inputs: never looser; tighter by up to 0.78; 3–6 times faster.
* On draws of the Phase II protocol the two agree to `5·10⁻⁶` at `N = 4·10⁴`; at `2·10⁵` the Phase II ends are
  wider by up to `1.2·10⁻³` here and up to 0.016 in experiment F (the conservative slack of the Phase II
  repair).  Referee B measured the same with its own reference (0.014).
* **Does any Phase II number depend on the unproven step?**  In experiment F (the proven floor evaluated
  at the Phase II solver's own stopping points, 300 runs) the proven ends lie *outside* the Phase II ends
  by at most `3.1·10⁻⁵` (at `N = 4 000`) and `5·10⁻⁶` or less elsewhere — the cost of a floor evaluated at a
  point that is not fully converged.  With the new routine, which polishes the iterate, **every proven end
  lies inside the Phase II end** (experiment F2, post hoc: 420 runs on the ladders of experiments A and B,
  ten to twelve ends each; the Phase II end is farther out by at least `2·10⁻⁸` and at most 0.016).  So on
  these draws every Phase II end was itself beyond a proven outer bound, and the certificates computed from
  them were valid.  With the proven ends the certified values are unchanged at `N ≤ 4·10⁴` (ratios within
  `5·10⁻⁴` of one) and up to 1.5 % smaller at `2·10⁵`.  The registered prediction PF1 ("differ by less than
  `10⁻⁶`") is nevertheless **refuted as written**: the two differ by up to 0.016, in the safe direction.
* Against referee B's reference implementation, whose ends are proven by a different argument
  (`experiments/eng/phase3/check_lrregion.py`): on 70 ends the new routine is never above the referee's
  proven end, at most `8·10⁻⁷` below it, and never below the largest value the referee attained inside the
  region.  On 604 ends of 90 random problems: no violation against boundary points, no infinite end,
  never looser than the Phase II routine (which is up to 0.39 wider).

## 6. The bound `B`

**What `B` must bound** is stated in §2.1.  **Proposition B (biases in a collective variable).**  Suppose
all density ratios `q_j/q_k`, `j ∈ S`, are functions of a collective variable `ξ: X → Ξ`, and the observable
is a function of `ξ`.  Then `W⁰`, `ω_j`, `ρ_lo`, `ρ_hi`, `U`, `L` and the supremum of the abstention rule are
functions of `ξ` alone: the supremum over the configuration space is a supremum over `Ξ` of a function
that is known in closed form once the pilot and the intervals are.  If `Ξ` is an interval or a circle
and the biases `b_j = −ln(q_j/q_k)` are Lipschitz in `ξ` with constants `Λ_j`, then `ln U` is Lipschitz with
constant `max_j Λ_j` (a log-sum-exp of Lipschitz functions), so the supremum over an event is at most the
maximum over a grid of spacing `δ` times `exp(max_j Λ_j·δ/2)`.  Always `W⁰ρ_hi ≤ 1/s_k` when `k ∈ S`.  ∎

So for umbrella sampling in one or two collective variables `B` is not an obstacle (experiment E uses a
grid of 0.01° with the Lipschitz factor).  **For states whose density ratios depend on energies**
(alchemical ladders, temperatures) no such bound exists without an additional assumption, and the
certificate cannot be used as it stands.  Division 9 states the same limitation.

**The sample size heuristic of the Phase II note** (§4 there), corrected after referee A (m4): every returned
value satisfies `τ̂ − min s ≥ B ln(1/δ)/Σ_n L(x_n)`, so the supremum term is a *provable floor*; but when the
best bet is below its cap the excess is governed by a second moment,
`N_v ≈ 2 ln(1/δ) E_m[U²1_A]/(κp_k(A))²` for a certified value `(1 + κ)p_k(A)`.  The requirement is the larger
of the two.  "A supremum, not a variance" should read "a supremum in addition to a variance".

## 7. Dependence: what is covered and what is not

| situation | covered? | evidence |
|---|---|---|
| intervals and product test on the same validation draws | **yes** (union bound) | exact, all scenarios of referee A; Division 9 |
| `τ̂` chosen from the data | **yes** (monotonicity) | exact |
| pilot draws reused in the certificate | **no** for the reference point `f′`, the bets, `B`, the pool; yes for `f⁰`, `τ_lo` | exact: with `f′` from the same draws the region misses in up to `1.51α` at five states |
| counts that depend on the validation draws | **no** | exact counterexample (§1) |
| weights with proportions other than those of the draws used | **no** | exact: 0.62, 0.79 at `δ = 0.05` |
| a duplicated draw (extreme correlation) | **no** | exact: `√δ = 0.53` instead of `δ = 0.28` |
| draws thinned to spacing `g` from a stationary `β`-mixing chain | **yes, at level `α_f + δ + Σ_k(n_k − 1)β_k(g)`** (Division 9's Proposition E4(a), by coupling to independent draws); the mixing coefficients are an assumption about the sampler that no trajectory can bound | Division 9: 0 violations in 800, at 1.4–3.2 times the bound obtained with thinning by the estimated inefficiency |
| draws thinned by the *estimated* inefficiency | **no theorem** | experiment D: behaves like independent draws with the retained counts; no wrong bound in 400 |
| every step of a chain used | **no theorem**; survived in experiment D by an accident of the construction | experiment D and its post hoc arms; `REPORT.md` §4 |
| a state confined to a region | Corollary R if all states are confined to the same region; otherwise no theorem | experiment D2 |
| abstention followed by a retry | **no** | referee A, m6 |

## 8. Propositions M2 and M3

**Proposition M2** (an energy error shared by two states moves their free-energy difference by at most
`ln(1 + (e^{2ε} − 1)·TV)`) is **unchanged**; referee A verdict A on the bound, its sharpness and the
corollary, with three points of wording: the extremes are on a *super*-level set of the ratio; the
corollary from samples needs draws of the *model* laws and only a one-sided level; and the sentence "the
sum `ε_i + ε_j` is attained when the states do not overlap" is right only for a shared error — with
unrelated errors it is attained for any overlap.

**Proposition M3, restated.**  Let `g = ψ_τ`, so `Ψ_k = ∫q_k g`.
(i) If `q > 0` wherever `q_k g ≠ 0`, the sign of `Ψ_k` is that of `E_q[(q_k/q)g]`, whatever the normalisers.
(ii) If each state `j ∈ J` has `q_j > 0` wherever `q_k g > 0` and `Y_j = (q_k/q_j)g ≤ B_j`, the product
`Π_jΠ_{n∈j}(1 − λ_jY_j(x_n))` with fixed bets is a valid test of `Ψ_k ≥ 0`.  (The support condition is needed
only on the positive part; a state that misses part of `{g < 0}` makes the test conservative, one that
misses part of `{g > 0}` makes it invalid: exact rejection probability 1.000.)
(iii) For **one product with fixed bets** the expected logarithm `Σ_j n_jG_j(λ_j)` is linear in the
allocation, so *for that statistic, at equal cost per draw*, no allocation beats the best single state.

**Withdrawn or corrected:**
* The headline "without free energies, states cannot cooperate" is **not a theorem**; nothing is proved
  impossible.  What is true beyond (iii): when the supports are complementary and disjoint, the sign of
  `Ψ_k` depends on `Z_j/Z_k`, which the data do not identify.
* (iii) is **false for the mean over several bets** that Theorem M1 actually uses, at finite `N`: referee A
  exhibits a mixed allocation with expected log-wealth 1.493 against 1.428 and 1.411 for the single states.
  Asymptotically it is right again.
* "A window that only visits the event … is best given the bet zero" is **false** for any window that
  satisfies the support condition: its best bet is positive whenever the test has something to find
  (referee A: a window with 95 % of its mass on the event has a larger growth rate than the target).

## 9. The implementation: the Phase II defect, its repair, and what Phase III changed

**Independent reproduction of the headline numbers** (pooled certificate, event `barrier`; median of
certified/exact):

| model, `N` | Phase II (published) | referee B (own code, own seeds) | Division 9 (own code) | Phase III experiment A (new seeds) |
|---|---|---|---|---|
| R10, `4·10⁴` | 1.44 | 1.443 | 1.48 | 1.456 |
| R10, `2·10⁵` | 1.19 | 1.177 | 1.18 | 1.189 |
| R14, `4·10⁴` | 1.57 | 1.567 | 1.57 | 1.552 |
| R14, `2·10⁵` | 1.23 | 1.222 | 1.21 | 1.228 |

No certified value below the exact one in 893 (referee B), 3 800 (Division 9) and about 47 000 certificates
computed on independent draws in Phase III (experiments A, B, B2, C, G, H: about 9 000 independent sets of
draws, each used for several events, envelopes or methods).  Referee B's values at
`2·10⁵` are 0.01–0.02 lower because its intervals do not carry the conservative slack of the Phase II repair.

**The defect of Phase II** (an "upper bound" of `−2.9·10¹³` in the first execution; §8.2 of the Phase II
note).  Referee B's verdict: the pre-repair code is not in the history, so the failure could not be
replayed on the recorded draw (an unguarded rebuild did not fail there); the *mechanism* was reproduced
(lower estimates up to `3.5·10⁴⁵` too high in 129 of 3 044 calls of the unguarded solver); the rejection of
non-descent steps alone removes every failure, the "reach" guard alone does not, and it is the reach guard
that makes ends infinite on hard inputs.  **The diagnosis is plausible but not confirmed; the repair covers
the mechanism; the repaired bound was still not proven.**  The Phase II regression test would not have
caught a subtle recurrence.

**What Phase III changed in the code** (after the registered experiments had finished, so that their
results are those of the Phase II library):

| finding (referee B) | change |
|---|---|
| F1 the bound is not proven; F2 the search is loose | new module `certinf/lrregion.py` (§5.3); the Phase II routine is kept under the name `lr_intervals_phase2` for reproducing the Phase II tables |
| F3 `weight_envelopes` returns NaN (0·∞) where the true value is about `1/s_k` | the envelopes are computed in one step in logarithms |
| F4 the summary of the `--lr` run does not count "void" runs | counted; the superseded log is unaffected in its conclusions, the published run has none |
| F5 `mbar_fit` ignores whether the optimiser converged | a non-converged fit is reported as not finite |
| F6 the rule for `B` differed between the two Phase II runs and was not described | described here: `B = c·υ·max_A W⁰`, `c = 2·exp(2·max_j(−a_j^{pilot}))` from the pilot's own intervals in the second run, `exp(1·…)` in the first; any pilot-measurable number is valid |
| F6.4 the Phase II predictions entered git with the results | acknowledged: for Phase II the order cannot be checked from the repository.  In Phase III the predictions were committed (`4a12a49`) before the code that produced any result |
| regression test too weak | tests of the new routine compare every end with points of the region and with the inner value |

## 10. What remains unverified

* Theorems M1′ and M1″ (class version), Lemma F, Corollary R and Proposition B have been checked by their
  author only.
* Nothing is proved in floating point (§5.3).
* Continuous configuration spaces: every exact check is on a finite space; measurability and essential
  suprema were checked on paper.
* Theorem M1′ has never been run where the answer is known.
* The complete procedure with measured averages (`η ≠ 0`), the lower end `V⁻`, and pools chosen by the
  pilot were exercised less than the upper bound for events.
* Machine-checked: only Division 9's region theorem and its joint e-value, for finite support, by Division
  9.  Nothing of this note is formalised.
