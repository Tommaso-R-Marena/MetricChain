#!/usr/bin/env python3
"""Referee check of Theorem D1 / D2 / D3(d) of docs/mbar/phase3/MATHEMATICS_PHASE3.md by SIMULATION.

Weighted MBAR (pseudo-counts w != counts) on simulated occupation counts of stationary Markov chains
on a 5-point space, three states.  N * Var(theta_hat_w) over replicates is compared with
N * J(n, w) = N * sum_k Gamma_k(r*_k(w)) / n_k  (Gamma_k from the fundamental matrix, own code).
Scenario A: lazy chains (stay with probability rho_k, else a fresh draw).
Scenario B: nearest-neighbour Metropolis chains (function-dependent inefficiency) and a lazy one.
Scenario C: all chains lazy with inefficiency g = 1.2; MBAR on every 2nd sample (t = ceil(g)) against
            MBAR on all samples (= weights n/g here): the '31 %' claim of D3(d).
Also: covariance matrix of a family of weighted estimators and its best affine combination (D2),
including negative combination weights.  Nothing is imported from the repository.
"""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261128)
t0 = time.time()
R = 2000

P = np.array([[0.40, 0.30, 0.15, 0.10, 0.05],
              [0.10, 0.25, 0.30, 0.25, 0.10],
              [0.05, 0.10, 0.15, 0.30, 0.40]])
K, J = P.shape
logZ = np.array([0.0, 1.3, -0.7])
Q = P * np.exp(logZ)[:, None]            # unnormalised densities; f*_k = -log Z_k
fstar = -logZ


def lazy(p, rho):
    return rho * np.eye(len(p)) + (1 - rho) * np.tile(p, (len(p), 1))


def metro(p, lam=0.0):
    Jn = len(p)
    T = np.zeros((Jn, Jn))
    for i in range(Jn):
        for j in (i - 1, i + 1):
            if 0 <= j < Jn:
                T[i, j] = 0.5 * min(1.0, p[j] / p[i])
        T[i, i] = 1 - T[i].sum()
    return lam * np.eye(Jn) + (1 - lam) * T


def longrun(p, T):
    Jn = len(p)
    Pi = np.tile(p, (Jn, 1))
    Z = np.linalg.inv(np.eye(Jn) - T + Pi)
    C = np.eye(Jn) - Pi
    G = C.T @ np.diag(p) @ (2 * Z - np.eye(Jn)) @ C
    return (G + G.T) / 2


def lap(w):
    m = w @ P
    pi = w[:, None] * P / m
    return np.diag(w) - (pi * m) @ pi.T, pi


def infl(w, c):
    L, pi = lap(w)
    v = np.linalg.pinv(L) @ c
    z = v @ pi
    return w[:, None] * ((P @ z)[:, None] - z[None, :])        # r*_k(w), K x J


def Sigma(n, ws, c, G):
    rs = [infl(w, c) for w in ws]
    M = len(ws)
    return np.array([[sum(rs[a][k] @ G[k] @ rs[b][k] / n[k] for k in range(K)) for b in range(M)] for a in range(M)])


def Wc(n, c, G):
    mm = K * J
    H = np.zeros((mm, mm))
    for k in range(K):
        H[k * J:(k + 1) * J, k * J:(k + 1) * J] = G[k] / n[k]
    A = np.zeros((K + J, mm))
    for k in range(K):
        A[k, k * J:(k + 1) * J] = P[k]
        A[K + np.arange(J), k * J + np.arange(J)] = P[k]
    b = np.concatenate([np.zeros(K), -(c @ P)])
    KKT = np.block([[2 * H, A.T], [A, np.zeros((K + J, K + J))]])
    r = np.linalg.lstsq(KKT, np.concatenate([np.zeros(mm), b]), rcond=None)[0][:mm]
    assert np.max(np.abs(A @ r - b)) < 1e-8
    return float(r @ H @ r)


def simulate_counts(T, p, n, thin=None):
    cdf = np.cumsum(T, axis=1)
    cdf[:, -1] = 1.0
    x = rng.choice(len(p), size=R, p=p)               # stationary start
    eye = np.eye(len(p))
    cnt, cnt_thin = np.zeros((R, len(p))), np.zeros((R, len(p)))
    for t in range(n):
        if t > 0:
            u = rng.random(R)
            x = (cdf[x] < u[:, None]).sum(1)
        oh = eye[x]
        cnt += oh
        if thin and t % thin == 0:
            cnt_thin += oh
    return cnt, cnt_thin


def solve_weighted(counts, n, w, iters=60):
    """Solve sum_k w_k Phat_k[ e^{f_j} q_j / sum_l w_l e^{f_l} q_l ] = 1 (j = 1..K) for every replicate.
    counts: (K, R, J).  Newton from the truth; gauge f_0 = f*_0.  Returns f (R, K), max relative residual."""
    nt = np.einsum("k,krx->rx", w / n, counts)
    f = np.tile(fstar, (counts.shape[1], 1)).astype(float)

    def resid(f):
        a = w[None, :, None] * np.exp(f)[:, :, None] * Q[None, :, :]
        pi = a / a.sum(1, keepdims=True)
        return np.einsum("rx,rkx->rk", nt, pi) - w[None, :], pi

    for it in range(iters):
        F, pi = resid(f)
        H = -np.einsum("rx,rjx,rix->rji", nt, pi, pi)
        H[:, np.arange(K), np.arange(K)] += np.einsum("rx,rkx->rk", nt, pi)
        step = np.linalg.solve(H[:, 1:, 1:], -F[:, 1:, None])[:, :, 0]
        f[:, 1:] += step
        if np.max(np.abs(step)) < 1e-13:
            break
    F, _ = resid(f)
    return f, float(np.max(np.abs(F)) / w.sum())


def var_se(x):
    d = x - x.mean()
    v = d @ d / (len(x) - 1)
    m4 = np.mean(d ** 4)
    return v, np.sqrt(max(m4 - v * v, 0.0) / len(x))


report = {}
contrasts = {"c=(-1,0,1)": np.array([-1.0, 0.0, 1.0]), "c=(-1,1,0)": np.array([-1.0, 1.0, 0.0])}


def run(name, Ts, n, weights, family):
    n = np.asarray(n, float)
    N = n.sum()
    G = [longrun(P[k], Ts[k]) for k in range(K)]
    counts = np.stack([simulate_counts(Ts[k], P[k], int(n[k]))[0] for k in range(K)])
    est, rows = {}, []
    for wn, w in weights.items():
        f, res = solve_weighted(counts, n, w)
        est[wn] = f
        for cn, c in contrasts.items():
            th = f @ c
            v, se = var_se(th)
            theo = sum(infl(w, c)[k] @ G[k] @ infl(w, c)[k] / n[k] for k in range(K))
            bias = th.mean() - fstar @ c
            rows.append(dict(weights=wn, contrast=cn, N_var_sim=N * v, se=N * se, N_J_theory=N * theo,
                             z=(v - theo) / se, bias_over_se_of_mean=bias / np.sqrt(v / R), solver_residual=res))
            print("%s | w = %-22s | %s | N*Var sim %8.3f +- %6.3f | N*J(n,w) %8.3f | z = %+5.2f | bias/se(mean) %+5.2f | resid %.0e"
                  % (name, wn, cn, N * v, N * se, N * theo, (v - theo) / se, bias / np.sqrt(v / R), res))
    # D2: family covariance, best affine combination
    c = contrasts["c=(-1,0,1)"]
    ws = [weights[k] for k in family]
    Sg = Sigma(n, ws, c, G)
    th = np.stack([est[k] @ c for k in family])
    Ssim = np.cov(th)
    lam = np.linalg.solve(Sg, np.ones(len(ws)))
    lam /= lam.sum()
    comb = lam @ th
    v, se = var_se(comb)
    Wn = float(lam @ Sg @ lam)
    wc = Wc(n, c, G)
    print("%s | D2 family %s: BLUE weights %s | N*Var sim %8.3f +- %6.3f | N*W(n) %8.3f | z = %+5.2f | N*min member %8.3f | N*W_c %8.3f | max rel. error of Sigma: %.3f"
          % (name, family, np.round(lam, 3).tolist(), N * v, N * se, N * Wn, (v - Wn) / se, N * Sg.diagonal().min(), N * wc,
             np.max(np.abs(Ssim - Sg) / np.sqrt(np.outer(Sg.diagonal(), Sg.diagonal())))))
    report[name] = dict(rows=rows, family=family, blue_weights=lam.tolist(), N_var_sim_blue=N * v, se=N * se, N_W=N * Wn,
                        N_min_member=N * float(Sg.diagonal().min()), N_Wc=N * wc)


# ---- Scenario A: lazy chains
rho = np.array([0.6, 0.0, 0.85])
g = (1 + rho) / (1 - rho)
nA = np.array([4000.0, 2000.0, 6000.0])
NA = nA.sum()
wA = {"n (raw MBAR)": nA, "n/g (ideal)": nA / g, "uniform": np.full(K, NA / K), "N*(0.6,0.1,0.3)": NA * np.array([0.6, 0.1, 0.3])}
run("A lazy", [lazy(P[k], rho[k]) for k in range(K)], nA, wA, ["n (raw MBAR)", "uniform", "N*(0.6,0.1,0.3)"])

# ---- Scenario B: Metropolis chains (inefficiency depends on the function) + one lazy chain
TsB = [metro(P[0]), lazy(P[1], 0.5), metro(P[2], 0.5)]
wB = {"n (raw MBAR)": nA, "uniform": np.full(K, NA / K), "N*(0.6,0.1,0.3)": NA * np.array([0.6, 0.1, 0.3]),
      "N*(0.1,0.2,0.7)": NA * np.array([0.1, 0.2, 0.7])}
run("B metro", TsB, nA, wB, ["n (raw MBAR)", "uniform", "N*(0.6,0.1,0.3)", "N*(0.1,0.2,0.7)"])

# ---- Scenario C: the thinning claim of D3(d)
gC, tC = 1.2, 2
rhoC = (gC - 1) / (gC + 1)
gres = (1 + rhoC ** tC) / (1 - rhoC ** tC)
nC = np.array([3000.0, 3000.0, 3000.0])
TsC = [lazy(P[k], rhoC) for k in range(K)]
both = [simulate_counts(TsC[k], P[k], int(nC[k]), thin=tC) for k in range(K)]
c_all, c_thin = np.stack([b[0] for b in both]), np.stack([b[1] for b in both])
c = contrasts["c=(-1,0,1)"]
th_all = solve_weighted(c_all, nC, nC / gC)[0] @ c
th_thin = solve_weighted(c_thin, nC / tC, nC / tC)[0] @ c
a, b = (th_all - th_all.mean()) ** 2, (th_thin - th_thin.mean()) ** 2
ratio = b.mean() / a.mean()
se_ratio = np.sqrt(np.var(b - ratio * a) / R) / a.mean()
pred = tC * gres / gC
print("C thinning | all chains lazy, g = %.2f, thinned by t = ceil(g) = %d (residual inefficiency %.4f): "
      "Var(thinned MBAR)/Var(all samples, weights n/g): simulated %.3f +- %.3f | predicted t*g'/g = %.3f | note's claimed maximum coth(1) = %.3f"
      % (gC, tC, gres, ratio, se_ratio, pred, 1 / np.tanh(1.0)))
report["C_thinning"] = dict(g=gC, t=tC, residual_inefficiency=gres, ratio_sim=ratio, se=se_ratio, ratio_predicted=pred,
                            claimed_max=1 / np.tanh(1.0))
report["replicates"] = R
report["seconds"] = time.time() - t0
with open(os.path.join(HERE, "d1_sim_out.json"), "w") as fh:
    json.dump(report, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
