#!/usr/bin/env python3
"""Referee re-check with numerically ROBUST formulas of the items that d234_e4_checks.py flagged
(W_c <= W, the budget identity, the lower bound of D3(b), the precision of the identity D4(b)).
The first script used pinv(L), E h^2 - (E h)^2 and the normal equations of the best combination; with
weights spanning seven orders of magnitude these lose all accuracy, so its 'violations' have to be
re-examined before anything is concluded.  Here: Laplacian with exact zero row sums and a grounded solve,
centred variances, least squares in function space (no normal equations).
Also: the numbers quoted in D1 for the foundations instance, a balanced counterexample to 'exactly when'
(D4(b)), and the arithmetic of the E2 criterion.
"""
import json
import os
import time

import numpy as np
from scipy.optimize import brentq, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(2026112904)
t0 = time.time()
out = {}


def rand_P(K, J):
    P = np.maximum(rng.dirichlet(np.ones(J) * rng.uniform(0.5, 2.0), size=K), 0.01)
    return P / P.sum(1, keepdims=True)


def rand_c(K):
    c = rng.normal(size=K)
    return c - c.mean()


def lap(P, w):
    m = w @ P
    pi = w[:, None] * P / m
    L = -((pi * m) @ pi.T)
    np.fill_diagonal(L, 0.0)
    np.fill_diagonal(L, -L.sum(1))
    return L, pi


def zfun(P, w, c):
    L, pi = lap(P, w)
    v = np.zeros(len(w))
    v[:-1] = np.linalg.solve(L[:-1, :-1], c[:-1])
    return v @ pi


def var_k(P, h):
    mu = P @ h
    return np.einsum("kx,kx->k", P, (h[None, :] - mu[:, None]) ** 2)


def Vc(P, s, c):
    return float(s @ var_k(P, zfun(P, s, c)))


def rstar(P, w, c):
    z = zfun(P, w, c)
    return w[:, None] * ((P @ z)[:, None] - z[None, :])


# naive versions (as in d234_e4_checks.py)
def zfun_naive(P, w, c):
    m = w @ P
    pi = w[:, None] * P / m
    return (np.linalg.pinv(np.diag(w) - (pi * m) @ pi.T) @ c) @ pi


def var_naive(P, h):
    return P @ (h * h) - (P @ h) ** 2


def longrun(p, T):
    Jn = len(p)
    Pi = np.tile(p, (Jn, 1))
    Z = np.linalg.inv(np.eye(Jn) - T + Pi)
    C = np.eye(Jn) - Pi
    G = C.T @ np.diag(p) @ (2 * Z - np.eye(Jn)) @ C
    return (G + G.T) / 2


def sqrt_psd(G):
    ev, U = np.linalg.eigh(G)
    return (U * np.sqrt(np.maximum(ev, 0.0))) @ U.T


def rev_chain(p, mix, lazy=0.0):
    Jn = len(p)
    S = rng.random((Jn, Jn))
    S = (S + S.T) / 2
    np.fill_diagonal(S, 0)
    S /= S.sum(1).max()
    T = S * np.minimum(1.0, p[None, :] / p[:, None]) * mix
    np.fill_diagonal(T, 0)
    np.fill_diagonal(T, 1 - T.sum(1))
    return lazy * np.eye(Jn) + (1 - lazy) * T


def nonrev_chain(Jn, mix):
    T0 = rng.dirichlet(np.ones(Jn) * rng.uniform(0.3, 2.0), size=Jn)
    T = (1 - mix) * np.eye(Jn) + mix * T0
    ev, V = np.linalg.eig(T.T)
    p = np.real(V[:, np.argmin(np.abs(ev - 1))])
    return T, p / p.sum()


def instance(trial, Kr=(2, 5), Jr=(3, 8)):
    K, J = int(rng.integers(*Kr)), int(rng.integers(*Jr))
    if trial % 2 == 0:
        P = rand_P(K, J)
        Ts = [rev_chain(P[k], rng.uniform(0.02, 1.0)) for k in range(K)]
    else:
        pairs = [nonrev_chain(J, rng.uniform(0.02, 1.0)) for _ in range(K)]
        Ts, P = [a for a, _ in pairs], np.stack([b for _, b in pairs])
    return K, J, P, Ts, rand_c(K), [longrun(P[k], Ts[k]) for k in range(K)]


def nullbasis(M):
    return np.linalg.svd(np.ones((1, M)))[2][1:].T


def W_robust(R, Ss, n):
    """min over 1.lam = 1 of sum_k lam' R_k' G_k R_k lam / n_k, by least squares in function space."""
    K = len(n)
    M = R[0].shape[1]
    A = np.vstack([Ss[k] @ R[k] / np.sqrt(n[k]) for k in range(K)])
    e, Nb = np.full(M, 1.0 / M), nullbasis(M)
    y = np.linalg.lstsq(A @ Nb, -A @ e, rcond=None)[0]
    lam = e + Nb @ y
    return float(np.sum((A @ lam) ** 2)), lam, (A ** 2).sum(0)


def Wc_robust(P, c, Ss, n, r0):
    K, J = P.shape
    Cm = np.zeros((K + J, K * J))
    for k in range(K):
        Cm[k, k * J:(k + 1) * J] = P[k]
        Cm[K + np.arange(J), k * J + np.arange(J)] = P[k]
    b = np.concatenate([np.zeros(K), -(c @ P)])
    assert np.max(np.abs(Cm @ r0 - b)) < 1e-9 * max(1.0, np.max(np.abs(r0)))
    U, S, Vt = np.linalg.svd(Cm)
    rank = int(np.sum(S > 1e-10 * S[0]))
    Z = Vt[rank:].T
    Hs = np.zeros((K * J, K * J))
    for k in range(K):
        Hs[k * J:(k + 1) * J, k * J:(k + 1) * J] = Ss[k] / np.sqrt(n[k])
    y = np.linalg.lstsq(Hs @ Z, -Hs @ r0, rcond=None)[0]
    return float(np.sum((Hs @ (r0 + Z @ y)) ** 2))


def blue_naive(Sig):
    M = Sig.shape[0]
    KKT = np.block([[2 * Sig, np.ones((M, 1))], [np.ones((1, M)), np.zeros((1, 1))]])
    lam = np.linalg.lstsq(KKT, np.concatenate([np.zeros(M), [1.0]]), rcond=None)[0][:M]
    return float(lam @ Sig @ lam), lam


# ============================================================================ D2, robust
v = dict(bound=-np.inf, member=-np.inf, convex=-np.inf, naive_rel_err=0.0, naive_violations=0, robust_violations=0, cond_at_worst=None)
for trial in range(400):
    K, J, P, Ts, c, Gs = instance(trial)
    Ss = [sqrt_psd(G) for G in Gs]
    n1, n2 = rng.dirichlet(np.ones(K)) + 0.02, rng.dirichlet(np.ones(K)) + 0.02
    ws = [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(3)] + [n1.copy()]
    rs = [rstar(P, w, c) for w in ws]
    R = [np.stack([r[k] for r in rs], axis=1) for k in range(K)]            # per state: J x M
    W1, lam, members = W_robust(R, Ss, n1)
    wc = Wc_robust(P, c, Ss, n1, rs[0].ravel())
    v["bound"] = max(v["bound"], (wc - W1) / W1)
    v["member"] = max(v["member"], (W1 - members.min()) / W1)
    v["robust_violations"] += int(wc > W1 * (1 + 1e-8))
    Sig = sum(R[k].T @ Gs[k] @ R[k] / n1[k] for k in range(K))
    Wn, _ = blue_naive(Sig)
    if abs(Wn - W1) / W1 > v["naive_rel_err"]:
        v["naive_rel_err"], v["cond_at_worst"] = abs(Wn - W1) / W1, float(np.linalg.cond(Sig))
    v["naive_violations"] += int(wc > Wn * (1 + 1e-6))
    al = rng.uniform(0.1, 0.9)
    nm = al * n1 + (1 - al) * n2
    v["convex"] = max(v["convex"], (W_robust(R, Ss, nm)[0] - al * W1 - (1 - al) * W_robust(R, Ss, n2)[0]) / W1)
out["D2_robust"] = {k: (float(x) if x is not None else None) for k, x in v.items()}
print("D2 robust (400 instances, half non-reversible): max (W_c - W)/W = %.1e [violations beyond 1e-8: %d]; max (W - best member)/W = %.1e; "
      "convexity defect of W: %.1e.  The normal-equation formula used in the first script: max relative error %.1e (cond(Sigma) = %.1e), "
      "apparent violations of W_c <= W: %d" % (v["bound"], v["robust_violations"], v["member"], v["convex"], v["naive_rel_err"],
                                               v["cond_at_worst"] or 0.0, v["naive_violations"]))

# budget identity, robust: W(n*) = cone value <= W(n) for every n of the same cost
gap_star, min_other = 0.0, np.inf
for trial in range(40):
    K, J, P, Ts, c, Gs = instance(trial, Kr=(2, 5), Jr=(3, 7))
    Ss = [sqrt_psd(G) for G in Gs]
    M = 4
    rs = [rstar(P, rng.dirichlet(np.ones(K)) + 0.02, c) for _ in range(M)]
    R = [np.stack([r[k] for r in rs], axis=1) for k in range(K)]
    sc = max(np.sum((Ss[k] @ R[k]) ** 2) for k in range(K))
    a = rng.uniform(0.5, 3.0, K)
    e, Nb = np.full(M, 1.0 / M), nullbasis(M)

    def cone(y):
        lam = e + Nb @ y
        return sum(np.sqrt(a[k] * np.sum((Ss[k] @ R[k] @ lam) ** 2) / sc + 1e-26) for k in range(K)) ** 2

    best = min((minimize(cone, rng.normal(size=M - 1), method="BFGS", options=dict(gtol=1e-13)) for _ in range(4)), key=lambda r: r.fun)
    lam = e + Nb @ best.x
    q = np.array([np.sum((Ss[k] @ R[k] @ lam) ** 2) for k in range(K)])
    nst = np.sqrt(q / a) + 1e-14
    nst /= a @ nst
    right = best.fun * sc
    gap_star = max(gap_star, abs(W_robust(R, Ss, nst)[0] - right) / right)
    for _ in range(100):
        n = rng.dirichlet(np.ones(K) * rng.choice([0.3, 1.0, 5.0])) + 1e-4
        n /= a @ n
        min_other = min(min_other, W_robust(R, Ss, n)[0] / right)
out["D2c_robust"] = dict(max_rel_gap_at_optimal_allocation=float(gap_star), min_ratio_other_allocations=float(min_other))
print("D2(c) robust (40 instances): |W(n*) - cone value|/cone value <= %.1e; min over 4000 other allocations of W(n)/cone value = %.6f (>= 1 needed)"
      % (gap_star, min_other))

# ============================================================================ D3(b), robust against naive
lo_s, lo_n, up_s, bad_n, bad_s = np.inf, np.inf, 0.0, 0, 0
for trial in range(3000):
    K, J = int(rng.integers(2, 5)), int(rng.integers(3, 9))
    P, c = rand_P(K, J), rand_c(K)
    g = np.exp(rng.uniform(0, np.log(150), K))
    kappa = np.exp(rng.uniform(-3, 3, K))
    n = rng.dirichlet(np.ones(K)) + 0.01
    w = n * kappa / g
    ideal = Vc(P, n / g, c)
    Jv = float(np.sum(g * w ** 2 * var_k(P, zfun(P, w, c)) / n))
    ideal_n = float((n / g) @ var_naive(P, zfun_naive(P, n / g, c)))
    Jn = float(np.sum(g * w ** 2 * var_naive(P, zfun_naive(P, w, c)) / n))
    lo_s, lo_n = min(lo_s, Jv / ideal), min(lo_n, Jn / ideal_n)
    up_s = max(up_s, Jv / (kappa.max() / kappa.min() * ideal))
    bad_s += int(Jv < ideal * (1 - 1e-9))
    bad_n += int(Jn < ideal_n * (1 - 1e-9))
out["D3b_robust"] = dict(min_ratio_robust=float(lo_s), violations_robust=bad_s, min_ratio_naive_formulas=float(lo_n), violations_naive=bad_n,
                         max_J_over_upper_bound=float(up_s))
print("D3(b) robust (3000 lazy instances): min J/V_c(n/g) = %.10f, violations %d; with the naive formulas of the first script: min %.4f, "
      "apparent violations %d (rounding);  max J/[(kmax/kmin) V_c(n/g)] = %.4f" % (lo_s, bad_s, lo_n, bad_n, up_s))

# D3(d) heterogeneous, robust
het, eb = 0.0, [np.inf, 0.0]
for trial in range(1000):
    K, J = int(rng.integers(2, 5)), int(rng.integers(3, 9))
    P, c = rand_P(K, J), rand_c(K)
    g = 1 + rng.exponential(2.0, K) * rng.choice([0.05, 1.0, 10.0], K)
    n = rng.dirichlet(np.ones(K)) + 0.01
    t = np.ceil(g - 1e-12)
    rr = ((g - 1) / (g + 1)) ** t
    gres = (1 + rr) / (1 - rr)
    m = n / t
    vz = var_k(P, zfun(P, m, c))
    thin = float(np.sum(gres * m * vz))
    het = max(het, thin / Vc(P, n / g, c))
    ratio = thin / float(np.sum(m * vz))
    eb = [min(eb[0], ratio), max(eb[1], ratio)]
out["D3d_robust"] = dict(max_var_thinned_over_ideal=float(het), true_over_reported_range=eb)
print("D3(d) robust (1000 heterogeneous lazy instances): max Var(MBAR on thinned samples)/V_c(n/g) = %.4f (note: at most 1.313); "
      "true/reported variance of the thinned estimator in [%.4f, %.4f]" % (het, eb[0], eb[1]))


# ============================================================================ D4, robust
def ineff(G, p, h):
    hc = h - p @ h
    return float(hc @ G @ hc) / float(p @ (hc * hc))


conv, ident, multi, example, best_bal = 0, 0.0, 0.0, None, 0.0
for trial in range(150):
    K, J = int(rng.integers(2, 5)), int(rng.integers(4, 9))
    P, c = rand_P(K, J), rand_c(K)
    Ts = [rev_chain(P[k], rng.uniform(0.02, 1.0)) for k in range(K)]
    Gs = [longrun(P[k], Ts[k]) for k in range(K)]
    n = rng.dirichlet(np.ones(K)) + 0.02

    def gz(w):
        z = zfun(P, w, c)
        return np.array([ineff(Gs[k], P[k], z) for k in range(K)])

    sols = []
    for start in (n.copy(), rng.dirichlet(np.ones(K)) + 0.02):
        w, ok = start, False
        for it in range(2000):
            w2 = n / gz(w)
            done = np.max(np.abs(np.log(w2) - np.log(w))) < 1e-13
            w = w2
            if done:
                ok = True
                break
        sols.append((ok, w))
    if all(o for o, _ in sols):
        conv += 1
        w = sols[0][1]
        r = rstar(P, w, c)
        Jv = sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(K))
        ident = max(ident, abs(Jv - Vc(P, w, c)) / Vc(P, w, c))
        multi = max(multi, np.max(np.abs(np.log(sols[1][1]) - np.log(w))))
        if K == 3:
            contrib = w * var_k(P, zfun(P, w, c))
            bal = np.sort(contrib)[-2] / contrib.sum()            # share of the second-largest state
            if bal > best_bal:
                best_bal, example = bal, (P, c, Gs, n, w, np.argsort(contrib)[::-1])
out["D4_robust"] = dict(instances=150, converged=conv, max_rel_error_identity_b=float(ident), max_log_distance_between_fixed_points=float(multi))
print("D4 robust (150 reversible instances, 2 starts): converged %d; identity (b) at the fixed point: max rel. error %.1e; "
      "fixed points from different starts differ by at most %.1e (log scale)" % (conv, ident, multi))

P, c, Gs, n, wstar, order = example
gam = n / wstar
i, j = int(order[0]), int(order[1])


def D(b, full=False):
    fac = np.ones(3)
    fac[i], fac[j] = 1.5, b
    gt = gam * fac
    ww = n / gt
    r = rstar(P, ww, c)
    Jv = sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(3))
    if full:
        z = zfun(P, ww, c)
        return gt, np.array([ineff(Gs[k], P[k], z) for k in range(3)]), Jv, Vc(P, ww, c)
    return Jv / Vc(P, ww, c) - 1


bs = np.logspace(-2, 0, 120)
ds = np.array([D(b) for b in bs])
ix = np.nonzero(np.sign(ds[:-1]) != np.sign(ds[1:]))[0]
if len(ix):
    b0 = brentq(D, bs[ix[0]], bs[ix[0] + 1], xtol=1e-14)
    gt, gtrue, Jv, Vv = D(b0, full=True)
    out["D4_exactly_when_counterexample"] = dict(P=P.tolist(), c=c.tolist(), n=n.tolist(), inefficiencies_used=gt.tolist(),
                                                 inefficiency_of_potential=gtrue.tolist(), J_true=float(Jv), Vc_reported=float(Vv))
    print("D4 'exactly when' (balanced example): inefficiencies used %s, inefficiency of the potential z_w %s, ratio used/true %s: "
          "true variance J = %.8f = i.i.d. formula at the effective counts %.8f" % (np.round(gt, 3).tolist(), np.round(gtrue, 3).tolist(),
                                                                                       np.round(gt / gtrue, 3).tolist(), Jv, Vv))
    one = D(1.0, full=True)
    print("     (same example with only state %d overestimated by 1.5: true/reported = %.4f, i.e. error bars too LARGE)" % (i, one[2] / one[3]))
else:
    print("D4 'exactly when': no sign change on the scan", ds.min(), ds.max())

# ============================================================================ D1: the numbers quoted for the foundations instance
Pf = np.array([[0.0344, 0.8010, 0.1182, 0.0463], [0.4817, 0.3260, 0.1709, 0.0215], [0.2941, 0.0319, 0.2172, 0.4568]])
Pf /= Pf.sum(axis=1, keepdims=True)
Cf = np.array([1.706, 135.105, 1.053])
cf = np.array([-1.0, 1.0, 0.0])
sf, tf = np.array([0.2047, 0.0295, 0.7658]), np.array([0.2387, 0.6463, 0.1149])
Jl = lambda n, w: float(np.sum(Cf * w ** 2 * var_k(Pf, zfun(Pf, w, cf)) / n))      # noqa: E731
pts = (sf, (sf + tf) / 2, tf)
raw = [Jl(x, x) for x in pts]
fixed = [Jl(x, sf / Cf) for x in pts]
ideal = [Jl(x, x / Cf) for x in pts]
out["D1_foundations_instance"] = dict(raw=raw, fixed=fixed, ideal=ideal)
print("D1 foundations instance (own code) at s, mid, t: raw %s (note: 69.0, 183.8, 164.0) | fixed weights s/C %s (note: 6.15, 8.70, 26.84) | "
      "weights n/C %s (note: 6.15, 7.90, 13.04)" % (np.round(raw, 2).tolist(), np.round(fixed, 2).tolist(), np.round(ideal, 2).tolist()))

# ============================================================================ E2: the criterion against the display
a_ = np.log(1 / 0.02)
phis = np.linspace(1e-4, 1 - 1e-4, 200001)
rows = []
for Kc in (2, 3, 7):
    Dd = (Kc - 1) / 2
    num = float(np.min((a_ + Dd / phis) / (1 - phis)))
    rows.append(dict(K=Kc, min_over_phi_of_display=num, closed_form=(np.sqrt(a_ + Dd) + np.sqrt(Dd)) ** 2, criterion_of_E2=(np.sqrt(a_) + np.sqrt(Dd)) ** 2,
                     best_phi=float(phis[np.argmin((a_ + Dd / phis) / (1 - phis))])))
out["E2_criterion"] = rows
print("E2: min over the training fraction of the display (log(1/alpha_f) + D/phi)/(1 - phi), D = (K-1)/2, alpha_f = 0.02, against the criterion "
      "(sqrt(log 1/alpha_f) + sqrt(D))^2:")
for r in rows:
    print("     K = %d: display minimum %.3f (= (sqrt(a+D)+sqrt(D))^2 = %.3f, at phi = %.3f) | criterion %.3f" %
          (r["K"], r["min_over_phi_of_display"], r["closed_form"], r["best_phi"], r["criterion_of_E2"]))

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "recheck_d_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
