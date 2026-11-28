#!/usr/bin/env python
"""Experiment E of PREDICTIONS.md: replay of the certificate on existing public umbrella-sampling data.

    PYTHONPATH=src python experiments/eng/phase3/exp_e.py

Data (data/pymbar_umbrella/, see its README): 26 umbrellas on the chi torsion of valine 111 of T4 lysozyme L99A,
all at 300 K, 501 snapshots each.  The target is the unbiased torsion distribution, which no umbrella samples;
the certificate is Theorem M1' of docs/engineering/phase3/VERIFICATION.md (unsampled target).  All density ratios
are functions of the torsion alone, so every supremum is taken over a one-dimensional range.  There is no ground
truth: this measures usability, not validity.  Output: results/exp_E.json.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):       # before numpy is imported
    os.environ.setdefault(_v, "1")

import numpy as np
from scipy.special import logsumexp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3lib as L  # noqa: E402
from metricchain_eng.certinf import lrregion  # noqa: E402
from metricchain_eng.certinf.lrregion import lr_intervals  # noqa: E402  (proven ends; dated note of 23:10 UTC)
from metricchain_eng.certinf.multistate import certify_upper_pooled  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "pymbar_umbrella")
KT = 0.0083144626 * 300.0            # kJ/mol
DEG = math.pi / 180.0
STEP = 0.01                          # degrees: grid on which suprema over the torsion are taken


def wrap(d):
    return (np.asarray(d, dtype=float) + 180.0) % 360.0 - 180.0


EVENTS = {"eclipsed 0": lambda c: np.abs(wrap(c)) <= 15.0,
          "eclipsed 120": lambda c: np.abs(wrap(c - 120.0)) <= 15.0,
          "eclipsed -120": lambda c: np.abs(wrap(c + 120.0)) <= 15.0,
          "well (15, 105)": lambda c: (wrap(c) > 15.0) & (wrap(c) < 105.0),
          "well (135, 225)": lambda c: np.abs(wrap(c - 180.0)) < 45.0,
          "well (-105, -15)": lambda c: (wrap(c) > -105.0) & (wrap(c) < -15.0)}


def load():
    cen = np.loadtxt(os.path.join(DATA, "centers.dat"))
    chi = []
    for l in range(len(cen)):
        with open(os.path.join(DATA, f"prod{l}_dihed.xvg")) as fh:
            chi.append(wrap([float(ln.split()[1]) for ln in fh if ln.strip() and ln[0] not in "#@"]))
    return cen[:, 0], cen[:, 1], chi


def logq(chi, centres, spring):
    """ln q_l(chi) - ln q_target(chi) = -(bias of umbrella l)/kT; spring constants in kJ/mol/rad^2."""
    d = wrap(np.asarray(chi, dtype=float)[:, None] - centres[None, :]) * DEG
    return -0.5 * spring[None, :] * d * d / KT


def envelope(x, s, f0, a, b, centres, spring):
    """ln W0 and the factors rho_lo <= rho <= rho_hi at torsions x: the target density over the sampling mixture is
    (a positive constant) x W0 x rho, W0 = 1 / sum_j s_j e^{f0_j} q_j, when a_j <= h_j - h_0 <= b_j (h = f* - f0)."""
    t = np.log(s) + f0 + logq(x, centres, spring)
    lden = logsumexp(t, axis=1)
    lom = t - lden[:, None]
    return -lden, np.exp(-logsumexp(lom + b, axis=1)), np.exp(-logsumexp(lom + a, axis=1))


def fit_newton(lq, n, f_init=None):
    """The multistate fit by the Newton iteration of ``lrregion`` (it stops cleanly at the rounding floor, where
    ``p3lib.fit`` can spend minutes in its line search); f[0] = 0."""
    n = np.asarray(n, dtype=float)
    s = n / n.sum()
    y0 = np.zeros(len(n)) if f_init is None else np.asarray(f_init, dtype=float)
    y, _, _, _, ok = lrregion._newton(y0, s, lq, np.log(s), s, np.full(len(lq), 1.0 / len(lq)), int(np.argmax(s)))
    if not ok:
        y = L.fit(lq, n, np.ones(len(lq)), f_init)
    return y - y[0]


def estimates(rng, lq, n, fv, boot=200):
    """Multistate estimate of the event probabilities under the unsampled target, standard error of the logarithm
    (target and event as two unsampled states), and the bootstrap 95th percentile."""
    def point(lq_, n_, f_, f_init=None):
        fh = fit_newton(lq_, n_, f_init)
        lse = logsumexp(np.log(n_) + fh + lq_, axis=1)
        w = np.exp(-(lse - lse.min()))
        return fh, lse, w, (f_ * w[:, None]).sum(axis=0) / w.sum()

    fh, lse, w, p = point(lq, n, fv)
    W = np.exp(fh + lq - lse[:, None])
    se = []
    for e in range(fv.shape[1]):
        if not p[e] > 0:
            se.append(math.inf)
            continue
        Wa = np.column_stack([W, w / w.sum(), w * fv[:, e] / float(w @ fv[:, e])])
        O = Wa.T @ Wa
        ev, V = np.linalg.eigh(O)
        A = (V * np.sqrt(np.clip(ev, 0.0, None))) @ V.T
        Nd = np.concatenate([n, [0.0, 0.0]])
        Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
        se.append(math.sqrt(max(float(Th[-2, -2] + Th[-1, -1] - 2 * Th[-2, -1]), 0.0)))
    start = np.concatenate([[0], np.cumsum(n).astype(int)])
    bs = np.empty((boot, fv.shape[1]))
    for b in range(boot):
        idx = np.concatenate([rng.integers(start[l], start[l + 1], size=int(n[l])) for l in range(len(n))])
        bs[b] = point(lq[idx], n, fv[idx], fh)[3]
    return fh, p, np.array(se), np.quantile(bs, 0.95, axis=0)


def run(c, centres, spring, chi, rng):
    Kst = len(centres)
    # The inefficiency, hence the stride and the number of validation snapshots, comes from the FIRST half of each
    # series only: the validation counts must be fixed before the validation part is looked at (hypothesis (H1)
    # of Theorem M1; dated note of 2026-11-28, about 22:50 UTC, in PREDICTIONS.md).
    half = [len(chi[l]) // 2 for l in range(Kst)]
    g = [L.stat_ineff(wrap(chi[l][:half[l]] - centres[l])) for l in range(Kst)]
    st = [max(1, math.ceil(c * gl)) for gl in g]
    pil = [chi[l][0:half[l]:st[l]] for l in range(Kst)]
    val = [chi[l][half[l]::st[l]] for l in range(Kst)]
    n_p, n_v = np.array([len(v) for v in pil], dtype=float), np.array([len(v) for v in val], dtype=float)
    xp, xv = np.concatenate(pil), np.concatenate(val)
    lqp, lqv = logq(xp, centres, spring), logq(xv, centres, spring)
    grid = -180.0 + STEP * (np.arange(int(round(360.0 / STEP))) + 0.5)
    lip = math.exp(float(spring.max()) / KT * math.pi * (STEP * DEG) / 2.0)      # sup over the line / sup over the grid
    out = dict(c=c, inefficiency_median=float(np.median(g)), inefficiency_max=float(np.max(g)),
               retained_pilot=[int(v) for v in n_p], retained_validation=[int(v) for v in n_v], events={})
    names = list(EVENTS)

    # standard practice: all retained snapshots, multistate estimate, asymptotic and bootstrap limits
    xa = np.concatenate([np.concatenate([pil[l], val[l]]) for l in range(Kst)])
    fa = np.column_stack([EVENTS[e](xa) for e in names]).astype(float)
    t0 = time.time()
    fh, p, se, boot = estimates(rng, logq(xa, centres, spring), n_p + n_v, fa)
    print(f"[c={c:g}] estimates and bootstrap {time.time() - t0:.0f} s; retained {int((n_p + n_v).sum())}", file=sys.stderr, flush=True)

    # plug-in product test (not a certificate): the full-data fit used as if it were exact, every snapshot a draw
    sa = (n_p + n_v) / (n_p + n_v).sum()
    zero = np.zeros(Kst)
    lWa, _, _ = envelope(xa, sa, fh, zero, zero, centres, spring)
    lWag, _, _ = envelope(grid, sa, fh, zero, zero, centres, spring)

    ok = bool(np.all(n_p > 0) and np.all(n_v > 0))
    if ok:
        f0 = fit_newton(lqp, n_p)
        fval = fit_newton(lqv, n_v, f0)                       # diagnostic only: do the two halves agree?
        out["pilot_minus_validation_fit_max"] = float(np.max(np.abs((f0 - f0[0]) - (fval - fval[0]))))
        reg = lrregion.Region(lqv, n_v, f0, L.ALPHA_F)
        if reg.usable:                                         # N (l(pilot fit) - l(validation fit)): the regret
            out["regret_of_the_pilot_fit"] = float(reg.gap * n_v.sum() - math.log(1.0 / L.ALPHA_F))
            out["regret_expected_for_independent_draws"] = 0.5 * (Kst - 1) * (1.0 + float(n_v.sum() / n_p.sum()))
        t0 = time.time()
        lr_v = lr_intervals(lqv, n_v, f0, L.ALPHA_F, 0)
        out["seconds_region_validation"] = time.time() - t0
        print(f"[c={c:g}] region of the validation part {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
        t0 = time.time()
        lr_p = lr_intervals(lqp, n_p, f0, L.ALPHA_F, 0)
        print(f"[c={c:g}] region of the pilot part {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
        d0 = f0 - f0[0]
        a_v, b_v, a_p = lr_v[0][0] - d0, lr_v[1][0] - d0, lr_p[0][0] - d0
        a_v[0] = b_v[0] = a_p[0] = 0.0
        s = n_v / n_v.sum()
        hw = 0.5 * (b_v - a_v)[1:]
        out["half_width_max"], out["half_width_median"] = float(np.max(hw)), float(np.median(hw))
        out["unbounded_intervals"] = int(np.sum(~np.isfinite(hw)))
        lWg, _, rhig = envelope(grid, s, f0, a_v, b_v, centres, spring)
        lWv, rlov, rhiv = envelope(xv, s, f0, a_v, b_v, centres, spring)
        c0 = float(np.median(envelope(xp, s, f0, zero, zero, centres, spring)[0]))
        cfac = 2.0 * math.exp(2.0 * max(0.0, float(np.max(-a_p)))) if np.all(np.isfinite(a_p)) else 8.0
    for e, name in enumerate(names):
        fg = EVENTS[name](grid)
        row = dict(estimate=float(p[e]), se_log=float(se[e]),
                   asymptotic_upper=float(min(1.0, p[e] * math.exp(L.Z95 * se[e]))) if math.isfinite(se[e]) else 1.0,
                   bootstrap_upper=float(min(1.0, boot[e])),
                   retained_in_event=int(fa[:, e].sum()))
        big = float(np.max(np.exp(lWag - np.median(lWa))[fg])) * lip
        b = certify_upper_pooled(fa[:, e], np.exp(lWa - np.median(lWa)), np.exp(lWa - np.median(lWa)), big, 0.0, 1.0, L.DELTA_1)
        row["plug_in_test"] = (float(b.value), b.status)
        if not ok:
            row["certified"] = (1.0, "abstain:empty umbrella")
        else:
            big = cfac * float(np.max(np.exp(lWg - c0)[fg])) * lip
            if float(np.max((np.exp(lWg - c0) * rhig)[fg])) * lip > big:
                row["certified"] = (1.0, "abstain:bound")
            else:
                b = certify_upper_pooled(EVENTS[name](xv).astype(float), np.exp(lWv - c0) * rlov, np.exp(lWv - c0) * rhiv,
                                         big, 0.0, 1.0, L.DELTA_P)
                row["certified"] = (float(b.value), b.status)
        row["certified_over_estimate"] = row["certified"][0] / row["estimate"] if row["estimate"] > 0 else None
        out["events"][name] = row
    return out


def main():
    centres, spring, chi = load()
    rng = np.random.default_rng(np.random.SeedSequence([L.SEED, 5]))
    res = [run(c, centres, spring, chi, rng) for c in (0.0, 1.0, 3.0)]
    with open(os.path.join(HERE, "results", "exp_E.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, umbrellas=len(centres), snapshots=[len(v) for v in chi], kT=KT, grid_step_degrees=STEP, runs=res), fh, indent=1)
    for r in res:
        print(f"== stride factor c={r['c']:g}: inefficiency median {r['inefficiency_median']:.1f} max {r['inefficiency_max']:.1f}; "
              f"retained validation per umbrella median {int(np.median(r['retained_validation']))} min {min(r['retained_validation'])}; "
              f"half-width median {r.get('half_width_median')} max {r.get('half_width_max')} unbounded {r.get('unbounded_intervals')}")
        for name, row in r["events"].items():
            print(f"   {name:17s} estimate {row['estimate']:.3e} (n in event {row['retained_in_event']:5d}) asym <= {row['asymptotic_upper']:.3e} "
                  f"boot <= {row['bootstrap_upper']:.3e} plug-in test <= {row['plug_in_test'][0]:.3e} [{row['plug_in_test'][1]}] "
                  f"certified <= {row['certified'][0]:.3e} [{row['certified'][1]}]"
                  + (f" = x{row['certified_over_estimate']:.3g}" if row["certified_over_estimate"] else ""))


if __name__ == "__main__":
    main()
