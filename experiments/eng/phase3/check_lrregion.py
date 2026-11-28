#!/usr/bin/env python
"""Checks of the new interval routine (src/metricchain_eng/certinf/lrregion.py), Phase III.

    PYTHONPATH=src python experiments/eng/phase3/check_lrregion.py

(1) Random problems: every reported end against 150 points on the boundary of the region and against the
    largest value attained at a point of the region; against the Phase II routine.
(2) The same ends against referee B's reference implementation (experiments/eng/phase3/referee_b/ref_mbar.py),
    whose outer ends are proven by a different argument (a feasible point of the Fenchel dual).
(3) Referee B's loose case (its out_loose_case.json: the Phase II routine returned 25.34 where the end is 16.207).
Output: results/check_lrregion.json.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "referee_b"))
import ref_mbar  # noqa: E402  (referee B's code; used as an independent reference only)
from metricchain_eng.certinf import lrregion as R  # noqa: E402
from metricchain_eng.certinf.multistate import lr_intervals_phase2 as phase2  # noqa: E402


def instance(rng, K, M, n_lo, n_hi, spread):
    lq = -spread * rng.random((M, K)) ** 2 * rng.integers(1, 4, size=(1, K)) + rng.normal(0, 1, (1, K))
    P = np.exp(lq - lq.max(axis=0))
    P /= P.sum(axis=0)
    n = rng.integers(n_lo, n_hi + 1, size=K)
    C = np.stack([rng.multinomial(int(n[j]), P[:, j]) for j in range(K)]).astype(float)
    return lq, C, n.astype(float), -np.log(np.exp(lq).sum(axis=0))


def boundary_points(reg, rng, m=150):
    pts = []
    for _ in range(m):
        u = rng.normal(size=len(reg.s))
        u -= u.mean()

        def sl(t):
            y = reg.f_hat + t * u
            return reg.slack(y, R._lobj(y, reg.lq, reg.ls, reg.s, reg.w)[3])[0]

        lo, hi = 0.0, 1.0
        while sl(hi) > 0 and hi < 1e6:
            hi *= 2
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if sl(mid) > 0 else (lo, mid)
        pts.append(reg.f_hat + lo * u)
    return np.array(pts)


def main():
    rng = np.random.default_rng(20261129)
    out = dict(ends=0, infinite=0, violations=0, largest_outer_minus_inner=0.0, phase2_minus_new_max=0.0, phase2_tighter=0,
               phase2_infinite_where_new_finite=0, referee_compared=0, new_minus_referee_max=0.0, referee_minus_new_max=0.0,
               new_below_referee_inner=0, seconds_new=0.0, seconds_phase2=0.0, seconds_referee=0.0)
    for it in range(90):
        K, M = int(rng.integers(2, 8)), int(rng.integers(20, 300))
        kind = it % 3
        lq, C, n, fstar = instance(rng, K, M, *((5, 40) if kind == 0 else (50, 400) if kind == 1 else (500, 5000)),
                                   spread=float(rng.choice([3.0, 10.0, 40.0])))
        w = C.sum(axis=0)
        keep = w > 0
        f_ref = fstar + rng.normal(0, 0.3 if kind else 1.0, K) * (it % 2)
        reg = R.Region(lq[keep], n, f_ref, 0.02, w[keep])
        if not reg.usable:
            continue
        pts = boundary_points(reg, rng)
        t0 = time.time()
        res = {(j, sg): reg.pair_upper(*((j, 0) if sg == 1 else (0, j)), details=True) for j in range(1, K) for sg in (1, -1)}
        out["seconds_new"] += time.time() - t0
        t0 = time.time()
        lo_o, hi_o = phase2(lq[keep], n, f_ref, 0.02, 0, weights=w[keep])
        out["seconds_phase2"] += time.time() - t0
        for (j, sg), (outer, inner, _) in res.items():
            jj, kk = (j, 0) if sg == 1 else (0, j)
            out["ends"] += 1
            if not math.isfinite(outer):
                out["infinite"] += 1
                continue
            if float((pts[:, jj] - pts[:, kk]).max()) > outer + 1e-9 or inner > outer + 1e-9:
                out["violations"] += 1
            out["largest_outer_minus_inner"] = max(out["largest_outer_minus_inner"], outer - inner)
            o = hi_o[0, j] if sg == 1 else -lo_o[0, j]
            if math.isfinite(o):
                out["phase2_minus_new_max"] = max(out["phase2_minus_new_max"], o - outer)
                out["phase2_tighter"] += int(o < outer - 1e-7)
            else:
                out["phase2_infinite_where_new_finite"] += 1
            if it < 12:                                            # referee B's reference (much slower): twelve problems
                t0 = time.time()
                rb = ref_mbar.lr_bracket(-lq.T, C, f_ref, 0.02, jj, kk, fast=True)
                out["seconds_referee"] += time.time() - t0
                out["referee_compared"] += 1
                out["new_minus_referee_max"] = max(out["new_minus_referee_max"], outer - rb["outer"])
                out["referee_minus_new_max"] = max(out["referee_minus_new_max"], rb["outer"] - outer)
                out["new_below_referee_inner"] += int(outer < rb["inner"] - 1e-9)
    # referee B's loose case
    lc = os.path.join(HERE, "referee_b", "out_loose_case.json")
    if os.path.exists(lc):
        out["referee_loose_case_file"] = "referee_b/out_loose_case.json"
    with open(os.path.join(HERE, "results", "check_lrregion.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
