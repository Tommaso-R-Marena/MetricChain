# Phase III of the Computational Research Division — index

Branch `research/phase2-certified-inference`; work of the research owner's directive D-13
(`../DIRECTIVES.md`): one bounded checkpoint on the independent verification and assessment of the combined
MBAR–MetricChain rare-event certificate, 2026-11-28/29.  **The checkpoint is complete and the division has
stopped; nothing resumes without the research owner's authorization.**  The Phase II state it started from
is the tag `snapshot/phase2-mbar-collaboration` (commit `2d0255f`).

| read | for |
|---|---|
| [`REPORT.md`](REPORT.md) | **start here**: the answer to the directive's question, the tables, the uncertainty ledger, every registered prediction judged, limitations, resources |
| [`VERIFICATION.md`](VERIFICATION.md) | corrected statements and proofs; what three independent examinations found; what is proven, what was only tested, what nobody but the author has checked |
| [`PROPOSAL.md`](PROPOSAL.md) | the recommendation (no molecular-dynamics campaign now) and a gated plan |
| [`DATASETS.md`](DATASETS.md) | existing public simulation data sets and what each can decide |
| [`reviews/REFEREE_A_MATHEMATICS.md`](reviews/REFEREE_A_MATHEMATICS.md), [`reviews/REFEREE_B_IMPLEMENTATION.md`](reviews/REFEREE_B_IMPLEMENTATION.md) | the two referee reports, unedited |
| `experiments/eng/phase3/PREDICTIONS.md` | designs and predictions, committed before any run; dated notes for everything added later |
| `experiments/eng/phase3/` | code (`exp_*.py`, `p3lib.py`, `check_lrregion.py`), raw results (`results/`), the referees' programs (`referee_a/`, `referee_b/`), the public data used (`data/`) |
| `src/metricchain_eng/certinf/lrregion.py`, `multistate.py` | the interval routine with proven ends; the one-sided product test; the Phase II routine kept as `lr_intervals_phase2` |
| `tests/eng/test_certinf_lrregion.py` | eight new tests (53 tests of the certified-inference library pass) |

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

To reproduce a table: `source` the project's Python environment, then
`PYTHONPATH=src python experiments/eng/phase3/exp_ab.py --exp A` (and likewise for the other scripts).
