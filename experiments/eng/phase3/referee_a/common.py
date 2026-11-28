"""Shared helpers for the referee-A numerical attack on MBAR_INTEGRATION.md.

Written from the statements of the note only.  Nothing here imports the
author's implementation (multistate.py and its tests/experiments were not read).

Conventions: a finite space X = {0, ..., M-1} with counting measure; states are
rows of an array q (K x M) of unnormalised densities; Z_j = sum_x q_j(x),
p_j = q_j / Z_j, fstar_j = -ln Z_j.  A stratified sample is K count vectors
(c_j(x)), sum_x c_j(x) = n_j, the n_j fixed.
"""
from __future__ import annotations

import itertools
import math

import numpy as np
from scipy.signal import convolve
from scipy.special import gammaln


def logsumexp(a, axis):
    """ln sum exp along an axis (max-shifted; rows of -inf give -inf).  A plain version: the
    general routine of scipy is several times slower on the small arrays used here."""
    a = np.asarray(a, dtype=float)
    m = np.max(a, axis=axis, keepdims=True)
    m = np.where(np.isfinite(m), m, 0.0)
    with np.errstate(divide="ignore"):
        out = np.log(np.sum(np.exp(a - m), axis=axis)) + np.squeeze(m, axis=axis)
    return out


# --------------------------------------------------------------------------
# enumeration of samples
# --------------------------------------------------------------------------
def compositions(n: int, m: int) -> np.ndarray:
    """All vectors of m non-negative integers with sum n, shape (C(n+m-1, m-1), m)."""
    if m == 1:
        return np.array([[n]], dtype=np.int64)
    out = []
    for bars in itertools.combinations(range(n + m - 1), m - 1):
        prev = -1
        row = []
        for b in bars:
            row.append(b - prev - 1)
            prev = b
        row.append(n + m - 2 - prev)
        out.append(row)
    return np.array(out, dtype=np.int64)


def multinomial_pmf(counts: np.ndarray, p: np.ndarray) -> np.ndarray:
    """Multinomial probabilities of the rows of counts (zero-probability cells handled)."""
    counts = np.atleast_2d(counts)
    n = counts.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        logp = np.where(p > 0, np.log(np.where(p > 0, p, 1.0)), -np.inf)
        terms = np.where(counts > 0, counts * logp[None, :], 0.0)
    lg = gammaln(n + 1) - gammaln(counts + 1).sum(axis=1) + terms.sum(axis=1)
    return np.exp(lg)


def normalise(q: np.ndarray):
    q = np.asarray(q, dtype=float)
    Z = q.sum(axis=1)
    p = q / Z[:, None]
    return p, Z, -np.log(Z)


def pooled_distribution(p: np.ndarray, n) -> tuple[np.ndarray, np.ndarray]:
    """Exact law of the pooled count vector C(x) = sum_j c_j(x) of a stratified sample.

    Returns (counts, prob): counts has shape (n_out, M), prob sums to one.
    Direct (not FFT) convolution of the K multinomial laws, so small
    probabilities keep their relative accuracy.
    """
    K, M = p.shape
    n = [int(v) for v in n]
    N = sum(n)
    if M == 1:
        return np.array([[N]]), np.array([1.0])
    acc = None
    for j in range(K):
        if n[j] == 0:
            continue
        comp = compositions(n[j], M)
        pm = multinomial_pmf(comp, p[j])
        arr = np.zeros((n[j] + 1,) * (M - 1))
        arr[tuple(comp[:, : M - 1].T)] = pm
        acc = arr if acc is None else convolve(acc, arr, mode="full", method="direct")
    idx = np.argwhere(acc > 0)
    prob = acc[tuple(idx.T)]
    last = N - idx.sum(axis=1)
    counts = np.concatenate([idx, last[:, None]], axis=1).astype(np.int64)
    return counts, prob


def joint_outcomes(p: np.ndarray, n):
    """Iterate over all per-state count vectors: yields (list of comps arrays, list of pmfs)."""
    K, M = p.shape
    comps, pmfs = [], []
    for j in range(K):
        c = compositions(int(n[j]), M)
        comps.append(c)
        pmfs.append(multinomial_pmf(c, p[j]))
    return comps, pmfs


# --------------------------------------------------------------------------
# the label likelihood of section 3.2
# --------------------------------------------------------------------------
def log_sq(q: np.ndarray, s: np.ndarray) -> np.ndarray:
    """ln(s_r q_r(x)) with -inf where the product vanishes, shape (K, M)."""
    with np.errstate(divide="ignore"):
        return np.log(s[:, None] * q)


def ell(C: np.ndarray, lsq: np.ndarray, s: np.ndarray, f: np.ndarray) -> np.ndarray:
    """ell(f) = (1/N) sum_x C(x) ln sum_r s_r e^{f_r} q_r(x) - s.f

    C: (n_out, M) pooled counts (rows may have different totals only if N is passed
    consistently; here every row has the same total N).  f: (K,) or (n_out, K).
    """
    C = np.atleast_2d(C)
    N = C.sum(axis=1)
    f = np.asarray(f, dtype=float)
    if f.ndim == 1:
        lse = logsumexp(lsq + f[:, None], axis=0)  # (M,)
        lse = np.broadcast_to(lse, C.shape)
        sf = float(s @ f)
    else:
        lse = logsumexp(lsq[None, :, :] + f[:, :, None], axis=1)  # (n_out, M)
        sf = f @ s
    with np.errstate(invalid="ignore"):
        term = np.where(C > 0, C * lse, 0.0)
    return term.sum(axis=1) / N - sf


def lr_interval_K2(C, lsq, s, dprime: float, alpha: float, cap: float = 700.0):
    """Exact (bisection) ends of {D = f_1 - f_0 : ell(0, D) < ell(0, D') + ln(1/alpha)/N}, K = 2.

    Vectorised over outcomes.  Returns (lo, hi) with -inf/+inf where the region is
    unbounded.  The returned ends are OUTER ends (the bracket side on which
    ell >= kappa), so the true interval is contained in [lo, hi].
    """
    C = np.atleast_2d(C)
    n_out = C.shape[0]
    N = C.sum(axis=1)

    def g(D):
        f = np.stack([np.zeros_like(D), D], axis=1)
        return ell(C, lsq, s, f)

    kappa = g(np.full(n_out, dprime)) + np.log(1.0 / alpha) / N
    res = []
    for sign in (+1.0, -1.0):
        inside = np.full(n_out, dprime)
        step = np.full(n_out, 1.0)
        outside = inside + sign * step
        val = g(outside)
        active = val < kappa
        while active.any() and step.max() < cap:
            inside = np.where(active, outside, inside)
            step = np.where(active, step * 2.0, step)
            outside = np.where(active, np.full(n_out, dprime) + sign * step, outside)
            val = g(outside)
            active = val < kappa
        unbounded = val < kappa
        for _ in range(64):
            mid = 0.5 * (inside + outside)
            vm = g(mid)
            ins = vm < kappa
            inside = np.where(ins, mid, inside)
            outside = np.where(ins, outside, mid)
        end = np.where(unbounded, sign * np.inf, outside)
        res.append(end)
    hi, lo = res
    return lo, hi, kappa


def mle_batch(counts, lsq, s, iters=300, box=60.0):
    """inf_f ell(f) for every pooled outcome: damped Newton, vectorised over outcomes.

    Gauge f_0 = 0, coordinates clipped to [-box, box] (outcomes whose minimiser is at
    infinity are followed to the box, where ell is within e^{-box} of its infimum).
    An inexact minimisation OVERestimates the infimum.  Returns (values, argmins).
    """
    counts = np.atleast_2d(counts)
    n_out, M = counts.shape
    K = lsq.shape[0]
    N = counts.sum(axis=1)
    Cw = counts / N[:, None]
    f = np.zeros((n_out, K))
    val = ell(counts, lsq, s, f)
    eye = np.eye(K - 1)
    active = np.ones(n_out, dtype=bool)
    for _ in range(iters):
        if not active.any():
            break
        idx = np.where(active)[0]
        fa = f[idx]
        a = lsq[None, :, :] + fa[:, :, None]
        with np.errstate(invalid="ignore"):
            lse = logsumexp(a, axis=1)
            pi = np.exp(a - lse[:, None, :])
        pi = np.where(np.isfinite(pi), pi, 0.0)
        w = Cw[idx]
        mean_pi = np.einsum("ikm,im->ik", pi, w)
        grad = mean_pi - s[None, :]
        H = -np.einsum("ikm,ilm,im->ikl", pi, pi, w)
        H[:, np.arange(K), np.arange(K)] += mean_pi
        g1 = grad[:, 1:]
        H1 = H[:, 1:, 1:] + 1e-10 * eye[None, :, :]
        step = -np.linalg.solve(H1, g1[:, :, None])[:, :, 0]
        norm = np.abs(step).max(axis=1)
        step *= np.minimum(1.0, 4.0 / np.maximum(norm, 1e-300))[:, None]
        newf = fa.copy()
        newv = val[idx].copy()
        done = np.zeros(len(idx), dtype=bool)
        t = 1.0
        for _bt in range(30):                    # backtracking, only on the outcomes still pending
            pend = np.where(~done)[0]
            if len(pend) == 0:
                break
            trial = fa[pend].copy()
            trial[:, 1:] = np.clip(fa[pend][:, 1:] + t * step[pend], -box, box)
            tv_ = ell(counts[idx[pend]], lsq, s, trial)
            ok = tv_ < newv[pend]
            newf[pend[ok]] = trial[ok]
            newv[pend[ok]] = tv_[ok]
            done[pend[ok]] = True
            t *= 0.5
        improved = val[idx] - newv
        f[idx] = newf
        val[idx] = newv
        still = done & (improved > 1e-15)
        active[idx] = still
    return val, f


# --------------------------------------------------------------------------
# Chernoff-Hoeffding (kl) interval of section 3.1
# --------------------------------------------------------------------------
def kl_bern(y, mu):
    y = np.asarray(y, dtype=float)
    mu = np.asarray(mu, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        a = np.where(y > 0, y * (np.log(y) - np.log(mu)), 0.0)
        b = np.where(y < 1, (1 - y) * (np.log1p(-y) - np.log1p(-mu)), 0.0)
    return a + b


def kl_interval(y, n, t):
    """Ends of {mu in [0,1] : n kl(y||mu) <= t}; outer ends by bisection (vectorised)."""
    y = np.asarray(y, dtype=float)
    shape = y.shape
    y = y.ravel()
    # upper end
    lo_in = y.copy()
    hi_out = np.ones_like(y)
    for _ in range(100):
        mid = 0.5 * (lo_in + hi_out)
        ok = n * kl_bern(y, mid) <= t
        lo_in = np.where(ok, mid, lo_in)
        hi_out = np.where(ok, hi_out, mid)
    upper = hi_out
    # lower end
    hi_in = y.copy()
    lo_out = np.zeros_like(y)
    for _ in range(100):
        mid = 0.5 * (hi_in + lo_out)
        ok = n * kl_bern(y, mid) <= t
        hi_in = np.where(ok, mid, hi_in)
        lo_out = np.where(ok, lo_out, mid)
    lower = lo_out
    return lower.reshape(shape), upper.reshape(shape)


def dump_json(path, obj):
    import json

    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))

    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, default=conv)
        fh.write("\n")
