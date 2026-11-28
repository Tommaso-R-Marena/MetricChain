#!/usr/bin/env python
"""Experiment C of PREDICTIONS.md: adaptive selection and allocation of windows (independent draws).

    PYTHONPATH=src python experiments/eng/phase3/exp_c.py [--quick] [--workers 4]

Wide ladder W12 (target and twelve windows on both sides of the barrier), event ``barrier``, Gamma = 1.
Every arm spends N draws, half of them in the pilot.  Output: results/exp_C.json.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p3lib as L  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
K = 13
ALL, LEFT, T0 = list(range(K)), list(range(7)), [0]
ARMS = ("C-eq", "C-sel", "C-geo", "C-ada", "C-ora", "C-cert", "C-cert-ora")
CELLS = [("R10", 40000), ("R10", 200000), ("R14", 40000)]


def variance(s, Wc, ck):
    """Asymptotic variance (times the number of draws) of the multistate estimate of ln p(event) when a fraction
    s[j] of the draws comes from state j; Wc[:, :K] = p_j / (N m) at reference points with weights ck, last column
    the event restricted target (an unsampled state); state 0 is the target."""
    den = Wc[:, :K] @ s
    keep = den > 0
    O = (Wc[keep].T * (ck[keep] / den[keep])) @ Wc[keep]
    ev, V = np.linalg.eigh(O)
    A = (V * np.sqrt(np.clip(ev, 0.0, None))) @ V.T
    Nd = np.concatenate([s, [0.0]])
    Th = A @ np.linalg.pinv(np.eye(K + 1) - (A * Nd) @ A, rcond=1e-9, hermitian=True) @ A
    return float(Th[0, 0] + Th[-1, -1] - 2 * Th[0, -1])


def optimise(Wc, ck, floor0=0.05, drop=0.02, mask=None):
    """Fractions minimising ``variance`` over the states of ``mask`` (default all; target at least floor0; states
    below ``drop`` removed)."""
    mask = np.ones(K, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
    idx = np.flatnonzero(mask)
    e0 = np.zeros(K)
    e0[0] = 1.0

    def s_of(th):
        e = np.zeros(K)
        e[idx] = np.exp(th - th.max())
        return floor0 * e0 + (1 - floor0) * e / e.sum()

    def obj(th):
        v = variance(s_of(th), Wc, ck)
        return math.log(v) if v > 0 and math.isfinite(v) else 50.0

    starts = [np.zeros(len(idx))]
    if mask.all():
        starts.append(np.where(np.arange(K) < 7, 0.0, -4.0))
    best = None
    for start in starts:
        r = minimize(obj, start, method="L-BFGS-B", options=dict(maxiter=300))
        if best is None or r.fun < best.fun:
            best = r
    s = s_of(best.x)
    s[(s < drop) & (np.arange(K) != 0)] = 0.0
    s /= s.sum()
    return s, float(variance(s, Wc, ck)), float(variance(np.full(K, 1.0 / K), Wc, ck))


def candidates():
    """Ladders for the certificate-aware rule: the target with a run of consecutive windows that ends at the
    barrier from the left (windows i..6 or i..7) or from the right (windows 6..j or 7..j), and all states."""
    out = [np.ones(K, dtype=bool)]
    for i in (1, 2, 3):
        for j in (6, 7):
            out.append(np.isin(np.arange(K), [0] + list(range(i, j + 1))))
    for i in (6, 7):
        for j in (10, 11, 12):
            out.append(np.isin(np.arange(K), [0] + list(range(i, j + 1))))
    return out


def cert_design(Wc, ck):
    """Post hoc rule (dated note in PREDICTIONS.md): among the candidate ladders S, with fractions optimised for the
    variance inside S, minimise (ln(1/alpha_f) + |S| - 1) x variance - the squared width of the likelihood-ratio
    region to second order, the term |S| - 1 being the price of a reference point fitted on a pilot of equal size."""
    best = None
    for mask in candidates():
        s, v, _ = optimise(Wc, ck, mask=mask)
        if not (v > 0 and math.isfinite(v)):
            continue
        score = (math.log(1.0 / L.ALPHA_F) + int(np.sum(s > 0)) - 1) * v
        if best is None or score < best[0]:
            best = (score, s)
    return best[1] if best is not None else np.full(K, 1.0 / K)


def exact_weights(P, f):
    return np.column_stack([P, P[:, 0] * f / float(P[:, 0] @ f)]), np.ones(P.shape[0])


def pilot_weights(lq, Cp, f0, f):
    n, c = Cp.sum(axis=1), Cp.sum(axis=0)
    keep = c > 0
    W = np.exp(f0 + lq[keep] - logsumexp(np.log(n) + f0 + lq[keep], axis=1)[:, None])
    wk = W[:, 0] * f[keep]
    p = float(c[keep] @ wk)
    if not p > 0:
        return None, None
    return np.column_stack([W, wk / p]), c[keep]


def work(args):
    ci, mname, N, idx, reps = args
    lq, P = L.make_model(centres=L.W12, **L.MODELS[mname])
    f = L.EVENTS["barrier"]
    evs, envs = [f], [L.gam(1.0)]
    s_ora, _, _ = optimise(*exact_weights(P, f))
    s_cert_ora = cert_design(*exact_weights(P, f))
    kids = np.random.SeedSequence([L.SEED, 3, ci]).spawn(reps)
    out = []
    Nh = N // 2
    for r in idx:
        rng = np.random.default_rng(kids[r])
        rec = {}
        eq = np.full(K, Nh // K)
        Cp, Cv = L.draw(rng, P, eq), L.draw(rng, P, eq)
        pr = L.prepare(lq, Cp, Cv)
        rec["C-eq"] = L.evaluate(pr, evs, envs)[(0, 0)]
        pred = {name: L.evaluate(pr, evs, envs, pool=pool, rehearse=True)[(0, 0)][0] for name, pool in (("all", ALL), ("left", LEFT), ("target", T0))}
        best = min(pred, key=lambda q: (pred[q], {"target": 0, "left": 1, "all": 2}[q]))
        rec["C-sel"] = L.evaluate(pr, evs, envs, pool={"all": ALL, "left": LEFT, "target": T0}[best])[(0, 0)]
        rec["sel_choice"] = best
        rec["hw C-eq"] = pr.get("half_width")
        geo = np.where(np.arange(K) < 7, Nh // 7, 0)
        prg = L.prepare(lq, L.draw(rng, P, geo), L.draw(rng, P, geo))
        rec["C-geo"] = L.evaluate(prg, evs, envs)[(0, 0)]
        rec["hw C-geo"] = prg.get("half_width")
        Wc, ck = pilot_weights(lq, Cp, pr["f0"], f)
        if Wc is None:
            s_ada = np.full(K, 1.0 / K)
        else:
            s_ada, _, _ = optimise(Wc, ck)
        s_cert = np.full(K, 1.0 / K) if Wc is None else cert_design(Wc, ck)
        rec["s_ada"], rec["s_cert"] = s_ada.tolist(), s_cert.tolist()
        for name, s in (("C-ada", s_ada), ("C-ora", s_ora), ("C-cert", s_cert), ("C-cert-ora", s_cert_ora)):
            pra = L.prepare(lq, Cp, L.draw(rng, P, np.floor(s * Nh)))
            rec[name] = L.evaluate(pra, evs, envs)[(0, 0)]
            rec["hw " + name] = pra.get("half_width")
        out.append((r, rec))
    return ci, out, (s_ora.tolist(), s_cert_ora.tolist())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    reps = 4 if a.quick else 200
    jobs = []
    for ci, (mname, N) in enumerate(CELLS):
        for chunk in np.array_split(np.arange(reps), max(1, reps // 10)):
            jobs.append((ci, mname, N, [int(r) for r in chunk], reps))
    t0 = time.time()
    got, ora = {ci: [] for ci in range(len(CELLS))}, {}
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        for ci, out, s_ora in ex.map(work, jobs):
            got[ci].extend(out)
            ora[ci] = s_ora
    res = []
    for ci, (mname, N) in enumerate(CELLS):
        rows = [q[1] for q in sorted(got[ci], key=lambda q: q[0])]
        lq, P = L.make_model(centres=L.W12, **L.MODELS[mname])
        truth = float(P[:, 0] @ L.EVENTS["barrier"])
        Wc, ck = exact_weights(P, L.EVENTS["barrier"])
        cell = dict(model=mname, N=N, reps=len(rows), truth=truth, s_oracle=ora[ci][0], s_cert_oracle=ora[ci][1],
                    s_adaptive_mean=np.mean([q["s_ada"] for q in rows], axis=0).tolist(),
                    s_cert_mean=np.mean([q["s_cert"] for q in rows], axis=0).tolist(),
                    cert_states_mean=float(np.mean([np.sum(np.array(q["s_cert"]) > 0) for q in rows])),
                    cert_left_only=float(np.mean([np.sum(np.array(q["s_cert"])[7:]) == 0 for q in rows])),
                    exact_variance=dict(equal13=variance(np.full(K, 1.0 / K), Wc, ck),
                                        left7=variance(np.where(np.arange(K) < 7, 1.0 / 7, 0.0), Wc, ck),
                                        oracle=variance(np.array(ora[ci][0]), Wc, ck),
                                        cert_oracle=variance(np.array(ora[ci][1]), Wc, ck)),
                    sel_choice={c: int(sum(q["sel_choice"] == c for q in rows)) for c in ("all", "left", "target")},
                    table={m: L.summary([q[m][0] for q in rows], [q[m][1] == "certified" for q in rows], truth) for m in ARMS},
                    half_width={m: float(np.median([q["hw " + m] for q in rows if q.get("hw " + m) is not None]))
                                for m in ARMS if m != "C-sel"})
        res.append(cell)
    with open(os.path.join(HERE, "results", "exp_C_quick.json" if a.quick else "exp_C.json"), "w") as fh:
        json.dump(dict(seed=L.SEED, centres=L.W12, cells=res), fh, indent=1)
    for cell in res:
        print(f"== {cell['model']} N={cell['N']} reps={cell['reps']} truth {cell['truth']:.3e}")
        print("   oracle fractions  " + " ".join(f"{v:.2f}" for v in cell["s_oracle"]))
        print("   adaptive (mean)   " + " ".join(f"{v:.2f}" for v in cell["s_adaptive_mean"]))
        print("   cert-aware oracle " + " ".join(f"{v:.2f}" for v in cell["s_cert_oracle"]))
        print("   cert-aware (mean) " + " ".join(f"{v:.2f}" for v in cell["s_cert_mean"])
              + f"   states {cell['cert_states_mean']:.1f}, left ladder only in {cell['cert_left_only']:.2f} of runs")
        print(f"   exact variance x N: {cell['exact_variance']}; pool chosen by C-sel: {cell['sel_choice']}; half-widths {cell['half_width']}")
        for m in ARMS:
            s = cell["table"][m]
            print(f"   {m:6s} x{s['median_ratio']:.3f} q90 x{s['q90_ratio']:.3f} wrong {s['wrong']:.3f} unusable {s['unusable']:.2f}")
    print(f"total {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
