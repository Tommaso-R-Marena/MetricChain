"""Referee B: private rebuild of the PRE-REPAIR lr_intervals (not in git history: the module has a
single commit, which already contains the repair).  Rebuilt from MBAR_INTEGRATION.md section 8.2:
"the Newton iteration ran off to a saturated point with a numerically singular Hessian, and a
negative Newton decrement passed the convergence test"; the repair added (1) rejection of non-descent
steps, (2) rejection of points far from the start (reach), (3) rejection of unconverged gradients,
(4) rejection of any bound below a known point of the region.  Each guard can be switched off here
separately to see which one actually stops the failure.

Usage (repository root, PYTHONPATH=src):
    python experiments/eng/phase3/referee_b/defect_rebuild.py
"""
import json, math, os, sys
import numpy as np
from metricchain_eng.certinf import multistate as A
from metricchain_eng.certinf.multistate import _label_objective, mbar_fit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R


def min_tilted(f, d, lq, ls, s, w, guards, iters=200, tol=1e-11, reach=40.0):
    f0 = f.copy(); f = f.copy()
    val, g, H = _label_objective(f, lq, ls, s, w)
    val -= d @ f; g = g - d
    for _ in range(iters):
        try:
            step = np.linalg.solve(H[1:, 1:], -g[1:])
        except np.linalg.LinAlgError:
            return -math.inf, f0
        dec = float(-g[1:] @ step)
        if "descent" in guards and not (math.isfinite(dec) and dec >= 0.0 and np.all(np.isfinite(step))):
            return -math.inf, f0
        res = float(np.max(np.abs(g[1:])))
        if dec < tol and ("residual" not in guards or res < 1e-7):
            extra = res * reach * len(f) if "residual" in guards else 0.0
            return val - dec - extra - 1e-13, f
        t = 1.0
        while True:
            fn = f.copy(); fn[1:] += t * step
            vn, gn, Hn = _label_objective(fn, lq, ls, s, w)
            vn -= d @ fn
            if math.isfinite(vn) and vn <= val - 0.25 * t * dec:
                break
            t *= 0.5
            if t < 1e-12:
                return -math.inf, f0
        f, val, g, H = fn, vn, gn - d, Hn
        if "reach" in guards and float(np.max(np.abs(f - f0))) > reach:
            return -math.inf, f0
    return -math.inf, f0


def lr_intervals_variant(logq, counts, f_ref, alpha, k, weights, guards):
    """Same as the author's lr_intervals except that each guard of the repair is optional."""
    logq = np.asarray(logq, float); counts = np.asarray(counts, float)
    K = logq.shape[1]
    lo, hi = np.full((K, K), -np.inf), np.full((K, K), np.inf)
    np.fill_diagonal(lo, 0.0); np.fill_diagonal(hi, 0.0)
    act = np.flatnonzero(counts > 0); N = float(counts.sum())
    s = counts[act] / N; ls = np.log(s); lq = logq[:, act]
    w = np.asarray(weights, float) / float(np.sum(weights))
    fr = np.asarray(f_ref, float)[act]
    level = _label_objective(fr, lq, ls, s, w)[0] + math.log(1.0 / alpha) / N
    l_hat, f_hat = min_tilted(fr, np.zeros(len(act)), lq, ls, s, w, guards)
    if not math.isfinite(l_hat):
        return lo, hi
    gap = max(level - l_hat, 1e-300)
    H = _label_objective(f_hat, lq, ls, s, w)[2]
    kk = int(np.flatnonzero(act == k)[0])
    trace = []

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
            v, fm = min_tilted(start, c / mu, lq, ls, s, w, guards)
            if not math.isfinite(v):
                break
            u = mu * (level - v)
            if not math.isfinite(u):
                break
            if "known_point" in guards and not u >= c @ f_hat - 1e-9:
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
        c = np.zeros(len(act)); c[jj], c[kk] = 1.0, -1.0
        up, down = top(c), -top(-c)
        if "order" in guards and not down <= up:
            up, down = math.inf, -math.inf
        hi[k, j], lo[k, j] = up, down
        lo[j, k], hi[j, k] = -up, -down
    return lo, hi


def regression_model():
    """Model, sizes and seeds of tests/eng/test_certinf_multistate.py::test_lr_intervals_on_small_samples_regression."""
    M, n = 1000, 285
    x = (np.arange(M) + 0.5) / M
    V = 10.0 * ((x - 0.25) * (x - 0.75) / 0.0625) ** 2 + 2.0 * x
    lq = np.stack([-V] + [-V - 750.0 * (x - c) ** 2 for c in (0.30, 0.35, 0.40, 0.44, 0.47, 0.50)], axis=1)
    P = np.exp(lq - lq.max(axis=0)); P /= P.sum(axis=0)
    f = -(np.log(np.exp(lq - lq.max(axis=0)).sum(axis=0)) + lq.max(axis=0))
    return M, n, lq, P, f


def draw(child, M, n, P):
    rng = np.random.default_rng(child)
    rng.choice(M, size=4000, p=P[:, 0])
    draws = [rng.choice(M, size=2 * n, p=P[:, j]) for j in range(7)]
    pil = np.concatenate([q[:n] for q in draws])
    w = np.bincount(np.concatenate([q[n:] for q in draws]), minlength=M).astype(float)
    return pil, w


ALL = ("descent", "reach", "residual", "known_point", "order")


def main(out, which, nrep):
    M, n, lq, P, f = regression_model()
    cnt = np.full(7, float(n))
    children = np.random.SeedSequence([20261128, 8]).spawn(200)
    variants = {"none (pre-repair)": (), "all (= author)": ALL}
    for g in ALL:
        variants["all but " + g] = tuple(x for x in ALL if x != g)
    variants = {k_: v_ for i_, (k_, v_) in enumerate(variants.items()) if which == "all" or str(i_) in which.split(",")}
    res = {}
    reps = [3] + list(range(40, 40 + nrep))
    # reference brackets on rep 3 (the failing draw)
    for name, guards in variants.items():
        rows = []
        for r in reps:
            pil, w = draw(children[r], M, n, P)
            f_ref = mbar_fit(lq[pil], cnt)
            lo, hi = lr_intervals_variant(lq, cnt, f_ref, 0.02, 0, w, guards)
            rows.append(dict(rep=r, min_hi=float(np.min(hi[0, 1:])), max_lo=float(np.max(lo[0, 1:])),
                             lo_gt_hi=bool(np.any(lo[0] > hi[0])), nonfinite=int(np.sum(~np.isfinite(hi[0])) + np.sum(~np.isfinite(lo[0])))))
        res[name] = dict(rep3=rows[0], n_lo_gt_hi=sum(r_["lo_gt_hi"] for r_ in rows),
                         n_min_hi_below_minus1e3=sum(r_["min_hi"] < -1e3 for r_ in rows),
                         n_with_nonfinite=sum(r_["nonfinite"] > 0 for r_ in rows))
        print(name, json.dumps(res[name]), flush=True)
    if which != "ref":
        json.dump(res, open(out, "w"), indent=1)
        return
    # the author's routine and the referee's brackets on the failing draw
    pil, w = draw(children[3], M, n, P)
    f_ref = mbar_fit(lq[pil], cnt)
    lo, hi = A.lr_intervals(lq, cnt, f_ref, 0.02, 0, weights=w)
    u = -lq.T
    counts = np.zeros((7, M)); counts[0] = w  # pooled counts: label objective depends only on pooled counts and n_j
    # build per-state counts consistent with n_j (only pooled counts and n_j enter l)
    counts = np.zeros((7, M)); counts[0] = w; counts[0] *= 1.0
    # ref_mbar wants counts[j, x]; emulate: first row holds pooled counts, s_j enters via n_j -> pass separately
    ref = []
    cnt_mat = pooled_to_counts(w, cnt)
    fit, _ = R.mbar_fit(u, cnt_mat)
    for j in range(1, 7):
        up = R.lr_bracket(u, cnt_mat, f_ref, 0.02, j, 0, fit=fit)
        dn = R.lr_bracket(u, cnt_mat, f_ref, 0.02, 0, j, fit=fit)
        ref.append(dict(j=j, author=[float(lo[0, j]), float(hi[0, j])], ref_outer=[-dn["outer"], up["outer"]],
                        ref_inner=[-dn["inner"], up["inner"]], true=float(f[j] - f[0])))
    res["rep3_author_vs_reference"] = ref
    for r_ in ref:
        print(r_)
    json.dump(res, open(out, "w"), indent=1)


def pooled_to_counts(w, cnt):
    """Any split of the pooled counts w into rows with sums cnt gives the same label objective
    (it depends on the draws only through the pooled multiset and n_j)."""
    K = len(cnt); M = len(w)
    counts = np.zeros((K, M))
    pts = np.repeat(np.arange(M), w.astype(int))
    start = 0
    for j in range(K):
        nj = int(cnt[j]); np.add.at(counts[j], pts[start:start + nj], 1); start += nj
    return counts


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--variants", default="all")   # comma list of indices, or 'ref' for the rep-3 comparison only
    ap.add_argument("--nrep", type=int, default=20)
    a = ap.parse_args()
    tag = a.variants.replace(",", "-")
    main(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"out_defect_rebuild_{tag}.json"), a.variants, a.nrep)
