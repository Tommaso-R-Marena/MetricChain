"""Division 9, Phase III -- supplement S2: metastability, slow mixing, cold starts, a missed region.

Metropolis chains with exactly computed spectra on umbrella-sampled double wells.  The analysis is the
standard one: statistical inefficiency of the own-state energy (initial positive sequence), thinning,
MBAR, asymptotic interval; plus the region of Theorem B2 and the model check of Theorem B5 on the
thinned samples.  No theorem covers the region or the check here; the experiment measures what the
standard practice and our certificates do when their assumption fails.

    python metastability.py [--scenarios slow,cold,hidden]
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
from d9mbar import population as pop                             # noqa: E402
from d9mbar.certificates import classifier_evalue, lr_confidence_region   # noqa: E402
from bench_robustness import hist_classifier                     # noqa: E402

RES = os.path.join(HERE, "results")
SEED = 9000
ALPHA = 0.05


def scenario(name):
    if name in ("slow", "cold"):
        sm = ch.double_well_grid(height=12.0, kb=18.0)
        w, visited = 4, np.ones(sm["J"], bool)
    else:
        sm = ch.double_well_grid(height=4.0, kb=6.0, hidden=(1.9, 31.0, 0.08))
        w, visited = 20, sm["grid"] <= 1.6
    kern = [ch.metropolis_kernel(sm["P"][k], w) for k in range(sm["K"])]
    start = []
    for k in range(sm["K"]):
        if name == "cold":
            start.append(None)                                   # every chain starts at x = -1
        else:
            p = sm["P"][k] * visited
            start.append(p / p.sum())
    return dict(name=name, sm=sm, kern=kern, start=start, visited=visited)


CELLS = [("slow", 3000, 300), ("slow", 30000, 300), ("slow", 300000, 100),
         ("cold", 3000, 300), ("cold", 30000, 300), ("hidden", 30000, 300)]


def exact_facts(name):
    sc = scenario(name)
    sm, x = sc["sm"], sc["sm"]["grid"]
    rows = []
    for k in range(sm["K"]):
        p = sm["P"][k]
        rows.append(dict(state=k, relaxation_time=1.0 / (1.0 - ch.slem(sc["kern"][k], p)),
                         inefficiency_own_energy=ch.inefficiency(sc["kern"][k], p, -sm["logq"][k]),
                         inefficiency_side_indicator=ch.inefficiency(sc["kern"][k], p, (x < 0).astype(float)),
                         mass_left=float(p[x < 0].sum()), mass_not_visited=float(p[~sc["visited"]].sum())))
    c = np.zeros(sm["K"]); c[0], c[-1] = -1.0, 1.0
    bias = float(-(c @ np.log([sm["P"][k][sc["visited"]].sum() for k in range(sm["K"])])))
    return dict(scenario=name, states=rows, f_exact=sm["f"].tolist(), predicted_error_if_region_never_visited=bias)


def run_chunk(args):
    name, T, rs = args
    sc = scenario(name)
    sm, K, x = sc["sm"], sc["sm"]["K"], sc["sm"]["grid"]
    R = len(rs)
    trajs = []
    for k in range(K):
        u = np.empty((R, T))
        st = np.empty(R, dtype=np.int64)
        for i, r in enumerate(rs):
            rng = np.random.default_rng([SEED + r, CELLS.index((name, T, [c for c in CELLS if c[0] == name and c[1] == T][0][2])), k])
            st[i] = int(np.argmin(np.abs(x + 1.0))) if sc["start"][k] is None else rng.choice(sm["J"], p=sc["start"][k])
            u[i] = rng.random(T)
        trajs.append(ch.kernel_chains(sc["kern"][k], st, u))
    out = []
    cE = np.zeros(K); cE[0], cE[-1] = -1.0, 1.0
    cM = np.zeros(K); cM[0], cM[2] = -1.0, 1.0
    for i, r in enumerate(rs):
        d = dict(r=int(r))
        g = np.array([ch.ips_inefficiency(-sm["logq"][k][trajs[k][i]]) for k in range(K)])
        kept = [trajs[k][i][::int(np.ceil(g[k] - 1e-9))] for k in range(K)]
        counts = np.stack([np.bincount(t, minlength=sm["J"]) for t in kept])
        d["ghat"] = g.tolist()
        d["kept"] = [int(len(t)) for t in kept]
        d["frac_left_state2"] = float(np.mean(x[kept[2]] < 0))
        d["max_x"] = float(max(x[t].max() for t in kept))
        f, info = ch.mbar_grid(sm["logq"], counts)
        cols = counts.sum(axis=0) > 0
        Pg = ch.fitted_grid(sm["logq"], counts, f)[:, cols]
        for lab, c in (("end", cE), ("mid", cM)):
            err = float(c @ f - c @ sm["f"])
            se = float(np.sqrt(max(pop.variance(Pg, counts.sum(axis=1), pop.contrast_measure(Pg, c)), 0.0)))
            d["err_" + lab], d["se_" + lab] = err, se
        U, y, xs = ch.expand(sm["logq"], counts)
        perm = np.random.default_rng([SEED + r, 77]).permutation(len(y))       # order within states is irrelevant after thinning
        U, y, xs = U[perm], y[perm], xs[perm]
        try:
            reg = lr_confidence_region(U, y, alpha=ALPHA, n_batches=8)
            d["region_status"] = reg.status
            if reg.status == "OK":
                d["region_contains_truth"] = bool(reg.contains(sm["f"]))
                lo, hi = reg.interval(cE)
                d["region_interval_end"] = [float(lo), float(hi)]
            logE, _ = classifier_evalue(U, y, hist_classifier(x[xs], y, U, K), n_batches=8)
            d["model_check_logE"] = float(logE)
        except (ValueError, RuntimeError) as err:
            d["failed"] = repr(err)[:120]
        out.append(d)
    return out


def summarise(name, T, rows, facts):
    sm = scenario(name)["sm"]
    c = np.zeros(sm["K"]); c[0], c[-1] = -1.0, 1.0
    truth = float(c @ sm["f"])
    S = dict(scenario=name, steps_per_state=T, replicates=len(rows))
    S["median_ghat"] = np.median([r["ghat"] for r in rows], axis=0).round(1).tolist()
    S["median_kept"] = np.median([r["kept"] for r in rows], axis=0).tolist()
    S["median_abs_err_end"] = float(np.median([abs(r["err_end"]) for r in rows]))
    S["median_err_end"] = float(np.median([r["err_end"] for r in rows]))
    S["rmse_end"] = float(np.sqrt(np.mean([r["err_end"] ** 2 for r in rows])))
    S["median_se_end"] = float(np.median([r["se_end"] for r in rows]))
    S["asy_coverage_end"] = float(np.mean([abs(r["err_end"]) <= 1.96 * r["se_end"] for r in rows]))
    S["asy_coverage_mid"] = float(np.mean([abs(r["err_mid"]) <= 1.96 * r["se_mid"] for r in rows]))
    ok = [r for r in rows if r.get("region_status") == "OK"]
    S["region_status"] = {s: sum(r.get("region_status") == s for r in rows) for s in set(r.get("region_status") for r in rows)}
    S["region_joint_coverage"] = float(np.mean([r["region_contains_truth"] for r in ok])) if ok else None
    iv = [r["region_interval_end"] for r in ok]
    S["region_interval_coverage_end"] = float(np.mean([a <= truth <= b for a, b in iv])) if iv else None
    wid = np.array([b - a for a, b in iv]) if iv else np.array([np.nan])
    S["region_median_width_end"] = float(np.median(wid))
    S["region_infinite_or_wider_than_6"] = float(np.mean(~(wid < 6.0)))
    le = [r["model_check_logE"] for r in rows if "model_check_logE" in r]
    S["model_check_reject_rate"] = float(np.mean(np.array(le) >= np.log(1 / ALPHA))) if le else None
    S["median_frac_left_state2"] = float(np.median([r["frac_left_state2"] for r in rows]))
    S["frac_state2_one_sided"] = float(np.mean([min(r["frac_left_state2"], 1 - r["frac_left_state2"]) < 0.02 for r in rows]))
    S["frac_never_beyond_1.6"] = float(np.mean([r["max_x"] <= 1.6 for r in rows]))
    S["failed"] = int(sum("failed" in r for r in rows))
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default="slow,cold,hidden")
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--reps", type=int, default=0)
    ap.add_argument("--seed-base", type=int, default=SEED)
    ap.add_argument("--facts", action="store_true", help="only the exact properties of the models (no simulation)")
    ap.add_argument("--out", default=os.path.join(RES, "metastability.json"))
    a = ap.parse_args()
    globals()["SEED"] = a.seed_base
    facts = {n: exact_facts(n) for n in ("slow", "hidden")}
    if a.facts:
        with open(os.path.join(RES, "metastability_exact.json"), "w") as fh:
            json.dump(facts, fh, indent=1)
        for n, f in facts.items():
            print(n, [(s["state"], round(s["relaxation_time"]), round(s["inefficiency_own_energy"], 1), round(s["inefficiency_side_indicator"], 1),
                       round(s["mass_not_visited"], 4)) for s in f["states"]], "bias if missed", round(f["predicted_error_if_region_never_visited"], 4))
        return
    report = dict(seed_base=a.seed_base, exact=facts, cells=[])
    for name, T, reps in CELLS:
        if name not in a.scenarios.split(","):
            continue
        reps = a.reps or reps
        chunk = 50 if T <= 30000 else 25
        t0 = time.time()
        with Pool(a.procs, initializer=_seed, initargs=(a.seed_base,)) as pool:
            rows = [r for part in pool.map(run_chunk, [(name, T, list(range(i, min(i + chunk, reps)))) for i in range(0, reps, chunk)], chunksize=1) for r in part]
        S = summarise(name, T, rows, facts)
        S["seconds"] = round(time.time() - t0, 1)
        report["cells"].append(S)
        print(name, T, {k: S[k] for k in ("median_ghat", "rmse_end", "median_se_end", "asy_coverage_end", "region_joint_coverage",
              "region_interval_coverage_end", "region_median_width_end", "model_check_reject_rate", "frac_state2_one_sided", "frac_never_beyond_1.6", "failed")},
              "sec", S["seconds"], flush=True)
        with open(a.out, "w") as fh:
            json.dump(report, fh, indent=1)
    print("written", a.out)


def _seed(s):
    globals()["SEED"] = s


if __name__ == "__main__":
    main()
