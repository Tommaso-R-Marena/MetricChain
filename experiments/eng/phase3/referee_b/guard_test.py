"""Referee B: test of the inner solver of the author's lr_intervals (multistate._min_tilted, repaired)
and of the rebuilt pre-repair solver (defect_rebuild.min_tilted with no guards), multiplier by
multiplier.  For each (instance, direction c, multiplier mu) the solvers return a claimed LOWER
estimate v of inf_f g(f), g = l - (c/mu).f.  The referee computes
    g_att  = g at the referee's own Newton point (an attained value, so inf g <= g_att), and
    D      = the referee's Fenchel-dual lower bound (inf g >= D, proved).
v > g_att + 1e-10 is a PROVEN failure of the claimed lower estimate (the resulting dual bound
mu (level - v) would be below the true sup for any level at which it is used).

    python experiments/eng/phase3/referee_b/guard_test.py --n 60 --seed 3
"""
import argparse, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R
import diff_test as T
import defect_rebuild as DR
from metricchain_eng.certinf import multistate as A


VARIANTS = {"noguard": (), "descent_only": ("descent",), "reach_only": ("reach",),
            "residual_only": ("residual",), "all_but_descent": ("reach", "residual"),
            "all_but_reach": ("descent", "residual"), "all_but_residual": ("descent", "reach")}


def case_arrays(u, counts):
    nx = counts.sum(0); X = np.flatnonzero(nx > 0)
    n = counts.sum(1); act = np.flatnonzero(n > 0); N = n.sum()
    s = n[act] / N
    lq = (-u[:, X]).T[:, act]
    w = nx[X] / nx[X].sum()
    return lq, np.log(s), s, w, act


def run(nins, seed, out):
    recs = []; t0 = time.time()
    regimes = ["plain", "weak", "offset", "unsampled", "regression"]
    Mreg, nreg, lqreg, Preg, freg = DR.regression_model()
    children = np.random.SeedSequence([20261128, 8]).spawn(200)
    for it in range(nins):
        regime = regimes[it % 5]
        rng = np.random.default_rng([seed, it])
        if regime == "regression":
            pil, w = DR.draw(children[[3, 40, 41, 42, 43, 44][it // 5 % 6]], Mreg, nreg, Preg)
            u = -lqreg.T; counts = DR.pooled_to_counts(w, np.full(7, float(nreg)))
            f_start = A.mbar_fit(lqreg[pil], np.full(7, float(nreg)))
        else:
            u, counts, f_ref, k, alpha, _ = T.draw_case(rng, regime)
            f_start = np.nan_to_num(f_ref)
        lq, ls, s, w, act = case_arrays(u, counts)
        if len(act) < 2:
            continue
        fit, _ = R.mbar_fit(u, counts)
        base = R._Tilted(u, counts)
        fs0 = f_start[act] - f_start[act][0]
        for trial in range(4):
            j, kk = rng.choice(len(act), 2, replace=False)
            c = np.zeros(len(act)); c[j] = 1; c[kk] = -1
            mu_min = 1.0 / s[kk]
            for rel in (1e-6, 1e-4, 1e-2, 0.1, 1.0, 10.0, 1e3):
                mu = mu_min * (1 + rel)
                v = s.copy(); v[j] += 1 / mu; v[kk] = s[kk] - 1 / mu
                if v[kk] <= 0:
                    continue
                obj = R._Tilted(u, counts, v)
                fr, _ = R._newton(obj, fit[act] - fit[act][0], tol=1e-13)
                g_att = obj.val(fr)
                Pf = obj.feasible_P(obj.pis(fr))
                D = obj.dual(Pf) if Pf is not None else -np.inf
                rec = dict(it=it, regime=regime, K=len(act), mu_rel=rel, g_att=g_att, D=D)
                for name, fun in [("author", lambda: A._min_tilted(fs0.copy(), c / mu, lq, ls, s, w))] + \
                        [(vn, (lambda gg: (lambda: DR.min_tilted(fs0.copy(), c / mu, lq, ls, s, w, gg)))(gv))
                         for vn, gv in VARIANTS.items()]:
                    try:
                        est, fm = fun()
                    except Exception as e:
                        est = float("nan"); rec[name + "_crash"] = repr(e)
                    rec[name] = float(est)
                    rec[name + "_fail"] = bool(np.isfinite(est) and est > g_att + 1e-10 * max(1, abs(g_att)))
                    rec[name + "_excess"] = float(est - g_att) if np.isfinite(est) else None
                recs.append(rec)
        if time.time() - t0 > 540:
            break
    summ = {}
    for name in ["author"] + list(VARIANTS):
        finite = [r for r in recs if np.isfinite(r[name])]
        summ[name] = dict(calls=len(recs), finite=len(finite), fails=sum(r[name + "_fail"] for r in recs),
                          max_excess=max((r[name + "_excess"] for r in finite), default=None),
                          worst=sorted((r for r in finite), key=lambda r: -r[name + "_excess"])[:3])
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "worst"} for k, v in summ.items()}, indent=1))
    json.dump(dict(seed=seed, summary=summ, records=recs), open(out, "w"), indent=0, default=float)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60); ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    run(a.n, a.seed, a.out or os.path.join(os.path.dirname(os.path.abspath(__file__)), f"out_guard_seed{a.seed}.json"))
