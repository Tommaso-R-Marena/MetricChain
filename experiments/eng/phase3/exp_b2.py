#!/usr/bin/env python
"""Experiment B2 (POST HOC; dated note of 2026-11-28, about 23:10 UTC, in PREDICTIONS.md): nearly broken overlap.

    PYTHONPATH=src python experiments/eng/phase3/exp_b2.py [--quick] [--workers 3]

PB2 was refuted: on the gap ladders of experiment B the standard interval stayed calibrated.  This experiment looks
for a regime in which it does not: R10, the target and ONE stiff window at 0.50 (the stiffness of Phase II; the two
states share 8.7e-4 of their mass), total budgets so small that the overlap is carried by 0.9, 3.5 and 17 expected
draws per state.  Independent draws; methods as in experiments A and H.  Output: results/exp_B2.json.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
METHODS = ("CP", "L-all", "L-mass", "ORACLE", "MBAR-asym", "MBAR-boot")
CELLS = [(2000,), (8000,), (40000,)]


def build():
    p = L.MODELS["R10"]
    return L.make_model(h=p["h"], kappa=p["kappa"], centres=(0.50,))


def one_rep(rng, lq, P, N, f):
    K = P.shape[1]
    c_full = rng.multinomial(N, P[:, 0]).astype(float)
    n = (N // K) // 2
    Cp, Cv = L.draw(rng, P, np.full(K, n)), L.draw(rng, P, np.full(K, n))
    C = Cp + Cv
    lam, ups = L.gam(1.0)
    val, use = {}, {}
    u = L.cp_upper(float(c_full @ f), N, L.DELTA_1)
    val["CP"], use["CP"] = u, u < 1.0
    pr = L.prepare(lq, Cp, Cv)
    for name, fun in (("L-all", L.evaluate), ("L-mass", L.evaluate_mass)):
        v, st = fun(pr, [f], [(lam, ups)])[(0, 0)]
        val[name], use[name] = v, st == "certified"
    v, st = L.oracle_cert(lq, C, f, lam, ups)
    val["ORACLE"], use["ORACLE"] = v, st == "certified"
    est, fh = L.mbar_events(lq, C, [f])
    p, se = est[0]
    u = min(1.0, p * math.exp(L.Z95 * se)) if (p > 0 and math.isfinite(se)) else 1.0
    val["MBAR-asym"], use["MBAR-asym"] = u, u < 1.0
    try:
        b = float(min(1.0, L.mbar_boot(rng, lq, C, [f], fh)[0]))
    except Exception:
        b = 1.0
    val["MBAR-boot"], use["MBAR-boot"] = b, 0.0 < b < 1.0
    wt, ww = P[:, 0] * P[:, 1] > 0, None
    common = np.minimum(P[:, 0], P[:, 1])
    region = common > 0.01 * common.max()                       # where the two states overlap appreciably
    extra = dict(half_width=pr.get("half_width"), mbar_p=float(p), mbar_se=float(se) if math.isfinite(se) else None,
                 target_draws_in_overlap=float(C[0] @ region), window_draws_in_overlap=float(C[1] @ region),
                 target_draws_in_event=float(C[0] @ f))
    return val, use, extra


def work(args):
    ci, N, idx, reps = args
    lq, P = build()
    f = L.EVENTS["barrier"]
    kids = np.random.SeedSequence([L.SEED, 10, ci]).spawn(reps)
    out = []
    for r in idx:
        val, use, extra = one_rep(np.random.default_rng(kids[r]), lq, P, N, f)
        out.append((r, val, use, extra))
    return ci, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    reps = 8 if a.quick else 300
    jobs = [(ci, N, [int(r) for r in chunk], reps) for ci, (N,) in enumerate(CELLS)
            for chunk in np.array_split(np.arange(reps), max(1, reps // 15))]
    t0 = time.time()
    got = {ci: [] for ci in range(len(CELLS))}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out in ex.map(work, jobs):
            got[ci].extend(out)
    lq, P = build()
    f = L.EVENTS["barrier"]
    truth = float(P[:, 0] @ f)
    common = np.minimum(P[:, 0], P[:, 1])
    res = []
    for ci, (N,) in enumerate(CELLS):
        rows = sorted(got[ci], key=lambda q: q[0])
        hw = [q[3]["half_width"] for q in rows if q[3]["half_width"] is not None and math.isfinite(q[3]["half_width"])]
        cell = dict(N=N, reps=len(rows), truth=truth, shared_mass=float(common.sum()),
                    expected_shared_draws_per_state=float(common.sum() * N / 2),
                    half_width_median=float(np.median(hw)) if hw else None, half_width_finite=len(hw) / len(rows),
                    target_draws_in_overlap_median=float(np.median([q[3]["target_draws_in_overlap"] for q in rows])),
                    runs_without_target_draw_in_overlap=float(np.mean([q[3]["target_draws_in_overlap"] == 0 for q in rows])),
                    mbar_estimate_over_truth_quantiles=np.quantile([q[3]["mbar_p"] / truth for q in rows], [0.05, 0.25, 0.5, 0.75, 0.95]).tolist(),
                    table={m: L.summary([q[1][m] for q in rows], [q[2][m] for q in rows], truth) for m in METHODS})
        res.append(cell)
    with open(os.path.join(HERE, "results", "exp_B2_quick.json" if a.quick else "exp_B2.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, design="R10: target + one stiff window at 0.50", cells=res), fh, indent=1)
    for cell in res:
        print(f"== N={cell['N']} reps={cell['reps']} expected shared draws per state {cell['expected_shared_draws_per_state']:.1f}; "
              f"half-width median {cell['half_width_median']} (finite in {cell['half_width_finite']:.2f}); runs without a target draw in the overlap "
              f"{cell['runs_without_target_draw_in_overlap']:.2f}; MBAR estimate / truth quantiles {np.round(cell['mbar_estimate_over_truth_quantiles'], 3)}")
        print("   " + " | ".join(f"{k} x{s['median_ratio']:.4g} q90 x{s['q90_ratio']:.3g} w{s['wrong']:.3f} u{s['unusable']:.2f}" for k, s in cell["table"].items()))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
