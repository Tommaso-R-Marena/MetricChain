"""Division 9, Phase III -- supplement S4: public alchemical data (alchemtest 1.0.0, GROMACS).

Block-against-rest check of uncertainty estimates for the end-to-end free-energy difference
(docs/mbar/phase3/PROTOCOL_SUPPLEMENT.md, S4).  No trajectory is generated.

    python public_data.py            all three systems: block analysis, full-data analysis, design diagnostic
"""
import json
import os
import sys
import time
import warnings

import numpy as np

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))
import chains as ch                                              # noqa: E402
from d9mbar import population as pop                             # noqa: E402
from d9mbar.certificates import classifier_evalue, lr_confidence_region, restricted_interval   # noqa: E402
from d9mbar.estimators import fitted_distributions, mbar, plugin_variance                     # noqa: E402
from bench_robustness import hist_classifier                     # noqa: E402

RES = os.path.join(HERE, "results")
ALPHA = 0.05
Z95 = 1.959963984540054


def load(system):
    """List over states of arrays (frames, K): reduced potential (kT) of every state at the frames of
    state k, in time order.  States are ordered along the alchemical path."""
    import alchemtest.gmx as g
    from alchemlyb.parsing.gmx import extract_u_nk
    if system.startswith("benzene"):
        files = g.load_benzene()["data"]["Coulomb" if system.endswith("coulomb") else "VDW"]
    else:
        d = g.load_ethanol()["data"]
        files = list(d["Coulomb"]) + list(d["VDW"])
    out, own = [], []
    for fpath in files:
        u = extract_u_nk(fpath, T=300)
        lam = tuple(np.atleast_1d(u.index[0][1:]).astype(float).round(6))
        cols = [tuple(np.atleast_1d(c).astype(float).round(6)) for c in u.columns]
        own.append(cols.index(lam))
        out.append(u.values.astype(float))
    order = np.argsort(own)
    assert sorted(own) == list(range(len(files))), own
    return [out[i] for i in order]


def stack(frames, strides):
    kept = [f[::s] for f, s in zip(frames, strides)]
    U = np.vstack(kept)
    y = np.concatenate([np.full(len(k), i) for i, k in enumerate(kept)])
    return U, y


def potential_series(frames, U, y, f, c):
    """z(x) = sum_j pi_j(x) v_j, v = L^+ c, along every (unthinned) trajectory, from the fit (U, y, f)."""
    K = len(frames)
    n = np.bincount(y, minlength=K).astype(float)
    def pi_of(E):
        Z = np.log(n)[None, :] + f[None, :] - E
        Z -= Z.max(axis=1, keepdims=True)
        p = np.exp(Z)
        return p / p.sum(axis=1, keepdims=True)
    p = pi_of(U)
    L = np.diag(n) - p.T @ p
    v = np.linalg.pinv(L) @ c
    return [pi_of(fr) @ v for fr in frames]


def analyse(frames, full=False):
    """Standard practice, the potential-based variant, the region, adjacent sub-ladders, the model check."""
    K = len(frames)
    c = np.zeros(K)
    c[0], c[-1] = -1.0, 1.0
    out = {}
    t0 = time.time()
    g_own = np.array([ch.ips_inefficiency(fr[:, k]) for k, fr in enumerate(frames)])
    s_own = np.ceil(g_own - 1e-9).astype(int)
    U, y = stack(frames, s_own)
    f, _ = mbar(U, y)
    est = float(c @ f)
    se = float(np.sqrt(max(plugin_variance(U, y, c, f=f), 0.0)))
    out["standard"] = dict(estimate=est, se=se, g=g_own.tolist(), kept=int(len(y)), seconds=time.time() - t0)
    # (ii) inefficiency of the MBAR potential of the contrast
    t0 = time.time()
    zs = potential_series(frames, U, y, f, c)
    g_z = np.array([ch.ips_inefficiency(z) for z in zs])
    s_z = np.ceil(g_z - 1e-9).astype(int)
    Uz, yz = stack(frames, s_z)
    fz, _ = mbar(Uz, yz)
    out["potential"] = dict(estimate=float(c @ fz), se=float(np.sqrt(max(plugin_variance(Uz, yz, c, f=fz), 0.0))),
                            g=g_z.tolist(), kept=int(len(yz)), seconds=time.time() - t0)
    # (iii) region of Theorem B2 on the thinned samples of (i)
    t0 = time.time()
    reg = lr_confidence_region(U, y, alpha=ALPHA, n_batches=8)
    d = dict(status=reg.status)
    if reg.status == "OK":
        lo, hi = reg.interval(c)
        d.update(interval=[float(lo), float(hi)], regret=reg.meta.get("regret"))
    d["seconds"] = time.time() - t0
    out["region"] = d
    t0 = time.time()
    ratios = []
    for i in range(K - 1):
        cp = np.zeros(K)
        cp[i], cp[i + 1] = -1.0, 1.0
        try:
            lo, hi, _ = restricted_interval(U, y, cp, states=(i, i + 1), alpha=ALPHA)
            se_p = np.sqrt(max(plugin_variance(U, y, cp, f=f), 0.0))
            ratios.append(float((hi - lo) / (2 * Z95 * se_p)) if np.isfinite(hi - lo) and se_p > 0 else float("inf"))
        except (ValueError, RuntimeError):
            ratios.append(float("nan"))
    out["adjacent_pairs"] = dict(width_over_asymptotic=ratios, seconds=time.time() - t0)
    # (iv) model check
    t0 = time.time()
    try:
        logE, _ = classifier_evalue(U, y, hist_classifier(U[:, -1] - U[:, 0], y, U, K), n_batches=8)
        out["model_check"] = dict(logE=float(logE), reject=bool(logE >= np.log(1 / ALPHA)), seconds=time.time() - t0)
    except (ValueError, RuntimeError) as err:
        out["model_check"] = dict(failed=repr(err)[:100])
    if full:
        import pymbar
        m = pymbar.MBAR(U.T, np.bincount(y, minlength=K))
        fp = np.asarray(m.f_k)
        out["pymbar_max_abs_difference"] = float(np.max(np.abs((fp - fp[0]) - (f - f[0]))))
        P = fitted_distributions(U, y, f)
        nu = pop.contrast_measure(P, c)
        cost = s_own.astype(float)
        n_now = np.bincount(y, minlength=K).astype(float)
        budget = float(cost @ n_now)
        s_opt, V_opt, _ = pop.optimal_allocation(P, nu, cost=cost, budget=budget, kind="measure", iters=5000, tol=1e-7)
        V_now = pop.variance(P, n_now, nu)
        out["design"] = dict(variance_ratio_optimal_over_actual=float(V_opt / V_now),
                             fraction_of_frames_optimal=(s_opt * cost / budget).round(4).tolist(),
                             fraction_of_frames_actual=(n_now * cost / budget).round(4).tolist())
    return out


def main():
    report = {}
    for system in ("benzene_coulomb", "benzene_vdw", "ethanol"):
        frames = load(system)
        K, T = len(frames), min(len(f) for f in frames)
        frames = [f[:T] for f in frames]
        rep = dict(states=K, frames_per_state=T, blocks=[])
        t0 = time.time()
        rep["full"] = analyse(frames, full=True)
        for b in range(8):
            lo, hi = (b * T) // 8, ((b + 1) * T) // 8
            blk = analyse([f[lo:hi] for f in frames])
            rest = [np.vstack([f[:lo], f[hi:]]) for f in frames]
            g_r = np.array([ch.ips_inefficiency(fr[:, k]) for k, fr in enumerate(rest)])
            Ur, yr = stack(rest, np.ceil(g_r - 1e-9).astype(int))
            fr_, _ = mbar(Ur, yr)
            c = np.zeros(K)
            c[0], c[-1] = -1.0, 1.0
            ref, se_ref = float(c @ fr_), float(np.sqrt(max(plugin_variance(Ur, yr, c, f=fr_), 0.0)))
            allow = Z95 * se_ref
            row = dict(block=b, reference=ref, se_reference=se_ref)
            for meth in ("standard", "potential"):
                e, s_ = blk[meth]["estimate"], blk[meth]["se"]
                row[meth] = dict(estimate=e, se=s_, covers=bool(abs(e - ref) <= Z95 * s_ + allow), median_g=float(np.median(blk[meth]["g"])),
                                 max_g=float(np.max(blk[meth]["g"])), kept=blk[meth]["kept"])
            r = blk["region"]
            row["region"] = dict(status=r["status"])
            if r["status"] == "OK":
                a, bb = r["interval"]
                row["region"].update(covers=bool(a - allow <= ref <= bb + allow), width=bb - a,
                                     width_over_standard=(bb - a) / (2 * Z95 * blk["standard"]["se"]), regret=r.get("regret"))
            rat = np.array(blk["adjacent_pairs"]["width_over_asymptotic"], float)
            row["adjacent_pairs_median_ratio"] = float(np.nanmedian(rat))
            row["adjacent_pairs_infinite"] = int(np.sum(~np.isfinite(rat)))
            row["model_check"] = blk["model_check"]
            row["seconds"] = {k: blk[k].get("seconds") for k in ("standard", "potential", "region", "adjacent_pairs", "model_check")}
            rep["blocks"].append(row)
            print(system, "block", b, "ref %.3f +- %.3f | standard %.3f +- %.3f %s | potential %.3f +- %.3f %s | region %s %s width ratio %s | adjacent %.2f | check %s"
                  % (ref, se_ref, row["standard"]["estimate"], row["standard"]["se"], row["standard"]["covers"],
                     row["potential"]["estimate"], row["potential"]["se"], row["potential"]["covers"], r["status"],
                     row["region"].get("covers"), None if "width_over_standard" not in row["region"] else round(row["region"]["width_over_standard"], 2),
                     row["adjacent_pairs_median_ratio"], row["model_check"].get("reject")), flush=True)
        rep["seconds"] = round(time.time() - t0, 1)
        fu = rep["full"]
        print(system, "FULL: estimate %.4f +- %.4f (standard), %.4f +- %.4f (potential); pymbar diff %.1e; region %s; median g own %.1f, potential %.1f; design ratio %.3f"
              % (fu["standard"]["estimate"], fu["standard"]["se"], fu["potential"]["estimate"], fu["potential"]["se"], fu["pymbar_max_abs_difference"],
                 fu["region"].get("interval"), np.median(fu["standard"]["g"]), np.median(fu["potential"]["g"]), fu["design"]["variance_ratio_optimal_over_actual"]), flush=True)
        report[system] = rep
        with open(os.path.join(RES, "public_data.json"), "w") as fh:
            json.dump(report, fh, indent=1)
    print("written public_data.json")


if __name__ == "__main__":
    main()
