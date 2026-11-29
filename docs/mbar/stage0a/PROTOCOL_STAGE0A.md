# Stage 0a — frozen protocol of the finite-population test

*Certified-MBAR division (Division 9), branch `research/phase2-certified-mbar`.  Written by one AI
session; no human has read it.  **Frozen: this file, the code and the event definitions are committed
and pushed before the registered run; the commit that first contains this file is the freeze, and
`git log` is authoritative for all times.**  Nothing here is a statement about a molecule, a force
field or molecular-dynamics sampling.*

## 1. Authority and scope

Research owner, 2026-11-29: *"I authorize stage 0a only, as specified in your Phase III proposal.
Preserve all existing negative results and freeze the event definitions, pilot-selection procedure,
comparison methods, and decision criteria before executing the experiment.  Include the strongest
applicable baselines, pilot costs, abstentions, and all uncertainty allowances.  Do not interpret the
finite-population experiment as validation of realistic molecular dynamics sampling.  Do not proceed
automatically to stages 0b, 0c, or 1.  No Modal expenditure, new molecular dynamics simulations,
additional broad research investigations, or indefinite polling is authorized.  Commit and push the
results, provide your recommendation in light of the pre-established decision criteria, and stop.  If
the result is unfavorable, report it plainly.  We will not continue this direction merely because
substantial work has already been invested in it."*

**Which document "stage 0a" refers to.**  The staged plan (0a, 0b, 0c, 1) is
`docs/engineering/phase3/PROPOSAL.md` of the **certified-inference division**
(branch `research/phase2-certified-inference`, commit `942c98b1`), not a document of this division.
The authorization reached this division's session, and the selection rule that stage 0a puts to the
test is this division's; it is therefore executed here, on this branch, with the certified-inference
library used **read-only at that commit** and none of their files touched.  If the same
authorization was also given to that division, the two executions are independent replications.

Stage 0a as specified there (verbatim):

> **0a. A finite-population test on a real free-energy landscape.**  Take the 750 000 stored (φ, ψ)
> frames of the public alanine-dipeptide data as an *exact finite population*: with uniform weights it
> is the target; weights `exp(−b_j(φ, ψ))` for harmonic biases `b_j` define window states exactly; draws
> with replacement are exact independent draws.  Everything is enumerable, so the truth is known to
> rounding, on a two-dimensional landscape with real basins and barriers instead of our
> one-dimensional double well.
> * Events, fixed before any run: the left-handed helix basin and the transition region between the β
>   and α basins (probabilities of the order `10⁻²` to `10⁻⁵`; to be fixed from the population before
>   sampling it).
> * Designs: the target with one, two and four soft windows chosen *from a pilot* by Division 9's
>   design rule — which so far was applied with the exact model only; and an umbrella-only design
>   without the target, for Theorem M1′, which has never been run where the answer is known.
> * Methods: Clopper–Pearson; the certificate in its one-sided form with the proven intervals; MBAR
>   with its asymptotic limit.  `N = 10⁴, 10⁵`; 300 repetitions.
> * It tests the method on realistic geometry.  **It does not test realistic sampling**, and must not
>   be reported as if it did.

and the part of its gate that concerns stage 0a (verbatim): *"on the finite-population test the
one-sided certificate, with windows chosen from the pilot, is within a factor 2.5 in logarithmic
excess of the standard interval at `N = 10⁵`, with no wrong bound in 300 repetitions per cell"*.
The second condition of that gate belongs to stage 0c, which is not authorized, and is not evaluated.

Not done under this authorization: stages 0b, 0c and 1; any Modal job; any simulation; any
investigation beyond this test.  All earlier negative results stand unchanged (`../phase3/`).

## 2. Population

`experiments/mbar/stage0a/data/alanine-dipeptide-3x250ns-backbone-dihedrals.npz` (mdshare ALA2;
CC BY 4.0; source, citations and SHA-256 in `data/README.md`): 3 × 250 000 frames of (φ, ψ).  All
750 000 frames, in file order, are the population; every frame is one point (all points are
distinct).  The **target** (state 0) is the uniform distribution on the points.  A **window**
`(c_φ, c_ψ; σ)` has weights `exp(−[d(φ, c_φ)² + d(ψ, c_ψ)²]/(2σ²))`, `d` the periodic difference.
Draws are made with replacement from these exact distributions, so they are independent and exact, and
every population quantity (truth, free energies, suprema over the configuration space) is an
enumeration.

The population is **not** the equilibrium distribution of the simulated model (the fraction of frames
with φ > 0 is 3.2 %, 1.6 % and 4.1 % in the three runs) and is not used as such.

## 3. Events (fixed from the population before any sampling)

| key | region (degrees) | population points | exact probability | role |
|---|---|---|---|---|
| L | `30 ≤ φ ≤ 90`, `0 ≤ ψ ≤ 60` | 18 180 | `2.4240·10⁻²` | the left-handed helix basin |
| B | `−180 ≤ φ ≤ 0`, `60 ≤ ψ ≤ 90` | 6 440 | `8.5867·10⁻³` | the band of lowest density between the β region (`ψ > 90°`) and the right-handed helix region (`ψ < 60°`) |
| X | `−30 ≤ φ ≤ 30`, `0 ≤ ψ ≤ 120` | 246 | `3.2800·10⁻⁴` | the low-density pass between the two sides of the map (`φ < 0` and the left-handed basin) |

The proposal names two events.  Its second one, "the transition region between the β and α basins",
can be read as B (β to right-handed helix: a frequent transition, not a rare event) or as X (the pass to
the left-handed basin: the rare one); **both are run**, so that the choice of reading cannot matter.
A probability of `10⁻⁵` would be seven points of this population and is not attempted.

*Everything that was looked at in the real data before this freeze* (session transcript,
2026-11-29): at 03:29 UTC the file's layout, ranges, a histogram in 30° bins and the fraction of
frames with φ > 0 per run; at 03:30 UTC a histogram in 10° bins of the region `−60 ≤ φ < 60`,
`−30 ≤ ψ < 150` and the counts of the three boxes above; at 03:47 UTC the same three counts through the
experiment code.  **Nothing was sampled from the real population, and no estimator, certificate or
design rule was applied to it.**  The windows, the dictionary, the pilot and the umbrella ladder
(§§4–5) were fixed in commit `208575e8` at 03:28:47 UTC, before the file was downloaded (03:29:08).

## 4. States and designs

* **Dictionary** (580 candidate windows, independent of all data): centres on the grid
  `−165°, −135°, …, 165°` in both angles, each with `σ ∈ {15°, 30°, 60°, 120°}`; and the four **scouts**:
  windows centred at the centre of the event's box with the same four `σ`.
* **Pilot-chosen designs** (the subject of the test): the target with the first 1, 2 and 4 windows
  selected by §5; nested within a repetition.
* **Reference arm, exact-model designs**: the same rule applied once to the exact population (no
  pilot, no pilot cost).  This is how the rule was used in Phase III; it measures what the pilot costs.
* **Umbrella-only design** (for Theorem M1′; the target is not sampled): six windows harmonic in φ
  only, centres `−150°, −90°, −30°, 30°, 90°, 150°`, `σ = 30°`; fixed, not chosen from data.

## 5. The pilot-selection procedure (this division's design rule, pilot version)

For one event and a total budget `N`:

1. **Pilot draws.**  `0.2·N` draws in five equal parts: the target and the four scouts.
2. **Fitted model.**  Multistate fit of the pilot; every pilot point gets the fitted target probability
   `P̂_0(x) ∝ mult(x)/Σ_j n_j e^{f̂_j} q_j(x)`; a candidate window `c` gets `P̂_c ∝ P̂_0·q_c` on the pilot's
   points; the event has the fitted probability `p̂ = P̂_0(A)`.
3. **Admissible candidates.**  A candidate is admissible if at least 30 pilot draws support it
   (Kish's effective number of the pilot draws under its weights).
4. **Rule.**  Greedy forward selection of four windows: at each step add the admissible candidate that
   minimises the asymptotic variance of the multistate estimate of `P_0(A)` for the design
   (target, windows so far, candidate) at equal allocation — Theorem A3 of this division
   (`d9mbar.population.variance` with the target measure `(1_A − p̂)·P̂_0`).  For a fixed number of
   windows this is the criterion of Phase III (the regret factor is then a constant).
5. **Fallback.**  If fewer than 5 pilot draws fall in the event, or the fit fails, or fewer than four
   windows can be selected: the design is the scouts in the order `σ = 30°, 60°, 15°, 120°`.
6. **Production.**  The remaining `0.8·N` draws, in equal parts over the states of the design
   (target and 1, 2 or 4 windows); each state's draws in two halves, the certificate's pilot half and
   its validation half.  Counts are fixed by `N` and the design, never by the values drawn.

The exact-model arm skips steps 1–3 and 5, applies step 4 to the exact population (no admissibility
condition), and spends all `N` draws as in step 6.

## 6. Methods, levels, and how a repetition is scored

| name | what | level | certified? |
|---|---|---|---|
| **CERT-1** (the method under test) | one-sided certificate, Theorem M1″ of the certified-inference division (= Proposition E5 here), with the likelihood-ratio intervals with proven ends (`certinf/lrregion.py`): reference point = fit of the certificate's pilot half; intervals and product test on the validation half; bets and declared bound `B = c·sup_A U⁰_pilot`, `c = 2·exp(2·max_j(−a_j^{pilot}))`, as in their `p3lib.evaluate_mass`; **abstention** if `sup_A U⁰ > B`; both suprema are maxima over all population points of the event | 0.02 (free energies) + 0.03 (test) | yes |
| CERT-2 | two-sided certificate, Theorem M1, same intervals, bound and abstention | 0.02 + 0.03 | yes |
| ORACLE | the one-sided product test with the *exact* free energies and exact bound, on all production draws (a floor for any improvement of the free-energy step; not available in practice) | 0.05 | yes, given exact free energies |
| **MBAR-all** (the standard interval; primary comparator) | multistate estimate of `P_0(A)` from **every draw of the repetition**, design pilot included (states: target, scouts, chosen windows), times `exp(1.645·se)`, `se` the delta-method standard error of `ln p̂` (the formula of their `p3lib.mbar_events`; equal to PyMBAR's) | nominal 0.05, one-sided | **no** |
| MBAR-prod | the same from the production draws only (the draws the certificate analyses) | nominal 0.05 | no |
| **CP** (strongest certified target-only bound) | Clopper–Pearson upper limit from `N` draws of the target | 0.05 | yes |
| M1′ | Theorem M1′ (unsampled target), umbrella-only design: two-sided test with intervals for `h_j − h_r`, the reference `r` chosen by the certificate's pilot half (the window with the largest estimated share of the target's mass), bound and abstention as above | 0.02 + 0.03 | yes |
| MBAR, unsampled target | multistate estimate for the umbrella-only design with its asymptotic limit (target and event as unsampled states) | nominal 0.05 | no |

*Scoring.*  For a method in a cell, the **bound** of a repetition is its certified value or limit; an
**unusable** run — abstention, a void statement, nothing certified below one, no estimate, a
repetition that raised an error — counts as the trivial bound 1 and is reported.  **Ratio** = median
over the repetitions of bound / exact probability.  **Wrong** = a usable bound below the exact
probability.  **Logarithmic excess** `E = ln(ratio)`.  **Factor** `F = E(certificate)/E(standard
interval)`, with a paired bootstrap 95 % interval over the repetitions (2000 resamples).  The total
budget `N` **includes every pilot**: the design pilot (20 %) and the certificate's pilot half are
paid by the certificate; MBAR-all and CP use all `N` draws.

*Uncertainty allowances.*  (i) Statistical: the levels above; each certified statement holds for
exact independent draws with counts fixed in advance, which this experiment satisfies by
construction.  (ii) Monte Carlo error of this experiment: bootstrap intervals for every factor, exact
binomial intervals for every frequency of wrong bounds.  (iii) **Not** covered, because absent by
construction and therefore untested: correlated draws, imperfect mixing, unvisited regions,
energy-model error.  (iv) Not proven: anything in floating point.

## 7. Decision criteria (fixed here; verdicts are computed by `make_tables_0a.py`)

The criterion is the first condition of the proposal's gate (§1).  Its wording leaves three things
open; each is fixed now, and the outcome under the other readings will be reported beside it.

* **C1 (validity).**  No wrong bound of CERT-1 with pilot-chosen windows in any of the 18 cells
  (3 events × 2 budgets × 3 designs; 300 repetitions each).  *(Stricter than the theorem, which allows
  5 %; a wrong bound of any certified method anywhere is reported.)*
* **C2 (factor), primary reading.**  At `N = 10⁵`, in **every** one of the 9 cells (event × number of
  windows), `F = E(CERT-1)/E(MBAR-all) ≤ 2.5` (point value).
* Readings reported beside it, fixed in advance: (a) *lenient*: for every event, the best certificate
  over the three designs against the best MBAR-all over the three designs; (b) comparator MBAR-prod
  instead of MBAR-all, every cell.
* **Condition met** = C1 and C2 (primary reading).  "Met only under reading (a) or (b)" will be
  reported as such, not as met.

Diagnostics fixed in advance; they are not criteria and cannot turn a failure into a success:

* D1: `F` of ORACLE against MBAR-all at `N = 10⁵` (if it exceeds 2.5, no improvement of the
  free-energy step — items 1 and 2 of stage 0b — can meet the condition with this product test).
* D2: the price of choosing from a pilot: `E(CERT-1; pilot-chosen, budget N)/E(CERT-1; exact-model
  windows, budget N)`.
* D3: is CERT-1 tighter than CP (medians), cell by cell.
* D4: Theorem M1′ on the umbrella-only design: wrong bounds, ratio, unusable runs.
* D5: unusable runs of CERT-1; repetitions that raised an error.
* D6: `F` against the standard interval *recalibrated in hindsight* (a limit `c·p̂` that is wrong in
  exactly 5 % of the runs of its cell); and the calibration of the standard interval itself (frequency
  of limits below the exact probability, nominal 5 %).

**Recommendation rule.**  If the condition is met: stage 0a is passed, and the remaining stages are the
owner's decision.  If it is not met: I will say so plainly; the proposal's own consequence of a failed
gate is to close this line and keep its mathematics as a documented result, and that will be my
recommendation unless D1 shows that the whole gap is the price of the free energies — in which case I
will report that only the unexecuted mathematics of stage 0b could change the verdict, state how large
an improvement it would need, and leave that decision to the owner without advocating it.  A wrong
bound of a certified method above its level would be reported as an error to be found, before
anything else.

## 8. Predictions (mine, written before the run; from Phase III and a rehearsal on a synthetic surrogate)

1. **C1 will hold**: no certified value below the exact probability, for any certified method.
2. **C2 will not be met**: at `N = 10⁵`, `F` against MBAR-all between 3 and 8 for L and B and above 4
   for X, in every cell.  *I expect the condition to fail.*
3. D1: ORACLE's `F` at most 2.5 in all cells of L and B; above 2.5 for X with one or two windows.
4. D2: for L and B the pilot picks the exact-model first window in at least 90 % of the repetitions
   at both budgets, and the price of the pilot is between 0.9 and 1.3; for X at `N = 10⁴` in fewer
   than half of them, with a price above 1.5.
5. D3: for L and B the Clopper–Pearson limit is tighter than CERT-1 in every cell; for X CERT-1 is
   tighter only with four windows at `N = 10⁵`.
6. D4: M1′ valid and usable; ratio between 1.1 and 2 for L and B at `N = 10⁵`; `F` between 3 and 8.
7. D6: the standard interval is calibrated for L and B (wrong in 3–8 % per cell) and **too narrow for
   X** (wrong in 7–20 % per cell).

## 9. The registered run

```bash
git worktree add --detach <dir> 942c98b1          # the certified-inference library, read-only
export MC_ENG_LIB=<dir>; cd experiments/mbar/stage0a
python test_stage0a.py                            # synthetic populations only
python stage0a.py run --population real --events events_registered.json --seed-base 20261129 \
       --reps 300 --procs 4 --arms pilot,exact,umbrella --tag registered
python make_tables_0a.py --tag registered --out ../../../docs/mbar/stage0a/TABLES_STAGE0A.md
```

Seeds: `numpy.random.default_rng([20261129, event index, budget index, stream, repetition])`; events in
alphabetical order (B, L, X).  One run.  No cell is repeated with other seeds, no repetition is
dropped, nothing is tuned after the run.  If the run is interrupted, only the cells without a result
file are computed again, with the same seeds (`--skip-existing`), and that is recorded.  A repetition
that raises an error stays in its cell as an unusable run.  Anything computed afterwards that is not in
this file will be labelled post hoc.

## 10. What stage 0a cannot show

* **Nothing about realistic sampling.**  The draws are exact and independent by construction.  The
  result is not a validation of the method for molecular-dynamics data, in either direction: every
  failure of the sampling hypothesis documented in Phase III (correlation, slow modes, unvisited
  regions) is absent here.
* Nothing about alanine dipeptide or its force field (§2).
* The events are regions of a two-dimensional map of one small molecule; "realistic geometry" means
  no more than that.
* 300 repetitions with no wrong bound bound a failure frequency by 1 % (95 %), no better.

## 11. What was known when this was written

* Phase III of both divisions (on one-dimensional synthetic models the one-sided certificate's
  logarithmic excess was 3.8 to 4.3 times the standard interval's).
* **Development and rehearsal on a synthetic surrogate population only** (`pop0a.surrogate`: a
  mixture written from textbook knowledge of a Ramachandran map; development seeds 777 and 778, never
  the registered seed): `results/rehearsal_surrogate/` (24 repetitions per cell).  On the surrogate
  the condition failed (`F` from 3.8 to 13 at `N = 10⁵`), no certified bound was wrong, and the standard
  interval was wrong in 10 % of 288 runs.  These numbers are the basis of §8.
* Changes to the code after its first commit (`208575e8`), all before this freeze and none after
  looking at any result on the real population (there is none): the fit behind the standard interval
  was replaced by a faster one (their routine took 60 s per repetition at `N = 10⁵`; the replacement
  agrees with it to `5·10⁻⁸` on 864 numbers of identical draws and with PyMBAR in the tests); the
  exact-model designs are computed in parallel; a resume option and the recording of errors were added
  to the runner; diagnostic D6 was added to the table script.
* Tests (`test_stage0a.py`, synthetic populations): exact sampling; the envelopes equal the true
  density ratio at the exact free energies; estimate and standard error equal PyMBAR's for a sampled
  and for an unsampled target; the identity behind Theorem M1′; no wrong certified bound in 1 600
  certificates on a small population; the rule's first step is the minimiser; Theorem A3 predicts the
  error of the estimate.
