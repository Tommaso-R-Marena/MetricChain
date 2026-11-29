# Stage 0a — result: the first clause of the gate is not met

*Computational Research Division, directive D-14 (`../DIRECTIVES.md`), 2026-11-29.  Stage 0a of
[`PROPOSAL.md`](PROPOSAL.md): a finite-population test on the stored frames of a public data set.  The
protocol (`experiments/eng/phase3/stage0a/PROTOCOL.md`) was committed and pushed before any draw was made
from the population; this file reports the outcome against it.  Stages 0b, 0c and 1 have not been started
and are not proposed.*

> **Decision, 2026-11-29 (directive D-15).**  The research owner accepted the recommendation of section 9
> and closed this line of work.  The text below is as it was written before the decision.

## 1. Answer

**The criterion fixed in advance is not met, in any of the three events.**  At 10⁵ draws the certificate,
with windows chosen from a pilot, is 4.0, 12.0 and 4.4 times wider than the standard interval in
logarithmic excess; the gate allowed 2.5.  No campaign of the experiment reaches 2.5 in any event at
either budget (the smallest ratio is 2.8).

**The certificate was never wrong**: no certified value below the exact value in 10 800 certificates per
class.  That half of the criterion holds.

**Recommendation, as fixed before the run** (protocol, section 6, outcome 1): **close this line of work**
and keep its mathematics — the corrected theorems and the interval routine with proven ends — as a
documented result.  No stage 0b, 0c or 1; no molecular-dynamics campaign.  Section 9 says what speaks for
and against this beyond the rule itself; nothing there changes it.

**What this experiment is not.**  The population is a finite set of 750 000 stored points and every draw
is an exact independent draw.  The experiment tests the method on a realistic two-dimensional geometry.
It says nothing about correlated trajectories, incomplete mixing, missed regions, force fields or
molecules.  **It is not a validation of molecular-dynamics sampling**, and the absence of wrong
certificates here says nothing about real sampling, where the theorem's hypothesis of independent draws
does not hold.

## 2. What was done

| | |
|---|---|
| population | the 750 000 stored (φ, ψ) points of the public alanine-dipeptide data (mdshare, CC BY 4.0), as an exact finite configuration space: target = uniform; window = harmonic bias in the two torsions; every probability and supremum exact |
| events | **L** left-handed helix basin (probability 2.57·10⁻²); **T1** β/α transition strip, low saddle (5.15·10⁻³); **T2** β/α transition strip, high saddle (7.73·10⁻⁵, 58 points).  Fixed from an enumeration of the population, before any draw |
| budgets | N = 10⁴ and 10⁵ draws per campaign, **every draw counted**; 300 repetitions per event and budget |
| the certificate's campaigns | a design pilot of N/5 draws (the target and three probes at the centre of the event's box); Division 9's design rule applied to the pilot's weighted draws chooses windows from 435 candidates; then 4N/5 draws, of which a quarter is the certificate's own pilot.  **Dauto** (target plus 1, 2 or 4 windows, the number also chosen by the pilot) is the campaign the gate is applied to.  Controls: D1, D2, D4 (fixed number of windows), Dor (windows chosen with the exact population), F (three probes, no selection), DU4 (four umbrellas, target not sampled) |
| methods | **binomial bound**: exact (Clopper–Pearson) upper limit from N draws of the target, no pilot.  **Certificate**: Theorem M1″ (one-sided; Theorem M1′ for DU4), levels 0.02 + 0.03.  **Same test with exact free energies**: a reference, not a method.  **Standard interval**: multistate (MBAR) estimate with the delta-method error, one-sided 95 % limit, from every draw of the campaign including the pilot |
| order of events | protocol, code and evaluation script committed as `bac2ccb` and pushed by 03:47:36 UTC; the run started at 03:47:51 UTC and ended at 05:33:45 UTC; it recorded commit `bac2ccb` and a clean tree.  Nothing in the protocol, the code or the evaluation script was changed afterwards |

Every number below is bound ÷ exact value, a median over 300 repetitions, for the class without energy-model
allowance (Γ = 1), unless stated.  "Logarithmic excess" is the logarithm of that median.  Full tables:
`experiments/eng/phase3/stage0a/results/TABLES_real.md` (written by the frozen script).  Figures marked
*post hoc* come from `results/POSTHOC_real.md`, computed after the tables had been read; none enters a
criterion.

## 3. The decision criteria

**G1** — campaign Dauto, N = 10⁵, Γ = 1: ratio R of the logarithmic excess of the certificate to that of the
standard interval from the same campaign, at most 2.5 in each event.

| event | certificate | standard interval | log-excess, certificate | log-excess, standard interval | R | holds |
|---|---|---|---|---|---|---|
| L | 1.090 | 1.022 | 0.0860 | 0.0213 | **4.04** | no |
| T1 | 1.315 | 1.023 | 0.2740 | 0.0228 | **12.0** | no |
| T2 | 1.173 | 1.037 | 0.1592 | 0.0365 | **4.36** | no |

**G2** — no certified value below the exact value in D1, D2, D4, any event, budget or class: **holds**
(0 in 5 400 certificates per class).

**First clause of the gate (G1 and G2): not met.**

**V1** — the guarantee itself (a cell with more than 28 wrong values in 300 would contradict the level):
no cell; the largest count in any cell is zero.

The result does not depend on which campaign is taken as the gate cell.  R at N = 10⁵ for every campaign:

| event | D1 | D2 | D4 | Dauto | Dor | F | DU4 |
|---|---|---|---|---|---|---|---|
| L | 3.67 | 4.04 | 5.08 | 4.04 | 4.05 | 2.80 | 7.00 |
| T1 | 4.29 | 6.68 | 12.0 | 12.0 | 12.5 | 5.81 | 6.97 |
| T2 | 5.82 | 4.51 | 4.18 | 4.36 | 4.39 | 8.63 | 6.10 |

Against the tightest standard interval that is not flagged (any campaign), Dauto's certificate stands at
4.89, 12.2 and 4.85.  With the class Γ = 3 the ratios are 4.02, 12.1, 4.36 and the conclusions are the same.  A second
script that shares no code with the evaluation script recounts the same medians, ratios and counts from the
per-repetition file (*post hoc*, section 1 of `POSTHOC_real.md`).

## 4. The main table

| event | N | binomial bound | certificate, Dauto [wrong / none certified] | same test, exact free energies | standard interval, Dauto [wrong of 300] |
|---|---|---|---|---|---|
| L | 10⁴ | 1.11 | 1.33 [0 / 0] | 1.10 | 1.08 [16] |
| L | 10⁵ | 1.03 | 1.09 [0 / 0] | 1.03 | 1.02 [9] |
| T1 | 10⁴ | 1.27 | 2.84 [0 / 0] | 1.43 | 1.09 [19] |
| T1 | 10⁵ | 1.07 | 1.32 [0 / 0] | 1.08 | 1.02 [19] |
| T2 | 10⁴ | 6.13 | 3.99 [0 / 0] | 1.63 | 1.18 [**34**] |
| T2 | 10⁵ | 1.87 | 1.17 [0 / 0] | 1.05 | 1.04 [16] |

The binomial bound was wrong in 15, 17, 17, 16, 0 and 7 of 300 runs (its guarantee is at most 5 %, 15 in
expectation; 17 is within the noise of 300 runs).  The standard interval is nominally wrong in 15 of 300; it
is flagged above 24.

The certificate's medians for the other campaigns:

| event | N | D1 | D2 | D4 | Dor | F | DU4 |
|---|---|---|---|---|---|---|---|
| L | 10⁴ | 1.37 | 1.36 | 1.34 | 1.32 | 1.73 | 1.92 |
| L | 10⁵ | 1.09 | 1.09 | 1.09 | 1.09 | 1.20 | 1.24 |
| T1 | 10⁴ | 2.15 | 2.77 | 3.78 | 4.59 | 4.16 | 1.91 |
| T1 | 10⁵ | 1.14 | 1.19 | 1.32 | 1.32 | 1.30 | 1.21 |
| T2 | 10⁴ | 75.4 | 4.39 | 4.17 | 1.76 | 22.6 | 7.02 |
| T2 | 10⁵ | 1.45 | 1.22 | 1.16 | 1.16 | 2.47 | 1.49 |

## 5. What else the experiment showed

**5.1 Validity.**  No certified value below the exact value: 0 of 10 800 certificates in each class, over
six campaigns, three events and two budgets.  The closest any certified value came to the exact value was
1.044 times it (*post hoc*).  This includes the first test of Theorem M1′ (umbrellas only, target not
sampled) on a case where the answer is known: 0 wrong in 1 800.  The pooled count is not an independent
sample — the campaigns of one repetition share the design pilot — and 0 in 300 in one cell bounds that
cell's error rate only at about 1 %.  It agrees with the theorems; it does not prove them, and the proofs of
Theorems M1′ and M1″ are still checked by their author only.

**5.2 Against the binomial bound: one result I did not predict.**  For L and T1 the certificate is above
the binomial bound at both budgets (1.09 against 1.03, and 1.32 against 1.07, at 10⁵), as predicted.  **For
the rarest event, T2, it is below the binomial bound at both budgets**: 3.99 against 6.13 at 10⁴ and 1.17
against 1.87 at 10⁵.  I had predicted "above" at 10⁴.  The reason, checked exactly on the population
(*post hoc*, section 7 of `POSTHOC_real.md`), is the one the protocol named — the certificate can beat the
binomial bound only where the windows over-sample every point of the event — applied to a geometry I had
misjudged:

| event | largest value on the event of target density ÷ sampling-mixture density, four windows chosen with the exact population | as a share of its largest possible value |
|---|---|---|
| L | 0.249 | 5 % |
| T1 | 4.83 | 97 % |
| T2 | 0.0077 | 0.2 % |

T2 lies where the target almost never goes, so the four chosen windows together over-sample every one of
its 58 points at least 130-fold.  T1 lies on the edge of the most populated basin: at least one of its
points gets essentially nothing from the windows, whatever their number, and each added window dilutes the
target's own draws there (with four windows the mixture samples that point 4.8 times *less* than the target
alone would).  This is consistent with T1 having the worst ratio and with more windows making its
certificate worse (1.14 with one window, 1.32 with four, at 10⁵): the smallest value such a test can certify
rises with that density ratio, and for T1 it rises with every window added.

**5.3 The standard interval.**  Wrong in 739 of 10 800 runs, 6.8 % at a nominal 5 %.  By event and budget
(*post hoc* tabulation of registered counts): L 4.3 % and 4.2 %; T1 6.0 % and 4.6 %; T2 **15.3 %** at 10⁴ and
6.7 % at 10⁵.  It is calibrated for L and T1 and not for the rarest event at the smaller budget, where four
of the six campaigns that are run are flagged (wrong in 79, 65, 51 and 37 of 300 runs for D1, F, DU4, D2),
and with them the derived Dauto (34); at 10⁵ only the fixed probes are flagged (40 of 300).  Where it fails the estimate is skewed low: for D1 at
10⁴ the median estimate is 0.94 of the exact value and the true root-mean-square error of its logarithm is
0.20 against a reported 0.12.

**5.4 The second clause of the gate: an observation, not the registered search.**  That clause asks for a
case in which the standard interval is wrong in more than 15 % of runs while the certificate is valid and
below the binomial bound.  **No cell of this experiment is such a case** (*post hoc*, section 5 of
`POSTHOC_real.md`).  The standard interval exceeds 15 % in three cells (T2 at 10⁴: D1, F, DU4), and in all
three the certificate is above the binomial bound.  The certificate is below the binomial bound in ten
cells (all of T2 except those three and F at 10⁵), and there the standard interval is wrong in at most
12.3 % of runs.  The nearest cells are T2 at 10⁴ with two windows (standard interval wrong in 37 of 300,
certificate 4.39 against a binomial bound of 6.13) and Dauto (34 of 300; 3.99 against 6.13): the standard
interval is flagged, the certificate is valid and tighter than the binomial bound, and the threshold of
the clause is not reached.  Stage 0c was not authorized and was not run.

**5.5 Where the factor comes from** (*post hoc*, section 3 of `POSTHOC_real.md`).  With exact free
energies the same test would stand at 1.4, 3.2 and 1.4 times the standard interval's logarithmic excess in
the gate cell.  Not knowing the free energies — which costs the region with proven ends, taken as a box, the
declared bound, a quarter of the later draws for the certificate's pilot and part of the level — multiplies
that by 2.8, 3.8 and 3.0.  So even an idealised version fails the threshold in
T1, and the larger part of the gap everywhere is the price of the unknown normalising constants.  This is
the finding of Phase III on one-dimensional models (a factor four to five), repeated on a two-dimensional
landscape with windows chosen from a pilot.

**5.6 The design rule.**  Choosing windows from a pilot costs little at 10⁵: Dauto's logarithmic excess is
at most about 10 % above that obtained with windows chosen with the exact population, in all three events
(0.086 against 0.087; 0.274 against 0.281; 0.159 against 0.144).  At 10⁴ the pilot (500 draws per state) is too
small for T2: 3.99 against 1.76.  The fallback design was never needed.  But the rule minimises the variance
of the *estimate*, and that is the wrong objective for the certificate in T1, where both the pilot and the
exact population choose four windows (288 of 300 runs at 10⁵) and one window would have given 1.14 instead
of 1.32.  Against three fixed probes, selection removed 52 % of the logarithmic excess in L and 82 % in T2,
and nothing in T1.

**5.7 Umbrellas only (Theorem M1′).**  At 10⁵ a certified value in all 900 runs, at 1.24, 1.21 and 1.49
(target-sampling campaign with four windows: 1.09, 1.32, 1.16).  At 10⁴ the medians are 1.92, 1.91 and 7.02
with a long upper tail in T2 (90th percentile about a thousand times the exact value), and five runs in
which nothing below one was certified.

## 6. The registered predictions

Six of eleven held; five did not hold as written.  Judged mechanically by the frozen script.

| | prediction | outcome |
|---|---|---|
| Q1 | G1 fails in all three events; the first clause will not be met | **held**: R = 4.04, 12.0, 4.36 |
| Q2 | 3 ≤ R(L) ≤ R(T1) ≤ R(T2) and R(T2) > 6: the rarer the event, the larger the ratio | **failed**: T1 is the worst and R(T2) = 4.36.  The ordering seen on the stand-in population did not carry over (section 5.2) |
| Q3 | no certified value below the truth in any campaign, class or budget | **held**: 0 of 10 800 per class |
| Q4 | T2: certificate above the binomial bound at 10⁴, below it at 10⁵ | **failed** in its first half, in the certificate's favour: below at both budgets (3.99 against 6.13; 1.17 against 1.87) |
| Q5 | L and T1: certificate above the binomial bound at both budgets | **held** |
| Q6 | at 10⁵ Dauto within 25 % of Dor in L and T1, more than 25 % above it in T2 | **failed** for T2: about 10 % above there, not more than 25 %.  The pilot chose nearly as well as the exact population in all three |
| Q7 | at 10⁵ Dauto's log-excess below 0.8 times that of the fixed probes in all three events | **failed** for T1 (0.274 against 0.266); held in L and T2 |
| Q8 | at 10⁵ DU4 certified in at least 95 % of runs, median at most 1.5 times D4's | **held**: all runs certified; ratios 1.14, 0.92, 1.28 |
| Q9 | standard interval flagged in at least one campaign of T2 at 10⁴ | **held**: four of the six campaigns that are run |
| Q10 | standard interval flagged in no campaign of L or T1 at 10⁵ | **held** |
| Q11 | standard interval wrong in more than 7 % of runs pooled | **failed**: 6.8 %.  It was closer to its nominal level than I predicted |

The protocol's summary expectation was also half wrong: I wrote that the certificate would be "nowhere
clearly below the binomial bound" and that for the rarest event at the smaller budget "the binomial bound,
not the certificate, is the reliable statement".  In T2 the certificate is below the binomial bound by a
third at both budgets.

## 7. Uncertainty sources, kept apart

| source | in this experiment |
|---|---|
| deterministic computational error | none from discretisation: every supremum is a maximum over the stored points.  Floating point is not proven.  In a continuous configuration space the supremum over the event would itself need a certified bound; that step is absent here |
| statistical sampling error | the only source tested.  Certificate: 0.02 + 0.03 = 0.05, finite-sample, joint.  Binomial bound: 0.05, exact.  Standard interval: 0.05, nominal and asymptotic — observed 4.2 % to 15.3 % by event and budget |
| nonequilibrium and mixing error | **absent by construction; not tested** |
| energy-model approximation error | Γ = 1 (primary) and Γ = 3 (secondary tables; same conclusions) |
| physical force-field error | outside the experiment: the population is a set of numbers.  The stored runs disagree on L (2.8 %, 1.4 %, 3.5 %), so the data are not a converged reference for that basin |
| experimental measurement error | outside the experiment |
| ensemble identifiability | outside the experiment |

A narrow interval in these tables is a statement about sampling error in an idealised sampler.  It is not
evidence of an accurate molecular prediction.

## 8. Pilot costs, abstentions, overhead, baselines

* **Pilot costs** are inside every N for the certificate: N/5 for the design pilot and N/5 for the
  certificate's pilot, so the certificate's test uses 3N/5 draws.  The binomial bound uses all N draws from
  the target and needs no pilot.  The standard interval uses every draw of the campaign, pilot included.
* **Abstentions and runs without a certified value**: 6 of 10 800 (Γ = 1) and 7 (Γ = 3), all at 10⁴: one
  abstention because the declared bound was exceeded (T2, two windows), and five (six) runs of the
  umbrella-only campaign in which nothing below one was certified.  All are counted as the trivial bound 1
  in every median.  No certificate abstained for a failed fit; the fallback design was used 0 times in
  1 800 repetitions.
* **Baselines**: the exact binomial bound with the whole budget; the standard interval from every draw of
  the same campaign, and beside it the tightest non-flagged standard interval of any campaign.  Not
  included, as declared before the run: the percentile bootstrap (the weaker standard limit in Phase III,
  at two hundred times the cost) and the two-sided certificate for the target-sampling campaigns.
* **Computational overhead**, CPU-seconds per repetition at N = 10⁵: selection of windows 5.7 to 6.7;
  certificate 2.2 to 5.4; standard estimate 0.2 to 1.0.

## 9. Recommendation

**Close this line of work.**  That is what the criterion fixed before the run prescribes, and I agree with
it on the merits:

1. The threshold is missed by a wide margin and in every event (4.0, 12.0, 4.4 against 2.5), by every
   campaign, and — in T1, with the windows the rule chooses — even by the idealised test with exact free
   energies.  I know of no change inside
   the present construction that removes a factor of this size, and I have not looked for one: that would
   be a new investigation.
2. Where the standard interval is calibrated, which here is everywhere except the rarest event at the
   smaller budget, it is 4 to 13 times tighter in logarithmic excess.  A user who trusts it loses nothing
   by ignoring the certificate.
3. The one case that speaks for the certificate — a guaranteed bound a third below the binomial bound for
   T2 — is real, and it is the regime the method was built for.  It does not change the recommendation:
   the criterion was fixed in advance to stop exactly this kind of after-the-fact argument; at 10⁵ the
   standard interval of the same campaign was calibrated (16 wrong in 300) and four times tighter; and the
   guarantee rests on independent draws, which this experiment had by construction and a simulation does
   not.

**What is kept**, as a documented result and not as a capability claim: the corrected statements and proofs
([`VERIFICATION.md`](VERIFICATION.md)), the interval routine with proven ends and the one-sided test
(`src/metricchain_eng/certinf/`), their tests, the Phase III report, and this experiment with its failed
predictions.  **What is not proposed**: stages 0b, 0c or 1 of the proposal, or any molecular-dynamics
campaign.  Nothing has been started and nothing is scheduled.

## 10. Limitations

* One data set, three events, two budgets.  The events are boxes fixed by us from an enumeration of the
  population; T1 and T2 behave very differently for a reason that depends on where each box lies.
* Isotropic harmonic windows on a fixed grid of 435 candidates and three probes.  Windows shaped to a
  strip were not tried.
* All statistics are medians over 300 repetitions.  The campaigns of one repetition share a design pilot
  and are not independent of each other.
* The code of this stage was written and checked by its author only: six unit tests, a rehearsal on a
  synthetic stand-in population, and an independent recount of the criteria by a second script of the same
  author.  No referee examined it.
* The standard interval is the delta-method one.  A different standard interval could behave differently
  in T2 at the smaller budget.
* Sections 5.2 (the table), 5.3 (by event), 5.4 and 5.5 use figures computed after the registered tables
  had been read.  They explain; they decide nothing.
* Two figures of the proposal were wrong and were corrected in the protocol before the run: the cost
  ("of the order of one CPU-hour"; it took about twelve) and the size of the download ("about 50 MB"; it is
  6 MB).

## 11. Resources

* **Computation: local only.**  The registered run took 1 h 46 min of wall-clock time on seven processes,
  about twelve CPU-hours; the rehearsal on the stand-in population about a quarter of an hour.  **No Modal
  command was issued; Modal billed cost: $0.00.**  No molecular dynamics was run.  One public file of 6 MB
  was downloaded.
* **No subagent** was used, no message was sent to another division, no branch other than this one was
  touched.  The run was one background job that reported once at its exit; nothing polled.
* **Claude expenditure cannot be measured per session.**  The shared usage counter is not this session's
  expenditure.  Between the end of the Phase III checkpoint and the writing of this file it rose by about
  $85 for all sessions of the account together, and by about $220 since the authorization of directive
  D-13, against that directive's shared $600.

## 12. Files

| | |
|---|---|
| `experiments/eng/phase3/stage0a/PROTOCOL.md` | the frozen protocol; section 9 lists what was added after the run |
| `experiments/eng/phase3/stage0a/results/TABLES_real.md` | every table, the criteria and the predictions, written by the frozen script |
| `experiments/eng/phase3/stage0a/results/POSTHOC_real.md` | the independent recount and the post hoc figures |
| `experiments/eng/phase3/stage0a/results/s0a_real.json.gz`, `s0a_real_summary.json`, `s0a_real.log` | every repetition; the summary; the log of the run |
| `experiments/eng/phase3/stage0a/results/TABLES_surrogate.md` and its files | the rehearsal on the stand-in population (not evidence) |
| `experiments/eng/phase3/stage0a/README.md` | how to fetch the data and reproduce every table |
