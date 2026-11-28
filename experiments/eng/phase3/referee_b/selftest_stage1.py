"""Stage-1 self-checks of ref_mbar (no author code).  Usage: python selftest_stage1.py"""
import json, sys, os
import numpy as np
from scipy.optimize import minimize
sys.path.insert(0, os.path.dirname(__file__))
import ref_mbar as R


def instance(rng, K, M, nmax, spread=3.0, offsets=0.0):
    x = np.linspace(-1, 1, M)
    centres = rng.uniform(-1, 1, K)
    kap = rng.uniform(2, 30, K)
    u = kap[:, None] * (x[None, :] - centres[:, None]) ** 2 + spread * rng.standard_normal((K, M)) * 0.3
    u += rng.uniform(-offsets, offsets, K)[:, None]
    n = rng.integers(0, nmax + 1, K)
    n[rng.integers(K)] = max(n.max(), 1)
    counts = np.zeros((K, M))
    for j in range(K):
        p = np.exp(-(u[j] - u[j].min())); p /= p.sum()
        counts[j] = rng.multinomial(n[j], p)
    return u, counts


def main():
    rng = np.random.default_rng(20261128)
    rows = []
    for it in range(60):
        K = int(rng.integers(2, 6)); M = int(rng.integers(20, 200))
        u, counts = instance(rng, K, M, int(rng.integers(1, 100)), offsets=[0, 1000][it % 2])
        f, info = R.mbar_fit(u, counts)
        S = np.flatnonzero(counts.sum(1) > 0)
        k = int(S[0]); j = int(S[-1])
        if j == k:
            continue
        # pilot reference: exact f* plus noise
        fref = R.exact_f(u) + rng.normal(0, 0.3, K)
        br = R.lr_bracket(u, counts, fref, 0.05, j, k, fit=f)
        # independent check: SLSQP maximisation of f_j - f_k subject to l <= t
        t = br["t"]
        x0 = np.nan_to_num(f)[S]
        jj, kk = list(S).index(j), list(S).index(k)
        def obj(z):
            ff = np.zeros(K); ff[S] = z; return -(z[jj] - z[kk])
        def con(z):
            ff = np.zeros(K); ff[S] = z; return t - R.label_objective(ff, u, counts)
        res = minimize(obj, x0, constraints=[dict(type="ineq", fun=con)], method="SLSQP",
                       options=dict(maxiter=500, ftol=1e-12))
        slsqp = -res.fun if con(res.x) >= -1e-9 else np.nan
        rows.append(dict(K=K, M=M, outer=br["outer"], inner=br["inner"], slsqp=float(slsqp),
                         gmax=info["gmax"], ok=bool(br["inner"] <= br["outer"] + 1e-9 and
                                                     (np.isnan(slsqp) or slsqp <= br["outer"] + 1e-7))))
    bad = [r for r in rows if not r["ok"]]
    gaps = [r["outer"] - r["inner"] for r in rows if np.isfinite(r["outer"])]
    summ = dict(n=len(rows), bad=len(bad), max_gap=float(max(gaps)), median_gap=float(np.median(gaps)),
                max_gmax=float(max(r["gmax"] for r in rows)),
                max_slsqp_minus_outer=float(np.nanmax([r["slsqp"] - r["outer"] for r in rows])))
    print(json.dumps(summ, indent=1))
    if bad:
        print(bad[:3])
    json.dump(dict(summary=summ, rows=rows), open(os.path.join(os.path.dirname(__file__), "out_selftest_stage1.json"), "w"), indent=1)


if __name__ == "__main__":
    main()


def test_envelope_and_certificate():
    """Envelope encloses the true ratio when f* is inside the intervals; certificate with exact
    weights is an upper bound in repeated sampling (single-state, Gamma = 1)."""
    rng = np.random.default_rng(7)
    K, M = 4, 120
    u, _ = instance(rng, K, M, 1)
    fs = R.exact_f(u); s = np.full(K, 0.25); k = 0
    d = fs - fs[k]
    A = d - rng.uniform(0, 1, K); B = d + rng.uniform(0, 1, K)
    lWlo, lWhi = R.envelopes_ref(u, s, k, A, B)
    lW = R.true_logW(u, s, k, fs)
    enc = bool(np.all(lWlo <= lW + 1e-12) and np.all(lW <= lWhi + 1e-12))
    # certificate: event = top 10% grid points of state k energy, exact W
    pk = np.exp(-(u[k] - fs[k]))
    ev = (np.arange(M) > 100).astype(float)
    V = float(np.dot(pk, ev))
    mix = (s[:, None] * np.exp(-(u - fs[:, None]))).sum(0)
    wrong = 0; taus = []
    for r in range(200):
        xc = rng.multinomial(400, mix / mix.sum())
        W = np.exp(lW)
        Bv = float(np.max(W * ev)) * 1.0001
        bets = np.array([0.1, 0.3, 0.6, 0.9]) / Bv
        res = R.certify_upper_ref(xc, ev, W, W, 0.0, 1.0, Bv, bets, 0.05)
        if res["status"] == "ok":
            taus.append(res["tau"]); wrong += res["tau"] < V
    return dict(envelope_encloses=enc, V=V, cert_wrong=int(wrong), cert_runs=len(taus),
                cert_median_ratio=float(np.median(taus) / V))


if __name__ == "__main__":
    print(test_envelope_and_certificate())
