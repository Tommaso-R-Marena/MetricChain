"""Division 9, Phase III -- experiments on the composed rare-event certificate (supplement S3 of
docs/mbar/phase3/PROTOCOL_SUPPLEMENT.md; predictions written before the runs).

    python rare_experiments.py V      reproduction of the certified-inference division's result with
                                      independent code (their ladders), and the 8-batch region
    python rare_experiments.py W      window selection: their ladder, the regret-aware design (two
                                      states), the variance-oriented design (seven states)
    python rare_experiments.py A      allocation among their windows (uniform, RES, VAR)
    python rare_experiments.py C      correlated draws (lazy chains): naive, thinned by the estimated
                                      inefficiency, thinned to a certified mixing bound
Seeds: (8000 + r, experiment, cell).  Exact reference by enumeration.
"""
import argparse
import json
import os
import sys
import time
import warnings
from multiprocessing import Pool

import numpy as np
from scipy.special import logsumexp

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import chains as ch                                   # noqa: E402
import rare_event as re_                              # noqa: E402
from d9mbar import population as pop                   # noqa: E402

RES = os.path.join(HERE, "results")
SEED = 8000
# windows (centre, stiffness / kappa of the model) chosen by the population-level greedy search of
# explore (see the supplement): B = regret-aware (one window), C = variance-oriented (six windows)
DESIGN_B = {"R14": [(0.50, 0.25)], "R10": [(0.50, 0.25)]}
DESIGN_C = {"R14": [(0.50, 0.25), (0.51, 0.25), (0.50, 0.125), (0.49, 0.5), (0.49, 0.25), (0.52, 0.5)],
            "R10": [(0.50, 0.25), (0.51, 0.25), (0.50, 0.5), (0.50, 0.125), (0.49, 0.25), (0.49, 0.5)]}


def ladder(name, windows=None):
    """The model `name` with its target and the given windows (None: the six windows of the
    certified-inference division)."""
    mod = re_.eng_model(name)
    if windows is None:
        return mod
    x, V, kap = mod["x"], -mod["logq"][0], re_.ENG[name]["kappa"]
    logq = np.stack([-V] + [-V - 0.5 * kap * r * (x - c) ** 2 for (c, r) in windows])
    logZ = logsumexp(logq, axis=1)
    return dict(mod, logq=logq, P=np.exp(logq - logZ[:, None]), f=-logZ + logZ[0], K=logq.shape[0])


def counts_for(N, alloc):
    n = np.floor(N * np.asarray(alloc) / 2).astype(int) * 2          # even numbers of draws per state
    return np.maximum(n, 16)


def asy_upper(mod, idx):
    """Uncertified comparator: MBAR estimate of log p with +1.645 asymptotic standard errors (one-sided 95 %)."""
    counts = np.stack([np.bincount(d, minlength=mod["J"]) for d in idx])
    f, _ = ch.mbar_grid(mod["logq"], counts)
    cols = counts.sum(axis=0) > 0
    Pg = ch.fitted_grid(mod["logq"], counts, f)[:, cols]
    A = mod["event"][cols].astype(float)
    p = float(Pg[0] @ A)
    if p <= 0:
        return 0.0, 0.0
    var = pop.variance(Pg, counts.sum(axis=1).astype(float), pop.observable_measure(Pg, 0, A))
    return p, p * float(np.exp(1.645 * np.sqrt(max(var, 0.0)) / p))


def one(args):
    exp, cell, r = args
    name, N, variant = cell["model"], cell["N"], cell["variant"]
    rng = np.random.default_rng([SEED + r, cell["id"]])
    out = dict(r=r)
    if exp == "C":
        return one_correlated(cell, r, rng)
    mod = ladder(name, cell.get("windows"))
    K = mod["K"]
    n = counts_for(N, cell.get("alloc", np.full(K, 1.0 / K)))
    idx = [rng.choice(mod["J"], size=n[j], p=mod["P"][j]) for j in range(K)]
    for reg in cell["regions"]:
        t0 = time.time()
        c = re_.certify(mod, idx, region=reg)
        out[reg] = dict(value=c["value"], status=c["status"], hw=c.get("halfwidth", [np.nan] * K)[-1] if "halfwidth" in c else np.nan,
                        hw_all=c.get("halfwidth"), covers=c.get("covers"), sec=time.time() - t0)
    p, up = asy_upper(mod, idx)
    out["ASY"] = dict(estimate=p, value=up)
    if cell.get("target_only"):
        it = rng.choice(mod["J"], size=N, p=mod["P"][0])
        out["T"] = dict(value=re_.certify_target_only(mod, it)["value"])
    return out


def one_correlated(cell, r, rng):
    """Lazy independence chains with statistical inefficiency C for every state; `steps` per state."""
    mod = ladder(cell["model"], cell.get("windows"))
    K, C, steps = mod["K"], cell["C"], cell["steps"]
    rho = (C - 1.0) / (C + 1.0)
    traj = [ch.lazy_chain(rng, mod["P"][j], rho, steps) for j in range(K)]
    out = dict(r=r)
    # strides: none; estimated inefficiency; certified: sum_k (n'_k - 1) rho^stride <= 0.01 (Proposition B7(c))
    s_cert = 1
    while K * (steps // s_cert) * rho ** s_cert > 0.01:
        s_cert += 1
    for label in ("naive", "ghat", "certified"):
        if label == "naive":
            strides = [1] * K
        elif label == "ghat":
            strides = [int(np.ceil(ch.ips_inefficiency(-mod["logq"][j][traj[j]]) - 1e-9)) for j in range(K)]
        else:
            strides = [s_cert] * K
        idx = []
        for j in range(K):
            t = traj[j][::strides[j]]
            idx.append(t[:len(t) // 2 * 2])
        c = re_.certify(mod, idx, region="LR2val")
        out[label] = dict(value=c["value"], status=c["status"], covers=c.get("covers"), kept=int(sum(len(t) for t in idx)),
                          stride=int(max(strides)))
    return out


def cells_for(exp):
    cells = []
    if exp == "V":
        for name in ("R10", "R14"):
            for N in (40000, 200000):
                cells.append(dict(model=name, N=N, variant="their ladder", regions=["LR2val", "LR8all"], target_only=True,
                                  reps=200 if N == 40000 else 100))
    if exp == "W":
        for name in ("R10", "R14"):
            for N in (40000, 200000):
                for variant, windows in (("B: one soft window", DESIGN_B[name]), ("C: six windows, variance-oriented", DESIGN_C[name])):
                    cells.append(dict(model=name, N=N, variant=variant, windows=windows, regions=["LR2val"],
                                      reps=200 if N == 40000 else 100))
    if exp == "A":
        d = json.load(open(os.path.join(RES, "rare_designs.json")))
        for name in ("R10", "R14"):
            for variant in ("RES", "VAR"):
                cells.append(dict(model=name, N=40000, variant="allocation " + variant, alloc=d[name][variant], regions=["LR2val"], reps=200))
    if exp == "C":
        for C in (10.0, 50.0):
            cells.append(dict(model="R14", variant="lazy chains, inefficiency %g" % C, C=C, steps=int(2857 * 2 * 20), N=0, reps=200))
            cells.append(dict(model="R14", variant="B: one soft window; lazy chains, inefficiency %g" % C, windows=DESIGN_B["R14"],
                              C=C, steps=int(10000 * 2 * 20), N=0, reps=200))
    base = {"V": 0, "W": 100, "A": 200, "C": 300}[exp]
    for i, c in enumerate(cells):
        c["id"] = base + i
    return cells


def summarise(exp, cell, rows):
    mod = ladder(cell["model"], cell.get("windows"))
    p = mod["p_event"]
    S = dict(model=cell["model"], N=cell["N"], variant=cell["variant"], replicates=len(rows), p_event=p, methods={})
    keys = [k for k in rows[0] if k != "r"]
    for k in keys:
        v = np.array([r[k]["value"] for r in rows], float)
        d = dict(median_ratio=float(np.median(v) / p), q25=float(np.quantile(v, 0.25) / p), q75=float(np.quantile(v, 0.75) / p),
                 below_exact=int(np.sum(v < p)), trivial=int(np.sum(v >= 1.0)))
        if "status" in rows[0][k]:
            st = {}
            for r in rows:
                st[r[k]["status"]] = st.get(r[k]["status"], 0) + 1
            d["status"] = st
        if "hw" in rows[0][k]:
            d["median_halfwidth_last_state"] = float(np.nanmedian([r[k]["hw"] for r in rows]))
            d["region_misses"] = int(sum(r[k]["covers"] is False for r in rows))
            d["median_seconds"] = float(np.median([r[k]["sec"] for r in rows]))
        if "covers" in rows[0][k] and "hw" not in rows[0][k]:
            d["region_misses"] = int(sum(r[k]["covers"] is False for r in rows))
            d["median_kept"] = float(np.median([r[k]["kept"] for r in rows]))
            d["stride"] = int(np.median([r[k]["stride"] for r in rows]))
        if "estimate" in rows[0][k]:
            e = np.array([r[k]["estimate"] for r in rows])
            d["rmse_log_estimate"] = float(np.sqrt(np.mean(np.log(np.maximum(e, 1e-300) / p) ** 2)))
        S["methods"][k] = d
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("exp", choices=["V", "W", "A", "C"])
    ap.add_argument("--procs", type=int, default=2)
    ap.add_argument("--reps", type=int, default=0)
    ap.add_argument("--seed-base", type=int, default=SEED)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    globals()["SEED"] = a.seed_base
    out = a.out or os.path.join(RES, "rare_%s.json" % a.exp)
    report = dict(experiment=a.exp, seed_base=a.seed_base, cells=[])
    for cell in cells_for(a.exp):
        reps = a.reps or cell["reps"]
        t0 = time.time()
        with Pool(a.procs, initializer=_seed, initargs=(a.seed_base,)) as pool:
            rows = pool.map(one, [(a.exp, cell, r) for r in range(reps)], chunksize=2)
        S = summarise(a.exp, cell, rows)
        S["seconds"] = round(time.time() - t0, 1)
        report["cells"].append(S)
        print(cell["model"], cell["N"], cell["variant"], {k: (round(v["median_ratio"], 3), "below", v["below_exact"],
              "hw", round(v.get("median_halfwidth_last_state", float("nan")), 3)) for k, v in S["methods"].items()},
              {k: v.get("status") for k, v in S["methods"].items() if v.get("status") and len(v["status"]) > 1}, "sec", S["seconds"], flush=True)
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
    print("written", out)


def _seed(s):
    globals()["SEED"] = s


if __name__ == "__main__":
    main()
