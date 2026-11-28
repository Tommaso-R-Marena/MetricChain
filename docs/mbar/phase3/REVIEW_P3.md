# Phase III — the internal adversarial review, and what was changed because of it

*One independent AI referee session, one bounded pass (about 45 minutes, its own code, no access to
the author's reasoning beyond the committed files).  Its report is kept verbatim in
[`REVIEW_P3_raw.md`](REVIEW_P3_raw.md); its scripts, logs and outputs are in
`experiments/mbar/phase3/review/`.  The object reviewed was `MATHEMATICS_PHASE3.md` as committed in
`8b6ac2d`, with the rare-event code and the correlated-allocation checks.  **No human has read the
mathematics, the review or this response.**  This file is written by the author of the reviewed note:
it records each finding, whether the author checked it, and what was changed.  Nothing was deleted
from the record; corrections in the note are marked as corrections.*

## Outcome in one paragraph

**No error was found in Theorems D1, D2, E1 (and its betting form), Proposition E4, the re-derivation
of the certified-inference division's Theorem M1, or the implementation of the certificate** — after
derivation by hand, exact enumeration, simulation and adversarial search (sizes in the last table of
the raw report).  **One statement was false as written** (the cost of thinning, D3(d)), **two passages
overclaimed** (D4(b); the section on sparse ladders, E2), **two gaps** (the hypotheses of D4(a); a
proposition cited by code and report that the note did not contain), and eight minor points.  All are
corrected.  The referee also weighed the pre-registration and made three remarks on the criteria,
which are now stated in the report.

## Findings and responses

| # | severity | finding (short) | checked by the author? | what was changed |
|---|---|---|---|---|
| 1 | **ERROR** | D3(d): "thinning by the inefficiency loses up to 31 % against weighting" drops the factor `⌈g⌉/g`; the true loss is `(⌈g⌉/g)·g′`, up to a factor 2 as `g ↓ 1`; referee's simulation 1.73 ± 0.05 at `g = 1.2`.  Repeated in the report. | Yes: exact values added to `check_correlated_allocation.py` (1.98 at `g = 1.01`, 1.69 at 1.2, 1.25 at 2, 1.31 at 50; table P3-T13).  The referee is right; the report's own finding "rounding strides up wastes samples" contradicted the note. | Statement and proof of D3(d) corrected and marked; report §0, §1, §2, §7 corrected.  The error-bar claim (`√coth 1`) was right and stays. |
| 2 | **OVERCLAIM** | D4(b): "error bars are right *exactly when* … with any other function they are not": only "if" holds; the ratio true/reported is a weighted mean of `κ_k`, which can equal 1 by cancellation (counterexample constructed). | Yes: the weighted-mean formula is one line from the proof of (b). | D4(b) restated with the formula and "if"; report §2 says the converse was claimed and is false. |
| 3 | **OVERCLAIM** | E2: title "why sparse ladders certify better", "both tested", "to first order the exponential of the half-width", "the variance decreases with every state added" — stale against the author's own report, and two of the sentences are false as written. | Yes, against the stored results: the half-width explains 37 % of the log-excess of the two-state ladder; the seven stiff windows have a larger error than two states. | E2 retitled and rewritten as a design heuristic with its measured outcome and its reversal by E5; the two false sentences replaced by the true ones (two comparable terms; the *optimal-allocation* variance cannot increase when a state is added). |
| 4 | **GAP** | D4(a): Brouwer needs a compact convex set mapped into itself; an upper bound on the inefficiencies does not give it; `g_k(z_w)` is `0/0` where `Var_k(z_w) = 0`. | Yes: with two-sided bounds `c_kVar_k ≤ Γ_k ≤ C_kVar_k` the normalised map sends `{w_k ≥ ε_k}` into itself, `ε_k = (n_k/C_k)/Σ_j(n_j/c_j)`. | Hypotheses added; domain stated; uniqueness explicitly not claimed (observed in the referee's 350 instances). |
| 5 | **GAP** | "Proposition E5" was cited by `rare_event.py` and the report but did not exist in the note; `REVIEW_P3.md` cited in the header did not exist either. | Yes.  The proposition was written out and proved for the case that is implemented (target = a model state, event, no energy envelope); the proof was re-derived line by line when writing it, including the case distinction that makes the comparison process nonnegative. | Proposition E5 added, labelled post hoc, with proof and the referee's numerical check; results in the new generated table P3-T8b.  A more general version with an energy envelope, which a draft of the message to the certified-inference division mentioned, was **removed** because it is neither implemented nor checked.  This file now exists. |
| 6 | MINOR | E2: the registered criterion `(√log(1/α_f) + √((K−1)/2))²` is not the minimum of the displayed half-width formula, which is `(√(log(1/α_f) + D) + √D)²`; it omits one of the two estimation errors and under-penalises states (1.91 against 2.41 for seven states against two). | Yes (calculus: the minimiser solves `aφ² + 2Dφ − D = 0`; 7.88 against 7.21 at `K = 2`). | Stated in E2 and in the report §3.  The criterion was registered and is kept as registered; the discrepancy does not favour the author's message. |
| 7 | MINOR | D2: (i) a family of `M` members spans the affine set when `M − 1 ≥ (K−1)(J−1)` — 13 % of the random instances, which flattered the row "family of five"; (ii) numerical fragility of the unregularised combination; (iii) "known functions" — they depend on the free energies; (iv) the thinned estimator is not a member of the family. | Yes: 26 of 200 instances excluded in the check script; the row changes from 1.03 / 1.10 / 1.35 to 1.03 / 1.11 / 1.35. | Check script and table changed; D2 remarks reworded ((iii), (iv)); the dimension count and the caution about regularisation added. |
| 8 | MINOR | E1: scope of the "correction of our earlier answer" — it holds for a factor that depends on the point only, built with the batch's own mixture, with `π′`, `φ` fixed before the batch; a label-dependent factor or another round's mixture gives expectations of 31 and 34. | Read; the hypotheses are those of the proof and of the Lean statement. | One sentence of hypotheses added to E1 and a scope paragraph to the correction; the message to the certified-inference division says "between rounds, each with its own mixture". |
| 9 | MINOR | E0: the summary omitted the abstention; "at a stopping time" in Remark 1 concerns the intervals only. | Yes (the code abstains: `ABSTAIN_BOUND`). | Both added. |
| 10 | MINOR | D4(c): the random-chain row is at a random allocation, not equal steps; "up to 70 %" is 75 % (87 against 50); "within a few per cent" holds for the four Metropolis cells only. | Yes, against the stored file. | Reworded; the numbers for the random chains are given beside those of the cells. |
| 11 | MINOR | E3: "2–3 %" — stored: 3.1–4.3 % of the objective, about 2 % of the width. | Yes. | Reworded.  The registered text of the supplement (which says "2–3 %") is not changed. |
| 12 | MINOR | E4(c) is correct but the allowance is useless for a rare event unless it is of the order of the probability; no allowance is needed if the event lies inside the sampled region. | Yes. | Added. |
| 13 | MINOR | D3(d) proof: "increases to `e^{−2}`" is not monotone. | Yes. | Replaced by `ρ^{⌈g⌉} ≤ ρ^g < e^{−2}`. |

## The referee's remarks on the pre-registration (Addendum A)

| remark | response |
|---|---|
| **P1 is a non-rejection criterion**: "the prediction lies in the 95 % interval" is easier to meet with noisier data; no equivalence margin was registered.  Only its second clause has teeth. | Accepted and stated in the report (§0, §1, §7).  Computed afterwards and labelled as such: point estimates within 5.3 % of the prediction in the nine cells (median 2.2 %); half-widths of the intervals 12–14 %; the whole interval within ±20 % of the prediction in 9 of 9 cells and within ±15 % in 5 of 9; "no gain" excluded in 5 of 9. |
| Items 1 and 2 of the addendum resolve two ambiguities of the frozen text in the direction in which the criterion is easier to meet; both were fixed before the run and disclosed. | Accepted and stated in the report §1.  Computed afterwards (not registered), so that the reader can weigh it: (a) criterion read over all 18 cells with the judged prediction: inside the interval in 16 of 18 (9 lazy, 7 Metropolis) — met exactly at the threshold; (b) the unconstrained optimum `V*/V(equal)` as the prediction, i.e. the frozen text without its clause "up to the safeguard and pilot": inside in 8 of 9 lazy-chain cells (it fails in widths / aligned: 0.380 against a measured 0.478 [0.42, 0.55] — the cost of the pilot and of the safeguard, which the judged prediction 0.503 includes) — met at the threshold; (c) both strict readings together: 14 of 18, **which would not have met "16 of 18"**.  The verdict "P1 met" therefore depends on reading the frozen clause "up to the safeguard and pilot" as part of the prediction, as Addendum A did before the run. |
| The warning of item 11 (that the exact asymptotics contradict P3 in 8 cells) has no decision rule; it should not be reported as a confirmed prediction. | Accepted: the report no longer says that theory "had told me before the run"; it says that P3 failed, that a warning had been recorded, and that 7 of the 8 warned cells failed. |
| The holding probabilities of the Metropolis chains do not pull the cells towards the model of scalar inefficiencies. | Noted; no change. |

## What the review did not cover

The Lean proofs (they are checked by the kernel; that the formal statements say what the note says was
checked by the author only); the code of the other divisions; continuous state spaces; the experiment
code other than the rare-event certificate; the experiments themselves (the referee read their stored
summaries); Theorems B2 and B3 of Phase II beyond their use.  The referee read only a few passages of
the report, which was written while the review ran; the report has not been reviewed as a whole.

## Process notes (from the raw report, kept)

* The referee's first-pass script printed three apparent violations of D2 and D3(b) that were
  artefacts of its own numerics; its re-check scripts diagnose them.  Those lines of
  `review/d234_e4_checks.log` must not be cited.
* `rare_event.py` was extended (post hoc options) while the review ran; the default path is unchanged
  and the referee reviewed the new option as well.
* A commit of the author made during the review (`3856ca5`) swept in the referee's scripts that
  existed at that moment; the referee committed nothing.
* One small adversarial run of the referee gave 9 failures in 258 (3.5 %) against the level 5 %; a run
  nine times larger gave 1.5 %.
