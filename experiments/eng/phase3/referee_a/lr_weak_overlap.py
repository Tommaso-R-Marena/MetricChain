"""Section 3.2, continued: how the likelihood-ratio region behaves when the states overlap
WEAKLY (the regime of a ladder of windows), and what a data-dependent reference point does.

Chain models on K points: state j has weight 1 on point j, d on its neighbours, d^2 elsewhere.
Everything is exact (law of the pooled counts by convolution; no Monte Carlo).

  1. fixed reference: largest P(miss)/alpha found by a search over the reference point;
  2. reference point = maximum-likelihood point of the SAME draws: exact P(miss), next to
     alpha and to the chi-square value P(chi2_{K-1} > 2 ln(1/alpha)) that Wilks' heuristic
     gives for a region centred at the fitted point;
  3. half pilot, pilot draws reused inside the region.

Run: python -u lr_weak_overlap.py S   with S one of 1, 2, 3, 4 (sections; 2 = same-draw reference
with K <= 4, 4 = the same with K = 5); each a few minutes on one thread.
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np
from scipy.stats import chi2

from common import dump_json, ell, log_sq, mle_batch, normalise, pooled_distribution

t00 = time.time()
OUT = {}
SECTIONS = sys.argv[1] if len(sys.argv) > 1 else "1234"


def chain(K, d, scales=None):
    idx = np.arange(K)
    dist = np.abs(idx[:, None] - idx[None, :])
    q = np.where(dist == 0, 1.0, np.where(dist == 1, d, d * d))
    if scales is None:
        scales = 1.0 + 0.5 * idx
    return q * np.asarray(scales, float)[:, None]


def stats_for(q, n):
    p, Z, fstar = normalise(q)
    n = np.asarray(n)
    N = int(n.sum())
    s = n / N
    counts, prob = pooled_distribution(p, n)
    lsq = log_sq(q, s)
    return p, fstar, n, N, s, counts, prob, lsq


print("1. fixed reference point: search for the largest P(miss)/alpha")
rng = np.random.default_rng(3)
res1 = []
for (K, d, nj) in ((2, 0.1, 30), (3, 0.1, 20), (3, 0.3, 20), (4, 0.15, 12)) if "1" in SECTIONS else ():
    q = chain(K, d)
    p, fstar, n, N, s, counts, prob, lsq = stats_for(q, [nj] * K)
    lstar = ell(counts, lsq, s, fstar)
    for alpha in (0.05, 0.2, 0.5):
        thr = math.log(1 / alpha)
        best, bestd = 0.0, np.zeros(K)
        for it in range(800):
            dd = rng.normal(size=K) * rng.choice([0.2, 0.5, 1.0, 2.0])
            pm = float(prob[N * (lstar - ell(counts, lsq, s, fstar + dd)) >= thr].sum())
            if pm > best:
                best, bestd = pm, dd
        for it in range(800):
            dd = bestd + rng.normal(size=K) * 0.05
            pm = float(prob[N * (lstar - ell(counts, lsq, s, fstar + dd)) >= thr].sum())
            if pm > best:
                best, bestd = pm, dd
        res1.append(dict(K=K, d=d, n_per_state=nj, alpha=alpha, best_p_miss=best, ratio=best / alpha,
                         offset=(bestd - bestd[0]).tolist()))
        print(f"   chain K={K} d={d} n={nj}/state alpha={alpha:4.2f}: sup found P(miss) = {best:.5f} "
              f"= {best/alpha:.3f} alpha")
        assert best <= alpha + 1e-12
OUT["fixed_reference_search"] = res1

print("2. reference point = maximum-likelihood point of the same draws")
res2 = []
cases = []
if "2" in SECTIONS:
    cases += [(2, 0.1, 30), (3, 0.1, 20), (3, 0.3, 20), (4, 0.1, 15), (4, 0.3, 15)]
if "4" in SECTIONS:
    cases += [(5, 0.1, 6), (5, 0.3, 6), (5, 0.05, 6)]
for (K, d, nj) in cases:
    q = chain(K, d)
    p, fstar, n, N, s, counts, prob, lsq = stats_for(q, [nj] * K)
    lmin, _ = mle_batch(counts, lsq, s)
    stat = N * (ell(counts, lsq, s, fstar) - lmin)
    row = dict(K=K, d=d, n_per_state=nj, N=N, outcomes=len(counts))
    line = f"   chain K={K} d={d} N={N:3d} ({len(counts)} pooled outcomes):"
    for alpha in (0.01, 0.05, 0.2):
        pm = float(prob[stat >= math.log(1 / alpha)].sum())
        wilks = float(chi2.sf(2 * math.log(1 / alpha), K - 1))
        row[f"alpha_{alpha}"] = dict(p_miss=pm, ratio=pm / alpha, chi2_value=wilks)
        line += f"  a={alpha}: {pm:.4f} ({pm/alpha:.2f}a; chi2 {wilks:.3f})"
    res2.append(row)
    print(line, flush=True)
OUT["same_draw_reference"] = res2

print("3. half pilot (reference = fitted point of the pilot), pilot draws reused in the region")
res3 = []
for (K, d, npil, nval) in ((4, 0.1, 5, 5), (5, 0.1, 3, 3)) if "3" in SECTIONS else ():
    q = chain(K, d)
    p, fstar, _, _, _, _, _, _ = stats_for(q, [npil] * K)
    npv = np.array([npil] * K)
    nvv = np.array([nval] * K)
    sp, sv = npv / npv.sum(), nvv / nvv.sum()
    cp, pp = pooled_distribution(p, npv)
    cv, pv = pooled_distribution(p, nvv)
    _, fpil = mle_batch(cp, log_sq(q, sp), sp)
    lsqv = log_sq(q, sv)
    nt = npv + nvv
    st = nt / nt.sum()
    lsqt = log_sq(q, st)
    Nv, Nt = int(nvv.sum()), int(nt.sum())
    lv_star = ell(cv, lsqv, sv, fstar)
    row = dict(K=K, d=d, n_pilot=npil, n_val=nval)
    for alpha in (0.05, 0.2):
        thr = math.log(1 / alpha)
        totD = totE = 0.0
        worst = 0.0
        for i in range(len(cp)):
            fp = fpil[i]
            pmD = float(pv[Nv * (lv_star - ell(cv, lsqv, sv, fp)) >= thr].sum())
            totD += pp[i] * pmD
            worst = max(worst, pmD)
            ct = cv + cp[i][None, :]
            totE += pp[i] * float(pv[Nt * (ell(ct, lsqt, st, fstar) - ell(ct, lsqt, st, fp)) >= thr].sum())
        row[f"alpha_{alpha}"] = dict(independent_pilot=totD, worst_pilot_outcome=worst, pilot_reused=totE)
        print(f"   chain K={K} d={d} pilot {npil}/state, validation {nval}/state, alpha={alpha}: "
              f"independent pilot {totD:.5f} (worst pilot outcome {worst:.5f}); "
              f"pilot reused {totE:.5f} = {totE/alpha:.2f} alpha", flush=True)
        assert worst <= alpha + 1e-12
    res3.append(row)
OUT["pilot_reused"] = res3

OUT["seconds"] = time.time() - t00
name = "out/lr_weak_overlap.json" if SECTIONS == "1234" else f"out/lr_weak_overlap_{SECTIONS}.json"
dump_json(name, OUT)
print(f"done in {OUT['seconds']:.0f} s -> {name}")
