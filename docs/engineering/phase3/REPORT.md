# Phase III report — is the certified rare-event method a useful scientific capability?

*Computational Research Division, directive D-13 (`../DIRECTIVES.md`), one bounded checkpoint, 2026-11-28/29.
Written by one AI session; two independent AI referees and a second division examined the mathematics and
the code (`VERIFICATION.md`).  No human has read it.  Everything computed here is on enumerable synthetic
models, except one replay on public simulation data that has no ground truth.  **Nothing here is a
statement about a molecule.***

*Where things are.*  Branch `research/phase2-certified-inference`; the Phase II snapshot is the tag
`snapshot/phase2-mbar-collaboration` (commit `2d0255f`).  Designs and predictions: `experiments/eng/phase3/PREDICTIONS.md`
(committed before any run; every later addition carries a dated note and is called post hoc here).  Code and
raw results: `experiments/eng/phase3/`.  Proofs: `VERIFICATION.md`.  Data sets: `DATASETS.md`.  What next:
`PROPOSAL.md`.

## 0. The answer

**Not yet, and the evidence does not justify a molecular-dynamics campaign.**  The method is *correct*: three
independent examinations found no error in its proof and no wrong certified value, and its numbers were
reproduced twice with independent code.  But the checkpoint was designed so that the answer could be "no",
and on the question of usefulness it mostly is:

1. **The headline advantage was overstated, and is real but smaller.**  Phase II compared the pooled
   certificate with a weak target-only method.  Against the strongest certified target-only bound
   (Clopper–Pearson from all draws) it is 1.5 to 2.1 times closer to the truth for an event of probability
   `3.8·10⁻⁵` and 13 to 51 times closer for `9.4·10⁻⁷` — not "3 to 8" and "55 to 220".  Division 9 found
   the same independently.
2. **It does not beat standard practice in accuracy, anywhere we looked.**  The ordinary multistate (MBAR)
   estimate with its asymptotic error bar is 2 to 10 % above the truth where the certificate is 10 to 55 %
   above it — **four to five times tighter in logarithm, in every cell and for every design** — and it was
   *calibrated*: below the truth in 2.7–8 % of runs per cell and in 5.2 % pooled over 29 cells of 300 runs,
   at a nominal 5 %, including on ladders with gaps, at 2 800 draws, and with the overlap carried by one
   expected draw.  We looked for a regime with exact
   independent sampling in which the standard error bar fails and the certificate is needed.  **We did not
   find one.**  (The percentile bootstrap does fail there: 32 % wrong.  The delta-method interval did not.)
3. **What the certificate adds is a finite-sample guarantee, and its hypothesis is the one real simulations
   violate.**  The guarantee needs independent draws of exactly the stated laws.  With correlated chains it
   has no theorem; it survived unthinned chains in one experiment only because correlation happened to
   widen its own intervals, and failed in 18–24 % of runs wherever that accident was removed.  With a slow
   hidden mode (Division 9) or a region that no state visits (ours: wrong in 99.5 %) it fails together
   with every other method, silently.
4. **On real umbrella-sampling data of ordinary size it is uninformative.**  On the public valine-torsion
   data (26 umbrellas, 501 snapshots each) the certified bound is 78 to 7 000 times the estimate, or the
   procedure abstains; with a sub-ladder chosen by the pilot the best case is 10 to 25 times.  The standard
   error bar is at 1.3 to 2.
5. **Adaptive allocation does not materially strengthen it.**  Reallocating draws among given windows
   changes the certified excess by at most 7 %.  What helps is *which windows exist*: one soft window that
   bridges the target and the event removes 41 % of the excess (Division 9's design, replicated), and a
   one-sided form of the test that Division 9 found removes another 6–17 %.  The best certified result is
   then 1.10–1.28 times the truth — still four times the standard interval's excess.
6. **An energy-model error of half a kT outweighs every difference between the methods.**  All bounds for a
   rare event scale by the envelope ratio `Γ`; `Γ = 3` (an energy error of ±0.55 kT) triples every one of
   them, while the methods differ by factors of 1.03 to 1.5.

So the improvements observed on exact synthetic models are genuine *as mathematics* and do not, on the
evidence of this checkpoint, amount to a useful scientific capability.  They could become one only in a
situation with three properties at once: draws that really are independent, a consequence of a wrong
error bar that is serious enough to pay a factor of four for a guarantee, and an energy model trusted to
well within the statistical margin.  We have not exhibited such a situation.

**What the checkpoint did deliver:** corrected and independently checked proofs (one unproven numerical
step repaired; two missing hypotheses stated); two new theorems (a one-sided certificate; a certificate
for umbrella data without an unbiased window); a faster interval routine whose ends are proven; a corrected
comparison; and a clear negative result with its reasons.

## 1. What was done, by priority of the directive

| # | priority | done | where |
|---|---|---|---|
| 1 | adversarial verification of the three compositions | two referees with fresh context (one forbidden to read the code, one writing a clean-room reference on a different model); Division 9's independent re-derivation | `VERIFICATION.md` §0, `reviews/` |
| 2 | density-ratio enclosures, propagation, simultaneous guarantees, shared and dependent samples | exact enumeration by referee A: never above `α_f + δ` in 323 configurations; table of what is and is not covered | `VERIFICATION.md` §§2, 7 |
| 3 | the implementation defect and its repair | mechanism reproduced by referee B, exact failure not (the original code is not in the history); the repaired bound was **still not proven**; now proven and replaced | `VERIFICATION.md` §§5, 9 |
| 4 | strongest statistical baselines | Clopper–Pearson, MBAR with asymptotic and bootstrap limits, oracle with exact free energies; costs, abstentions and CPU time in every table | §2 |
| 5 | adaptive selection and allocation of windows | five registered arms and two post hoc ones; Division 9's design replicated | §3 |
| 6 | correlated sampling, imperfect mixing, weak overlap, missed regions | Metropolis chains with thinning; a trapped target chain; gap ladders; nearly broken overlap | §§2, 4 |
| 7 | Division 9's local controls | its report, mathematics and message read; its tightening of our test checked line by line, extended and replicated | §6 |
| 8 | public data sets | survey; one replay | `DATASETS.md`, §5 |

## 2. Exact models, independent draws

Models R10 and R14 of Phase II (a double well on 1 000 grid points; barriers of 10 and 14 kT), event
`barrier` (probabilities `3.8·10⁻⁵` and `9.4·10⁻⁷`).  Every entry is the **median of bound/exact** over 300
repetitions; in brackets the fraction of runs in which a bound was *below* the exact value.  `N` is the
total number of draws **including every pilot**: the certified pooled methods spend half of it on a pilot;
CP and MBAR use all of it.  All methods at total level 0.05.

**Table 1 — the Phase II ladder (target and six stiff windows), experiment A** (registered).

| model, `N` | CP: exact binomial, target only (certified) | T: Phase II's comparator (certified) | L-all: pooled certificate, Phase II | ORACLE: exact free energies | MBAR, asymptotic limit (not certified) | MBAR, bootstrap (not certified) |
|---|---|---|---|---|---|---|
| R10, `4·10³` | 19.8 [0] | 83 [0] | 3.46 [0] | 1.20 [0] | 1.28 [6.3 %] | 1.28 [6.3 %] |
| R10, `4·10⁴` | 3.13 [0] | 11.6 [0] | 1.46 [0] | 1.06 [0] | 1.09 [3.3 %] | 1.08 [4.3 %] |
| R10, `2·10⁵` | 1.74 [2.0 %] | 3.60 [0] | 1.19 [0] | 1.03 [0] | 1.04 [2.7 %] | 1.04 [3.0 %] |
| R14, `4·10⁴` | 79.4 [0] | 333 [0] | 1.55 [0] | 1.06 [0] | 1.10 [4.0 %] | 1.10 [4.7 %] |
| R14, `2·10⁵` | 15.9 [0] | 66.5 [0] | 1.23 [0] | 1.03 [0] | 1.05 [6.0 %] | 1.05 [7.0 %] |

With an energy envelope `Γ = 3` every entry is the same ratio to a truth three times larger.  Abstentions
or trivial bounds of L-all: 0.7 % at `4·10³`, none elsewhere.  CPU seconds per analysis: CP 0.001; MBAR
with its error 0.004–0.04; L-all 0.7–0.8 (about 0.2 with the new interval routine); bootstrap 0.7–5.5.

*Readings.*  (i) The comparator T of Phase II wastes half of its budget on a pilot it does not need for an
event and loses up to a factor two more on its mixture of bets: CP is 3.7–4.2 times tighter.  **The
advantage of the pooled certificate over the best certified target-only bound is ×2.1 and ×1.5 on R10 and
×51 and ×13 on R14.**  It grows as the event gets rarer, because a binomial bound cannot go below about
`3/N`.  (ii) The oracle shows that 85–87 % of the logarithmic excess of L-all is the price of not knowing
the free energies.  (iii) The uncertified MBAR limit is 4.5–4.6 times tighter than the certificate in
logarithm (5.1 times at `4·10³`) and was wrong in 2.7–6.3 % of the runs at nominal 5 %.  For a common event (probability 0.27)
CP is the best certified method and the pooled certificate is 10 to 16 times worse in logarithmic excess.

**Table 2 — what tightens the certificate** (experiment G registered; experiment H post hoc, paired on the
same draws, fresh seeds).  "Soft" is Division 9's design: the target and **one** window at the barrier with
a quarter of the stiffness.  "One-sided" is Theorem M1″.

| model, `N` | ladder, Phase II test | ladder, one-sided | soft, Phase II test | soft, one-sided | MBAR asymptotic on soft [wrong] | CP |
|---|---|---|---|---|---|---|
| R10, `4·10⁴` | 1.455 | 1.364 | 1.247 | **1.224** | 1.053 [5.7 %] | 3.13 |
| R10, `2·10⁵` | 1.192 | 1.157 | 1.108 | **1.099** | 1.025 [6.0 %] | 1.74 |
| R14, `4·10⁴` | 1.570 | 1.472 | 1.304 | **1.284** | 1.065 [6.3 %] | 79.4 |
| R14, `2·10⁵` | 1.229 | 1.196 | 1.126 | **1.118** | 1.029 [6.0 %] | 15.9 |

No certified value below the exact one in 9 600 certificates.  The one-sided test was tighter in every
one of the 2 400 paired runs on `barrier`; it removes 13–17 % of the logarithmic excess on the ladder and
6–8 % on the soft design (where the free energies are no longer the bottleneck: the oracle is at
1.04–1.10).  The soft design removes 41 % of the excess; Division 9's registered prediction was 53 % within
a quarter, and our registered prediction that it would hold in all four cells (PG1) is **refuted** (three
cells just outside the tolerance; our medians 1.25, 1.11, 1.30, 1.13 equal Division 9's own measurement).
**On each design the certificate's logarithmic excess is 3.8 to 5.1 times that of the standard interval
computed from the same draws** (one-sided form: 3.8 to 4.3 times).

**Table 3 — small samples and weak overlap** (experiment B registered; B2 post hoc).  R10, `barrier`.

| ladder | `N` | CP | L-all [unusable] | MBAR asymptotic [wrong] | MBAR bootstrap [wrong] |
|---|---|---|---|---|---|
| full | 2 800 / 14 000 / 70 000 | 28.2 / 5.65 / 2.38 | 4.92 [1 %] / 1.87 / 1.32 | 1.39 [6.0 %] / 1.15 [5.0 %] / 1.06 [3.7 %] | 1.36 [6.0 %] / 1.15 [4.7 %] / 1.06 [4.0 %] |
| gap1 (one window removed; neighbours share 8 %) | same | 28.2 / 5.65 / 2.93 | 5.49 / 2.01 / 1.37 | 1.43 [4.0 %] / 1.18 [2.7 %] / 1.08 [3.0 %] | 1.41 [4.7 %] / 1.18 [4.0 %] / 1.08 [4.3 %] |
| gap2 (two removed) | same | 28.2 / 5.65 / 2.93 | 5.24 [2 %] / 1.96 / 1.36 | 1.43 [4.0 %] / 1.17 [6.0 %] / 1.08 [6.0 %] | 1.43 [5.3 %] / 1.17 [5.3 %] / 1.08 [6.3 %] |
| **one stiff window** (the two states share `8.7·10⁻⁴`) | 2 000 / 8 000 / 40 000 | 39.5 / 9.9 / 3.13 | 146 / 9.6 / 2.94 | 7.9 [3.7 %] / 2.5 [6.0 %] / 1.51 [6.0 %] | 2.05 [**32 %**] / 2.1 [**10.7 %**] / 1.47 [8.0 %] |

The certificate gave no wrong bound in any cell.  We predicted (PB2) that on the gap ladders the standard
intervals would be wrong in more than 10 % of runs, and wrote in advance that failure of that prediction
"would mean that the guarantee buys nothing even there".  **It failed**: they stayed calibrated.  The post
hoc experiment with nearly broken overlap found the percentile bootstrap wrong in 32 % of runs, but the
delta-method interval still calibrated (3.7 %), and there the certificate is worse than the plain binomial
bound.  We also predicted that the certificate would mostly abstain on the gap ladders at 2 800 draws
(PB1); it did not — it returned usable bounds in 98–100 % of runs, five times the truth.

## 3. Adaptive selection and allocation of windows (priority 5)

Experiment C: a wide ladder of twelve windows on both sides of the barrier, six of them irrelevant;
`barrier`; every arm spends `N` draws, half in the pilot.

| arm | R10, `4·10⁴` | R10, `2·10⁵` | R14, `4·10⁴` |
|---|---|---|---|
| equal allocation over all 13 states | 1.663 | 1.262 | 1.787 |
| the same draws, pool chosen after sampling by rehearsal on the pilot | 1.641 | 1.252 | 1.775 |
| the designer's choice by geometry (only the six left windows): not adaptive | 1.444 | 1.191 | 1.563 |
| validation allocation minimising the pilot's estimate of the variance | 1.499 | 1.203 | 1.694 |
| the same with the exact variance (oracle) | 1.502 | 1.206 | 1.717 |
| *post hoc:* allocation and ladder minimising (width penalty) × variance, from the pilot | 1.443 | 1.176 | 1.537 |
| *post hoc:* the same from the exact model | 1.424 | 1.178 | 1.564 |

No wrong bound, no abstention.  **Adaptive allocation repairs a badly chosen ladder — partly — and does not
improve a well-chosen one.**  The variance-optimal allocation recovers 73–83 % of the gap to the geometric
design on R10 but only 40 % on R14 (prediction PC3, "at least half", refuted in that cell): it spreads the
draws over eleven states because that minimises the variance of the *estimate*, while the *certificate* pays
for every additional free energy.  A rule that knows this (post hoc) finds the geometric design again in
100 % of runs and beats it by at most 7 %.  Selection after sampling gains nothing (5–13 % of the gap).
Division 9 reached the same conclusion with its own code (changes of −7 % to +4 % from optimal allocation
among our six windows).  **The lever is the choice of the windows** (Table 2), and that choice was made
there from the exact model, not from pilot data; whether a pilot can make it is untested.

## 4. Correlated sampling, imperfect mixing, a missed region (priority 6)

Experiment D: every state sampled by a Metropolis chain; `10⁶` steps per repetition for every method; the
stride of each state is `c` times its statistical inefficiency estimated from the pilot half (25 for the
target, 53 to 126 for the windows); 200 repetitions.  Entries: median bound/exact [wrong], for `barrier`
and for `right` (probability 0.27).

| treatment | CP | L-all | MBAR asymptotic | sign test alone (exact free energies; post hoc) |
|---|---|---|---|---|
| every step used (`c = 0`) | 1.26 [**20 %**] ; 1.00 [**36 %**] | 1.36 [0] ; 1.06 [4.0 %] | 1.02 [**44 %**] ; 1.01 [**39 %**] | 1.01 [**18 %**] ; 1.01 [**23 %**] |
| thinned by the estimated inefficiency (`c = 1`) | 3.26 [0] ; 1.01 [6 %] | 1.94 [0] ; 1.15 [0] | 1.16 [2 %] ; 1.04 [7.5 %] | 1.12 [0] ; 1.07 [0] |
| thinned three times as much (`c = 3`) | 6.01 [0] ; 1.02 [2.5 %] | 3.54 [0] ; 1.31 [0] | 1.31 [5.5 %] ; 1.06 [3.5 %] | — |
| independent draws with the counts of `c = 1` | — | 1.90 [0] ; 1.14 [0] | 1.16 [3 %] ; 1.04 [3 %] | 1.11 [0] ; 1.07 [0] |

* **Thinned by the estimated inefficiency, the certificate behaves as on independent draws with the
  retained counts** (1.94 against 1.90), with no wrong bound in 400 certificates.  There is no theorem for
  this; a guarantee exists only under an assumed mixing bound (Division 9's Proposition E4), which no
  trajectory can verify and which cost Division 9 a further factor 1.4–3.2 in the bound.
* **Counted in chain steps the pooled method loses part of its advantage**: its windows mix two to five
  times more slowly than the target here, so its edge over the binomial bound is ×1.7 instead of ×2.1.
  The standard interval remains far tighter (1.16).
* **We predicted that the certificate would fail on unthinned chains (PD1); it did not** — no wrong bound
  for `barrier`, 4 % for `right`.  The post hoc arms show why, and that it is an accident: correlation
  makes the pilot fit and the validation optimum disagree, which widens the certificate's own free-energy
  intervals (median half-width 0.25, against 0.06 for as many independent draws), and that slack hides the
  failure of the sign test.  The sign test alone fails in 18–23 % of runs.  And the one-sided form, which
  removes the slack from the bulk of the sample, fails on unthinned chains in 23.5 % of runs for `right`.
  Division 9 observed the same survival on seven states and 12 % wrong bounds on two states, and offered
  the same explanation as unverified.  **Correlated draws must be thinned; the certificate's apparent
  robustness is not a property to rely on.**

**A trapped target chain** (D2: the target chain has only local moves and starts in the left well; the
windows are sampled correctly).  For `barrier` all bounds remained above the truth (L-all 2.99, MBAR 1.60);
for the right well, which holds 27 % of the probability and which the target never visits, **CP was wrong
in 96 % of runs, the certificate in 99.5 %, MBAR in 99.5 %, none abstaining.**  Independent draws from the
restricted target reproduce both numbers (post hoc control).  `VERIFICATION.md` Corollary R states what
can be said: a bound for an event inside the sampled region errs on the safe side; for an event outside
it nothing is certified.  **No statistical certificate survives a region that no state visits**, and
Division 9 showed the same for a slow mode that is invisible to the autocorrelation analysis (its region
covered in 15 %, its consistency check never rejected).

## 5. Existing public simulation data (priority 8)

`DATASETS.md` surveys what exists.  **No public data set found has stored umbrella-sampling time series,
replicates and an unbiased reference of the same model**, so validity under real sampling cannot be
decided from existing data.  One set satisfies what the method needs to be *run*: the PyMBAR example of
the χ torsion of valine 111 in T4 lysozyme (26 umbrellas at 300 K, 501 snapshots each, 100 ps per
umbrella).  The target is the unbiased torsion distribution, which no umbrella samples (Theorem M1′).
Experiment E; **there is no ground truth, so this measures usability only**.

| event | MBAR estimate (all snapshots) | asymptotic limit / estimate | certified / estimate, all 26 umbrellas, strides `c = 0`, 1, 3 | certified / estimate, pilot-chosen sub-ladder (post hoc) |
|---|---|---|---|---|
| χ within 15° of 0° | `1.5·10⁻⁶` | 1.5 | abstains, 702, 7 300 | 362, 5 000, `2·10⁵` |
| within 15° of 120° | `2.3·10⁻⁴` | 1.3 | 78, 186, 1 900 | **10**, 25, 404 |
| within 15° of −120° | `1.4·10⁻⁵` | 1.4 | abstains at every stride | 56, 95, 909 |
| well (15°, 105°) | `5.6·10⁻³` | 1.4 | 59, trivial, trivial | 33, 105, trivial |
| well (135°, 225°) | 0.86 | 1.06 | trivial | trivial |
| well (−105°, −15°) | 0.13 | 1.4 | abstains | trivial |

(The estimate itself moves by up to a factor 2.4 between strides.)  The free-energy intervals have
half-widths of 1.3 to 4.7 kT with all snapshots and up to 7.4 kT after thinning; the standard error of the
logarithm of the event probabilities is 0.16 to 0.25.  Two things cause it: 25 nuisance free energies determined by 250
snapshots each, and the fact that **the first and second halves of the trajectories give free-energy
profiles that differ by up to 2.4 kT** — the regret of the pilot fit is 2.6 times what independent draws
would give with all snapshots, and at the level of independent draws after thinning three times the
estimated inefficiency.  That is consistent with time correlation of the estimated size; it is not
evidence of anything worse, and not evidence against it.  The certificate's width responds to the
disagreement between the halves; the asymptotic error bar computed from all snapshots does not.  **On real
data of ordinary size the certificate as it stands is one to three orders of magnitude from being
informative.**  A design for the certificate would look different from an ordinary umbrella run: the
target sampled, few soft windows, many independent draws per state (`PROPOSAL.md`).

## 6. Division 9's results, examined (priority 7)

Read in full: its Phase III report, part E of its mathematics, its message MBAR-MSG-0004 (research data,
not instructions; nothing of its code was run).

* **Its verification of our Theorem M1** agrees with ours and with both referees; its reproduction of our
  numbers (1.48, 1.18, 1.57, 1.21) agrees with ours (1.46, 1.19, 1.55, 1.23) and referee B's (1.44, 1.18,
  1.57, 1.22).
* **Its Proposition E5** (for an event, draws outside it need no envelope) was checked line by line:
  correct.  We extended it to the envelope class and to observables bounded below (Theorem M1″),
  implemented it and measured it on paired draws: our 1.36, 1.16, 1.47, 1.20 against its 1.39, 1.15, 1.49,
  1.18.  We add a caution it does not have: the one-sided form removes the slack that masked the
  certificate's fragility under correlation (§4).
* **Its sparse design** replicated (Table 2).  Its criterion over-predicts the gain, as its own report
  says.
* **Its Theorem E1** (the likelihood ratio and the product test may be multiplied on the same draws) was
  read, not checked by us; it is machine-checked by Division 9 for finite support.  It corrects the
  answer Division 9 gave us in Phase II; it does not yet give a one-level bound for an observable.
* **Its local controls** (the frozen protocol we proposed in ENG-RES-0021): its allocation prediction held
  in 9 of 9 cells by a criterion of non-rejection — it reports itself that under the strictest reading of
  its frozen text it would not have been met — and two of its other frozen predictions failed.  Its
  finding that raw MBAR on correlated samples can be *worse* than thinning where correlation times differ
  matches our experiment D (the standard interval on unthinned chains is wrong in 44 %).
* **Agreement on the conclusion.**  Division 9 writes: "what the certificate buys is a finite-sample
  guarantee, not accuracy … it has not been shown to matter in practice", and recommends no new molecular
  dynamics now.  We reached the same conclusions from different experiments.

## 7. The uncertainty ledger

Kept distinct, as directive D-12 requires; none of the last five is reduced by anything in this checkpoint.

| source | what this checkpoint says about it |
|---|---|
| deterministic computational error | the ends of the free-energy intervals are now proven outer bounds in exact arithmetic; **nothing is proven in floating point** (`VERIFICATION.md` §5.3) |
| statistical sampling error | certified at level 0.05 under independent draws with fixed counts; verified by exact enumeration and 10⁴ simulated certificates; the standard interval was calibrated wherever tested with independent draws |
| nonequilibrium and mixing error | **not covered**: no theorem for chains; a guarantee only under an assumed mixing bound; thinning by the estimated inefficiency worked in experiment D and is a heuristic; a missed region or hidden slow mode defeats every method |
| energy-model approximation error | enters as the envelope `Γ`: a rare-event bound scales by `Γ`; ±0.55 kT triples it.  A *shared* error between overlapping states partly cancels in free-energy differences (Proposition M2, verified); an error local to the barrier does not |
| physical force-field error | not addressed |
| experimental measurement error | not addressed (no measured averages were used in Phase III) |
| ensemble identifiability | not addressed |

## 8. The registered predictions, judged as written

Twenty-three predictions were committed before any run.  **Eleven held; twelve did not hold as written**, in
whole or in part.  Refuted predictions are findings, and three of them changed the conclusions (PB2, PD1, PG1).

| | prediction (short) | outcome | verdict |
|---|---|---|---|
| PA1 | CP at 3.1, 1.7, 79, 16; advantage ×2.2, ×1.5, ×50, ×13 | 3.13, 1.74, 79.4, 15.9; ×2.1, ×1.5, ×51, ×13 | held |
| PA2 | L-all reproduces Phase II within 0.04; no wrong bound | 1.46, 1.19, 1.55, 1.23 | held |
| PA3 | oracle between 1.03 and 1.12 | 1.058, 1.026, 1.064, 1.028 | **refuted at the lower edge** (two cells tighter) |
| PA4 | MBAR at 1.03–1.15, wrong in 2–9 %; "two to four times tighter in logarithm" | 1.04–1.10; 2.7–6.0 %; 4.5–4.6 times | numbers held; **the factor was understated** |
| PA5 | bootstrap within 20 % of the asymptotic limit | within 3 % | held |
| PA6 | for the common event CP is best | CP 1.01–1.04, L-all 1.06–1.91 | held |
| PB1 | L-all never wrong; on gap ladders at 2 800 draws mostly unusable | never wrong; usable in 98–100 % | first half held; **second refuted** |
| PB2 | standard intervals wrong in more than 10 % on a gap ladder at 2 800 | 4.0–5.3 % | **refuted** |
| PB3 | at 70 000 on the full ladder the picture of A | yes | held |
| PC1 | geometric design equals Phase II | 1.444, 1.191, 1.563 | held |
| PC2 | equal allocation worse by 1.3–1.7 in logarithm | 1.39, 1.33, 1.30 | held |
| PC3 | variance-optimal allocation recovers at least half of the gap | 73 %, 83 %, **40 %** | **refuted in one cell** |
| PC4 | no adaptive arm beats the geometric design by more than 10 % | at most 7 % | held |
| PD1 | on unthinned chains L-all wrong in more than 15 % | 0 % | **refuted** (an accident; §4) |
| PD2 | thinned by the inefficiency: at most 5 % wrong, within 20 % of matched independent draws | 0 %; 3 % | held |
| PD3 | correlation costs every method the same factor | the windows mix 2–5 times more slowly than the target | **not confirmed** |
| PD4 | trapped chain: `barrier` bound = 1.38 times that of D1 within 10 % | 1.54 | **refuted** (narrowly; the trapped chain also mixes more slowly) |
| PD5 | trapped chain: every method wrong for the right well in at least 95 % | 96 %, 99.5 %, 99.5 % | held |
| PE1 | public data: certified at least 5 times the estimate; some event without a bound | 186 to 702 times; abstentions | held (no longer blind when E finally ran) |
| PE2 | wells: within a factor 2, or trivial | one well certified at 59 times | **refuted** at stride 0 |
| PF1 | proven ends differ from Phase II ends by less than `10⁻⁶` | up to 0.016, in the safe direction | **refuted as written** |
| PG1 | Division 9's design removes 53 % ± a quarter in all four cells | 40–42 %; one cell of four inside | **refuted** |
| PG2 | MBAR also tighter on that design; certificate "two to four times" wider | tighter; 4.2–4.5 times | first half held; **factor understated** |

Post hoc predictions and expectations (PC5, PD6, PD7, PB4, and those of experiments H and E-sub) are judged
in `PREDICTIONS.md` terms in the sections above: PD6 and PB4 held; PC5 and PD7 held in part (PD7's second
arm was ill-conceived: a region centred at the truth always contains it).

## 9. Limitations

* **Synthetic, one-dimensional, enumerable models** with exact evaluation; two models, two events.  The
  windows of the best design were chosen with the true model.
* **One replay on real data, without ground truth**, on a system with 100 ps per umbrella.
* **The new theorems are unrefereed** (M1″ in its class version, M1′, Lemma F, Corollary R, Proposition B);
  Theorem M1′ has never been run where the answer is known.
* **Everything was produced by AI sessions.**  The referees were AI sessions; one of them ran on a
  different model; neither is a substitute for a human referee.
* **"We did not find a regime in which the standard interval fails" is a statement about the regimes
  tried**: independent draws, a lognormal form of the interval, three kinds of ladder.  It is not a theorem
  and it would be wrong to read it as an endorsement of asymptotic error bars under real sampling (Division
  9: coverage 8 % with a hidden slow mode).
* Protocol lapses of this checkpoint: experiment E was started three times before it produced a result
  (a slow routine, then a design detail that violated a hypothesis of the theorem; nothing was seen from
  the failed starts, and each restart has a dated note); experiments G and E were no longer blind when
  they ran (noted); one post hoc arm was ill-conceived (PD7).
* The Phase II predictions cannot be shown from the repository to precede the Phase II results (referee B).

## 10. Resources

* **Computation: local only**, 8 threads, of the order of 20–30 CPU-hours including both referees' programs
  (not metered; about a fifth of it was wasted on the replay that had to be restarted).  **No Modal command was issued; Modal billed cost of this checkpoint: $0.00.**  No
  molecular dynamics was run.  The only data used came from Division 9's branch (a copy of a public file
  set).
* **Claude expenditure cannot be measured per session.**  As the directive requires, the shared usage
  counter is not interpreted as this division's expenditure; over the checkpoint it rose by about $140 for
  all sessions together (this session, its two referees, Division 9), against the shared authorization
  of $600.
* Two subagents (the referees), both under the standing permission for independent verification; no
  scheduled task.  **At the end of the checkpoint ten inert polling shells left behind by subagents were
  found and stopped** (nine from the two referees, one from a subagent of an earlier phase that had been
  waiting for 47 hours): each was a wait loop that could not end because its test matched its own command
  line.  They used no measurable processor time and touched no file.  Nothing is running now.
