"""Section 3.2 of MBAR_INTEGRATION.md: the Lagrangian bound for the ends of the intervals.

    max_{C_alpha} c.f  <=  mu * ( kappa - inf_f [ ell(f) - (c/mu).f ] ),   kappa = ell(f') + ln(1/alpha)/N.

  1. weak duality: random points of C_alpha against the bound, random mu (inner infimum
     solved to machine precision);
  2. strong duality: min over mu of the bound equals the true maximum (independent
     constrained optimiser);
  3. what an INEXACT inner minimisation does: the value at an approximate minimiser is
     ABOVE the infimum, so the reported number mu*(kappa - value) is BELOW the bound.
     Measured: reported number minus the true maximum, as a function of the gradient
     tolerance of the inner solver, at the optimal mu and at a mu that is 20 % off;
  4. a repair that makes a floating-point inner solve yield a provable outer bound:
     tangent-plane cut at the approximate minimiser plus a residual term (see the report),
     checked against the true maximum for every tolerance.

Run: python -u duality_checks.py      (about a minute)
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

from common import dump_json

rng = np.random.default_rng(20261128)
OUT = {}


class Problem:
    def __init__(self, q, n, C, fprime, alpha):
        self.q = np.asarray(q, float)
        self.K, self.M = self.q.shape
        self.n = np.asarray(n, float)
        self.N = self.n.sum()
        self.s = self.n / self.N
        self.C = np.asarray(C, float)
        self.lsq = np.log(self.s[:, None] * self.q)
        self.kappa = self.ell(fprime) + math.log(1 / alpha) / self.N
        self.fprime = np.asarray(fprime, float)

    def parts(self, f):
        a = self.lsq + f[:, None]
        lse = logsumexp(a, axis=0)
        pi = np.exp(a - lse[None, :])
        return lse, pi

    def ell(self, f):
        lse, _ = self.parts(np.asarray(f, float))
        return float(self.C @ lse / self.N - self.s @ f)

    def grad(self, f):
        _, pi = self.parts(np.asarray(f, float))
        return pi @ self.C / self.N - self.s

    def hess(self, f):
        _, pi = self.parts(np.asarray(f, float))
        w = self.C / self.N
        H = -(pi * w[None, :]) @ pi.T
        H[np.diag_indices(self.K)] += pi @ w
        return H

    def inner(self, c, mu, start, tol=1e-13, maxit=500):
        """Damped Newton (capped step, Armijo) for inf_f [ell(f) - (c/mu).f], gauge f_0 = start_0.
        Stops when the sup-norm of the gradient is below tol.  Returns (f, value, grad, ok)."""
        f = np.array(start, float)
        cm = c / mu

        def val(f_):
            return self.ell(f_) - cm @ f_

        v = val(f)
        for it in range(maxit):
            g = self.grad(f) - cm
            gn = np.max(np.abs(g))
            if gn < tol:
                return f, v, g, True
            H = self.hess(f)[1:, 1:]
            ridge = 1e-13 * max(1.0, float(np.trace(H)))
            step = -np.linalg.solve(H + ridge * np.eye(self.K - 1), g[1:])
            nrm = np.max(np.abs(step))
            if nrm > 3.0:
                step *= 3.0 / nrm
            slope = float(g[1:] @ step)
            t = 1.0
            moved = False
            for _ in range(60):
                fn = f.copy()
                fn[1:] += t * step
                vn = val(fn)
                if vn <= v + 1e-4 * t * slope and vn < v:
                    f, v, moved = fn, vn, True
                    break
                t *= 0.5
            if not moved:                      # rounding floor reached
                return f, v, g, bool(gn < 1e-8)
        g = self.grad(f) - cm
        return f, v, g, False


def make_problem():
    K = int(rng.integers(2, 5))
    M = int(rng.integers(3, 6))
    q = rng.gamma(1.0, size=(K, M)) + 0.05
    q *= rng.uniform(0.2, 5, size=(K, 1))
    p = q / q.sum(axis=1, keepdims=True)
    n = rng.integers(8, 40, size=K)
    C = np.zeros(M)
    for j in range(K):
        C += rng.multinomial(n[j], p[j])
    fstar = -np.log(q.sum(axis=1))
    fprime = fstar + rng.normal(size=K) * rng.choice([0.1, 0.5])
    alpha = float(rng.choice([0.02, 0.05, 0.2]))
    return Problem(q, n, C, fprime, alpha)


def true_max(P, c):
    """max c.f over the closure of C_alpha by SLSQP from several starts (gauge f_0 = f'_0)."""
    best = -np.inf
    f0 = P.fprime
    cons = [dict(type="ineq", fun=lambda v: P.kappa - P.ell(np.concatenate([[f0[0]], v])),
                 jac=lambda v: -P.grad(np.concatenate([[f0[0]], v]))[1:])]
    for trial in range(6):
        start = f0[1:] + (rng.normal(size=P.K - 1) * 0.05 if trial else 0.0)
        r = minimize(lambda v: -(c[1:] @ v + c[0] * f0[0]), start, jac=lambda v: -c[1:],
                     constraints=cons, method="SLSQP", options=dict(ftol=1e-14, maxiter=500))
        fv = np.concatenate([[f0[0]], r.x])
        # pull the point towards f' until it is STRICTLY inside the region, so that the value
        # returned is attained by an actual point of C_alpha (a certified lower bound of the sup)
        theta = 1.0 - 1e-10
        for _ in range(60):
            fin = f0 + theta * (fv - f0)
            if P.ell(fin) < P.kappa:
                best = max(best, float(c @ fin))
                break
            theta = 1.0 - 2.0 * (1.0 - theta)
    return best


def dual_bound(P, c, mu, start=None):
    f, v, g, ok = P.inner(c, mu, P.fprime if start is None else start)
    return (mu * (P.kappa - v) if ok else np.inf), f, ok


def best_mu(P, c):
    """The bound mu -> mu (kappa - inf_f[...]) is convex in mu (kappa*mu minus the perspective of
    the concave dual function), finite for mu >= max(1/s_k, 1/(1 - s_j)); golden section on ln mu."""
    k = int(np.argmin(c))                       # the index with c = -1
    j = int(np.argmax(c))
    mu_min = max(1.0 / P.s[k], 1.0 / (1.0 - P.s[j]))

    def obj(lm):
        b, _, ok = dual_bound(P, c, math.exp(lm))
        return b if ok else np.inf

    lo = math.log(mu_min) + 1e-7
    hi = lo + 14.0
    gr = (math.sqrt(5.0) - 1.0) / 2.0
    x1, x2 = hi - gr * (hi - lo), lo + gr * (hi - lo)
    f1, f2 = obj(x1), obj(x2)
    for _ in range(90):
        if f1 <= f2:
            hi, x2, f2 = x2, x1, f1
            x1 = hi - gr * (hi - lo)
            f1 = obj(x1)
        else:
            lo, x1, f1 = x1, x2, f2
            x2 = lo + gr * (hi - lo)
            f2 = obj(x2)
    lm = x1 if f1 <= f2 else x2
    return math.exp(lm), min(f1, f2)


n_prob = 0
weak_viol = 0
weak_checked = 0
strong_gap = []
tols = (1e-1, 1e-2, 1e-3, 1e-4, 1e-6, 1e-8, 1e-12)
deficit_opt = {t: [] for t in tols}       # reported - true max at the optimal mu (negative = not outer)
deficit_off = {t: [] for t in tols}       # same at mu = 1.2 mu*
repaired_min = {t: np.inf for t in tols}  # repaired bound - true max (must be >= 0)
repaired_excess = {t: [] for t in tols}
example = None
while n_prob < 60:
    P = make_problem()
    j, k = rng.choice(P.K, size=2, replace=False)
    c = np.zeros(P.K)
    c[j], c[k] = 1.0, -1.0
    tm = true_max(P, c)
    if not np.isfinite(tm):
        continue
    mu_star, ub_star = best_mu(P, c)
    if not np.isfinite(ub_star) or ub_star > 1e20:
        continue
    n_prob += 1
    strong_gap.append(ub_star - tm)
    # 1. weak duality at random points of the region and random mu
    fhat = minimize(lambda v: P.ell(np.concatenate([[0.0], v])), np.zeros(P.K - 1),
                    jac=lambda v: P.grad(np.concatenate([[0.0], v]))[1:], method="BFGS",
                    options=dict(gtol=1e-12)).x
    fhat = np.concatenate([[0.0], fhat])
    pts = []
    for _ in range(400):
        f = fhat + rng.normal(size=P.K) * rng.choice([0.05, 0.2, 0.5, 1.0])
        if P.ell(f) < P.kappa:
            pts.append(f)
    for _ in range(8):
        mu = mu_star * math.exp(rng.normal() * 0.7)
        b, _, ok = dual_bound(P, c, mu)
        if not ok:
            continue
        for f in pts:
            weak_checked += 1
            if c @ f > b + 1e-9:
                weak_viol += 1
    # 3./4. inexact inner solves
    # true box of the region around f' (for the residual term of the repair, see below)
    for mu, store in ((mu_star, deficit_opt), (1.2 * mu_star, deficit_off)):
        for tol in tols:
            fa, va, ga, ok = P.inner(c, mu, P.fprime, tol=tol)
            reported = mu * (P.kappa - va)
            store[tol].append(reported - tm)
            if mu == mu_star:
                # repair: for every f in C_alpha,  c.f < c.fa + mu (kappa - ell(fa)) - mu r.(f - fa),
                # r = grad ell(fa) - c/mu, r.1 = 0.  Bound |r.(f - fa)| <= ||r||_1 * D with
                # D >= sup over the region of max_i |(f - fa)_i - (f - fa)_k|, here obtained from
                # the crude self-consistent bound of the report (all 2(K-1) directions, same tol).
                A, m = [], []
                for i in range(P.K):
                    if i == k:
                        continue
                    for sgn in (1.0, -1.0):
                        ci = np.zeros(P.K)
                        ci[i], ci[k] = sgn, -sgn
                        kk = k if sgn > 0 else i
                        mui = 3.0 / P.s[kk]
                        fi, vi, gi, oki = P.inner(ci, mui, P.fprime, tol=tol)
                        ri = P.grad(fi) - ci / mui
                        # c_i.(f - f') < c_i.(fi - f') + mu_i (kappa - ell(fi)) - mu_i r_i.(f - fi)
                        Ai = ci @ (fi - P.fprime) + mui * (P.kappa - P.ell(fi)) + mui * abs(ri @ (fi - P.fprime))
                        A.append(Ai)
                        m.append(mui * np.abs(ri).sum())
                mmax = max(m)
                if mmax < 1.0:
                    D0 = max(A) / (1 - mmax)        # sup over the region of |(f - f')_i - (f - f')_k|
                    r = P.grad(fa) - c / mu
                    rep = (c @ fa + mu * (P.kappa - P.ell(fa)) + mu * abs(r @ (fa - P.fprime))
                           + mu * np.abs(r).sum() * D0)
                    repaired_min[tol] = min(repaired_min[tol], rep - tm)
                    repaired_excess[tol].append(rep - tm)
            if example is None and mu == mu_star and tol == 1e-2 and reported - tm < -1e-4:
                example = dict(K=P.K, M=P.M, q=P.q.tolist(), n=P.n.tolist(), pooled_counts=P.C.tolist(),
                               fprime=P.fprime.tolist(), kappa=P.kappa, c=c.tolist(), mu=mu,
                               true_max=tm, exact_dual_bound=ub_star, reported_with_grad_tol_1e_2=reported,
                               approximate_minimiser=fa.tolist())

OUT["weak_duality"] = dict(problems=n_prob, point_mu_pairs=weak_checked, violations=weak_viol)
OUT["strong_duality"] = dict(max_abs_gap=float(np.max(np.abs(strong_gap))))
print(f"1. weak duality: {weak_checked} (point of the region, mu) pairs on {n_prob} random problems, "
      f"K = 2..4: violations {weak_viol}")
print(f"2. strong duality: |min over mu of the bound - true maximum (SLSQP)| <= "
      f"{np.max(np.abs(strong_gap)):.2e}")
print("3. inexact inner minimisation (Newton stopped at sup-norm of the gradient < tol), "
      "reported number minus true maximum:")
print("      tol      at the optimal mu: min / median        at 1.2 x optimal mu: min / median     "
      "share below the true maximum (opt. mu)")
rows = []
for tol in tols:
    a = np.array(deficit_opt[tol])
    b = np.array(deficit_off[tol])
    rows.append(dict(tol=tol, opt_min=float(a.min()), opt_median=float(np.median(a)),
                     off_min=float(b.min()), off_median=float(np.median(b)),
                     share_below_true_max_opt=float(np.mean(a < -1e-12)),
                     share_below_true_max_off=float(np.mean(b < -1e-12)),
                     repaired_min=float(repaired_min[tol]),
                     repaired_median_excess=float(np.median(repaired_excess[tol])) if repaired_excess[tol] else None,
                     repaired_cases=len(repaired_excess[tol])))
    print(f"    {tol:7.0e}   {a.min():+.3e} / {np.median(a):+.3e}          {b.min():+.3e} / "
          f"{np.median(b):+.3e}          {np.mean(a < -1e-12):.2f}")
OUT["inexact_inner"] = rows
print("4. repaired bound (tangent cut + residual term) minus true maximum: min over problems / median / cases")
for r in rows:
    med = r["repaired_median_excess"]
    print(f"    {r['tol']:7.0e}   {r['repaired_min']:+.3e} / "
          f"{(med if med is not None else float('nan')):+.3e} / {r['repaired_cases']}")
OUT["example_inexact"] = example
if example:
    print(f"   example (K={example['K']}): true max {example['true_max']:.6f}, exact dual bound "
          f"{example['exact_dual_bound']:.6f}, reported with tol 1e-2: "
          f"{example["reported_with_grad_tol_1e_2"]:.6f}")
dump_json("out/duality_checks.json", OUT)
print("-> out/duality_checks.json")
