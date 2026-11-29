# Stage 0a — frozen protocol

*Computational Research Division, directive D-14 (`docs/engineering/DIRECTIVES.md`), 2026-11-29.  Stage 0a of
`docs/engineering/phase3/PROPOSAL.md`: "a finite-population test on a real free-energy landscape".  This file,
the code of this directory and the evaluation script `tables_s0a.py` were committed and pushed **before any
draw was made from the real population**; the commit is recorded in the result file.  Anything changed later
is listed in section 9 with its date and its reason.*

**What this experiment is not.**  The population is a finite set of stored frames and every draw is an exact
independent draw.  The experiment tests the method on a realistic two-dimensional *geometry*.  It says
nothing about correlated trajectories, incomplete mixing, missed regions, force fields or molecules, and
must not be read as a validation of molecular-dynamics sampling.

## 1. Population

The public data set "alanine dipeptide, 3 × 250 ns" of the mdshare collection (CC BY 4.0;
<https://markovmodel.github.io/mdshare/ALA2>), file `alanine-dipeptide-3x250ns-backbone-dihedrals.npz`
(6 000 544 bytes, SHA-256 `f5ad30768a7cf3451b3061cb2ecb7f7d1de8c13044534376d26a6653d4cd5717`; three arrays of
250 000 pairs (φ, ψ) in radians, single precision).  The file is not stored in the repository; it is read
without unpickling, by a Python started in isolated mode.

* Configuration space: the `M = 750 000` stored points (all distinct).
* Target state: the uniform distribution on them.
* Window state `(c_φ, c_ψ, κ)`: weights `exp(−(κ/2)·d²)`, `d² = wrap(φ − c_φ)² + wrap(ψ − c_ψ)²` in radians²,
  `κ` in kT/rad² (a harmonic bias in the two torsions).
* Normalising constants, probabilities and suprema over the space are sums and maxima over the 750 000
  points: exact up to rounding.  Draws are made with replacement by inverting the exact cumulative
  distribution: exact independent draws.

## 2. Events (fixed from the enumeration of the population, before any draw)

Boxes in degrees, lower ends included.  `results/population_enumeration.txt` is the enumeration from which
they were fixed (histograms of the population; no sampling).

| | region | meaning | points | exact probability |
|---|---|---|---|---|
| **L** | 30 ≤ φ < 90, 0 ≤ ψ < 90 | the left-handed helix basin | 19 269 | 2.569·10⁻² |
| **T1** | φ < 0, 70 ≤ ψ < 90 | β/α transition region, the low saddle | 3 860 | 5.147·10⁻³ |
| **T2** | φ < 0, −120 ≤ ψ < −100 | β/α transition region, the high saddle | 58 | 7.73·10⁻⁵ |

The proposal named two events, "the left-handed helix basin and the transition region between the β and α
basins (probabilities of the order 10⁻² to 10⁻⁵)".  On the torus the two basins are separated by two strips
whose probabilities differ by a factor 67.  Both are included, so that the announced range is covered and
neither strip is chosen after the fact.  The strips are the minima of the ψ histogram on either side
(10-degree bins).  This makes the test larger than proposed, and the gate stricter (one more cell).

Note for readers of the proposal's stage 1: the three stored runs give 2.8 %, 1.4 % and 3.5 % for L.  The
data set is not a converged reference for that basin.  This is irrelevant here (the population *is* the
model) and decisive for any use of the data as a reference for a simulation.

## 3. Budgets, repetitions, seeds

Total number of draws per campaign `N = 10⁴` and `N = 10⁵`, **every draw counted** (design pilot,
certificate pilot, validation).  300 repetitions per event and budget.  Seeds:
`SeedSequence([20261129, 10, event, N, repetition])`, ten independent streams spawned from it (one per
purpose).  Cells: 3 events × 2 budgets.

## 4. Pilot-selection procedure (frozen)

One repetition, for one event and one budget:

**Stage 1, the design pilot (N/5 draws).**  Four states, `N/20` draws each: the target and three *probes*,
windows centred at the centre of the event's box with `κ = 4, 16, 64` (L: (60°, 45°); T1: (−90°, 80°);
T2: (−90°, −110°)).  The probes use nothing but the definition of the event.

**The pilot's picture of the population.**  A multistate fit of the stage-1 draws gives every drawn point
an estimated target mass `π̂_i ∝ 1/Σ_j n_j e^{f̂_j} q_j(x_i)`.  The weighted points stand in for the population.

**Dictionary.**  435 candidate windows: centres on the 12 × 12 grid φ, ψ ∈ {−165°, −135°, …, 165°}, each with
`κ ∈ {4, 16, 64}` (432), and the three probes.  (Standard deviations 29°, 14°, 7°; customary umbrella
stiffnesses for torsions are at the stiff end or beyond, so all of these are "soft" windows in the sense of
the proposal.)

**Rule (Division 9's, with the pilot's weighted points in place of the exact model).**  For a design of
`K` sampled states at equal allocation, `V = N·Var(ln p̂)` is the large-sample variance of the multistate
estimate of the event's probability (`s0a.design_variances`).  Windows are added greedily: at each step the
candidate that minimises `V` of the enlarged design.  A candidate carried by fewer than 50 effective pilot
points (Kish's effective sample size of the weights `π̂_i q_c(x_i)`) is excluded while supported candidates
remain.  Four steps give nested designs with 1, 2 and 4 windows.

* **D1, D2, D4**: the target with the first 1, 2, 4 windows of the greedy path.
* **Dauto**: the one of D1, D2, D4 with the smallest value of Division 9's criterion
  `(√ln(1/α_f) + √(k/2))²·V_k` (`k` windows, `V_k` the pilot's estimate).  Dauto is a function of the pilot only,
  so it is a legitimate procedure; **it is the campaign to which the gate is applied.**
* **DU4**: four umbrellas chosen by the same greedy rule for designs that do *not* sample the target
  (umbrella-only production; Theorem M1′).  Reference state of the certificate: the chosen umbrella with the
  largest pilot estimate of the event's probability.
* If the pilot is unusable (fit not converged, no pilot draw in the event, fewer than four selectable
  windows): the fallback design — probes `κ = 16, 4, 64`, then the grid window nearest to the event's centre
  with `κ = 16` — with one window for Dauto.  Counted and reported.

**Stage 2 (4N/5 draws).**  Equal allocation over the campaign's states (target included in D1, D2, D4).  Of
each state's draws the first quarter is the **certificate's pilot**, the rest the **validation part**
(hence N/5 design pilot, N/5 certificate pilot, 3N/5 validation).  All counts are functions of `N` and of the
number of states only.

**Controls that are not pilot-chosen.**
* **Dor**: target and windows chosen by the same rule *with the exact population* (the way Division 9 applied
  it), number of windows by the same criterion; otherwise identical to the D campaigns, including the
  design pilot, which it draws and does not need.  It separates "the pilot chose badly" from "the rule or
  the certificate is the limit".
* **F**: target and the three probes, no selection, no design pilot: `N/4` draws per state, half of them
  the certificate's pilot (the split of Phase III).  It shows what selection adds.

## 5. Comparison methods (frozen)

All at total level 0.05, for the upper bound of the event's probability under the target (class Γ = 1) and
of the largest probability in the density-ratio class Γ = 3 around it (same draws).

| method | what it is | draws used |
|---|---|---|
| **CP** | exact binomial (Clopper–Pearson) upper limit, level 0.05 | N draws of the target; no pilot.  The strongest certified statement that needs no windows |
| **certificate** (D1, D2, D4, Dauto, Dor, F) | Theorem M1″ (one-sided): likelihood-ratio region with proven ends (`lrregion.lr_intervals`, α_f = 0.02) from the validation part, reference point = multistate fit of every draw made before the validation part; upper envelope on the event; product test (`certify_upper_event`, δ = 0.03) on the validation part | region and product: validation part only |
| **certificate** (DU4) | Theorem M1′ (two-sided; the one-sided form does not exist without target draws), same region, both envelopes, `certify_upper_pooled`, δ = 0.03 | validation part of the umbrellas only |
| **oracle** | the same product test with the exact free energies and the exact supremum, δ = 0.05, no pilot needed | all stage-2 draws of the campaign.  Not a method: it shows what unknown free energies cost |
| **standard interval** | multistate (MBAR) estimate with the delta-method error of its logarithm, one-sided 95 % limit `p̂·exp(1.645·se)` | **every** draw of the campaign, design pilot included (standard practice discards nothing).  For DU4 also from the umbrella draws alone |

*Declared bound and abstention* (the rule of Phase III).  `B` = `c·υ·max over the event's points` of the
pilot's point envelope, `c = 2·exp(2·ĥ)`, `ĥ` the downward half-width predicted for the validation
intervals: the half-width of the region of the certificate's pilot around the reference point, times
`√(n_pilot/n_validation)` (in Phase III the two parts had equal size and the factor was one; in F it is one).
The certificate **abstains** if the envelope from the validation intervals exceeds `B` anywhere on the
event (a maximum over the event's points of the population: exact).  An abstention, a run in which
nothing below one is certified, and a failed fit all count as the trivial bound 1 in every median.

*Not included, with reasons.*  The percentile bootstrap of the multistate estimate (in Phase III it was the
weaker of the two standard limits wherever they differed: wrong in 8–32 % of the runs of experiment B2; it
would multiply the cost by two hundred).  The two-sided certificate of Theorem M1 for the D campaigns (the
proposal specifies the one-sided form; Phase III found it better for rare events).

*Uncertainty allowances, kept apart* (the list of directive D-12).

| source | in this experiment |
|---|---|
| deterministic computational error | none from discretisation: suprema are maxima over stored points.  Floating point is not proven; the truth is known to rounding |
| statistical sampling error | certificate 0.02 + 0.03 = 0.05 (joint, finite-sample); CP 0.05 (exact); standard interval 0.05 (nominal, asymptotic) |
| nonequilibrium and mixing error | **absent by construction, not tested** |
| energy-model error | Γ = 1 (none; primary tables) and Γ = 3 (secondary tables); CP and the standard limit are mapped through the class formula, the certificate certifies the class directly |
| force-field and experimental error, identifiability | outside the experiment: the population is a set of numbers |
| pilot costs | inside every N: design pilot N/5, certificate pilot N/5 (N/2 in F) |
| abstentions | counted as the trivial bound and reported with their reasons |
| computational overhead | CPU-seconds per repetition for selection, certificate and standard estimate are recorded |

## 6. Decision criteria (frozen; evaluated by `tables_s0a.py` and by nothing else)

"Logarithmic excess" of a method in a cell: `ln(median over the 300 repetitions of bound ÷ exact value)`.
A certified value is "wrong" if it was returned and lies below the exact value.

The gate of `PROPOSAL.md` has two clauses.  Stage 0a can decide the first:

> on the finite-population test the one-sided certificate, with windows chosen from the pilot, is within a
> factor 2.5 in logarithmic excess of the standard interval at N = 10⁵, with no wrong bound in 300
> repetitions per cell

made precise, without relaxing it:

* **G1.**  In **each** of the three events, at `N = 10⁵` and Γ = 1, for the campaign **Dauto**:
  `R = (logarithmic excess of the certificate) ÷ (logarithmic excess of the standard interval computed from
  all draws of the same campaigns) ≤ 2.5`.  If the standard interval's logarithmic excess is not positive
  in a cell, G1 fails there as written, and the cell is reported as one in which the criterion has lost
  its meaning.
* **G2.**  No wrong certified value in D1, D2 or D4 (hence in Dauto) in any repetition, any event, either
  budget, either class.  (Stricter than the theorem, which allows 5 %; this is how the gate was written.)
* **First clause met** iff G1 and G2.

Reported beside G1, not part of it: `R` for D1, D2, D4, Dor and F separately (a "best of three" picked after
the fact is not a procedure); Dauto's certificate against the tightest standard interval among the campaigns
whose standard interval is not flagged; and the certificate against the binomial bound.

**What follows from each outcome** (fixed now):

1. *First clause not met.*  The gate fails whatever stage 0c might show.  Recommendation, as the proposal
   states: **close this line of work** and keep its mathematics (the corrected theorems, the interval
   routine with proven ends) as a documented result.  No stage 0b, 0c or 1.
2. *First clause met.*  The gate is undecided: its second clause needs stage 0c or an application named by
   the research owner.  Recommendation: the owner decides whether to authorize stage 0c; nothing starts by
   itself.
3. *Independently of both* — **V1, the guarantee itself.**  A cell in which a certified method (any
   campaign, Theorem M1″ or M1′) is wrong more often than is compatible with its level 0.05 (more than the
   0.999-quantile of a binomial count with 300 trials at 0.05) would contradict the theorems or the code.
   Then every statement of correctness in Phase III is suspended until the cause is found, and that is the
   headline.

Also reported, without a decision attached: the standard interval's frequency of wrong limits per cell
(flagged above the 0.99-quantile of the same binomial).  A cell in which it fails while the certificate is
valid and below the binomial bound would be an *observation* relevant to the gate's second clause, not a
fulfilment of it: that clause asks for a search registered in advance (stage 0c, not authorized).

## 7. Predictions (registered before the run; judged mechanically by `tables_s0a.py`)

Formed from Phase III and from the rehearsal on the stand-in population (section 8), which is not the real
one: its landscape was written down by us, and its rare event is three times more probable.

The reasoning behind them, written before the run.  (i) Even with exact free energies the product test pays
`√(2·ln(1/δ))/1.645 ≈ 1.5` against a normal quantile, the validation part is 3/5 of the draws, and δ is 0.03:
a factor of about 2 in logarithmic excess before any free-energy uncertainty; the region and the declared
bound add to it.  (ii) The certified value cannot be smaller than about `ln(1/δ)·B/n_validation` in absolute
terms, `B ≥ sup over the event of (target density ÷ sampling mixture)`.  The certificate therefore beats the
binomial bound only where the windows over-sample **every point of the event**.  In the one-dimensional model
of Phase III the event was an interval inside the windows; here two of the events are strips 180° long, and a
few isotropic windows chosen for the *variance of the estimate* need not cover them.  (iii) Where part of
the event is left to the target's own rare draws, the multistate estimate is skewed and the delta-method
interval can be expected to fail.

| | prediction |
|---|---|
| **Q1** | G1 fails in all three events: `R > 2.5` for Dauto at `N = 10⁵`.  **The first clause of the gate will not be met.** |
| **Q2** | `3 ≤ R_L ≤ R_T1 ≤ R_T2` and `R_T2 > 6`: the rarer the event, the larger the ratio |
| **Q3** | no certified value below the truth in any campaign (D1, D2, D4, Dor, F, DU4), either class, either budget: 0 in 10 800 certificates per class.  (G2 and V1 hold) |
| **Q4** | T2: the certificate (Dauto, median) is **above** the binomial bound at `N = 10⁴` and **below** it at `N = 10⁵`.  The second half is the least certain prediction of the list: on the stand-in population it failed (1.58 against 1.44) |
| **Q5** | L and T1: the certificate (Dauto, median) is above the binomial bound at both budgets |
| **Q6** | at `N = 10⁵` the logarithmic excess of Dauto is within 25 % of Dor's in L and T1, and more than 25 % above it in T2: the pilot chooses nearly as well as the exact model except for the rarest event |
| **Q7** | at `N = 10⁵` Dauto's logarithmic excess is below 0.8 times that of F in all three events: choosing windows from a pilot pays for the pilot |
| **Q8** | at `N = 10⁵`, in all three events, DU4 returns a certified value in at least 95 % of the runs and its median is at most 1.5 times D4's: Theorem M1′ is usable when the umbrellas are chosen with a pilot that has seen the target |
| **Q9** | the standard interval is flagged (wrong in more than 24 of 300 runs; nominal 15) in at least one campaign of T2 at `N = 10⁴` |
| **Q10** | the standard interval is flagged in no campaign of L or T1 at `N = 10⁵` |
| **Q11** | pooled over the 36 campaign-cells the standard interval is wrong in more than 7 % of the runs (in Phase III, on the one-dimensional models: 5.2 %) |

Expected overall: the certificate valid everywhere and nowhere clearly below the binomial bound; the standard
interval tighter by a factor 4 to 10 in logarithmic excess where it is calibrated, and not calibrated for the
rarest event at the smaller budget — where the certificate is far above the binomial bound, so that the
binomial bound, not the certificate, is the reliable statement there.

## 8. What was known when this was frozen

* The enumeration of the real population (`results/population_enumeration.txt`): histograms, the exact
  probabilities of the three events, the exact probabilities of each event under its three probes.
* Results on the **stand-in population** (a synthetic mixture defined in `exp_s0a.py`, same size; its events
  have probabilities 2.9·10⁻², 1.6·10⁻³, 2.4·10⁻⁴): smoke tests and a rehearsal with 42 repetitions per cell
  (`results/TABLES_surrogate.md`, `results/s0a_surrogate.json.gz`).  They were used to debug and time the
  code, to adapt the declared-bound rule to parts of unequal size (section 5), and to form the predictions.
  There: `R` = 3.6, 6.0, 9.9; no wrong certified value in 1 512 certificates per class; the certificate
  above the binomial bound in every cell (Dauto); the standard interval wrong in 11.8 % of the runs pooled,
  up to 23 of 42 for the rare event at the smaller budget.  They are not evidence about the real population.
* Six unit tests of the machinery (`tests/eng/test_stage0a.py`): exact sampler, variance formula against the
  direct formula and against simulation, greedy rule on weighted points against the exact population,
  validity of both certificates on a small population.
* **Not known**: anything drawn from the real population; the designs that the rule chooses with the exact
  real population (computed by the registered run itself).

Declared differences from the proposal's text: three events instead of two (section 2); the campaigns
Dauto, Dor, F and the oracle were added; the class Γ = 3 is reported beside Γ = 1; the cost is about ten
CPU-hours (about an hour and three quarters on seven processes, from the rehearsal's timing) instead of "of
the order of one", and the download is 6 MB (the proposal's "about 50 MB" was the size of another file of
the same data set).

## 9. Changes after the freeze

*Until the run this section read "None."; the frozen version of this file is the one at commit `bac2ccb`.*

**2026-11-29, after the run** (started 03:47:51 UTC, ended 05:33:45 UTC; it recorded commit `bac2ccb` and
a clean tree).

* **Nothing in sections 1 to 8 was changed**, nor anything in the code of the experiment (`s0a.py`,
  `exp_s0a.py`) or in the evaluation script (`tables_s0a.py`).  The tables, the criteria and the judgement
  of the predictions in `results/TABLES_real.md` are the output of the frozen script on the registered run.
* **Added after the tables had been read**: `posthoc_s0a.py` and its output `results/POSTHOC_real.md`.
  Its first section recounts the decision criteria from the per-repetition file without importing the
  evaluation script (same medians, ratios and counts).  Its other sections are descriptive figures quoted
  in `docs/engineering/phase3/STAGE0A.md`, each labelled there as post hoc; **none enters a decision
  criterion**.  They were added to explain two predictions that failed (Q2 and Q4), not to revisit the
  decision.
* **Outcome**: G1 fails in all three events (R = 4.04, 12.0, 4.36); G2 holds (no wrong certified value);
  the first clause of the gate is not met; V1 is not violated.  Outcome 1 of section 6 applies.  Six of the
  eleven predictions held (Q1, Q3, Q5, Q8, Q9, Q10); five did not hold as written (Q2, Q4, Q6, Q7, Q11).
