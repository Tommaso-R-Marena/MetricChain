"""Phase III, POST HOC (not in the supplement): the target-only baseline of experiment V with a wider
grid of bets.  The registered grid (bets at most 1/2 of the largest admissible one, 14 values) is a
handicap for target-only sampling, where the best bet is close to the largest admissible one; this
script gives the baseline its better grid, on its own seeds (8000 + r, 400 + cell), and reports both.
Also the Clopper-Pearson upper bound at the same level from the same validation half, as a classical
reference."""
import json
import os
import sys

import numpy as np
from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import rare_event as re_                              # noqa: E402

out = []
cell = 0
for name in ("R10", "R14"):
    mod = re_.eng_model(name)
    for N, reps in ((40000, 200), (200000, 100)):
        a, b, cp, cpa = [], [], [], []
        for r in range(reps):
            rng = np.random.default_rng([8000 + r, 400 + cell])
            idx = rng.choice(mod["J"], size=N, p=mod["P"][0])
            a.append(re_.certify_target_only(mod, idx)["value"])
            b.append(re_.certify_target_only(mod, idx, bets=re_.BETS_WIDE)["value"])
            val = idx[N // 2:]
            k = int(mod["event"][val].sum())
            cp.append(beta.ppf(0.95, k + 1, len(val) - k))
            ka = int(mod["event"][idx].sum())
            cpa.append(beta.ppf(0.95, ka + 1, N - ka))            # counting with ALL draws: no pilot is needed
        row = dict(model=name, N=N, replicates=reps, p_event=mod["p_event"],
                   median_ratio_registered_grid=float(np.median(a) / mod["p_event"]),
                   median_ratio_wide_grid=float(np.median(b) / mod["p_event"]),
                   median_ratio_clopper_pearson=float(np.median(cp) / mod["p_event"]),
                   median_ratio_clopper_pearson_all_draws=float(np.median(cpa) / mod["p_event"]),
                   below_exact_clopper_pearson_all_draws=int(np.sum(np.array(cpa) < mod["p_event"])),
                   below_exact_wide_grid=int(np.sum(np.array(b) < mod["p_event"])))
        out.append(row)
        print(row, flush=True)
        cell += 1
with open(os.path.join(HERE, "results", "rare_posthoc_target_only.json"), "w") as fh:
    json.dump(out, fh, indent=1)
