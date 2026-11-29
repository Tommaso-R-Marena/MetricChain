# Phase III — what should follow: no molecular-dynamics campaign now, and a gated plan

*Computational Research Division, directive D-13, 2026-11-28/29.  The directive asks for "a precise proposal
for a subsequent molecular simulation campaign if the evidence warrants one".  This is a proposal, not a
decision; nothing in it is authorized, and nothing in it has been started.*

> **Added 2026-11-29 (directive D-14).**  The research owner authorized stage 0a (section 2 below) and
> nothing else.  It has been run against criteria frozen before the run: **the first clause of the gate at
> the end of section 2 is not met** — the one-sided certificate, with windows chosen from the pilot, is 4.0, 12.0 and
> 4.4 times wider than the standard interval in logarithmic excess at N = 10⁵ (allowed: 2.5), with no wrong
> bound.  By this proposal's own rule the gate fails whatever stage 0c might show, and the recommendation
> is to close this line and keep its mathematics.  Result: [`STAGE0A.md`](STAGE0A.md).  Stages 0b, 0c and 1
> have not been started and are not proposed.  Two figures in the description of stage 0a below were
> wrong and were corrected in the protocol before the run: the download is 6 MB, not "about 50 MB", and
> the cost was about twelve CPU-hours, not "of the order of one".  The text below is unchanged.
>
> **Closed 2026-11-29 (directive D-15).**  The research owner closed this line of work.  The plan below is
> no longer a proposal: stages 0b, 0c and 1 will not be run.

## 1. Recommendation

**The evidence does not warrant a molecular-dynamics campaign, on Modal or elsewhere, at this stage.**  The
$80–130 campaign proposed in Phase II remains unwarranted, and so does the optional GPU pilot.  No Modal
expenditure is requested.  Division 9 reached the same recommendation independently ("not recommended now:
new molecular dynamics").

Reasons, from `REPORT.md`:

1. **Nothing a campaign could show would change the answer on accuracy.**  With independent exact draws the
   certificate is four to five times wider (in logarithm) than the standard error bar, which was calibrated
   (wrong in 5.2 % of runs pooled over 29 cells, at a nominal 5 %).  Real sampling can only add to the certificate's difficulties (§4 of the report), not
   remove that factor.
2. **A campaign cannot test the guarantee where it matters.**  The guarantee assumes independent draws.  A
   molecular simulation delivers correlated ones; with thinning there is no theorem, and with a certified
   mixing bound the bound itself is an assumption no trajectory can check.  A campaign would measure the
   behaviour of a heuristic.
3. **On real data of ordinary size the certificate is one to three orders of magnitude from informative**
   (experiment E), for reasons that are understood and that more simulation of the same kind would not
   cure: an unsampled target, 25 nuisance free energies, a few hundred snapshots per window.
4. **Validity cannot be scored without a reference**, and producing a reference — a long unbiased
   simulation of the same model — is the expensive part of any campaign.  The one public reference found
   (three 250 ns runs of alanine dipeptide, `DATASETS.md`) can be used *without any new simulation* (stage 0
   below).
5. **An energy-model error of half a kT outweighs the whole statistical margin** the certificate concerns.

## 2. What the evidence does warrant: stage 0 (no simulation, local, no cost)

Three pieces of work, each small, each able to end the line of research or to justify stage 1.

**0a. A finite-population test on a real free-energy landscape.**  Take the 750 000 stored (φ, ψ) frames
of the public alanine-dipeptide data as an *exact finite population*: with uniform weights it is the target;
weights `exp(−b_j(φ, ψ))` for harmonic biases `b_j` define window states exactly; draws with replacement are
exact independent draws.  Everything is enumerable, so the truth is known to rounding, on a two-dimensional
landscape with real basins and barriers instead of our one-dimensional double well.
* Events, fixed before any run: the left-handed helix basin and the transition region between the β and α
  basins (probabilities of the order `10⁻²` to `10⁻⁵`; to be fixed from the population before sampling it).
* Designs: the target with one, two and four soft windows chosen *from a pilot* by Division 9's design
  rule — which so far was applied with the exact model only; and an umbrella-only design without the
  target, for Theorem M1′, which has never been run where the answer is known.
* Methods: Clopper–Pearson; the certificate in its one-sided form with the proven intervals; MBAR with its
  asymptotic limit.  `N = 10⁴, 10⁵`; 300 repetitions.
* It tests the method on realistic geometry.  **It does not test realistic sampling**, and must not be
  reported as if it did.
* Cost: of the order of one CPU-hour; one download of a public file (about 50 MB; licence CC BY 4.0).

**0b. Mathematics that attacks the factor four.**  In order of expected yield:
1. *The price of the nuisance free energies.*  The region's squared width carries `ln(1/α_f) + (K − 1)` at an
   even split.  A plug-in reference that is updated in blocks (a prequential region) has regret of order
   `((K − 1)/2)·ln(number of blocks)` and uses every draw, with no pilot half.  Division 9 measured 10–14 %
   narrower intervals from eight batches; the limit of that idea has not been worked out.
2. *The upper envelope without a box.*  With the one-sided test only the upper envelope on the event is
   needed, and `sup` over the region of the density ratio at a point is a **convex** programme (the
   minimum of a log-sum-exp over a convex set), to which Lemma F applies.  This replaces the box of
   intervals by the region itself.  Expected to matter when many windows overlap the event.
3. *One level instead of two.*  Division 9's joint e-value (its Theorem E1) multiplies the likelihood
   ratio and the product test on the same draws; turning it into a bound for an observable needs the same
   convex programme.
* Target: bring the certificate's logarithmic excess from four to five times the standard interval's to
  about two times.  Each item is a statement with a proof and a paired experiment on the existing models.

**0c. One search, registered in advance, for a case where the guarantee is needed.**  A named family of
models and sample sizes with independent draws in which the delta-method interval is predicted to fail
(heavy-tailed weights: a target whose rare region is reached by a window only through its far tail), and a
single registered criterion.  In this checkpoint the corresponding prediction failed twice (PB2, and the
post hoc B2 for the delta-method interval).  A third failure should be read as the end of the argument
that the guarantee is needed for independent draws.

**Gate.**  Stage 1 is proposed only if, after stage 0, **both** hold:
* on the finite-population test the one-sided certificate, with windows chosen from the pilot, is within
  a factor 2.5 in logarithmic excess of the standard interval at `N = 10⁵`, with no wrong bound in 300
  repetitions per cell; and
* either the search of 0c produces a reproducible case in which the standard interval is wrong in more
  than 15 % of runs while the certificate is valid and below the binomial bound, or the research owner
  names an application in which a finite-sample guarantee is required for its own sake.

If the gate fails, the recommendation is to close this line and keep its mathematics (the corrected
theorems and the interval routine) as a documented result.

## 3. Stage 1, if the gate is passed (requires separate authorization)

A small umbrella-sampling campaign **designed for the certificate**, not an ordinary one.  Stated precisely
so that it can be costed and refused or approved; none of the numbers below has been benchmarked.

| item | specification |
|---|---|
| system | alanine dipeptide (Ace-Ala-NMe) in explicit water, the force field and settings of the public reference data set as far as its documentation allows (AMBER ff99SB-ILDN, TIP3P, 300 K); every difference from the reference set-up is an energy-model error and must be listed and bounded |
| reference | the three public 250 ns runs, **only if** a short unbiased run of ours reproduces their basin populations within their own run-to-run spread; otherwise our own reference, which then dominates the cost |
| states | the unbiased target (so that Theorems M1 and M1″ apply) and two to four soft harmonic windows in φ, chosen from a pilot by the design rule tested in stage 0 |
| independence | many short independent replicas per state, started from decorrelated configurations, rather than few long ones; one retained configuration per replica segment longer than a declared multiple of the measured relaxation time.  This is still an assumption, and will be reported as one |
| counts | fixed before the validation part is looked at; the split into pilot and validation by replica index |
| events | the two of stage 0, fixed in advance |
| size | pilot: 4 states × 10 replicas × 1 ns; validation: 4 states × 40 replicas × 1 ns; about 200 ns in total |
| endpoints, registered | (1) certified bound against the reference probability with the reference's own uncertainty; (2) the same for the standard interval; (3) calibration of the standard interval across 20 disjoint sub-campaigns; (4) abstentions; (5) cost per method including the pilot |
| what it cannot show | validity at the 5 % level (20 sub-campaigns cannot distinguish 5 % from 20 %); anything about another molecule; anything about a force field |
| cost | unmeasured.  A ten-minute local benchmark must precede any estimate.  Order of magnitude expected: a few days on this machine's eight threads, or a few tens of dollars of GPU time; **no GPU time is requested here** |

## 4. What is not proposed

* The Phase II campaign on hydration free energies: alchemical states, whose density ratios depend on
  energies, so the bound `B` that the certificate needs does not exist without a further assumption
  (`VERIFICATION.md` §6).
* Any held-out evaluation.  The sealed material of the programme has nothing to do with this work and was
  not touched.
* Any statement about biological accuracy.
