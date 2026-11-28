"""A minimal implementation of the procedure of Theorem M1(c) of MBAR_INTEGRATION.md,
written from the statement, vectorised over all outcomes of a tiny model so that the
probability of certifying a wrong value can be computed EXACTLY (no Monte Carlo).

Not the author's code: multistate.py, its tests and its experiments were not read.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import linprog

from common import ell, kl_interval, log_sq, lr_interval_K2, normalise


# --------------------------------------------------------------------------
# exact quantities of the model
# --------------------------------------------------------------------------
def v_plus(qk, lam, ups, f, phi=None, R=None):
    """V+ = sup{E_p f : p in P_k(lam, ups), E_p phi in R}; exact, by a linear programme
    (Charnes-Cooper).  Returns -inf if the set is empty."""
    M = len(qk)
    c = np.concatenate([-np.asarray(f, float), [0.0]])
    A_ub = []
    b_ub = []
    for x in range(M):
        row = np.zeros(M + 1)
        row[x] = 1.0
        row[M] = -ups[x] * qk[x]
        A_ub.append(row)
        b_ub.append(0.0)
        row = np.zeros(M + 1)
        row[x] = -1.0
        row[M] = lam[x] * qk[x]
        A_ub.append(row)
        b_ub.append(0.0)
    if phi is not None:
        row = np.concatenate([np.asarray(phi, float), [0.0]])
        A_ub.append(row)
        b_ub.append(R[1])
        A_ub.append(-row)
        b_ub.append(-R[0])
    A_eq = [np.concatenate([np.ones(M), [0.0]])]
    res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub), A_eq=np.array(A_eq), b_eq=[1.0],
                  bounds=[(0, None)] * (M + 1), method="highs")
    if res.status != 0:
        return -np.inf
    return float(-res.fun)


def score0(f, phi=None, eta=0.0, R=None):
    """s0 = f - eta*phi + h_R(eta) (one measured average, R an interval)."""
    f = np.asarray(f, float)
    if phi is None or eta == 0.0:
        return f.copy()
    hR = eta * R[1] if eta >= 0 else eta * R[0]
    return f - eta * np.asarray(phi, float) + hR


def psi_k(qk, lam, ups, s0, tau):
    return float(np.sum(qk * (ups * np.maximum(s0 - tau, 0) - lam * np.maximum(tau - s0, 0))))


def t_root(qk, lam, ups, s0):
    """The root T(eta) of tau -> Psi_k(tau, eta) (smallest tau with Psi_k <= 0)."""
    lo, hi = float(np.min(s0)) - 1.0, float(np.max(s0)) + 1.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if psi_k(qk, lam, ups, s0, mid) <= 0:
            hi = mid
        else:
            lo = mid
    return hi


# --------------------------------------------------------------------------
# free-energy intervals for h_j - h_k,  h = f* - f0
# --------------------------------------------------------------------------
def lr_box_K3(C, lsq, s, fref, alpha, k, V=60.0, cap=60.0):
    """Enclosing box of {f : ell(f) < ell(fref) + ln(1/alpha)/N} for three states:
    lo[:, j] <= f_j - f_k <= hi[:, j] (outer ends; +-inf where unbounded)."""
    C = np.atleast_2d(C)
    n_out = C.shape[0]
    N = C.sum(axis=1)
    others = [j for j in range(3) if j != k]
    fr = np.asarray(fref, float) - fref[k]
    kappa = ell(C, lsq, s, fr) + np.log(1.0 / alpha) / N
    gr = (math.sqrt(5.0) - 1.0) / 2.0

    def build(u, v, ju, jv):
        f = np.zeros((n_out, 3))
        f[:, ju] = u
        f[:, jv] = v
        return f

    lo = np.zeros((n_out, 3))
    hi = np.zeros((n_out, 3))
    for ju, jv in (others, others[::-1]):
        vref = fr[jv]

        def profile(u):
            """min over the other coordinate of ell (convex in it): golden section, vectorised."""
            a = np.full(n_out, vref - V)
            b = np.full(n_out, vref + V)
            best = np.full(n_out, np.inf)
            for _ in range(50):
                x1 = b - gr * (b - a)
                x2 = a + gr * (b - a)
                f1 = ell(C, lsq, s, build(u, x1, ju, jv))
                f2 = ell(C, lsq, s, build(u, x2, ju, jv))
                best = np.minimum(best, np.minimum(f1, f2))
                left = f1 <= f2
                b = np.where(left, x2, b)
                a = np.where(left, a, x1)
            return best

        for sign in (+1.0, -1.0):
            inside = np.full(n_out, fr[ju])
            step = np.full(n_out, 1.0)
            outside = inside + sign * step
            val = profile(outside)
            active = val < kappa
            while active.any() and step.max() < cap:
                inside = np.where(active, outside, inside)
                step = np.where(active, step * 2.0, step)
                outside = np.where(active, fr[ju] + sign * step, outside)
                val = profile(outside)
                active = val < kappa
            unbounded = val < kappa
            for _ in range(36):
                mid = 0.5 * (inside + outside)
                ins = profile(mid) < kappa
                inside = np.where(ins, mid, inside)
                outside = np.where(ins, outside, mid)
            end = np.where(unbounded, sign * np.inf, outside)
            if sign > 0:
                hi[:, ju] = end
            else:
                lo[:, ju] = end
    return lo, hi, kappa


def lr_intervals(C_region, q, s_region, fref, f0, alpha, k):
    """[a_j, b_j] for h_j - h_k from the likelihood-ratio region of section 3.2 (K = 2 or 3).
    States with s = 0 get (-inf, inf)."""
    K = q.shape[0]
    lsq = log_sq(q, s_region)
    n_out = len(C_region)
    a = np.full((n_out, K), -np.inf)
    b = np.full((n_out, K), np.inf)
    a[:, k] = b[:, k] = 0.0
    if K == 2:
        if s_region[0] > 0 and s_region[1] > 0:
            lo, hi, _ = lr_interval_K2(C_region, lsq, s_region, fref[1] - fref[0], alpha)   # for f_1 - f_0
            d0 = f0[1] - f0[0]
            if k == 0:
                a[:, 1], b[:, 1] = lo - d0, hi - d0
            else:
                a[:, 0], b[:, 0] = -hi + d0, -lo + d0
    elif K == 3:
        lo, hi, _ = lr_box_K3(C_region, lsq, s_region, fref, alpha, k)
        for j in range(3):
            if j != k and s_region[j] > 0:
                d0 = f0[j] - f0[k]
                a[:, j], b[:, j] = lo[:, j] - d0, hi[:, j] - d0
    else:
        raise NotImplementedError
    return a, b


def bridge_intervals_K2(c0, c1, q, n, avec, f0, alpha, k):
    """[a_j, b_j] for h_j - h_k from the bridge interval of section 3.1 (one pair, t = ln(4/alpha));
    c0, c1: per-state counts (n_out, M)."""
    den = (np.exp(avec)[:, None] * q).sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        w = np.where(den[None, :] > 0, np.exp(avec)[:, None] * q / den[None, :], 0.0)
    y01 = c0 @ w[1] / n[0]
    y10 = c1 @ w[0] / n[1]
    t = math.log(4.0 / alpha)
    lo01, hi01 = kl_interval(y01, n[0], t)
    lo10, hi10 = kl_interval(y10, n[1], t)
    with np.errstate(divide="ignore"):
        up = np.log(hi01) - np.log(lo10) - (avec[1] - avec[0])       # ln(Z_1/Z_0) <= up
        low = np.log(lo01) - np.log(hi10) - (avec[1] - avec[0])
    # f*_1 - f*_0 = -ln(Z_1/Z_0) in [-up, -low]
    d0 = f0[1] - f0[0]
    n_out = len(c0)
    a = np.zeros((n_out, 2))
    b = np.zeros((n_out, 2))
    if k == 0:
        a[:, 1], b[:, 1] = -up - d0, -low - d0
    else:
        a[:, 0], b[:, 0] = low + d0, up + d0
    return a, b


# --------------------------------------------------------------------------
# the certificate
# --------------------------------------------------------------------------
class Certificate:
    """Envelope and wealth of Theorem M1(c) for every outcome at once.

    q (K, M); s_prod: proportions of the draws that enter the product (zero for states
    outside the pool); a, b (n_out, K): intervals for h_j - h_k of the sampled states."""

    def __init__(self, q, s_prod, k, f0, lam, ups, s0, a, b):
        K, M = q.shape
        self.s0 = np.asarray(s0, float)
        e = np.exp(np.asarray(f0, float))
        den0 = (s_prod[:, None] * e[:, None] * q).sum(axis=0)             # (M,)
        ok = den0 > 0
        W0 = np.where(ok, e[k] * q[k] / np.where(ok, den0, 1.0), 0.0)
        omega = np.where(ok[None, :], s_prod[:, None] * e[:, None] * q / np.where(ok, den0, 1.0)[None, :], 0.0)
        with np.errstate(over="ignore", invalid="ignore"):
            ea = np.exp(a)[:, :, None]                                    # (n_out, K, 1)
            eb = np.exp(b)[:, :, None]
            Sa = np.where(omega[None, :, :] > 0, omega[None, :, :] * ea, 0.0).sum(axis=1)   # (n_out, M)
            Sb = np.where(omega[None, :, :] > 0, omega[None, :, :] * eb, 0.0).sum(axis=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            rho_hi = 1.0 / Sa
            rho_lo = 1.0 / Sb
            U = np.where(W0[None, :] > 0, W0[None, :] * rho_hi * ups[None, :], 0.0)
            L = np.where(W0[None, :] > 0, W0[None, :] * rho_lo * lam[None, :], 0.0)
        self.U, self.L = U, L
        self.W0, self.omega = W0, omega

    def sup_product(self, tau_lo, counts=None):
        """sup_x U(x) (s0(x) - tau_lo)_+ over the whole space, or over the sampled points only."""
        val = self.U * np.maximum(self.s0 - tau_lo, 0.0)[None, :]
        if counts is not None:
            val = np.where(counts > 0, val, 0.0)
        return val.max(axis=1)

    def wealth(self, tau, counts, bets):
        """mean_r prod_n (1 - bet_r zbar_tau(x_n)); tau scalar or (n_out,); bets (R,) or (n_out, R)."""
        tau = np.broadcast_to(np.asarray(tau, float), (self.U.shape[0],))[:, None]
        zbar = self.U * np.maximum(self.s0[None, :] - tau, 0.0) - self.L * np.maximum(tau - self.s0[None, :], 0.0)
        bets = np.asarray(bets, float)
        if bets.ndim == 1:
            bets = np.broadcast_to(bets, (self.U.shape[0], len(bets)))
        tot = np.zeros(self.U.shape[0])
        for r in range(bets.shape[1]):
            base = 1.0 - bets[:, r][:, None] * zbar
            with np.errstate(invalid="ignore", over="ignore"):
                tot += np.prod(np.power(base, counts), axis=1)
        return tot / bets.shape[1]

    def tau_hat(self, counts, bets, delta, tau_lo, tau_hi, iters=60):
        """inf{tau in [tau_lo, tau_hi] : wealth >= 1/delta}; nan if the set is empty."""
        n_out = self.U.shape[0]
        lo = np.broadcast_to(np.asarray(tau_lo, float), (n_out,)).copy()
        hi = np.full(n_out, float(tau_hi))
        none = self.wealth(hi, counts, bets) < 1.0 / delta
        at_lo = self.wealth(lo, counts, bets) >= 1.0 / delta
        for _ in range(iters):
            mid = 0.5 * (lo + hi)
            ok = self.wealth(mid, counts, bets) >= 1.0 / delta
            hi = np.where(ok, mid, hi)
            lo = np.where(ok, lo, mid)
        out = np.where(at_lo, np.broadcast_to(np.asarray(tau_lo, float), (n_out,)), hi)
        return np.where(none, np.nan, out)


def run_m1(counts_prod, prob, a, b, *, q, s_prod, k, f0, lam, ups, s0, tau_lo, tau_hi, B, bets, delta,
           vplus, truth_hk=None, b_check="space", stats=True):
    """Exact probabilities for the procedure of Theorem M1(c) over the given outcomes.

    b_check = "space": abstain if sup over the whole space of U (s0 - tau_lo)_+ exceeds B (the theorem);
              "sampled": the same supremum over the sampled points only (an attack);
              "none": never abstain, B and the bets are set from the sampled points (an attack).
    """
    cert = Certificate(q, s_prod, k, f0, lam, ups, s0, a, b)
    n_out = len(prob)
    bets = np.asarray(bets, float)
    if b_check == "space":
        abstain = cert.sup_product(tau_lo) > B
        bets_used = bets
    elif b_check == "sampled":
        abstain = cert.sup_product(tau_lo, counts_prod) > B
        bets_used = bets
    elif b_check == "none":
        Bhat = np.maximum(cert.sup_product(tau_lo, counts_prod), 1e-300)
        abstain = np.zeros(n_out, dtype=bool)
        bets_used = (bets * B)[None, :] / Bhat[:, None]            # the same fractions of 1/Bhat
    else:
        raise ValueError(b_check)
    eps = 1e-10 * max(1.0, abs(vplus))
    if vplus > tau_hi:
        tau_chk = tau_hi
        possible = True
    else:
        tau_chk = vplus - eps
        possible = tau_chk >= tau_lo
    if possible:
        w = cert.wealth(tau_chk, counts_prod, bets_used)
        with np.errstate(invalid="ignore"):
            wrong = (~abstain) & (w >= 1.0 / delta)
    else:
        wrong = np.zeros(n_out, dtype=bool)
    out = dict(p_wrong=float(prob[wrong].sum()), p_abstain=float(prob[abstain].sum()))
    if truth_hk is not None:
        samp = s_prod > 0
        fail = np.zeros(n_out, dtype=bool)
        for j in range(len(s_prod)):
            if samp[j] and j != k:
                fail |= (a[:, j] > truth_hk[j] + 1e-12) | (b[:, j] < truth_hk[j] - 1e-12)
        out["p_intervals_fail"] = float(prob[fail].sum())
        out["p_wrong_and_intervals_hold"] = float(prob[wrong & ~fail].sum())
    # returned values (for the conditional rate and the floor of section 4)
    if b_check != "none" and stats:
        th = cert.tau_hat(counts_prod, bets_used, delta, tau_lo, tau_hi)
        returned = (~abstain) & ~np.isnan(th)
        out["p_returned"] = float(prob[returned].sum())
        if returned.any():
            sumL = (counts_prod * cert.L).sum(axis=1)
            with np.errstate(divide="ignore", invalid="ignore"):
                floor = float(np.min(cert.s0)) + B * math.log(1.0 / delta) / sumL
            viol = returned & (th < floor - 1e-9)
            out["floor_violations"] = int(viol.sum())
            out["median_tau_hat_over_vplus"] = float(np.nanmedian(th[returned]) / vplus) if vplus > 0 else None
    return out, wrong, abstain
