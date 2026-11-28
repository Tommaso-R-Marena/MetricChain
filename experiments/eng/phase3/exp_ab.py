#!/usr/bin/env python
"""Experiments A (baselines) and B (small samples, weak overlap) of PREDICTIONS.md: independent draws.

    PYTHONPATH=src python experiments/eng/phase3/exp_ab.py --exp A [--quick] [--workers 4]
    PYTHONPATH=src python experiments/eng/phase3/exp_ab.py --exp B

Every method gets the same total number of draws N, pilots included.  Output: results/exp_A.json, exp_B.json.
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
LADDERS = {"full": L.LEFT6, "gap1": (0.30, 0.35, 0.44, 0.47, 0.50), "gap2": (0.30, 0.35, 0.44, 0.50)}
METHODS = ("CP", "T", "T-full", "L-all", "ORACLE", "MBAR-asym", "MBAR-boot")
EVS = ("barrier", "right")
GAMMAS = (1.0, 3.0)
CODE = {"A": 1, "B": 2}
PROVEN_REPS = 60                     # experiment F: the first repetitions of every cell of A


def cells(exp):
    if exp == "A":
        base = [("R10", "full", 4000), ("R10", "full", 40000), ("R10", "full", 200000),
                ("R14", "full", 40000), ("R14", "full", 200000)]
    else:
        base = [("R10", lad, N) for lad in ("full", "gap1", "gap2") for N in (2800, 14000, 70000)]
    return [(exp, i) + c for i, c in enumerate(base)]


def one_rep(rng, lq, P, N, evs, envs, proven):
    K = P.shape[1]
    c_full = rng.multinomial(N, P[:, 0]).astype(float)
    c_half = rng.multinomial(N // 2, P[:, 0]).astype(float)
    n = (N // K) // 2
    Cp, Cv = L.draw(rng, P, np.full(K, n)), L.draw(rng, P, np.full(K, n))
    C = Cp + Cv
    shape = (len(evs), len(envs))
    val = {m: np.ones(shape) for m in METHODS}
    use = {m: np.zeros(shape, dtype=bool) for m in METHODS}
    sec = {}

    def put(m, e, g, v, ok):
        val[m][e, g], use[m][e, g] = v, ok

    t = time.process_time()
    for e, f in enumerate(evs):
        u = L.cp_upper(float(c_full @ f), N, L.DELTA_1)
        for g, (lam, ups) in enumerate(envs):
            put("CP", e, g, L.tilt(u, lam, ups), u < 1.0)
    sec["CP"] = time.process_time() - t
    for name, c0 in (("T", c_half), ("T-full", c_full)):
        t = time.process_time()
        for e, f in enumerate(evs):
            for g, (lam, ups) in enumerate(envs):
                v, st = L.target_cert(c0, f, lam, ups)
                put(name, e, g, v, st == "certified")
        sec[name] = time.process_time() - t
    t = time.process_time()
    pr = L.prepare(lq, Cp, Cv)
    for (e, g), (v, st) in L.evaluate(pr, evs, envs).items():
        put("L-all", e, g, v, st == "certified")
    sec["L-all"] = time.process_time() - t
    t = time.process_time()
    for e, f in enumerate(evs):
        for g, (lam, ups) in enumerate(envs):
            v, st = L.oracle_cert(lq, C, f, lam, ups)
            put("ORACLE", e, g, v, st == "certified")
    sec["ORACLE"] = time.process_time() - t
    t = time.process_time()
    est, fh = L.mbar_events(lq, C, evs)
    for e, (p, se) in enumerate(est):
        u = min(1.0, p * math.exp(L.Z95 * se)) if (p > 0 and math.isfinite(se)) else 1.0
        for g, (lam, ups) in enumerate(envs):
            put("MBAR-asym", e, g, L.tilt(u, lam, ups), u < 1.0)
    sec["MBAR-asym"] = time.process_time() - t
    t = time.process_time()
    boot = L.mbar_boot(rng, lq, C, evs, fh)
    for e in range(len(evs)):
        u = float(min(1.0, boot[e]))
        for g, (lam, ups) in enumerate(envs):
            put("MBAR-boot", e, g, L.tilt(u, lam, ups), 0.0 < u < 1.0)
    sec["MBAR-boot"] = time.process_time() - t
    extra = dict(half_width=pr.get("half_width"), mbar_p=[p for p, _ in est], mbar_se=[se for _, se in est])
    if proven and pr["ok"]:
        wv = Cv.sum(axis=0)
        lo2, hi2 = L.lr_intervals_proven(lq[wv > 0], Cv.sum(axis=1), pr["f0"], L.ALPHA_F, 0, weights=wv[wv > 0])
        lo1, hi1 = pr["lr_v"]
        a = np.concatenate([lo1[0, 1:], hi1[0, 1:]])
        b = np.concatenate([lo2[0, 1:], hi2[0, 1:]])
        both = np.isfinite(a) & np.isfinite(b)
        extra["proven_diff"] = float(np.max(np.abs(a - b)[both])) if both.any() else None
        extra["proven_signed"] = float(np.max(((b - a) * np.concatenate([-np.ones(K - 1), np.ones(K - 1)]))[both])) if both.any() else None
        extra["proven_mismatch"] = int(np.sum(np.isfinite(a) != np.isfinite(b)))
    return val, use, sec, extra


def work(args):
    exp, ci, mname, lad, N, idx, reps = args
    lq, P = L.make_model(centres=LADDERS[lad], **L.MODELS[mname])
    evs = [L.EVENTS[e] for e in EVS]
    envs = [L.gam(g) for g in GAMMAS]
    kids = np.random.SeedSequence([L.SEED, CODE[exp], ci]).spawn(reps)
    out = []
    for r in idx:
        rng = np.random.default_rng(kids[r])
        val, use, sec, extra = one_rep(rng, lq, P, N, evs, envs, exp == "A" and r < PROVEN_REPS)
        out.append((r, {m: val[m].tolist() for m in METHODS}, {m: use[m].tolist() for m in METHODS}, sec, extra))
    return ci, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exp", choices=("A", "B"), required=True)
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    reps = 6 if a.quick else 300
    todo = cells(a.exp)
    jobs = []
    for exp, ci, mname, lad, N in todo:
        for chunk in np.array_split(np.arange(reps), max(1, reps // 15)):
            jobs.append((exp, ci, mname, lad, N, [int(r) for r in chunk], reps))
    t0 = time.time()
    got = {ci: [] for _, ci, *_ in todo}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out in ex.map(work, jobs):
            got[ci].extend(out)
    res = []
    for exp, ci, mname, lad, N in todo:
        rows = sorted(got[ci], key=lambda q: q[0])
        lq, P = L.make_model(centres=LADDERS[lad], **L.MODELS[mname])
        cell = dict(cell=ci, model=mname, ladder=lad, N=N, reps=len(rows), states=P.shape[1],
                    neighbour_tv=[float(0.5 * np.abs(P[:, j] - P[:, j + 1]).sum()) for j in range(P.shape[1] - 1)],
                    seconds={m: float(np.mean([q[3][m] for q in rows])) for m in METHODS},
                    half_width_median=float(np.median([q[4]["half_width"] for q in rows if q[4]["half_width"] is not None])),
                    table={})
        for e, ename in enumerate(EVS):
            p0 = float(P[:, 0] @ L.EVENTS[ename])
            lp = np.array([math.log(q[4]["mbar_p"][e]) for q in rows if q[4]["mbar_p"][e] > 0])
            se = np.array([q[4]["mbar_se"][e] for q in rows if q[4]["mbar_p"][e] > 0])
            cell.setdefault("mbar_check", {})[ename] = dict(sd_of_log_estimate=float(lp.std(ddof=1)) if len(lp) > 1 else None,
                                                            median_se=float(np.median(se)) if len(se) else None,
                                                            mean_log_bias=float(lp.mean() - math.log(p0)) if len(lp) else None)
            for g, gamma in enumerate(GAMMAS):
                truth = L.tilt(p0, *L.gam(gamma))
                key = f"{ename}|{gamma:g}"
                cell["table"][key] = dict(truth=truth)
                for m in METHODS:
                    cell["table"][key][m] = L.summary([q[1][m][e][g] for q in rows], [q[2][m][e][g] for q in rows], truth)
        pd = [q[4]["proven_diff"] for q in rows if q[4].get("proven_diff") is not None]
        if pd:
            cell["proven"] = dict(runs=len(pd), largest_abs_difference=float(max(pd)),
                                  largest_inward_move=float(max(q[4]["proven_signed"] for q in rows if q[4].get("proven_signed") is not None)),
                                  finite_mismatches=int(sum(q[4].get("proven_mismatch", 0) for q in rows)))
        res.append(cell)
    name = f"exp_{a.exp}{'_quick' if a.quick else ''}.json"
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    with open(os.path.join(HERE, "results", name), "w") as fh:
        json.dump(dict(seed=L.SEED, experiment=a.exp, alpha_f=L.ALPHA_F, delta_pooled=L.DELTA_P, delta_single=L.DELTA_1,
                       methods=METHODS, cells=res), fh, indent=1)
    for cell in res:
        print(f"== {cell['model']} {cell['ladder']} N={cell['N']} reps={cell['reps']} K={cell['states']} "
              f"half-width {cell['half_width_median']:.3f} TV {[round(v, 3) for v in cell['neighbour_tv']]}")
        for key, row in cell["table"].items():
            print(f"  {key:12s} truth {row['truth']:.3e} | " + " | ".join(
                f"{m} x{row[m]['median_ratio']:.3g} q90 x{row[m]['q90_ratio']:.3g} w{row[m]['wrong']:.3f} u{row[m]['unusable']:.2f}"
                for m in METHODS))
        print(f"  seconds per run: " + ", ".join(f"{m} {v:.3f}" for m, v in cell["seconds"].items())
              + f" | MBAR check {cell['mbar_check']}" + (f" | proven {cell['proven']}" if "proven" in cell else ""))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
