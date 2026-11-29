# Phase III of the Computational Research Division — index

> **CLOSED on 2026-11-29 by the research owner (directive D-15, `../DIRECTIVES.md`).**  The line of work on
> the multistate rare-event certificate ends here.  Stages 0b, 0c and 1 of `PROPOSAL.md` will not be run;
> no molecular-dynamics campaign.  Kept as a documented result, not as a capability claim: the corrected
> statements and proofs (`VERIFICATION.md`), the routines in `src/metricchain_eng/certinf/` with their
> tests, and every report and negative result below.  Why it was closed, in one page: `../DEAD_ENDS.md`,
> entry ED-16; the last experiment: `STAGE0A.md`.  Everything below is unchanged.

Branch `research/phase2-certified-inference`; work of the research owner's directive D-13
(`../DIRECTIVES.md`): one bounded checkpoint on the independent verification and assessment of the combined
MBAR–MetricChain rare-event certificate, 2026-11-28/29.  **The checkpoint is complete and the division has
stopped; nothing resumes without the research owner's authorization.**  The Phase II state it started from
is the tag `snapshot/phase2-mbar-collaboration` (commit `2d0255f`).

**Added 2026-11-29 (directive D-14).**  The research owner authorized stage 0a of the proposal alone.  It
has been run: **the first clause of the proposal's gate is not met** (the certificate is 4.0, 12.0 and 4.4
times wider than the standard interval in logarithmic excess; allowed: 2.5), no certified value was wrong,
and the recommendation fixed before the run is to **close this line of work and keep its mathematics**.
Read [`STAGE0A.md`](STAGE0A.md).  Stages 0b, 0c and 1 were not started.  The division has stopped again.
Nothing above or below this paragraph was rewritten.

| read | for |
|---|---|
| [`REPORT.md`](REPORT.md) | **start here**: the answer to the directive's question, the tables, the uncertainty ledger, every registered prediction judged, limitations, resources |
| [`VERIFICATION.md`](VERIFICATION.md) | corrected statements and proofs; what three independent examinations found; what is proven, what was only tested, what nobody but the author has checked |
| [`PROPOSAL.md`](PROPOSAL.md) | the recommendation (no molecular-dynamics campaign now) and a gated plan |
| [`STAGE0A.md`](STAGE0A.md) | **directive D-14**: the result of stage 0a of that plan against criteria frozen before the run; the gate fails; recommendation to close this line |
| [`DATASETS.md`](DATASETS.md) | existing public simulation data sets and what each can decide |
| [`reviews/REFEREE_A_MATHEMATICS.md`](reviews/REFEREE_A_MATHEMATICS.md), [`reviews/REFEREE_B_IMPLEMENTATION.md`](reviews/REFEREE_B_IMPLEMENTATION.md) | the two referee reports, unedited |
| `experiments/eng/phase3/PREDICTIONS.md` | designs and predictions, committed before any run; dated notes for everything added later |
| `experiments/eng/phase3/` | code (`exp_*.py`, `p3lib.py`, `check_lrregion.py`), raw results (`results/`), the referees' programs (`referee_a/`, `referee_b/`), the public data used (`data/`) |
| `src/metricchain_eng/certinf/lrregion.py`, `multistate.py` | the interval routine with proven ends; the one-sided product test; the Phase II routine kept as `lr_intervals_phase2` |
| `tests/eng/test_certinf_lrregion.py` | eight new tests (53 tests of the certified-inference library pass) |
| `experiments/eng/phase3/stage0a/` | stage 0a: frozen protocol (`PROTOCOL.md`), code, raw results, tables; `tests/eng/test_stage0a.py` (six tests; 59 pass with the 53 above) |

Experiments (all local; seeds and commands in the scripts' headers):

| | subject | status |
|---|---|---|
| A | baselines on independent draws | registered |
| B | small samples, ladders with gaps | registered |
| C | adaptive selection and allocation of windows | registered; two arms post hoc |
| D | Metropolis chains, thinning, a trapped target chain | registered; control arms post hoc (`exp_d_posthoc.py`) |
| E | replay on public umbrella-sampling data (no ground truth) | registered; restarted twice before any result; sub-ladder arm post hoc |
| F | the numerical step of the interval ends | registered; F2 post hoc |
| G | Division 9's sparse design with our code | registered (not blind when it ran) |
| H | the one-sided summand, paired | post hoc |
| B2 | nearly broken overlap | post hoc |
| S0a | stage 0a (D-14): stored frames of public alanine-dipeptide data as an exact finite population; windows chosen from a pilot | registered: protocol, decision criteria and evaluation script pushed before the run; a few descriptive figures post hoc |

To reproduce a table: `source` the project's Python environment, then
`PYTHONPATH=src python experiments/eng/phase3/exp_ab.py --exp A` (and likewise for the other scripts).
