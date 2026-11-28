# Division 9 — frozen protocol for the next experiment: allocation and certificates with correlated samplers and exact answers

*Written on 2026-11-28 before any such run, after the coordinator's decision ENG-RES-0021 (route (a)).
**Not run.**  It needs no Modal budget and no external computation; it needs the research owner's
renewed authorisation of this division.  Nothing below may be changed after the first run without a
dated note in this file; anything added afterwards is reported as post hoc.*

## Question

Do the pilot-based allocation rule and the likelihood-ratio region keep their properties when every
state is sampled by a Markov chain whose autocorrelation time differs between states, the pilot has to
estimate those times, and the cost is counted in chain steps?

## Systems (exact free energies by enumeration)

The harmonic systems "bottleneck" (six states), "widths" and "homogeneous" (five states) of
`bench_allocation.py`, discretised on a grid of 200 points covering six standard deviations beyond the
outermost centres, each with two kinds of reversible chains with exactly computed spectra:
* **L** — lazy independence chains `ρ_k I + (1−ρ_k)Π_k`, for which the statistical inefficiency
  `C_k = (1+ρ_k)/(1−ρ_k)` is the same for every function (the case covered exactly by A12(b)–(c));
* **M** — Metropolis chains with nearest-neighbour proposals, for which it depends on the function
  (the case in which A12(b) is only an approximation).
Inefficiency profiles across the `K` states: *aligned* `C_k = 50^{k/(K−1)}`, `k = 0, …, K−1` (from 1 to 50
along the ladder), *reversed*, and *flat* `C_k = 10`;
for **M** the step size of each state is tuned once, before any run, to give these values for the
own-state energy.  Total budget: `6·10⁴` steps per replicate; 1000 replicates; seeds `7000 + r`.

## Arms (same final estimator: MBAR on each state's samples thinned by its estimated inefficiency)

1. EQUAL: equal steps per state.  2. EQUAL-IID: equal steps, no thinning (what ignoring correlation does).
3. PILOT-g (ours): 20 % pilot with equal steps; inefficiencies `ĝ_k` estimated from the pilot (initial
positive sequence estimator on the own-state reduced potential); MBAR on the thinned pilot; plug-in
design with costs `a_k ĝ_k` (A12(b)); 25 % safeguard mixed with equal steps.  4. PILOT-blind: the same
with `ĝ ≡ 1` in the design.  5. NEYMAN1-g: one-step Neyman rule with `ĝ`.  6. ORACLE: the design from
the true distributions and the true inefficiencies.

## Primary endpoint and predictions (written before the run)

Ratio of the mean-square error of arm 3 to arm 1 for the end-to-end free-energy difference, with a
bootstrap 95 % interval, per system, chain kind and profile (18 cells).
* P1 (theory, exact for **L**): the ratio equals `V*_c(costs a_kC_k)/V_c(equal steps / C)` up to the
  safeguard; it is computed from `population.optimal_allocation` before the run and stored with the
  results.  Success: the measured ratio is within its interval of the prediction in at least 16 of 18
  cells for **L**, and below 1 in every cell where the prediction is below 0.85.
* P2: arm 4 is worse than arm 3 wherever the profile is not flat; equal to it when it is.
* P3: arm 2 has the smallest error of the equal-step arms but its asymptotic interval covers in far
  less than 95 % (as in experiment C).
* P4 (**M**): no exact prediction; reported, not judged.
Failure of P1 for **L** would refute the practical use of A12(b) with estimated inefficiencies.

## Secondary endpoints (certificate; no theorem covers them — B7)

Coverage and width of the region on samples thinned by 1, 2 and 3 times `ĝ_k`, and by the stride that
makes the remaining correlation at most 0.01 (computed from the exact spectrum).  Model check on chains
started in the wrong well with no burn-in: rejection rate against the number of steps discarded.
A coverage below 95 % here refutes no statement; it measures a use outside Theorem B2.

## What it cannot show

Anything about a molecular sampler; anything about inefficiencies that the pilot cannot see (slow modes
not visited in the pilot — the trapped case of experiment B).

---

## Addendum A — 2026-11-28, before any run (Phase III)

*Time stamp corrected on 2026-11-28 at 20:25 UTC, while the registered run was in progress and before
any of its results was used: the heading first read "20:50 UTC", a time written without looking at
the clock.  The addendum was committed at 20:19:33 UTC (`0f9242d`), and the registered run started after
20:20:39 UTC from commit `619b1c3`; `git log` is authoritative.  Nothing else in the addendum was changed.*

*The text above is the protocol as frozen in Phase II (commit `8d6bb08`) and is not changed.  This
addendum fixes what that text left open, resolves one inconsistency in it, and records a warning.  It
was committed, with the predictions file, before the first simulation.  Code:
`experiments/mbar/phase3/local_controls.py`, `chains.py`.*

1. **An inconsistency in the frozen success criterion.**  "at least 16 of 18 cells for **L**": there
   are 18 cells in all and 9 with lazy chains.  Read as the same proportion: **at least 8 of the 9 L
   cells**.
2. **The judged prediction P1.**  `V_c(steps/C)/V_c(equal steps/C)` (Proposition A12(b)) at the
   allocation the rule produces when its plug-in quantities are the true ones — the 20 % pilot, the
   lower bound and the 25 % safeguard included ("up to the safeguard" is read as "including it").
   Values: `experiments/mbar/phase3/results/local_controls_predictions.json`
   (`prediction_P1_judged`).  Stored and reported, **not judged**: the unconstrained ratio
   `V*/V(equal)`, and a refined prediction — the exact asymptotic variance of MBAR on the thinned
   samples, `Σ_k m_k Var_k(z_m) g′_k(z_m)`, with the exact inefficiency of the MBAR potential under
   the thinned kernel (it accounts for the correlation that thinning by `⌈C_k⌉` leaves).
3. **Grid.**  200 points from `min_k(x0_k − 6σ_k)` to `max_k(x0_k + 6σ_k)`; counting measure; free
   energies by enumeration.
4. **Chains.**  L as stated.  M: Metropolis with proposals uniform within `±w` grid points; `w` is the
   smallest step size whose own-energy inefficiency is at most the target, and a holding probability
   raises it to the target exactly.  Where no step size is fast enough (targets below about 3.8) the
   fastest chain is used and the attained value is recorded.  All chains start in equilibrium.
5. **Seeds.**  One generator per (replicate, cell, trajectory set, state), seeded with
   `(7000 + r, cell, set, state)`.
6. **Trajectories.**  Arms 1 and 2 use the same trajectories; arms 3–5 share the pilot and continue
   its chains; arm 6 has its own.
7. **Estimated inefficiency.**  Initial positive sequence estimator on the own-state reduced
   potential, floor 1; stride `⌈ĝ_k⌉`.  For the final estimator `ĝ_k` comes from the whole trajectory of
   the state; for the design, from the pilot.
8. **Arms.**  3: the rule of `estimators.pilot_allocation` (the same optimiser calls, on fitted
   distributions aggregated on the grid; tested equal) on the thinned pilot, cost `⌈ĝ_k⌉` steps per kept
   sample, safeguard mixed with equal steps.  4: the same on the unthinned pilot with unit costs.
   5: the one-step Neyman rule of Phase II with those costs.  6: the optimum for the true
   distributions and strides `⌈C_k⌉`, no pilot, no safeguard.
9. **Intervals.**  Paired bootstrap over replicates, 2000 resamples, 95 %.
10. **Criteria.**  P1: the judged prediction lies in the interval of the measured ratio in at least 8
    of 9 L cells, and the measured ratio (point estimate) is below 1 in every L cell whose prediction
    is below 0.85 (four cells).  P2: holds in a non-flat cell if the interval of
    MSE(arm 4)/MSE(arm 3) lies above 1, in a flat cell if it contains 1; met if it holds in at least
    10 of 12 non-flat and 5 of 6 flat cells.  P3: holds in a cell if MSE(arm 2) ≤ MSE(arm 1) (point
    estimates) and the coverage of `±1.96·se` of arm 2 is below 80 %; met if it holds in at least 16
    of 18 cells.  P4: reported.
11. **A warning recorded before the run.**  The exact asymptotic computation (item 2) contradicts the
    first half of the frozen P3 in 8 cells: where the inefficiencies differ between states, MBAR on
    all samples is predicted to be *worse* than the thinned estimator (ratios 1.10–2.56), as
    Proposition A12 and the foundations division's counterexample imply; it is predicted better only
    where they are equal (0.76–0.87) and in the bottleneck system.  The same computation predicts
    differences between arms 4 and 3 of only 6–9 % in six non-flat cells, which 1000 replicates
    cannot resolve.  **P2 and P3 stand as frozen and are judged as written.**
12. **Secondary endpoints.**  Trajectories of arm 1, first 300 replicates.  Thinning by `⌈mĝ_k⌉`,
    `m = 1, 2, 3`, and by the stride with `|λ₂|^stride ≤ 0.01` (exact spectrum).  Region of Theorem B2
    with 8 batches at level 0.05: coverage of the end-to-end contrast and of all free energies
    jointly, median width, abstentions; the same for `±1.96·se`.  Wrong start (M cells): chain `k`
    starts at the grid point nearest the centre of state `K−1−k`, no burn-in, equal steps, the first
    `d ∈ {0, 10, 100, 1000}` steps discarded, thinning by `⌈ĝ_k⌉`, model check with the 24-bin histogram
    predictor of Phase II, 300 replicates.

### Supplement S1 (not part of the frozen protocol; specified here before any run)

*Unequal step costs together with unequal inefficiencies.*  System "costly middle" (costs
`1, 1, 20, 1, 1`) on the grid, lazy chains, profiles aligned and reversed; budget `6·10⁴` times the
mean cost; pilot with equal cost per state, design with costs `a_k⌈ĝ_k⌉`, safeguard mixed with equal
cost — the variant that Phase II introduced post hoc, now specified in advance; an arm EQUALCOST is
added.  Prediction (rule, A12(b)): 0.196 in both cells.  Success: the prediction lies in the interval
of MSE(arm 3)/MSE(arm 1), and MSE(arm 3) < MSE(EQUALCOST) (point estimates), in both cells.

*Fresh-seed confirmation of the post hoc variants of Phase II (independent samplers).*
`bench_allocation.py --seed-base 9150 --only costly_ends,costly_middle --reps 2000`.  Success: the
ratio of PILOT2CE is below those of PILOT2 and of EQUALCOST in both systems (point estimates), and its
interval overlaps the one of the first run (`[0.13, 0.15]` and `[0.21, 0.25]`).
