"""Phase III, POST HOC (not in the supplement; idea and prediction written after the registered runs of
S3 had been seen): the composed certificate for an EVENT with the summand  W 1_A - tau  in place of
W (1_A - tau).  Since E_m[W] = 1 exactly, the draws outside the event need no envelope, and the excess
should be the free-energy half-width of the states that cover the event only.

Prediction written before this script was run: median certified/exact about exp(half-width of the last
state) times 1.03 -- their ladder: 1.33 (R10, 4e4), 1.15, 1.41 (R14, 4e4), 1.19; design B: 1.12, 1.07,
1.15, 1.08 -- against the registered 1.48, 1.18, 1.57, 1.21 and 1.25, 1.10, 1.30, 1.13; no certified
value below the exact one.

The draws are those of the registered experiments V and W (same seeds, same order of random calls).

Outcome of that prediction: too optimistic (see the stored results): the draws outside the event were
not the main cost.  A second variant was then added, also post hoc and without a prediction: bets up to
0.999/B and B equal to twice (not four times) the pilot maximum of the density ratio on the event."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import rare_event as re_                              # noqa: E402
import rare_experiments as rx                         # noqa: E402
from multiprocessing import Pool                      # noqa: E402


def one(args):
    cell, r = args
    rng = np.random.default_rng([rx.SEED + r, cell["id"]])
    mod = rx.ladder(cell["model"], cell.get("windows"))
    K = mod["K"]
    n = rx.counts_for(cell["N"], np.full(K, 1.0 / K))
    idx = [rng.choice(mod["J"], size=n[j], p=mod["P"][j]) for j in range(K)]
    a = re_.certify(mod, idx, region="LR2val")
    b = re_.certify(mod, idx, region="LR2val", mass=True)
    # second post hoc variant: the same with bets up to 0.999/B and B = twice (not four times) the pilot maximum
    c = re_.certify(mod, idx, region="LR2val", mass=True, bound_factor=2.0, bets=re_.BETS_WIDE)
    return a["value"], b["value"], b["status"], c["value"], c["status"], a.get("halfwidth", [float("nan")])[-1]


if __name__ == "__main__":
    out = []
    for exp in ("V", "W"):
        for cell in rx.cells_for(exp):
            mod = rx.ladder(cell["model"], cell.get("windows"))
            with Pool(2) as pool:
                rows = pool.map(one, [(cell, r) for r in range(cell["reps"])], chunksize=2)
            a, b = np.array([r[0] for r in rows]), np.array([r[1] for r in rows])
            row = dict(model=cell["model"], N=cell["N"], variant=cell["variant"], replicates=len(rows),
                       median_ratio_registered=float(np.median(a) / mod["p_event"]),
                       median_ratio_mass=float(np.median(b) / mod["p_event"]),
                       below_exact_mass=int(np.sum(b < mod["p_event"])), abstained=int(sum(r[2] != "OK" for r in rows)))
            c = np.array([r[3] for r in rows])
            row.update(median_ratio_mass_wide_bets=float(np.median(c) / mod["p_event"]), below_exact_mass_wide_bets=int(np.sum(c < mod["p_event"])),
                       abstained_mass_wide_bets=int(sum(r[4] != "OK" for r in rows)),
                       exp_median_halfwidth_last_state=float(np.exp(np.nanmedian([r[5] for r in rows]))))
            out.append(row)
            print(row, flush=True)
    with open(os.path.join(HERE, "results", "rare_posthoc_mass.json"), "w") as fh:
        json.dump(out, fh, indent=1)
