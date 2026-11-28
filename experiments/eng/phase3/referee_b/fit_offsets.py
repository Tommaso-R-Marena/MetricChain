"""Referee B: false convergence of the author's mbar_fit (BFGS from zero) under constant energy offsets.
Adding a constant C_j to the reduced energy of state j changes f*_j by +C_j and nothing else, so the
fit of the offset problem must equal the fit of the plain problem plus the offsets (differences).
Uses the model and pilot draws of the regression test (7 states, 285 draws per state) and of the
protocol at N = 4e4 (2857 per state).  Run from the repository root with PYTHONPATH=src.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R
import defect_rebuild as D
from metricchain_eng.certinf import multistate as A


def main():
    M, n, lq, P, f = D.regression_model()
    ch = np.random.SeedSequence([20261128, 8]).spawn(200)
    rows = []
    for trial in range(24):
        rng = np.random.default_rng([99, trial])
        scale = [10, 100, 1000][trial % 3]
        off = rng.uniform(-scale, scale, 7)
        nn = [285, 2857][trial % 2]
        idx = np.concatenate([rng.choice(M, size=nn, p=P[:, j]) for j in range(7)])
        cnt = np.full(7, float(nn))
        lqo = lq - off[None, :]
        fa = A.mbar_fit(lqo[idx], cnt)
        fb = A.mbar_fit(lq[idx], cnt)
        counts = D.pooled_to_counts(np.bincount(idx, minlength=M).astype(float), cnt)
        fr, info = R.mbar_fit(-lqo.T, counts)
        g = R._Tilted(-lqo.T, counts)
        ga, _, _ = g.grad_hess(fa - fa[0])
        err = float(np.max(np.abs((fa - fa[0]) - (fr - fr[0]))))
        err_plain = float(np.max(np.abs((fb - fb[0]) + (off - off[0]) - (fr - fr[0]))))
        obj_excess = float(R.label_objective(fa, -lqo.T, counts) - R.label_objective(fr, -lqo.T, counts))
        # consequence for lr_intervals when the (offset) pilot fit is used as reference and centre
        w = np.bincount(idx, minlength=M).astype(float)
        lo, hi = A.lr_intervals(lqo, cnt, fa, 0.02, 0, weights=w)
        rows.append(dict(trial=trial, scale=scale, n=nn, author_gmax=float(np.max(np.abs(ga))), ref_gmax=info["gmax"],
                         author_minus_ref_max=err, plain_plus_offsets_minus_ref=err_plain, objective_excess=obj_excess,
                         lr_finite_ends=int(np.isfinite(hi[0, 1:]).sum() + np.isfinite(lo[0, 1:]).sum())))
        print(rows[-1], flush=True)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_fit_offsets.json")
    json.dump(rows, open(out, "w"), indent=1)


if __name__ == "__main__":
    main()
