# Referee B — implementation review: multistate certificate (Theorem M1) and likelihood-ratio intervals

*Independent verification of `src/metricchain_eng/certinf/multistate.py` and of the second run of
`experiments/eng/phase2_mbar/multistate_certificate.py` (`--lr`), against
`docs/engineering/phase2/MBAR_INTEGRATION.md` §1–3.2 and §8.2.  Branch `research/phase2-certified-inference`,
head `2d0255f`; nothing in the repository was modified.  Referee code and outputs:
`experiments/eng/phase3/referee_b/`.  "Proved" below means established by an argument or by a computation
whose correctness does not depend on the code under review; "suspected" means not established.*

## 0. Summary

* **No fatal defect found.**  In 276 interval ends on 50 random instances (2–8 states, grids of 20–1000 points,
  1–289 draws per state, unsampled states, nearly broken overlap, offsets up to ±1000 per state, reference
  points exact / near / far / pilot) and in 156 interval ends on the protocol's own draws, no end reported by
  `lr_intervals` lies inside the region's true range (each was compared with a point of the region that the
  referee constructed and checked).  The inner solver of the repaired code never claimed a lower estimate
  above a value that the referee attained, in 2 602 finite calls.
* **The repaired bound is not a proven outer bound** (major, F1).  It is valid only if the minimiser of each
  tilted objective lies within the "reach" of the point where the solver stops, and only if the Newton
  decrement bounds the remaining decrease.  Neither is proved, though in all tests they held.  A short
  certificate that needs no such assumption exists (a Fenchel-dual bound; §1) and costs one extra pass over
  the data.
* **The intervals are often much too loose, or infinite, outside the regime of the published experiment**
  (major, F2): finite ends up to 2·10⁷ nats beyond the true end, and 70 of 276 ends infinite although a
  finite proven end exists.  The cause is a search over multipliers confined to `[guess·e^{−2.5},
  guess·e^{2.5}]` around a quadratic guess, and a reach of 40 from the reference point.  On the protocol's
  draws the intervals are tight: within 1·10⁻⁵ of the true end at N = 4·10⁴ and within 0.014 at 2·10⁵.
* **`weight_envelopes` returns NaN** where the true upper envelope is about `1/s_k` (minor, F3; 0·∞).
* **The defect of §8.2:** the pre-repair code is not in git history.  A rebuild without the guards shows the
  described failure mechanism, with "lower estimates" up to 10⁴⁵ too high.  The descent-direction guard alone
  removes it in every test; the reach guard alone does not.  The diagnosis is plausible but could not be
  confirmed on the recorded draw.  The repair covers that mechanism, and it does not yet make the bound
  proven (F1).
* **Stage 3:** the headline rare-event numbers are reproduced by an independent implementation with
  different seeds (table in §4).  There were no wrong certified values and every run was certified.

## 1. Method

**Stage 1 (clean room).**  `ref_mbar.py` was written from the note alone.  Its hashes are recorded in
`STAGE1_FROZEN.txt`, and the self-test of 60 instances against SLSQP is in `out_selftest_stage1.json`.  It
contains:

* the label objective and a damped-Newton fit (`mbar_fit`);
* brackets for every end of `f_j − f_k` over `C_α` (`lr_bracket`);
* the envelopes, computed in the centre-free form `W_lo = q_k / Σ_j s_j e^{B_j} q_j` and
  `W_hi = q_k / Σ_j s_j e^{A_j} q_j` (`envelopes_ref`), which equals `W⁰ρ_lo`, `W⁰ρ_hi` of Theorem M1(b);
* the pooled product-test certificate of M1(c) (`certify_upper_ref`).

*Why the outer end is outer.*  For `f ∈ C = {ℓ ≤ t}`, any `μ > 0`, and any family of probability vectors `p(x)`
over the sampled states with `(1/N) Σ_x n(x) p(x) = s + c/μ` exactly, the Fenchel inequality
`LSE(v) ≥ p·v − Σ p ln p` gives `ℓ(f) − c·f/μ ≥ D(p)`.  Here
`D(p) = (1/N) Σ_x n(x) Σ_r p_r(x)[ln s_r − u_r(x) − ln p_r(x)]` holds for every `f`, so
`max_C c·f ≤ μ(t − D(p))`.

The vector `p` is taken from an approximate tilted minimiser and corrected by mixing with a constant vector,
so that the moment constraint holds to rounding.  The bound therefore needs no optimality of any numerical
step; only floating-point rounding remains, and it is covered by a margin of `10⁻⁹·μ + 10⁻¹²·|bound|`.

*Why the inner value is inner.*  It is `c·f` at an explicit `f` with `ℓ(f) ≤ t − 10⁻⁹`, evaluated directly.
It is improved by line searches.  Outer and inner agree to a median of 5·10⁻⁸ and at worst 3·10⁻⁶ on the
self-test.

*Amendments after the freeze.*  The search over `μ` in my own reference was too narrow for instances whose
region is very wide: the outer end was valid but not tight.  So, after the freeze (and after the author's code
had been opened), I reparametrised the search, added a golden-section minimisation of the dual bound, added
inner line searches, and added a fast root-finding mode for stage 3.  The proof above and the functions
(a)–(d) are unchanged; the self-test was rerun with 0 failures.  Both hashes are in `STAGE1_FROZEN.txt`.

**Stage 2.**

* `diff_test.py`: random instances.  An end is a *violation* if the author's upper end is below the referee's
  inner value, or the lower end is above it; *looseness* is the author's end minus the referee's outer end.
* `guard_test.py`: claimed lower estimates of the inner infimum, multiplier by multiplier, against values
  attained by the referee and against the referee's proven dual bound, for the repaired solver and for seven
  variants with guards removed.
* `defect_rebuild.py`: the rebuilt pre-repair search.
* `fit_offsets.py`: the fit under constant offsets.
* `envelope_nan_repro.py`, `loose_case.py`: minimal reproductions.
* `protocol_intervals_compare.py`: the author's intervals on the protocol's draws.

**Stage 3.**  `stage3_repro.py` (driver `stage3_driver.sh`, summary `stage3_summary.py`) uses only `ref_mbar`
and draws from the referee's seeds `SeedSequence([7000003, cell])`.

## 2. Findings, by severity

No finding is fatal.  A fatal finding would be an end that is not outer, or a wrong certified value; none was
found.

### F1 (major) — `lr_intervals` / `_min_tilted`: the "outer bound" rests on an unproven numerical assumption

*Claim in the code.*  The returned estimate `val − dec − res·reach·len(f) − 10⁻¹³` is said to be "below `g` at
every point within `reach` of `f`, where the minimiser of an accepted run lies".

*What is not proved.*

1. The acceptance test checks that the *final point* is within `reach = 40` of the *start* (`|f − f0|∞ ≤ 40`).
   It does not check, and nothing proves, that the *minimiser* lies within `reach` of the final point.  The
   linear lower bound `g(f) + ∇g·(y − f)` holds only for `y` within the reach; outside it the infimum can be
   lower.
2. Subtracting the Newton decrement `dec = gᵀH⁻¹g` bounds the remaining decrease exactly only for a quadratic.
   `ℓ` is a log-sum-exp, which is not self-concordant.  It is quasi-self-concordant, so a rigorous bound of
   this kind is probably obtainable, but none is given.

The guard "reject any bound below a known point of the region" only catches gross failures: a bound below
`c·f̂`, whereas the true end is usually far above `c·f̂`.

*Evidence.*

* **Proved:** in 2 602 finite calls of the repaired `_min_tilted` (from `guard_test.py`: seeds 3 and 4,
  130 instances including the regression model, multipliers from `μ_min(1 + 10⁻⁶)` to `10³·μ_min`), the claimed
  estimate never exceeded a value that the referee attained.  The largest excess was −10⁻¹³.
* **Proved:** in the 432 ends above (276 random, 156 from the protocol), no end of the author's was beaten by a point of the region.
* **Suspected:** an input on which the assumption fails needs a convex objective that keeps a slope of about
  10⁻⁷ over more than 40 units while its Hessian is not small.  I could not construct one, and none occurred.
  The issue is therefore a gap in the proof, not an observed failure.

*Repair suggested.*  Return `μ(t − D(p))` with `D` the Fenchel-dual value at the corrected `p` (§1, and
`ref_mbar._Tilted.feasible_P` / `dual`).  This is proven and costs one pass.

### F2 (major) — `lr_intervals`: intervals far too loose, or infinite, outside the published regime

*Evidence* (`out_diff_seed{1,2,3}.json`):

* Of 206 finite ends, the median looseness is 0.004 (plain), 0.004 (offsets), 0.26 (with unsampled states)
  and 1.1·10³ (weak overlap).
* 75 of the 206 exceed the proven end by more than one nat; the largest excess is 2.06·10⁷.
* 70 of 276 ends are ±∞ although the referee's proven end is finite: 49 with a far reference and 21 with weak
  overlap and a near or pilot reference (11 of them with the pilot fit).

*Minimal benign case* (`loose_case.py`, `out_loose_case.json`; `diff_test.py` seed 2, instance 4):

* Input: 7 states on 200 points, 10–35 draws per state, `f_ref = f*` exactly, `α = 0.02`, `k = 1`, end
  `max(f_0 − f_1)`.
* The author returns 25.34; the proven end is 16.207, attained by a point of the region.
* The quadratic guess is `μ = 4 326`, so the grid stops at `μ = 355`, while the optimum is `μ = 62`.  Every
  multiplier on the grid succeeded and the bound was still falling when the grid ended.

*Extreme case:* seed 1, instance 5 (weak overlap; 7 states; draws `[3,3,1,0,3,0,1]`; pilot reference).  The
lower end is −2.06·10⁷ against a proven −40.25.

*Causes.*

* The grid `guess·e^{±2.5}` of 41 points.
* The extra restriction `μ > μ_min(1 + 10⁻⁶)`.  Ends that need the tilted target `v_k` far below
  `10⁻⁶ s_k` are out of reach; such ends occur for wide regions.
* The initial fit is accepted only if it lies within 40 of `f_ref`.  Otherwise all intervals are infinite.

*Consequence.*  This affects efficiency, not validity.  In Theorem M1 an infinite or huge end makes
`W_hi → q_k/(s_k q_k) = 1/s_k`, so the certificate degrades gracefully.  Not relevant to the published cells,
where the intervals are tight (F7).

### F3 (minor) — `weight_envelopes`: NaN for U where the true value is finite

`w0 * rho_hi` is formed as a product, `exp(ln ω_k)/s_k × exp(−LSE)`.  When `ω_k(x)` underflows and `rho_hi`
overflows, the result is 0·∞ = NaN.

*Minimal input* (`envelope_nan_repro.py`, `out_envelope_nan.json`):

* `logq = [[−800, 0], [0, 0]]`, `counts = [1, 1]`, `f0 = 0`, `k = 0`, and a lower end for `f_1 − f_0` that
  is `−∞` or `−900`.
* `U[0]` is NaN; the exact value is 2 (= `1/s_0`).

It also occurred in 2 of the 50 random instances.  The certificate then voids ("not a finite number"), or the
protocol abstains.  This is safe but wrong.

A related issue: where `ω_k` underflows but `rho_hi` stays finite, U is returned as 0 although the true value
is positive (at most about `6·10⁻¹⁶/s_k`).  Strictly, that is not an upper envelope; numerically it is
negligible.  Computing `ln U = ln q_k − LSE_j(ln s_j + A_j + ln q_j)` in one log-space step removes both
problems.

When the author's box contained the truth, the envelopes enclosed the true ratio in every instance without
NaN.

### F4 (minor) — `multistate_certificate.py --lr`: "void" runs are not counted in the summary

`run_cell_lr` counts certified, trivial, abstain and wrong, but not void, and the medians use only
"certified/trivial" runs.  The superseded log `results/multistate_certificate_lr_run1_DEFECT.log` therefore
shows `w0 a0` for L-all in the two cells (R10 `right` and `position`, Γ = 1, N = 4 000) that contain 11 void
runs each (statuses in the `.json`).  The voided runs were silently dropped from those medians.

The repaired run has no void (all 2 800 statuses of each method are "certified"; checked from the `.json`),
so the published tables are unaffected.  The non-LR summary (`run_cell`) does count voids.

### F5 (minor) — `mbar_fit`: convergence is not checked

BFGS from zero with `gtol = 1e-9`; `res.success` is ignored.  No false convergence was found:

* In 24 trials of `fit_offsets.py` (the regression model, 285 and 2 857 draws per state, offsets up to ±1000
  per state), the gradient residual was ≤ 2.0·10⁻⁸ and the fit agreed with the referee's to ≤ 2.3·10⁻⁷.
* The excess of the objective over its minimum was ≤ 2·10⁻¹³.
* `lr_intervals` gave all 12 ends finite in every trial.
* On 50 random instances the largest residual was 1.1·10⁻⁸.

The fit is used only as centre and reference, so validity does not depend on it.  But a non-converged
reference widens the region, and if it lies more than 40 from the fit all intervals become infinite (F2).
Returning or raising on `res.success` would make this visible.

### F6 (minor) — protocol as coded vs as described

1. In the `--lr` run the declared bound is `B = c·max_x U⁰(x) f(x)` with `c = 2·exp(2·max_j(−hl_j))`, from the
   pilot's likelihood-ratio intervals (`setup(..., mult=2.0)`).  The bridge run used `exp(1·…)`.  §8.2 says
   "L-all and L-sel are P-all and P-sel with these intervals", so the change of the B rule is not mentioned,
   and the rule itself is not described in the note (which says only that B "comes from enumeration").  It is
   fixed from the pilot, so validity is unaffected.
2. `lr_p` (the pilot's intervals, used only to size B) uses as reference the fit to the same pilot draws, so
   it is not a confidence region.  This is harmless, since B may be any pilot-measurable number.
3. Otherwise the code matches the note:
   * draws per state `n = (N//7)//2·2`, half pilot (2 857 validation draws per state at N = 4·10⁴);
   * `α_f = 0.02`, `δ = 0.03`;
   * `f_ref` = the pilot fit, independent of the validation half;
   * abstention when `max_x U(x)(s⁰ − τ_lo)₊ > B` over the whole grid, with the validation envelopes;
   * truth `V⁺ = υp/(υp + λ(1 − p))`, with `λ = Γ^{−1/2}` and `υ = Γ^{1/2}`.
4. History: `PREDICTIONS.md`, the code and all results entered git in the same commit (`1272a4d`).  That the
   predictions were written before the runs cannot be checked from the repository.

### F7 (observation) — tightness on the published regime, and the cost of the repair

On the protocol's own draws (`protocol_intervals_compare.py`, 3 repetitions × 4 cells × 12 ends = 144 ends, referee seeds)
the author's ends exceed the proven ends by:

| cell | median excess | maximum excess |
|---|---|---|
| R10, N = 4·10⁴ | 2.6·10⁻⁷ | 9.7·10⁻⁶ |
| R14, N = 4·10⁴ | ≈ 0 (below 3·10⁻⁶ in absolute value) | 4.4·10⁻⁶ |
| R10, N = 2·10⁵ | 7·10⁻⁴ | 0.014 |
| R14, N = 2·10⁵ | ≈ 0 (below 3·10⁻⁶ in absolute value) | 0.005 |

There was no violation.  The excess at 2·10⁵ fits the conservative term `res·reach·len(f)·μ` added by the
repair (`res < 10⁻⁷`, `reach = 40`, `len = 7`, multipliers in the hundreds or more).  It also fits the note's
remark that the repaired 2·10⁵ rows are "slightly more conservative" (1.180 → 1.188 and so on).

On the failing draw of the regression test (repetition 3) the repaired intervals are valid and within
4·10⁻⁴ of the proven ends; the truth lies inside all six.

## 3. The defect of §8.2 and its repair

**History.**  `git log --all -- src/metricchain_eng/certinf/multistate.py` lists one commit, `1272a4d`, which
already contains the repaired code.  The pre-repair implementation was never committed, so it could not be
examined.

**Rebuild** (`defect_rebuild.py`).  The author's search, with each guard of the repair made optional: descent
direction, reach, residual, known point, order of ends.

* On the 21 regression-model repetitions tried (repetition 3 and 40–59; `out_defect_rebuild_0-1.json`), the
  rebuild **without any guard did not fail**: no `lo > hi`, no end below −10³, and no non-finite end on repetition 3.  So the recorded
  failure (−2.9·10¹³ on repetition 3) depends on details of the first implementation that the description does
  not fix.  **The exact failure was not reproduced.**
* At the level of the inner solver (`guard_test.py`), the rebuilt unguarded solver reproduces the *mechanism*.
  At multipliers near `μ_min`, on nearly broken overlap and offsets, it returned "lower estimates" above a value
  the referee attained, by up to 3.5·10⁴⁵.  This happened in 120 of 1 863 finite calls (seed 3) and in 9 of
  1 181 (seed 4).  Through `μ(level − v)` each would have been an "upper bound" of order −10⁴⁵, the kind of
  number recorded in the defective run.
* Guard by guard (seed 4, 1 400 calls each):

  | variant | failures |
  |---|---|
  | descent check only | 0 |
  | residual check only | 0 |
  | reach check only | 7 |
  | all but reach | 0 |
  | all but descent | 0 |
  | all but residual | 0 |
  | all guards (= the author's) | 0 |

  In these tests the decisive guard is the rejection of non-descent steps (equivalently, of a negative
  decrement), as the diagnosis says.  The reach guard is not needed for validity, but it is what makes many
  ends infinite (F2).

**Verdict.**

* *Diagnosis:* plausible and consistent with everything reproducible.  Not confirmed on the recorded draw,
  because the original code is gone.
* *Completeness:* the repair removes the observed mechanism (a negative or unusable decrement accepted as
  convergence), and the extra guards make silent gross failures unlikely.  It is more than a patch of the
  symptom.
* *Proof:* the repaired routine does **not** return a proven outer bound.  It rests on the unproven claim that
  the tilted minimiser lies within `reach` of the stopping point and that the decrement bounds the remaining
  decrease (F1).  No counterexample was found.
* *Regression test:* it would not catch a recurrence of the subtle kind.  It asserts `hi > −10⁶` and
  coverage of the truth, and it tolerates up to 6 of 61 repetitions with infinite intervals.

## 4. Stage 3 — independent reproduction (method L-all, event `barrier`)

The referee's code only: fit, likelihood-ratio brackets (proven outer ends), envelopes and certificate.  Seeds
are the referee's own; the protocol is as in F6.  "Not certified" means abstain, trivial or void.

| model | Γ | N | repetitions | median certified / exact (referee) | 10–90 % range | wrong | not certified | median half-width of the lower ends | published median (L-all) |
|---|---|---|---|---|---|---|---|---|---|
| R10 | 1 | 4·10⁴ | 104 | **1.443** | 1.32–1.62 | 0 | 0 | 0.236 | 1.44 |
| R10 | 1 | 2·10⁵ | 150 | **1.177** | 1.13–1.25 | 0 | 0 | 0.112 | 1.19 |
| R10 | 3 | 4·10⁴ | 105 | **1.443** | 1.32–1.62 | 0 | 0 | 0.257 | 1.43 |
| R10 | 3 | 2·10⁵ | 105 | **1.178** | 1.13–1.24 | 0 | 0 | 0.119 | 1.20 |
| R14 | 1 | 4·10⁴ | 120 | **1.567** | 1.39–1.75 | 0 | 0 | 0.324 | 1.57 |
| R14 | 1 | 2·10⁵ | 102 | **1.222** | 1.16–1.30 | 0 | 0 | 0.139 | 1.23 |
| R14 | 3 | 4·10⁴ | 105 | **1.567** | 1.38–1.78 | 0 | 0 | 0.327 | 1.55 |
| R14 | 3 | 2·10⁵ | 102 | **1.221** | 1.16–1.30 | 0 | 0 | 0.139 | 1.24 |

All 893 runs were certified.  None was below `V⁺`; there was no abstention, no trivial bound and no void.  The
truth lay inside the referee's interval box in every run.

**The published values are reproduced.**  At 4·10⁴ the medians are within 0.01 of the published ones.  At
2·10⁵ they are 0.01–0.02 *below* them, as F7 predicts: the referee's intervals are slightly tighter than the
author's there.  The half-widths agree with §3.2 of the note (0.25 and 0.11 on R10, 0.31 and 0.14 on R14).

Design notes:

* The Γ = 3 cells at 2·10⁵ and the R14 Γ = 3 cell at 4·10⁴ reuse the draws of the corresponding Γ = 1 cell.
  The free-energy intervals do not depend on Γ, so this halves the cost.  Those pairs of cells are therefore
  correlated; R10 Γ = 3 at 4·10⁴ has its own draws.
* Repetition counts above 100 come from overlapping chunks (they are not selected).
* Gaps in the repetition indices come from chunks cut short by the time limit.

Exact values `V⁺`: R10 3.786·10⁻⁵ (Γ = 1), 1.136·10⁻⁴ (Γ = 3); R14 9.435·10⁻⁷, 2.830·10⁻⁶.  Raw rows:
`out_stage3/`; summary: `out_stage3_summary.json`.

## 5. What was not checked

* The theorems themselves.  I re-derived the identity and enclosure of Theorem M1(a–b) and the weak-duality
  step of §3.2 while writing the reference, but I did not referee the e-value proof (Theorem B1) or M1(c)
  beyond implementing it.
* `bridge_intervals`, `closure`, `kl_bounds`, `shared_error_*`, the methods P-* / T / G of §8.1, and the
  common-observable cells (`right`, `position`) of §8.2.
* L-sel and L-pilot.
* `certify_upper_pooled` was not compared with `certify_upper_ref` as a black box on random inputs.  Only the
  referee's own certificate was used in stage 3.
* Coverage of the likelihood-ratio region at the stated rate (it was implicitly exercised in stage 3, where
  the truth lay in the box in every certified run).
* Randomised testing was limited by machine load to 50 instances and 130 inner-solver instances.  A
  non-finding at this scale is evidence, not proof.
* The author's test suite was not run.  The regression test was replayed only through `protocol_intervals_compare.py`.
