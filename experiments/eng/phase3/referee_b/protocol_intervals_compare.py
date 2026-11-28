"""Referee B: the author's lr_intervals against the referee's brackets on the draws of the protocol
(models R10/R14, N = 4e4 and 2e5, validation half, f_ref = pilot fit), a few repetitions per cell.
Also the author's intervals on the failing draw of the regression test (repetition 3).
Run from the repository root with PYTHONPATH=src.
"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R
import stage3_repro as S
import defect_rebuild as D
from metricchain_eng.certinf import multistate as A


def compare(u, Cp, Cv):
    K = u.shape[0]
    cnt = Cv.sum(1)
    f0, _ = R.mbar_fit(u, Cp)             # same centre for both (the referee's pilot fit)
    lo, hi = A.lr_intervals(-u.T, cnt, f0, S.ALPHA_F, 0, weights=Cv.sum(0))
    fit, _ = R.mbar_fit(u, Cv)
    rows = []
    for j in range(1, K):
        up = R.lr_bracket(u, Cv, f0, S.ALPHA_F, j, 0, fit=fit)
        dn = R.lr_bracket(u, Cv, f0, S.ALPHA_F, 0, j, fit=fit)
        rows.append(dict(j=j, author=[float(lo[0, j]), float(hi[0, j])],
                         ref_outer=[-dn["outer"], up["outer"]], ref_inner=[-dn["inner"], up["inner"]],
                         excess_lo=float(-dn["outer"] - lo[0, j]), excess_hi=float(hi[0, j] - up["outer"]),
                         violation=bool(hi[0, j] < up["inner"] - 1e-9 or lo[0, j] > -dn["inner"] + 1e-9)))
    return rows


def main():
    out = {}
    for cell in (0, 1, 4, 5):
        mname, gamma, N = S.CELLS[cell]
        x, u = S.model(mname)
        P = np.exp(-(u - u.min(axis=1, keepdims=True))); P /= P.sum(axis=1, keepdims=True)
        res = []
        for rep in range(3):
            rng = np.random.default_rng([555, cell, rep])
            n = (N // 7) // 2 * 2
            Cp = np.zeros((7, S.M)); Cv = np.zeros((7, S.M))
            for j in range(7):
                d = rng.choice(S.M, size=n, p=P[j])
                Cp[j] = np.bincount(d[: n // 2], minlength=S.M); Cv[j] = np.bincount(d[n // 2:], minlength=S.M)
            res.append(compare(u, Cp, Cv))
        exl = [r["excess_lo"] for rr in res for r in rr]; exh = [r["excess_hi"] for rr in res for r in rr]
        out[f"{mname} N={N}"] = dict(reps=res, max_excess=float(max(exl + exh)), median_excess=float(np.median(exl + exh)),
                                    violations=sum(r["violation"] for rr in res for r in rr))
        print(mname, N, out[f"{mname} N={N}"]["median_excess"], out[f"{mname} N={N}"]["max_excess"],
              out[f"{mname} N={N}"]["violations"], flush=True)
    # failing draw of the regression test
    M, n, lq, P, f = D.regression_model()
    ch = np.random.SeedSequence([20261128, 8]).spawn(200)
    pil, w = D.draw(ch[3], M, n, P)
    cnt = np.full(7, float(n))
    f_ref = A.mbar_fit(lq[pil], cnt)
    lo, hi = A.lr_intervals(lq, cnt, f_ref, 0.02, 0, weights=w)
    counts = D.pooled_to_counts(w, cnt)
    fit, _ = R.mbar_fit(-lq.T, counts)
    rr = []
    for j in range(1, 7):
        up = R.lr_bracket(-lq.T, counts, f_ref, 0.02, j, 0, fit=fit)
        dn = R.lr_bracket(-lq.T, counts, f_ref, 0.02, 0, j, fit=fit)
        rr.append(dict(j=j, author=[float(lo[0, j]), float(hi[0, j])], ref_outer=[-dn["outer"], up["outer"]],
                       ref_inner=[-dn["inner"], up["inner"]], true=float(f[j] - f[0])))
        print(rr[-1], flush=True)
    out["regression_rep3"] = rr
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_protocol_intervals.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
