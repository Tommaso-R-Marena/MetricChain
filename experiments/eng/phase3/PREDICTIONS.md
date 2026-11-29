# Phase III — designs and predictions, written before any Phase III run

*Written 2026-11-28 at about 20:25 UTC (the commit that first contains this file is the record), after
directive D-13 and before any script of this directory was run.  Nothing below may be
changed after the first run without a dated note here; anything added afterwards is reported as post
hoc.  One AI session.  Two things were known when this was written and are not predictions: the Phase II
tables (`../phase2_mbar/results/`), and Division 9's statement that on the public umbrella data its
joint region is 4.6–7.1 times wider than the asymptotic interval.*

The question of the checkpoint: do the rare-event improvements of `docs/engineering/phase2/MBAR_INTEGRATION.md`
correspond to a useful capability?  The experiments are chosen so that the answer can be "no".

## Common conventions

* Models R10 and R14, grid, windows, events `barrier` and `right`: those of Phase II
  (`../phase2_mbar/multistate_certificate.py`).  Envelope ratio `Γ ∈ {1, 3}` (energy error of the target
  of at most `½ ln Γ`); a bound `u` on an event probability of the model state becomes
  `Γu/(Γu + 1 − u)` for the class, for every method.
* Every method is an upper bound at total error level 0.05.  Certified pooled method: `α_f = 0.02` for the
  free energies and `δ = 0.03` for the sign test; single-state and oracle methods: `δ = 0.05`.
* **Cost** is the total number of draws (independent-draw experiments) or of chain steps (experiment D),
  *including every pilot*; methods that need no pilot use all of it.  Reported for each method: median and
  90th percentile of bound/exact value, fraction of wrong bounds (below the exact value), fraction of
  runs without a usable bound (trivial bound, abstention), and CPU seconds of the analysis per run.
* Seeds: `numpy.random.SeedSequence([20261129, experiment, cell])`, one child per repetition.

Methods:

| name | what it is | certified? |
|---|---|---|
| CP | Clopper–Pearson upper limit from draws of the target state only, all of the budget, no pilot | yes (binomial) |
| T | Phase II target-only betting certificate (half of the budget is its pilot) | yes |
| L-all | Phase II pooled certificate: equal counts, half of the draws as pilot, likelihood-ratio region, product test | yes (Theorem M1) |
| ORACLE | the pooled product test with the *exact* free energies, exact bound `B`, no pilot | yes, but uses knowledge nobody has; a floor for any envelope method |
| MBAR-asym | multistate estimate from all draws, delta-method standard error of `ln p̂`, limit `exp(ln p̂ + 1.645 se)` | no |
| MBAR-boot | the same estimate, percentile bootstrap stratified by state, 200 resamples, 95th percentile | no |

The imported interval G2 (Phase II: 57 to 1 600 times the exact value) and Division 9's B6 (same floor,
by its own statement in MBAR-MSG-0003 §4) are not rerun.

## A. Baselines on independent draws

Cells: (R10, R14) × `barrier` × `Γ ∈ {1, 3}` × `N ∈ {4·10⁴, 2·10⁵}`; R10 × `right` × `Γ = 1` × `N ∈ {4·10³, 4·10⁴}`.
300 repetitions per cell.

* **PA1.**  CP gives medians near 3.1 and 1.7 (R10) and near 79 and 16 (R14) at the two budgets (from
  the binomial law: a median of 1 and 7 hits on R10, none on R14).  So the comparator T of Phase II
  (8.3, 3.6, 333, 67) was *not* the strongest target-only method, and the advantage of the pooled
  certificate over the strongest certified target-only bound is about ×2.2 and ×1.5 on R10 and about
  ×50 and ×13 on R14 — not the ×6, ×3, ×220, ×55 that the Phase II table suggests.
* **PA2.**  L-all reproduces Phase II with new seeds: 1.43–1.57 at `4·10⁴`, 1.19–1.24 at `2·10⁵`, each within
  ±0.04; no wrong bound.
* **PA3.**  ORACLE: median between 1.03 and 1.12 in every `barrier` cell.  Hence at least two thirds of
  the logarithmic excess of L-all is the price of not knowing the free energies.
* **PA4.**  MBAR-asym: median between 1.03 and 1.15 in every `barrier` cell, and a fraction of wrong
  bounds between 2 % and 9 % (nominal 5 %).  That is: on well-overlapped ladders with independent draws
  the standard interval is two to four times tighter in logarithm than the certificate and is roughly
  calibrated.  **If this holds, the certificate does not beat standard practice in tightness; what it
  adds is the guarantee.**
* **PA5.**  MBAR-boot within 20 % of MBAR-asym in the logarithm of the median ratio, similar coverage.
* **PA6.**  For `right` (probability 0.27) CP is the best certified method: its excess over the exact
  value is at most half of L-all's.

## B. Small samples and weak overlap (independent draws)

R10, `barrier`, `Γ = 1`.  Ladders: `full` (the six windows), `gap1` (without the window at 0.40), `gap2`
(without 0.40 and 0.47).  `N ∈ {2 800, 14 000, 70 000}` split equally.  Methods CP, L-all, ORACLE,
MBAR-asym, MBAR-boot.  300 repetitions per cell.  The total-variation distances between neighbours
are reported with the results.

* **PB1.**  L-all: at most 5 % wrong bounds in every cell (the theorem; expected: none).  On the gap
  ladders at `N = 2 800` more than half of its runs give no usable bound.
* **PB2.**  MBAR-asym gives more than 10 % wrong bounds in at least one gap cell at `N = 2 800`, and so
  does MBAR-boot: where the overlap is carried by a handful of draws the standard intervals are too
  short, silently.  Failure of PB2 would mean that the guarantee buys nothing even there.
* **PB3.**  At `N = 70 000` on `full` the picture of A.

## C. Adaptive selection and allocation of windows

Wide ladder W12: the target and twelve windows at 0.30, 0.35, 0.40, 0.44, 0.47, 0.50, 0.53, 0.56, 0.60,
0.65, 0.70, 0.75 (the six of Phase II and six beyond the barrier, same stiffness).  `barrier`, `Γ = 1`;
R10 at `N = 4·10⁴` and `2·10⁵`, R14 at `4·10⁴`; 200 repetitions.  Every arm: half of `N` is the pilot;
likelihood-ratio region; the levels above.

* `C-eq`: equal allocation over the 13 states in both halves; all pooled.
* `C-sel`: the same draws; the analysis pools the sub-mixture chosen by rehearsal on the pilot among
  {all 13, target + six left windows, target only} (selection after sampling; allocation unchanged).
* `C-geo`: the designer's choice by geometry, not adaptive: only the target and the six left windows are
  sampled, equally, in both halves (the Phase II design).
* `C-ada`: pilot equal over the 13; validation fractions `s` minimising the plug-in asymptotic variance
  of `ln p̂(A)` computed from the pilot draws alone (`Θ(s) = O(s)^{1/2}(I − O(s)^{1/2} diag(s) O(s)^{1/2})^+ O(s)^{1/2}`,
  `O(s)_{ij} = Σ_n W_{ni}W_{nj}/Σ_l s_l W_{nl}`, with the event as an unsampled state; target fraction at
  least 0.05; states below 0.02 dropped); the certificate pools the states sampled in the validation
  half and takes the region from them.
* `C-ora`: as `C-ada` with `s` from the exact distributions: what a variance-based rule could do at best
  after an equal pilot.

* **PC1.**  `C-geo` equals L-all of Phase II within ±0.04.
* **PC2.**  `C-eq` is worse than `C-geo` by a factor 1.3 to 1.7 in the logarithm of the median ratio
  (dilution by 13/7 and twelve nuisance directions instead of six).
* **PC3.**  `C-ada` recovers at least half of the logarithmic gap between `C-eq` and `C-geo`; `C-ora` is
  within 10 % of `C-ada`.  `C-sel` recovers less than a quarter (selection after sampling cannot undo
  the dilution).
* **PC4.**  No adaptive arm beats `C-geo` by more than 10 % in the logarithm of the median ratio.
  In words: adaptive allocation repairs a ladder that contains irrelevant windows; it does not
  materially strengthen a ladder that was chosen by looking at the geometry.

## D. Correlated sampling, imperfect mixing, a missed region

R10, `Γ = 1`, events `barrier` and `right`.  Every state is sampled by a Metropolis chain on the grid
(proposal: a uniform step of 1 to 10 grid points either way); `10⁶` steps per repetition, equally over
the seven states, first half of each chain the pilot, second half the validation part (ten strides
dropped between them); 200 repetitions.  The stride of state `j` is `⌈c·ĝ_j⌉`, `ĝ_j` the statistical
inefficiency of the coordinate estimated from the pilot half (initial positive sequence), `c ∈ {0, 1, 3}`
(`c = 0`: every step is used as if independent).  Methods: L-all on the thinned draws; MBAR-asym on the
same; CP from a target-only chain of `10⁶` steps thinned in the same way; and L-all on *independent*
draws with the same retained counts ("matched").

**D1, stationary and mixing.**  Every chain starts from an exact draw of its state; the target chain
also proposes, with probability 0.5, a uniform point of the grid, so that it crosses the barrier.

* **PD1.**  `c = 0`: L-all gives more than 15 % wrong bounds for `barrier`.  The theorem's hypothesis is
  independent draws, and without it nothing is guaranteed.
* **PD2.**  `c = 1`: at most 5 % wrong; the median ratio is within 20 % (in logarithm) of the matched
  independent run.  `c = 3`: at most 5 % wrong and wider.
* **PD3.**  Counted in steps, correlation costs the certificate the factor `ĝ` (a few tens here) exactly
  as it costs every other method: no relative loss, no relative gain.

**D2, a trapped target chain.**  As D1 with `c = 1`, but the target chain has only local moves and starts
in the left well (1 000 steps discarded).  It does not cross a barrier of 10 kT in `10⁶/7` steps: the
right well, 27 % of the probability, is visited by no state.

* **PD4.**  `barrier`: L-all gives at most 5 % wrong bounds, and its median ratio is that of D1 times
  1/0.727 = 1.38 within 10 %: an upper bound for an event inside the sampled region errs on the safe
  side, because the missed mass can only have been attributed to the sampled region.
* **PD5.**  `right`: every method, L-all included, returns a wrong upper bound in at least 95 % of the
  runs, without abstaining.  **No statistical certificate survives a region that no state visits**; a
  certified statement is conditional on the sampling hypothesis, and this hypothesis cannot be checked
  from the draws.
* Detection when another state does visit the missed region is Division 9's model check (its T6); it is
  not repeated here.

## E. Replay on existing public molecular data (no ground truth)

Umbrella sampling of the χ torsion of valine 111 in T4 lysozyme L99A, 26 umbrellas at 300 K, 501
snapshots each, 0.2 ps apart (PyMBAR example data, MIT licence; the copy on Division 9's branch,
`experiments/mbar/data/pymbar_umbrella/`).  The target is the *unbiased* torsion distribution, which no
umbrella samples: this needs an extension of Theorem M1 to an unsampled target (stated and proved in
`docs/engineering/phase3/`), in which the density ratio depends on the torsion alone, so the bound `B`
is a supremum over a one-dimensional range (taken on a grid of 0.01°).
Events, fixed here: the three eclipsed regions (χ within 15° of 0°, of 120°, of −120°) and the three
rotamer wells between them.  Strides `⌈c·ĝ⌉`, `c ∈ {0, 1, 3}`, per umbrella; first half of the retained
snapshots of each umbrella the pilot, second half the validation part.  Reported: certified upper
bound, MBAR estimate with its asymptotic and bootstrap upper limits, half-widths of the region, status.

* **PE1.**  With 25 nuisance directions and at most about 250 retained snapshots per umbrella and half,
  the certified bound exceeds the MBAR point estimate by a factor of at least 5 for the eclipsed
  regions at `c = 1`, and at least one of the six events gets no usable bound.  That is: **on real data
  of ordinary size the certificate as it stands is much looser than on the synthetic ladders.**
* **PE2.**  For the three wells the certified bound is within a factor 2 of the estimate, or trivial.
* No statement of correctness is possible on these data; the replay measures usability, not validity.

## F. The numerical step of the region

The ends of the likelihood-ratio intervals rest on a lower estimate of an infimum
(`multistate._min_tilted`) whose justification in Phase II assumed that the minimiser lies within a
fixed distance of the iterate.  A proven floor is derived in Phase III (third cumulant at most
oscillation times variance).  **PF1**: on all draws of experiment A the proven ends differ from the
Phase II ends by less than `10⁻⁶`; that is, no Phase II number depends on the unproven step.

## Dated notes (changes after the first runs)

**2026-11-28, about 20:37 UTC** — after smoke tests of `exp_ab.py` (6 repetitions per cell), `exp_c.py` (4
repetitions) and `exp_d.py` (6 repetitions at one tenth of the chain length), and before any full run.
Nothing above is changed; two arms are added and are post hoc.

* *Experiment D, arm `IIDR`.*  The smoke test showed that the trapped target chain of D2 also has a larger
  statistical inefficiency than the jumping chain of D1 (about 94 against 25), hence fewer retained
  target draws: PD4 ("D1 times 1.38 within 10 %") confounds two effects.  PD4 is left as written and
  will be judged as written.  The added arm draws independent samples with the retained counts of D2,
  the target from its law restricted to the left well — the law the trapped chain approximates.
  **PD6 (added)**: D2 and `IIDR` agree within 20 % in the logarithm of the median ratio for `barrier`,
  and `IIDR` is wrong for `right` in at least 95 % of the runs.
* *Experiment C, arms `C-cert` and `C-cert-ora`.*  The smoke test showed that the variance-optimal
  allocation spreads over eleven states on both sides of the barrier (asymptotic variance 70 against 83
  for equal allocation and 93 for the left ladder), while the certificate is tighter on the left ladder
  alone: the width of the region grows with the number of states.  The added rule minimises
  `(ln(1/α_f) + |S| − 1) × variance` over ladders `S` (the target with consecutive windows ending at
  the barrier from the left or from the right, or all states) with fractions optimised inside `S`,
  from the pilot (`C-cert`) or from the exact model (`C-cert-ora`).
  **PC5 (added)**: both are within 5 % of `C-geo` in the logarithm of the median ratio, and `C-cert`
  chooses a left ladder in at least 90 % of the runs.  That is, a rule that knows what the certificate
  pays for finds the geometric design again, and gains nothing material over it.

**2026-11-28, about 20:55 UTC** — after reading Division 9's supplementary protocol (its branch at
`cb05726`, `docs/mbar/phase3/PROTOCOL_SUPPLEMENT.md`, section S3-W), while experiments A–D were running and
before any of their results was looked at.

* *Experiment G (added): Division 9's sparse design with our code* (`exp_g.py`).  Its design B — the target
  and **one** window at 0.50 with a quarter of the stiffness of our ladder — on R10 and R14 at
  `N = 4·10⁴` and `2·10⁵`, 300 repetitions, the methods of experiment A.  We computed nothing about this
  design in advance.  The hypothesis under test is Division 9's own registered prediction W1: the median
  of `log(certified/exact)` is 0.47 times that of our six-window ladder at the same `N`, within ±25 %
  relative.  **PG1**: W1 holds with our implementation in all four cells (that is, medians near 1.19 and
  1.08 on R10 and near 1.22 and 1.10 on R14), with no wrong bound.  **PG2**: on this design MBAR-asym is
  also tighter than on the ladder, so the certificate remains two to four times wider than the standard
  interval in logarithm.  If PG1 holds, the answer to priority 5 is that the *choice of the windows*
  matters far more than the allocation among given windows (experiment C).

**2026-11-28, about 22:50 UTC** — written after (i) the full results of experiments A, C and D had been read,
(ii) Division 9's Phase III report and its message MBAR-MSG-0004 had been read (its branch at `3d145b3`),
(iii) the report of referee A (`docs/engineering/phase3/reviews/REFEREE_A_MATHEMATICS.md`) had been received,
and (iv) a 6-repetition smoke test of `exp_h.py`; before any full run of G, H or the post hoc arms of D, and
before any result of B or E existed.  Nothing above is changed.

* *Experiment E restarted.*  The first run was stopped after about two hours without any output: it ran
  with multi-threaded linear algebra on an oversubscribed machine.  No result of it was produced or seen.
  The script now runs single-threaded and prints its progress, and one thing is changed in the design:
  the statistical inefficiency — hence the stride and the number of validation snapshots — is estimated
  from the **first half** of each series only; the pilot is the retained snapshots of the first half, the
  validation part those of the second half.  (The first version estimated it from the whole series, so the
  validation counts depended on the validation part.  Referee A's finding F2(b) is that the theorem needs
  counts fixed given the pilot.)  PE1 and PE2 stay as written.
* *Experiment G is no longer blind.*  Division 9's own results for its design (medians 1.25, 1.10, 1.30,
  1.13; its prediction W1 met in three of four cells) were read before G was run, and the smoke test of
  `exp_h.py` on the same design gave 1.23, 1.11, 1.25, 1.13.  PG1 and PG2 stay as written and are judged as
  written.
* *Experiment H (added, post hoc): the one-sided summand* (`exp_h.py`).  Division 9's Proposition E5 — for
  an event, the draws outside it need no envelope, because the target's density ratio to the sampling
  mixture has mean one — and its extension to the envelope class (`docs/engineering/phase3/VERIFICATION.md`).
  Paired with the registered construction on the same draws (same pilot, intervals, declared bound, bets);
  the Phase II ladder and Division 9's soft design; R10 and R14; `N = 4·10⁴, 2·10⁵`; 300 repetitions; fresh
  seeds; oracle versions of both summands.  *Expectations, written after the smoke test and therefore not
  predictions*: on the ladder the new summand removes 8–20 % of the logarithmic excess of L-all for
  `barrier` (Division 9 reports 1.39, 1.15, 1.49, 1.18 against 1.48, 1.18, 1.57, 1.21), with no wrong bound;
  less than 10 % on the soft design; nothing material for `right`; the same at `Γ = 3`.
* *Experiment D, post hoc arms* (`exp_d_posthoc.py`).  PD1 was refuted: with every chain step used, L-all
  gave no wrong bound for `barrier` in 200 repetitions (4.0 % for `right`), while CP gave 20 % and MBAR-asym
  43.5 %.  The reading to be tested: the pilot fit, made from correlated draws, lies far from the optimum
  of the validation part, and this widens the region (median half-width 0.254, against about 0.06 for as
  many independent draws) — an accident of the construction, not a guarantee.  Division 9 reports the same
  observation and the same reading, unverified (its S3-C).  Arms, on the D1 chains (regenerated from the
  same seeds) and on new independent draws with the same counts, at `c = 0` and `c = 1`: `L-centre`, the
  registered construction with the *exact* free energies as the reference point of the region (no regret,
  so nothing widens it); `ORACLE`, the product test with the exact free energies (the sign test alone);
  and the one-sided versions.  **PD7 (added, post hoc)**: on the chains at `c = 0`, ORACLE is wrong for
  `barrier` in more than 15 % of the runs and L-centre in more than 5 %; on independent draws both are
  wrong in at most 5 %; at `c = 1` on the chains both are wrong in at most 10 %.

**2026-11-28, about 23:10 UTC** — after the full results of B and H had been read, and after both referee
reports; before any run of the experiment added here.

* *Experiment B2 (added, post hoc): nearly broken overlap* (`exp_b2.py`).  PB2 was refuted: on the gap
  ladders the standard intervals stayed calibrated (4–6 % wrong at `N = 2 800`), and the certificate was
  usable there, at 5 times the exact value.  So experiment B contains no case in which the guarantee was
  needed.  B2 looks for one: R10, the target and **one stiff window** at 0.50 (Phase II stiffness; the two
  states share `8.7·10⁻⁴` of their mass), `N ∈ {2 000, 8 000, 40 000}` split equally, so that the overlap
  is carried by 0.9, 3.5 and 17 expected draws per state; `barrier`, `Γ = 1`; CP, L-all, L-mass, ORACLE,
  MBAR-asym, MBAR-boot; 300 repetitions; nothing was computed about this design beyond the overlap.
  **PB4 (added, post hoc)**: at `N = 2 000` MBAR-asym or MBAR-boot returns a wrong upper limit in more than
  15 % of the runs; L-all and L-mass return none in any cell, and at `N = 2 000` they are unusable or above
  CP in more than half of the runs; at `N = 40 000` MBAR-asym is wrong in at most 9 %.  If PB4 fails at
  `N = 2 000`, the conclusion stands that no case was found in which the guarantee was needed.
* *Experiment E restarted a second time* (same note, about 23:10 UTC).  The restarted run again produced
  nothing in 16 minutes; the cause was found: the fitting routine of `p3lib` can spend minutes in its line
  search when a bootstrap resample brings it to the rounding floor (this costs time, not correctness, and
  explains the long bootstrap times of experiments A and B).  No result of E was produced or seen.  The
  script now fits with the Newton iteration of the new module `lrregion`, takes the intervals from that
  module (`lrregion.lr_intervals`: the same region with proven outer ends; on these data at `c = 0` it
  returned the same half-widths as the Phase II routine, 1.3 to 4.7, which was seen before this restart),
  and records two diagnostics: the largest difference between the fits of the two halves, and the regret
  of the pilot fit.  PE1 and PE2 stay as written.  Known before this restart, from the timing test of the
  interval routines: at `c = 0` the fits of the first and second halves of the series differ by up to
  2.4, and the half-widths relative to the first umbrella are 1.3 to 4.7 — so PE1 is no longer a blind
  prediction.

**2026-11-28, about 23:20 UTC** — after the results of E, B2 and the post hoc arms of D had been read; before
any run of the arm added here.

* *Experiment E, post hoc arm: a sub-ladder chosen by the pilot* (`exp_e_sub.py`).  On the public data the
  certificate with all 26 umbrellas is 78 to 7 000 times the estimate or abstains (PE1 held, far beyond
  its factor 5).  Is that the price of 25 nuisance free energies?  The arm pools, for each event, only the
  umbrellas on the shorter arc between the event and the densest part of the unbiased ensemble (rule in
  the script; geometry and pilot only), with the region of that subset.  **Expectation, not a blind
  prediction**: the certified bound falls by a factor 3 to 30 where the full ladder gave a value, and is
  still more than 5 times the estimate for every eclipsed region at every stride.

**2026-11-29 (directive D-14, stage 0a)** — this note was written at about 05:45 UTC, after the run; the
registration itself is the commit named here, not this note.

* *Stage 0a of `docs/engineering/phase3/PROPOSAL.md`* has its own frozen protocol,
  `experiments/eng/phase3/stage0a/PROTOCOL.md`: events, pilot-selection procedure, comparison methods,
  decision criteria and eleven predictions (Q1 to Q11), with the script that evaluates them.  It was
  committed as `bac2ccb` and pushed by 03:47:36 UTC; the run started at 03:47:51 UTC and recorded that
  commit.  What was known at the freeze (an enumeration of the population; a rehearsal on a synthetic
  stand-in population) is listed in its section 8.
* *Outcome* (`docs/engineering/phase3/STAGE0A.md`): six of the eleven predictions held (Q1, Q3, Q5, Q8, Q9,
  Q10); five did not hold as written (Q2, Q4, Q6, Q7, Q11).  The first clause of the proposal's gate is not
  met.
