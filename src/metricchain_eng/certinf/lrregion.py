"""Likelihood-ratio region of the label likelihood: simultaneous bounds with PROVEN outer ends (Phase III).

Setting (docs/engineering/phase3/VERIFICATION.md, sections 4 and 5).  Pooled independent draws x_n, n_j of them
from state j (the counts fixed before the draws), s_j = n_j / N over the sampled states, and

    l(f) = (1/N) sum_n ln sum_j s_j e^{f_j} q_j(x_n)  -  s . f ,

minus the logarithm of the label likelihood per draw, up to a constant.  For a reference point f_ref fixed
independently of these draws, the region

    C = { f : l(f) <= l(f_ref) + ln(1/alpha) / N }

contains the true free energies with probability at least 1 - alpha (Theorem B1 of the certified-MBAR division).
For a zero-sum contrast c and ANY theta > 0, ANY point y, and any number ``deficit`` with
inf_f [l(f) - theta c.f] >= l(y) - theta c.y - deficit,

    sup_{f in C} c . f   <=   c . y + ( level - l(y) + deficit ) / theta .                      (*)

The Phase II routine (``multistate.lr_intervals``) took ``deficit`` from an unproven assumption about where the
minimiser lies (findings F1 of both Phase III referees).  Here it comes from Lemma F: along every line the third
derivative of l is at most the oscillation of the direction times the second derivative, hence, with G the 1-norm
of the gradient of l(.) - theta c.(.) at y in a gauge (one coordinate fixed) and lam the smallest eigenvalue of
the Hessian in that gauge, if 2 G < lam then

    deficit = G r - (lam / 2) (e^{-r} + r - 1),      r = -ln(1 - 2 G / lam) .

Nothing else in this file is needed for validity: the search over theta and the Newton iterations only decide how
tight the bound is, and a bound is reported only at a point where the condition 2 G < lam was checked.  What is
NOT proven: the floating-point evaluation of l, of its gradient and of the eigenvalue (double precision, with
explicit margins but without directed rounding).
"""
from __future__ import annotations

import math

import numpy as np

_EPS = float(np.finfo(float).eps)


def _lobj(y, lq, ls, s, w):
    """l(y) = sum_n w_n ln sum_j s_j e^{y_j} q_j(x_n) - s . y  (w sums to one), the vector pbar = sum_n w_n pi(x_n),
    the Hessian diag(pbar) - sum_n w_n pi pi', and the per-row log-sums."""
    a = lq + (ls + y)
    amax = a.max(axis=1)
    e = np.exp(a - amax[:, None])
    se = e.sum(axis=1)
    pi = e / se[:, None]
    lse = amax + np.log(se)
    pbar = w @ pi
    return float(w @ lse - s @ y), pbar, np.diag(pbar) - (pi.T * w) @ pi, lse


def _newton(y, b, lq, ls, s, w, gz, iters=200):
    """Minimise l(y) - (b - s) . y  (stationarity: pbar(y) = b) by damped Newton with the coordinate gz fixed, then
    polish with full steps while the gradient shrinks.  Returns (y, pbar, H, lse, converged)."""
    idx = np.array([i for i in range(len(y)) if i != gz])
    d = b - s

    def state(v):
        val, pbar, H, lse = _lobj(v, lq, ls, s, w)
        return val - float(d @ v), pbar, H, lse

    y = y.copy()
    val, pbar, H, lse = state(y)
    ok = False
    for _ in range(iters):
        g = (pbar - b)[idx]
        try:
            step = np.linalg.solve(H[np.ix_(idx, idx)], -g)
        except np.linalg.LinAlgError:
            return y, pbar, H, lse, False
        dec = float(-g @ step)
        if not (math.isfinite(dec) and dec >= 0.0 and np.all(np.isfinite(step))):
            return y, pbar, H, lse, False
        if dec < 1e-13 * (1.0 + abs(val)) * 1e-2 or dec < 1e-20:
            ok = True
            break
        t = 1.0
        while True:
            yn = y.copy()
            yn[idx] += t * step
            vn, pn, Hn, ln_ = state(yn)
            if math.isfinite(vn) and vn <= val - 0.25 * t * dec:
                break
            t *= 0.5
            if t < 1e-9:
                break
        if t < 1e-9:                                   # no measurable decrease: at the rounding floor, or lost
            ok = dec < 1e-9 * (1.0 + abs(val))
            break
        y, val, pbar, H, lse = yn, vn, pn, Hn, ln_
    if not ok:
        return y, pbar, H, lse, False
    for _ in range(6):                                 # polish: full Newton steps while the gradient shrinks
        g = (pbar - b)[idx]
        G = float(np.sum(np.abs(g)))
        if G < 4 * _EPS:
            break
        try:
            step = np.linalg.solve(H[np.ix_(idx, idx)], -g)
        except np.linalg.LinAlgError:
            break
        yn = y.copy()
        yn[idx] += step
        if not np.all(np.isfinite(yn)):
            break
        vn, pn, Hn, ln_ = state(yn)
        if not float(np.sum(np.abs((pn - b)[idx]))) < 0.5 * G:
            break
        y, val, pbar, H, lse = yn, vn, pn, Hn, ln_
    return y, pbar, H, lse, True


def floor_deficit(grad, H, gz):
    """Lemma F.  ``grad``, ``H``: gradient and Hessian at a point y of a function g(.) = l(.) - d . (.), d of zero
    sum; gz: the gauge coordinate.  Returns a number D >= 0 with inf g >= g(y) - D, or inf when the condition
    2 G < lam cannot be established (margins for the rounding of the eigenvalue and of the gradient included)."""
    idx = np.array([i for i in range(len(grad)) if i != gz])
    G = float(np.sum(np.abs(grad[idx]))) * (1.0 + 8 * _EPS) + 8 * _EPS * len(idx)
    try:
        lam = float(np.linalg.eigvalsh(H[np.ix_(idx, idx)])[0])
    except np.linalg.LinAlgError:
        return math.inf
    lam -= 64 * _EPS * len(idx)                        # margin for the rounding of H and of its smallest eigenvalue
    if not (math.isfinite(lam) and lam > 0.0 and 2.0 * G < lam):
        return math.inf
    r = -math.log1p(-2.0 * G / lam)
    return max(0.0, G * r - 0.5 * lam * (math.expm1(-r) + r)) * (1.0 + 8 * _EPS)


class Region:
    """The likelihood-ratio region of one pooled sample.  ``logq[n, j] = ln q_j(x_n)`` (``-inf`` allowed),
    ``counts[j]`` draws from state j, ``f_ref`` fixed independently of these draws, ``weights``: multiplicities of
    the rows when equal draws are stored once.  ``usable`` is False when nothing can be claimed (fewer than two
    sampled states, a reference that is not finite, no finite fit)."""

    def __init__(self, logq, counts, f_ref, alpha, weights=None):
        logq = np.asarray(logq, dtype=float)
        counts = np.asarray(counts, dtype=float)
        self.K = logq.shape[1]
        self.act = np.flatnonzero(counts > 0)
        self.usable = False
        fr = np.asarray(f_ref, dtype=float)
        if not (0.0 < alpha < 1.0) or len(self.act) < 2 or not np.all(np.isfinite(fr[self.act])):
            return
        N = float(counts.sum())
        self.s = counts[self.act] / N
        self.ls = np.log(self.s)
        self.lq = logq[:, self.act]
        self.w = (np.full(len(self.lq), 1.0 / len(self.lq)) if weights is None
                  else np.asarray(weights, dtype=float) / float(np.sum(weights)))
        self.fr = fr[self.act]
        self.extra = math.log(1.0 / alpha) / N
        _, _, _, self.lse_ref = _lobj(self.fr, self.lq, self.ls, self.s, self.w)
        self.gz = int(np.argmax(self.s))
        y, pbar, H, lse, ok = _newton(self.fr, self.s, self.lq, self.ls, self.s, self.w, self.gz)
        if not ok:
            return
        self.f_hat, self.H_hat = y, H
        self.gap = self.slack(y, lse)[0]               # level - l(f_hat) > 0: the fit is a point of the region
        self.usable = bool(self.gap > 0.0)

    def slack(self, y, lse):
        """(level - l(y), a bound of its rounding error): differences are taken row by row to avoid cancellation."""
        d = self.lse_ref - lse
        t2 = self.s @ (self.fr - y)
        val = float(self.w @ d) - float(t2) + self.extra
        err = 16 * _EPS * (float(self.w @ np.abs(d)) + float(self.s @ np.abs(self.fr - y)) + self.extra
                           + _EPS * float(self.w @ (np.abs(self.lse_ref) + np.abs(lse))))
        return val, err

    def contrast_upper(self, c, details=False):
        """An upper bound of sup over the region of c . f for a contrast c over the sampled states (zero sum),
        by (*) with the proven deficit; inf when no bound could be established.  ``details``: also the largest
        value of c . f found at a point of the region (a lower bound of the supremum) and the multiplier used."""
        c = np.asarray(c, dtype=float)
        if not self.usable or abs(float(c.sum())) > 1e-12 or not np.any(c != 0):
            return (math.inf, -math.inf, math.nan) if details else math.inf
        s = self.s
        neg = np.flatnonzero(c < 0)
        ratios = s[neg] / -c[neg]
        cap = float(ratios.min())                      # the tilted target s + theta c must stay positive
        istar = int(neg[int(np.argmin(ratios))])
        idx = np.array([i for i in range(len(s)) if i != self.gz])
        ci = c[idx]
        try:
            r = float(ci @ np.linalg.solve(self.H_hat[np.ix_(idx, idx)], ci))
        except np.linalg.LinAlgError:
            r = math.nan
        theta0 = math.sqrt(2.0 * self.gap / r) if (math.isfinite(r) and r > 0) else 0.25 * cap
        t = math.log(theta0 / (cap - theta0)) if theta0 < 0.999 * cap else 5.0

        def expit(v):
            return 1.0 / (1.0 + math.exp(-v)) if v >= 0 else math.exp(v) / (1.0 + math.exp(v))

        best, inner, theta_best = math.inf, float(c @ self.f_hat), math.nan
        lo_t, lo_sl, lo_y = -math.inf, self.gap, self.f_hat          # theta = 0: the fit, inside the region
        hi_t, hi_sl = math.inf, None
        solved = [(-math.inf, self.f_hat)]
        side = 0
        for _ in range(80):
            theta = cap * expit(t)
            b = s + theta * c
            b[istar] = s[istar] * expit(-t) if abs(-c[istar] * cap - s[istar]) <= 1e-15 * s[istar] else b[istar]
            start = min(solved, key=lambda q: abs(q[0] - t) if math.isfinite(q[0]) else 1e300)[1]
            ok = bool(theta > 0.0 and np.all(b > 0.0))
            if ok:
                y, pbar, H, lse, ok = _newton(start, b, self.lq, self.ls, s, self.w, self.gz)
            if ok:
                sl, err = self.slack(y, lse)
                dfc = floor_deficit(pbar - b, H, self.gz)
                if math.isfinite(dfc):
                    cy = float(c @ y)
                    bound = cy + (sl + err + dfc) / theta
                    bound += 8 * _EPS * (abs(cy) + abs(bound))
                    if bound < best:
                        best, theta_best = bound, theta
                    solved.append((t, y))
                    if sl - err >= 0.0:
                        inner = max(inner, cy)
                        lo_t, lo_sl, lo_y = t, sl, y
                    else:
                        hi_t, hi_sl = t, sl
                    if abs(sl) <= 1e-7 * self.gap:
                        break
                else:
                    ok = False
            if not ok:
                hi_t, hi_sl = t, None
            if math.isfinite(hi_t) and math.isfinite(lo_t) and hi_t - lo_t < 1e-7:
                break
            # next multiplier
            if not math.isfinite(hi_t):                               # not bracketed yet: move outwards
                step = 1.0
                if math.isfinite(lo_t) and lo_sl < self.gap:
                    th = cap * expit(lo_t)
                    ext = th * math.sqrt(self.gap / max(self.gap - lo_sl, 1e-300)) * 1.02     # quadratic model
                    if ext < 0.999 * cap:
                        step = min(4.0, max(0.05, math.log(ext / (cap - ext)) - lo_t))
                    else:
                        step = 2.0
                t = (lo_t if math.isfinite(lo_t) else t) + step
                if t > 700.0:
                    break
            elif not math.isfinite(lo_t):                             # everything tried is outside: move inwards
                if hi_sl is not None:
                    th = cap * expit(hi_t)
                    ext = th * math.sqrt(self.gap / (self.gap - hi_sl)) * 0.98               # quadratic model
                    t = min(hi_t - 0.05, math.log(ext / (cap - ext)))
                else:
                    t = hi_t - 2.0
                if t < -700.0:
                    break
            elif hi_sl is None or side > 2:                           # bisection
                t = 0.5 * (lo_t + hi_t)
                side = 0
            else:                                                     # regula falsi on the slack
                t_new = lo_t + (hi_t - lo_t) * lo_sl / (lo_sl - hi_sl)
                width = hi_t - lo_t
                t = min(max(t_new, lo_t + 0.02 * width), hi_t - 0.02 * width)
                side += 1
        return (best, inner, theta_best) if details else best

    def pair_upper(self, j, k, details=False):
        """Upper bound of sup over the region of f_j - f_k (indices of the original states)."""
        jj, kk = np.flatnonzero(self.act == j), np.flatnonzero(self.act == k)
        if not self.usable or len(jj) == 0 or len(kk) == 0:
            return (math.inf, -math.inf, math.nan) if details else math.inf
        c = np.zeros(len(self.act))
        c[jj[0]], c[kk[0]] = 1.0, -1.0
        return self.contrast_upper(c, details=details)


def _connected(finite, k):
    """States and rows connected to state k: two states are linked when some row has positive density under both.
    The label likelihood separates over such components, and the draws of the states of a component lie on its
    rows, so the sub-sample of a component is itself a stratified sample to which Theorem R applies."""
    comp = np.zeros(finite.shape[1], dtype=bool)
    comp[k] = True
    rows = np.zeros(finite.shape[0], dtype=bool)
    while True:
        r = finite[:, comp].any(axis=1)
        c = finite[r].any(axis=0) | comp
        if np.array_equal(r, rows) and np.array_equal(c, comp):
            return comp, rows
        rows, comp = r, c


def lr_intervals(logq, counts, f_ref, alpha, k, weights=None):
    """Simultaneous intervals  lo[k, j] <= f*_j - f*_k <= hi[k, j]  for all sampled j, failing with probability at
    most alpha, from the likelihood-ratio region with reference f_ref (fixed independently of these draws; counts
    fixed before the draws).  Same interface and conventions as ``multistate.lr_intervals`` of Phase II, which this
    replaces: every finite end is a proven outer bound of the region (module docstring), the multiplier is found
    by a one-dimensional root search instead of a fixed grid, and nothing restricts how far the minimisers may lie
    from the reference.  States that no draw connects to k (no row with positive density under both, directly or
    through other states) keep unbounded ends, and the region is that of the states connected to k.  Entries not
    involving k are left unbounded."""
    logq = np.asarray(logq, dtype=float)
    K = logq.shape[1]
    lo, hi = np.full((K, K), -np.inf), np.full((K, K), np.inf)
    np.fill_diagonal(lo, 0.0)
    np.fill_diagonal(hi, 0.0)
    counts = np.asarray(counts, dtype=float)
    if not counts[k] > 0:
        return lo, hi
    w = np.ones(len(logq)) if weights is None else np.asarray(weights, dtype=float)
    finite = np.isfinite(logq) & (counts > 0)[None, :] & (w > 0)[:, None]
    comp, rows = _connected(finite, k)
    if comp.sum() < 2:
        return lo, hi
    cc = np.where(comp, counts, 0.0)
    reg = Region(logq[rows], cc, f_ref, alpha, w[rows])
    if not reg.usable:
        return lo, hi
    for j in reg.act:
        if j == k:
            continue
        up, down = reg.pair_upper(j, k), -reg.pair_upper(k, j)
        if not down <= up:                                         # cannot happen for valid bounds: claim nothing
            up, down = math.inf, -math.inf
        hi[k, j], lo[k, j] = up, down
        lo[j, k], hi[j, k] = -up, -down
    return lo, hi
