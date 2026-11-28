#!/usr/bin/env python3
"""Referee, section E0: more replicates on the designs where Markov's inequality is nearly tight
(follow-up of m1_validity.py, whose model definitions, sampler, independent K=2 implementation and
Monte Carlo loop are re-used by executing the corresponding parts of its source).

 a. author's `certify`, model F (p = 0.01, target dominating the mixture on the event), n = [800, 16],
    one bet 0.999/B, bound_factor 1.05: both regions.  (9 failures in 258 with 'LR8all' in the first run.)
 b. the referee's implementation on the same and on still more aggressive legal parameters.
 c. the product test alone with the TRUE density ratio (no free-energy step): the quantity that the
    proof bounds by delta; exact binomial computation for model F.
"""
import json
import os
import time

import numpy as np
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "m1_validity.py")).read()
exec(compile(src.split("# ------------------------------------------------------------------ 1. cross-check")[0], "m1_head", "exec"), globals())
exec(compile("def mc(" + src.split("def mc(")[1].split("\n\n\nrows = []")[0], "m1_mc", "exec"), globals())
rng = np.random.default_rng(2026112905)          # noqa: F811  (used by draw() through the module globals)
t0 = time.time()
out = {}


def wilson(k, n, zq=1.96):
    if n == 0:
        return (0.0, 1.0)
    ph = k / n
    den = 1 + zq * zq / n
    mid = (ph + zq * zq / (2 * n)) / den
    half = zq * np.sqrt(ph * (1 - ph) / n + zq * zq / (4 * n * n)) / den
    return (mid - half, mid + half)


rows = []
for region, tcap in (("LR8all", 42.0), ("LR2val", 30.0)):
    r = mc(MF, [800, 16], region, tcap=tcap, bound_factor=1.05, bets=[0.999], reps_max=10 ** 6)          # noqa: F821
    lo, hi = wilson(r["fail"], r["reps"])
    r["wilson95"] = [lo, hi]
    rows.append(r)
    print("a. author's certify, model F n=[800,16], bet 0.999/B, bound_factor 1.05, %s: %d replicates, failures %d: %.4f, 95%% interval [%.4f, %.4f]; "
          "region misses truth %d; %s" % (region, r["reps"], r["fail"], r["fail"] / r["reps"], lo, hi, r["notcover"], r["status"]))
r = mc(MF, [800, 16], "LR8all", tcap=8.0, reps_max=10 ** 6)                                               # noqa: F821
rows.append(r)
print("a. the same design with the author's DEFAULT parameters, LR8all: %d replicates, failures %d, min value/truth %s"
      % (r["reps"], r["fail"], r["min_value_over_truth"]))
out["a_author"] = rows

rows = []
for n, bf, bets, tcap in (([800, 16], 1.05, [0.999], 14.0), ([780, 16], 1.01, [0.9999], 10.0), ([740, 16], 1.01, [0.9999], 10.0),
                          ([720, 40], 1.01, [0.9999], 10.0)):
    t1, reps, fail, ok = time.time(), 0, 0, 0
    while time.time() - t1 < tcap:
        r = my_certify(MF, draw(MF, n), bound_factor=bf, bets=bets)                                       # noqa: F821
        reps += 1
        ok += int(r["status"] == "OK")
        fail += int(r["status"] == "OK" and r["value"] < MF["p_event"] * (1 - 1e-9))                      # noqa: F821
    lo, hi = wilson(fail, reps)
    rows.append(dict(n=n, bound_factor=bf, bets=bets, reps=reps, ok=ok, fail=fail, rate=fail / reps, wilson95=[lo, hi]))
    print("b. referee's implementation, model F n=%s, bound_factor %.2f, bet %s/B: %d replicates (OK %d), failures %d: %.4f, 95%% interval [%.4f, %.4f]"
          % (n, bf, bets, reps, ok, fail, fail / reps, lo, hi))
out["b_referee"] = rows

# c. product test with the true ratio: P( prod_n (1 - lam z(x_n)) >= 1/delta ) at tau = p, exact for model F
P, A = MF["P"], MF["event"]                                                                               # noqa: F821
p = MF["p_event"]                                                                                         # noqa: F821
best = (0.0, None)
for nv0 in range(300, 460, 2):
    nv1 = 8
    s = np.array([nv0, nv1], float) / (nv0 + nv1)
    W = P[0] / (s @ P)
    for bf in (1.0, 1.05):
        lam = (0.999 if bf > 1 else 1.0 - 1e-9) / (bf * W[A].max())
        # state-1 validation draws: ignore the (negligible) chance that they hit the event; they add their off-event factors
        # counts: target draws on the event ~ Bin(nv0, p); off-event target draws split between the two off-event points
        prob = 0.0
        off = np.nonzero(~A)[0]
        q0 = P[0][off] / P[0][off].sum()
        q1 = P[1][off] / P[1][off].sum()
        for ke in range(0, 4):
            pe = binom.pmf(ke, nv0, p)
            n_off = nv0 - ke
            # number of off-event target draws at the first off-event point ~ Bin(n_off, q0[0]); state 1: Bin(nv1, q1[0])
            k0 = np.arange(n_off + 1)
            k1 = np.arange(nv1 + 1)
            lw = (ke * np.log1p(-lam * W[A][0] * (1 - p))
                  + k0[:, None] * np.log1p(lam * W[off[0]] * p) + (n_off - k0[:, None]) * np.log1p(lam * W[off[1]] * p)
                  + k1[None, :] * np.log1p(lam * W[off[0]] * p) + (nv1 - k1[None, :]) * np.log1p(lam * W[off[1]] * p))
            pm = binom.pmf(k0, n_off, q0[0])[:, None] * binom.pmf(k1, nv1, q1[0])[None, :]
            prob += pe * float(pm[lw >= np.log(1 / 0.03)].sum())
        if prob > best[0]:
            best = (prob, dict(validation_draws_target=nv0, validation_draws_other=nv1, bound_factor=bf))
out["c_product_test_true_ratio"] = dict(max_probability=best[0], at=best[1], delta=0.03)
print("c. product test with the TRUE ratio, one bet, model F, exact binomial computation over validation sizes 300..458: "
      "max P(wealth at the true probability >= 1/delta) = %.4f at %s  (Markov bound: delta = 0.03)" % (best[0], best[1]))

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "m1_more_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
