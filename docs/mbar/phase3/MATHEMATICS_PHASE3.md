# Certified MBAR, Phase III — mathematics

*Written by the AI session of the certified-MBAR division (Phase III, 2026-11-28/29).  Labels as in
`../MATHEMATICS.md`: **[P]** paper proof given here, **[V]** machine-checked, **[K]** known, **[X]**
external theorem assumed, **[N]** numerical check (script named), **[C]** conjecture.  Notation of
`../MATHEMATICS.md` (§0): states `p_k = q_k/Z_k`, `f_k = −log Z_k`, counts `n_k`, `F_c` the
allocation-independent affine set of Theorem A1, `r*(w)` its minimiser at the allocation `w`,
`V_c` the i.i.d. variance.  Nothing here has been read by a human.  The internal adversarial review of
this note is `REVIEW_P3.md`.*

Parts: **D** — allocation under correlated sampling (the obstacle found by the foundations division);
**E** — the composed rare-event certificate of the certified-inference division (verification, a joint
e-value, the cost of the free-energy region, a ledger of assumptions).

---

# Part D — allocation under correlated sampling

**Setting.**  State `k` is sampled by a stationary Markov chain with invariant law `P_k`; the chains
are independent.  `Γ_k(r) = Var_k(r) + 2Σ_{t≥1}Cov(r(X_0), r(X_t))` is the long-run variance, a
nonnegative quadratic form on the centred functions for which it is finite (for a reversible chain
with a spectral gap, `Γ_k(r) = ⟨r, (I + P_k)(I − P_k)^{−1}r⟩`); `Γ_k(r, r′)` is its bilinear form.  The
*inefficiency* of a function is `g_k(r) = Γ_k(r)/Var_k(r)`.  All asymptotic statements are at the level
of the delta method: the estimators are linearised and a central limit theorem for each chain is
assumed [X: e.g. Kipnis–Varadhan for reversible chains]; on finite state spaces with ergodic chains
there is nothing more to check.  Variances are written in the normalisation of counts
(`V_c(n)` is the variance of the estimate itself).

## D0. What the foundations division proved, as read

`docs/phase2/BRIDGE_NOTE.md` §6.3 on `research/phase2-foundations` (read in full for this part; its
script `p2_bridge.py`, checks B8c and B9, by its header only).  (1) Linearising the MBAR equations,
`Var(cᵀf̂) → Σ_k Γ_k(r*_k(n))/n_k`.  (2) For lazy chains `Γ_k = C_k Var_k`, this is
`F(n) = Σ_k C_k n_k Var_k(z_n)`, and an explicit instance (three states on four points,
`C = (1.7, 135, 1.05)`) has `F` at the midpoint of a segment above **both** end points, confirmed by
their simulation: the variance of MBAR on the raw samples is not quasi-convex.  (3) With the weights
`n_k/C_k` in the same equations the variance is `V_c(n/C)`, convex; for general chains
`min_{r∈F_c}Σ_kΓ_k(r_k)/n_k` is convex, "whether an estimator attains it we did not examine".
All three agree with our A11 and A12; their instance is reproduced by our code
(`../VALIDATION_TABLES.md` T11 and `results/correlated_allocation_checks.json`).  What is open after
(3) is the subject of this part: **which estimators have a convex allocation problem for general
chains, how much they lose, and what the standard practice loses.**

## D1. Weights decoupled from the allocation

For `w ∈ (0,∞)^K` let `f̂_w` solve the MBAR equations with the pseudo-counts `w` in place of the counts,

    Σ_k w_k P̂_k[ e^{f_j}q_j / Σ_l w_l e^{f_l}q_l ] = 1      (j = 1, …, K),        P̂_k the empirical measure of state k,

and `θ̂_w = cᵀf̂_w`.  (`w = n` is MBAR; only the direction of `w` matters.)

**Theorem D1** [P, delta method; N].  (a) `θ̂_w` is consistent for every `w`, and
`θ̂_w − θ = Σ_k P̂_k[r*_k(w)] + o_P(N^{−1/2})`, with `r*(w) = (w_k(E_k z_w − z_w))_k ∈ F_c`.
(b) `Var(θ̂_w) → J(n, w) := Σ_k Γ_k(r*_k(w))/n_k`.
(c) For fixed `w`, `n ↦ J(n, w)` is convex, nonincreasing in every coordinate and homogeneous of degree
`−1`.  The failure of convexity of MBAR on raw samples is the failure of the *composed* map
`n ↦ J(n, n)`: it comes from tying the weights of the estimator to the allocation and from nothing
else.

*Proof.*  (a) At `f = f*` the left side of the `j`-th equation with `P_k` in place of `P̂_k` is
`∫(Σ_k w_kp_k)·p_j/(Σ_l w_lp_l) dG = 1`: the equations are unbiased for every `w`.  Put `δ = f̂_w − f*`,
`m_w = Σ_l w_lp_l`, `π_j = w_jp_j/m_w`.  Linearising in `δ` and in `P̂_k − P_k`, and multiplying the
`j`-th equation by `w_j`: `(L(w)δ)_j = −Σ_k w_k(P̂_k − P_k)[π_j]`, with `L(w)` the overlap Laplacian at
`w`.  Hence `cᵀδ = −Σ_k w_k(P̂_k − P_k)[z_w]`, `z_w = Σ_jπ_jv_j`, `v = L(w)^+c`, which is the claim;
`r*(w) ∈ F_c` is Theorem A1 at the allocation `w`.  (b) Independent chains, and the definition of
`Γ_k`.  (c) `Γ_k(r*_k(w)) ≥ 0` does not depend on `n`.  ∎

Numerics (`check_correlated_allocation.py`, D1): no convexity defect on 200 random instances with
reversible chains; on the foundations instance the raw estimator gives 69.0, 183.8, 164.0 at the two
ends and the midpoint, **one** fixed weight vector `s/C` gives 6.15, 8.70, 26.84 (convex), the ideal
weights `n/C` give 6.15, 7.90, 13.04.  For `w = n` (b) is the formula of the foundations division and
of Li et al. 2023 [K]; the family with arbitrary `w` is the "extended bridge sampling" family [K: Tan
2004, from memory].  We did not find (c) stated; it is one line.

## D2. Combinations of weighted estimators: a convex problem in (combination, allocation)

Fix weight vectors `w¹, …, w^M` and let `θ̂_λ = Σ_m λ_mθ̂_{w^m}` with `Σ_mλ_m = 1` (`λ` may have negative
entries: `F_c` is an affine set).  Put `(G_k)_{mm′} = Γ_k(r*_k(w^m), r*_k(w^{m′}))` (positive
semidefinite) and `Σ(n) = Σ_k G_k/n_k`, the asymptotic covariance matrix of the `M` estimators.

**Theorem D2** [P; N].  (a) `Var(θ̂_λ) → λᵀΣ(n)λ = Σ_k λᵀG_kλ/n_k`, and `(n, λ) ↦ λᵀΣ(n)λ` is **jointly
convex** on `(0,∞)^K × ℝ^M`.
(b) `W(n) := min_{1ᵀλ=1} λᵀΣ(n)λ` (`= 1/(1ᵀΣ(n)^{−1}1)` when `Σ(n)` is invertible: the best linear
unbiased combination) is convex, nonincreasing and homogeneous of degree `−1` in `n`, and

    W_c(n) ≤ W(n) ≤ min_m J(n, w^m),        W_c(n) := min_{r∈F_c} Σ_k Γ_k(r_k)/n_k .

(c) *Budget identity.*  For costs `a_k > 0`,

    min_{a·n = B} W(n) = (1/B)·min_{1ᵀλ=1} ( Σ_k √(a_k λᵀG_kλ) )² ,      attained at  n_k ∝ √(λᵀG_kλ / a_k) ,

a second-order cone programme in `λ` alone.

*Proof.*  (a) The influence function of `θ̂_λ` is `Σ_mλ_mr*(w^m) ∈ F_c`; `(n_k, λ) ↦ λᵀG_kλ/n_k` is the
perspective of a convex quadratic form.  (b) Partial minimisation of a jointly convex function over an
affine set is convex; the two inequalities because `conv` of the family lies in `F_c` and contains each
member.  (c) For fixed `λ`, Cauchy–Schwarz as in Theorem A5: `min_{a·n=B}Σ_k q_k/n_k = (Σ_k√(a_kq_k))²/B`;
then minimise over `λ` (the two minimisations commute).  ∎

Numerics (D2, D3 of the script): no convexity defect of `W` on 200 instances (largest `−2·10⁻⁶`);
`W` below every member and above `W_c`; the two sides of (c) agree to `6·10⁻⁷` (cone solver against the
allocation rule), and no random allocation of the same cost is better.

*What this gives.*  The inputs `G_k` are long-run covariance matrices of `M` known functions along the
chain of state `k`: they can be estimated from a pilot by batch means, like any statistical
inefficiency.  So **"optimal allocation for correlated samples" is a convex programme with
pilot-estimable inputs for every fixed family of weighted estimators**, with the guarantee that the
combined estimator is never worse (asymptotically, with exact `G_k`) than any member — raw MBAR and
the thinned estimator of the standard practice included.  With one member (`M = 1`) it is
`n_k ∝ √(Γ_k(r*_k(w))/a_k)`: Neyman allocation for a fixed estimator.  This is not implemented as a
library routine and was not run on samples in this phase (the frozen protocol prescribes thinning);
with estimated `G_k` the guarantee is asymptotic only.

## D3. Scalar inefficiencies: the optimum, and what misestimating them costs

**Proposition D3** [P; N].  Let `Γ_k = g_kVar_k` (every function has the same inefficiency under chain
`k`; lazy independence chains).  Let `g̃` be the inefficiencies used to weight (`w = n/g̃`) and
`κ_k = g_k/g̃_k`.
(a) `J(n, w) ≥ V_c(n/g)` for every `w`, with equality for `w ∝ n/g` (A12(b)).
(b) `J(n, n/g̃) = Σ_k κ_k m_k Var_k(z_m)`, `m = n/g̃`, and

    V_c(n/g)  ≤  J(n, n/g̃)  ≤  (κ_max/κ_min)·V_c(n/g) .

In particular raw MBAR (`g̃ ≡ 1`) loses at most the factor `g_max/g_min`, and nothing if the chains
are equally slow; a *common* factor of misestimation costs nothing in variance (only the error bars
are wrong).
(c) `n ↦ J(n, n/g̃)` is convex when `κ` is constant, and not in general otherwise.
(d) *Thinning.*  MBAR on every `t_k`-th sample is `w = n/t` with the residual inefficiency `g′_k` of
the thinned chain: its variance is `Σ_k g′_k m_k Var_k(z_m)`, `m = n/t`.  For a lazy chain thinned by
`t_k = ⌈g_k⌉`, `1 ≤ g′_k ≤ coth 1 = 1.313`; so thinning by the inefficiency loses up to 31 % against
weighting all samples by `1/g_k`, and leaves error bars that are too small by up to `√1.313`.

*Proof.*  (a) `J(n, w) = Σ_k Var_k(r*_k(w))/(n_k/g_k)` and `r*(w) ∈ F_c`; the minimum over `F_c` is
`V_c(n/g)`, attained by `r*(n/g)`.  (b) `Var_k(r*_k(m)) = m_k²Var_k(z_m)`, so
`J = Σ_k g_km_k²Var_k(z_m)/(g̃_km_k)`; then `Σ_kκ_km_kVar_k(z_m) ≤ κ_maxV_c(m)`, and
`m = κ·(n/g) ≥ κ_min·(n/g)` coordinatewise gives `V_c(m) ≤ V_c(n/g)/κ_min` (monotone, degree `−1`).
(c) For constant `κ`, `J(n, n/g̃) = κV_c(n/g̃)` with `n/g̃ ∝ n/g`; for the rest, the map is the function
`F` of the foundations instance with `C = κ`.  (d) `P^t = ρ^tI + (1 − ρ^t)Π` for a lazy chain, and
`ρ^{⌈g⌉}` with `ρ = (g−1)/(g+1)` increases to `e^{−2}`.  ∎

Numerics (D4, D5): on 300 instances the ratio of `J(n, n/g̃)` to the upper bound of (b) is at most
0.964; midpoint convexity fails in 31 of 300 instances when the misestimation differs between states
and in none when it is a common factor.

## D4. General chains: which scalar, and how much the practice loses

For chains whose inefficiency depends on the function, the weights `n_k/g_k` need a choice of function.
The practice takes the own-state energy.  By D1 the function that matters for the estimator `θ̂_w` is
its own influence function, i.e. the potential `z_w`.

**Proposition D4** [P for (a), (b); N for (c)].  (a) *Self-consistent weights.*  If the inefficiencies
are bounded (`Γ_k ≤ C_kVar_k`, e.g. a spectral gap) and `w ↦ g_k(z_w)` is continuous, there is `w` with
`w_k = n_k/g_k(z_w)` for all `k` (Brouwer on the simplex of directions).  (b) At such a `w`,
`J(n, w) = Σ_k w_kVar_k(z_w) = V_c(w)`: the usual MBAR variance formula evaluated at the effective
counts **is** the variance — the error bars of the practice are right exactly when the samples are
decorrelated with respect to the potential.  With the inefficiency of any other function they are
not, in either direction.  (c) Losses against the bound `W_c` of estimators linear in the empirical
measures (exact, at equal steps):

| | raw MBAR | weights `n/g(own energy)` | self-consistent `n/g(z)` | best combination of five |
|---|---|---|---|---|
| 200 random reversible chains: median / 90 % / largest | 1.40 / 3.15 / 12.9 | 1.08 / 1.21 / 1.63 | — | 1.03 / 1.10 / 1.35 |
| Metropolis cells of the frozen protocol (four cells) | 1.21–2.30 | 1.04–1.07 | 1.03–1.05 | 1.02–1.03 |

In those four cells the inefficiency of the potential exceeds that of the own energy by up to 70 % in
the slow states (e.g. 85 against 50).

*Proof.*  (a) The map `w ↦ n/g(z_w)`, normalised, is continuous from the simplex to itself.  (b)
`Γ_k(r*_k(w)) = w_k²g_k(z_w)Var_k(z_w) = w_kn_kVar_k(z_w)`.  ∎

*Reading.*  Weighting by the inefficiency of the own energy — the practice — is within a few per cent
of the bound in these examples, so there is little to gain in *variance*; what is at stake is the
*error bar*, which needs the inefficiency of `z` (and which fails altogether when the slow mode is
invisible in the function used: `PHASE3_REPORT.md` §4, the symmetric double well).  An estimator that
attains `W_c` would have to apply the inverse of the operators `Γ_k` to functions and is not proposed.
Whether `W_c` bounds *every* regular estimator for Markov-chain data — a convolution theorem for this
model — is **not** shown here [C].

---

# Part E — the composed rare-event certificate

## E0. Theorem M1 of the certified-inference division: re-derived

Read in full: `docs/engineering/phase2/MBAR_INTEGRATION.md` at `2d0255f` on
`research/phase2-certified-inference` (§§0–11); of their code, the model definitions and the interface
of the product test.  Statement (their notation, special case used here): target state `k`, event `A`,
pooled stratified sample with mixture `m = Σ_js_jp_j`, `W_k = p_k/m ≤ 1/s_k`.  For any centre `f⁰` and
intervals `a_j ≤ (f*_j − f⁰_j) − (f*_k − f⁰_k) ≤ b_j`, `W⁰ρ_lo ≤ W_k ≤ W⁰ρ_hi` pointwise with computable
`W⁰, ρ_lo, ρ_hi`; with bets and a bound `B ≥ sup_A W⁰ρ_hi` fixed by a pilot, the smallest `τ` at which
the product `mean_rΠ_n(1 − λ_rz̄_τ(x_n))` over the validation draws reaches `1/δ` is below `P_k(A)` with
probability at most `α_f + δ`.

**Verdict: correct.**  Each step was re-derived: the identity `Σ_nE[W_kg](x_n) = N·E_{p_k}g`; the
enclosure; the monotonicity of the wealth in `τ`; and the one delicate point — the intervals may be
computed from the *same* validation draws as the product, because the comparison process is built
with the true `W_k` and fixed pilot quantities, and the data-dependent envelope only enters through
the pointwise inequality `z ≤ z̄` on the event that the intervals hold.  [P, theirs; re-derived; the
identities checked on the population of their model R10 to `10⁻¹⁰` (`test_rare.py`); the certificate
re-implemented from the statement (`rare_event.py`), with our own code for the region, tested against
`d9mbar.certificates` to `2·10⁻⁶`.]

Three remarks that follow from their proof and that we use:
1. The intervals may be *any* random intervals that hold jointly with probability `1 − α_f` — from all
   draws, from several batches, at a stopping time (Theorem B3).  Nothing else in the proof refers to
   how they were obtained.
2. The bets may be any values fixed before the validation draws; our grid and theirs differ, which
   changes the certified value by a few per cent for the pooled certificate and by a factor of about 2
   for target-only sampling (§E5; a weakness of our first grid for that baseline, reported).
3. `B` must bound the upper envelope on the event *over the whole configuration space*.  On a grid
   this is an enumeration; for a molecular system it is an analytic input (the bias functions on the
   event), and without it the procedure must abstain.  Nothing in this phase removes that input.

## E1. A joint e-value for free energies and an observable — one level, the same draws

**Theorem E1** [P].  Let a batch be stratified with proportions `s` and mixture `m`.  Let `π′` be a
label predictor (`Σ_kπ′_k ≤ 1`) and `φ ≥ 0` a measurable function with `∫φ·m dG ≤ 1`.  Then

    E [ Π_k Π_{i ≤ n_k}  ( π′_k(X_{k,i}) / π_k(f*; X_{k,i}) ) · φ(X_{k,i}) ]  ≤  1 .

*Proof.*  As Theorem B1: the expectation is `Π_kb_k^{n_k}`,
`b_k = E_k[π′_kφ·m/(s_kp_k)] ≤ s_k^{−1}∫π′_kφm dG`, so `Σ_ks_kb_k ≤ ∫φm dG ≤ 1`, and the weighted
inequality between the geometric and the arithmetic mean gives `Π_kb_k^{n_k} ≤ (Σ_ks_kb_k)^N ≤ 1`.  ∎

**Corollary E1′.**  With `φ = 1 − λz`, `z = W_k·g` the summand of the product test at a `τ` with
`E_{p_k}g ≥ 0` (the null) and `λ·sup z ≤ 1`: `∫φm dG = 1 − λE_{p_k}g ≤ 1`.  So the product of the
label likelihood ratio of Theorem B1 and the wealth of the product test, **computed on the same
draws**, has expectation at most 1; with predictable predictors and bets it is a nonnegative
supermartingale over rounds, and by Ville's inequality
`P(∃t: Λ_t(f*)·E_t(f*, τ) ≥ 1/α) ≤ α`.  The set `{(f, τ): Λ_t(f)E_t(f, τ) < 1/α}` is a joint
confidence set for the free energies and the observable at **one** level, valid at every stopping
time.

*Correction of our own earlier answer.*  In MBAR-MSG-0003 §4(b) (`../SYNTHESIS.md` S8.4(b)) we wrote
that one level needs *different* draws for the two factors and that on the same draws the product need
not be a supermartingale.  That was too pessimistic: the second factor is a function of the point
alone, and the inequality of the means absorbs it.  The answer to the certified-inference division's
question (b) is **yes, on the same draws**.

*What it does not give.*  A certified bound for the observable alone needs the infimum of the product
over `f`, which is not a convex problem (the wealth is not convex in `f`); bounding it through a box of
free energies brings back the two levels of Theorem M1.  We do not have a usable one-level certificate
for the observable; Theorem M1 remains the tool, and E1 is a statement about joint regions.  Not
implemented.

## E2. What the free-energy region costs: the regret, and why sparse ladders certify better

In Theorem M1 the excess of the certified value is, to first order, the exponential of the half-widths
of the free-energy intervals that enter the enclosure (their §8; our §E5).  For the region of Theorem
B2 the squared half-width of a contrast is, to second order (`../MATHEMATICS.md` §B2),

    2·(log(1/α_f) + ρ)·R_c / N_E ,

`N_E` the draws that enter the region, `R_c` the effective resistance, `ρ` the regret of the plug-in.
With a training fraction `φ` and one evaluation batch, `E ρ ≈ D/φ` with `D = d_eff/2`,
`d_eff = (K − 1) − tr(S^{−1}L)` the dimension of handoff B2 (two independent estimation errors, of the
plug-in and of the minimiser), so the squared half-width scales like

    ( log(1/α_f) + D/φ ) / (1 − φ) .                                                        [N; heuristic]

Two consequences, both tested (`PHASE3_REPORT.md` §3): (i) the pilot/validation split of the
certified-inference division is close to the best single split, and the eight-batch region on all
draws is of the same order — our Phase II default does not improve their certificate materially;
(ii) **every additional state costs regret**: a ladder for a certificate should have as few states as
the overlap allows, whereas the variance of the estimate decreases with every state added.  The
criterion we tested is `(√log(1/α_f) + √((K−1)/2))²·N·Var(p̂)/p²` (the rough form of the display with
`d_eff = K − 1`).  This is a design heuristic with a measured outcome, not a theorem.

## E3. Allocation for the certificate

The width of the region is governed by `R_c(s)`, which is convex in the allocation
(`../SYNTHESIS.md` S8.4(d)), and the variance of the estimate of `P_k(A)` by `V_ν(s)` with the target
measure `ν = (1_A − P_k(A))P_k` of Theorem A3.  On the two ladders of the certified-inference division
both optimal allocations change the objective by 2–3 % only (`results/rare_designs.json`): **their
ladders are already near-optimal in the allocation; what matters is the choice of the states (E2).**
The design theory of Part A applies to that choice as well: Theorem A3 gives the variance for states
that are not yet sampled, so a dictionary of candidate windows can be searched from pilot data.

## E4. A ledger of assumptions

**Proposition E4** [P; an assembly of B7, E3/M2 and M1].  Let a procedure return, for independent
exact draws of the model states, a statement that fails with probability at most `α`
(e.g. Theorem M1 with `α = α_f + δ`).
(a) *Sampling.*  If the retained draws of state `k` are `n′_k` elements at spacing `g` of a stationary
`β`-mixing sequence, the statement fails with probability at most `α + Σ_k(n′_k − 1)β_k(g)`.  For a
lazy chain `β(g) ≤ ρ^g`; for a reversible chain on `J` points with second eigenvalue modulus `λ₂`,
`β(g) ≤ ½√J·λ₂^g`.  The coefficients are an assumption about the sampler; no function of the
trajectory bounds them, and a finite trajectory cannot certify that an unvisited region carries no
mass (B7(a)).
(b) *Model.*  If the reduced energy of the target is known within `±ε`, Theorem M1 with the envelope
`(e^{−ε}, e^{ε})` bounds the true probability; for free-energy differences the widening is
`Σ_k|c_k|ε_k`, or `ln(1 + (e^{2ε} − 1)·TV)` per pair for an error shared by two states (Proposition M2
of the certified-inference division; checked, T11).
(c) *Missed mass.*  If the sampler is confined to a region `B` with `P_k(B^c) ≤ η_k` (an input from
outside the samples; e.g. the Lipschitz caps of the adaptive-hierarchy division), an upper bound `τ̂`
for `P_k(A | B)` gives `P_k(A) ≤ τ̂ + η_k`, and a free-energy contrast moves by at most
`Σ_k|c_k|·log(1/(1 − η_k))`.
The three allowances add; none of them is estimated from the data in any statement of ours.

*Proof.*  (a) The joint law of the retained draws is within total variation `Σ_k(n′_k − 1)β_k(g)` of the
product law [K: Eberlein; Berbee], and the failure event is an event of the sample.  For the lazy
chain `P^g(x,·) = ρ^gδ_x + (1 − ρ^g)P_k`; for a reversible chain
`‖P^g(x,·) − π‖_TV ≤ ½λ₂^g√((1 − π(x))/π(x))` and `Σ_x√π(x) ≤ √J`.  (b), (c) as cited;
`P_k(A) = P_k(A∩B) + P_k(A∩B^c) ≤ P_k(A|B) + η_k`.  ∎

## E5. Measured (pre-specified experiments; details and outcomes in `PHASE3_REPORT.md` §3)

Reproduction of their result with independent code; the eight-batch region; three ladders (theirs, a
two-state ladder chosen by the criterion of E2, a seven-state ladder chosen for the variance);
allocations; correlated draws with three treatments, one of them covered by E4(a).
