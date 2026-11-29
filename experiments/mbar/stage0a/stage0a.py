"""Stage 0a -- the finite-population test of the one-sided rare-event certificate with windows chosen from a
pilot (protocol: docs/mbar/stage0a/PROTOCOL_STAGE0A.md; specification: stage 0a of
docs/engineering/phase3/PROPOSAL.md of the certified-inference division at commit 942c98b1).

Certified statements are computed with the certified-inference division's library at that commit, read-only
(MC_ENG_LIB points to a checkout of it): the likelihood-ratio intervals with proven ends (certinf/lrregion.py), the
envelopes, the one-sided product test (Theorem M1'') and the two-sided one (Theorem M1).  Ours: the population, the
pilot, the design rule (d9mbar.population, Theorem A3 on the pilot's fitted model), the bookkeeping, the standard
interval (their formula on our fit; checked against PyMBAR), and the unsampled-target certificate written from the
statement of their Theorem M1'.

    python stage0a.py run --population surrogate|real --seed-base S [--reps 300] [--procs 4] [--arms ...]
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import numpy as np                                             # noqa: E402
from scipy.special import logsumexp                            # noqa: E402
from scipy.stats import beta as _beta                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import pop0a as P0                                             # noqa: E402
from d9mbar import population as pop                           # noqa: E402

ENG_COMMIT = "942c98b1f7038ab53befadce76e181e065a0795f"
ENG_LIB = os.environ.get("MC_ENG_LIB", "")
if not os.path.isdir(os.path.join(ENG_LIB, "src", "metricchain_eng")):
    raise SystemExit("set MC_ENG_LIB to a checkout of research/phase2-certified-inference at " + ENG_COMMIT[:8]
                     + "  (git worktree add --detach <dir> " + ENG_COMMIT[:8] + ")")
sys.path.insert(0, os.path.join(ENG_LIB, "src"))
from metricchain_eng.certinf import lrregion                   # noqa: E402
from metricchain_eng.certinf.multistate import (certify_upper_event, certify_upper_pooled,   # noqa: E402
                                                weight_envelopes)

RES = os.path.join(HERE, "results")
ALPHA_F, DELTA_P, DELTA_1 = 0.02, 0.03, 0.05       # free energies + product test = 0.05; target-only methods 0.05
Z95 = 1.6448536269514722
PILOT_FRAC = 0.20                                  # share of the budget spent on the design pilot
MULT = 2.0                                         # the certified-inference division's rule for the declared bound
MIN_EVENT_POINTS = 5                               # fewer pilot draws in the event: fall back to the scouts
ESS_MIN = 30.0                                     # a candidate must be supported by this many pilot draws (Kish)
FALLBACK_ORDER = (1, 2, 0, 3)                      # scouts by stiffness 30, 60, 15, 120 degrees
N_VALUES = (10_000, 100_000)
M_WINDOWS = (1, 2, 4)
UMBRELLA_WINDOWS, UMBRELLA_SIGMA_DEG = 6, 30.0


def eng_commit():
    try:
        return subprocess.run(["git", "-C", ENG_LIB, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except OSError:
        return "unknown"


# ------------------------------------------------------------------------------------------ the population
class Population:
    def __init__(self, name, events, sha256=None, arrays=None):
        self.name = name
        if arrays is not None:
            self.phi, self.psi = (np.asarray(v, float) for v in arrays)
        else:
            self.phi, self.psi = P0.surrogate() if name == "surrogate" else P0.load_real(sha256)
        self.M = len(self.phi)
        self.events = events                                    # {key: box in degrees}
        self.ind = {k: P0.box_event(self.phi, self.psi, b) for k, b in events.items()}
        self.p = {k: float(v.mean()) for k, v in self.ind.items()}
        self.where = {k: np.flatnonzero(v) for k, v in self.ind.items()}

    def logq(self, idx, wins):
        return P0.state_logq(self.phi[idx], self.psi[idx], wins)

    def draw(self, rng, win, n):
        """n exact independent draws of a window (None: the target) as (indices, multiplicities)."""
        if n <= 0:
            return np.zeros(0, dtype=np.int64), np.zeros(0)
        if win is None:
            idx = rng.integers(0, self.M, size=n)
        else:
            lq = P0.window_logq(self.phi, self.psi, win) if len(win) == 3 else P0.phi_window_logq(self.phi, win)
            p = np.exp(lq - lq.max())
            idx = rng.choice(self.M, size=n, p=p / p.sum())
        u, c = np.unique(idx, return_counts=True)
        return u, c.astype(float)


def pool(parts):
    """Union of the support of several states' draws: (indices, counts[state, point])."""
    allu = np.unique(np.concatenate([u for u, _ in parts])) if parts else np.zeros(0, dtype=np.int64)
    C = np.zeros((len(parts), len(allu)))
    for j, (u, c) in enumerate(parts):
        C[j, np.searchsorted(allu, u)] = c
    return allu, C


def merge(a, b):
    """Two draws of the same state stored as (indices, multiplicities), merged."""
    u = np.union1d(a[0], b[0])
    c = np.zeros(len(u))
    c[np.searchsorted(u, a[0])] += a[1]
    c[np.searchsorted(u, b[0])] += b[1]
    return u, c


# ------------------------------------------------------------------------------------------ fit, standard interval
def _fit_damped(lq, s, w, y0, iters=300, tol=1e-10):
    """Fallback for the multistate fit: damped Newton on the label objective with the first coordinate fixed."""
    ls = np.log(s)
    y = y0.copy()
    val, pbar, H, _ = lrregion._lobj(y, lq, ls, s, w)
    for _ in range(iters):
        g = (pbar - s)[1:]
        if float(np.max(np.abs(g))) < tol:
            return y, True
        try:
            step = np.linalg.solve(H[1:, 1:], -g)
        except np.linalg.LinAlgError:
            step = -g
        dec = float(-g @ step)
        if not (math.isfinite(dec) and dec > 0):
            step, dec = -g, float(g @ g)
        t = 1.0
        while t >= 1e-12:
            yn = y.copy()
            yn[1:] += t * step
            vn, pn, Hn, _ = lrregion._lobj(yn, lq, ls, s, w)
            if math.isfinite(vn) and vn <= val - 1e-4 * t * dec:
                break
            t *= 0.5
        if t < 1e-12:
            return y, float(np.max(np.abs(g))) < 1e-7
        y, val, pbar, H = yn, vn, pn, Hn
    return y, False


def fit(lq, n, w, f_init=None):
    """Multistate fit (solution of the MBAR equations) on rows lq (points x states) with multiplicities w;
    n[j] > 0 draws of state j; f[0] = 0; nan everywhere if no solution was found.  Newton iteration of the
    certified-inference library, with a damped Newton iteration of ours as fallback."""
    n = np.asarray(n, float)
    if len(n) == 1:
        return np.zeros(1)
    s = n / n.sum()
    ww = w / w.sum()
    y0 = np.zeros(len(n)) if f_init is None else np.asarray(f_init, float)
    y, pbar, _, _, ok = lrregion._newton(y0, s, lq, np.log(s), s, ww, int(np.argmax(s)))
    if not (ok and np.all(np.isfinite(y)) and float(np.max(np.abs(pbar - s))) < 1e-8):
        y, ok = _fit_damped(lq, s, ww, y0 - y0[0])
        if not (ok and np.all(np.isfinite(y))):
            return np.full(len(n), np.nan)
    return y - y[0]


def cp_upper(k, n, delta=DELTA_1):
    return 1.0 if (n <= 0 or k >= n) else float(_beta.ppf(1.0 - delta, k + 1, n - k))


def mbar_limit(lq, C, ev):
    """Standard interval for a SAMPLED target (state 0): (multistate estimate of P_target(event), delta-method
    standard error of its logarithm, one-sided asymptotic 95 % upper limit estimate * exp(1.645 se)).  The
    asymptotic covariance in its K x K form with the event as an additional unsampled state, as in
    `p3lib.mbar_events` of the certified-inference division, on our own fit; equal to PyMBAR's
    compute_expectations (test_stage0a.py)."""
    n, c = C.sum(axis=1), C.sum(axis=0)
    fh = fit(lq, n, c)
    if not np.all(np.isfinite(fh)):
        return 0.0, math.inf, 1.0
    W = np.exp(fh + lq - logsumexp(np.log(n) + fh + lq, axis=1)[:, None])        # p_j / (N m) at the points
    wk = W[:, 0] * ev
    p = float(c @ wk)
    if not p > 0:
        return 0.0, math.inf, 1.0
    Wa = np.column_stack([W, wk / p])
    O = (Wa.T * c) @ Wa
    evals, V = np.linalg.eigh(O)
    A = (V * np.sqrt(np.clip(evals, 0.0, None))) @ V.T
    Nd = np.concatenate([n, [0.0]])
    Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
    se = math.sqrt(max(float(Th[0, 0] + Th[-1, -1] - 2 * Th[0, -1]), 0.0))
    return p, se, float(min(1.0, p * math.exp(Z95 * se)))


def mbar_limit_unsampled(lq, n, w, ev):
    """Standard interval when the target is NOT sampled (umbrella-only data): lq = ln(q_j / q_target) at the points,
    multiplicities w.  Estimate of P_target(event), delta-method error of its logarithm (target and event as two
    unsampled states of the asymptotic covariance), upper limit.  Formula as in exp_e.py of the same division."""
    n = np.asarray(n, float)
    fh = fit(lq, n, w)
    if not np.all(np.isfinite(fh)):
        return 0.0, math.inf, 1.0
    lse = logsumexp(np.log(n) + fh + lq, axis=1)
    wt = np.exp(-(lse - lse.min())) * w                        # target weights of the points (with multiplicity)
    f = ev.astype(float)
    p = float(wt @ f / wt.sum())
    if not p > 0:
        return 0.0, math.inf, 1.0
    W = np.exp(fh + lq - lse[:, None])
    base = np.exp(-(lse - lse.min()))
    Wa = np.column_stack([W, base / wt.sum(), base * f / float(wt @ f)])
    O = (Wa.T * w) @ Wa
    evals, V = np.linalg.eigh(O)
    A = (V * np.sqrt(np.clip(evals, 0.0, None))) @ V.T
    Nd = np.concatenate([n, [0.0, 0.0]])
    Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
    se = math.sqrt(max(float(Th[-2, -2] + Th[-1, -1] - 2 * Th[-2, -1]), 0.0))
    return p, se, float(min(1.0, p * math.exp(Z95 * se)))


# ------------------------------------------------------------------------------------------ certified methods
def certificate(lq_p, Cp, lq_v, Cv, ev_v, lq_ev):
    """One-sided certificate (Theorem M1'') and, on the same intervals, the two-sided one (Theorem M1), for a sampled
    target (state 0).  lq_p, Cp: the certificate's pilot half (points x states, counts[state, point]); lq_v, Cv: the
    validation half; ev_v: the event at the validation points; lq_ev: ln q at ALL population points of the event
    (the declared bound and the abstention rule are suprema over the configuration space).  Construction and
    constants as in p3lib.prepare / evaluate_mass, with the proven interval routine."""
    out = dict(one=(1.0, "abstain:fit"), two=(1.0, "abstain:fit"), half_width=math.inf, seconds=0.0)
    t0 = time.process_time()
    n_p, n_v = Cp.sum(axis=1), Cv.sum(axis=1)
    wp, wv = Cp.sum(axis=0), Cv.sum(axis=0)
    K = len(n_v)
    f0 = fit(lq_p, n_p, wp)
    if not np.all(np.isfinite(f0)):
        return out
    lr_v = lrregion.lr_intervals(lq_v, n_v, f0, ALPHA_F, 0, weights=wv)
    lr_p = lrregion.lr_intervals(lq_p, n_p, f0, ALPHA_F, 0, weights=wp)
    d0 = f0 - f0[0]
    hl = lr_p[0][0] - d0
    hl[0] = 0.0
    c = 2.0 * math.exp(MULT * max(0.0, float(np.max(-hl)))) if np.all(np.isfinite(hl)) else 8.0
    point = f0[None, :] - f0[:, None]
    _, U00 = weight_envelopes(lq_ev, n_v, f0, 0, point, point)             # pilot quantity over the whole event
    big = c * float(np.max(U00))
    L_ev, U_ev = weight_envelopes(lq_ev, n_v, f0, 0, lr_v[0], lr_v[1])
    out["half_width"] = float(np.max(0.5 * (lr_v[1][0] - lr_v[0][0])[1:])) if K > 1 else 0.0
    out["lower_slack"] = float(np.max((d0 - lr_v[0][0])[1:])) if K > 1 else 0.0   # how far below the pilot fit the lower ends reach
    out["big"] = big
    out["seconds"] = time.process_time() - t0
    if not np.all(np.isfinite(U_ev)) or float(np.max(U_ev)) > big:
        out["one"] = out["two"] = (1.0, "abstain:bound")
        return out
    L_v, U_v = weight_envelopes(lq_v, n_v, f0, 0, lr_v[0], lr_v[1])
    b1 = certify_upper_event(ev_v.astype(float), U_v, big, DELTA_P, weights=wv)
    b2 = certify_upper_pooled(ev_v.astype(float), L_v, U_v, big, 0.0, 1.0, DELTA_P, weights=wv)
    out["one"], out["two"] = (float(b1.value), b1.status), (float(b2.value), b2.status)
    out["seconds"] = time.process_time() - t0
    return out


def oracle(lq_all, C_all, ev_all, lq_ev, fstar):
    """The one-sided product test with the EXACT free energies and the exact bound, on all draws, level 0.05: what
    any improvement of the free-energy step could at best reach with this test."""
    n = C_all.sum(axis=1)
    point = fstar[None, :] - fstar[:, None]
    _, U_ev = weight_envelopes(lq_ev, n, fstar, 0, point, point)
    _, U = weight_envelopes(lq_all, n, fstar, 0, point, point)
    b = certify_upper_event(ev_all.astype(float), U, float(np.max(U_ev)), DELTA_1, weights=C_all.sum(axis=0))
    return float(b.value), b.status


def _env_unsampled(lq, s, f0, a, b):
    """ln W0~ (c0 = 1) and rho_lo <= rho <= rho_hi of Theorem M1' at points with lq = ln(q_j / q_target)."""
    t = np.log(s) + f0 + lq
    lden = logsumexp(t, axis=1)
    lom = t - lden[:, None]
    with np.errstate(over="ignore"):
        return -lden, np.exp(-logsumexp(lom + b, axis=1)), np.exp(-logsumexp(lom + a, axis=1))


def certificate_unsampled(lq_p, n_p, wp, lq_v, n_v, wv, ev_v_list, lq_ev_list):
    """Theorem M1' (target not among the sampled states): two-sided product test with intervals for h_j - h_r.
    The reference r is chosen by the pilot: the window with the largest estimated share of the target's mass.
    One set of intervals serves every event.  Returns a list of (value, status) and diagnostics."""
    K = len(n_v)
    diag = dict(half_width=math.inf, reference=-1, seconds=0.0)
    t0 = time.process_time()
    f0 = fit(lq_p, n_p, wp)
    if not np.all(np.isfinite(f0)):
        return [(1.0, "abstain:fit")] * len(ev_v_list), diag
    sp = n_p / n_p.sum()
    tp = np.log(sp) + f0 + lq_p
    ldp = logsumexp(tp, axis=1)
    wt = np.exp(-(ldp - ldp.min())) * wp                                   # pilot estimate of the target's weights
    r = int(np.argmax((np.exp(tp - ldp[:, None]) * wt[:, None]).sum(axis=0)))
    diag["reference"] = r
    lr_v = lrregion.lr_intervals(lq_v, n_v, f0, ALPHA_F, r, weights=wv)
    lr_p = lrregion.lr_intervals(lq_p, n_p, f0, ALPHA_F, r, weights=wp)
    d0 = f0 - f0[r]
    a_v, b_v, a_p = lr_v[0][r] - d0, lr_v[1][r] - d0, lr_p[0][r] - d0
    a_v[r] = b_v[r] = a_p[r] = 0.0
    diag["half_width"] = float(np.max(0.5 * (b_v - a_v)))
    s = n_v / n_v.sum()
    zero = np.zeros(K)
    c0 = float(np.median(np.repeat(_env_unsampled(lq_p, s, f0, zero, zero)[0], wp.astype(int))))
    cfac = 2.0 * math.exp(MULT * max(0.0, float(np.max(-a_p)))) if np.all(np.isfinite(a_p)) else 8.0
    lWv, rlo_v, rhi_v = _env_unsampled(lq_v, s, f0, a_v, b_v)
    res = []
    for ev_v, lq_ev in zip(ev_v_list, lq_ev_list):
        lWe, _, rhi_e = _env_unsampled(lq_ev, s, f0, a_v, b_v)
        big = cfac * float(np.max(np.exp(lWe - c0)))
        top = np.exp(lWe - c0) * rhi_e
        if not np.all(np.isfinite(top)) or float(np.max(top)) > big:
            res.append((1.0, "abstain:bound"))
            continue
        with np.errstate(over="ignore", invalid="ignore"):
            Lv, Uv = np.exp(lWv - c0) * rlo_v, np.exp(lWv - c0) * rhi_v
        if not (np.all(np.isfinite(Lv)) and np.all(np.isfinite(Uv))):
            res.append((1.0, "abstain:envelope"))
            continue
        b = certify_upper_pooled(ev_v.astype(float), Lv, Uv, big, 0.0, 1.0, DELTA_P, weights=wv)
        res.append((float(b.value), b.status))
    diag["seconds"] = time.process_time() - t0
    return res, diag


# ------------------------------------------------------------------------------------------ the design rule
def greedy_design(Pt, mult, ev, cand_logq, m_max, ess_min=ESS_MIN, ncand=None):
    """Division 9's design rule on a fitted model.  Support points with target probabilities Pt (sum 1) and pilot
    multiplicities `mult` (None for an exact population: no support requirement), event indicator ev, candidate
    windows cand_logq[c, point] (or a function c -> ln q on the support, with ncand; then nothing is cached).
    Greedy forward selection: at each step add the candidate that minimises the asymptotic variance of the
    multistate estimate of P_target(event) at equal allocation over the states (Theorem A3,
    d9mbar.population.variance).  Returns (indices chosen, N * relative variance after each step)."""
    p = float(Pt[ev].sum())
    if not 0.0 < p < 1.0:
        return [], []
    nu = (ev.astype(float) - p) * Pt
    rows = [Pt]
    chosen, hist = [], []
    lazy = callable(cand_logq)
    ncand = ncand if lazy else cand_logq.shape[0]
    dist = {}

    def cand(c):
        if c in dist:
            return dist[c]
        lq = cand_logq(c) if lazy else cand_logq[c]
        v = Pt * np.exp(lq - lq.max())
        tot = v.sum()
        ok = tot > 0
        if ok and mult is not None:                            # Kish number of pilot draws that support the candidate
            u = v / np.maximum(mult, 1e-300)                   # weight per draw
            ok = (float(mult @ u) ** 2 / float(mult @ (u * u))) >= ess_min
        out = (v / tot) if ok else None
        if not lazy:
            dist[c] = out
        return out

    for _ in range(m_max):
        best = None
        K = len(rows) + 1
        s = np.full(K, 1.0 / K)
        for c in range(ncand):
            if c in chosen:
                continue
            Pc = cand(c)
            if Pc is None:
                continue
            V = pop.variance(np.vstack(rows + [Pc]), s, nu)
            if math.isfinite(V) and (best is None or V < best[0]):
                best = (V, c)
        if best is None:
            break
        chosen.append(best[1])
        rows.append(cand(best[1]))
        hist.append(best[0] / (p * p))
    return chosen, hist


def pilot_design(P, rng, key, N):
    """The design pilot for one event: PILOT_FRAC of the budget in equal parts on the target and the scouts; the
    multistate fit of the pilot defines a fitted model on the pilot's support; the rule picks up to four windows.
    Returns (windows in the order chosen, diagnostics, the pilot draws per state)."""
    box = P.events[key]
    sc = P0.scouts(box)
    dic = P0.dictionary(box)
    n_each = int(PILOT_FRAC * N) // (1 + len(sc))
    parts = [P.draw(rng, None, n_each)] + [P.draw(rng, w, n_each) for w in sc]
    idx, C = pool(parts)
    lq = P.logq(idx, sc)
    n = C.sum(axis=1)
    mult = C.sum(axis=0)
    diag = dict(n_pilot=int(n.sum()), fallback=None, predicted=[])
    ev = P.ind[key][idx]
    wins = None
    if float(mult @ ev) < MIN_EVENT_POINTS:
        diag["fallback"] = "event"
    else:
        f = fit(lq, n, mult)
        if not np.all(np.isfinite(f)):
            diag["fallback"] = "fit"
        else:
            lse = logsumexp(np.log(n) + f + lq, axis=1)
            Pt = np.exp(-(lse - lse.min())) * mult
            Pt /= Pt.sum()
            diag["p_pilot"] = float(Pt[ev].sum())
            cl = np.stack([P0.window_logq(P.phi[idx], P.psi[idx], w) for w in dic])
            chosen, hist = greedy_design(Pt, mult, ev, cl, max(M_WINDOWS))
            if len(chosen) < max(M_WINDOWS):
                diag["fallback"] = "rule"
            else:
                wins, diag["predicted"] = [dic[c] for c in chosen], hist
                diag["chosen"] = [int(c) for c in chosen]
    if wins is None:
        wins = [sc[i] for i in FALLBACK_ORDER]
    return wins, diag, (parts, sc)


# ------------------------------------------------------------------------------------------ one repetition
def analyse_design(P, rng, key, wins, n_prod, pilot=None):
    """Production draws of the design (target + wins) at equal allocation, each state's draws in two halves (the
    certificate's pilot and validation parts); every method on these draws.  `pilot`: the design pilot's draws
    (parts, scouts), added to the standard analysis MBAR-all."""
    K = 1 + len(wins)
    n_j = n_prod // K
    h1, h2 = n_j // 2, n_j - n_j // 2
    states = [None] + list(wins)
    a = [P.draw(rng, w, h1) for w in states]
    b = [P.draw(rng, w, h2) for w in states]
    ip, Cp = pool(a)
    iv, Cv = pool(b)
    ev_idx = P.where[key]
    lq_ev = P.logq(ev_idx, wins)
    cert = certificate(P.logq(ip, wins), Cp, P.logq(iv, wins), Cv, P.ind[key][iv], lq_ev)
    full = [merge(x, y) for x, y in zip(a, b)]
    ia, Ca = pool(full)
    lqa, eva = P.logq(ia, wins), P.ind[key][ia]
    t0 = time.process_time()
    mb = mbar_limit(lqa, Ca, eva)
    t_mbar = time.process_time() - t0
    lq_pop = P0.state_logq(P.phi, P.psi, wins)
    fstar = -logsumexp(lq_pop, axis=0)
    orc = oracle(lqa, Ca, eva, lq_ev, fstar - fstar[0])
    out = dict(K=K, n_state=int(n_j), cert_one=cert["one"], cert_two=cert["two"], half_width=cert["half_width"],
               lower_slack=cert.get("lower_slack"), seconds_cert=cert["seconds"], mbar_prod=mb, seconds_mbar=t_mbar,
               oracle=orc, hits_validation=int(Cv.sum(axis=0) @ P.ind[key][iv]))
    if pilot is not None:                                       # the standard analysis on every draw of the repetition
        parts, sc = pilot
        allw, draws = list(wins), list(full)
        draws[0] = merge(draws[0], parts[0])
        for w, d in zip(sc, parts[1:]):
            hit = [i for i, x in enumerate(allw) if np.allclose(x, w)]
            if hit:
                draws[1 + hit[0]] = merge(draws[1 + hit[0]], d)
            else:
                allw.append(w)
                draws.append(d)
        iall, Call = pool(draws)
        out["mbar_all"] = mbar_limit(P.logq(iall, allw), Call, P.ind[key][iall])
    return out


def one_rep(args):
    """One repetition of one event at one budget: the design pilot, the designs with 1, 2 and 4 windows, the
    target-only binomial limit."""
    pname, events, sha, key, N, seed_base, r = args
    P = _population(pname, events, sha)
    ek = sorted(P.events).index(key)
    iN = N_VALUES.index(N) if N in N_VALUES else 9
    rng = np.random.default_rng([seed_base, ek, iN, 0, r])
    t0 = time.process_time()
    wins, diag, pilot = pilot_design(P, rng, key, N)
    out = dict(r=r, pilot=diag, seconds_pilot=time.process_time() - t0, designs={})
    for m in M_WINDOWS:
        rg = np.random.default_rng([seed_base, ek, iN, m, r])
        out["designs"][m] = analyse_design(P, rg, key, wins[:m], N - diag["n_pilot"], pilot)
        out["designs"][m]["windows"] = [P0.fmt_window(w) for w in wins[:m]]
    k = int(np.random.default_rng([seed_base, ek, iN, 99, r]).binomial(N, P.p[key]))
    out["cp"] = (cp_upper(k, N), k)
    return out


def one_rep_exact(args):
    """Reference arm: the same rule applied to the EXACT population (no pilot, the whole budget in production)."""
    pname, events, sha, key, N, seed_base, r, wins = args
    P = _population(pname, events, sha)
    ek = sorted(P.events).index(key)
    iN = N_VALUES.index(N) if N in N_VALUES else 9
    out = dict(r=r, designs={})
    for m in M_WINDOWS:
        rg = np.random.default_rng([seed_base, ek, iN, 10 + m, r])
        out["designs"][m] = analyse_design(P, rg, key, wins[:m], N, None)
    return out


def one_rep_umbrella(args):
    """Umbrella-only design (no target): Theorem M1' and the standard interval, both events on the same draws."""
    pname, events, sha, N, seed_base, r = args
    P = _population(pname, events, sha)
    iN = N_VALUES.index(N) if N in N_VALUES else 9
    rng = np.random.default_rng([seed_base, 7, iN, 50, r])
    wins = P0.umbrella_ladder(UMBRELLA_WINDOWS, UMBRELLA_SIGMA_DEG)
    n_j = N // len(wins)
    h1, h2 = n_j // 2, n_j - n_j // 2
    a = [P.draw(rng, w, h1) for w in wins]
    b = [P.draw(rng, w, h2) for w in wins]
    ip, Cp = pool(a)
    iv, Cv = pool(b)
    lqf = lambda idx: np.column_stack([P0.phi_window_logq(P.phi[idx], w) for w in wins])     # noqa: E731
    keys = sorted(P.events)
    res, diag = certificate_unsampled(lqf(ip), Cp.sum(axis=1), Cp.sum(axis=0), lqf(iv), Cv.sum(axis=1), Cv.sum(axis=0),
                                      [P.ind[k][iv] for k in keys], [lqf(P.where[k]) for k in keys])
    ia, Ca = pool([merge(x, y) for x, y in zip(a, b)])
    lqa = lqf(ia)
    out = dict(r=r, diag=diag, events={})
    for k, cr in zip(keys, res):
        out["events"][k] = dict(cert=cr, mbar=mbar_limit_unsampled(lqa, Ca.sum(axis=1), Ca.sum(axis=0), P.ind[k][ia]))
    return out


def _blank_design():
    return dict(K=0, n_state=0, cert_one=(1.0, "error"), cert_two=(1.0, "error"), half_width=math.inf, lower_slack=None,
                seconds_cert=0.0, mbar_prod=(0.0, math.inf, 1.0), seconds_mbar=0.0, oracle=(1.0, "error"),
                hits_validation=0, mbar_all=(0.0, math.inf, 1.0), windows=["error"])


def safe_rep(args):
    """A repetition that raises is kept as a row in which every method is unusable, with the error text: it is
    counted, never dropped."""
    fn, rest = args
    try:
        return fn(rest)
    except Exception as err:                                   # noqa: BLE001
        if fn is one_rep_umbrella:
            keys = sorted(rest[1])
            return dict(r=rest[-1], error=repr(err)[:300], diag=dict(half_width=math.inf, reference=-1, seconds=0.0),
                        events={k: dict(cert=(1.0, "error"), mbar=(0.0, math.inf, 1.0)) for k in keys})
        r = rest[6]
        return dict(r=r, error=repr(err)[:300], pilot=dict(n_pilot=int(PILOT_FRAC * rest[4]), fallback="error", predicted=[]),
                    seconds_pilot=0.0, designs={m: _blank_design() for m in M_WINDOWS}, cp=(1.0, 0))


_POP = {}


def _population(name, events, sha):
    key = (name, json.dumps(events, sort_keys=True))
    if key not in _POP:
        _POP[key] = Population(name, events, sha)
    return _POP[key]


def exact_design(P, key):
    """The rule applied to the exact population (reference arm; computed once per event)."""
    dic = P0.dictionary(P.events[key])
    Pt = np.full(P.M, 1.0 / P.M)
    chosen, hist = greedy_design(Pt, None, P.ind[key], lambda c: P0.window_logq(P.phi, P.psi, dic[c]), max(M_WINDOWS),
                                ncand=len(dic))
    return [dic[c] for c in chosen], hist


def _exact_job(args):
    pname, events, sha, key = args
    return exact_design(_population(pname, events, sha), key)


# ------------------------------------------------------------------------------------------ runner
SURROGATE_EVENTS = {"L": [30, 90, 0, 90], "T": [-20, 20, -60, 60]}      # development only


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (np.floating, np.integer)):
        return x.item()
    if isinstance(x, float) and not math.isfinite(x):
        return None if math.isnan(x) else ("inf" if x > 0 else "-inf")
    return x


def main():
    from multiprocessing import Pool
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "exact-designs"])
    ap.add_argument("--population", choices=["surrogate", "real"], required=True)
    ap.add_argument("--events", default=None, help="JSON file {key: [phi_lo, phi_hi, psi_lo, psi_hi]} (degrees), with sha256 of the data")
    ap.add_argument("--seed-base", type=int, required=True)
    ap.add_argument("--reps", type=int, default=300)
    ap.add_argument("--procs", type=int, default=4)
    ap.add_argument("--arms", default="pilot,exact,umbrella")
    ap.add_argument("--N", default=",".join(str(n) for n in N_VALUES))
    ap.add_argument("--tag", required=True)
    ap.add_argument("--skip-existing", action="store_true", help="resume: cells whose file exists are not recomputed (same seeds)")
    a = ap.parse_args()
    sha = None
    if a.events:
        spec = json.load(open(a.events))
        events, sha = {k: tuple(v) for k, v in spec["events"].items()}, spec.get("sha256")
    else:
        if a.population != "surrogate":
            raise SystemExit("the real population needs --events")
        events = {k: tuple(v) for k, v in SURROGATE_EVENTS.items()}
    if eng_commit() != ENG_COMMIT:
        raise SystemExit("MC_ENG_LIB is not at commit " + ENG_COMMIT)
    P = _population(a.population, events, sha)
    keys = sorted(events)
    os.makedirs(RES, exist_ok=True)
    meta = dict(population=a.population, M=P.M, events={k: list(v) for k, v in events.items()}, p={k: P.p[k] for k in keys},
                event_points={k: int(len(P.where[k])) for k in keys}, seed_base=a.seed_base, reps=a.reps,
                eng_commit=eng_commit(), sha256=sha, alpha_f=ALPHA_F, delta_p=DELTA_P, delta_1=DELTA_1,
                pilot_frac=PILOT_FRAC, sigmas_deg=list(P0.SIGMAS_DEG), grid_step_deg=P0.GRID_STEP_DEG,
                umbrella=dict(windows=UMBRELLA_WINDOWS, sigma_deg=UMBRELLA_SIGMA_DEG), ess_min=ESS_MIN,
                min_event_points=MIN_EVENT_POINTS)
    arms = a.arms.split(",")
    Ns = [int(v) for v in a.N.split(",")]
    exact_file = os.path.join(RES, "%s_exact_designs.json" % a.tag)
    if a.cmd == "exact-designs" or ("exact" in arms and not os.path.exists(exact_file)):
        t0 = time.time()
        ex = {}
        with Pool(min(a.procs, len(keys))) as pl:
            got = pl.map(_exact_job, [(a.population, events, sha, k) for k in keys], chunksize=1)
        for k, (wins, hist) in zip(keys, got):
            ex[k] = dict(windows=[list(w) for w in wins], n_relvar=hist, text=[P0.fmt_window(w) for w in wins])
            print("exact-model design", k, ex[k]["text"], [round(h, 1) for h in hist], flush=True)
        with open(exact_file, "w") as fh:
            json.dump(dict(meta=meta, designs=ex, seconds=time.time() - t0), fh, indent=1)
        if a.cmd == "exact-designs":
            return
    for N in Ns:
        for arm in arms:
            cells = keys if arm != "umbrella" else ["both"]
            for key in cells:
                out = os.path.join(RES, "%s_%s_%s_%d.json" % (a.tag, arm, key, N))
                if a.skip_existing and os.path.exists(out):
                    print("kept    %s" % os.path.basename(out), flush=True)
                    continue
                t0 = time.time()
                if arm == "pilot":
                    jobs, fn = [(a.population, events, sha, key, N, a.seed_base, r) for r in range(a.reps)], one_rep
                elif arm == "exact":
                    wins = [tuple(w) for w in json.load(open(exact_file))["designs"][key]["windows"]]
                    jobs, fn = [(a.population, events, sha, key, N, a.seed_base, r, wins) for r in range(a.reps)], one_rep_exact
                else:
                    jobs, fn = [(a.population, events, sha, N, a.seed_base, r) for r in range(a.reps)], one_rep_umbrella
                with Pool(a.procs) as pl:
                    rows = pl.map(safe_rep, [(fn, j) for j in jobs], chunksize=1)
                nerr = sum("error" in r for r in rows)
                with open(out, "w") as fh:
                    json.dump(_jsonable(dict(meta=meta, arm=arm, event=key, N=N, seconds=time.time() - t0, errors=nerr, rows=rows)), fh)
                print("written %s  (%d repetitions, %d errors, %.0f s)" % (os.path.basename(out), len(rows), nerr, time.time() - t0), flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
