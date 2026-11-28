# Referee report (raw) on `MATHEMATICS_PHASE3.md` — independent adversarial review

*Written by an independent AI referee session on 2026-11-28 (UTC evening). Not read by a human.
Object reviewed: `docs/mbar/phase3/MATHEMATICS_PHASE3.md` as committed in `8b6ac2d` (22 026 bytes; unchanged in the
working tree when this report was written), with `experiments/mbar/phase3/rare_event.py`, `chains.py`,
`check_correlated_allocation.py`, and Theorem M1 of the certified-inference division (`2d0255f`, §§1–2).
All referee scripts and their outputs are in `experiments/mbar/phase3/review/` (single process, each under three
minutes; nothing of the author's was modified). No web, no subagents.*

**Bottom line.** One statement is false as written (D3(d), the "31 %" loss of thinning; it is also repeated in
`PHASE3_REPORT.md`). Two passages overclaim (D4(b) "exactly when"; E2, whose headline the author's own report has
since withdrawn). Two gaps and one flawed derivation (hypotheses of D4(a); a "Proposition E5" that code and report cite and the note does
not contain; the criterion of E2 is not the optimum of the display it is said to come from). **No error was found
in Theorems D1, D2, E1/E1′, Proposition E4, or in Theorem M1 and its implementation**, after derivation by hand and
numerical attempts to break each (sizes in §c).

Two things happened during the review that the reader should know:
1. `rare_event.py` was changed at 21:16:50 UTC, after I had read it (a post hoc option `mass=True` and a `bets`
   argument were added; the default code path is unchanged — diff inspected). I reviewed the new option as well (G2).
2. `PHASE3_REPORT.md` and `TABLES_PHASE3.md` appeared at 21:38 UTC (commit `3856ca5`). That commit, made by another
   process, also swept in the referee scripts that existed at that moment. I did not commit or push anything.
   I read only a few passages of the report (those quoted below).

A caution about my own scripts: the first pass `d234_e4_checks.py` printed three apparent violations (`W_c ≤ W`
"violated" by a factor 260, `J/V_c(n/g) = 0.91`, budget gap −1). **All three were artefacts of my numerics**
(`pinv` of an ill-scaled Laplacian, `E h² − (E h)²`, normal equations of a rank-deficient family). They are diagnosed
in `recheck_d.py` and `recheck_d2.py`, whose robust formulas show no violation. Do not cite the D2 and D3(b) lines of
`d234_e4_checks.log`; its D3(d), D4 and E4 lines stand and are confirmed by the re-checks.

---

## (a) Findings

Severity: **ERROR** = false as written, or code that invalidates a claim; **GAP** = proof incomplete or assumption
missing; **OVERCLAIM**; **MINOR**.

| # | Severity | Location | Finding | Evidence | Repair |
|---|---|---|---|---|---|
| 1 | **ERROR** | D3(d), statement ("so thinning by the inefficiency loses up to 31 % against weighting all samples by `1/g_k`") and its proof; repeated in `PHASE3_REPORT.md` l. 119 | The loss of MBAR on every `t_k = ⌈g_k⌉`-th sample against weights `n/g` is `t_k g′_k / g_k`, not `g′_k`. The bound `g′ ≤ coth 1` is right; the factor `⌈g⌉/g ∈ [1, 2)` was dropped. The supremum of the loss is **2** (as `g ↓ 1`), not 1.313; it exceeds 1.313 for every non-integer range tested: sup over `g ≥ 2, 5, 10, 50, 100` is 1.615, 1.431, 1.372, 1.325, 1.319. | Derivation: all chains equal, `Var_thin = g′V_c(n/t) = t g′V_c(n)`, optimum `V_c(n/g) = gV_c(n)`. Exact: `d234_e4_checks.py`/`recheck_d.py` (`g = 1.2`: 1.694; `g = 1.01`: 1.980; 1000 heterogeneous lazy instances: max 1.977). **Simulation** (`d1_sim.py`, scenario C, 2000 replicates, `g = 1.2`, `t = 2`): ratio of variances **1.734 ± 0.052**, predicted 1.694, claimed maximum 1.313. The author's own report says the same in words ("Rounding strides up wastes samples … lost half of its samples"), so note and report contradict each other. | "loses the factor `t_k g′_k/g_k ≤ coth(1)·⌈g_k⌉/g_k < coth(1)(1 + 1/g_k)`; at most 31 % only when `g_k` is an integer, up to a factor 2 for nearly independent chains". The error-bar claim (`√1.313`) is correct as it stands (true/reported variance of the thinned estimator in [1.000, 1.311] on 1400 instances). |
| 2 | **OVERCLAIM** | D4(b): "the error bars of the practice are right **exactly when** the samples are decorrelated with respect to the potential. With the inefficiency of any other function they are not, in either direction." | Only "if" is proved. True/reported `= Σ_k κ_k w_kVar_k(z_w) / Σ_k w_kVar_k(z_w)`, `κ_k = g_k(z_w)/g̃_k`: a weighted mean of the `κ_k`, which equals 1 whenever the errors cancel, and for any function that happens to have the inefficiency of `z_w` (every function, for lazy chains). | `recheck_d.py`: three states, weights `n/g̃` with `g̃ = (2.963, 33.848, 9.538)` while `g(z_w) = (3.574, 22.608, 9.521)` (ratios 0.83, 1.50, 1.00): true variance `J = 15.51645811 =` the i.i.d. formula at the effective counts, to all printed digits. Instance stored in `recheck_d_out.json`. Also: "the practice" is thinning, for which D3(d) itself shows the error bars are too small even with the right `g`. | "…are right **if** `g̃_k = g_k(z_w)` for every state with `Var_k(z_w) > 0`; in general the ratio true/reported is the displayed weighted mean, and can lie on either side of 1." |
| 3 | **OVERCLAIM** | E2: title "why sparse ladders certify better"; "(ii) every additional state costs regret: a ladder for a certificate should have as few states as the overlap allows"; "Two consequences, both tested"; first sentence "the excess … is, to first order, the exponential of the half-widths"; "the variance of the estimate decreases with every state added" | (i) The registered margin of the two-state design over the seven-state one is 0.3–3.5 % (stored: 1.247 vs 1.292 at R10, `N = 4·10⁴`), and `PHASE3_REPORT.md` §3/§7 now says the message "does not survive the post hoc improvement" and "is reversed". The note was not updated. (ii) The half-width (stored proxy: the interval of the last state) explains only part of the excess: certified/exact divided by `exp(half-width)` is 1.14, 1.15, 1.13 at `4·10⁴` and 1.05–1.06 at `2·10⁵`; for the two-state design the half-width is 37 % of the log-excess. (iii) At fixed `N` the variance does **not** decrease with every state: stored `rmse_log_estimate` 0.0473 for the seven stiff windows against 0.0311 for two states. | `results/rare_V.json`, `rare_W.json` (author's files, read only); `PHASE3_REPORT.md` ll. 163–171, 268. | Retitle; state (ii) as a property of the heuristic bound, with the measured outcome and its reversal; "to first order" → "one of two comparable terms (the other is the slack of the betting test, 13–15 % at `4·10⁴`)"; "the *optimal-allocation* variance cannot increase when a candidate state is added". |
| 4 | **GAP** | D4(a) and its one-line proof ("continuous from the simplex to itself") | (i) The map `w ↦ n/g(z_w)` is not defined on the boundary of the simplex (`z_w` needs connected overlap of the states with `w_k > 0`). Brouwer needs a compact convex set inside the open simplex that is mapped into itself; that requires a **lower** bound `Γ_k ≥ c_kVar_k`, `c_k > 0`, which "bounded (`Γ_k ≤ C_kVar_k`, e.g. a spectral gap)" does not give (antithetic or periodic chains: `g` arbitrarily small or 0). (ii) `g_k(z_w)` is `0/0` where `Var_k(z_w) = 0`. | Paper. On finite supports the continuity assumption is otherwise innocuous: `Var_k(z_s) = −∂V_c/∂s_k` is nonincreasing in `s_k` and analytic, so it vanishes either nowhere or everywhere on a ray `s + te_k` (a state that never helps). Numerics: plain iteration converged from 2–3 starts in 350 of 350 random reversible instances, to the same fixed point (log-distance `≤ 5·10⁻¹²`), identity (b) to `9·10⁻¹⁵` (`d234_e4_checks.py`, `recheck_d.py`); in the four Metropolis cells it converges in 9–14 sweeps, so the author's 50 unchecked sweeps were enough (`cells_check.py`). | Hypotheses: `c_kVar_k ≤ Γ_k ≤ C_kVar_k` with `c_k > 0` (absolute spectral gap), and `Var_k(z_w) > 0` on `D = {w : w_k ≥ ε_k}`, `ε_k = (n_k/C_k)/Σ_j(n_j/c_j)`; Brouwer on `D`. A useless state can be given any weight. Uniqueness is not claimed and not proved (observed). |
| 5 | **GAP** | `rare_event.py::product_bound_mass` (docstring: "Proposition E5 of MATHEMATICS_PHASE3.md"); `PHASE3_REPORT.md` ll. 257, 299 ("the mass identity (E5)"); header of the note ("`REVIEW_P3.md`") | The note has **no Proposition E5** (E5 is a three-line pointer). A certificate variant with a validity claim, used for a headline reversal in the report, has no statement or proof in the mathematics note. | My paper check (§b, item 6): the variant is valid, by the proof of M1, because the summand differs from M1's by `τ(W_k − 1)`, whose pooled expectation is 0, and the envelope is then needed on the event only. Code = my independent implementation on 360 samples (`3·10⁻⁷`); failure frequency at most 2.9 % (22/752) with aggressive legal parameters, 0 of 1214 with the defaults (`m1_mass.py`). | Add the proposition and its proof to the note, labelled post hoc. |
| 6 | MINOR (derivation) | E2, last paragraph: "the criterion … `(√log(1/α_f) + √((K−1)/2))²` (the rough form of the display with `d_eff = K−1`)" | The minimum over `φ` of the display `(log(1/α_f) + D/φ)/(1−φ)` is `(√(log(1/α_f) + D) + √D)²`, not `(√log(1/α_f) + √D)²`. The criterion is the optimum of `a/(1−φ) + D/φ`, i.e. of `Eρ ≈ D(1−φ)/φ` — it drops the minimiser's own error that the same paragraph counts. | `recheck_d.py`: `α_f = 0.02`: K = 2: 7.88 vs 7.21; K = 3: 10.35 vs 8.87; K = 7: 19.02 vs 13.76. Penalty of seven against two states: 2.41 (display) vs 1.91 (criterion). I re-derived `Eρ ≈ D/φ` and agree with it. | Say so; the criterion was registered, so keep it and state the discrepancy (it under-penalises states, i.e. it does not favour the author's message). |
| 7 | MINOR | D2, "What this gives" and (b) | (i) On `J` points `dim F_c = (K−1)(J−1)`; a family of `M` members spans `F_c` when `M−1 ≥ (K−1)(J−1)`, then `W = W_c` trivially and `Σ(n)` is singular for `M−1 >`. In the author's 200 random instances (`K ≤ 4`, `J ∈ 4..8`, five members) this is the case for `K = 2, J ≤ 5`, about 13 % of them, which flatters the row "best combination of five". (ii) The unregularised best combination is numerically fragile: in one rank-deficient instance of mine `|λ| ≈ 10¹⁴` and rounding alone produced `W < W_c` by 27 %. (iii) "long-run covariance matrices of `M` **known** functions": `r*_k(w^m)` depends on the unknown free energies and `E_kz`; functions and covariances both have to be estimated. (iv) "the thinned estimator of the standard practice included": it is not a member `θ̂_w` (it uses a subsample); what is true is that the member `θ̂_{n/t}` on all samples is never worse than it (the full average is the mean of `t` interleaved thinned averages). | `recheck_d2.py` (49 of 400 instances with `dim F_c ≤ M−1`: `W = W_c` to within 1.2 % with a regularised solve, an equality in exact arithmetic; trial 336, singular-value ratios `1, 3·10⁻², 2·10⁻¹⁵`). | State the dimension count; regularise (the author's `blue()` uses a minimum-norm solve, which is fine); reword (iii), (iv). |
| 8 | MINOR | E1 statement; "Correction of our own earlier answer" | E1 is correct. Hypotheses left implicit: `π′` and `φ` fixed before the batch; `W_k = p_k/m` with the **batch's own** mixture; in E1′ `λ·sup z ≤ 1` at the truth (guaranteed by `λ ≤ s_k`). The earlier caution of S8.4(b) remains right outside these: a label-dependent second factor `ψ_k` with `E_kψ_k = 1` gives expectations up to 31, and `W` built with another round's proportions up to 34. | `e1_enum.py`, parts 5 and 6. | One sentence of scope in the "correction". |
| 9 | MINOR | E0, statement and Remark 1 | The summary says "a bound `B ≥ sup_A W⁰ρ_hi` fixed by a pilot": a pilot cannot guarantee that (`ρ_hi` depends on the validation draws); the theorem abstains when it fails, and the code does. Remark 1 ("at a stopping time") concerns the intervals only: the product test is not valid at a stopping time within a batch (single factors are not e-values under stratified sampling). | Reading; `rare_event.py` l. 245/272. | Mention the abstention in the statement; one clause in Remark 1. |
| 10 | MINOR | D4(c) table and "Reading" | "(exact, at equal steps)": the random-chain row is at a random allocation (`n1` of the script). "up to 70 %": the stored maximum is 75 % (87.3 against 50.0, bottleneck cell). "within a few per cent of the bound in these examples": true for the four Metropolis cells (4–7 %), not for the random chains (median 8 %, 90 % quantile 21 %, largest 63 %). | `results/correlated_allocation_checks.json`; `cells_check.py` reproduces `g(z)`. All other numbers quoted in D1–D4 agree with the stored file, and those of the foundations instance with my own code (69.00, 183.79, 163.97; 6.15, 8.70, 26.84; 6.15, 7.90, 13.04). | Reword. |
| 11 | MINOR | E3 "change the objective by 2–3 % only" | Stored: resistance 104.7 → 100.4 and 151.3 → 146.6, variance 93.25 → 89.30 and 138.9 → 132.9: 3.1–4.3 % of the objective, about 2 % of the width. | `results/rare_designs.json`. | State which. |
| 12 | MINOR | E4(c) | Correct (`P_k(A) = P_k(A|B)P_k(B) + P_k(A∩B^c) ≤ τ̂ + η_k`), even slightly loose. But for a rare event the allowance is useless unless `η_k ≲ P_k(A)`; if `A ⊂ B` no allowance is needed (`P_k(A) ≤ τ̂`). | Paper. | Add the case `A ⊂ B`. |
| 13 | MINOR | D3(d) proof: "`ρ^{⌈g⌉}` … increases to `e^{−2}`" | Not monotone (ceiling); what holds and suffices is `ρ^{⌈g⌉} ≤ ρ^g < e^{−2}`. | — | Reword. |

Protocol Addendum A (item 7 of the brief), no severity assigned — things a reader should weigh:
* **P1 is a non-rejection criterion** ("the prediction lies in the 95 % interval … in at least 8 of 9 cells"): it is
  easier to meet the noisier the experiment; no minimum precision or equivalence margin is registered. Only its second
  clause (ratio below 1 where the prediction is below 0.85) has teeth.
* Item 2 re-defines the judged prediction as the value for the rule *as implemented* (pilot, lower bound, safeguard
  "read as including it"), and item 1 resolves "16 of 18" as "8 of 9": both are the reading under which the criterion
  is easier to meet; both were fixed before the run and are disclosed.
* Item 11 registers a warning that contradicts the frozen P3 without a decision rule of its own. This is transparent,
  but afterwards neither outcome of P3 can count as a test: the warning should not be reported as a confirmed prediction.
* Item 4 (a holding probability raises the inefficiency of the Metropolis chains to the target): I checked whether this
  pulls the M cells towards the scalar-inefficiency model. It does not materially: holding probabilities are 0–0.27,
  and for `λI + (1−λ)T` every inefficiency becomes `(g + λ)/(1−λ)`, which leaves `g(z)/g(own energy)` at 1.4–1.75 in the
  slow states (`cells_check.py`). No favourable choice found here.
* The heading time stamp was corrected after the fact; I did not verify the commit chronology beyond `git log`.

---

## (b) What was checked, item by item

**1. Theorem E1, Corollary E1′.** Proof read line by line: factorisation over independent draws (needs `π′`, `φ`
fixed before the batch); `π_k(f*) = s_kp_k/m`, so `b_k = s_k^{−1}∫_{p_k>0}π′_kφ m ≤ s_k^{−1}∫π′_kφ m`; `Σ_k s_kb_k ≤ ∫φm ≤ 1`
uses `φ ≥ 0`, `Σπ′_k ≤ 1`; weighted AM–GM needs `n_k = Ns_k`. Correct. E1′: `∫φm = 1 − λE_{p_k}g`. Correct; over rounds
it needs the round's own mixture in `W_k`. Numerics (`e1_enum.py`, own code): brute-force enumeration of all samples
against the factorised expectation on 60 models (2–3 states, 2–4 points, 1–3 draws per state, some with unequal
supports): `4·10⁻¹⁵`; `π′` and `φ` optimised on the boundary `∫φm = 1` on 150 models; the E1′ family exhaustively (every
event, every target, `τ` at and inside the null, `λ` up to `1/sup z`, four predictors): 35 264 cases; two rounds with
allocation, predictor and bet of round 2 chosen from round 1, 400 cases. **Largest expectation: `1 + 3.8·10⁻¹⁴`**
(rounding; attained by the constant predictor `π′_k ≡ s_k` at the boundary, where the bound is an equality). The claim
that this corrects S8.4(b) is right for the product test of M1 (a point-only factor); see finding 8 for its scope.
*Not checked:* the Lean proof mentioned in commit `3856ca5`; continuous spaces; the non-convex projection onto `τ`
(the note claims nothing there).

**2. Theorem D1.** Linearisation re-derived: with `π_j = w_je^{f_j}q_j/Σ_lw_le^{f_l}q_l`, `Σ_kw_kP_k[π_j] = w_j` and
`∂π_j/∂f_i = π_j(δ_{ij} − π_i)` give `L(w)δ = −(Σ_kw_k(P̂_k − P_k)[π_j])_j`, hence
`cᵀδ = Σ_kP̂_k[w_k(E_kz_w − z_w)]`; the `K` equations have the one dependency `Σ_jw_j(\text{eq}_j)`, matching the gauge.
(a)–(c) correct. **Simulation** (`d1_sim.py`; own solver for the weighted equations, Newton, residual `3·10⁻¹⁶`; own
`Γ_k` from the fundamental matrix): three states on five points, `n = (4000, 2000, 6000)`, 2000 replicates.
Lazy chains `ρ = (0.6, 0, 0.85)`: `N·Var` simulated / formula for `c = (−1,0,1)`: raw 18.25 ± 0.57 / 17.57;
`n/g` 8.60 ± 0.27 / 8.54; uniform 11.82 ± 0.37 / 11.47; `N(0.6,0.1,0.3)` 16.72 ± 0.54 / 15.93. Metropolis chains
(function-dependent inefficiency): 30.94 ± 0.97 / 32.40; 22.10 ± 0.70 / 23.10; 32.46 ± 1.05 / 33.85; 46.96 ± 1.42 / 48.67.
All 16 comparisons (two contrasts) within 1.5 standard errors; bias within 2.4 standard errors of the mean.
*Not checked:* the central limit theorem beyond finite ergodic chains; non-stationary starts; the citations.

**3. Theorem D2, Proposition D3.** D2: perspective argument, partial minimisation, Cauchy–Schwarz — correct.
Affine combinations with negative weights are legitimate: consistency needs only `Σλ_m = 1`, and the variance formula
only joint asymptotic linearity; `F_c` is affine. Simulated: best combination with weights `(−1.19, 2.35, −0.16)`:
8.86 ± 0.28 against `N·W = 8.74` (best member 11.47, `N·W_c = 8.54`); with `(0.99, 1.80, −0.96, −0.82)`: 19.65 ± 0.63
against 20.08. The best combination had a negative weight in nearly every random instance (298 of 300 in the first pass). Exact search with robust
formulas (`recheck_d.py`, `recheck_d2.py`; 400 instances, half with **non-reversible** chains): `W_c ≤ W` (largest
excess `7·10⁻¹²`), `W ≤` every member, convexity of `W` (no defect), joint convexity, monotonicity, `G_k ⪰ 0`; budget
identity on 40 instances by block-coordinate descent: both sides agree to `1.2·10⁻¹²` and no other allocation of the
same cost is better (smallest ratio 1.00000003 over 4000). D3(a)–(c): proofs correct; 3000 lazy instances with
`κ ∈ [e^{−3}, e^{3}]`: smallest `J/V_c(n/g) = 1.0000003`, largest `J/[(κ_max/κ_min)V_c(n/g)] = 0.9988` (the upper bound
is nearly attained). D3(d): finding 1; the error-bar claim is right. *Not checked:* the cone solver of the author; the
claim "we did not find (c) stated".

**4. Proposition D4.** (a): finding 4. (b): the identity is correct (`w_kg_k = n_k`); the sentence built on it is
finding 2. (c): numbers agree with the stored file; findings 7(i) and 10. *Not checked:* the conjecture about a
convolution theorem; the symmetric double well of the report.

**5. Proposition E4.** (a) The thinning lemma is used with the right convention (`β` as a total-variation distance in
`[0,1]`; for a stationary Markov chain `β(g) = Σ_xπ(x)‖P^g(x,·) − π‖_TV`). Lazy chain: `β(g) = ρ^g(1 − Σπ²) ≤ ρ^g`. Correct.
Reversible chain: `4‖P^g(x,·) − π‖²_TV ≤ P^{2g}(x,x)/π(x) − 1 ≤ λ₂^{2g}(1−π(x))/π(x)` (Cauchy–Schwarz, spectral
decomposition; `λ₂` must be the second largest **modulus**, as the note says), then `Σ_x√π(x) ≤ √J`. Direction and
constant correct. Numerics (`d234_e4_checks.py`, 500 chains, `g = 1..40`): largest `β(g)/(½√Jλ₂^g) = 0.72`; pointwise bound
attained (1.0000); lazy 0.86; exact total variation between the joint law of `n′ = 2, 3, 4` thinned draws and the product
law divided by `(n′−1)β(g)`: at most 1.0000 (equality at `n′ = 2`). (b) `ln(1 + (e^{2ε} − 1)TV)` re-derived. (c) Correct
(finding 12). The certified stride used in experiment C makes the allowance 0.01, so that claim is not vacuous.
*Not checked:* the Lipschitz caps; anything beyond finite chains; whether the experiments' chains start in equilibrium.

**6. Section E0 (Theorem M1) and `rare_event.py`.** Proof re-derived. (i) Intervals from the validation draws: fine —
`P(fail) ≤ P(E_f^c) + P(W(τ°) ≥ 1/δ)`, and `W(τ°)` is built from the true ratio and pilot quantities only; on `E_f`
without abstention `W̄(τ°) ≤ W(τ°)` factor by factor. (ii) The abstention is what makes `1 − λ_rz̄ ≥ 0`; abstaining can
only reduce the failure probability. (iii) Implementation: centre `f⁰`, `B = 4·max_AW⁰` and the bets are functions of
the pilot half (verified: one value of `B` over 25 redraws of the validation half, both regions); the mixture uses the
validation proportions; `U` on the event with `(1 − τ)`, `L` off it with `τ`, signs right; `sup_A U > B` abstains, by
enumeration over the whole grid. `'LR8all'` cannot break validity: the region's guarantee is unconditional (batches
fixed by index), the product test's is conditional on the pilot, and the union bound needs nothing else.
Tests (`m1_validity.py`, `m1_more.py`, `m1_mass.py`): (1) an independent implementation for `K = 2` written from the
statement agrees with `certify` on 480 samples (no status mismatch; values to `4·10⁻⁷`); (2) for `K = 3` the author's
intervals are never inside a brute-force projection of the region (500 × 500 grid, 6 samples; within 0.9 grid step);
(3) Monte Carlo on six small models of my design (few draws; strong and weak overlap; a 600-fold variation of the
density ratio over the event; a target that dominates the mixture on the event), results in §c. The post hoc variant
`mass=True`: summand `W_k1_A − τ`; `Σ_nE[W_k1_A − τ](x_n) = N(P_k(A) − τ)`; `z ≤ U1_A − τ` on `E_f`; non-negativity from
`U ≤ B` on the event; so the proof of M1 applies verbatim. *Not checked:* their code; their Theorem 5.1 and the general
case with measured averages and `Γ > 1`; `GridRegion` for more than three states beyond agreement on the samples above;
floating point; the experiments V, W, A, C themselves (I read their stored summaries only).

**7. E2 and Addendum A.** Findings 3 and 6, and the list after the table. `Eρ ≈ D/φ` re-derived
(`½·N_E·tr(L(L^+ − S^{−1}))·(1/(φN) + 1/N_E)`). The report already states the Clopper–Pearson baseline from all draws
(3.6, 1.7, 79, 16); the note's Remark 2 of E0 mentions only the factor of about 2 from the bet grid.

---

## (c) Largest numerical violations found

| Statement | Search | Largest violation |
|---|---|---|
| E1 / E1′ (`E ≤ 1`) | 60 + 150 models, 35 264 E1′ cases, 400 adaptive two-round cases, exact | none: `1 + 3.8·10⁻¹⁴` |
| D1 (`N·Var = N·J(n,w)`) | 2 chain types × 4 weight vectors × 2 contrasts, 2000 replicates | none: `|z| ≤ 1.51` |
| D2 (`W_c ≤ W ≤` members, convexity, budget identity) | 400 + 40 instances, half non-reversible | none (`7·10⁻¹²`); budget identity `1.2·10⁻¹²` |
| D3(b) lower / upper bound | 3000 lazy instances | none (1.0000003 / 0.9988) |
| **D3(d) "at most 31 %"** | exact, `g ∈ (1, 317]`; 1400 instances; simulation | **violated: up to 1.98 (sup 2); simulated 1.734 ± 0.052 at `g = 1.2`** |
| D4(b) identity | 350 instances at the fixed point | none (`9·10⁻¹⁵`) |
| **D4(b) "exactly when"** | one constructed instance | **counterexample** (finding 2) |
| E4(a) three bounds | 500 chains, `g ≤ 40`, `n′ ≤ 4` | none (ratios ≤ 1.0000) |
| M1 certificate, level 0.05, author's defaults | 3249 calls, 16 model × region cells (1651 non-trivial values), + 366 | **0 failures**; smallest certified/exact 3.14; the region missed the truth once |
| M1, legal but aggressive (one bet `0.999/B`, `B = 1.05·max_AW⁰`) | author's code: 2319 (`LR8all`) and 2287 (`LR2val`) calls on the tightest design; referee's code 7509 calls | largest frequency in the large runs **2.36 %** (54/2287; 95 % interval [1.8, 3.1] %); `LR8all` 1.51 % (35/2319); referee's code at most 2.30 % (39/1698). A first, small run of the same `LR8all` cell gave 9/258 = 3.5 % ([1.8, 6.5] %); the nine times larger run did not confirm it (pooled 44/2577 = 1.7 %) |
| Product test alone with the true ratio | exact binomial computation, validation sizes 300–458 | 2.79 % ≤ `δ` = 3 % (Markov's inequality is nearly attained; the bound holds) |
| `mass=True` variant | 1214 default + 2951 aggressive calls | 0 default; at most 2.93 % (22/752; [1.9, 4.4] %) |

I could not make the certificate return a value below the exact probability more often than its level. With the
author's default bets and `B` the margin is very large (no failure, and never closer than a factor 3 to the truth);
with parameters chosen to make Markov's inequality tight the frequency approaches `δ = 0.03` from below, as the proof
predicts, and the free-energy step contributed no failure in any run.

Files: `e1_enum.py`, `d1_sim.py`, `d234_e4_checks.py` (first pass; see the caution above), `recheck_d.py`,
`recheck_d2.py`, `cells_check.py`, `m1_validity.py`, `m1_more.py`, `m1_mass.py`, each with a `.log` and an `_out.json`
(`d1_sim` has no `.log`; its output is in `d1_sim_out.json`) in `experiments/mbar/phase3/review/`.
