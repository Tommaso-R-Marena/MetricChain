#!/usr/bin/env python
"""Experiment D, POST HOC arms (dated note of 2026-11-28 in PREDICTIONS.md): why did the certificate survive
unthinned chains?

    PYTHONPATH=src python experiments/eng/phase3/exp_d_posthoc.py [--quick] [--workers 4]

The D1 chains of exp_d.py are regenerated from the same seeds (they are the first random numbers of each batch),
and for c = 0 (every step used) and c = 1 (stride = estimated inefficiency) these arms are computed on them and on
new independent draws with the same counts:

  L-all        the registered construction again (must equal exp_D.json on the chains);
  L-mass       the one-sided summand (experiment H);
  L-centre     the registered construction with the EXACT free energies as the centre of the region instead of the
               pilot fit: the region then has no regret term, so nothing widens it when the pilot is poor;
  ORACLE       the product test with exact free energies on all retained draws: the sign test alone;
  ORACLE-mass  the same with the one-sided summand.

Output: results/exp_D_posthoc.json.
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
from scipy.special import logsumexp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp_d as D  # noqa: E402
import p3lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CS = (0.0, 1.0)
ARMS = ("L-all", "L-mass", "L-centre", "ORACLE", "ORACLE-mass")


def batch(args):
    bi, R, steps = args
    scale = steps / D.STEPS
    t_len, half = int(D.T * scale), int(D.T * scale) // 2
    lq, P = L.make_model(centres=L.LEFT6, **L.MODELS["R10"])
    fstar = -logsumexp(lq, axis=0)
    evs = [L.EVENTS[e] for e in D.EVS]
    envs = [L.gam(1.0)]
    rng = np.random.default_rng(np.random.SeedSequence([L.SEED, 4, bi]))            # as exp_d.batch: the same chains
    traj = []
    for j in range(D.K):
        x0 = rng.choice(L.M, size=R, p=P[:, j])
        traj.append(L.metropolis(rng, lq[:, j], t_len, x0, p_global=D.P_GLOBAL if j == 0 else 0.0))
    rng2 = np.random.default_rng(np.random.SeedSequence([L.SEED, 9, bi]))           # new independent draws
    out = [dict() for _ in range(R)]

    def analyse(r, name, Cp, Cv):
        def put(arm, res):
            out[r][f"{name} {arm}"] = ([float(res[e][0]) for e in range(len(evs))], [res[e][1] == "certified" for e in range(len(evs))])

        pr = L.prepare(lq, Cp, Cv)
        a = L.evaluate(pr, evs, envs)
        put("L-all", [a[(e, 0)] for e in range(len(evs))])
        b = L.evaluate_mass(pr, evs, envs)
        put("L-mass", [b[(e, 0)] for e in range(len(evs))])
        prc = L.prepare(lq, Cp, Cv, f0=fstar)
        c = L.evaluate(prc, evs, envs)
        put("L-centre", [c[(e, 0)] for e in range(len(evs))])
        put("ORACLE", [L.oracle_cert(lq, Cp + Cv, f, 1.0, 1.0) for f in evs])
        put("ORACLE-mass", [L.oracle_cert_mass(lq, Cp + Cv, f, 1.0, 1.0) for f in evs])
        out[r][f"hw {name}"] = (pr.get("half_width"), prc.get("half_width"))

    for r in range(R):
        g = [L.stat_ineff(L.X[traj[j][r, :half]]) for j in range(D.K)]
        for c in CS:
            st = [max(1, math.ceil(c * gj)) for gj in g]
            Cp = np.stack([np.bincount(traj[j][r, 0:half - 10 * st[j]:st[j]], minlength=L.M) for j in range(D.K)]).astype(float)
            Cv = np.stack([np.bincount(traj[j][r, half:t_len:st[j]], minlength=L.M) for j in range(D.K)]).astype(float)
            analyse(r, f"D1 c={c:g}", Cp, Cv)
            analyse(r, f"IID c={c:g}", L.draw(rng2, P, Cp.sum(axis=1)), L.draw(rng2, P, Cv.sum(axis=1)))
    return bi, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [(b, 3, D.STEPS // 10) for b in range(2)] if a.quick else [(b, 50, D.STEPS) for b in range(4)]
    t0 = time.time()
    rows = []
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for bi, out in ex.map(batch, jobs):
            rows.extend(out)
    lq, P = L.make_model(centres=L.LEFT6, **L.MODELS["R10"])
    truth = [float(P[:, 0] @ L.EVENTS[e]) for e in D.EVS]
    names = sorted(k for k in rows[0] if isinstance(rows[0][k], tuple) and not k.startswith("hw "))
    table = {name: {D.EVS[e]: L.summary([q[name][0][e] for q in rows], [q[name][1][e] for q in rows], truth[e]) for e in range(len(D.EVS))}
             for name in names}
    hw = {k[3:]: [float(np.median([q[k][i] for q in rows if q[k][i] is not None])) for i in (0, 1)] for k in rows[0] if k.startswith("hw ")}
    res = dict(seed=L.SEED, steps=jobs[0][2], reps=len(rows), truth=dict(zip(D.EVS, truth)),
               half_width_median_pilot_centre_and_exact_centre=hw, table=table)
    if not a.quick and os.path.exists(os.path.join(HERE, "results", "exp_D.json")):
        ref = json.load(open(os.path.join(HERE, "results", "exp_D.json")))["table"]
        res["same_chains_check"] = {f"D1 c={c:g}": {e: abs(table[f"D1 c={c:g} L-all"][e]["median_ratio"] - ref[f"D1 c={c:g} L-all"][e]["median_ratio"])
                                                    for e in D.EVS} for c in CS}
    with open(os.path.join(HERE, "results", "exp_D_posthoc_quick.json" if a.quick else "exp_D_posthoc.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(f"reps {res['reps']} steps {res['steps']} half-widths (pilot centre, exact centre) {hw} same-chains check {res.get('same_chains_check')}")
    for name in names:
        print(f"  {name:24s} " + " | ".join(f"{e}: x{s['median_ratio']:.3g} q90 x{s['q90_ratio']:.3g} wrong {s['wrong']:.3f} unusable {s['unusable']:.2f}"
                                             for e, s in table[name].items()))
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
