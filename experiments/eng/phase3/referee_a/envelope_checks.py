"""Theorem M1 (a), (b) and Remarks 2-4 of MBAR_INTEGRATION.md: identities and enclosures.

Random search for violations on finite models (exact sums, no sampling):
  1. (a)  sum_j n_j E_{p_j}[W_k g] = N E_{p_k} g  and  W_k <= 1/s_k,
          also for sub-mixtures (Remark 2) and with unsampled states;
          and what happens if the proportions are NOT those of the draws in the sum.
  2. (b)  W_k = W0 * rho,  rho_lo <= rho <= rho_hi,  W0 rho_hi <= 1/s_k,
          with unbounded sides, zero densities, unsampled states.
  3. Remark 4: rho_hi/rho_lo <= exp(max b - min a).
  4. Remark 3 ("both rho_lo and rho_hi are close to one however wide the intervals are"
     where the target dominates): tested as stated.

Run: python envelope_checks.py     (a few seconds)
"""
from __future__ import annotations

import numpy as np

from common import dump_json, normalise

rng = np.random.default_rng(20261128)
OUT = {}


def random_model(K, M, zeros=True):
    q = rng.gamma(0.7, size=(K, M)) * rng.uniform(0.1, 10, size=(K, 1))
    if zeros:
        mask = rng.random((K, M)) < 0.2
        q = np.where(mask, 0.0, q)
    for j in range(K):                       # every state has some mass
        if q[j].sum() == 0:
            q[j, rng.integers(M)] = 1.0
    return q


def weights(q, s, f, k):
    """e^{f_k} q_k / sum_j s_j e^{f_j} q_j  (0 where q_k = 0)."""
    den = (s[:, None] * np.exp(f)[:, None] * q).sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(q[k] > 0, np.exp(f[k]) * q[k] / den, 0.0), den


# ---------------------------------------------------------------- 1. identity (a)
max_err_a = 0.0
max_err_sub = 0.0
viol_bound = 0
for trial in range(4000):
    K = int(rng.integers(1, 6))
    M = int(rng.integers(2, 9))
    q = random_model(K, M)
    p, Z, fstar = normalise(q)
    n = rng.integers(0, 12, size=K)
    k = int(rng.integers(K))
    n[k] = max(n[k], 1)
    N = n.sum()
    s = n / N
    W, den = weights(q, s, fstar, k)
    g = rng.normal(size=M) * 3
    lhs = sum(n[j] * np.sum(p[j] * W * g) for j in range(K))
    rhs = N * np.sum(p[k] * g)
    max_err_a = max(max_err_a, abs(lhs - rhs) / (1 + abs(rhs)))
    if np.any(W > 1 / s[k] * (1 + 1e-12)):
        viol_bound += 1
    # sub-mixture containing k
    J = [j for j in range(K) if (j == k or (rng.random() < 0.5 and n[j] > 0))]
    nJ = np.where(np.isin(np.arange(K), J), n, 0)
    sJ = nJ / nJ.sum()
    WJ, _ = weights(q, sJ, fstar, k)
    lhs = sum(nJ[j] * np.sum(p[j] * WJ * g) for j in range(K))
    rhs = nJ.sum() * np.sum(p[k] * g)
    max_err_sub = max(max_err_sub, abs(lhs - rhs) / (1 + abs(rhs)))
OUT["identity_a"] = dict(trials=4000, max_rel_error=max_err_a, max_rel_error_submixture=max_err_sub,
                         violations_of_W_le_1_over_sk=viol_bound)
print(f"1. identity (a): max relative error {max_err_a:.2e} (sub-mixtures {max_err_sub:.2e}); "
      f"W_k <= 1/s_k violated {viol_bound} times")

# what if the weights use proportions other than those of the draws in the sum
# (e.g. the proportions of the whole sample after a split that is not proportional)
q = np.array([[1.0, 1.0, 0.2], [0.05, 0.3, 1.0]])
p, Z, fstar = normalise(q)
n_val = np.array([10, 2])
s_val = n_val / n_val.sum()
s_all = np.array([0.5, 0.5])                # proportions of pilot + validation, say
g = np.array([-0.1, -0.1, 0.9])
k = 0
W_ok, _ = weights(q, s_val, fstar, k)
W_bad, _ = weights(q, s_all, fstar, k)
lhs_ok = sum(n_val[j] * np.sum(p[j] * W_ok * g) for j in range(2)) / n_val.sum()
lhs_bad = sum(n_val[j] * np.sum(p[j] * W_bad * g) for j in range(2)) / n_val.sum()
OUT["wrong_proportions"] = dict(E_pk_g=float(np.sum(p[0] * g)), with_validation_proportions=float(lhs_ok),
                                with_other_proportions=float(lhs_bad))
print(f"   proportions of the draws in the sum: pooled mean of W_k g = {lhs_ok:+.6f} = E_pk g = "
      f"{np.sum(p[0]*g):+.6f};  other proportions: {lhs_bad:+.6f}  (identity lost)")

# ---------------------------------------------------------------- 2./3. enclosure (b)
viol = dict(rho_identity=0.0, lo=0, hi=0, cap=0, ratio=0)
n_checked = 0
for trial in range(6000):
    K = int(rng.integers(1, 6))
    M = int(rng.integers(2, 9))
    q = random_model(K, M)
    p, Z, fstar = normalise(q)
    n = rng.integers(0, 12, size=K)
    k = int(rng.integers(K))
    n[k] = max(n[k], 1)
    s = n / n.sum()
    f0 = fstar + rng.normal(size=K) * rng.choice([0.1, 1.0, 5.0])
    h = fstar - f0
    hk = h - h[k]
    # intervals that contain h_j - h_k for the sampled j, some sides unbounded
    a = hk - rng.exponential(size=K) * rng.choice([0.01, 1.0, 5.0])
    b = hk + rng.exponential(size=K) * rng.choice([0.01, 1.0, 5.0])
    a = np.where(rng.random(K) < 0.15, -np.inf, a)
    b = np.where(rng.random(K) < 0.15, np.inf, b)
    a[k] = b[k] = 0.0
    # unsampled states: any garbage is allowed
    a = np.where(n == 0, rng.normal(size=K) * 50, a)
    b = np.where(n == 0, a - 1.0, b)
    W, den = weights(q, s, fstar, k)
    W0, den0 = weights(q, s, f0, k)
    sup = den0 > 0                           # points that can be sampled
    with np.errstate(divide="ignore", invalid="ignore"):
        omega = np.where(sup[None, :], s[:, None] * np.exp(f0)[:, None] * q / den0[None, :], 0.0)

    def wsum(e):
        """sum_j omega_j e_j with the convention 0 * inf = 0."""
        with np.errstate(invalid="ignore"):
            t = np.where(omega > 0, omega * e[:, None], 0.0)
        return t.sum(axis=0)

    with np.errstate(divide="ignore", over="ignore"):
        rho = 1.0 / wsum(np.exp(hk))
        rho_lo = 1.0 / wsum(np.exp(b))
        rho_hi = 1.0 / wsum(np.exp(a))
    pts = sup & (q[k] > 0)
    viol["rho_identity"] = max(viol["rho_identity"],
                               float(np.max(np.abs(W[pts] - W0[pts] * rho[pts]) / (1 + W[pts]), initial=0.0)))
    ok_pts = sup
    if np.any(rho_lo[ok_pts] > rho[ok_pts] * (1 + 1e-12)):
        viol["lo"] += 1
    if np.any(rho_hi[ok_pts] < rho[ok_pts] * (1 - 1e-12)):
        viol["hi"] += 1
    if np.any(W0[pts] * rho_hi[pts] > (1 / s[k]) * (1 + 1e-12)):
        viol["cap"] += 1
    samp = n > 0
    spread = np.max(b[samp]) - np.min(a[samp])
    if np.isfinite(spread):
        if np.any(rho_hi[ok_pts] / rho_lo[ok_pts] > np.exp(spread) * (1 + 1e-10)):
            viol["ratio"] += 1
    n_checked += 1
OUT["enclosure_b"] = dict(trials=n_checked, **viol)
print(f"2. enclosure (b), {n_checked} random models with zero densities, unbounded sides and "
      f"unsampled states:\n   max error of W_k = W0*rho: {viol['rho_identity']:.2e}; violations "
      f"rho_lo<=rho: {viol['lo']}, rho<=rho_hi: {viol['hi']}, W0*rho_hi<=1/s_k: {viol['cap']}, "
      f"Remark 4 ratio bound: {viol['ratio']}")

# ---------------------------------------------------------------- 4. Remark 3 as stated
rows = []
for omega_k in (0.9, 0.99, 0.999):
    for half in (0.3, 1.0, 5.0, 10.0):
        # two states, the other state has omega = 1 - omega_k, interval [-half, half]
        rho_lo = 1.0 / (omega_k + (1 - omega_k) * np.exp(half))
        rho_hi = 1.0 / (omega_k + (1 - omega_k) * np.exp(-half))
        rows.append(dict(omega_k=omega_k, half_width=half, rho_lo=rho_lo, rho_hi=rho_hi,
                         rho_hi_bound_1_over_omega_k=1 / omega_k))
OUT["remark3"] = rows
print("4. Remark 3 ('close to one however wide the intervals are' where omega_k ~ 1):")
print("   omega_k  half-width   rho_lo     rho_hi    (1/omega_k)")
for r in rows:
    print(f"   {r['omega_k']:.3f}    {r['half_width']:5.1f}     {r['rho_lo']:.5f}   {r['rho_hi']:.5f}   "
          f"{r['rho_hi_bound_1_over_omega_k']:.5f}")
print("   -> rho_hi <= 1/omega_k whatever the intervals (true); rho_lo -> 0 as the upper ends grow "
      "(the remark is false for rho_lo).")

dump_json("out/envelope_checks.json", OUT)
print("-> out/envelope_checks.json")
