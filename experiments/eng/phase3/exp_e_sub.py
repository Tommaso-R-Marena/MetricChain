#!/usr/bin/env python
"""Experiment E, POST HOC arm (dated note of 2026-11-28, about 23:20 UTC, in PREDICTIONS.md): a sub-ladder chosen
by the pilot instead of all 26 umbrellas.

    PYTHONPATH=src python experiments/eng/phase3/exp_e_sub.py

Theorem M1' holds for the pool of any subset of the sampled states chosen before the validation draws are looked
at, with the region of that subset's own label likelihood: fewer nuisance free energies, a narrower region.  Rule
(geometry and pilot only): the reference r is the umbrella with the largest pilot estimate of Z_j sqrt(kappa_j)
(the densest part of the unbiased ensemble); the pool is every umbrella whose centre lies on the shorter arc
between the centre of the event and the centre of r, widened at both ends by 20 degrees plus the half-width of the
event.  The bound is then for the unbiased ensemble restricted to what the pool covers, which can only raise an
upper bound.  Same strides, halves, levels and declared-bound rule as exp_e.py.  Output: results/exp_E_sub.json.
"""
from __future__ import annotations

import json
import math
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exp_e as E  # noqa: E402
import p3lib as L  # noqa: E402
from metricchain_eng.certinf import lrregion  # noqa: E402
from metricchain_eng.certinf.multistate import certify_upper_pooled  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
CENTRE = {"eclipsed 0": (0.0, 15.0), "eclipsed 120": (120.0, 15.0), "eclipsed -120": (-120.0, 15.0),
          "well (15, 105)": (60.0, 45.0), "well (135, 225)": (180.0, 45.0), "well (-105, -15)": (-60.0, 45.0)}


def run(c, centres, spring, chi):
    Kst = len(centres)
    half = [len(chi[l]) // 2 for l in range(Kst)]
    g = [L.stat_ineff(E.wrap(chi[l][:half[l]] - centres[l])) for l in range(Kst)]
    st = [max(1, math.ceil(c * gl)) for gl in g]
    pil = [chi[l][0:half[l]:st[l]] for l in range(Kst)]
    val = [chi[l][half[l]::st[l]] for l in range(Kst)]
    n_p = np.array([len(v) for v in pil], dtype=float)
    f0_all = E.fit_newton(E.logq(np.concatenate(pil), centres, spring), n_p)
    r = int(np.argmax(-f0_all + 0.5 * np.log(spring)))
    grid = -180.0 + E.STEP * (np.arange(int(round(360.0 / E.STEP))) + 0.5)
    out = dict(c=c, reference_umbrella_centre=float(centres[r]), events={})
    full = json.load(open(os.path.join(HERE, "results", "exp_E.json")))
    ref = {q["c"]: q for q in full["runs"]}[c]["events"]
    for name, (ec, hw) in CENTRE.items():
        d = float(E.wrap(centres[r] - ec))
        sgn = 1.0 if d >= 0 else -1.0
        pad = 20.0 + hw
        pos = E.wrap(centres - ec) * sgn
        S = np.flatnonzero((pos >= -pad) & (pos <= abs(d) + pad))
        if r not in S:
            S = np.sort(np.append(S, r))
        rr = int(np.flatnonzero(S == r)[0])
        cs, ks = centres[S], spring[S]
        xp, xv = np.concatenate([pil[l] for l in S]), np.concatenate([val[l] for l in S])
        npS, nvS = np.array([len(pil[l]) for l in S], dtype=float), np.array([len(val[l]) for l in S], dtype=float)
        row = dict(pool_centres=[float(v) for v in cs], states=int(len(S)), full_ladder=ref[name]["certified"],
                   estimate=ref[name]["estimate"], asymptotic_upper=ref[name]["asymptotic_upper"])
        if not (np.all(npS > 0) and np.all(nvS > 0)) or len(S) < 2:
            row["certified"] = (1.0, "abstain:empty umbrella")
            out["events"][name] = row
            continue
        lqp, lqv = E.logq(xp, cs, ks), E.logq(xv, cs, ks)
        f0 = E.fit_newton(lqp, npS)
        lr_v = lrregion.lr_intervals(lqv, nvS, f0, L.ALPHA_F, rr)
        lr_p = lrregion.lr_intervals(lqp, npS, f0, L.ALPHA_F, rr)
        d0 = f0 - f0[rr]
        a_v, b_v, a_p = lr_v[0][rr] - d0, lr_v[1][rr] - d0, lr_p[0][rr] - d0
        a_v[rr] = b_v[rr] = a_p[rr] = 0.0
        row["half_width_max"] = float(np.max(0.5 * (b_v - a_v)))
        s = nvS / nvS.sum()
        zero = np.zeros(len(S))
        # exp_e.envelope takes the reference as state 0 of the arrays: rotate r to the front
        perm = np.concatenate([[rr], np.delete(np.arange(len(S)), rr)])
        env = lambda x, a, b: E.envelope(x, s[perm], f0[perm], a[perm], b[perm], cs[perm], ks[perm])  # noqa: E731
        lWg, _, rhig = env(grid, a_v, b_v)
        lWv, rlov, rhiv = env(xv, a_v, b_v)
        c0 = float(np.median(env(xp, zero, zero)[0]))
        cfac = 2.0 * math.exp(2.0 * max(0.0, float(np.max(-a_p)))) if np.all(np.isfinite(a_p)) else 8.0
        lip = math.exp(float(ks.max()) / E.KT * math.pi * (E.STEP * E.DEG) / 2.0)
        fg = E.EVENTS[name](grid)
        big = cfac * float(np.max(np.exp(lWg - c0)[fg])) * lip
        if not np.all(np.isfinite(rhig[fg])) or float(np.max((np.exp(lWg - c0) * rhig)[fg])) * lip > big:
            row["certified"] = (1.0, "abstain:bound")
        else:
            b = certify_upper_pooled(E.EVENTS[name](xv).astype(float), np.exp(lWv - c0) * rlov, np.exp(lWv - c0) * rhiv,
                                     big, 0.0, 1.0, L.DELTA_P)
            row["certified"] = (float(b.value), b.status)
        row["certified_over_estimate"] = row["certified"][0] / row["estimate"]
        out["events"][name] = row
    return out


def main():
    centres, spring, chi = E.load()
    res = [run(c, centres, spring, chi) for c in (0.0, 1.0, 3.0)]
    with open(os.path.join(HERE, "results", "exp_E_sub.json"), "w") as fh:
        json.dump(dict(runs=res), fh, indent=1)
    for r in res:
        print(f"== stride factor c={r['c']:g}; reference umbrella at {r['reference_umbrella_centre']:g} degrees")
        for name, row in r["events"].items():
            print(f"   {name:17s} pool of {row['states']:2d} umbrellas, half-width max {row.get('half_width_max', float('nan')):.2f}: certified <= "
                  f"{row['certified'][0]:.3e} [{row['certified'][1]}] = x{row.get('certified_over_estimate', float('nan')):.3g} the estimate {row['estimate']:.3e}"
                  f" (all 26 umbrellas: {row['full_ladder'][0]:.3e} [{row['full_ladder'][1]}]; asymptotic limit {row['asymptotic_upper']:.3e})")


if __name__ == "__main__":
    main()
