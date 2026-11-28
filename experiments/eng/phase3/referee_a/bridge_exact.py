"""Section 3.1 of MBAR_INTEGRATION.md: bridge intervals, closure along paths, levels.

  1. bridge identity  E_i[w_j]/E_j[w_i] = e^{a_j - a_i} Z_j/Z_i  on random finite models;
  2. the Chernoff-Hoeffding interval {mu : n kl(y||mu) <= t}: EXACT miss probability for
     Bernoulli and for non-Bernoulli [0,1]-valued draws against 2 e^{-t};
  3. EXACT probability (enumeration of all three samples) that some bridge interval of a
     three-state model fails with t = ln(4|E|/alpha_f), and that some interval of the
     shortest-path closure fails; the closure never fails when the edges hold;
  4. the vector a taken from the SAME draws (fitted free energies): exact miss probability.

Run: python -u bridge_exact.py     (under a minute)
"""
from __future__ import annotations

import itertools
import math

import numpy as np
from scipy.stats import binom

from common import (compositions, dump_json, kl_bern, kl_interval, log_sq, mle_batch,
                    multinomial_pmf, normalise)

rng = np.random.default_rng(20261128)
OUT = {}

# ------------------------------------------------------------------ 1
max_err = 0.0
for trial in range(2000):
    K = int(rng.integers(2, 6))
    M = int(rng.integers(2, 9))
    q = rng.gamma(0.8, size=(K, M)) * rng.uniform(0.1, 10, size=(K, 1))
    q = np.where(rng.random((K, M)) < 0.15, 0.0, q)
    q[:, 0] = np.maximum(q[:, 0], 0.1)                  # a common point: every pair overlaps
    p, Z, fstar = normalise(q)
    a = rng.normal(size=K) * 3
    den = (np.exp(a)[:, None] * q).sum(axis=0)
    w = np.exp(a)[:, None] * q / np.where(den > 0, den, 1.0)[None, :]
    for i, j in itertools.combinations(range(K), 2):
        lhs = np.sum(p[i] * w[j]) / np.sum(p[j] * w[i])
        rhs = math.exp(a[j] - a[i]) * Z[j] / Z[i]
        max_err = max(max_err, abs(lhs / rhs - 1))
OUT["bridge_identity_max_rel_error"] = max_err
print(f"1. bridge identity: max relative error {max_err:.2e} over 2000 random models (all pairs)")

# ------------------------------------------------------------------ 2
worst = 0.0
rows = []
for n in (5, 20, 60):
    for mu in (0.02, 0.2, 0.5, 0.9):
        for t in (0.7, 1.5, 3.0, 5.0):
            k = np.arange(n + 1)
            y = k / n
            miss = n * kl_bern(y, np.full_like(y, mu)) > t
            pm = float(binom.pmf(k, n, mu)[miss].sum())
            worst = max(worst, pm / (2 * math.exp(-t)))
            rows.append(dict(n=n, mu=mu, t=t, p_miss=pm, bound=2 * math.exp(-t)))
            assert pm <= 2 * math.exp(-t) + 1e-15
# non-Bernoulli: values in {0, 0.3, 1}
vals = np.array([0.0, 0.3, 1.0])
for probs in ([0.5, 0.4, 0.1], [0.1, 0.8, 0.1], [0.05, 0.05, 0.9]):
    probs = np.array(probs)
    mu = float(vals @ probs)
    for n in (8, 30):
        comp = compositions(n, 3)
        pm_all = multinomial_pmf(comp, probs)
        y = comp @ vals / n
        for t in (0.7, 1.5, 3.0):
            lo, hi = kl_interval(y, n, t)
            miss = (mu < lo) | (mu > hi)
            pm = float(pm_all[miss].sum())
            worst = max(worst, pm / (2 * math.exp(-t)))
            assert pm <= 2 * math.exp(-t) + 1e-15
OUT["chernoff_interval"] = dict(worst_ratio_to_2exp_minus_t=worst, bernoulli_rows=rows)
print(f"2. Chernoff-Hoeffding interval: exact miss probability <= 2 e^-t in all cases; "
      f"largest ratio {worst:.3f}")


# ------------------------------------------------------------------ 3
def bridge_three_states(q, n, a, alpha_f):
    K, M = q.shape
    assert K == 3
    p, Z, fstar = normalise(q)
    den = (np.exp(a)[:, None] * q).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = np.where(den[None, :] > 0, np.exp(a)[:, None] * q / den[None, :], 0.0)
    comps = [compositions(n[j], M) for j in range(K)]
    pm = [multinomial_pmf(comps[j], p[j]) for j in range(K)]
    pairs = list(itertools.combinations(range(K), 2))
    t = math.log(4 * len(pairs) / alpha_f)
    lo = {}
    hi = {}
    for i in range(K):
        for j in range(K):
            if i != j:
                y = comps[i] @ w[j] / n[i]            # average of w_j over the draws of state i
                lo[i, j], hi[i, j] = kl_interval(y, n[i], t)
    shape = tuple(len(c) for c in comps)

    def expand(arr, i):
        sh = [1, 1, 1]
        sh[i] = shape[i]
        return arr.reshape(sh)

    # D_ij = ln(Z_j/Z_i) in [Lo_ij, Up_ij]
    Up = {}
    Lo = {}
    with np.errstate(divide="ignore"):
        for i, j in itertools.permutations(range(K), 2):
            Up[i, j] = np.broadcast_to(expand(np.log(hi[i, j]), i) - expand(np.log(lo[j, i]), j)
                                       - (a[j] - a[i]), shape)
            Lo[i, j] = np.broadcast_to(expand(np.log(lo[i, j]), i) - expand(np.log(hi[j, i]), j)
                                       - (a[j] - a[i]), shape)
    truth = {(i, j): math.log(Z[j] / Z[i]) for i, j in itertools.permutations(range(K), 2)}
    prob = expand(pm[0], 0) * expand(pm[1], 1) * expand(pm[2], 2)
    edge_ok = np.ones(shape, dtype=bool)
    per_pair = {}
    for i, j in pairs:
        ok = (Lo[i, j] <= truth[i, j]) & (truth[i, j] <= Up[i, j])
        per_pair[f"{i}-{j}"] = float(prob[~ok].sum())
        edge_ok &= ok
    # shortest-path closure of the upper bounds (three nodes: one intermediate node)
    Upc = {}
    for i, j in itertools.permutations(range(K), 2):
        l = 3 - i - j
        Upc[i, j] = np.minimum(Up[i, j], Up[i, l] + Up[l, j])
    closed_ok = np.ones(shape, dtype=bool)
    width_direct = []
    width_closed = []
    for i, j in pairs:
        lo_c = -Upc[j, i]
        closed_ok &= (lo_c <= truth[i, j] + 1e-12) & (truth[i, j] <= Upc[i, j] + 1e-12)
        with np.errstate(invalid="ignore"):
            wd = Up[i, j] - Lo[i, j]
            wc = Upc[i, j] + Upc[j, i]
        fin = np.isfinite(wd) & np.isfinite(wc)
        width_direct.append(float((prob[fin] * wd[fin]).sum() / prob[fin].sum()))
        width_closed.append(float((prob[fin] * wc[fin]).sum() / prob[fin].sum()))
    return dict(alpha_f=alpha_f, t=t, p_some_edge_fails=float(prob[~edge_ok].sum()),
                p_some_closed_interval_fails=float(prob[~closed_ok].sum()),
                closure_fails_while_edges_hold=float(prob[edge_ok & ~closed_ok].sum()),
                per_pair_failure=per_pair, mean_width_direct=width_direct, mean_width_closed=width_closed)


print("3. three states, all three pairs, closure along paths (exact)")
res3 = []
models3 = {
    "ladder_strong": np.array([[1.0, 0.6, 0.15], [0.5, 1.5, 0.5], [0.3, 1.2, 3.0]]),
    "ladder_weak": np.array([[1.0, 0.15, 0.01], [0.2, 2.0, 0.2], [0.03, 0.4, 3.0]]),
    "with_zero_density": np.array([[1.0, 0.5, 0.0], [0.5, 1.5, 0.5], [0.0, 1.2, 3.0]]),
}
for name, q in models3.items():
    p, Z, fstar = normalise(q)
    for aname, a in (("a = truth", fstar.copy()), ("a = truth + (0, 1, -2)", fstar + np.array([0.0, 1.0, -2.0]))):
        for alpha_f in (0.05, 0.3, 0.9):
            r = bridge_three_states(q, [7, 7, 7], a, alpha_f)
            r.update(model=name, a=aname)
            res3.append(r)
            assert r["p_some_edge_fails"] <= alpha_f + 1e-12
            assert r["closure_fails_while_edges_hold"] == 0.0
    r = res3[-2]
    print(f"   {name:18s} (a off the truth, alpha_f=0.3): P(some edge fails) = {r['p_some_edge_fails']:.5f}, "
          f"P(some closed interval fails) = {r['p_some_closed_interval_fails']:.5f}")
worst3 = max(r["p_some_edge_fails"] / r["alpha_f"] for r in res3)
print(f"   {len(res3)} cases: P(some edge fails) <= alpha_f in all (largest ratio {worst3:.4f}); "
      "closure never fails when the edges hold")
OUT["three_state_bridge"] = dict(cases=res3, largest_ratio=worst3)

# ------------------------------------------------------------------ 4
print("4. two states, the vector a fitted on the SAME draws (exact)")


def bridge_two_states_fitted(q, n, alpha_f, fitted=True, a_fixed=None):
    K, M = q.shape
    p, Z, fstar = normalise(q)
    comps = [compositions(n[j], M) for j in range(K)]
    pm = [multinomial_pmf(comps[j], p[j]) for j in range(K)]
    c0 = np.repeat(comps[0], len(comps[1]), axis=0)
    c1 = np.tile(comps[1], (len(comps[0]), 1))
    prob = np.repeat(pm[0], len(comps[1])) * np.tile(pm[1], len(comps[0]))
    s = np.asarray(n) / sum(n)
    if fitted:
        _, fhat = mle_batch(c0 + c1, log_sq(q, s), s)   # fitted free energies of the same draws
        a = fhat
    else:
        a = np.broadcast_to(np.asarray(a_fixed, float), (len(prob), K))
    den = (np.exp(a)[:, :, None] * q[None, :, :]).sum(axis=1)          # (n_out, M)
    w = np.exp(a)[:, :, None] * q[None, :, :] / den[:, None, :]        # (n_out, K, M)
    y01 = np.einsum("om,om->o", c0.astype(float), w[:, 1, :]) / n[0]
    y10 = np.einsum("om,om->o", c1.astype(float), w[:, 0, :]) / n[1]
    t = math.log(4 / alpha_f)
    lo01, hi01 = kl_interval(y01, n[0], t)
    lo10, hi10 = kl_interval(y10, n[1], t)
    with np.errstate(divide="ignore"):
        up = np.log(hi01) - np.log(lo10) - (a[:, 1] - a[:, 0])
        low = np.log(lo01) - np.log(hi10) - (a[:, 1] - a[:, 0])
    truth = math.log(Z[1] / Z[0])
    miss = (truth < low) | (truth > up)
    return float(prob[miss].sum())


res4 = []
for name, q in {"strong_overlap": np.array([[1.0, 0.6, 0.15], [0.3, 1.2, 3.0]]),
                "weak_overlap": np.array([[1.0, 0.1, 0.01], [0.02, 0.3, 3.0]])}.items():
    p, Z, fstar = normalise(q)
    for alpha_f in (0.05, 0.3, 0.9):
        pf = bridge_two_states_fitted(q, [14, 14], alpha_f, fitted=True)
        px = bridge_two_states_fitted(q, [14, 14], alpha_f, fitted=False, a_fixed=fstar + np.array([0.0, 1.0]))
        res4.append(dict(model=name, alpha_f=alpha_f, p_miss_fitted_a=pf, p_miss_fixed_a=px))
        print(f"   {name:15s} alpha_f={alpha_f}: fitted a (same draws): P(miss) = {pf:.5f};  "
              f"fixed a: {px:.5f}")
OUT["fitted_vector_same_draws"] = res4

dump_json("out/bridge_exact.json", OUT)
print("-> out/bridge_exact.json")
