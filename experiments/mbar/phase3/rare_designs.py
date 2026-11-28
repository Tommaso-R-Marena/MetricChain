"""Phase III: allocations for the rare-event certificate, computed from the true model (no simulation).

  RES  minimises the effective resistance R_c(s) of the contrast between the target and the window that
       carries most of its mass on the event (the half-width of the region scales like sqrt(R_c/N));
  VAR  minimises the asymptotic variance of the MBAR estimate of P_0(event) (target measure of Theorem A3).
Both are mixed 75/25 with the uniform allocation.  Writes results/rare_designs.json.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))
import rare_event as re_                              # noqa: E402
from d9mbar import population as pop                   # noqa: E402


def resistance(P, s, c):
    nu = pop.contrast_measure(P, c)
    return pop.variance(P, s, nu) + float(np.sum(c * c / s))


def res_design(P, c, iters=4000):
    K = len(c)
    s = np.full(K, 1.0 / K)
    for _ in range(iters):
        nu = pop.contrast_measure(P, c)
        g = pop.state_variances(P, s, nu) + c * c / s ** 2          # minus the gradient of R_c
        t = s * np.sqrt(np.maximum(g, 0))
        t /= t.sum()
        if np.max(np.abs(t - s)) < 1e-10:
            break
        s = np.maximum(t, 1e-9)
        s /= s.sum()
    return s


out = {}
for name in ("R10", "R14"):
    mod = re_.eng_model(name)
    P, K, A = mod["P"], mod["K"], mod["event"]
    mass = P[1:, A].sum(axis=1)
    jstar = 1 + int(np.argmax(mass))
    c = np.zeros(K); c[jstar], c[0] = 1.0, -1.0
    uni = np.full(K, 1.0 / K)
    s_res = res_design(P, c)
    nuA = pop.observable_measure(P, 0, A.astype(float))
    s_var, V_var, _ = pop.optimal_allocation(P, nuA, budget=1.0, kind="measure", iters=20000, tol=1e-9)
    mix = lambda s: 0.75 * s + 0.25 * uni                           # noqa: E731
    row = dict(p_event=mod["p_event"], window_with_most_mass_on_event=jstar, mass_of_windows_on_event=mass.tolist(),
               uniform=uni.tolist(), RES=mix(s_res).tolist(), VAR=mix(s_var).tolist(),
               RES_unmixed=s_res.tolist(), VAR_unmixed=s_var.tolist())
    for lab, s in (("uniform", uni), ("RES", mix(s_res)), ("VAR", mix(s_var))):
        row["resistance_" + lab] = resistance(P, s, c)
        row["rel_variance_logp_" + lab] = pop.variance(P, s, nuA) / mod["p_event"] ** 2
    row["predicted_halfwidth_factor_RES"] = float(np.sqrt(row["resistance_RES"] / row["resistance_uniform"]))
    row["predicted_halfwidth_factor_VAR"] = float(np.sqrt(row["resistance_VAR"] / row["resistance_uniform"]))
    out[name] = row
    print(name, "j* =", jstar, "| RES", np.round(mix(s_res), 3).tolist(), "| VAR", np.round(mix(s_var), 3).tolist())
    print("   resistance: uniform %.1f, RES %.1f, VAR %.1f -> predicted half-width factors %.3f, %.3f" % (
        row["resistance_uniform"], row["resistance_RES"], row["resistance_VAR"],
        row["predicted_halfwidth_factor_RES"], row["predicted_halfwidth_factor_VAR"]))
    print("   N * relative variance of the estimate of p: uniform %.1f, RES %.1f, VAR %.1f" % (
        row["rel_variance_logp_uniform"], row["rel_variance_logp_RES"], row["rel_variance_logp_VAR"]))
with open(os.path.join(HERE, "results", "rare_designs.json"), "w") as fh:
    json.dump(out, fh, indent=1)
