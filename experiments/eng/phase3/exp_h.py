#!/usr/bin/env python
"""Experiment H (POST HOC; dated note of 2026-11-28 in PREDICTIONS.md): the one-sided summand, paired with the
registered construction on the same draws.

    PYTHONPATH=src python experiments/eng/phase3/exp_h.py [--quick] [--workers 4]

Division 9's Proposition E5 says that for an event only the upper envelope ON THE EVENT is needed; the class version
is Theorem M1'' of docs/engineering/phase3/VERIFICATION.md.  Designs: ``ladder`` (the six windows of Phase II) and
``soft`` (Division 9's design B: the target and one window at 0.50 with a quarter of the stiffness).  Independent
draws; total budget N, half of it the pilot for the certified methods; fresh seeds.  Output: results/exp_H.json.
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
METHODS = ("CP", "L-all", "L-mass", "ORACLE", "ORACLE-mass", "MBAR-asym")
EVS = ("barrier", "right")
GAMMAS = (1.0, 3.0)
CELLS = [(d, m, N) for d in ("ladder", "soft") for m in ("R10", "R14") for N in (40000, 200000)]


def build(design, mname):
    p = L.MODELS[mname]
    if design == "ladder":
        return L.make_model(h=p["h"], kappa=p["kappa"], centres=L.LEFT6)
    return L.make_model(h=p["h"], kappa=0.25 * p["kappa"], centres=(0.50,))


def one_rep(rng, lq, P, N, evs, envs):
    K = P.shape[1]
    c_full = rng.multinomial(N, P[:, 0]).astype(float)
    n = (N // K) // 2
    Cp, Cv = L.draw(rng, P, np.full(K, n)), L.draw(rng, P, np.full(K, n))
    C = Cp + Cv
    val = {m: np.ones((len(evs), len(envs))) for m in METHODS}
    use = {m: np.zeros((len(evs), len(envs)), dtype=bool) for m in METHODS}
    sec = {}
    t = time.process_time()
    pr = L.prepare(lq, Cp, Cv)
    sec["prepare"] = time.process_time() - t
    for name, fun in (("L-all", L.evaluate), ("L-mass", L.evaluate_mass)):
        t = time.process_time()
        for (e, g), (v, st) in fun(pr, evs, envs).items():
            val[name][e, g], use[name][e, g] = v, st == "certified"
        sec[name] = time.process_time() - t
    est, _ = L.mbar_events(lq, C, evs)
    for e, f in enumerate(evs):
        u_cp = L.cp_upper(float(c_full @ f), N, L.DELTA_1)
        p, se = est[e]
        u_mb = min(1.0, p * math.exp(L.Z95 * se)) if (p > 0 and math.isfinite(se)) else 1.0
        for g, (lam, ups) in enumerate(envs):
            val["CP"][e, g], use["CP"][e, g] = L.tilt(u_cp, lam, ups), u_cp < 1.0
            val["MBAR-asym"][e, g], use["MBAR-asym"][e, g] = L.tilt(u_mb, lam, ups), u_mb < 1.0
            for name, fun in (("ORACLE", L.oracle_cert), ("ORACLE-mass", L.oracle_cert_mass)):
                v, st = fun(lq, C, f, lam, ups)
                val[name][e, g], use[name][e, g] = v, st == "certified"
    return val, use, sec, pr.get("half_width")


def work(args):
    ci, design, mname, N, idx, reps = args
    lq, P = build(design, mname)
    evs = [L.EVENTS[e] for e in EVS]
    envs = [L.gam(g) for g in GAMMAS]
    kids = np.random.SeedSequence([L.SEED, 8, ci]).spawn(reps)
    out = []
    for r in idx:
        val, use, sec, hw = one_rep(np.random.default_rng(kids[r]), lq, P, N, evs, envs)
        out.append((r, {m: val[m].tolist() for m in METHODS}, {m: use[m].tolist() for m in METHODS}, sec, hw))
    return ci, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    reps = 6 if a.quick else 300
    jobs = [(ci, d, m, N, [int(r) for r in chunk], reps) for ci, (d, m, N) in enumerate(CELLS)
            for chunk in np.array_split(np.arange(reps), max(1, reps // 15))]
    t0 = time.time()
    got = {ci: [] for ci in range(len(CELLS))}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out in ex.map(work, jobs):
            got[ci].extend(out)
    res = []
    for ci, (design, mname, N) in enumerate(CELLS):
        rows = sorted(got[ci], key=lambda q: q[0])
        lq, P = build(design, mname)
        cell = dict(design=design, model=mname, N=N, reps=len(rows),
                    half_width_median=float(np.median([q[4] for q in rows if q[4] is not None])),
                    seconds={k: float(np.mean([q[3][k] for q in rows])) for k in rows[0][3]}, table={}, paired={})
        for e, ename in enumerate(EVS):
            p0 = float(P[:, 0] @ L.EVENTS[ename])
            for g, gamma in enumerate(GAMMAS):
                truth = L.tilt(p0, *L.gam(gamma))
                key = f"{ename}|{gamma:g}"
                cell["table"][key] = dict(truth=truth, **{k: L.summary([q[1][k][e][g] for q in rows], [q[2][k][e][g] for q in rows], truth)
                                                          for k in METHODS})
                both = [(q[1]["L-all"][e][g], q[1]["L-mass"][e][g]) for q in rows if q[2]["L-all"][e][g] and q[2]["L-mass"][e][g]]
                if both:
                    b = np.array(both)
                    cell["paired"][key] = dict(runs=len(both), mass_tighter=float(np.mean(b[:, 1] < b[:, 0])),
                                               median_log_ratio_mass_over_all=float(np.median(np.log(b[:, 1] / b[:, 0]))))
        res.append(cell)
    with open(os.path.join(HERE, "results", "exp_H_quick.json" if a.quick else "exp_H.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, methods=METHODS, cells=res), fh, indent=1)
    for cell in res:
        print(f"== {cell['design']} {cell['model']} N={cell['N']} reps={cell['reps']} half-width {cell['half_width_median']:.3f} seconds {cell['seconds']}")
        for key, row in cell["table"].items():
            print(f"  {key:10s} truth {row['truth']:.3e} | " + " | ".join(
                f"{k} x{row[k]['median_ratio']:.4g} q90 x{row[k]['q90_ratio']:.3g} w{row[k]['wrong']:.3f} u{row[k]['unusable']:.2f}" for k in METHODS)
                + (f" | paired: mass tighter in {cell['paired'][key]['mass_tighter']:.2f}, median log ratio {cell['paired'][key]['median_log_ratio_mass_over_all']:.3f}"
                   if key in cell["paired"] else ""))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
