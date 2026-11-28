#!/usr/bin/env python3
"""Referee: diagnosis of the single 'violation' of W_c <= W that recheck_d.py still showed, and the budget
identity D2(c) by block-coordinate descent (the BFGS of recheck_d.py did not minimise the non-smooth cone
objective to better than 5e-4).  Re-uses the helper functions and the SAME random instances of recheck_d.py
(its source up to the D2 block is executed here; the generator is seeded identically).

Dimension count used below: F_c has dimension (K-1)(J-1) on J points.  A family of M members whose affine
hull has dimension M-1 >= (K-1)(J-1) spans ALL of F_c, so in exact arithmetic W = W_c and Sigma(n) is
singular when M-1 > (K-1)(J-1); the unregularised best combination then amplifies rounding noise.
"""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "recheck_d.py")).read()
exec(compile(src.split("# ============================================================================ D2, robust")[0], "recheck_head", "exec"), globals())
t0 = time.time()
out = {}
M = 4


def W_reg(R, Ss, n, rcond):
    K = len(n)
    A = np.vstack([Ss[k] @ R[k] / np.sqrt(n[k]) for k in range(K)])
    e, Nb = np.full(M, 1.0 / M), nullbasis(M)                                    # noqa: F821
    y = np.linalg.lstsq(A @ Nb, -A @ e, rcond=rcond)[0]
    lam = e + Nb @ y
    sv = np.linalg.svd(A @ Nb, compute_uv=False)
    return float(np.sum((A @ lam) ** 2)), lam, sv / sv[0]


rows, worst_unreg, worst_reg, deg_eq, n_deg, n_viol_unreg, n_viol_reg = [], -np.inf, -np.inf, 0.0, 0, 0, 0
gen_ratio = []
for trial in range(400):
    K, J, P, Ts, c, Gs = instance(trial)                                          # noqa: F821
    Ss = [sqrt_psd(G) for G in Gs]                                                # noqa: F821
    n1, n2 = rng.dirichlet(np.ones(K)) + 0.02, rng.dirichlet(np.ones(K)) + 0.02  # noqa: F821
    ws = [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(3)] + [n1.copy()]      # noqa: F821
    rs = [rstar(P, w, c) for w in ws]                                             # noqa: F821
    R = [np.stack([r[k] for r in rs], axis=1) for k in range(K)]
    wc = Wc_robust(P, c, Ss, n1, rs[0].ravel())                                   # noqa: F821
    Wu, lamu, svr = W_reg(R, Ss, n1, None)
    Wr, lamr, _ = W_reg(R, Ss, n1, 1e-6)
    dimF = (K - 1) * (J - 1)
    if (wc - Wu) / Wu > 1e-8:
        n_viol_unreg += 1
        rows.append(dict(trial=trial, K=K, J=J, dim_Fc=dimF, reversible=bool(trial % 2 == 0), rel_violation_unregularised=(wc - Wu) / Wu,
                         rel_violation_regularised=(wc - Wr) / Wr, singular_value_ratios=svr.tolist(), max_abs_lambda_unregularised=float(np.abs(lamu).max()),
                         max_abs_lambda_regularised=float(np.abs(lamr).max())))
    n_viol_reg += int((wc - Wr) / Wr > 1e-7)
    worst_unreg, worst_reg = max(worst_unreg, (wc - Wu) / Wu), max(worst_reg, (wc - Wr) / Wr)
    if dimF <= M - 1:
        n_deg += 1
        deg_eq = max(deg_eq, abs(Wr - wc) / wc)
    else:
        gen_ratio.append(Wr / wc)
    _ = rng.uniform(0.1, 0.9)                                                     # noqa: F821  (keeps the stream of recheck_d.py)
out["D2_diagnosis"] = dict(violations_unregularised=rows, max_rel_violation_regularised=float(worst_reg), violations_regularised=n_viol_reg,
                           instances_with_dimFc_at_most_M_minus_1=n_deg, max_rel_difference_W_Wc_on_those=float(deg_eq),
                           W_over_Wc_on_the_others_median_max=[float(np.median(gen_ratio)), float(np.max(gen_ratio))])
print("D2 diagnosis: unregularised least squares: %d instance(s) with W < W_c:" % n_viol_unreg)
for r in rows:
    print("   trial %d: K=%d J=%d dim F_c=%d (M-1 = 3), relative violation %.2e unregularised / %.2e with singular values below 1e-6 dropped; "
          "singular-value ratios of the family %s; largest |lambda| %.1e -> %.1e"
          % (r["trial"], r["K"], r["J"], r["dim_Fc"], r["rel_violation_unregularised"], r["rel_violation_regularised"],
             ["%.1e" % x for x in r["singular_value_ratios"]], r["max_abs_lambda_unregularised"], r["max_abs_lambda_regularised"]))
print("   regularised (rcond 1e-6): max (W_c - W)/W over 400 instances = %.1e, violations beyond 1e-7: %d" % (worst_reg, n_viol_reg))
print("   %d instances have dim F_c <= M-1 (family spans F_c): there |W - W_c|/W_c <= %.1e (equality, as the dimension count predicts); "
      "on the other %d: W/W_c median %.4f, max %.4f" % (n_deg, deg_eq, len(gen_ratio), np.median(gen_ratio), np.max(gen_ratio)))

# ---------------------------------------------------------------- D2(c) by block-coordinate descent
gap_star, min_other, iters = 0.0, np.inf, []
for trial in range(40):
    K, J, P, Ts, c, Gs = instance(trial, Kr=(2, 5), Jr=(4, 8))                    # noqa: F821
    Ss = [sqrt_psd(G) for G in Gs]                                                # noqa: F821
    rs = [rstar(P, rng.dirichlet(np.ones(K)) + 0.02, c) for _ in range(M)]        # noqa: F821
    R = [np.stack([r[k] for r in rs], axis=1) for k in range(K)]
    a = rng.uniform(0.5, 3.0, K)                                                  # noqa: F821
    n = np.ones(K) / a.sum()
    for it in range(20000):
        lam = W_reg(R, Ss, n, 1e-9)[1]
        q = np.array([np.sum((Ss[k] @ R[k] @ lam) ** 2) for k in range(K)])
        nn = np.sqrt(q / a) + 1e-300
        nn /= a @ nn
        done = np.max(np.abs(nn - n)) < 1e-14
        n = nn
        if done:
            break
    iters.append(it)
    lam = W_reg(R, Ss, n, 1e-9)[1]
    q = np.array([np.sum((Ss[k] @ R[k] @ lam) ** 2) for k in range(K)])
    right = float(np.sum(np.sqrt(a * q)) ** 2)                                    # cone objective at lam (B = 1)
    nsafe = np.maximum(n, 1e-12)
    gap_star = max(gap_star, abs(W_reg(R, Ss, nsafe / (a @ nsafe), 1e-9)[0] - right) / right)
    for _ in range(100):
        m_ = rng.dirichlet(np.ones(K) * rng.choice([0.3, 1.0, 5.0])) + 1e-4       # noqa: F821
        m_ /= a @ m_
        min_other = min(min_other, W_reg(R, Ss, m_, 1e-9)[0] / right)
out["D2c"] = dict(instances=40, max_rel_gap_W_at_nstar_vs_cone_value=float(gap_star), min_ratio_W_other_allocations_over_cone_value=float(min_other),
                  max_iterations=int(max(iters)))
print("D2(c) by block-coordinate descent on 40 instances (max %d sweeps): |W(n*) - (sum_k sqrt(a_k lam'G_k lam))^2| / value <= %.1e; "
      "min over 4000 other allocations of the same cost of W(n)/value = %.8f (>= 1 needed)" % (max(iters), gap_star, min_other))

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "recheck_d2_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
