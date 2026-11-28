#!/usr/bin/env python3
"""Referee checks (exact linear algebra, own code; nothing imported from the repository) of
Theorem D2, Proposition D3, Proposition D4 and Proposition E4(a) of MATHEMATICS_PHASE3.md.

 D2   W_c <= W <= every member; W convex and nonincreasing; joint convexity in (lambda, n); budget identity.
      Reversible AND non-reversible chains.
 D3b  V_c(n/g) <= J(n, n/gtilde) <= (kappa_max/kappa_min) V_c(n/g) for lazy chains.
 D3d  thinning a lazy chain by t = ceil(g): the loss t*g'/g against weights n/g, and the error-bar ratio.
 D4   self-consistent weights: does the plain iteration converge, is the fixed point unique, identity (b);
      a counterexample to 'exactly when'.
 E4a  beta(g) <= rho^g (lazy), beta(g) <= 0.5 sqrt(J) slem^g (reversible), thinning lemma (n'-1) beta(g).
"""
import itertools
import json
import os
import time

import numpy as np
from scipy.optimize import brentq, minimize

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(2026112902)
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
    return np.diag(w) - (pi * m) @ pi.T, pi


def zfun(P, w, c):
    L, pi = lap(P, w)
    return (np.linalg.pinv(L) @ c) @ pi


def rstar(P, w, c):
    z = zfun(P, w, c)
    return w[:, None] * ((P @ z)[:, None] - z[None, :])


def var_k(P, h):
    return P @ (h * h) - (P @ h) ** 2


def Vc(P, s, c):
    return float(s @ var_k(P, zfun(P, s, c)))


def longrun(p, T):
    Jn = len(p)
    Pi = np.tile(p, (Jn, 1))
    Z = np.linalg.inv(np.eye(Jn) - T + Pi)
    C = np.eye(Jn) - Pi
    G = C.T @ np.diag(p) @ (2 * Z - np.eye(Jn)) @ C
    return (G + G.T) / 2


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


def Wc(P, n, c, Gs):
    K, J = P.shape
    mm = K * J
    H = np.zeros((mm, mm))
    for k in range(K):
        H[k * J:(k + 1) * J, k * J:(k + 1) * J] = Gs[k] / n[k]
    A = np.zeros((K + J, mm))
    for k in range(K):
        A[k, k * J:(k + 1) * J] = P[k]
        A[K + np.arange(J), k * J + np.arange(J)] = P[k]
    b = np.concatenate([np.zeros(K), -(c @ P)])
    KKT = np.block([[2 * H, A.T], [A, np.zeros((K + J, K + J))]])
    r = np.linalg.lstsq(KKT, np.concatenate([np.zeros(mm), b]), rcond=None)[0][:mm]
    assert np.max(np.abs(A @ r - b)) < 1e-7
    return float(r @ H @ r)


def fam(P, ws, c, Gs):
    rs = [rstar(P, w, c) for w in ws]
    M = len(ws)
    return [np.array([[rs[a][k] @ Gs[k] @ rs[b][k] for b in range(M)] for a in range(M)]) for k in range(P.shape[0])]


def blue(Sig):
    M = Sig.shape[0]
    KKT = np.block([[2 * Sig, np.ones((M, 1))], [np.ones((1, M)), np.zeros((1, 1))]])
    lam = np.linalg.lstsq(KKT, np.concatenate([np.zeros(M), [1.0]]), rcond=None)[0][:M]
    return lam, float(lam @ Sig @ lam)


def instance(trial, Kr=(2, 5), Jr=(3, 8)):
    K, J = int(rng.integers(*Kr)), int(rng.integers(*Jr))
    if trial % 2 == 0:
        P = rand_P(K, J)
        Ts = [rev_chain(P[k], rng.uniform(0.02, 1.0)) for k in range(K)]
    else:
        pairs = [nonrev_chain(J, rng.uniform(0.02, 1.0)) for _ in range(K)]
        Ts, P = [a for a, _ in pairs], np.stack([b for _, b in pairs])
    return K, J, P, Ts, rand_c(K), [longrun(P[k], Ts[k]) for k in range(K)]


# ============================================================================ D2
v = dict(member=-np.inf, bound=-np.inf, convex=-np.inf, joint=-np.inf, psd=-np.inf, mono=-np.inf, neg_weight=0)
for trial in range(300):
    K, J, P, Ts, c, Gs = instance(trial)
    n1, n2 = rng.dirichlet(np.ones(K)) + 0.02, rng.dirichlet(np.ones(K)) + 0.02
    ws = [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(3)] + [n1.copy()]
    Gk = fam(P, ws, c, Gs)
    Sig = lambda n: sum(Gk[k] / n[k] for k in range(K))      # noqa: E731
    for k in range(K):
        ev = np.linalg.eigvalsh(Gk[k])
        v["psd"] = max(v["psd"], -ev.min() / max(ev.max(), 1e-300))
    lam1, W1 = blue(Sig(n1))
    W2 = blue(Sig(n2))[1]
    v["neg_weight"] += int(lam1.min() < -1e-6)
    al = rng.uniform(0.1, 0.9)
    nm = al * n1 + (1 - al) * n2
    Wm = blue(Sig(nm))[1]
    v["convex"] = max(v["convex"], (Wm - al * W1 - (1 - al) * W2) / Wm)
    v["member"] = max(v["member"], (W1 - np.diag(Sig(n1)).min()) / W1)
    v["bound"] = max(v["bound"], (Wc(P, n1, c, Gs) - W1) / W1)
    l1, l2 = rng.normal(size=4), rng.normal(size=4)
    f = lambda l, n: float(sum(l @ Gk[k] @ l / n[k] for k in range(K)))      # noqa: E731
    lm = al * l1 + (1 - al) * l2
    v["joint"] = max(v["joint"], (f(lm, nm) - al * f(l1, n1) - (1 - al) * f(l2, n2)) / (al * f(l1, n1) + (1 - al) * f(l2, n2)))
    e = np.zeros(K)
    e[rng.integers(K)] = 0.3
    v["mono"] = max(v["mono"], (blue(Sig(n1 + e))[1] - W1) / W1)
out["D2"] = {k: float(x) for k, x in v.items()}
print("D2 (300 instances, half non-reversible): largest relative violation of  W<=member: %.1e | W_c<=W: %.1e | convexity of W: %.1e | "
      "joint convexity: %.1e | G_k psd: %.1e | monotone: %.1e | instances whose best combination has a negative weight: %d"
      % (v["member"], v["bound"], v["convex"], v["joint"], v["psd"], v["mono"], v["neg_weight"]))

gaps = []
for trial in range(24):
    K, J, P, Ts, c, Gs = instance(trial, Kr=(2, 5), Jr=(3, 7))
    M = 4
    ws = [rng.dirichlet(np.ones(K)) + 0.02 for _ in range(M)]
    Gk = fam(P, ws, c, Gs)
    sc = max(np.trace(G) for G in Gk)
    Gk = [G / sc for G in Gk]
    a = rng.uniform(0.5, 3.0, K)
    Nb = np.linalg.svd(np.ones((1, M)))[2][1:].T

    def rhs(y):
        lam = 1.0 / M + Nb @ y
        return sum(np.sqrt(a[k] * max(lam @ Gk[k] @ lam, 0.0) + 1e-24) for k in range(K)) ** 2

    def lhs(u):
        sg = np.exp(u - u.max())
        n = sg / sg.sum() / a
        return blue(sum(Gk[k] / n[k] for k in range(K)))[1]

    br = min(minimize(rhs, rng.normal(size=M - 1), method="BFGS", options=dict(gtol=1e-12)).fun for _ in range(4))
    bl = min(minimize(lhs, rng.normal(size=K), method="Nelder-Mead", options=dict(xatol=1e-11, fatol=1e-15, maxiter=6000, maxfev=6000)).fun
             for _ in range(3))
    gaps.append((bl - br) / br)
out["D2c_budget_identity"] = dict(instances=len(gaps), min_rel_gap=float(min(gaps)), max_rel_gap=float(max(gaps)))
print("D2(c) budget identity, two independent minimisations on %d instances: (min_n W - cone value)/cone value in [%.1e, %.1e]"
      % (len(gaps), min(gaps), max(gaps)))

# ============================================================================ D3(b)
lo, up = np.inf, 0.0
for trial in range(600):
    K, J = int(rng.integers(2, 5)), int(rng.integers(3, 9))
    P, c = rand_P(K, J), rand_c(K)
    g = np.exp(rng.uniform(0, np.log(150), K))
    kappa = np.exp(rng.uniform(-3, 3, K))
    n = rng.dirichlet(np.ones(K)) + 0.01
    ideal = Vc(P, n / g, c)
    w = n * kappa / g                                         # = n / gtilde
    Jv = float(np.sum(g * w ** 2 * var_k(P, zfun(P, w, c)) / n))
    lo, up = min(lo, Jv / ideal), max(up, Jv / (kappa.max() / kappa.min() * ideal))
out["D3b"] = dict(min_J_over_ideal=float(lo), max_J_over_upper_bound=float(up))
print("D3(b) (600 lazy instances): min J/V_c(n/g) = %.6f (>= 1 claimed); max J/[(kmax/kmin) V_c(n/g)] = %.4f (<= 1 claimed)" % (lo, up))


# ============================================================================ D3(d)
def loss(g):
    rho = (g - 1) / (g + 1)
    t = np.ceil(g - 1e-12)
    rr = rho ** t
    gp = (1 + rr) / (1 - rr)
    return t * gp / g, gp


gg = 1 + np.logspace(-4, 2.5, 400001)
ls, gp = loss(gg)
tab = {str(x): [float(loss(np.array(x))[0]), float(loss(np.array(x))[1])] for x in (1.01, 1.2, 1.5, 2.0, 2.01, 5.5, 10.0, 10.01, 50.5, 150.2)}
sup_from = {str(a): float(ls[gg >= a].max()) for a in (1, 2, 5, 10, 50, 100)}
het = 0.0
ebar = [np.inf, 0.0]
for trial in range(400):
    K, J = int(rng.integers(2, 5)), int(rng.integers(3, 9))
    P, c = rand_P(K, J), rand_c(K)
    g = 1 + rng.exponential(2.0, K) * rng.choice([0.05, 1.0, 10.0], K)
    n = rng.dirichlet(np.ones(K)) + 0.01
    t = np.ceil(g - 1e-12)
    rr = ((g - 1) / (g + 1)) ** t
    gres = (1 + rr) / (1 - rr)
    m = n / t
    vz = var_k(P, zfun(P, m, c))
    thin = float(np.sum(gres * m * vz))                       # exact asymptotic variance of MBAR on the thinned samples
    het = max(het, thin / Vc(P, n / g, c))
    ratio = thin / float(np.sum(m * vz))                      # true / reported (i.i.d. formula at thinned counts)
    ebar = [min(ebar[0], ratio), max(ebar[1], ratio)]
out["D3d"] = dict(sup_loss_all_states_equal=float(ls.max()), at_g=float(gg[np.argmax(ls)]), sup_residual_inefficiency=float(gp.max()),
                  coth1=float(1 / np.tanh(1)), table_g_loss_residual=tab, sup_loss_for_g_at_least=sup_from,
                  max_loss_heterogeneous_instances=float(het), true_over_reported_variance_range=ebar)
print("D3(d): thinning by t = ceil(g): loss t*g'/g against weights n/g: sup = %.4f (at g = %.4f); note claims <= coth(1) = %.4f. "
      "sup over g >= 2, 5, 10, 50, 100: %s.  Residual inefficiency g' <= %.4f (claim correct)."
      % (ls.max(), gg[np.argmax(ls)], 1 / np.tanh(1), [round(sup_from[k], 4) for k in ("2", "5", "10", "50", "100")], gp.max()))
print("       table g: (loss, g') ", {k: [round(x, 4) for x in val] for k, val in tab.items()})
print("       400 heterogeneous lazy instances (exact): max Var(thinned)/V_c(n/g) = %.4f; true/reported variance of the thinned estimator in [%.4f, %.4f]"
      % (het, ebar[0], ebar[1]))


# ============================================================================ D4
def ineff(G, p, h):
    hc = h - p @ h
    return float(h @ G @ h) / float(p @ (hc * hc))


conv, nonconv, ident, multi, its, gmin, gmax = 0, 0, 0.0, 0.0, [], np.inf, 0.0
example = None
for trial in range(200):
    K, J = int(rng.integers(2, 5)), int(rng.integers(4, 9))
    P, c = rand_P(K, J), rand_c(K)
    Ts = [rev_chain(P[k], rng.uniform(0.02, 1.0)) for k in range(K)]
    Gs = [longrun(P[k], Ts[k]) for k in range(K)]
    n = rng.dirichlet(np.ones(K)) + 0.02

    def gz(w):
        z = zfun(P, w, c)
        return np.array([ineff(Gs[k], P[k], z) for k in range(K)])

    sols = []
    for start in (n.copy(), rng.dirichlet(np.ones(K)) + 0.02, rng.dirichlet(np.ones(K)) + 0.02):
        w, ok = start, False
        for it in range(500):
            w2 = n / gz(w)
            done = np.max(np.abs(np.log(w2) - np.log(w))) < 1e-11
            w = w2
            if done:
                ok = True
                break
        sols.append((ok, w, it))
    if all(o for o, _, _ in sols):
        conv += 1
        w = sols[0][1]
        its.append(max(s[2] for s in sols))
        r = rstar(P, w, c)
        Jv = sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(K))
        ident = max(ident, abs(Jv - Vc(P, w, c)) / Vc(P, w, c))
        multi = max(multi, max(np.max(np.abs(np.log(s[1]) - np.log(w))) for s in sols))
        gg_ = gz(w)
        gmin, gmax = min(gmin, gg_.min()), max(gmax, gg_.max())
        if example is None and K == 3:
            example = (P, c, Gs, n, w)
    else:
        nonconv += 1
out["D4_self_consistent"] = dict(instances=200, converged_from_3_starts=conv, not_converged=nonconv,
                                 max_iterations_needed=int(max(its)) if its else None, median_iterations=float(np.median(its)) if its else None,
                                 max_rel_error_identity_b=float(ident), max_log_distance_between_fixed_points=float(multi),
                                 range_of_g_at_fixed_points=[float(gmin), float(gmax)])
print("D4 (200 random reversible instances, 3 starts each): plain iteration converged in %d, failed in %d (max %s iterations, median %s); "
      "identity (b) J(n,w) = V_c(w) at the fixed point: max rel. error %.1e; distance between fixed points from different starts: %.1e; "
      "g(z_w) at the fixed points in [%.3f, %.1f]" % (conv, nonconv, max(its) if its else None, np.median(its) if its else None, ident, multi, gmin, gmax))

P, c, Gs, n, wstar = example
gam = n / wstar


def D(b, full=False):
    gt = gam * np.array([2.0, b, 1.0])
    ww = n / gt
    r = rstar(P, ww, c)
    Jv = sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(3))
    z = zfun(P, ww, c)
    if full:
        return gt, np.array([ineff(Gs[k], P[k], z) for k in range(3)]), Jv, Vc(P, ww, c)
    return Jv / Vc(P, ww, c) - 1


bs = np.logspace(-3, 0.5, 200)
ds = np.array([D(b) for b in bs])
ix = np.nonzero(np.sign(ds[:-1]) != np.sign(ds[1:]))[0]
if len(ix):
    b0 = brentq(D, bs[ix[0]], bs[ix[0] + 1], xtol=1e-14)
    gt, gtrue, Jv, Vv = D(b0, full=True)
    out["D4_exactly_when_counterexample"] = dict(inefficiencies_used=gt.tolist(), true_inefficiency_of_potential=gtrue.tolist(),
                                                 true_variance_J=float(Jv), reported_variance_Vc=float(Vv))
    print("D4 'exactly when': weights n/gtilde with gtilde = %s although g(z_w) = %s (ratios %s): true variance J = %.6f, i.i.d. formula at the "
          "effective counts V_c(w) = %.6f -> the error bar is exactly right with the WRONG inefficiencies (errors cancel)"
          % (np.round(gt, 3).tolist(), np.round(gtrue, 3).tolist(), np.round(gt / gtrue, 3).tolist(), Jv, Vv))
else:
    print("D4 'exactly when': no sign change found on the scan (min %.3f, max %.3f)" % (ds.min(), ds.max()))

# ============================================================================ E4(a)
w_rev, w_pt, w_lazy, w_joint, w_joint_lazy = 0.0, 0.0, 0.0, 0.0, 0.0
for trial in range(500):
    J = int(rng.integers(2, 9))
    p = np.maximum(rng.dirichlet(np.ones(J) * rng.uniform(0.15, 2.0)), 1e-5)
    p /= p.sum()
    T = rev_chain(p, rng.uniform(0.05, 1.0), lazy=float(rng.choice([0.0, 0.0, 0.5])))
    d = np.sqrt(p)
    S = d[:, None] * T / d[None, :]
    slem = np.sort(np.abs(np.linalg.eigvalsh((S + S.T) / 2)))[-2]
    rho = rng.uniform(0.05, 0.98)
    Tl = rho * np.eye(J) + (1 - rho) * np.tile(p, (J, 1))
    Tg, Tlg = np.eye(J), np.eye(J)
    for g in range(1, 41):
        Tg, Tlg = Tg @ T, Tlg @ Tl
        tvx = 0.5 * np.abs(Tg - p[None, :]).sum(1)
        if slem ** g > 1e-9:
            w_rev = max(w_rev, (p @ tvx) / (0.5 * np.sqrt(J) * slem ** g))
            w_pt = max(w_pt, np.max(tvx / (0.5 * slem ** g * np.sqrt((1 - p) / p))))
        if rho ** g > 1e-9:
            w_lazy = max(w_lazy, (p @ (0.5 * np.abs(Tlg - p[None, :]).sum(1))) / rho ** g)
        if J <= 4 and g in (1, 2, 5):
            for kern, name in ((Tg, "rev"), (Tlg, "lazy")):
                beta = p @ (0.5 * np.abs(kern - p[None, :]).sum(1))
                if beta < 1e-9:
                    continue
                for npr in (2, 3, 4):
                    tv = 0.0
                    for xs in itertools.product(range(J), repeat=npr):
                        joint, prod = p[xs[0]], np.prod(p[list(xs)])
                        for i in range(npr - 1):
                            joint *= kern[xs[i], xs[i + 1]]
                        tv += 0.5 * abs(joint - prod)
                    if name == "rev":
                        w_joint = max(w_joint, tv / ((npr - 1) * beta))
                    else:
                        w_joint_lazy = max(w_joint_lazy, tv / ((npr - 1) * beta))
out["E4a"] = dict(max_beta_over_reversible_bound=float(w_rev), max_pointwise_TV_over_DiaconisStroock=float(w_pt),
                  max_beta_over_rho_pow_g_lazy=float(w_lazy), max_joint_TV_over_thinning_bound_reversible=float(w_joint),
                  max_joint_TV_over_thinning_bound_lazy=float(w_joint_lazy))
print("E4(a) (500 chains, g = 1..40): max beta(g)/[0.5 sqrt(J) slem^g] = %.4f; max pointwise TV/[0.5 slem^g sqrt((1-pi)/pi)] = %.4f; "
      "lazy: max beta(g)/rho^g = %.4f; exact TV(joint law of n' thinned draws, product law)/[(n'-1) beta(g)]: reversible %.4f, lazy %.4f  (all must be <= 1)"
      % (w_rev, w_pt, w_lazy, w_joint, w_joint_lazy))

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "d234_e4_checks_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
