"""Phase III: code shared by the experiments of this directory (designs and predictions: PREDICTIONS.md).

Certified statements are computed with the Phase II library (``metricchain_eng.certinf.multistate``), unchanged;
this file adds what the comparisons need: baselines that are not certificates (multistate estimate with its
asymptotic and bootstrap limits), exact binomial limits, the product test with exact free energies, samplers
(independent draws; Metropolis chains on the grid), and a variant of the likelihood-ratio intervals whose
numerical step has a proven floor (``lr_intervals_proven``; docs/engineering/phase3/VERIFICATION.md).
"""
from __future__ import annotations

import math
import os
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy.special import logsumexp
from scipy.stats import beta as _beta

from metricchain_eng.certinf.multistate import (_label_objective, _log_wealth_w, _min_tilted, certify_upper_pooled,
                                                weight_envelopes)
# The registered experiments A-D, G and the post hoc H, B2 were run with the Phase II interval routine; it is kept
# under this name in the library so that they can be reproduced (the library's ``lr_intervals`` is now the proven
# routine of ``lrregion``; pass ``intervals=lrregion.lr_intervals`` to ``prepare`` to use it).
from metricchain_eng.certinf.multistate import lr_intervals_phase2 as lr_intervals

M = 1000
SEED = 20261129
ALPHA_F, DELTA_P, DELTA_1 = 0.02, 0.03, 0.05
Z95 = 1.6448536269514722
MODELS = {"R10": dict(h=10.0, kappa=1500.0), "R14": dict(h=14.0, kappa=2200.0)}
LEFT6 = (0.30, 0.35, 0.40, 0.44, 0.47, 0.50)
W12 = LEFT6 + (0.53, 0.56, 0.60, 0.65, 0.70, 0.75)
X = (np.arange(M) + 0.5) / M
EVENTS = {"barrier": ((X >= 0.45) & (X <= 0.55)).astype(float), "right": (X > 0.5).astype(float)}


def make_model(h, kappa, centres):
    """ln q[x, j] on the grid: state 0 the target, then one harmonic window per centre; P[x, j] normalised."""
    V = h * ((X - 0.25) * (X - 0.75) / 0.0625) ** 2 + 2.0 * X
    lq = np.empty((M, 1 + len(centres)))
    lq[:, 0] = -V
    for j, c in enumerate(centres, 1):
        lq[:, j] = -V - 0.5 * kappa * (X - c) ** 2
    P = np.exp(lq - lq.max(axis=0))
    P /= P.sum(axis=0)
    return lq, P


def gam(gamma):
    e = 0.5 * math.log(gamma)
    return math.exp(-e), math.exp(e)


def tilt(u, lam, ups):
    """Largest probability of an event in the class when the model state gives it probability u."""
    return ups * u / (ups * u + lam * (1.0 - u))


def draw(rng, P, n):
    """Counts C[j, x] of n[j] independent draws of state j."""
    return np.stack([rng.multinomial(int(nj), P[:, j]) if nj > 0 else np.zeros(P.shape[0], dtype=np.int64)
                     for j, nj in enumerate(n)]).astype(float)


def cp_upper(k, n, delta):
    """Clopper-Pearson upper limit for a binomial probability (k hits in n independent draws)."""
    if n <= 0 or k >= n:
        return 1.0
    return float(_beta.ppf(1.0 - delta, k + 1, n - k))


def summary(values, usable, truth):
    """Median and 90th percentile of bound/truth over all runs (an unusable run counts as its trivial value),
    fraction of wrong usable bounds, fraction of unusable runs."""
    v = np.asarray(values, dtype=float)
    u = np.asarray(usable, dtype=bool)
    return dict(median_ratio=float(np.median(v) / truth), q90_ratio=float(np.quantile(v, 0.9) / truth),
                wrong=float(np.mean(u & (v < truth * (1 - 1e-9)))), unusable=float(np.mean(~u)),
                median_ratio_usable=float(np.median(v[u]) / truth) if u.any() else None, runs=int(v.size))


# ---------------------------------------------------------------------------------------------
# The multistate estimate (not a certificate): fit, event probabilities, asymptotic and bootstrap limits
# ---------------------------------------------------------------------------------------------
def fit(lq, n, w, f_init=None, tol=1e-11, iters=200):
    """Minimiser of the label objective (the multistate estimating equations) by damped Newton: rows lq[i, :] with
    multiplicities w[i]; n[j] draws came from state j.  f = 0 at the first sampled state, nan at unsampled ones."""
    n = np.asarray(n, dtype=float)
    act = np.flatnonzero(n > 0)
    out = np.full(len(n), np.nan)
    keep = w > 0
    lqa = lq[keep][:, act]
    ww = w[keep] / w[keep].sum()
    s = n[act] / n.sum()
    ls = np.log(s)
    f = np.zeros(len(act))
    if f_init is not None and np.all(np.isfinite(f_init[act])):
        f = f_init[act] - f_init[act][0]
    if len(act) > 1:
        val, g, H = _label_objective(f, lqa, ls, s, ww)
        for _ in range(iters):
            if float(np.max(np.abs(g[1:]))) < tol:
                break
            try:
                step = np.linalg.solve(H[1:, 1:], -g[1:])
            except np.linalg.LinAlgError:
                step = -g[1:]
            dec = float(-g[1:] @ step)
            if not (math.isfinite(dec) and dec > 0):
                step, dec = -g[1:], float(g[1:] @ g[1:])
            t, ok = 1.0, False
            while t >= 1e-10:
                fn = f.copy()
                fn[1:] += t * step
                vn, gn, Hn = _label_objective(fn, lqa, ls, s, ww)
                if math.isfinite(vn) and vn <= val - 1e-4 * t * dec:
                    ok = True
                    break
                t *= 0.5
            if not ok:
                break
            f, val, g, H = fn, vn, gn, Hn
    out[act] = f
    return out


def mbar_events(lq, C, events, f_init=None, with_se=True, target=0):
    """Multistate estimate of the probabilities of ``events`` under the (sampled) target state, from counts
    C[j, x]; with the delta-method standard error of the logarithm (asymptotic covariance of Kong et al. /
    Shirts and Chodera in its K x K form, the event as an additional unsampled state)."""
    n = C.sum(axis=1)
    c = C.sum(axis=0)
    keep = c > 0
    fh = fit(lq, n, c, f_init)
    act = np.flatnonzero(n > 0)
    k = int(np.flatnonzero(act == target)[0])
    lqa = lq[keep][:, act]
    ck = c[keep]
    W = np.exp(fh[act] + lqa - logsumexp(np.log(n[act]) + fh[act] + lqa, axis=1)[:, None])   # p_j / (N m) at the draws
    res = []
    for f in events:
        wk = W[:, k] * f[keep]
        p = float(ck @ wk)
        if not with_se:
            res.append(p)
            continue
        if p <= 0:
            res.append((0.0, math.inf))
            continue
        Wa = np.column_stack([W, wk / p])
        O = (Wa.T * ck) @ Wa
        ev, V = np.linalg.eigh(O)
        A = (V * np.sqrt(np.clip(ev, 0.0, None))) @ V.T
        Nd = np.concatenate([n[act], [0.0]])
        Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
        res.append((p, math.sqrt(max(float(Th[k, k] + Th[-1, -1] - 2 * Th[k, -1]), 0.0))))
    return res, fh


def mbar_boot(rng, lq, C, events, fh, B=200, q=0.95):
    """Percentile bootstrap (stratified by state) of the multistate estimates: the q-quantile for each event."""
    n = C.sum(axis=1).astype(int)
    out = np.empty((B, len(events)))
    for b in range(B):
        Cb = np.stack([rng.multinomial(n[j], C[j] / n[j]) if n[j] > 0 else np.zeros(C.shape[1], dtype=np.int64)
                       for j in range(len(n))]).astype(float)
        out[b] = mbar_events(lq, Cb, events, fh, with_se=False)[0]
    return np.quantile(out, q, axis=0)


# ---------------------------------------------------------------------------------------------
# Certified methods (Phase II library; here only the bookkeeping of pilots, pools and events)
# ---------------------------------------------------------------------------------------------
def target_cert(c0, f, lam, ups, delta=DELTA_1):
    """Product test on draws of the target state alone (counts c0 on the grid), bracket [0, 1]: for an indicator
    nothing has to be tuned, so no pilot is needed."""
    n = len(f)
    b = certify_upper_pooled(f, np.full(n, lam), np.full(n, ups), ups * float(f.max()), 0.0, 1.0, delta, weights=c0)
    return b.value, b.status


def oracle_cert(lq, C, f, lam, ups, delta=DELTA_1):
    """The pooled product test with the exact free energies and the exact bound: what an envelope method would give
    if the normalising constants were known."""
    n = C.sum(axis=1)
    fstar = -logsumexp(lq, axis=0)
    point = fstar[None, :] - fstar[:, None]
    Lg, Ug = weight_envelopes(lq, n, fstar, 0, point, point, lam, ups)
    b = certify_upper_pooled(f, Lg, Ug, float(np.max(Ug * f)), 0.0, 1.0, delta, weights=C.sum(axis=0))
    return b.value, b.status


def prepare(lq, Cp, Cv, alpha_f=ALPHA_F, intervals=lr_intervals, f0=None):
    """Everything of Theorem M1 that does not depend on the event: the pilot's centre, the likelihood-ratio
    intervals of the validation draws (certified) and of the pilot draws (used only to size the declared bound).
    Cp, Cv: counts [state, grid point] of the pilot and validation parts, any allocation."""
    t0 = time.process_time()
    n_p, n_v = Cp.sum(axis=1), Cv.sum(axis=1)
    f0 = fit(lq, n_p, Cp.sum(axis=0)) if f0 is None else np.asarray(f0, dtype=float)   # f0 given: post hoc control only
    use = (n_v > 0) & np.isfinite(f0)
    f0z = np.where(np.isfinite(f0), f0, 0.0)
    pr = dict(lq=lq, Cp=Cp, Cv=Cv, n_p=n_p, n_v=n_v, f0=f0z, use=use, ok=bool(use[0]))
    if pr["ok"]:
        wv, wp = Cv[use].sum(axis=0), Cp[use].sum(axis=0)
        pr["lr_v"] = intervals(lq[wv > 0], np.where(use, n_v, 0.0), f0z, alpha_f, 0, weights=wv[wv > 0])
        pr["lr_p"] = intervals(lq[wp > 0], np.where(use, n_p, 0.0), f0z, alpha_f, 0, weights=wp[wp > 0])
        S = np.flatnonzero(use)
        d0 = f0z[S] - f0z[0]
        lo, hi = pr["lr_v"][0][0, S] - d0, pr["lr_v"][1][0, S] - d0
        pr["half_width"] = float(np.max(0.5 * (hi - lo)[S != 0])) if len(S) > 1 else 0.0
    pr["seconds"] = time.process_time() - t0
    return pr


def evaluate(pr, events, envs, pool=None, delta=DELTA_P, mult=2.0, rehearse=False):
    """Certified upper bounds {(event, envelope): (value, status)} for the pool of states ``pool`` (default: all
    states with validation draws).  ``rehearse``: the same computation on the pilot draws with the pilot's own
    intervals - a prediction, not a certificate - used to choose a pool before the validation draws are looked at."""
    lq = pr["lq"]
    K = lq.shape[1]
    keys = [(e, g) for e in range(len(events)) for g in range(len(envs))]
    if not pr["ok"]:
        return {q: (1.0, "abstain:target") for q in keys}
    S = np.flatnonzero(pr["use"]) if pool is None else np.array([j for j in pool if pr["use"][j]], dtype=int)
    C = pr["Cp"] if rehearse else pr["Cv"]
    cnt = pr["n_p"] if rehearse else pr["n_v"]
    wS = C[S].sum(axis=0)
    out = {}
    if len(S) == 1:                                            # the target alone: no free energies
        for e, f in enumerate(events):
            for g, (lam, ups) in enumerate(envs):
                out[(e, g)] = target_cert(wS, f, lam, ups, DELTA_1)
        return out
    f0 = pr["f0"]
    cS = np.zeros(K)
    cS[S] = cnt[S]
    point = f0[None, :] - f0[:, None]
    iv = pr["lr_p"] if rehearse else pr["lr_v"]
    hl = pr["lr_p"][0][0, S] - (f0[S] - f0[0])
    hl[S == 0] = 0.0
    c = 2.0 * math.exp(mult * max(0.0, float(np.max(-hl)))) if np.all(np.isfinite(hl)) else 8.0
    for g, (lam, ups) in enumerate(envs):
        _, Ug0 = weight_envelopes(lq, cS, f0, 0, point, point, lam, ups)       # pilot quantities, whole grid
        Lg, Ug = weight_envelopes(lq, cS, f0, 0, iv[0], iv[1], lam, ups)
        for e, f in enumerate(events):
            big = c * float(np.max(Ug0 * f))
            if not np.all(np.isfinite(Ug)) or float(np.max(Ug * f)) > big:
                out[(e, g)] = (1.0, "abstain:bound")
                continue
            b = certify_upper_pooled(f, Lg, Ug, big, 0.0, 1.0, delta, weights=wS)
            out[(e, g)] = (b.value, b.status)
    return out


# ---------------------------------------------------------------------------------------------
# Post hoc (dated note of 2026-11-28, about 22:50 UTC, in PREDICTIONS.md): the one-sided summand
# ---------------------------------------------------------------------------------------------
def certify_upper_mass(f, U0, big, lam, ups, delta, weights):
    """Product test for an event indicator f with the summand

        z_tau(x) = U0(x) f(x) (ups - (ups - lam) tau) - lam tau .

    Division 9's Proposition E5 (their MATHEMATICS_PHASE3.md), extended to the density-ratio class [lam, ups] around
    the target (docs/engineering/phase3/VERIFICATION.md, Theorem M1''): the density ratio W of the target to the
    sampling mixture has mean one under the mixture, so  sum_n E[W f (ups - (ups - lam) tau) - lam tau] = N Psi(tau),
    the mean of the summand of Theorem M1, and only an UPPER envelope U0 >= W ON THE EVENT is needed.  ``big``: fixed
    before the draws, a bound of ups U0 f over the whole space (the caller abstains otherwise).  Returns (value,
    status); the value bounds the largest probability of the event in the class."""
    f, U0, w = (np.asarray(v, dtype=float) for v in (f, U0, weights))
    on = f > 0
    if not (0.0 < delta < 1.0 and math.isfinite(big) and big > 0 and np.all(np.isfinite(U0[on]))):
        return 1.0, "void"
    uf = np.where(on, U0 * f, 0.0)
    if float(np.max(ups * uf)) > big * (1 + 1e-12):
        return 1.0, "void"
    target = math.log(1.0 / delta)

    def lw(tau):
        return _log_wealth_w(uf * (ups - (ups - lam) * tau) - lam * tau, big, w)

    if not lw(1.0) >= target:
        return 1.0, "trivial"
    if lw(0.0) >= target:
        return 0.0, "certified"
    a, b = 0.0, 1.0
    for _ in range(60):
        mid = 0.5 * (a + b)
        if lw(mid) >= target:
            b = mid
        else:
            a = mid
    return float(b), "certified"


def evaluate_mass(pr, events, envs, delta=DELTA_P, mult=2.0):
    """``evaluate`` (all states pooled) with the one-sided summand: same pilot centre, same intervals, same declared
    bound and abstention rule, same bets; only the summand differs, and only the upper envelope on the event enters."""
    lq = pr["lq"]
    K = lq.shape[1]
    keys = [(e, g) for e in range(len(events)) for g in range(len(envs))]
    if not pr["ok"]:
        return {q: (1.0, "abstain:target") for q in keys}
    S = np.flatnonzero(pr["use"])
    if len(S) == 1:
        return evaluate(pr, events, envs, delta=delta, mult=mult)
    wS = pr["Cv"][S].sum(axis=0)
    f0 = pr["f0"]
    cS = np.zeros(K)
    cS[S] = pr["n_v"][S]
    point = f0[None, :] - f0[:, None]
    hl = pr["lr_p"][0][0, S] - (f0[S] - f0[0])
    hl[S == 0] = 0.0
    c = 2.0 * math.exp(mult * max(0.0, float(np.max(-hl)))) if np.all(np.isfinite(hl)) else 8.0
    _, U00 = weight_envelopes(lq, cS, f0, 0, point, point, 1.0, 1.0)
    _, U0 = weight_envelopes(lq, cS, f0, 0, pr["lr_v"][0], pr["lr_v"][1], 1.0, 1.0)
    out = {}
    for g, (lam, ups) in enumerate(envs):
        for e, f in enumerate(events):
            big = c * ups * float(np.max(U00 * f))
            on = f > 0
            if not np.all(np.isfinite(U0[on])) or ups * float(np.max(U0[on] * f[on])) > big:
                out[(e, g)] = (1.0, "abstain:bound")
                continue
            out[(e, g)] = certify_upper_mass(f, U0, big, lam, ups, delta, wS)
    return out


def oracle_cert_mass(lq, C, f, lam, ups, delta=DELTA_1):
    """``oracle_cert`` with the one-sided summand: exact free energies, exact bound, no pilot."""
    n = C.sum(axis=1)
    fstar = -logsumexp(lq, axis=0)
    point = fstar[None, :] - fstar[:, None]
    _, W = weight_envelopes(lq, n, fstar, 0, point, point, 1.0, 1.0)
    return certify_upper_mass(f, W, ups * float(np.max(W * f)), lam, ups, delta, C.sum(axis=0))


# ---------------------------------------------------------------------------------------------
# The numerical step of the likelihood-ratio intervals, with a proven floor
# ---------------------------------------------------------------------------------------------
def proven_floor(f, d, lq, ls, s, w):
    """A lower bound of inf_y [l(y) - d.y] that holds for every y, from the value, gradient and Hessian at f.

    Along any line the third derivative of l is at most (oscillation of the direction) x (second derivative)
    in absolute value (third cumulant of a bounded variable), so for y = f + e with e[0] = 0 and r = osc(e):
        g(y) >= g(f) + grad.e + e'He (exp(-r) + r - 1) / r^2 >= g(f) - G r + (lmin / 4)(exp(-r) + r - 1),
    G the 1-norm of the gradient and lmin the smallest eigenvalue of the Hessian in the gauge e[0] = 0.  The
    right side is minimised over r >= 0 in closed form when 4 G < lmin; otherwise nothing is claimed."""
    val, g, H = _label_objective(f, lq, ls, s, w)
    val -= d @ f
    g = g - d
    G = float(np.sum(np.abs(g[1:])))
    lmin = float(np.linalg.eigvalsh(H[1:, 1:])[0])
    if not (lmin > 1e-10 and 4.0 * G < lmin):
        return -math.inf
    r = -math.log1p(-4.0 * G / lmin)
    return val - (G * r - 0.25 * lmin * (math.expm1(-r) + r)) - 1e-13


def lr_intervals_proven(logq, counts, f_ref, alpha, k, weights=None):
    """``multistate.lr_intervals`` with the same search, but every dual bound is computed from ``proven_floor`` at
    the point the search returns, instead of the search's own estimate of the infimum."""
    logq = np.asarray(logq, dtype=float)
    counts = np.asarray(counts, dtype=float)
    K = logq.shape[1]
    lo, hi = np.full((K, K), -np.inf), np.full((K, K), np.inf)
    np.fill_diagonal(lo, 0.0)
    np.fill_diagonal(hi, 0.0)
    act = np.flatnonzero(counts > 0)
    N = float(counts.sum())
    if not (0 < alpha < 1) or len(act) < 2 or not counts[k] > 0:
        return lo, hi
    s = counts[act] / N
    ls = np.log(s)
    lq = logq[:, act]
    w = np.full(len(lq), 1.0 / len(lq)) if weights is None else np.asarray(weights, dtype=float) / float(np.sum(weights))
    fr = np.asarray(f_ref, dtype=float)[act]
    level = _label_objective(fr, lq, ls, s, w)[0] + math.log(1.0 / alpha) / N
    zero = np.zeros(len(act))
    l_est, f_hat = _min_tilted(fr, zero, lq, ls, s, w)
    if not math.isfinite(l_est):
        return lo, hi
    l_hat = proven_floor(f_hat, zero, lq, ls, s, w)
    l_fit, _, H = _label_objective(f_hat, lq, ls, s, w)
    if not (math.isfinite(l_hat) and l_fit <= level):
        return lo, hi
    gap = max(level - l_hat, 1e-300)
    kk = int(np.flatnonzero(act == k)[0])

    def top(c):
        neg = np.flatnonzero(c < 0)
        mu_min = float(np.max(-c[neg] / s[neg])) * (1 + 1e-9)
        try:
            r = float(c[1:] @ np.linalg.solve(H[1:, 1:], c[1:]))
        except np.linalg.LinAlgError:
            r = math.nan
        guess = math.sqrt(r / (2 * gap)) if (math.isfinite(r) and r > 0) else 10 * mu_min
        best, start, worse = math.inf, f_hat, 0
        grid = guess * np.exp(np.linspace(2.5, -2.5, 41))
        for mu in grid[grid > mu_min * (1 + 1e-6)]:
            v, fm = _min_tilted(start, c / mu, lq, ls, s, w)
            if not math.isfinite(v):
                break
            u = mu * (level - proven_floor(fm, c / mu, lq, ls, s, w))
            if not math.isfinite(u):
                break
            worse = worse + 1 if u >= best else 0
            best = min(best, u)
            start = fm
            if worse >= 3:
                break
        return best

    for jj, j in enumerate(act):
        if j == k:
            continue
        c = np.zeros(len(act))
        c[jj], c[kk] = 1.0, -1.0
        up, down = top(c), -top(-c)
        hi[k, j], lo[k, j] = up, down
        lo[j, k], hi[j, k] = -up, -down
    return lo, hi


# ---------------------------------------------------------------------------------------------
# Correlated samplers on the grid
# ---------------------------------------------------------------------------------------------
def metropolis(rng, logp, steps, x0, width=10, p_global=0.0):
    """Metropolis chains on the grid, one per entry of x0, run in parallel: trajectories [chain, step] (int16).
    Proposal: a uniform step of 1..width grid points either way; with probability p_global a uniform grid point
    instead.  Both are symmetric, so the chain is reversible for exp(logp); proposals off the grid are rejected."""
    R, m = len(x0), len(logp)
    x = np.asarray(x0, dtype=np.int64).copy()
    out = np.empty((R, steps), dtype=np.int16)
    block = 4096
    for t0 in range(0, steps, block):
        nb = min(block, steps - t0)
        d = rng.integers(1, width + 1, size=(nb, R)) * (2 * rng.integers(0, 2, size=(nb, R)) - 1)
        lu = np.log(rng.random((nb, R)))
        if p_global > 0:
            gl = rng.random((nb, R)) < p_global
            gy = rng.integers(0, m, size=(nb, R))
        for i in range(nb):
            y = x + d[i]
            if p_global > 0:
                y = np.where(gl[i], gy[i], y)
            ok = (y >= 0) & (y < m)
            yc = np.where(ok, y, x)
            x = np.where(ok & (lu[i] < logp[yc] - logp[x]), yc, x)
            out[:, t0 + i] = x
    return out


def stat_ineff(y):
    """Statistical inefficiency 1 + 2 sum_t rho_t of a time series, Geyer's initial positive sequence."""
    y = np.asarray(y, dtype=float)
    y = y - y.mean()
    n = len(y)
    if n < 4 or not np.any(y):
        return 1.0
    fy = np.fft.rfft(y, 2 * n)
    acf = np.fft.irfft(fy * np.conj(fy))[:n]
    acf = acf / acf[0]
    m = n // 2
    G = acf[0:2 * m:2] + acf[1:2 * m:2]
    bad = np.flatnonzero(G <= 0)
    stop = int(bad[0]) if bad.size else m
    return max(1.0, float(-1.0 + 2.0 * G[:stop].sum()))
