"""Referee B, stage 2: differential / adversarial testing of the author's multistate module
against the clean-room reference (ref_mbar).  Run from the repository root with PYTHONPATH=src:
    python experiments/eng/phase3/referee_b/diff_test.py --n 200 --seed 1 --out out_diff_seed1.json
"""
import argparse, json, math, os, sys, time, traceback
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R
from metricchain_eng.certinf import multistate as A  # author's module, black box


def make_instance(rng, regime):
    K = int(rng.integers(2, 9))
    M = int(rng.choice([20, 50, 200, 1000]))
    x = np.linspace(-1, 1, M)
    if regime == "weak":        # nearly broken overlap: narrow, far apart wells
        kap = rng.uniform(80, 400, K); centres = np.sort(rng.uniform(-1, 1, K))
    else:
        kap = rng.uniform(2, 40, K); centres = rng.uniform(-1, 1, K)
    u = kap[:, None] * (x[None, :] - centres[:, None]) ** 2 + 0.5 * rng.standard_normal((K, M))
    if regime == "offset":
        u += rng.uniform(-1000, 1000, K)[:, None]
    nmax = int(rng.choice([1, 3, 10, 50, 300]))
    n = rng.integers(0, nmax + 1, K)
    if regime == "unsampled":
        n[rng.integers(K)] = 0
    pos = np.flatnonzero(n > 0)
    if len(pos) < 2:  # at least two sampled states
        idx = rng.choice(K, 2, replace=False); n[idx] = np.maximum(n[idx], 1)
    counts = np.zeros((K, M))
    for j in range(K):
        p = np.exp(-(u[j] - u[j].min())); p /= p.sum()
        counts[j] = rng.multinomial(int(n[j]), p)
    return u, counts


def draw_case(rng, regime):
    u, counts = make_instance(rng, regime)
    K = u.shape[0]
    fs = R.exact_f(u)
    n = counts.sum(1); S = np.flatnonzero(n > 0)
    k = int(rng.choice(S))
    ref_kind = rng.choice(["exact", "near", "far", "pilot"])
    if ref_kind == "exact":
        f_ref = fs.copy()
    elif ref_kind == "near":
        f_ref = fs + rng.normal(0, 0.3, K)
    elif ref_kind == "far":
        f_ref = fs + rng.normal(0, 20, K)
    else:  # pilot fit from an independent sample of the same design
        u2, c2 = u, np.zeros_like(counts)
        for j in range(K):
            p = np.exp(-(u[j] - u[j].min())); p /= p.sum()
            c2[j] = rng.multinomial(int(n[j]), p)
        f_ref, _ = R.mbar_fit(u, c2)
        f_ref = np.where(np.isnan(f_ref), 0.0, f_ref)
        if np.any(c2.sum(1)[S] == 0):
            f_ref = fs + rng.normal(0, 0.3, K)
    alpha = float(rng.choice([0.02, 0.05, 0.2]))
    return u, counts, f_ref, k, alpha, ref_kind


def bracket(u, counts, f_ref, alpha, j, k, fit, author_val):
    """Referee bracket: fast search first; full search when the bracket is not tight or the author's
    value falls below the fast outer end (so that a violation is judged against the best inner value)."""
    b = R.lr_bracket(u, counts, f_ref, alpha, j, k, fit=fit, iters=40, fast=True)
    if not np.isfinite(b["outer"]):
        return b
    if author_val < b["outer"] - 1e-7 * max(1.0, abs(b["outer"])):
        b2 = R.lr_bracket(u, counts, f_ref, alpha, j, k, fit=fit)
        b = dict(outer=min(b["outer"], b2["outer"]), inner=max(b["inner"], b2["inner"]), full=True)
    return b


def author_call(u, counts, f_ref, alpha, k):
    nx = counts.sum(0); X = np.flatnonzero(nx > 0)
    logq = (-u[:, X]).T
    return A.lr_intervals(logq, counts.sum(1), f_ref, alpha, k, weights=nx[X])


def run(n_inst, seed, out):
    regimes = ["plain", "weak", "offset", "unsampled"]
    recs = []
    t_start = time.time()
    for it in range(n_inst):
        regime = regimes[it % 4]
        rng = np.random.default_rng([seed, it])   # instance (seed, it) is reproducible alone
        u, counts, f_ref, k, alpha, ref_kind = draw_case(rng, regime)
        K = u.shape[0]; fs = R.exact_f(u); n = counts.sum(1); S = np.flatnonzero(n > 0)
        rec = dict(it=it, regime=regime, K=K, M=u.shape[1], n=n.astype(int).tolist(), k=k,
                   ref=str(ref_kind), alpha=alpha)
        t_inst = time.time()
        # --- fits
        try:
            nx = counts.sum(0); X = np.flatnonzero(nx > 0)
            fa = A.mbar_fit((-u[:, X]).T, counts.sum(1), weights=nx[X])
            fr, info = R.mbar_fit(u, counts)
            g = R._Tilted(u, counts)
            ga, _, _ = g.grad_hess(fa[S] - fa[S][0])
            rec["fit_author_gmax"] = float(np.max(np.abs(ga)))
            rec["fit_ref_gmax"] = info["gmax"]
            rec["fit_maxdiff"] = float(np.nanmax(np.abs((fa - fa[S][0]) - (fr - fr[S][0]))))
            rec["fit_obj_excess"] = float(R.label_objective(np.nan_to_num(fa), u, counts) - R.label_objective(np.nan_to_num(fr), u, counts))
        except Exception as e:
            rec["fit_crash"] = repr(e)
        # --- intervals
        try:
            lo, hi = author_call(u, counts, f_ref, alpha, k)
        except Exception as e:
            rec["lr_crash"] = repr(e) + traceback.format_exc()[-300:]
            recs.append(rec); continue
        fit, _ = R.mbar_fit(u, counts)
        pairs = []
        truth_in = True
        for j in S:
            if j == k:
                continue
            ah, al = float(hi[k, j]), float(lo[k, j])
            up = bracket(u, counts, f_ref, alpha, j, k, fit, ah)
            dn = bracket(u, counts, f_ref, alpha, k, j, fit, -al)
            p = dict(j=int(j), a_hi=ah, a_lo=al, r_hi_in=up["inner"], r_hi_out=up["outer"],
                     r_lo_in=-dn["inner"], r_lo_out=-dn["outer"], true=float(fs[j] - fs[k]))
            p["nan"] = bool(math.isnan(ah) or math.isnan(al))
            p["viol_hi"] = bool(ah < up["inner"] - 1e-7 * max(1, abs(up["inner"])))
            p["viol_lo"] = bool(al > -dn["inner"] + 1e-7 * max(1, abs(dn["inner"])))
            p["loose_hi"] = ah - up["outer"]
            p["loose_lo"] = -dn["outer"] - al
            p["width_ref"] = up["outer"] - (-dn["outer"])
            truth_in &= (-dn["outer"] <= fs[j] - fs[k] <= up["outer"])
            pairs.append(p)
        rec["pairs"] = pairs
        rec["truth_in_ref_box"] = bool(truth_in)
        # --- envelopes: author vs reference, with author's intervals, and truth enclosure
        try:
            nx = counts.sum(0); X = np.flatnonzero(nx > 0)
            Ainf = np.where(np.isfinite(lo[k]), lo[k], -np.inf); Binf = np.where(np.isfinite(hi[k]), hi[k], np.inf)
            f0 = np.where(np.isnan(fit), 0.0, fit)
            La, Ua = A.weight_envelopes((-u).T, counts.sum(1), f0, k, lo, hi)
            s = counts.sum(1) / counts.sum()
            lWlo, lWhi = R.envelopes_ref(u, s, k, Ainf, Binf)
            lW = R.true_logW(u, s, k, fs)
            with np.errstate(divide="ignore"):
                rec["env_maxrel_diff_lo"] = float(np.nanmax(np.abs(np.log(np.maximum(La, 1e-300)) - np.maximum(lWlo, -690))))
                rec["env_maxrel_diff_hi"] = float(np.nanmax(np.abs(np.log(Ua) - lWhi)))
            box_ok = all(lo[k, j] <= fs[j] - fs[k] <= hi[k, j] for j in S)
            rec["author_box_contains_truth"] = bool(box_ok)
            Wt = np.exp(lW)
            rec["env_encloses_truth"] = bool(np.all(La <= Wt * (1 + 1e-9)) and np.all(Wt <= Ua * (1 + 1e-9)))
            rec["env_nan"] = bool(np.any(np.isnan(La)) or np.any(np.isnan(Ua)))
        except Exception as e:
            rec["env_crash"] = repr(e)
        rec["secs"] = round(time.time() - t_inst, 2)
        recs.append(rec)
        json.dump(dict(seed=seed, summary=summarise(recs), records=recs), open(out, "w"), indent=0, default=float)
        if time.time() - t_start > 420:
            break
    summ = summarise(recs)
    json.dump(dict(seed=seed, summary=summ, records=recs), open(out, "w"), indent=0, default=float)
    print(json.dumps(summ, indent=1))


def summarise(recs):
    P = [p for r in recs for p in r.get("pairs", [])]
    fin_hi = [p for p in P if np.isfinite(p["a_hi"])]
    fin_lo = [p for p in P if np.isfinite(p["a_lo"])]
    inf_hi = [p for p in P if not np.isfinite(p["a_hi"])]
    loose = np.array([p["loose_hi"] for p in fin_hi] + [p["loose_lo"] for p in fin_lo])
    wid = np.array([p["width_ref"] for p in fin_hi])
    return dict(
        instances=len(recs), pairs=len(P),
        crashes=sum(1 for r in recs if any(k.endswith("crash") for k in r)),
        violations=sum(p["viol_hi"] + p["viol_lo"] for p in P),
        nan=sum(p["nan"] for p in P),
        author_infinite_ends=len(inf_hi) + sum(1 for p in P if not np.isfinite(p["a_lo"])),
        author_infinite_where_ref_finite=sum(1 for p in P if (not np.isfinite(p["a_hi"]) and np.isfinite(p["r_hi_out"])) or (not np.isfinite(p["a_lo"]) and np.isfinite(p["r_lo_out"]))),
        looseness_median=float(np.median(loose)) if len(loose) else None,
        looseness_p95=float(np.quantile(loose, 0.95)) if len(loose) else None,
        looseness_max=float(np.max(loose)) if len(loose) else None,
        fit_author_gmax_max=float(max((r.get("fit_author_gmax", 0) for r in recs), default=0)),
        fit_author_bad=sum(1 for r in recs if r.get("fit_author_gmax", 0) > 1e-6),
        env_not_enclosing_when_box_true=sum(1 for r in recs if r.get("author_box_contains_truth") and r.get("env_encloses_truth") is False),
        env_nan=sum(1 for r in recs if r.get("env_nan")),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=100); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default="out_diff.json")
    a = ap.parse_args()
    run(a.n, a.seed, a.out)
