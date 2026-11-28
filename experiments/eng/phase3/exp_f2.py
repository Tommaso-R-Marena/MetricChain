#!/usr/bin/env python
"""Experiment F2 (POST HOC confirmation; Phase III): the certificate with the proven interval routine against the
Phase II routine, on the same draws.

    PYTHONPATH=src python experiments/eng/phase3/exp_f2.py [--workers 4]

Cells: the four ladder cells of experiment A, and the three ladders of experiment B at N = 2 800 (small samples,
where referee B found the Phase II search loose on random problems).  For each repetition: the same pilot and
validation draws; intervals from ``multistate.lr_intervals_phase2`` and from ``lrregion.lr_intervals``; the pooled
certificate (Theorem M1) and its one-sided form (Theorem M1'').  Output: results/exp_F2.json.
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
from metricchain_eng.certinf import lrregion  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LADDERS = {"full": L.LEFT6, "gap1": tuple(c for c in L.LEFT6 if c != 0.40), "gap2": tuple(c for c in L.LEFT6 if c not in (0.40, 0.47))}
CELLS = [("R10", "full", 40000), ("R10", "full", 200000), ("R14", "full", 40000), ("R14", "full", 200000),
         ("R10", "full", 2800), ("R10", "gap1", 2800), ("R10", "gap2", 2800)]
REPS = 60


def work(args):
    ci, mname, ladder, N, idx = args
    lq, P = L.make_model(centres=LADDERS[ladder], **L.MODELS[mname])
    K = P.shape[1]
    f = L.EVENTS["barrier"]
    env = [L.gam(1.0)]
    kids = np.random.SeedSequence([L.SEED, 11, ci]).spawn(REPS)
    out = []
    for r in idx:
        rng = np.random.default_rng(kids[r])
        n = (N // K) // 2
        Cp, Cv = L.draw(rng, P, np.full(K, n)), L.draw(rng, P, np.full(K, n))
        row = {}
        for tag, fun in (("phase2", L.lr_intervals), ("proven", lrregion.lr_intervals)):
            t0 = time.process_time()
            pr = L.prepare(lq, Cp, Cv, intervals=fun)
            row[tag + " seconds"] = time.process_time() - t0
            row[tag + " half_width"] = pr.get("half_width")
            row[tag + " ends"] = np.concatenate([pr["lr_v"][0][0, 1:], pr["lr_v"][1][0, 1:]]).tolist() if pr["ok"] else None
            for name, ev in (("L-all", L.evaluate), ("L-mass", L.evaluate_mass)):
                v, st = ev(pr, [f], env)[(0, 0)]
                row[f"{tag} {name}"] = (float(v), st)
        out.append((r, row))
    return ci, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    jobs = [(ci, m, lad, N, [int(r) for r in chunk]) for ci, (m, lad, N) in enumerate(CELLS) for chunk in np.array_split(np.arange(REPS), 4)]
    got = {ci: [] for ci in range(len(CELLS))}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out in ex.map(work, jobs):
            got[ci].extend(out)
    res = []
    for ci, (mname, ladder, N) in enumerate(CELLS):
        rows = [q[1] for q in sorted(got[ci], key=lambda q: q[0])]
        lq, P = L.make_model(centres=LADDERS[ladder], **L.MODELS[mname])
        truth = float(P[:, 0] @ L.EVENTS["barrier"])
        cell = dict(model=mname, ladder=ladder, N=N, reps=len(rows), truth=truth)
        e1 = np.array([q["phase2 ends"] for q in rows], dtype=float)
        e2 = np.array([q["proven ends"] for q in rows], dtype=float)
        K1 = e1.shape[1] // 2
        sign = np.concatenate([-np.ones(K1), np.ones(K1)])            # outward direction of each end
        both = np.isfinite(e1) & np.isfinite(e2)
        cell["phase2_infinite_ends"], cell["proven_infinite_ends"] = int((~np.isfinite(e1)).sum()), int((~np.isfinite(e2)).sum())
        cell["proven_outside_phase2_max"] = float(np.max(((e2 - e1) * sign)[both])) if both.any() else None
        cell["phase2_outside_proven_max"] = float(np.max(((e1 - e2) * sign)[both])) if both.any() else None
        for name in ("L-all", "L-mass"):
            for tag in ("phase2", "proven"):
                cell[f"{tag} {name}"] = L.summary([q[f"{tag} {name}"][0] for q in rows], [q[f"{tag} {name}"][1] == "certified" for q in rows], truth)
            pairs = np.array([(q[f"phase2 {name}"][0], q[f"proven {name}"][0]) for q in rows
                              if q[f"phase2 {name}"][1] == "certified" and q[f"proven {name}"][1] == "certified"])
            cell[f"{name} proven/phase2 max"] = float(np.max(pairs[:, 1] / pairs[:, 0])) if len(pairs) else None
            cell[f"{name} proven/phase2 min"] = float(np.min(pairs[:, 1] / pairs[:, 0])) if len(pairs) else None
        cell["seconds"] = {tag: float(np.mean([q[tag + " seconds"] for q in rows])) for tag in ("phase2", "proven")}
        res.append(cell)
    with open(os.path.join(HERE, "results", "exp_F2.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, cells=res), fh, indent=1)
    for c in res:
        print(f"== {c['model']} {c['ladder']} N={c['N']} reps={c['reps']}: infinite ends phase2 {c['phase2_infinite_ends']} proven {c['proven_infinite_ends']}; "
              f"proven end outside the Phase II end by at most {c['proven_outside_phase2_max']:.2e}, inside by at most {c['phase2_outside_proven_max']:.2e}; "
              f"seconds per run phase2 {c['seconds']['phase2']:.2f} proven {c['seconds']['proven']:.2f}")
        for name in ("L-all", "L-mass"):
            a_, b_ = c[f"phase2 {name}"], c[f"proven {name}"]
            print(f"   {name}: phase2 x{a_['median_ratio']:.4f} (wrong {a_['wrong']:.3f}, unusable {a_['unusable']:.2f}) | proven x{b_['median_ratio']:.4f} "
                  f"(wrong {b_['wrong']:.3f}, unusable {b_['unusable']:.2f}) | certified value proven/phase2 in [{c[f'{name} proven/phase2 min']:.5f}, {c[f'{name} proven/phase2 max']:.5f}]")


if __name__ == "__main__":
    main()
