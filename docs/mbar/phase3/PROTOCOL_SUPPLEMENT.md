# Phase III — supplementary protocols S2 and S3 (written before their runs)

*2026-11-28 (S2 and S3 committed at 20:39 UTC in `cb05726`, S4 added later the same day; `git log` is
authoritative; a first version of this line gave a time written without looking at the clock);
committed before any registered run of the experiments below.  These experiments are **not** part of the protocol frozen in Phase II
(`../PROTOCOL_LOCAL_CONTROLS.md`); they are specified here in advance, with predictions, so that their
outcomes are not post hoc.  What was known when this was written: the first four cells of the frozen
local controls (lazy chains, bottleneck system); population-level computations (exact, no simulation)
quoted below; and smoke tests of the code of S2 and S3 with four replicates on other seeds, which show
orders of magnitude only.  Code: `experiments/mbar/phase3/rare_event.py`, `rare_experiments.py`,
`rare_designs.py`, `metastability.py`.  Seeds: `(8000 + r, cell)` for S3, `(9000 + r, cell, state)` for S2.*

## S3. The composed rare-event certificate of the certified-inference division (their Theorem M1)

Their note (`docs/engineering/phase2/MBAR_INTEGRATION.md` at `2d0255f`) was read in full and Theorem M1
re-derived (`PHASE3_REPORT.md`).  Their two models (double wells on 1000 points, target state and six
stiff harmonic windows; event `0.45 ≤ x ≤ 0.55`, probability `3.786·10⁻⁵` in R10 and `9.435·10⁻⁷` in R14) are
rebuilt from their definitions; nothing of their code is used.  Certificate: all states pooled, half of
each state's draws as pilot, levels 0.02 (free energies) + 0.03 (product test), bets `2^{−r}/B`,
`r = 1…14`, `B` = 4 times the largest pilot value of the density ratio on the event.  Reported for
every cell: median of certified value / exact value, the number of certified values below the exact
one, abstentions, the half-width of the free-energy interval of the last state, and as an **uncertified
comparator** the MBAR estimate times `exp(1.645·se/p̂)` (a one-sided asymptotic 95 % bound).

**V — reproduction with independent code** (their ladders; `N = 4·10⁴`, 200 replicates; `N = 2·10⁵`, 100).
* V1 (soundness): in every cell and for every certified method at most 5 % of the certified values are
  below the exact probability.
* V2: with the region on the validation half and the plug-in from the pilot (their construction), the
  median ratio is within 15 % of their 1.44 and 1.19 (R10) and 1.57 and 1.23 (R14); target-only
  sampling within 30 % of their 8.3, 3.6, 333, 67.
* V3: the region of our Theorem B2 on **all** draws in eight batches (the default of Phase II) is *not*
  materially tighter here: median half-width within ±20 % and median ratio within ±10 % of the split
  region.  Reason, written before the run: with a training fraction `φ` the squared half-width scales
  like `ln(1/α_f)/(1−φ) + d/φ`, `d = (K−1)/2` the regret per unit of sample ratio; its minimum
  `(√ln(1/α_f) + √d)²` is attained near `φ = ½` for seven states at level 0.02, and the eight-batch
  scheme pays `d·(1 + ½ + … + 1/7)` on seven eighths of the data, which is about the same.

**W — window selection by a regret-aware criterion.**  The proxy
`(√ln(1/α_f) + √((K−1)/2))² · N·Var(p̂)/p²` (`K` sampled states; variance from Theorem A3 with the target
measure of the event) is our heuristic for the squared certified half-width: the asymptotic variance
times the price of learning `K − 1` free energies.  A greedy search over a dictionary of windows
(centres 0.27–0.53 in steps of 0.01; stiffness `κ/8, κ/4, κ/2, κ`), at equal allocation, gives:

| | their ladder (7 states) | B: target + one window `(0.50, κ/4)` | C: target + six windows (greedy for the variance) |
|---|---|---|---|
| R14: `N·Var(p̂)/p²`, proxy | 138.9, 1912 | 59.0, 425 | 39.5, 544 |
| R10: `N·Var(p̂)/p²`, proxy | 93.2, 1283 | 39.8, 287 | 28.3, 389 |

* W1: the median of `log(certified/exact)` for B is 0.47 times that of their ladder at the same `N`
  (`√(425/1912)`, `√(287/1283)`), within ±25 % relative, in all four cells.
* W2: for C it is 0.53 (R14) and 0.55 (R10) times, within ±25 %.
* W3: B certifies at least as well as C (median ratio) in all four cells — **the certificate prefers the
  sparse design although the estimate prefers the rich one.**
* W4 (point estimate): root-mean-square error of `log p̂`: C/B = 0.82 (R14), 0.84 (R10); B/their ladder =
  0.65; each within ±15 %.
* W5: soundness as V1.

**A — allocation among their six windows** (`N = 4·10⁴`, 200 replicates).  The resistance-optimal and
the variance-optimal allocations (true model, mixed 75/25 with uniform) change the resistance of the
decisive contrast by 2–3 % only (`results/rare_designs.json`).  Prediction: **no detectable gain** —
median `log(certified/exact)` within ±5 % (relative) of the uniform allocation.

**C — correlated draws** (lazy chains with statistical inefficiency 10 and 50 for every function; R14;
their ladder with 114 280 steps per state and design B with 400 000; 200 replicates).  Three treatments
of the same trajectories: all steps as independent draws ("naive"); thinning by the estimated
inefficiency `⌈ĝ_k⌉`; thinning to a certified mixing bound, the smallest stride with
`Σ_k (n′_k − 1)·ρ^{stride} ≤ 0.01`.
* C1 (**guarantee**, Proposition B7(c) with the composed level): with certified thinning the fraction of
  certified values below the exact probability is at most `0.05 + 0.01`.  A rate clearly above it would
  mean an error in the proposition or the code.
* C2 (**heuristic**, no theorem): with thinning by `ĝ` the rate is at most 5 % in all four cells.
* C3: the naive treatment violates at inefficiency 50 (rate between 10 % and 30 % for both ladders) and
  stays within 6 % at inefficiency 10.
* Reported: the price of the guarantee (median ratio under certified thinning against thinning by `ĝ`).

## S2. Metastability, slow mixing, cold starts, a missed region

Umbrella-sampled double wells on 400 grid points, five states, Metropolis chains with exact spectra
(`results/metastability_exact.json`).  Analysis as practised: inefficiency of the own-state energy
(initial positive sequence), thinning by `⌈ĝ_k⌉`, MBAR, `±1.96·se`; in addition the region of Theorem B2
(eight batches, 0.05) and the model check of Theorem B5 (24-bin histogram predictor) on the thinned
samples.  **No theorem of ours covers these uses**; the experiment measures them.

*Model "slow"* (barrier 12, bias stiffness 18, proposals within ±4 points): relaxation times
55, 316, **15 062**, 316, 55 steps.  The central state is symmetric and bimodal: the inefficiency of
its own energy is **91**, that of the indicator of the side is **30 028**.  Cells: 3 000, 30 000 and
300 000 steps per state from equilibrium starts (300, 300, 100 replicates); 3 000 and 30 000 steps
with every chain started at `x = −1` and no burn-in ("cold").
*Model "hidden"* (barrier 4, stiffness 6, proposals within ±20 points, plus a narrow basin at `x = 1.9`
that holds 40.7 % of the last state and 3.5 % of the fourth): chains start in equilibrium outside the
basin; 30 000 steps per state.

* M1 (failure of the effective-sample-size approximation at equilibrium): in "slow" with equilibrium
  starts the median `ĝ` of the central state is within a factor 2 of 91 at 30 000 and 300 000 steps —
  more than a hundred times below the inefficiency of the mode that decides the end-to-end free
  energy.  Hence, after thinning, the asymptotic interval of the end-to-end difference covers in less
  than 50 % at all three lengths, and the region covers all free energies jointly in less than 60 %.
* M2 (no power): the model check rejects in at most 10 % of the replicates in all five cells of "slow":
  a bridge state stuck on one side is consistent with *some* free energies.
* M3 (cold start): root-mean-square error of the end-to-end estimate above 1 kT and asymptotic coverage
  below 20 % at both lengths; the estimated inefficiencies of the two states that start far from their
  equilibrium are at least five times their equilibrium values (33 and 23) — a cold start is at least
  visible in the own energy, the symmetric slow mode is not.
* M4 (missed region; Proposition B7(a)): no trajectory enters `x > 1.6` in at least 95 % of the
  replicates; the median error of the end-to-end estimate is within 0.1 of the predicted `+0.523`;
  asymptotic coverage and joint coverage of the region are at most 5 %; the model check rejects in at
  most 5 %.

## S4. Public molecular simulation data: uncertainty estimates against a long-run reference

*Added on 2026-11-28 after the main run of the frozen local controls had finished and before any free
energy, interval or inefficiency was computed from these data (only the sizes of the files had been
looked at).  No trajectory is generated; no Modal job.*

*Correction, 2026-11-28, 22:08 UTC — found when the file times were checked for the final report;
nothing else in this section is changed.  "After the main run of the frozen local controls had
finished" is **not accurate**.  This section was committed at 20:58:59 UTC (`f9ee5ad`), when 17 of the
18 frozen cells had finished; the analysis of the public data ran from 21:00:28 to 21:01:45 UTC; the
last frozen cell finished at 21:00:59, and the two supplementary cells of S1 at 21:03:40 and 21:06:08.
The public-data work therefore overlapped the end of the frozen run by a few minutes instead of
following it, which is not the order the Phase III directive prescribes.  Neither computation could
influence the other: code, seeds and criteria of the frozen run were fixed at 20:20 UTC and its
verdicts are computed by a script; and the second half of the sentence above stands — the three
commands run on the public data before the commit printed only the list of data sets, the numbers of
windows, frames and columns, and the time axes (session transcript, 20:56–20:58 UTC).  One more
disclosure: these are tutorial data sets whose free-energy estimates appear in public documentation
that an AI session may have met in training; the predictions below concern coverage, inefficiencies
and widths, not those values.*

**Data.**  `alchemtest` 1.0.0 (the test data of the `alchemlyb` project; real GROMACS simulations with
the reduced potentials of every state stored at every frame): benzene in water, Coulomb leg (5 states,
4001 frames of 10 ps per state) and van der Waals leg (16 states, 4001 frames); ethanol in water (27
states, 3001 frames of 2 ps).  The absolute-binding set of the same package (1001 frames per state) is
too short for the design below and is left out.  There is no ground truth.

**Design (block against rest).**  Each state's trajectory is cut into 8 consecutive blocks.  For block
`b`, the *estimate* uses block `b` of every state and the *reference* uses the other seven blocks.
Target: the end-to-end free-energy difference of the leg.  A method "covers" in block `b` if its
interval, **widened by 1.96 standard errors of the reference** (allowance for the error of the
reference; asymptotic error after thinning), contains the reference.  3 systems × 8 blocks = 24
estimates: a small sample, reported with exact binomial intervals.  Blocks of one trajectory are not
independent of each other in the presence of slow modes; this is a check on real data, not a proof.

**Methods.**  (i) *Standard practice*: statistical inefficiency of the own-state reduced potential
(initial positive sequence), thinning, MBAR, `±1.96·se` (our solver; agreement with PyMBAR is
reported).  (ii) The same with the inefficiency of the **MBAR potential** `z` of the contrast in place
of the own-state energy (Proposition D5 of `MATHEMATICS_PHASE3.md`).  (iii) The region of Theorem B2
(8 batches in time order, level 0.05) on the thinned samples of (i): interval of the end-to-end
difference, and for every adjacent pair the interval from the two states alone (Proposition B2′).
(iv) The model check of Theorem B5 with a 24-bin histogram predictor on the feature
`u_last(x) − u_first(x)`.  Reported with each: the computing time.  No theorem covers (iii) and (iv) on
correlated draws.

**Predictions.**
* D1: the intervals of (i) cover in 75–95 % of the 24 block estimates (somewhat below nominal, as with
  estimated inefficiencies in Phase II).
* D2: (ii) covers at least as often as (i), and its estimated inefficiencies are at least those of (i)
  in the median over states.
* D3: the end-to-end intervals of (iii) cover in at least 95 % (23 of 24), with median width 2–3.5 times
  that of (i) for 5 states and 3–8 times for 16 and 27 states; the two-state intervals of adjacent
  pairs are at most 2.5 times as wide as their asymptotic intervals (median).
* D4: the model check rejects in at most 10 % of the blocks.
* Reported without prediction: a design diagnostic from the full data (plug-in optimal allocation with
  costs `⌈ĝ_k⌉`: predicted variance ratio against equal allocation, and the states it would drop).
