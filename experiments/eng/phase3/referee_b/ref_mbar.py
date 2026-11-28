"""Referee B, stage 1: clean-room implementation from MBAR_INTEGRATION.md sections 1-3.2.

Written without reading the author's code.  Finite grid X = {0..M-1}, counting measure.
State j has reduced energies u[j, x]; q_j = exp(-u_j); f*_j = -ln sum_x q_j(x).
Stratified sample: counts[j, x] = number of draws of state j that landed at x.

Conventions
-----------
* All free-energy vectors have length K.  Entries of unsampled states (n_j = 0) do not
  enter the label objective; they are reported as NaN in fits and as (-inf, +inf) in
  intervals involving them (legitimately unbounded: the region does not constrain them).
* Gauge: the objective is invariant under f -> f + c 1 (sum_j s_j = 1); fits are returned
  with f[first sampled state] = 0.

Contents
--------
label_objective(f, u, counts)                 -- l(f) of section 3.2
mbar_fit(u, counts)                           -- minimiser of l (damped Newton, checked)
lr_bracket(u, counts, f_ref, alpha, j, k)     -- bracket of max over C_alpha of f_j - f_k
lr_intervals_ref(u, counts, f_ref, alpha, k)  -- [lo, hi] brackets for f_j - f_k, all j
envelopes_ref(u, s, k, A, B)                  -- W_lo, W_hi (log), i.e. W0*rho_lo, W0*rho_hi
certify_upper_ref(...)                        -- Theorem M1(c) pooled product-test certificate

Outer bound of the right end (why it is outer)
----------------------------------------------
For f in C = {l(f) <= t}, any mu > 0 and the linear functional c.f with c = e_j - e_k:
    c.f <= c.f + mu (t - l(f)) = mu t - mu (l(f) - c.f/mu).
l(f) = (1/N) sum_x n(x) LSE_r(f_r + ln s_r - u_r(x)) - s.f.  By the Fenchel inequality
LSE(v) >= sum_r p_r v_r - sum_r p_r ln p_r for every probability vector p, so for any family
p(x) of probability vectors over the sampled states with
    (1/N) sum_x n(x) p(x) = v := s + c/mu      (exactly)
the f-dependence cancels and
    l(f) - c.f/mu >= D(p) := (1/N) sum_x n(x) sum_r p_r(x) [ln s_r - u_r(x) - ln p_r(x)]
for EVERY f.  Hence max_C c.f <= mu (t - D(p)).  This needs no optimality of any numerical
minimiser: p is built from an approximate minimiser and then corrected (by mixing with a
constant vector) so that the moment constraint holds exactly; the bound is valid for any
such p.  The only remaining approximation is floating-point rounding in evaluating D
(relative 1e-15 or so; we add a margin of 1e-9 absolute + 1e-12 relative).
The inner value is c.f at an explicit f with l(f) <= t - margin, evaluated directly.
"""
from __future__ import annotations

import numpy as np
from scipy.special import logsumexp

LN_EPS_MARGIN = 1e-9


def _prep(u, counts):
    u = np.asarray(u, dtype=float)
    counts = np.asarray(counts, dtype=float)
    n = counts.sum(axis=1)
    N = n.sum()
    S = np.flatnonzero(n > 0)
    s = n / N
    nx = counts.sum(axis=0)
    X = np.flatnonzero(nx > 0)  # only grid points with draws matter
    return u, n, N, S, s, nx, X


def label_objective(f, u, counts):
    u, n, N, S, s, nx, X = _prep(u, counts)
    f = np.asarray(f, float)
    a = f[S, None] + np.log(s[S])[:, None] - u[np.ix_(S, X)]
    return float(np.dot(nx[X], logsumexp(a, axis=0)) / N - np.dot(s[S], f[S]))


class _Tilted:
    """g(f_S) = (1/N) sum_x n(x) LSE_r(f_r + ln s_r - u_r(x)) - v.f_S over sampled states."""

    def __init__(self, u, counts, v=None):
        u, n, N, S, s, nx, X = _prep(u, counts)
        self.S, self.N = S, N
        self.w = nx[X] / N  # weights summing to 1
        self.base = np.log(s[S])[:, None] - u[np.ix_(S, X)]  # (|S|, |X|)
        self.s = s[S]
        self.v = self.s.copy() if v is None else np.asarray(v, float)

    def val(self, f):
        a = f[:, None] + self.base
        return float(np.dot(self.w, logsumexp(a, axis=0)) - np.dot(self.v, f))

    def pis(self, f):
        a = f[:, None] + self.base
        return np.exp(a - logsumexp(a, axis=0)[None, :])

    def grad_hess(self, f):
        P = self.pis(f)
        m = P @ self.w
        g = m - self.v
        H = np.diag(m) - (P * self.w) @ P.T
        return g, H, P

    def dual(self, P):
        """D(p) for probability vectors P (columns); requires P @ w == v."""
        with np.errstate(divide="ignore", invalid="ignore"):
            t = np.where(P > 0, P * (self.base - np.log(P)), 0.0)
        return float(np.dot(self.w, t.sum(axis=0)))

    def feasible_P(self, P):
        """Correct P (columns prob. vectors) so that P @ w == v exactly-ish, by mixing with a
        constant column d: P' = (1-th) P + th d.  Returns P' or None if impossible."""
        m = P @ self.w
        v = self.v
        if np.any(v <= 0):
            return None
        with np.errstate(divide="ignore", invalid="ignore"):
            th = float(np.max(np.where(m > v, (m - v) / m, 0.0)))
        th = min(1.0, max(max(th, 0.0) * (1 + 1e-6), 1e-9))
        d = m + (v - m) / th  # stable form of (v - (1-th) m)/th
        if not np.all(np.isfinite(d)) or np.any(d < -1e-12):
            return None
        d = np.clip(d, 0.0, None)
        Pn = (1 - th) * P + th * d[:, None]
        # the moment constraint must hold to rounding; otherwise refuse (no bound from this p)
        if np.max(np.abs(Pn @ self.w - v)) > 1e-13:
            return None
        return Pn


def _newton(obj: _Tilted, f0, tol=1e-12, maxit=500):
    """Damped Newton in the gauge f[0] = 0 (first sampled state).  Returns f, info."""
    f = np.array(f0, float)
    f = f - f[0]
    val = obj.val(f)
    it = 0
    for it in range(maxit):
        g, H, _ = obj.grad_hess(f)
        gr, Hr = g[1:], H[1:, 1:]
        if np.max(np.abs(g)) < tol:
            break
        try:
            step = np.linalg.solve(Hr + 1e-300 * np.eye(len(gr)), -gr)
            if not np.all(np.isfinite(step)) or np.dot(step, gr) >= 0:
                raise np.linalg.LinAlgError
        except np.linalg.LinAlgError:
            step = -gr / max(np.max(np.abs(gr)), 1e-300)
        # cap step length to keep things sane
        L = np.max(np.abs(step))
        if L > 50:
            step *= 50 / L
        t = 1.0
        dec = np.dot(gr, step)
        if -dec < 1e-17 * max(1.0, abs(val)) or (-dec < 1e-15 * max(1.0, abs(val)) and np.max(np.abs(g)) > 1e-8):
            break  # Newton decrement at rounding level of the objective
        while True:
            fn = f.copy()
            fn[1:] += t * step
            vn = obj.val(fn)
            if vn <= val + 1e-4 * t * dec or t < 1e-14:
                break
            t *= 0.5
        if vn >= val and t < 1e-14:
            break
        prev = val
        f, val = fn, vn
        if np.max(np.abs(g)) < 1e-9 and prev - val <= 1e-15 * max(1.0, abs(val)):
            break  # stagnation at rounding level
    g, _, _ = obj.grad_hess(f)
    return f, dict(iters=it, gmax=float(np.max(np.abs(g))), val=val)


def _init(u, counts, S):
    """Offset-aware start: f_j ~ -ln Z_j estimated by -ln of a crude reweighting from own draws:
    use mean energy of own draws (exact under constant offsets)."""
    counts = np.asarray(counts, float)
    f = np.array([np.dot(counts[j], u[j]) / counts[j].sum() for j in S])
    return f - f[0]


def mbar_fit(u, counts, tol=1e-12):
    """Minimiser of l.  Returns (f (K,), info).  info['gmax'] is the max gradient residual
    |mean_x pi_r - s_r|; the fit is declared converged if gmax < 1e-9."""
    u = np.asarray(u, float)
    obj = _Tilted(u, counts)
    fS, info = _newton(obj, _init(u, counts, obj.S), tol=tol)
    f = np.full(u.shape[0], np.nan)
    f[obj.S] = fS
    info["converged"] = info["gmax"] < 1e-9
    return f, info


def lr_threshold(u, counts, f_ref, alpha):
    u, n, N, S, s, nx, X = _prep(u, counts)
    return label_objective(np.nan_to_num(f_ref), u, counts) + np.log(1 / alpha) / N


def lr_bracket(u, counts, f_ref, alpha, j, k, fit=None, iters=60, fast=False):
    """fast=True (stage 3): coarser search (outer bound still proved; inner not refined)."""
    """Bracket for sup_{f in C_alpha} (f_j - f_k).
    Returns dict(outer=..., inner=..., f_inner=..., mu=...).  outer >= sup (proved up to
    rounding), inner = value at an explicit point of C_alpha (<= sup)."""
    u = np.asarray(u, float)
    K = u.shape[0]
    _, n, N, S, s, nx, X = _prep(u, counts)
    if j == k:
        return dict(outer=0.0, inner=0.0)
    if n[j] == 0 or n[k] == 0:
        return dict(outer=np.inf, inner=np.inf, reason="unsampled")
    t = lr_threshold(u, counts, f_ref, alpha)
    jj, kk = int(np.flatnonzero(S == j)[0]), int(np.flatnonzero(S == k)[0])
    c = np.zeros(len(S)); c[jj] += 1; c[kk] -= 1
    if fit is None:
        fit, _ = mbar_fit(u, counts)
    fS0 = fit[S].copy()
    base = _Tilted(u, counts)
    margin = LN_EPS_MARGIN + 1e-12 * abs(t)
    best_inner = -np.inf; f_inner = None
    for cand in (np.nan_to_num(f_ref)[S], fS0):
        if base.val(cand) <= t - margin:
            val = cand[jj] - cand[kk]
            if val > best_inner:
                best_inner, f_inner = val, cand
    best_outer = np.inf; mu_best = None
    sk = s[k]
    # Search variable y: eps = 1/mu = s_k expit(y), tilted target v = s + eps c, with v_k = s_k expit(-y)
    # computed directly (no cancellation even when v_k ~ 1e-200).  v_j = s_j + eps (j != k).
    from scipy.special import expit
    def solve(y, fstart):
        eps = sk * expit(y)
        v = base.s.copy(); v[jj] = base.s[jj] + eps; v[kk] = sk * expit(-y)
        mu = 1.0 / eps
        obj = _Tilted(u, counts, v)
        fS, info = _newton(obj, fstart, tol=1e-13)
        Pf = obj.feasible_P(obj.pis(fS))
        outer = np.inf
        if Pf is not None:
            D = obj.dual(Pf)
            outer = mu * (t - D)
            outer = outer + abs(outer) * 1e-12 + mu * margin
        return fS, base.val(fS), outer, mu
    lo, hi = -40.0, 400.0   # y=-40: mu ~ e^40/s_k (near the fit); y=400: v_k ~ e^-400 s_k
    fS, lval, outer, mu = solve(lo, fS0)
    if outer < best_outer:
        best_outer, mu_best = outer, mu
    if lval <= t - margin and fS[jj] - fS[kk] > best_inner:
        best_inner, f_inner = fS[jj] - fS[kk], fS
    fstart = fS
    h_lo, h_hi, side = lval - t, np.nan, 0
    if fast:
        hi = 40.0
    for _ in range(iters):
        if fast and np.isfinite(h_hi) and h_lo < 0 < h_hi:   # Illinois step on h(y) = l(f_y) - t
            mid = (lo * h_hi - hi * h_lo) / (h_hi - h_lo)
            if not lo < mid < hi:
                mid = 0.5 * (lo + hi)
        else:
            mid = 0.5 * (lo + hi)
        fS, lval, outer, mu = solve(mid, fstart)
        if fast:
            h = lval - t
            if np.isfinite(h) and h <= -margin:
                lo, h_lo = mid, h
                if side == -1: h_hi *= 0.5
                side = -1
            else:
                hi, h_hi = mid, (h if np.isfinite(h) else np.nan)
                if side == 1: h_lo *= 0.5
                side = 1
        if outer < best_outer:
            best_outer, mu_best = outer, mu
        if np.isfinite(lval) and lval <= t - margin:
            if fS[jj] - fS[kk] > best_inner:
                best_inner, f_inner = fS[jj] - fS[kk], fS
            if not fast:
                lo = mid           # still inside the region: tilt harder
            fstart = fS
        elif not fast:
            hi = mid
        if best_outer - best_inner < (1e-7 if fast else 1e-10) * max(1, abs(best_outer)):
            break
    # The dual bound is unimodal in mu (convex), hence in y; the bisection above locates the
    # root of l(f_mu) = t only as far as the tilted minimiser is accurate, so also minimise the
    # outer bound directly by golden section in y (every evaluated y gives a valid bound).
    gr = (np.sqrt(5) - 1) / 2
    if fast and mu_best:
        e_ = min(max(1.0 / (mu_best * sk), 1e-17), 1 - 1e-12)
        yb = float(np.log(e_ / (1 - e_)))
        a_, b_ = yb - 3.0, yb + 3.0
    else:
        a_, b_ = -40.0, 60.0
    x1, x2 = b_ - gr * (b_ - a_), a_ + gr * (b_ - a_)
    def ob(y):
        nonlocal best_outer, mu_best
        _, _, o, m = solve(y, fS0)
        if o < best_outer:
            best_outer, mu_best = o, m
        return o
    o1, o2 = (ob(x1), ob(x2)) if not fast else (0.0, 0.0)
    for _ in range(0 if fast else 50):
        if o1 <= o2:
            b_, x2, o2 = x2, x1, o1
            x1 = b_ - gr * (b_ - a_); o1 = ob(x1)
        else:
            a_, x1, o1 = x1, x2, o2
            x2 = a_ + gr * (b_ - a_); o2 = ob(x2)
        if b_ - a_ < 1e-6:
            break
    # Improve the inner value by exact line searches from the best inner point (l is evaluated
    # directly, so every accepted point is a point of the region).
    if f_inner is not None and not fast:
        cands = []
        e_j = np.zeros(len(S)); e_j[jj] = 1.0
        e_k = np.zeros(len(S)); e_k[kk] = 1.0
        for d in (c, e_j, -e_k, f_inner - fS0):
            if not np.any(d) or c @ d <= 0:
                continue
            lam_ok, lam = 0.0, 1.0
            while lam < 1e8 and base.val(f_inner + lam * d) <= t - margin:
                lam_ok, lam = lam, 2 * lam
            a_, b_ = lam_ok, lam
            for _ in range(80):
                m_ = 0.5 * (a_ + b_)
                if base.val(f_inner + m_ * d) <= t - margin:
                    a_ = m_
                else:
                    b_ = m_
            cands.append(f_inner + a_ * d)
        for fc in cands:
            if base.val(fc) <= t - margin and fc[jj] - fc[kk] > best_inner:
                best_inner, f_inner = fc[jj] - fc[kk], fc
    fK = None
    if f_inner is not None:
        fK = np.full(K, np.nan); fK[S] = f_inner
    return dict(outer=float(best_outer), inner=float(best_inner), f_inner=fK, mu=mu_best, t=t)


def lr_intervals_ref(u, counts, f_ref, alpha, k):
    """For every j: outer and inner brackets of [min, max] of f_j - f_k over C_alpha.
    Returns arrays lo_outer <= lo_inner, hi_inner <= hi_outer."""
    u = np.asarray(u, float)
    K = u.shape[0]
    fit, _ = mbar_fit(u, counts)
    out = dict(lo_outer=np.zeros(K), lo_inner=np.zeros(K), hi_inner=np.zeros(K), hi_outer=np.zeros(K))
    for j in range(K):
        if j == k:
            continue
        a = lr_bracket(u, counts, f_ref, alpha, j, k, fit=fit)
        b = lr_bracket(u, counts, f_ref, alpha, k, j, fit=fit)
        out["hi_outer"][j], out["hi_inner"][j] = a["outer"], a["inner"]
        out["lo_outer"][j], out["lo_inner"][j] = -b["outer"], -b["inner"]
    return out


def envelopes_ref(u, s, k, A, B):
    """log W_lo, log W_hi on the grid for intervals A_j <= f*_j - f*_k <= B_j (A_k=B_k=0).
    W_lo = q_k / sum_j s_j e^{B_j} q_j,  W_hi = q_k / sum_j s_j e^{A_j} q_j  (centre-free form
    of W0*rho_lo, W0*rho_hi).  States with s_j = 0 are omitted."""
    u = np.asarray(u, float); s = np.asarray(s, float)
    S = np.flatnonzero(s > 0)
    A = np.asarray(A, float).copy(); B = np.asarray(B, float).copy()
    A[k] = B[k] = 0.0
    lq = -u
    with np.errstate(divide="ignore"):
        den_lo = logsumexp(np.log(s[S])[:, None] + B[S][:, None] + lq[S], axis=0)
        den_hi = logsumexp(np.log(s[S])[:, None] + A[S][:, None] + lq[S], axis=0)
    return lq[k] - den_lo, lq[k] - den_hi


def true_logW(u, s, k, fstar):
    S = np.flatnonzero(np.asarray(s) > 0)
    lq = -np.asarray(u, float)
    den = logsumexp(np.log(np.asarray(s)[S])[:, None] + np.asarray(fstar)[S][:, None] + lq[S], axis=0)
    return fstar[k] + lq[k] - den


def exact_f(u):
    return -logsumexp(-np.asarray(u, float), axis=1)


def certify_upper_ref(x_counts, s0, L, U, tau_lo, tau_hi, B, bets, delta, tol=1e-10):
    """Theorem M1(c).  x_counts: counts of validation draws per grid point (pooled over the
    states in the pool); s0, L, U: arrays on the grid; bets: lambda_r in (0, 1/B).
    Returns dict(status in {'abstain','none','ok'}, tau)."""
    s0 = np.asarray(s0, float); L = np.asarray(L, float); U = np.asarray(U, float)
    bets = np.asarray(bets, float)
    assert np.all(bets > 0) and np.all(bets < 1 / B)
    if np.any(L > U * (1 + 1e-12) + 1e-300):
        return dict(status="void", tau=None)
    if np.max(U * np.clip(s0 - tau_lo, 0, None)) > B:
        return dict(status="abstain", tau=None)
    idx = np.flatnonzero(np.asarray(x_counts) > 0)
    c = np.asarray(x_counts, float)[idx]
    s0i, Li, Ui = s0[idx], L[idx], U[idx]
    target = np.log(1 / delta)

    def logwealth(tau):
        z = Ui * np.clip(s0i - tau, 0, None) - Li * np.clip(tau - s0i, 0, None)
        lw = np.array([np.dot(c, np.log1p(-lam * z)) for lam in bets])
        return logsumexp(lw) - np.log(len(bets))

    if logwealth(tau_hi) < target:
        return dict(status="none", tau=None)
    if logwealth(tau_lo) >= target:
        return dict(status="ok", tau=float(tau_lo))
    a, b = tau_lo, tau_hi  # W(a) < 1/delta <= W(b)
    while b - a > tol * max(1.0, abs(b)):
        m = 0.5 * (a + b)
        if logwealth(m) >= target:
            b = m
        else:
            a = m
    return dict(status="ok", tau=float(b))
