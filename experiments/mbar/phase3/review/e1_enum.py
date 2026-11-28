#!/usr/bin/env python3
"""Referee check of Theorem E1 / Corollary E1' of docs/mbar/phase3/MATHEMATICS_PHASE3.md.

Exact expectations of   T = prod_k prod_{i<=n_k} [ pi'_k(X_ki) / pi_k(f*; X_ki) ] * phi(X_ki)
on tiny finite models under STRATIFIED sampling (n_k independent draws of P_k).

Part 1: the factorised expectation is validated against brute-force enumeration of ALL samples.
Part 2: general adversary: pi' and phi optimised (sum_k pi'_k = 1, int phi m = 1: both on the boundary).
Part 3: Corollary E1': phi = 1 - lam * z, z = W_t (1_A - tau), every event A, tau on/inside the null,
        lam up to 1/sup z, several predictors (true, constant, random, tilted).
Part 4: two rounds with allocation / predictor / bet of round 2 chosen from round 1 (exact).
Part 5: what breaks it (not claimed by the note): W built from proportions other than the batch's own.
Independent of the author's code (nothing imported from the repository).
"""
import itertools
import json
import os
import time

import numpy as np
from scipy.optimize import minimize

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(20261128)
t0 = time.time()
out = {}


def rand_P(K, J, zeros=False):
    # floor 0.01: keeps 1/sup z moderate so that rounding (1e-16 * lambda) stays far below the tolerances
    P = np.maximum(rng.dirichlet(np.ones(J) * rng.uniform(0.5, 2.0), size=K), 0.01)
    if zeros:
        M = rng.random((K, J)) < 0.3
        M[rng.integers(K), :] = False
        M[np.arange(K), rng.integers(J, size=K)] = False      # every state keeps at least one point
        P = np.where(M, 0.0, P)
    return P / P.sum(1, keepdims=True)


def setup(P, n):
    s = n / n.sum()
    m = s @ P
    with np.errstate(divide="ignore", invalid="ignore"):
        pi = np.where(m > 0, s[:, None] * P / m, 0.0)
    return s, m, pi


def stat_matrix(P, n, pred, phi):
    """F[k, x] = pred_k(x) / pi_k(f*; x) * phi(x) on the support of P_k (elsewhere never visited)."""
    s, m, pi = setup(P, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        F = np.where(P > 0, pred / pi * phi[None, :], 0.0)
    return F


def enum_expect(P, n, F):
    K, J = P.shape
    labels = [k for k in range(K) for _ in range(int(n[k]))]
    tot = 0.0
    for xs in itertools.product(range(J), repeat=len(labels)):
        pr, st = 1.0, 1.0
        for k, x in zip(labels, xs):
            pr *= P[k, x]
            st *= F[k, x]
        tot += pr * st
    return tot


def fact_expect(P, n, F):
    b = (P * F).sum(1)
    return float(np.prod(b ** n))


def rand_pred(K, J, kind):
    if kind == "sub":            # sum_k pred_k <= 1 strictly somewhere
        A = rng.dirichlet(np.ones(K + 1), size=J).T[:K]
    else:
        A = rng.dirichlet(np.ones(K) * rng.uniform(0.2, 3.0), size=J).T
    return A


def rand_phi(m):
    u = rng.gamma(rng.uniform(0.3, 2.0), size=len(m))
    return u / (u @ m) * rng.choice([1.0, 1.0, 0.7])       # int phi m = 1 (boundary) or 0.7


# ------------------------------------------------------------------ Part 1
worst = 0.0
nmod = 0
for trial in range(60):
    K, J = int(rng.integers(2, 4)), int(rng.integers(2, 5))
    n = rng.integers(1, 4, size=K)
    if J ** int(n.sum()) > 20000:
        continue
    P = rand_P(K, J, zeros=bool(trial % 3 == 0))
    s, m, pi = setup(P, n)
    F = stat_matrix(P, n, rand_pred(K, J, "full"), rand_phi(m))
    e1, e2 = enum_expect(P, n, F), fact_expect(P, n, F)
    worst = max(worst, abs(e1 - e2))
    nmod += 1
out["part1_enumeration_vs_factorised"] = dict(models=nmod, max_abs_difference=worst)
print("Part 1: brute-force enumeration vs factorised expectation on %d models: max |diff| = %.2e" % (nmod, worst))


# ------------------------------------------------------------------ Part 2: general adversary
def adversarial(P, n, starts=5):
    K, J = P.shape
    s, m, pi = setup(P, n)

    def unpack(t):
        A = t[:K * J].reshape(K, J)
        A = A - A.max(0)
        pred = np.exp(A)
        pred /= pred.sum(0)
        u = t[K * J:]
        phi = np.exp(u - u.max())
        phi = phi / (phi @ m)
        return pred, phi

    def neg(t):
        pred, phi = unpack(t)
        b = np.where(P > 0, pred * phi[None, :] * m[None, :], 0.0).sum(1) / s
        return -float(n @ np.log(np.maximum(b, 1e-300)))

    best = -np.inf
    for _ in range(starts):
        r = minimize(neg, rng.normal(size=K * J + J) * 2, method="L-BFGS-B")
        pred, phi = unpack(r.x)
        best = max(best, fact_expect(P, n, stat_matrix(P, n, pred, phi)))
    return best


best2, best2_rand, cnt2 = -np.inf, -np.inf, 0
for trial in range(150):
    K, J = int(rng.integers(2, 4)), int(rng.integers(2, 5))
    n = rng.integers(1, 4, size=K)
    P = rand_P(K, J, zeros=bool(trial % 4 == 0))
    s, m, pi = setup(P, n)
    best2 = max(best2, adversarial(P, n))
    for _ in range(30):
        F = stat_matrix(P, n, rand_pred(K, J, rng.choice(["full", "sub"])), rand_phi(m))
        best2_rand = max(best2_rand, fact_expect(P, n, F))
    # the analytic maximiser: constant predictor pi'_k = s_k, phi = 1
    F = stat_matrix(P, n, np.tile(s[:, None], (1, J)), np.ones(J))
    best2 = max(best2, fact_expect(P, n, F))
    cnt2 += 1
out["part2_general_adversary"] = dict(models=cnt2, sup_optimised=best2, sup_random=best2_rand)
print("Part 2: %d models, optimised pi' and phi (boundary int phi m = 1): sup E = %.12f (excess over 1: %.2e); random: %.6f"
      % (cnt2, best2, best2 - 1, best2_rand))

# ------------------------------------------------------------------ Part 3: Corollary E1'
best3, best3_true, cnt3, best3_enum = -np.inf, -np.inf, 0, -np.inf
arg3 = None
for trial in range(120):
    K, J = int(rng.integers(2, 4)), int(rng.integers(2, 5))
    n = rng.integers(1, 4, size=K)
    P = rand_P(K, J, zeros=False)
    s, m, pi = setup(P, n)
    for t in range(K):
        W = P[t] / m
        for mask in range(1, 2 ** J - 1):
            A = np.array([(mask >> x) & 1 for x in range(J)], bool)
            pA = P[t][A].sum()
            for tau in (pA, 0.5 * pA):
                z = W * (A.astype(float) - tau)
                sup = z.max()
                if sup <= 0:
                    continue
                for cl in (1.0, 0.5):
                    lam = cl / sup
                    phi = 1.0 - lam * z
                    assert phi.min() > -1e-9 and (phi @ m) <= 1 + 1e-9, (phi.min(), phi @ m, lam)
                    phi = np.maximum(phi, 0.0)
                    preds = [("true", pi), ("const", np.tile(s[:, None], (1, J)))]
                    fp = rng.normal(size=K) * 1.5
                    tl = s[:, None] * np.exp(fp)[:, None] * P
                    preds.append(("tilted", tl / tl.sum(0)))
                    preds.append(("random", rand_pred(K, J, "full")))
                    for name, pr in preds:
                        e = fact_expect(P, n, stat_matrix(P, n, pr, phi))
                        if e > best3:
                            best3, arg3 = e, (K, J, n.tolist(), t, int(mask), float(tau / pA), cl, name)
                        if name == "true":
                            best3_true = max(best3_true, e)
                        cnt3 += 1
    if trial < 12 and J ** int(n.sum()) <= 5000:           # brute-force enumeration of one E1' case per model
        A = np.zeros(J, bool)
        A[-1] = True
        tau = P[0][A].sum()
        z = (P[0] / m) * (A - tau)
        phi = 1 - z / z.max()
        F = stat_matrix(P, n, np.tile(s[:, None], (1, J)), phi)
        best3_enum = max(best3_enum, enum_expect(P, n, F))
out["part3_corollary_E1prime"] = dict(cases=cnt3, sup=best3, argmax=arg3, sup_with_true_predictor=best3_true,
                                      sup_bruteforce_enumeration_const_predictor=best3_enum)
print("Part 3: E1' family, %d cases: sup E = %.12f (excess %.2e) at %s; with the true predictor pi(f*): %.6f; "
      "brute-force enumeration (constant predictor, boundary): %.12f" % (cnt3, best3, best3 - 1, arg3, best3_true, best3_enum))

# ------------------------------------------------------------------ Part 4: two rounds, adaptive
best4, cnt4 = -np.inf, 0
allocs = [np.array(v) for v in ((2, 1), (1, 2), (1, 1), (3, 1), (1, 3))]
for trial in range(200):
    K, J = 2, int(rng.integers(2, 4))
    P = rand_P(K, J)
    t = int(rng.integers(K))
    mask = int(rng.integers(1, 2 ** J - 1))
    A = np.array([(mask >> x) & 1 for x in range(J)], bool)
    tau = P[t][A].sum()                                       # boundary of the null

    def round_stat(n, pred_kind, cl, seed):
        s, m, pi = setup(P, n)
        z = (P[t] / m) * (A - tau)
        phi = 1 - cl * z / z.max()
        r2 = np.random.default_rng(seed)
        if pred_kind == 0:
            pr = np.tile(s[:, None], (1, J))
        elif pred_kind == 1:
            pr = r2.dirichlet(np.ones(K), size=J).T
        else:
            fp = r2.normal(size=K)
            tl = s[:, None] * np.exp(fp)[:, None] * P
            pr = tl / tl.sum(0)
        return stat_matrix(P, n, pr, phi)

    n1 = np.array([1, 1])
    F1 = round_stat(n1, int(rng.integers(3)), float(rng.choice([1.0, 0.6])), int(rng.integers(1 << 30)))
    for adversary in ("random", "worst"):
        tot = 0.0
        for xa in range(J):
            for xb in range(J):
                pr1 = P[0, xa] * P[1, xb]
                T1 = F1[0, xa] * F1[1, xb]
                h = (xa * 7 + xb * 3 + trial) % 15
                if adversary == "random":                     # round-2 design is a function of round 1
                    n2 = allocs[h % 5]
                    F2 = round_stat(n2, h % 3, [1.0, 0.7, 0.3][h % 3], 1000 + h)
                else:                                         # conditional maximiser: constant predictor, largest bet
                    n2 = allocs[h % 5]
                    F2 = round_stat(n2, 0, 1.0, 0)
                tot += pr1 * T1 * fact_expect(P, n2, F2)
        best4 = max(best4, tot)
        cnt4 += 1
out["part4_two_rounds_adaptive"] = dict(cases=cnt4, sup=best4)
print("Part 4: two rounds, round-2 allocation/predictor/bet chosen from round 1 (%d cases): sup E = %.12f (excess %.2e)"
      % (cnt4, best4, best4 - 1))

# ------------------------------------------------------------------ Part 5: what breaks it
best5 = -np.inf
arg5 = None
for trial in range(300):
    K, J = 2, 3
    P = rand_P(K, J)
    n = np.array([1, 3]) if trial % 2 else np.array([3, 1])
    s, m, pi = setup(P, n)
    s_wrong = n[::-1] / n.sum()                               # e.g. the proportions of ANOTHER round
    m_wrong = s_wrong @ P
    t = 0
    A = np.zeros(J, bool)
    A[int(rng.integers(J))] = True
    tau = P[t][A].sum()
    z = (P[t] / m_wrong) * (A - tau)
    phi = 1 - z / z.max()
    e = fact_expect(P, n, stat_matrix(P, n, np.tile(s[:, None], (1, J)), phi))
    if e > best5:
        best5, arg5 = e, dict(P=P.round(4).tolist(), n=n.tolist(), event=A.tolist())
out["part5_wrong_mixture_in_W"] = dict(sup=best5, argmax=arg5)
print("Part 5 (NOT the note's statement): W = p_t/m' with m' from other proportions than the batch's: sup E = %.4f" % best5)

# ------------------------------------------------------------------ Part 6: scope of the 'correction'
# A second factor that depends on the LABEL as well (psi_k with E_k psi_k = 1 for every k: on its own a valid
# e-value under stratified sampling) multiplied with the label likelihood ratio on the same draws.
best6 = -np.inf
for trial in range(300):
    K, J = 2, 3
    P = rand_P(K, J)
    n = np.array([1, 1])
    s, m, pi = setup(P, n)
    psi = rng.gamma(0.5, size=(K, J)) + 1e-6
    psi /= (P * psi).sum(1, keepdims=True)                     # E_k psi_k = 1
    pred = np.zeros((K, J))
    pred[np.argmax(psi * m[None, :] / s[:, None], axis=0), np.arange(J)] = 1.0
    for pr in (pred, np.tile(s[:, None], (1, J))):
        F = np.where(P > 0, pr / pi * psi, 0.0)
        best6 = max(best6, fact_expect(P, n, F))
out["part6_label_dependent_second_factor"] = dict(sup=best6)
print("Part 6 (scope): label-dependent second factor psi_k with E_k psi_k = 1, same draws: sup E = %.3f "
      "(> 1: the caution of SYNTHESIS S8.4(b) stands for such tests; E1 needs a factor that depends on the point only)" % best6)

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "e1_enum_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
