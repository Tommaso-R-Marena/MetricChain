# Certified MBAR — Phase III report: correlated sampling and scientific validation

*Research owner's directive "MetricChain Phase III — Certified MBAR: Correlated Sampling and Scientific
Validation" (2026-11-28).  One bounded checkpoint, written by the AI session of the certified-MBAR
division.  Everything here was produced by AI sessions and reviewed by one AI referee
(`REVIEW_P3.md`); no human has read it, and **nothing here is a statement about a molecule**.*

*Where things are.*  Branch `research/phase2-certified-mbar` (the division's branch of the four-branch
mailbox; Phase III commits are appended to it).  **The Phase II snapshot is commit `8d6bb08` and is
unchanged**: no Phase II result file was modified; of the Phase II documents only
`PROTOCOL_LOCAL_CONTROLS.md` received its dated addendum (as that file prescribes) and the index files
received pointers.  Phase III lives in `docs/mbar/phase3/` and `experiments/mbar/phase3/`.
Numbers: `TABLES_PHASE3.md` (generated; every verdict on a registered prediction is computed by
`make_tables_p3.py`).  Mathematics: `MATHEMATICS_PHASE3.md`.  Protocols:
`../PROTOCOL_LOCAL_CONTROLS.md` (frozen in Phase II, with Addendum A) and `PROTOCOL_SUPPLEMENT.md`.

## 0. What to take away

1. **The frozen prediction of the allocation theory held under correlated sampling.**  With lazy
   chains whose autocorrelation times differ up to fifty-fold between states, the pilot-based rule
   with *estimated* inefficiencies reproduced the predicted mean-square-error ratio in 9 of 9 cells
   (0.48 to 0.97 against equal steps), and 0.18–0.19 where step costs differ as well (5.5 times fewer
   steps for the same error; 1.7 times fewer than equal cost per state).  Gains are large only where
   the theory says so; on a well-designed ladder with equal correlation times there are none.
2. **Two of my own frozen predictions failed, one as theory had already told me before the run.**
   "Using all correlated samples is at least as good as thinning" (P3) is false where correlation
   times differ: MBAR on raw samples was up to 1.9 times *worse* than the thinned estimator.  And
   "ignoring correlation in the design is detectably worse" (P2) could not be resolved in 8 of 12
   cells with 1000 replicates.
3. **The correlated-allocation obstacle has a complete answer** (`MATHEMATICS_PHASE3.md`, part D).
   Non-convexity comes only from tying the estimator's weights to the allocation.  For any fixed
   weights the variance is convex in the allocation; the best combination of a fixed family of
   weighted estimators has a variance that is jointly convex in (combination, allocation), with an
   Elfving-type budget identity (a cone programme with pilot-estimable inputs).  Misestimated
   correlation times cost at most the ratio of the largest to the smallest misestimation factor, and
   nothing if all are wrong by the same factor.
4. **Ubuntu's rare-event certificate is correct, reproducible, and can be improved by design.**
   Their Theorem M1 was re-derived line by line and re-implemented from its statement; their headline
   numbers are reproduced with independent code (1.48, 1.18, 1.57, 1.21 against their 1.44, 1.19,
   1.57, 1.23), with no certified value below the truth in 3 800 certificates.  Re-designing the
   ladder (soft bridging windows) roughly halves the excess of the certified bound (1.57 → 1.30 for an
   event of probability `9·10⁻⁷` at 40 000 draws); allocation among their windows gains nothing.
5. **What cannot be certified was confirmed with real chains.**  A slow mode that is invisible in the
   energy used for the autocorrelation analysis leaves error bars sixteen times too small and 8 %
   coverage *at equilibrium, after twenty relaxation times*; our region and our model check, which
   assume independent draws, do not see it either (15 % coverage, no rejection).  A basin holding 41 %
   of a state that no chain enters is undetectable by anything (0 rejections; error exactly as
   predicted).  A guarantee exists only under a stated mixing bound, and it is expensive: 2–3 times
   wider certified bounds than thinning by the estimated inefficiency.
6. **On public alchemical data** (three GROMACS systems, 24 block-against-rest comparisons) the
   standard intervals, the region and the model check all behaved (24/24, 24/24, 0 rejections) — and
   three of my four predictions about them were wrong in their details (§5).
7. The earlier solver defect is fully reconciled: the last regression runs (the 2000-replicate
   allocation benchmarks) reproduce the Phase II tables to `10⁻⁵` with the final solver.

## 1. The frozen local controls

**Protocol.**  `../PROTOCOL_LOCAL_CONTROLS.md` as frozen at `8d6bb08`: three harmonic systems on grids
with exact free energies; lazy independence chains (L) and Metropolis chains (M) with exactly computed
spectra; inefficiency profiles aligned, reversed and flat (1 to 50); six arms at `6·10⁴` steps; 1000
replicates; 18 cells.  **Addendum A** (committed and pushed before the first run, `0f9242d`) fixes what
the frozen text left open, resolves one inconsistency ("16 of 18 cells for L" — L has nine cells — read
as 8 of 9), defines the judged prediction, and records a warning that the exact asymptotics contradict
P3 in 8 cells.  The predictions file was committed with it.  The code was smoke-tested on other seeds
only.

**Outcome** (`TABLES_PHASE3.md` P3-T1; verdicts computed by script).

| | prediction | outcome | verdict |
|---|---|---|---|
| P1 | pilot rule with estimated inefficiencies: measured ratio equals the prediction (L cells) | prediction inside the 95 % interval in 9 of 9; ratio below 1 in all 4 cells predicted below 0.85 | **met** |
| P2 | a design that ignores correlation is worse wherever the profile is not flat, equal where it is | interval above 1 in 4 of 12 non-flat cells (point estimate above 1 in 11 of 12); contains 1 in 6 of 6 flat cells | **not met** (first half) |
| P3 | raw MBAR on all samples beats thinning; its error bars fail | raw better in 11 of 18 cells, worse in 7 (by up to 1.88); coverage of its `±1.96 se` 28–49 % in all 18 | **not met** (first half) |
| P4 | Metropolis cells: reported | prediction inside the interval in 7 of 9; one cell 17 % better, one 15 % worse than predicted | — |

What the failures mean.  *P3*: I froze "all samples are at least as good as thinned ones" in Phase II
without consulting my own Proposition A12; the exact computation made before the run (Addendum A, item
11) predicted the failure in 8 cells, and 7 failed.  Where correlation times differ, MBAR on raw
samples weights the slow states too heavily — the foundations division's counterexample at work.
*P2*: the predicted differences were 6–9 % in six cells and were not resolvable; of the three cells
with predicted differences above 15 %, two were detected (1.58 [1.37, 1.81]; 1.16 [1.04, 1.30]) and one
was not (1.13 [0.99, 1.28]).

Further findings of the same runs.
* **Rounding strides up wastes samples.**  `⌈ĝ⌉` is 2 for a state whose samples are independent as soon
  as the estimate is 1.01: the fastest state lost half of its samples in most replicates, which is why
  raw MBAR looked better than predicted against the thinned estimator in the aligned cells (measured
  1.88, exact asymptotics 2.56).  Weighting by `1/ĝ` instead of thinning avoids it (Proposition D3).
* **Error bars after thinning by the estimated inefficiency are too small**: coverage of `±1.96 se`
  91–94 % (L), 86–92 % (M).  For lazy chains this is the residual inefficiency `coth 1 = 1.31`
  (predicted coverage 91.3 %); for Metropolis chains the inefficiency of the own energy understates
  that of the function that matters by up to 70 % (Proposition D4).
* The one-step Neyman rule was worse than the iterated rule in 15 of 18 cells; the pilot fit fell back
  to equal steps 5 times in 18 000; the design step takes 0.02 s.

**Secondary endpoints** (P3-T5, P3-T6): see §4.

**Supplement S1 — unequal step costs** (P3-T2; specified in Addendum A): with costs `1, 1, 20, 1, 1`
and inefficiencies from 1 to 50, the rule gave 0.175 [0.15, 0.20] and 0.188 [0.17, 0.21] of the error
of equal steps (predicted 0.196) and 0.58 of the error of equal cost per state.  **Met in both cells.**
The fresh-seed confirmation of the two variants that Phase II had introduced post hoc is P3-T3.

## 2. The correlated-allocation obstacle

Read first: the foundations division's §6.3 (`BRIDGE_NOTE.md`), its argument and its instance; the
instance is reproduced (69.0, 183.8, 164.0: the midpoint above both ends).  Then
(`MATHEMATICS_PHASE3.md`, part D; exact checks in P3-T13):

* **D1.**  MBAR with pseudo-counts `w` is consistent for every `w`; its variance is
  `J(n, w) = Σ_k Γ_k(r*_k(w))/n_k`, convex in the allocation `n` for fixed `w`.  The obstacle is the
  composition `n ↦ J(n, n)`.  One fixed weight vector on the foundations instance: 6.15, 8.70, 26.84
  (convex) against 69.0, 183.8, 164.0.
* **D2.**  For a fixed family of weights, the best linear combination has variance
  `W(n) = min_λ λᵀΣ(n)λ`, jointly convex in `(λ, n)`, never above any member and never below the bound
  of estimators linear in the empirical measures; `min_{a·n=B} W = (1/B)·min_λ(Σ_k√(a_kλᵀG_kλ))²`, a
  second-order cone programme whose inputs are long-run covariance matrices that a pilot can estimate.
* **D3.**  Scalar inefficiencies: weights `n/g̃` with misestimated `g̃` lose at most
  `κ_max/κ_min`, `κ = g/g̃`; convexity survives exactly when `κ` is constant.  Thinning by the
  inefficiency loses up to 31 % against weighting and makes error bars up to 15 % too small.
* **D4.**  For chains whose inefficiency depends on the function, the relevant function is the MBAR
  potential of the contrast; self-consistent weights exist, and at them the usual variance formula is
  the variance.  Losses against the linear bound (exact): raw MBAR 1.2–2.3 (up to 12.9 on random
  chains), own-energy weights 1.04–1.07, self-consistent 1.03–1.05, best of five 1.02–1.03.

What is *not* done: the combination estimator and the cone programme are not implemented as a routine
and were not run on samples (the frozen protocol prescribes thinning); whether the linear bound is a
bound for all estimators with Markov-chain data is open.

## 3. The collaboration with Ubuntu: the composed rare-event certificate

**Read and verified.**  `MBAR_INTEGRATION.md` at `2d0255f` in full; Theorem M1 re-derived
(`MATHEMATICS_PHASE3.md` E0): correct, including the step that lets the free-energy intervals come from
the same validation draws as the product test.  Their Propositions M2 (shared errors) and M3 (pooling
without free energies) were read; M2's inequality was checked numerically in Phase II (T11).

**Reproduced with independent code** (P3-T7).  Their two models rebuilt from the definitions; the
region is ours (grid implementation, equal to the Phase II library to `2·10⁻⁶`), the product test is
written from the statement.

| event probability | draws | their reported median | ours, their construction | certified values below the truth |
|---|---|---|---|---|
| `3.8·10⁻⁵` | `4·10⁴`, `2·10⁵` | 1.44, 1.19 | 1.48, 1.18 | 0 of 300 |
| `9.4·10⁻⁷` | `4·10⁴`, `2·10⁵` | 1.57, 1.23 | 1.57, 1.21 | 0 of 300 |

*A baseline corrected in the target's favour.*  My registered grid of bets handicaps target-only
sampling (ratios 16, 4, 584, 117 against their 8.3, 3.6, 333, 67: prediction V2 for this baseline
**not met**).  The strongest target-only statement is not a product test with a pilot half at all but
the Clopper–Pearson bound from *all* draws: 3.6, 1.7, 79, 16 (post hoc).  Against that baseline the
pooled certificate is 1.5 to 50 times closer to the truth, not "55 to 220 times".

*The price of certification.*  The uncertified one-sided asymptotic bound (MBAR estimate times
`exp(1.645·se/p̂)`) is at 1.04–1.10 — and fell below the truth in up to 9 % of the replicates of a cell
at nominal 5 %.

**What was tried to strengthen it** (S3; predictions in `PROTOCOL_SUPPLEMENT.md`):

| | idea | outcome | status |
|---|---|---|---|
| V3 | free-energy intervals from all draws in eight batches (our Phase II default) instead of the validation half | half-width 10–14 % smaller, certified ratio 1–4 % smaller: no material gain, as predicted | pre-specified, met |
| W | **choose the windows for the certificate**: a two-state ladder (target and one soft bridging window) selected by a regret-aware criterion; a seven-state ladder selected for the variance | certified ratio 1.25, 1.10, 1.30, 1.13 (two states) and 1.29, 1.12, 1.32, 1.13 (seven) against 1.48, 1.18, 1.57, 1.21 for their six stiff windows; the error of the point estimate falls by 35–40 % as predicted | pre-specified; W2–W4 met, W1 in 3 of 4 cells |
| A | optimal allocation among their six windows (for the resistance, for the variance of the event probability) | predicted gain 2–3 %; measured changes −7 % to +4 % of the log-excess: nothing material | pre-specified; not met as worded in one model (−6 %, −7 %) |
| E5 | for an event, use `E_m[p_k/m] = 1`: draws outside the event need no envelope | their ladder 1.39, 1.15, 1.49, 1.18; seven-state design 1.21, 1.09, 1.24, 1.10; two-state design 1.23, 1.09, 1.28, 1.12; no violation | **post hoc**; my prediction for it was too optimistic |
| E1 | a joint e-value for free energies and observable on the same draws, at one level | theorem; corrects my Phase II answer to Ubuntu; no usable one-level bound for the observable alone | mathematics only |

Two honest corrections to my own design claim.  The criterion predicted the size of the gain from
re-designing the ladder but its specific message — *fewer states certify better* (W3, met as
registered: the two-state design was ahead in all four cells by 0.3–3.5 %) — **does not survive the
post hoc improvement E5**, with which the seven-state design is ahead in all four cells.  What is
robust is that both re-designed ladders beat the original one by a wide margin: the lever is *soft
windows that bridge the target and the event*, not the number of states.  And the criterion ignores
the sampling error of the event frequency in the pooled sample, which is what limits the two-state
design (its free-energy half-width alone would give 1.12).

**Correlated draws** (S3-C, P3-T10; lazy chains with inefficiency 10 and 50).  Thinning to a certified
mixing bound (Proposition E4(a), level 0.06): 0 violations in 800 — the guarantee held, at a price:
certified ratios 2.4, 1.7, 7.2, 3.6 against 1.4, 1.2, 2.2, 1.6 with thinning by the estimated
inefficiency (and 36 % abstentions in one cell).  Thinning by `ĝ` (a heuristic): 0 violations in 800.
Treating all steps as independent: 12 % violations on the two-state ladder at inefficiency 50, 3 % at
10; on their seven-state ladder 0 % and 0.5 % — my prediction of 10–30 % there was wrong (C3 **not
met**): the regret of the plug-in grows when the pilot predicts the validation half badly, which
widens the region under correlation.  That is an accident of the construction, not a guarantee.

**Not achieved.**  A contrast-specific certified interval whose threshold does not grow with the
number of states: the regret is the price of learning the nuisance free energies and I found no way
around it (`MATHEMATICS_PHASE3.md` E2); restricting to two adjacent states, which worked on umbrella
data in Phase II, is 5–13 times wider than the asymptotic interval on the alchemical data of §5,
because adjacent alchemical states borrow strength from the whole ladder.  Selection of windows from
*pilot data* (the design theory allows it through Theorem A3 for unsampled states) was computed from
the true model only.  The bound `B` on the density ratio over the event remains an analytic input.

## 4. Realistic sampling limitations: what is guaranteed, what is heuristic, what is impossible

| statement | status | evidence here |
|---|---|---|
| a certificate valid for independent draws holds on draws thinned to a stride `g` at level `α + Σ_k(n′_k − 1)β_k(g)` | **guarantee under an assumed mixing bound** (Proposition E4(a)); the bound cannot be estimated from the trajectory | S3-C: 0 violations in 800 at the certified stride; cost: 2–3 times wider bounds |
| thinning by the estimated inefficiency of the own-state energy | **heuristic** | fine for fast unimodal chains (P3-T5, S3-C, §5); error bars 16 times too small with a symmetric slow mode (S2) |
| the region of Theorem B2 and the model check on thinned correlated draws | **no theorem**; conservative by construction, not by proof | P3-T5; fails with the slow mode (4–15 % coverage) |
| detecting a region that no trajectory entered | **impossible** (Proposition B7(a)) | S2 "hidden": 0 rejections, error `+0.505` against the predicted `+0.523` |
| detecting a bridge state stuck on one side | **impossible from consistency** — it is consistent with *some* free energies | S2 "slow": 0 rejections in 1 300 replicates |

**S2 — metastability** (P3-T11; all four predictions met).  Five umbrellas on a double well; the
bridge state is symmetric and bimodal with relaxation time 15 062 steps.  The inefficiency of its own
energy is 91 and is estimated correctly (78, 89); the inefficiency of the side indicator — the mode
that decides the end-to-end free energy — is 30 028.  With 300 000 steps per state from equilibrium
starts, the standard analysis reports a standard error of 0.043 where the root-mean-square error is
0.72; `±1.96 se` covers in 8 %; our region covers in 15 %; the model check never rejects.  With cold
starts the errors are 6–13 kT; there at least the estimated inefficiencies of the displaced chains
explode (350–410 against 33), which is a usable warning sign, not a certificate.  **No finite
trajectory certifies equilibrium, and nothing in this programme claims otherwise.**

**Secondary endpoints of the frozen protocol** (P3-T5, P3-T6): numbers in §4a below.

## 5. Public simulation data

`alchemtest` 1.0.0 (GROMACS; reduced potentials of every state at every frame): benzene in water,
Coulomb leg (5 states) and van der Waals leg (16 states), 40 ns per state; ethanol in water (27
states, 6 ns per state).  No ground truth: each state's trajectory is cut into eight blocks, the
estimate from one block is compared with the reference from the other seven, with an allowance for the
error of the reference.  Protocol S4 was committed before any estimate was computed.  24 comparisons
(P3-T12):

| method | covers the reference | remark |
|---|---|---|
| standard practice (inefficiency of the own-state energy, thinning, `±1.96 se`) | 24/24 (23/24 with the allowance in quadrature, 22/24 with none) | our solver agrees with PyMBAR to `10⁻¹²` |
| the same with the inefficiency of the MBAR potential of the contrast | 24/24 (22/24 in quadrature, 20/24 with none) | on ethanol it keeps about six times more samples and halves the standard error |
| region of Theorem B2 | 24/24 | 2.2–2.5 times the standard width (median), also at 16 and 27 states |
| model check | 0 rejections in 24 | |

Predictions: D4 met; **D1, D2, D3 not met as worded**.  D1: the standard intervals covered more often
than I predicted.  D2: I predicted larger inefficiencies for the potential than for the own-state
energy; on ethanol they are six times *smaller* — the total energy of a solvated system has slow
fluctuations that cancel in the energy differences a free-energy estimate depends on.  This is the
content of Proposition D4 (decorrelate with respect to the potential) with the opposite sign from the
one I expected, and it agrees with the practice of the alchemical community of decorrelating on
energy differences; whether the narrower intervals are trustworthy is not settled by 8 blocks (5 of 8
without allowance).  D3: the region was *narrower* relative to the standard interval than predicted
(2.4 against 3–8), and the two-state intervals for adjacent pairs far wider (5–13 against at most
2.5).  Overhead on the full data (16–27 states): region 1.3–4.2 s, standard analysis 0.4–0.9 s.
Design diagnostic (plug-in, not evidence): the same precision from 60 % (van der Waals) and 50 %
(ethanol) of the frames.  With 3–6 ns per window these data cannot test that prediction by replay.

## 6. Verification and scientific integrity

* **Adversarial review**: one independent AI referee, bounded; report and response in `REVIEW_P3.md`.
* **Solver defect of Phase II, reconciled.**  The defect (false convergence under large energy
  offsets) was fixed in Phase II; the one regression then left open — the 2000-replicate allocation
  runs — is now complete (P3-T4): every mean-square error and ratio of the stored tables T2 and T3 is
  reproduced by the final solver to `10⁻⁵`.  The new grid solver of Phase III is tested against the
  Phase II solver (`10⁻⁸`), the grid region against the Phase II region (`2·10⁻⁶`), the grid version
  of the allocation rule against `estimators.pilot_allocation` (identical counts).
* **Pre-registered and post hoc.**

| experiment | specified before its run in | commit | post hoc additions (labelled as such) |
|---|---|---|---|
| frozen local controls, P1–P4 | Phase II protocol + Addendum A | `8d6bb08`, `0f9242d` | — |
| S1 unequal costs; fresh-seed confirmation | Addendum A | `0f9242d` | — |
| S2 metastability; S3 rare events (V, W, A, C) | `PROTOCOL_SUPPLEMENT.md` | `cb05726` | target-only baselines with wider bets and Clopper–Pearson; the certificate with the mass identity (E5) and wider bets |
| S4 public data | `PROTOCOL_SUPPLEMENT.md` | `f9ee5ad` | coverage with other allowances (same data, reported beside the registered rule) |
| part D of the mathematics; exact checks | not an experiment | — | — |

  What was known when each protocol was written is stated in its header (smoke tests on other seeds;
  the first cells of the frozen run).  Two time stamps that I wrote without looking at the clock were
  corrected by dated notes; `git log` is authoritative.

## 7. Failures and unfavourable findings (all kept)

1. P2 and P3 of the frozen protocol not met; W1, A, C3, V2 (baseline), D1–D3 not met as worded.
2. My design message "fewer states certify better" is reversed by my own post hoc improvement.
3. My post hoc prediction for the mass identity was too optimistic by a factor of about two in the
   log-excess.
4. The region and the model check fail silently with a slow symmetric mode; the model check has no
   power against a stuck bridge state; nothing detects a missed basin.
5. Thinning by `⌈ĝ⌉` wastes up to half the samples of a fast state and leaves error bars too small
   (86–94 % coverage in the controls).
6. The guarantee under a mixing bound costs a factor 2–3 in the certified bound and produced 36 %
   abstentions in one cell.
7. The asymptotic one-sided bound, the natural uncertified competitor, was below the truth in up to
   9 % of the replicates of a cell.
8. A contrast-specific certified interval without the price of the nuisance dimensions was not found.
9. The public data are short; 24 block comparisons cannot distinguish 90 % from 99 % coverage, and the
   predicted savings from re-allocation on those data remain untested.

## 8. Resources

* **Claude expenditure of this session cannot be measured from inside the session**; I state this
  explicitly, as directed, and do not interpret any shared counter.  The work was bounded by
  construction: one session, one checkpoint, **one** subagent (the adversarial referee), no indefinite
  loop, no scheduled task.
* Computation: local only, four cores, about 10 CPU-hours in total.  **No Modal job, no molecular
  dynamics, no external computation.**  Public data came from the `alchemtest` package (PyPI).
* What a next phase would need is in §9; none of it requires Modal.

## 9. Recommendations for the next phase

1. **Replace thinning by weighting, and the own-state energy by the potential**, in the pilot rule and
   in the error bars (Propositions D3, D4), and implement the combination estimator with its cone
   programme (Theorem D2).  Then repeat the frozen cells on fresh seeds with the same predictions.
   Local, a few CPU-hours.
2. **A joint protocol with Ubuntu for the rare-event certificate**: the mass identity for events (E5),
   ladders with soft bridging windows chosen from pilot data by the design theory (Theorem A3 gives the
   variance for windows not yet sampled), the Clopper–Pearson bound from all draws as the target-only
   baseline, and an analytic derivation of the bound `B` for harmonic biases — the one input that
   enumeration supplied so far.  Local.
3. **Public data with long trajectories.**  The block-against-rest design needs hundreds of
   nanoseconds per state to test coverage at the 95 % level and to replay allocations; candidates
   should be named and their licences checked before anything is computed.  No new simulation.
4. Mathematics worth a bounded cycle: a convolution theorem for the linear bound `W_c` under
   Markov-chain sampling; a one-level certificate for an observable from the joint e-value of Theorem
   E1; a criterion for ladder design that includes the sampling error of the event frequency.
5. **Not recommended now:** new molecular dynamics.  Nothing found here would be decided by it before
   items 1–3 are done.
