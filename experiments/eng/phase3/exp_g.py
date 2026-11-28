#!/usr/bin/env python
"""Experiment G (added; dated note in PREDICTIONS.md): Division 9's sparse design, replicated with our code.

    PYTHONPATH=src python experiments/eng/phase3/exp_g.py [--quick] [--workers 4]

Design B of Division 9's supplementary protocol (its commit cb05726, section S3-W): the target and ONE window,
centred on the barrier (0.50) with a quarter of the stiffness of our ladder.  Same methods, levels, budgets and
bookkeeping as experiment A (``exp_ab.one_rep``); independent draws.  Output: results/exp_G.json.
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
import exp_ab as AB  # noqa: E402
import p3lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CELLS = [("R10", 40000), ("R10", 200000), ("R14", 40000), ("R14", 200000)]


def build(mname):
    p = L.MODELS[mname]
    return L.make_model(h=p["h"], kappa=0.25 * p["kappa"], centres=(0.50,))


def work(args):
    ci, mname, N, idx, reps = args
    lq, P = build(mname)
    evs = [L.EVENTS[e] for e in AB.EVS]
    envs = [L.gam(g) for g in AB.GAMMAS]
    kids = np.random.SeedSequence([L.SEED, 7, ci]).spawn(reps)
    out = []
    for r in idx:
        val, use, sec, extra = AB.one_rep(np.random.default_rng(kids[r]), lq, P, N, evs, envs, False)
        out.append((r, {m: val[m].tolist() for m in AB.METHODS}, {m: use[m].tolist() for m in AB.METHODS}, sec, extra))
    return ci, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    reps = 6 if a.quick else 300
    jobs = [(ci, m, N, [int(r) for r in chunk], reps) for ci, (m, N) in enumerate(CELLS)
            for chunk in np.array_split(np.arange(reps), max(1, reps // 15))]
    t0 = time.time()
    got = {ci: [] for ci in range(len(CELLS))}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out in ex.map(work, jobs):
            got[ci].extend(out)
    res = []
    for ci, (mname, N) in enumerate(CELLS):
        rows = sorted(got[ci], key=lambda q: q[0])
        lq, P = build(mname)
        m = 0.5 * (P[:, 0] + P[:, 1])
        fA = L.EVENTS["barrier"]
        ratio = P[:, 0] / m
        cell = dict(model=mname, N=N, reps=len(rows), tv_target_window=float(0.5 * np.abs(P[:, 0] - P[:, 1]).sum()),
                    sup_over_avg_on_event=float(np.max(ratio * fA) / (float(P[:, 0] @ fA) / float(m @ fA))),
                    half_width_median=float(np.median([q[4]["half_width"] for q in rows if q[4]["half_width"] is not None])),
                    seconds={k: float(np.mean([q[3][k] for q in rows])) for k in AB.METHODS}, table={})
        for e, ename in enumerate(AB.EVS):
            p0 = float(P[:, 0] @ L.EVENTS[ename])
            lp = np.array([math.log(q[4]["mbar_p"][e]) for q in rows if q[4]["mbar_p"][e] > 0])
            cell.setdefault("rmse_log_estimate", {})[ename] = float(np.sqrt(np.mean((lp - math.log(p0)) ** 2)))
            for g, gamma in enumerate(AB.GAMMAS):
                truth = L.tilt(p0, *L.gam(gamma))
                key = f"{ename}|{gamma:g}"
                cell["table"][key] = dict(truth=truth)
                for k in AB.METHODS:
                    cell["table"][key][k] = L.summary([q[1][k][e][g] for q in rows], [q[2][k][e][g] for q in rows], truth)
        res.append(cell)
    with open(os.path.join(HERE, "results", "exp_G_quick.json" if a.quick else "exp_G.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, design="target + one window at 0.50 with kappa/4", cells=res), fh, indent=1)
    for cell in res:
        print(f"== {cell['model']} N={cell['N']} reps={cell['reps']} half-width {cell['half_width_median']:.3f} TV {cell['tv_target_window']:.3f} "
              f"sup/avg on the event {cell['sup_over_avg_on_event']:.2f} rmse(log estimate) {cell['rmse_log_estimate']}")
        for key, row in cell["table"].items():
            print(f"  {key:12s} truth {row['truth']:.3e} | " + " | ".join(
                f"{k} x{row[k]['median_ratio']:.3g} q90 x{row[k]['q90_ratio']:.3g} w{row[k]['wrong']:.3f} u{row[k]['unusable']:.2f}" for k in AB.METHODS))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
