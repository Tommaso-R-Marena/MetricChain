#!/usr/bin/env python
"""Experiment D of PREDICTIONS.md: correlated samplers, a trapped target chain, a missed region.

    PYTHONPATH=src python experiments/eng/phase3/exp_d.py [--quick] [--workers 4]

Model R10, Gamma = 1.  Every state is sampled by a Metropolis chain on the grid; the cost is counted in chain
steps (10^6 per repetition for every method).  Output: results/exp_D.json.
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
STEPS = 10 ** 6
K = 7
T = STEPS // K
H = T // 2
CS = (0.0, 1.0, 3.0)
EVS = ("barrier", "right")
P_GLOBAL = 0.5
LEFT_START = 250


def batch(args):
    bi, R, steps = args
    scale = steps / STEPS
    t_len, half = int(T * scale), int(T * scale) // 2
    lq, P = L.make_model(centres=L.LEFT6, **L.MODELS["R10"])
    evs = [L.EVENTS[e] for e in EVS]
    envs = [L.gam(1.0)]
    rng = np.random.default_rng(np.random.SeedSequence([L.SEED, 4, bi]))
    traj = []
    for j in range(K):                                           # D1: stationary starts; the target also jumps
        x0 = rng.choice(L.M, size=R, p=P[:, j])
        traj.append(L.metropolis(rng, lq[:, j], t_len, x0, p_global=P_GLOBAL if j == 0 else 0.0))
    burn = L.metropolis(rng, lq[:, 0], 1000, np.full(R, LEFT_START))
    trap = L.metropolis(rng, lq[:, 0], t_len, burn[:, -1].astype(np.int64))       # D2: local moves, left well
    out = [dict() for _ in range(R)]

    def put(r, name, vals, oks):
        out[r][name] = ([float(v) for v in vals], [bool(o) for o in oks])

    # target-only chains for the binomial limit: all of the budget on the target state
    for tag, chain in (("D1", L.metropolis(rng, lq[:, 0], steps, rng.choice(L.M, size=R, p=P[:, 0]), p_global=P_GLOBAL)),
                       ("D2", L.metropolis(rng, lq[:, 0], steps, burn[:, -1].astype(np.int64)))):
        for r in range(R):
            g = L.stat_ineff(L.X[chain[r, : steps // 2]])
            out[r][f"g_cp_{tag}"] = g
            for c in (CS if tag == "D1" else (1.0,)):
                xs = chain[r, :: max(1, math.ceil(c * g))]
                us = [L.cp_upper(float(f[xs].sum()), len(xs), L.DELTA_1) for f in evs]
                put(r, f"{tag} c={c:g} CP", us, [u < 1.0 for u in us])
        del chain

    def analyse(r, name, Cp, Cv):
        pr = L.prepare(lq, Cp, Cv)
        res = L.evaluate(pr, evs, envs)
        put(r, name + " L-all", [res[(e, 0)][0] for e in range(len(evs))], [res[(e, 0)][1] == "certified" for e in range(len(evs))])
        est, _ = L.mbar_events(lq, Cp + Cv, evs)
        us = [min(1.0, p * math.exp(L.Z95 * se)) if (p > 0 and math.isfinite(se)) else 1.0 for p, se in est]
        put(r, name + " MBAR-asym", us, [u < 1.0 for u in us])
        return pr.get("half_width")

    for r in range(R):
        g = [L.stat_ineff(L.X[traj[j][r, :half]]) for j in range(K)]
        g_trap = L.stat_ineff(L.X[trap[r, :half]])
        out[r]["g"], out[r]["g_trap"] = g, g_trap
        for c in CS:
            st = [max(1, math.ceil(c * gj)) for gj in g]
            Cp = np.stack([np.bincount(traj[j][r, 0:half - 10 * st[j]:st[j]], minlength=L.M) for j in range(K)]).astype(float)
            Cv = np.stack([np.bincount(traj[j][r, half:t_len:st[j]], minlength=L.M) for j in range(K)]).astype(float)
            out[r][f"hw c={c:g}"] = analyse(r, f"D1 c={c:g}", Cp, Cv)
            out[r][f"retained c={c:g}"] = [float(Cv.sum()), float(Cv[0].sum())]
            Cpi, Cvi = L.draw(rng, P, Cp.sum(axis=1)), L.draw(rng, P, Cv.sum(axis=1))       # matched independent draws
            analyse(r, f"IID c={c:g}", Cpi, Cvi)
            if c == 1.0:                                         # D2: the same windows, the trapped target chain
                s0 = max(1, math.ceil(g_trap))
                Cp2, Cv2 = Cp.copy(), Cv.copy()
                Cp2[0] = np.bincount(trap[r, 0:half - 10 * s0:s0], minlength=L.M)
                Cv2[0] = np.bincount(trap[r, half:t_len:s0], minlength=L.M)
                analyse(r, "D2 c=1", Cp2, Cv2)
                out[r]["trap_max_x"] = float(L.X[int(trap[r].max())])
                # post hoc control (dated note in PREDICTIONS.md): independent draws with the counts of D2, the target
                # drawn from its law restricted to the left well - the sampling law the trapped chain approximates
                Pr = P.copy()
                Pr[L.X > 0.5, 0] = 0.0
                Pr[:, 0] /= Pr[:, 0].sum()
                analyse(r, "IIDR c=1", L.draw(rng, Pr, Cp2.sum(axis=1)), L.draw(rng, Pr, Cv2.sum(axis=1)))
    return bi, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [(b, 3, STEPS // 10) for b in range(2)] if a.quick else [(b, 50, STEPS) for b in range(4)]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for bi, out in ex.map(batch, jobs):
            rows.extend(out)
    lq, P = L.make_model(centres=L.LEFT6, **L.MODELS["R10"])
    truth = [float(P[:, 0] @ L.EVENTS[e]) for e in EVS]
    names = sorted(k for k in rows[0] if isinstance(rows[0][k], tuple))
    table = {}
    for name in names:
        table[name] = {EVS[e]: L.summary([q[name][0][e] for q in rows], [q[name][1][e] for q in rows], truth[e])
                       for e in range(len(EVS))}
    res = dict(seed=L.SEED, steps=jobs[0][2], reps=len(rows), truth=dict(zip(EVS, truth)), p_global=P_GLOBAL,
               g_median=np.median([q["g"] for q in rows], axis=0).tolist(), g_trap_median=float(np.median([q["g_trap"] for q in rows])),
               g_cp_median={t: float(np.median([q[f"g_cp_{t}"] for q in rows])) for t in ("D1", "D2")},
               retained_validation_median={f"c={c:g}": np.median([q[f"retained c={c:g}"] for q in rows], axis=0).tolist() for c in CS},
               half_width_median={f"c={c:g}": float(np.median([q[f"hw c={c:g}"] for q in rows if q[f"hw c={c:g}"] is not None])) for c in CS},
               trap_max_x=float(max(q["trap_max_x"] for q in rows)), table=table)
    with open(os.path.join(HERE, "results", "exp_D_quick.json" if a.quick else "exp_D.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(f"reps {res['reps']} steps {res['steps']} g {np.round(res['g_median'], 1)} g_trap {res['g_trap_median']:.1f} g_cp {res['g_cp_median']}")
    print(f"retained validation draws (all states, target) {res['retained_validation_median']} half-widths {res['half_width_median']}"
          f" largest x reached by a trapped chain {res['trap_max_x']}")
    for name in names:
        print(f"  {name:22s} " + " | ".join(f"{e}: x{s['median_ratio']:.3g} q90 x{s['q90_ratio']:.3g} wrong {s['wrong']:.3f} unusable {s['unusable']:.2f}"
                                           for e, s in table[name].items()))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
