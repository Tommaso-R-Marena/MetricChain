"""Division 9, Phase III -- secondary endpoints of the frozen local controls (Addendum A, item 12).

(a) Region of Theorem B2 and asymptotic interval on the equal-steps trajectories of the main run
    (the same seeds: trajectory set 0), thinned by ceil(m * ghat_k), m = 1, 2, 3, and by the stride
    with |lambda_2|^stride <= 0.01 (exact spectrum).  First 300 replicates.
(b) Wrong start (Metropolis cells): chain k starts at the grid point nearest the centre of state
    K-1-k, no burn-in, equal steps; the first d steps are discarded, d = 0, 10, 100, 1000; thinning by
    ceil(ghat_k); model check of Theorem B5 with the 24-bin histogram predictor.  300 replicates.
No theorem covers these uses of the region and the check (the draws are correlated).
"""
import argparse
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "bench"))
import chains as ch                                              # noqa: E402
import local_controls as lc                                      # noqa: E402
from d9mbar.certificates import asymptotic_interval, classifier_evalue, lr_confidence_region   # noqa: E402
from bench_robustness import hist_classifier                     # noqa: E402

RES = os.path.join(HERE, "results")
ALPHA = 0.05
LEVELS = ("ghat", "2ghat", "3ghat", "spectral")


def analyse(sm, kept, with_check=False, xgrid=None):
    """Region, asymptotic interval (and model check) on thinned trajectories, kept in time order."""
    K = sm["K"]
    U = np.vstack([-sm["logq"][:, t].T for t in kept])
    y = np.concatenate([np.full(len(t), k) for k, t in enumerate(kept)])
    c = sm["c"]
    truth = float(c @ sm["f"])
    d = dict(kept=int(len(y)))
    try:
        reg = lr_confidence_region(U, y, alpha=ALPHA, n_batches=8)
        d["status"] = reg.status
        if reg.status == "OK":
            lo, hi = reg.interval(c)
            d["lr_cover"], d["lr_width"] = bool(lo <= truth <= hi), float(hi - lo)
            d["lr_joint"] = bool(reg.contains(sm["f"]))
        lo, hi = asymptotic_interval(U, y, c)
        d["asy_cover"], d["asy_width"] = bool(lo <= truth <= hi), float(hi - lo)
        if with_check:
            xs = np.concatenate([xgrid[t] for t in kept])
            logE, _ = classifier_evalue(U, y, hist_classifier(xs, y, U, K), n_batches=8)
            d["reject"] = bool(logE >= np.log(1 / ALPHA))
    except (ValueError, RuntimeError) as err:
        d["failed"] = repr(err)[:100]
    return d


def part_a(args):
    cell, r = args
    st = lc.setup(cell)
    sm, K = st["sm"], st["K"]
    tr = [lc.simulate(st, 0, k, r, int(st["n_equal"][k])) for k in range(K)]
    g = np.array([ch.ips_inefficiency(-sm["logq"][k][tr[k]]) for k in range(K)])
    out = dict(r=r)
    for lev in LEVELS:
        if lev == "spectral":
            stride = [1 if st["slem"][k] <= 0 else int(np.ceil(np.log(0.01) / np.log(st["slem"][k]) - 1e-9)) for k in range(K)]
        else:
            m = {"ghat": 1, "2ghat": 2, "3ghat": 3}[lev]
            stride = [int(np.ceil(m * g[k] - 1e-9)) for k in range(K)]
        out[lev] = analyse(sm, [tr[k][::max(stride[k], 1)] for k in range(K)])
        out[lev]["max_stride"] = int(max(stride))
    return out


def part_b(args):
    cell, r = args
    st = lc.setup(cell)
    sm, K = st["sm"], st["K"]
    x0, ks = (np.asarray(v, float) for v in ch._HARMONIC[cell[0]][:2])
    out = dict(r=r)
    tr = []
    for k in range(K):
        start = int(np.argmin(np.abs(sm["grid"] - x0[K - 1 - k])))
        rng = np.random.default_rng([lc.SEED + r, lc.cell_id(cell), 9, k])
        n = int(st["n_equal"][k])
        tr.append(ch.kernel_chains(st["kern"][k], np.array([start]), rng.random((1, n)))[0])
    for d in (0, 10, 100, 1000):
        kept = []
        for k in range(K):
            t = tr[k][d:]
            kept.append(t[::int(np.ceil(ch.ips_inefficiency(-sm["logq"][k][t]) - 1e-9))])
        a = analyse(sm, kept, with_check=True, xgrid=sm["grid"])
        f_err = None
        try:
            counts = np.stack([np.bincount(t, minlength=sm["J"]) for t in kept])
            f, _ = ch.mbar_grid(sm["logq"], counts)
            f_err = float(sm["c"] @ f - sm["c"] @ sm["f"])
        except Exception:                                         # noqa: BLE001
            pass
        a["err"] = f_err
        out["d%d" % d] = a
    return out


def rate(rows, key, field):
    v = [r[key][field] for r in rows if field in r[key]]
    return (float(np.mean(v)), len(v)) if v else (None, 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["a", "b"])
    ap.add_argument("--reps", type=int, default=300)
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    out = a.out or os.path.join(RES, "local_controls_certificate_%s.json" % a.part)
    cells = lc.FROZEN if a.part == "a" else [c for c in lc.FROZEN if c[1] == "M"]
    report = dict(part=a.part, replicates=a.reps, cells=[])
    for cell in cells:
        t0 = time.time()
        with Pool(a.procs) as pool:
            rows = pool.map(part_a if a.part == "a" else part_b, [(cell, r) for r in range(a.reps)], chunksize=4)
        S = dict(cell=list(cell), levels={})
        for key in (LEVELS if a.part == "a" else ("d0", "d10", "d100", "d1000")):
            d = dict(median_kept=float(np.median([r[key]["kept"] for r in rows])),
                     failed=int(sum("failed" in r[key] for r in rows)))
            st = {}
            for r in rows:
                st[r[key].get("status")] = st.get(r[key].get("status"), 0) + 1
            d["status"] = {str(k): v for k, v in st.items()}
            for field in ("lr_cover", "lr_joint", "asy_cover", "reject"):
                d[field], d[field + "_n"] = rate(rows, key, field)
            for field in ("lr_width", "asy_width"):
                v = [r[key][field] for r in rows if field in r[key]]
                d["median_" + field] = float(np.median(v)) if v else None
            if a.part == "b":
                e = [r[key]["err"] for r in rows if r[key].get("err") is not None]
                d["rmse"] = float(np.sqrt(np.mean(np.square(e)))) if e else None
            else:
                d["max_stride"] = int(np.median([r[key]["max_stride"] for r in rows]))
            S["levels"][key] = d
        S["seconds"] = round(time.time() - t0, 1)
        report["cells"].append(S)
        print(cell, {k: (v["lr_cover"], v["lr_joint"], v["asy_cover"], v.get("reject"), round(v["median_lr_width"] or -1, 3), round(v["median_asy_width"] or -1, 3))
                     for k, v in S["levels"].items()}, "sec", S["seconds"], flush=True)
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
    print("written", out)


if __name__ == "__main__":
    main()
