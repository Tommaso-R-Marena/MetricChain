"""Proposition M3 (section 6 of MBAR_INTEGRATION.md).

  1. (i)  Psi_k = Z_q E_q[(q_k/q) g] when q > 0 wherever q_k g != 0  (random finite models);
          and the correspondence with the extremal weight of Theorem 5.4 of the main note.
  2. (ii) validity: E prod = prod_j (1 - lam_j Psi_k/Z_j)^{n_j} <= 1 when Psi_k >= 0, and the
          EXACT rejection probability (enumeration) against delta.  Also what the support
          hypothesis is really needed for: a state that misses part of {g < 0} keeps the test
          valid; a state that misses part of {g > 0} breaks it.
  3. (ii) "linear in the allocation, hence never better than the best single state":
          exact for one product with fixed bets.  For the MEAN over several bets (the
          statistic of Theorem M1 / Theorem 5.1) the expected logarithm is not linear in the
          allocation; exhaustive search for an allocation that beats both single states.
  4. Consequence (a): "a window that only visits the event ... is best given the bet zero".

Run: python m3_checks.py      (about a minute)
"""
from __future__ import annotations

import itertools
import math
import time

import numpy as np

from common import compositions, dump_json, multinomial_pmf

rng = np.random.default_rng(20261128)
OUT = {}

# ------------------------------------------------------------------ 1
max_err = 0.0
for trial in range(3000):
    M = int(rng.integers(2, 9))
    qk = rng.gamma(0.8, size=M) * (rng.random(M) > 0.2)
    if qk.sum() == 0:
        qk[0] = 1.0
    lam = rng.uniform(0, 1, size=M)
    ups = lam + rng.exponential(size=M)
    s = rng.normal(size=M)
    g = ups * np.maximum(s, 0) - lam * np.maximum(-s, 0)
    psi = np.sum(qk * g)
    q = rng.gamma(0.8, size=M)
    q = np.where(qk * g != 0, np.maximum(q, 1e-3), q * (rng.random(M) > 0.5))
    Zq = q.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        Y = np.where(q > 0, qk * g / np.where(q > 0, q, 1.0), 0.0)
    val = Zq * np.sum((q / Zq) * Y)
    max_err = max(max_err, abs(val - psi) / (1 + abs(psi)))
# Theorem 5.4: q = extremal weight at a pilot level tau0, tested function psi~_tau
M = 6
qk = rng.gamma(1.0, size=M)
lam = rng.uniform(0.2, 1, size=M)
ups = lam + rng.exponential(size=M)
f = rng.normal(size=M)
tau0, tau = 0.1, 0.45
s0, s1 = f - tau0, f - tau
omega0 = np.where(s0 > 0, ups * qk, lam * qk)
g = ups * np.maximum(s1, 0) - lam * np.maximum(-s1, 0)
Y = qk * g / omega0
psitilde = np.where((s1 > 0) | (s0 <= 0), s1, (lam / ups) * s1)
err54 = float(np.max(np.abs(Y - psitilde)))
OUT["identity_i"] = dict(trials=3000, max_rel_error=max_err, theorem54_max_abs_diff=err54)
print(f"1. (i): max relative error {max_err:.2e}; with q = extremal weight, (q_k/q) g equals the "
      f"tested function of Theorem 5.4 to {err54:.1e}")


# ------------------------------------------------------------------ 2
def product_test_exact(qk, g, qs, n, lams, delta):
    """Exact E prod and P(prod >= 1/delta) for prod_j prod_{n in j} (1 - lam_j Y_j(x_n)),
    Y_j = (q_k/q_j) g on {q_j > 0}."""
    M = len(qk)
    tot_log = None
    probs = None
    Eprod = 1.0
    for qj, nj, lj in zip(qs, n, lams):
        pj = qj / qj.sum()
        with np.errstate(divide="ignore", invalid="ignore"):
            Y = np.where(qj > 0, qk * g / np.where(qj > 0, qj, 1.0), 0.0)
        fac = 1 - lj * Y
        assert np.all(fac[qj > 0] > 0)
        Eprod *= float(np.sum(pj * fac)) ** nj
        c = compositions(nj, M)
        pm = multinomial_pmf(c, pj)
        with np.errstate(divide="ignore"):
            lg = np.where(c > 0, c * np.log(np.where(qj > 0, fac, 1.0))[None, :], 0.0).sum(axis=1)
        if tot_log is None:
            tot_log, probs = lg, pm
        else:
            tot_log = (tot_log[:, None] + lg[None, :]).ravel()
            probs = (probs[:, None] * pm[None, :]).ravel()
    rej = float(probs[tot_log >= math.log(1 / delta) - 1e-13].sum())
    return Eprod, rej


worst_valid = 0.0
n_null = 0
for trial in range(600):
    M = 3
    qk = rng.gamma(1.0, size=M) + 0.05
    f = np.array([0.0, 0.0, 1.0])
    lam = np.ones(M)
    ups = np.ones(M) * rng.choice([1.0, 3.0])
    # tau at or below the root: Psi_k >= 0
    root = np.sum(ups * qk * f) / (np.sum(ups * qk * f) + np.sum(lam * qk * (1 - f)))
    tau = root * rng.choice([1.0, 0.9, 0.5])
    s = f - tau
    g = ups * np.maximum(s, 0) - lam * np.maximum(-s, 0)
    psi = np.sum(qk * g)
    assert psi >= -1e-12
    qs = [rng.gamma(1.0, size=M) + 0.02 for _ in range(2)]
    lams = []
    for qj in qs:
        Bj = np.max(qk * g / qj)
        lams.append(rng.uniform(0.3, 0.999) / Bj)
    n = [int(rng.integers(1, 9)), int(rng.integers(1, 9))]
    delta = float(rng.choice([0.05, 0.2, 0.5]))
    Eprod, rej = product_test_exact(qk, g, qs, n, lams, delta)
    assert Eprod <= 1 + 1e-12
    worst_valid = max(worst_valid, rej / delta)
    n_null += 1
OUT["validity_ii"] = dict(null_cases=n_null, largest_rejection_over_delta=worst_valid)
print(f"2. (ii) validity: {n_null} random null cases (Psi_k >= 0), exact: E prod <= 1 in all; "
      f"largest P(reject)/delta = {worst_valid:.4f}")

# support: state misses part of {g<0}: still valid.  state misses part of {g>0}: invalid.
qk = np.array([0.6, 0.3, 0.1])
f = np.array([0.0, 0.0, 1.0])
tau = 0.1                                   # the root: Psi_k = 0 at Gamma = 1
g = f - tau
q_miss_neg = np.array([0.0, 1.0, 1.0])      # q_j = 0 on a point with g < 0
q_miss_pos = np.array([1.0, 1.0, 0.0])      # q_j = 0 on the point with g > 0
res_support = {}
for name, qj in (("misses_part_of_negative_side", q_miss_neg), ("misses_positive_side", q_miss_pos)):
    with np.errstate(divide="ignore", invalid="ignore"):
        Y = np.where(qj > 0, qk * g / np.where(qj > 0, qj, 1.0), 0.0)
    Bj = max(np.max(Y), 1e-9)
    lj = 0.9 / Bj if np.max(Y) > 0 else 100.0     # Y <= 0 everywhere: any bet passes "lam < 1/B"
    nj = 12
    Eprod, rej = product_test_exact(qk, g, [qj], [nj], [lj], 0.05)
    res_support[name] = dict(E_prod=Eprod, p_reject=rej, delta=0.05, bet=lj)
    print(f"   state that {name.replace('_', ' ')}: E prod = {Eprod:.4g}, exact P(reject) = {rej:.4f} "
          f"(delta = 0.05)")
OUT["support_hypothesis"] = res_support


# ------------------------------------------------------------------ 3
def expected_log(qk, g, qs, alloc, bets):
    """E ln mean_r prod_j prod_n (1 - bets[r][j] Y_j(x_n)), exact by enumeration."""
    M = len(qk)
    logs = None            # (outcomes, R)
    probs = None
    for j, (qj, nj) in enumerate(zip(qs, alloc)):
        if nj == 0:
            continue
        pj = qj / qj.sum()
        Y = qk * g / qj
        c = compositions(nj, M)
        pm = multinomial_pmf(c, pj)
        lg = np.stack([c @ np.log(1 - b[j] * Y) for b in bets], axis=1)   # (C, R)
        if logs is None:
            logs, probs = lg, pm
        else:
            logs = (logs[:, None, :] + lg[None, :, :]).reshape(-1, len(bets))
            probs = (probs[:, None] * pm[None, :]).ravel()
    mx = logs.max(axis=1)
    val = mx + np.log(np.mean(np.exp(logs - mx[:, None]), axis=1))
    return float(probs @ val)


best = dict(gain=-np.inf)
best_geo = dict(gain=-np.inf)
lin_err = 0.0
trials = 0
for _trial in range(6000):
    trials += 1
    M = 3
    qk = rng.dirichlet(np.ones(M))
    f = np.array([0.0, 0.0, 1.0])
    root = qk[2]
    tau = root * rng.uniform(1.05, 3.0)      # alternative: Psi_k < 0, the test should fire
    if tau >= 0.9:
        continue
    g = f - tau
    qs = [rng.dirichlet(np.ones(M) * rng.choice([0.5, 1.0, 3.0])) + 0.01 for _ in range(2)]
    Bs = [np.max(qk * g / qj) for qj in qs]
    N = int(rng.integers(2, 7))
    # (a) an arbitrary fixed menu of R joint bets
    R = int(rng.integers(2, 4))
    bets = [[rng.uniform(0.0, 0.99) / Bs[0], rng.uniform(0.0, 0.99) / Bs[1]] for _ in range(R)]
    vals = [expected_log(qk, g, qs, (a, N - a), bets) for a in range(N + 1)]
    gain = max(vals[1:-1]) - max(vals[0], vals[-1])
    if gain > best["gain"]:
        best = dict(gain=gain, values_by_allocation=vals, N=N, qk=qk.tolist(), tau=tau,
                    q_states=[q.tolist() for q in qs], bets=bets, caps=[1 / b for b in Bs])
    # (b) the usual geometric menu, the same fractions of the cap for both states
    geo = [[0.9 * 2.0 ** (-r) / Bs[0], 0.9 * 2.0 ** (-r) / Bs[1]] for r in range(4)]
    vg = [expected_log(qk, g, qs, (a, N - a), geo) for a in range(N + 1)]
    gg = max(vg[1:-1]) - max(vg[0], vg[-1])
    if gg > best_geo["gain"]:
        best_geo = dict(gain=gg, values_by_allocation=vg, N=N, qk=qk.tolist(), tau=tau,
                        q_states=[q.tolist() for q in qs], bets=geo)
    # linearity for one product (R = 1)
    v1 = [expected_log(qk, g, qs, (a, N - a), bets[:1]) for a in range(N + 1)]
    lin = [v1[0] + (v1[-1] - v1[0]) * a / N for a in range(N + 1)]
    lin_err = max(lin_err, float(np.max(np.abs(np.array(v1) - np.array(lin)))))
OUT["allocation"] = dict(trials=trials, single_product_max_deviation_from_linearity=lin_err,
                         arbitrary_menu_best_gain_over_best_single_state=best,
                         geometric_menu_best_gain_over_best_single_state=best_geo)
print(f"3. (ii) allocation: one product with fixed bets is linear in the allocation to {lin_err:.1e} "
      f"({trials} random cases).")
for label, bb in (("arbitrary fixed menu of 2-3 joint bets", best),
                  ("geometric menu 0.9*2^-r/B_j, r=0..3, both states", best_geo)):
    print(f"   mean over bets, {label}: largest [best mixed allocation] - [best single state]"
          f" of E ln wealth = {bb['gain']:+.5f}")
    if bb["gain"] > 1e-9:
        print("     allocation n_A -> E ln wealth: " +
              ", ".join(f"{a}:{v:+.5f}" for a, v in enumerate(bb["values_by_allocation"])))

# ------------------------------------------------------------------ 4
# A window that satisfies (i) (full support) but puts almost all its mass on the event.
qk = np.array([0.70, 0.29, 0.01])
f = np.array([0.0, 0.0, 1.0])
tau = 0.03                                   # above the root 0.01: Psi_k < 0
g = f - tau
qwin = np.array([0.01, 0.04, 0.95])
pw = qwin / qwin.sum()
Y = qk * g / qwin
Bw = Y.max()
lam_grid = np.linspace(0, 0.999 / Bw, 4001)
G = np.array([np.sum(pw * np.log(1 - l * Y)) for l in lam_grid])
i = int(np.argmax(G))
Gk = np.array([np.sum(qk * np.log(1 - l * g)) for l in np.linspace(0, 0.999 / g.max(), 4001)])
OUT["window_on_event"] = dict(slope_at_zero=float(-np.sum(pw * Y)), best_bet=float(lam_grid[i]),
                              best_growth_per_draw=float(G[i]), target_state_best_growth_per_draw=float(Gk.max()),
                              fraction_of_factors_below_one=float(pw[Y > 0].sum()))
print(f"4. window with full support and {pw[2]:.2f} of its mass on the event: G'(0) = -E Y = "
      f"{-np.sum(pw*Y):+.4f} > 0, best bet {lam_grid[i]:.4f} (not zero), growth/draw {G[i]:.2e} "
      f"(target state: {Gk.max():.2e}); {pw[Y > 0].sum():.0%} of its factors are below one")

dump_json("out/m3_checks.json", OUT)
print("-> out/m3_checks.json")
