"""Stage 0a of docs/engineering/phase3/PROPOSAL.md: the library (frozen protocol: PROTOCOL.md in this directory).

A finite set of M points of the torus (two torsions) is the configuration space.  The target state is uniform on it;
a window state has the unnormalised weight exp(-(kappa/2) d^2), d the wrapped distance to the window's centre in
radians (a harmonic bias in units of kT).  Everything is enumerable, so normalising constants, probabilities and
suprema over the space are exact up to rounding, and draws with replacement are exact independent draws.

Certified statements are computed with the library of the repository (``metricchain_eng.certinf``): the
likelihood-ratio intervals with proven ends (``lrregion.lr_intervals``), the one-sided product test of Theorem M1''
(``multistate.certify_upper_event``) and the two-sided one of Theorems M1 and M1' (``certify_upper_pooled``).
This file adds the population, the samplers, the multistate estimate with its delta-method error, the design rule
(asymptotic variance of the multistate estimate, greedy over a dictionary of windows) in a form that takes either
the exact population or a pilot's weighted draws, and the bookkeeping of the stages.

The scripts of this directory are run with ``python -I`` (they read a downloaded file); the path of the package is
therefore added here explicitly.
"""
from __future__ import annotations

import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):       # before numpy is imported
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy.special import logsumexp
from scipy.stats import beta as _beta

HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "src"))
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)

from metricchain_eng.certinf import lrregion  # noqa: E402
from metricchain_eng.certinf.multistate import (certify_upper_event, certify_upper_pooled,  # noqa: E402
                                                weight_envelopes)

SEED = 20261129
ALPHA_F, DELTA_P, DELTA_1 = 0.02, 0.03, 0.05          # region, product test, and their sum (every method: 0.05)
Z95 = 1.6448536269514722
GAMMAS = (1.0, 3.0)                                   # energy-model class: density ratio within [G^-1/2, G^1/2]
TARGET = (0.0, 0.0, 0.0)                              # a state is (centre phi, centre psi in degrees, kappa in kT/rad^2)
GRID = tuple(float(v) for v in np.arange(-165.0, 180.0, 30.0))
KAPPAS = (4.0, 16.0, 64.0)
ESS_MIN = 50.0
K_CHOICES = (1, 2, 4)
C_MULT = 2.0

# Events: boxes [phi_lo, phi_hi) x [psi_lo, psi_hi) in degrees, fixed in PROTOCOL.md before any draw.
EVENTS = {"L": (30.0, 90.0, 0.0, 90.0),              # left-handed helix basin
          "T1": (-180.0, 0.0, 70.0, 90.0),            # beta/alpha transition region, low saddle
          "T2": (-180.0, 0.0, -120.0, -100.0)}        # beta/alpha transition region, high saddle


def gam(gamma):
    e = 0.5 * math.log(gamma)
    return math.exp(-e), math.exp(e)


def tilt(u, lam, ups):
    """Largest probability of an event in the class when the model gives it probability u."""
    return ups * u / (ups * u + lam * (1.0 - u))


def cp_upper(k, n, delta):
    """Clopper-Pearson upper limit for a binomial probability (k hits in n independent draws)."""
    if n <= 0 or k >= n:
        return 1.0
    return float(_beta.ppf(1.0 - delta, k + 1, n - k))


def wrap(d):
    return (np.asarray(d, dtype=float) + math.pi) % (2.0 * math.pi) - math.pi


def logq(X, state):
    """ln q_state at the points X[n, 2] (radians); the target has q = 1."""
    c1, c2, kap = state
    if kap == 0.0:
        return np.zeros(len(X))
    d1, d2 = wrap(X[:, 0] - math.radians(c1)), wrap(X[:, 1] - math.radians(c2))
    return -0.5 * kap * (d1 * d1 + d2 * d2)


def rows(X, idx, states):
    Xi = X[idx]
    return np.column_stack([logq(Xi, s) for s in states])


def event_mask(X, box):
    a, b, c, d = (math.radians(v) for v in box)
    return (X[:, 0] >= a) & (X[:, 0] < b) & (X[:, 1] >= c) & (X[:, 1] < d)


def event_centre(box):
    return (0.5 * (box[0] + box[1]), 0.5 * (box[2] + box[3]))


def probes(box):
    c = event_centre(box)
    return [(c[0], c[1], k) for k in KAPPAS]


def dictionary(box):
    """The candidate windows: the 12 x 12 grid of centres at three stiffnesses, and the three probes."""
    return [(a, b, k) for k in KAPPAS for a in GRID for b in GRID] + probes(box)


def cand_logq(X, box):
    """ln q of every candidate of ``dictionary(box)`` at the points X: array [n, 435], same order."""
    g = np.radians(np.array(GRID))
    d1 = wrap(X[:, 0][:, None] - g[None, :]) ** 2
    d2 = wrap(X[:, 1][:, None] - g[None, :]) ** 2
    dist = (d1[:, :, None] + d2[:, None, :]).reshape(len(X), -1)
    c = event_centre(box)
    dp = wrap(X[:, 0] - math.radians(c[0])) ** 2 + wrap(X[:, 1] - math.radians(c[1])) ** 2
    return np.hstack([-0.5 * k * dist for k in KAPPAS] + [(-0.5 * k * dp)[:, None] for k in KAPPAS])


class Model:
    """The finite population with exact samplers and exact normalising constants."""

    def __init__(self, X, cache=24):
        self.X = np.ascontiguousarray(X, dtype=float)
        self.M = len(self.X)
        self.cache = cache
        self._c, self._order = {}, []

    def _entry(self, state):
        e = self._c.get(state)
        if e is None:
            lq = logq(self.X, state)
            mx = float(lq.max())
            c = np.cumsum(np.exp(lq - mx))
            e = (c / c[-1], math.log(float(c[-1])) + mx)
            self._c[state] = e
            self._order.append(state)
            if len(self._order) > self.cache:
                del self._c[self._order.pop(0)]
        return e

    def logZ(self, state):
        return math.log(self.M) if state[2] == 0.0 else self._entry(state)[1]

    def fstar(self, states):
        return np.array([-self.logZ(s) for s in states])

    def draw(self, rng, state, n):
        """Indices of n independent draws of the state."""
        if state[2] == 0.0:
            return rng.integers(0, self.M, size=int(n))
        c = self._entry(state)[0]
        return np.minimum(np.searchsorted(c, rng.random(int(n)), side="right"), self.M - 1)

    def prob(self, state, mask):
        lq = logq(self.X[mask], state)
        return float(np.exp(logsumexp(lq) - self.logZ(state))) if mask.any() else 0.0


# ---------------------------------------------------------------------------------------------
# The multistate estimate (not a certificate)
# ---------------------------------------------------------------------------------------------
def fit(lq, n, mult=None, y0=None):
    """Minimiser of the label objective (the multistate estimating equations) for rows lq[i, :] with multiplicities
    mult, n[j] > 0 draws from state j; f[0] = 0.  Newton iteration of ``lrregion``.  Returns (f, converged)."""
    n = np.asarray(n, dtype=float)
    s = n / n.sum()
    w = np.full(len(lq), 1.0 / len(lq)) if mult is None else np.asarray(mult, dtype=float) / float(np.sum(mult))
    y = np.zeros(len(n)) if y0 is None else np.asarray(y0, dtype=float).copy()
    y, _, _, _, ok = lrregion._newton(y, s, lq, np.log(s), s, w, int(np.argmax(s)))
    return y - y[0], bool(ok)


def mbar_event(lq, n, f, ev, tcol=None, mult=None):
    """Multistate estimate of P_target(event) and the delta-method standard error of its logarithm (asymptotic
    covariance of Kong et al. / Shirts and Chodera in its K x K form, with the event - and the target when it is
    not sampled - as additional states without draws).  lq[i, :]: the sampled states at the rows; the target has
    ln q = 0; ``tcol``: its column when it is sampled."""
    n = np.asarray(n, dtype=float)
    ev = np.asarray(ev, dtype=float)
    mult = np.ones(len(lq)) if mult is None else np.asarray(mult, dtype=float)
    lse = logsumexp(np.log(n) + f + lq, axis=1)
    W = np.exp(f + lq - lse[:, None])                          # p_j / (N m) at the rows
    if tcol is None:
        wt = np.exp(-(lse - lse.min()))
        wt = wt / float(mult @ wt)
    else:
        wt = W[:, tcol]
    p = float(mult @ (wt * ev))
    if not p > 0:
        return 0.0, math.inf
    Wa = np.hstack([W] + ([wt[:, None]] if tcol is None else []) + [(wt * ev / p)[:, None]])
    O = (Wa.T * mult) @ Wa
    evl, V = np.linalg.eigh(O)
    A = (V * np.sqrt(np.clip(evl, 0.0, None))) @ V.T
    Nd = np.concatenate([n, np.zeros(Wa.shape[1] - len(n))])
    Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
    t = len(n) if tcol is None else tcol
    return p, math.sqrt(max(float(Th[t, t] + Th[-1, -1] - 2.0 * Th[t, -1]), 0.0))


def asym_upper(p, se):
    return min(1.0, p * math.exp(Z95 * se)) if (p > 0 and math.isfinite(se)) else 1.0


# ---------------------------------------------------------------------------------------------
# The design rule: asymptotic variance of the multistate estimate, greedy over the dictionary
# ---------------------------------------------------------------------------------------------
def design_variances(pi, E, base, Rc, target_sampled):
    """N Var(ln p_hat(event)) of the multistate estimate in the large-sample limit for the designs base + [c], c
    running over the columns of Rc, at equal allocation, when the configuration space is a set of atoms with target
    masses pi (the exact population, or a pilot's weighted draws).  ``base``: density ratios r_j = p_j / p_target at
    the atoms (pi @ r_j = 1) of the states already in the design; the first is the target itself (r = 1) when
    ``target_sampled``.  The limit is  v' Th v,  Th = O^1/2 (I - O^1/2 D O^1/2)^+ O^1/2,  O_ab = sum_i pi_i r_a r_b / m,
    m = sum_j s_j r_j the mixture, D = diag(s) on the sampled states and zero on the two states without draws (the
    event, and the target when it is not sampled), v the difference of the unit vectors of event and target."""
    n, D = Rc.shape
    k = len(base)
    s = 1.0 / (k + 1)
    pA = float(pi @ E)
    if not pA > 0:
        return np.full(D, np.inf)
    fixed = list(base) + ([] if target_sampled else [np.ones(n)]) + [E / pA]
    m = Rc.copy()
    for r in base:
        m += r[:, None]
    m *= s
    G = pi[:, None] / m
    RG = Rc * G
    K = len(fixed) + 1
    pos = list(range(k)) + list(range(k + 1, K))               # base, [candidate at k], target if unsampled, event
    O = np.empty((D, K, K))
    for a in range(len(fixed)):
        for b in range(a, len(fixed)):
            v = (fixed[a] * fixed[b]) @ G
            O[:, pos[a], pos[b]] = v
            O[:, pos[b], pos[a]] = v
        v = fixed[a] @ RG
        O[:, pos[a], k] = v
        O[:, k, pos[a]] = v
    O[:, k, k] = np.einsum("ij,ij->j", Rc, RG)
    d = np.zeros(K)
    d[:k + 1] = s
    with np.errstate(invalid="ignore", divide="ignore", over="ignore"):
        bad = ~np.all(np.isfinite(O), axis=(1, 2))
        O[bad] = np.eye(K)
        evl, V = np.linalg.eigh(O)
        A = (V * np.sqrt(np.clip(evl, 0.0, None))[:, None, :]) @ np.swapaxes(V, 1, 2)
        S = np.eye(K)[None] - (A * d[None, None, :]) @ A
        ev2, V2 = np.linalg.eigh(0.5 * (S + np.swapaxes(S, 1, 2)))
        cut = 1e-9 * np.max(np.abs(ev2), axis=1, keepdims=True)
        inv = np.where(np.abs(ev2) > cut, 1.0 / np.where(ev2 == 0.0, 1.0, ev2), 0.0)
        Th = A @ ((V2 * inv[:, None, :]) @ np.swapaxes(V2, 1, 2)) @ A
        t = 0 if target_sampled else K - 2
        out = Th[:, t, t] + Th[:, K - 1, K - 1] - 2.0 * Th[:, t, K - 1]
    out[bad] = np.inf
    return out


def kish(pi, Rc):
    """Effective number of atoms that carry each candidate: (sum w)^2 / sum w^2 with w = pi r (sum w = 1)."""
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        return 1.0 / np.einsum("i,ij->j", pi * pi, Rc * Rc)


def normalised_ratios(lpi, LQ):
    """r_c = p_c / p_target at the atoms from ln pi and the candidates' ln q: columns with pi @ r_c = 1."""
    return np.exp(LQ - logsumexp(lpi[:, None] + LQ, axis=0)[None, :])


def greedy(pi, E, Rc, kmax, target_sampled, ess_min=ESS_MIN):
    """Division 9's design rule with the number of windows given: add, one at a time, the candidate that minimises
    the asymptotic variance of ln p_hat at equal allocation.  Candidates carried by fewer than ``ess_min``
    effective atoms are excluded while supported ones remain.  Returns (indices, variances after each step, ess)."""
    n = len(pi)
    ess = kish(pi, Rc)
    ok = np.isfinite(ess) & (ess >= ess_min)
    base = [np.ones(n)] if target_sampled else []
    chosen, vals = [], []
    for _ in range(kmax):
        v = design_variances(pi, E, base, Rc, target_sampled)
        v = np.where(np.isfinite(v) & (v > 0), v, np.inf)
        v[chosen] = np.inf
        pool = ok.copy()
        pool[chosen] = False
        if np.isfinite(v[pool]).any():
            v = np.where(pool, v, np.inf)
        j = int(np.argmin(v))
        if not np.isfinite(v[j]):
            break
        chosen.append(j)
        vals.append(float(v[j]))
        base.append(Rc[:, j])
    return chosen, vals, ess


def _ratio_exact(X, state):
    """p_state / p_target at every atom of the population (mean one over the atoms)."""
    lq = logq(X, state)
    return np.exp(lq - logsumexp(lq) + math.log(len(X)))


def greedy_exact(model, mask, box, kmax, target_sampled, chunk=8):
    """``greedy`` on the exact population (every atom, mass 1/M each), the candidates evaluated in chunks."""
    X, M = model.X, model.M
    cands = dictionary(box)
    pi = np.full(M, 1.0 / M)
    E = mask.astype(float)
    base = [np.ones(M)] if target_sampled else []
    chosen, vals = [], []
    for _ in range(kmax):
        v = np.full(len(cands), np.inf)
        for c0 in range(0, len(cands), chunk):
            js = [j for j in range(c0, min(c0 + chunk, len(cands))) if j not in chosen]
            if not js:
                continue
            Rc = np.column_stack([_ratio_exact(X, cands[j]) for j in js])
            v[js] = design_variances(pi, E, base, Rc, target_sampled)
        v = np.where(np.isfinite(v) & (v > 0), v, np.inf)
        j = int(np.argmin(v))
        if not np.isfinite(v[j]):
            break
        chosen.append(j)
        vals.append(float(v[j]))
        base.append(_ratio_exact(X, cands[j]))
    return chosen, vals


def proxy(k, var):
    """Division 9's criterion for the squared certified half-width: the asymptotic variance times the price of
    learning k free energies at level ALPHA_F."""
    return (math.sqrt(math.log(1.0 / ALPHA_F)) + math.sqrt(0.5 * k)) ** 2 * var


def choose_k(vals):
    """The number of windows among K_CHOICES with the smallest proxy (ties: the smaller number)."""
    best, kb = math.inf, None
    for k in K_CHOICES:
        if k <= len(vals) and proxy(k, vals[k - 1]) < best:
            best, kb = proxy(k, vals[k - 1]), k
    return kb


def pilot_design(model, lqp, n_p, idx, mask, box):
    """Everything the design pilot decides.  lqp: rows of the pilot draws ``idx`` for the pilot states (target first),
    n_p their counts.  Returns None if the pilot cannot be used (fit failed or no pilot draw in the event)."""
    f, ok = fit(lqp, n_p)
    if not ok:
        return None
    lse = logsumexp(np.log(np.asarray(n_p, dtype=float)) + f + lqp, axis=1)
    lpi = -lse - logsumexp(-lse)
    pi = np.exp(lpi)
    E = mask[idx].astype(float)
    if not float(pi @ E) > 0:
        return None
    Rc = normalised_ratios(lpi, cand_logq(model.X[idx], box))
    ch_s, v_s, ess = greedy(pi, E, Rc, max(K_CHOICES), True)
    ch_u, v_u, _ = greedy(pi, E, Rc, max(K_CHOICES), False)
    pe = (pi * E) @ Rc                                          # pilot estimate of P_c(event) for every candidate
    return dict(sampled=ch_s, var_sampled=v_s, unsampled=ch_u, var_unsampled=v_u, k_auto=choose_k(v_s),
                ess=ess, p_event=pe, f_pilot=f, p_hat=float(pi @ E))


def fallback_design(box):
    """Used only if the pilot cannot be used: the probes (medium, soft, stiff), then the grid window nearest to the
    centre of the event at the medium stiffness.  Indices into ``dictionary(box)``."""
    cands = dictionary(box)
    c = event_centre(box)
    D = len(cands)
    near = min(range(D - 3), key=lambda j: (cands[j][2] != KAPPAS[1],
                                            wrap(math.radians(cands[j][0] - c[0])) ** 2 + wrap(math.radians(cands[j][1] - c[1])) ** 2))
    return [D - 2, D - 3, D - 1, near]


# ---------------------------------------------------------------------------------------------
# Campaigns: draws, the certificate, the oracle, the standard estimate
# ---------------------------------------------------------------------------------------------
def _uniq(idx_list):
    u, m = np.unique(np.concatenate(idx_list), return_counts=True)
    return u, m.astype(float)


def _c_factor(lo_p, f0, k, n_pil, n_val):
    """The factor by which the declared bound exceeds the pilot's point envelope: the rule of Phase III,
    2 exp(2 x predicted downward half-width of the validation intervals).  The prediction is the half-width of the
    pilot's own region scaled by sqrt(n_pil / n_val) (in Phase III the two parts had equal size)."""
    hl = lo_p[k] - (f0 - f0[k])
    hl[k] = 0.0
    if not np.all(np.isfinite(hl)):
        return 8.0
    return 2.0 * math.exp(C_MULT * math.sqrt(n_pil / n_val) * max(0.0, float(np.max(-hl))))


def _prefit(model, pre, states, pil):
    """Multistate fit of every draw made before the validation part: ``pre`` (list of (state, indices)) and the
    pilot part of this campaign.  Returns (f0 for ``states``, f of the target or nan, converged)."""
    alls, idx, cnt = [], [], {}
    for s, ix in list(pre) + list(zip(states, pil)):
        if len(ix) == 0:
            continue
        if s not in cnt:
            alls.append(s)
            cnt[s] = 0
        cnt[s] += len(ix)
        idx.append(ix)
    u, m = _uniq(idx)
    f, ok = fit(rows(model.X, u, alls), [cnt[s] for s in alls], m)
    f0 = np.array([f[alls.index(s)] for s in states])
    ft = f[alls.index(TARGET)] if TARGET in alls else math.nan
    return f0, ft, ok


def _standard(model, parts, mask):
    """The standard estimate from all draws ``parts`` (list of (state, indices)): (p_hat, se of ln p_hat)."""
    alls, idx, cnt = [], [], {}
    for s, ix in parts:
        if len(ix) == 0:
            continue
        if s not in cnt:
            alls.append(s)
            cnt[s] = 0
        cnt[s] += len(ix)
        idx.append(ix)
    u, m = _uniq(idx)
    lq = rows(model.X, u, alls)
    n = [cnt[s] for s in alls]
    f, ok = fit(lq, n, m)
    if not ok:
        return math.nan, math.inf
    return mbar_event(lq, n, f, mask[u], alls.index(TARGET) if TARGET in alls else None, m)


def campaign_sampled(model, rng, mask, states, pre, n_pil, n_val, envs):
    """A campaign whose pooled states contain the target (states[0]): the one-sided certificate of Theorem M1'',
    the same test with exact free energies (the oracle), and the standard estimate from every draw.
    ``pre``: draws made earlier (the design pilot), used for the reference point, the declared bound and the standard
    estimate, never in the region or the product."""
    K = len(states)
    t0 = time.process_time()
    pil = [model.draw(rng, s, n_pil) for s in states]
    val = [model.draw(rng, s, n_val) for s in states]
    A = np.flatnonzero(mask)
    lqA = rows(model.X, A, states)
    out = dict(cert=[], status=[], oracle=[], oracle_status=[], half_width=None)
    f0, _, ok = _prefit(model, pre, states, pil)
    nv, npil = np.full(K, float(n_val)), np.full(K, float(n_pil))
    uv, mv = _uniq(val)
    lqv = rows(model.X, uv, states)
    on = mask[uv]
    if ok:
        lo, hi = lrregion.lr_intervals(lqv, nv, f0, ALPHA_F, 0, weights=mv)
        up, mp = _uniq(pil)
        lo_p, _ = lrregion.lr_intervals(rows(model.X, up, states), npil, f0, ALPHA_F, 0, weights=mp)
        c = _c_factor(lo_p, f0, 0, n_pil, n_val)
        hw = 0.5 * (hi[0] - lo[0])
        out["half_width"] = float(np.max(hw)) if np.all(np.isfinite(hw)) else math.inf
        point = f0[None, :] - f0[:, None]
        U00A = weight_envelopes(lqA, nv, f0, 0, point, point)[1]
        U0A = weight_envelopes(lqA, nv, f0, 0, lo, hi)[1]
        U0v = np.zeros(len(uv))
        U0v[on] = weight_envelopes(lqv[on], nv, f0, 0, lo, hi)[1] if on.any() else 0.0
    for lam, ups in envs:
        if not ok:
            out["cert"].append(1.0)
            out["status"].append("abstain:fit")
            continue
        big = c * ups * float(np.max(U00A))
        if not np.all(np.isfinite(U0A)) or ups * float(np.max(U0A)) > big:
            out["cert"].append(1.0)
            out["status"].append("abstain:bound")
            continue
        b = certify_upper_event(on.astype(float), U0v, big, DELTA_P, lam, ups, weights=mv)
        out["cert"].append(float(b.value))
        out["status"].append(b.status)
    out["sec_cert"] = time.process_time() - t0
    # the oracle: exact free energies and the exact bound, every draw of this campaign's states, no pilot
    fs = model.fstar(states)
    ptx = fs[None, :] - fs[:, None]
    ua, ma = _uniq(pil + val)
    ona = mask[ua]
    na = npil + nv
    WA = weight_envelopes(lqA, na, fs, 0, ptx, ptx)[1]
    Wd = np.zeros(len(ua))
    if ona.any():
        Wd[ona] = weight_envelopes(rows(model.X, ua[ona], states), na, fs, 0, ptx, ptx)[1]
    for lam, ups in envs:
        b = certify_upper_event(ona.astype(float), Wd, ups * float(np.max(WA)), DELTA_1, lam, ups, weights=ma)
        out["oracle"].append(float(b.value))
        out["oracle_status"].append(b.status)
    t1 = time.process_time()
    p, se = _standard(model, list(pre) + list(zip(states, pil)) + list(zip(states, val)), mask)
    out["mbar_p"], out["mbar_se"], out["mbar_upper"] = p, se, asym_upper(p, se)
    out["sec_mbar"] = time.process_time() - t1
    return out


def campaign_unsampled(model, rng, mask, states, r, pre, n_pil, n_val, envs):
    """A campaign whose pooled states do not contain the target (umbrellas only): the certificate of Theorem M1'
    with the reference state ``states[r]``, the same test with the exact density ratio (the oracle), and the
    standard estimate, from every draw and from the umbrella draws alone.  ``pre`` as in ``campaign_sampled``; it
    contains draws of the target, which fix the scale c0 (any positive number would do)."""
    K = len(states)
    t0 = time.process_time()
    pil = [model.draw(rng, s, n_pil) for s in states]
    val = [model.draw(rng, s, n_val) for s in states]
    A = np.flatnonzero(mask)
    lqA = rows(model.X, A, states)
    out = dict(cert=[], status=[], oracle=[], oracle_status=[], half_width=None)
    f0, ft, ok = _prefit(model, pre, states, pil)
    ok = ok and math.isfinite(ft)
    nv, npil = np.full(K, float(n_val)), np.full(K, float(n_pil))
    ls = math.log(1.0 / K)
    uv, mv = _uniq(val)
    lqv = rows(model.X, uv, states)
    on = mask[uv].astype(float)
    if ok:
        lo, hi = lrregion.lr_intervals(lqv, nv, f0, ALPHA_F, r, weights=mv)
        up, mp = _uniq(pil)
        lo_p, _ = lrregion.lr_intervals(rows(model.X, up, states), npil, f0, ALPHA_F, r, weights=mp)
        c = _c_factor(lo_p, f0, r, n_pil, n_val)
        hw = 0.5 * (hi[r] - lo[r])
        out["half_width"] = float(np.max(hw)) if np.all(np.isfinite(hw)) else math.inf
        scale = ft - f0[r]                                      # ln(c0 e^{-f0_r}), c0 = e^{f0 of the target}
        with np.errstate(over="ignore", invalid="ignore"):
            U00A = np.exp(scale - logsumexp(ls + (f0 - f0[r])[None, :] + lqA, axis=1))
            UA = np.exp(scale - logsumexp(ls + lo[r][None, :] + lqA, axis=1))
            Uv = np.exp(scale - logsumexp(ls + lo[r][None, :] + lqv, axis=1))
            Lv = np.exp(scale - logsumexp(ls + hi[r][None, :] + lqv, axis=1))
    for lam, ups in envs:
        if not ok:
            out["cert"].append(1.0)
            out["status"].append("abstain:fit")
            continue
        big = c * ups * float(np.max(U00A))
        if not np.all(np.isfinite(UA)) or ups * float(np.max(UA)) > big or not np.all(np.isfinite(Uv)):
            out["cert"].append(1.0)
            out["status"].append("abstain:bound")
            continue
        b = certify_upper_pooled(on, lam * Lv, ups * Uv, big, 0.0, 1.0, DELTA_P, weights=mv)
        out["cert"].append(float(b.value))
        out["status"].append(b.status)
    out["sec_cert"] = time.process_time() - t0
    fs = model.fstar(states)
    ua, ma = _uniq(pil + val)
    lw = -math.log(model.M)                                     # ln p_target at an atom
    WA = np.exp(lw - logsumexp(ls + lqA + fs[None, :], axis=1))  # p_target / m exactly, on the event
    lqa = rows(model.X, ua, states)
    Wd = np.exp(lw - logsumexp(ls + lqa + fs[None, :], axis=1))
    ona = mask[ua].astype(float)
    for lam, ups in envs:
        b = certify_upper_pooled(ona, lam * Wd, ups * Wd, ups * float(np.max(WA)), 0.0, 1.0, DELTA_1, weights=ma)
        out["oracle"].append(float(b.value))
        out["oracle_status"].append(b.status)
    t1 = time.process_time()
    own = list(zip(states, pil)) + list(zip(states, val))
    p, se = _standard(model, list(pre) + own, mask)
    out["mbar_p"], out["mbar_se"], out["mbar_upper"] = p, se, asym_upper(p, se)
    p, se = _standard(model, own, mask)
    out["mbar_umb_p"], out["mbar_umb_se"], out["mbar_umb_upper"] = p, se, asym_upper(p, se)
    out["sec_mbar"] = time.process_time() - t1
    return out
