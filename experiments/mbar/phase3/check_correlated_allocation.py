"""Division 9, Phase III -- exact checks of the statements on allocation under correlated sampling
(docs/mbar/phase3/MATHEMATICS_PHASE3.md, part D).  Finite supports, reversible chains given by their
transition matrices; every quantity is exact linear algebra (no simulation).

  D1  weighted MBAR with fixed weights w: variance J(n, w) = sum_k Gamma_k(r*_k(w)) / n_k; convex in n
      for fixed w; raw MBAR is J(n, n) and is not convex (foundations division's instance).
  D2  combination of a fixed family of weighted estimators: W(n) = min_{1.lambda = 1} lambda' Sigma(n)
      lambda is convex in n, below every member, above the bound W_c(n) of the linear class.
  D3  budget identity: min_{a.n = B} W(n) = (1/B) min_lambda ( sum_k sqrt(a_k lambda' G_k lambda) )^2.
  D4  misestimated scalar inefficiencies: J(n, n/gtilde) <= (kappa_max/kappa_min) V_c(n/g), kappa = g/gtilde;
      convex iff kappa is constant (violations found otherwise).
  D5  thinning lazy chains by their inefficiency leaves a residual inefficiency in [1, coth 1].
  D6  how much is lost: raw, own-energy weights, a small family, against the bound W_c.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import chains as ch                                    # noqa: E402
from d9mbar import population as pop                   # noqa: E402

rng = np.random.default_rng(20261129)
report = {}


# ---- helpers (longrun_form, mbar_r, w_opt as in bench/check_lower_bounds_and_chains.py of Phase II)
def random_model(K, J):
    P = rng.dirichlet(np.ones(J) * rng.uniform(0.5, 2.0), size=K)
    c = rng.normal(size=K)
    return P, c - c.mean()


def reversible_chain(p, mix):
    J = len(p)
    S = rng.random((J, J))
    S = (S + S.T) / 2
    np.fill_diagonal(S, 0)
    S /= S.sum(axis=1).max() * 1.0001
    T = S * np.minimum(1.0, p[None, :] / p[:, None]) * mix
    np.fill_diagonal(T, 0)
    np.fill_diagonal(T, 1 - T.sum(axis=1))
    return T


def longrun_form(p, T):
    J = len(p)
    Pi = np.outer(np.ones(J), p)
    Zf = np.linalg.inv(np.eye(J) - T + Pi)
    C = np.eye(J) - Pi
    G = C.T @ np.diag(p) @ (2 * Zf - np.eye(J)) @ C
    return (G + G.T) / 2


def rstar(P, w, c):
    nu = pop.contrast_measure(P, c)
    V, h, _ = pop.solve_dual(P, np.asarray(w, float), nu)
    mu = P @ h
    return w[:, None] * (mu[:, None] - h[None, :]), V, h


def J_var(P, n, w, c, Gs):
    r, _, _ = rstar(P, w, c)
    return float(sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(len(n))))


def w_bound(P, n, c, Gs):
    K, J = P.shape
    m = K * J
    Hm = np.zeros((m, m))
    for k in range(K):
        Hm[k * J:(k + 1) * J, k * J:(k + 1) * J] = Gs[k] / n[k]
    A = np.zeros((K + J, m))
    for k in range(K):
        A[k, k * J:(k + 1) * J] = P[k]
        A[K + np.arange(J), k * J + np.arange(J)] = P[k]
    b = np.concatenate([np.zeros(K), -(c @ P)])
    KKT = np.block([[2 * Hm, A.T], [A, np.zeros((K + J, K + J))]])
    sol = np.linalg.lstsq(KKT, np.concatenate([np.zeros(m), b]), rcond=None)[0]
    r = sol[:m]
    assert np.max(np.abs(A @ r - b)) < 1e-6
    return float(r @ Hm @ r)


def family_G(P, ws, c, Gs):
    rs = [rstar(P, w, c)[0] for w in ws]
    return [np.array([[rs[a][k] @ Gs[k] @ rs[b][k] for b in range(len(ws))] for a in range(len(ws))]) for k in range(P.shape[0])]


def blue(Sig):
    M = Sig.shape[0]
    KKT = np.block([[2 * Sig, np.ones((M, 1))], [np.ones((1, M)), np.zeros((1, 1))]])
    lam = np.linalg.lstsq(KKT, np.concatenate([np.zeros(M), [1.0]]), rcond=None)[0][:M]
    return lam, float(lam @ Sig @ lam)


def W_family(Gk, n):
    return blue(sum(Gk[k] / n[k] for k in range(len(n))))[1]


# ---------------------------------------------------------------- D1, D2, D6 on random instances
d1, d2c, d2a, d2b = 0.0, -np.inf, np.inf, np.inf
loss_raw, loss_own, loss_fam = [], [], []
spanning = 0
for trial in range(200):
    K, J = int(rng.integers(2, 5)), int(rng.integers(4, 9))
    P, c = random_model(K, J)
    mixes = rng.uniform(0.02, 1.0, K)
    Ts = [reversible_chain(P[k], mixes[k]) for k in range(K)]
    Gs = [longrun_form(P[k], Ts[k]) for k in range(K)]
    n1, n2 = rng.dirichlet(np.ones(K)) + 0.02, rng.dirichlet(np.ones(K)) + 0.02
    al = rng.uniform(0.1, 0.9)
    nm = al * n1 + (1 - al) * n2
    w = rng.dirichlet(np.ones(K)) + 0.02
    # D1: convexity in n for a fixed w
    d1 = max(d1, (J_var(P, nm, w, c, Gs) - al * J_var(P, n1, w, c, Gs) - (1 - al) * J_var(P, n2, w, c, Gs)) / J_var(P, nm, w, c, Gs))
    # D2: family = uniform weights, three random ones, and weights n1/g with g the own-energy inefficiency
    g_own = np.array([ch.inefficiency(Ts[k], P[k], -np.log(P[k])) for k in range(K)])
    ws = [np.full(K, 1.0 / K)] + [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(3)] + [n1 / g_own / np.sum(n1 / g_own)]
    Gk = family_G(P, ws, c, Gs)
    Wm, W1, W2 = W_family(Gk, nm), W_family(Gk, n1), W_family(Gk, n2)
    d2c = max(d2c, (Wm - al * W1 - (1 - al) * W2) / Wm)
    members = [J_var(P, n1, wv, c, Gs) for wv in ws]
    lb = w_bound(P, n1, c, Gs)
    d2a = min(d2a, min(members) / W1)                       # >= 1: the combination is below every member
    d2b = min(d2b, W1 / lb)                                 # >= 1: above the bound of the linear class
    loss_raw.append(J_var(P, n1, n1, c, Gs) / lb)
    loss_own.append(members[-1] / lb)
    # a family of M members spans the whole affine set when M - 1 >= (K-1)(J-1); the combination then
    # equals the bound trivially (pointed out by the referee): such instances are left out of this row
    if (K - 1) * (J - 1) > len(ws) - 1:
        loss_fam.append(W1 / lb)
    else:
        spanning += 1
report["D1"] = dict(max_relative_convexity_defect_fixed_weights=float(d1))
report["D2"] = dict(max_relative_convexity_defect_of_combination=float(d2c), min_member_over_combination=float(d2a),
                    min_combination_over_linear_bound=float(d2b))
q = lambda v: [float(np.median(v)), float(np.quantile(v, 0.9)), float(np.max(v))]      # noqa: E731
report["D6_random"] = dict(raw_over_bound=q(loss_raw), own_energy_weights_over_bound=q(loss_own), family_of_5_over_bound=q(loss_fam),
                           instances=len(loss_raw), instances_where_the_family_spans_the_affine_set=spanning,
                           note="at a random allocation; the family row leaves out the spanning instances")
print("D1 fixed weights: largest relative convexity defect in n: %.1e (must be <= 0 up to rounding)" % d1)
print("D2 combination: largest convexity defect %.1e; min(member)/combination >= %.6f; combination/bound >= %.6f" % (d2c, d2a, d2b))
print("D6 random reversible chains: variance / bound of the linear class (median, 90%%, max): raw %s | own-energy weights %s | family of five %s"
      % tuple(np.round(q(v), 3).tolist() for v in (loss_raw, loss_own, loss_fam)))
assert d1 < 1e-9 and d2c < 1e-8 and d2a > 1 - 1e-8 and d2b > 1 - 1e-6

# ---------------------------------------------------------------- the foundations division's instance
P = np.array([[0.0344, 0.8010, 0.1182, 0.0463], [0.4817, 0.3260, 0.1709, 0.0215], [0.2941, 0.0319, 0.2172, 0.4568]])
P /= P.sum(axis=1, keepdims=True)
C = np.array([1.706, 135.105, 1.053])
c = np.array([-1.0, 1.0, 0.0])
s, t = np.array([0.2047, 0.0295, 0.7658]), np.array([0.2387, 0.6463, 0.1149])
Gs = [longrun_form(P[k], ch.lazy_kernel(P[k], (C[k] - 1) / (C[k] + 1))) for k in range(3)]
raw = [J_var(P, v, v, c, Gs) for v in (s, (s + t) / 2, t)]
wfix = s / C
fixed = [J_var(P, v, wfix / wfix.sum(), c, Gs) for v in (s, (s + t) / 2, t)]
ideal = [J_var(P, v, v / C, c, Gs) for v in (s, (s + t) / 2, t)]
report["foundations_instance"] = dict(raw=raw, fixed_weights_s_over_C=fixed, ideal_weights=ideal)
print("foundations instance at s, mid, t: raw MBAR %s (not quasi-convex) | ONE fixed weight vector s/C %s (convex in n) | weights n/C %s"
      % tuple(np.round(v, 2).tolist() for v in (raw, fixed, ideal)))
assert raw[1] > max(raw[0], raw[2]) and fixed[1] <= 0.5 * (fixed[0] + fixed[2]) + 1e-9

# ---------------------------------------------------------------- D3 budget identity
import cvxpy as cp                                     # noqa: E402
worst, worst_lower = 0.0, np.inf
for trial in range(40):
    K, J = int(rng.integers(2, 5)), int(rng.integers(4, 8))
    P, c = random_model(K, J)
    Ts = [reversible_chain(P[k], m) for k, m in enumerate(rng.uniform(0.05, 1.0, K))]
    Gs = [longrun_form(P[k], Ts[k]) for k in range(K)]
    ws = [np.full(K, 1.0 / K)] + [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(3)]
    Gk = family_G(P, ws, c, Gs)
    a = rng.uniform(0.5, 3.0, K)
    B, M = 1.0, len(ws)
    scale = max(np.trace(G) for G in Gk)
    roots = []
    for G in Gk:                                          # G_k = R_k' R_k
        ev, U = np.linalg.eigh((G + G.T) / 2 / scale)
        roots.append((U * np.sqrt(np.maximum(ev, 0))).T)
    lam = cp.Variable(M)
    prob = cp.Problem(cp.Minimize(sum(np.sqrt(a[k]) * cp.norm(roots[k] @ lam, 2) for k in range(K))), [cp.sum(lam) == 1])
    prob.solve(solver=cp.CLARABEL)
    right = prob.value ** 2 * scale / B                   # (1/B) (sum_k sqrt(a_k lambda' G_k lambda))^2
    qk = np.array([max(lam.value @ Gk[k] @ lam.value, 0.0) for k in range(K)])
    n_star = np.sqrt(qk / a) + 1e-12
    n_star *= B / (a @ n_star)
    left = W_family(Gk, n_star)                           # the combination re-optimised at the allocation n*
    worst = max(worst, abs(left - right) / right)
    for _ in range(20):                                   # no allocation of the same cost does better
        n = rng.dirichlet(np.ones(K)) + 1e-3
        n *= B / (a @ n)
        worst_lower = min(worst_lower, W_family(Gk, n) / right)
report["D3"] = dict(max_relative_gap_between_the_two_sides=float(worst), min_ratio_random_allocation_to_optimum=float(worst_lower))
print("D3 budget identity: largest relative gap between the two sides on 40 instances: %.1e; smallest W(random allocation)/optimum: %.6f"
      % (worst, worst_lower))
assert worst < 1e-5 and worst_lower > 1 - 1e-6

# ---------------------------------------------------------------- D4 misestimated scalar inefficiencies
worst_bound, viol_het, viol_hom, trials = 0.0, 0, 0, 0
for trial in range(300):
    K, J = int(rng.integers(2, 5)), int(rng.integers(4, 9))
    P, c = random_model(K, J)
    g = np.exp(rng.uniform(0, np.log(150), K))
    Gs = [longrun_form(P[k], ch.lazy_kernel(P[k], (g[k] - 1) / (g[k] + 1))) for k in range(K)]
    kappa = np.exp(rng.uniform(-2, 2, K))
    gt = g / kappa
    n1, n2 = rng.dirichlet(np.ones(K)) + 0.01, rng.dirichlet(np.ones(K)) + 0.01
    for n in (n1, n2):
        ideal = pop.variance(P, n / g, pop.contrast_measure(P, c))
        worst_bound = max(worst_bound, J_var(P, n, n / gt, c, Gs) / (kappa.max() / kappa.min() * ideal))
    f = lambda n, gg: J_var(P, n, n / gg, c, Gs)        # noqa: E731
    mid = 0.5 * (n1 + n2)
    trials += 1
    viol_het += f(mid, gt) > 0.5 * (f(n1, gt) + f(n2, gt)) * (1 + 1e-9)
    viol_hom += f(mid, g * 3.7) > 0.5 * (f(n1, g * 3.7) + f(n2, g * 3.7)) * (1 + 1e-9)
report["D4"] = dict(max_ratio_to_bound=float(worst_bound), midpoint_violations_heterogeneous_misestimation=int(viol_het),
                    midpoint_violations_common_factor=int(viol_hom), trials=trials)
print("D4 misestimated inefficiencies: largest J(n, n/gtilde) / [(kappa_max/kappa_min) V_c(n/g)] = %.4f (must be <= 1);"
      " midpoint convexity violated in %d of %d instances when the misestimation differs between states, in %d when it is a common factor"
      % (worst_bound, viol_het, trials, viol_hom))
assert worst_bound <= 1 + 1e-9 and viol_hom == 0

# ---------------------------------------------------------------- D5 thinning lazy chains
res = []
for Cv in (1.0, 2.0, 5.0, 10.0, 50.0, 500.0):
    rho = (Cv - 1) / (Cv + 1)
    stride = int(np.ceil(Cv - 1e-9))
    rr = rho ** stride
    res.append((Cv, (1 + rr) / (1 - rr)))
loss = []
for Cv in (1.01, 1.2, 1.5, 2.0, 2.5, 5.0, 10.0, 10.5, 50.0, 100.5):
    rho = (Cv - 1) / (Cv + 1)
    stride = int(np.ceil(Cv - 1e-9))
    rr = rho ** stride
    loss.append((Cv, stride * (1 + rr) / (1 - rr) / Cv))        # variance of thinned / variance of weighted, equal chains
report["D5"] = dict(residual_inefficiency_after_thinning=res, coth_1=float(1 / np.tanh(1.0)),
                    loss_of_thinning_against_weighting=loss)
print("D5 loss of thinning by ceil(g) against weighting by 1/g (equal chains), g -> factor:", [(a, round(b, 3)) for a, b in loss])
assert all(1 - 1e-12 <= b < 2 for _, b in loss)
print("D5 residual inefficiency after thinning a lazy chain by its inefficiency:", [(a, round(b, 4)) for a, b in res], "| coth(1) = %.4f" % (1 / np.tanh(1.0)))
assert all(1 - 1e-12 <= b <= 1 / np.tanh(1.0) + 1e-9 for _, b in res)

# ---------------------------------------------------------------- D6 on the Metropolis cells of the frozen protocol
sys.path.insert(0, HERE)
import local_controls as lc                            # noqa: E402
rows = []
for cell in (("widths", "M", "aligned"), ("widths", "M", "reversed"), ("homogeneous", "M", "aligned"), ("bottleneck", "M", "aligned")):
    st = lc.setup(cell)
    sm, K = st["sm"], st["K"]
    Gs = [longrun_form(sm["P"][k], st["kern"][k]) for k in range(K)]
    n = st["n_equal"].astype(float)
    lb = w_bound(sm["P"], n, sm["c"], Gs)
    raw = J_var(sm["P"], n, n, sm["c"], Gs)
    own = J_var(sm["P"], n, n / st["C"], sm["c"], Gs)
    # self-consistent weights: g_k = inefficiency of the MBAR potential z_w itself
    w = n / st["C"]
    for _ in range(50):
        _, _, h = rstar(sm["P"], w, sm["c"])
        gz = np.array([ch.inefficiency(st["kern"][k], sm["P"][k], h) for k in range(K)])
        w = n / gz
    selfc = J_var(sm["P"], n, w, sm["c"], Gs)
    ws = [n / st["C"], w, n, n / np.sqrt(st["C"]), np.full(K, 1.0)]
    fam = W_family(family_G(sm["P"], [v / v.sum() for v in ws], sm["c"], Gs), n)
    rows.append(dict(cell=list(cell), raw_over_bound=raw / lb, own_energy_weights_over_bound=own / lb,
                     self_consistent_weights_over_bound=selfc / lb, family_of_5_over_bound=fam / lb,
                     inefficiency_own_energy=st["C"].tolist(), inefficiency_of_potential=gz.tolist()))
    print("D6", cell, "variance / bound of the linear class at equal steps: raw %.3f | weights n/g(own energy) %.3f | self-consistent n/g(z) %.3f | family of five %.3f"
          % (raw / lb, own / lb, selfc / lb, fam / lb), "| g(own energy)", np.round(st["C"], 1).tolist(), "g(z)", np.round(gz, 1).tolist())
report["D6_metropolis_cells"] = rows

with open(os.path.join(HERE, "results", "correlated_allocation_checks.json"), "w") as fh:
    json.dump(report, fh, indent=1)
print("ALL CORRELATED-ALLOCATION CHECKS PASSED")
