"""Division 9, Phase III -- the frozen local controls (docs/mbar/PROTOCOL_LOCAL_CONTROLS.md and its
addendum of 2026-11-28): allocation and certificates with correlated samplers and exact answers.

    python local_controls.py predict              exact population predictions for every cell (no simulation)
    python local_controls.py run [--cells ...]     the experiment (primary endpoint, arms 1-6)
(secondary endpoints: local_controls_certificate.py)

Cells: system x chain kind (L lazy independence, M Metropolis) x inefficiency profile.  The 18 cells of
the frozen protocol are bottleneck/widths/homogeneous x L/M x aligned/reversed/flat; the two cells
"costly_middle x L x aligned/reversed" are the supplementary experiment S1 (unequal step costs).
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
import chains as ch                                              # noqa: E402
from d9mbar import population as pop                             # noqa: E402
from d9mbar.estimators import integer_counts, mbar               # noqa: E402

RES = os.path.join(HERE, "results")
B_STEPS = 60000            # budget per replicate in units of the mean step cost
PILOT = 0.2
SAFE = 0.25
SEED = 7000
SYSTEMS = ("bottleneck", "widths", "homogeneous")
PROFILES = ("aligned", "reversed", "flat")
FROZEN = [(s, k, p) for s in SYSTEMS for k in ("L", "M") for p in PROFILES]
SUPPL = [("costly_middle", "L", "aligned"), ("costly_middle", "L", "reversed")]
ALL = FROZEN + SUPPL
ARMS = ("EQUAL", "EQUAL_IID", "PILOT_G", "PILOT_BLIND", "NEYMAN1_G", "ORACLE")


def cell_id(cell):
    return ALL.index(tuple(cell))


_CACHE = {}


def setup(cell):
    """Everything deterministic about a cell: system, kernels, exact inefficiencies, strides."""
    cell = tuple(cell)
    if cell in _CACHE:
        return _CACHE[cell]
    system, kind, profile = cell
    sm = ch.harmonic_grid(system)
    K = sm["K"]
    al = 50.0 ** (np.arange(K) / (K - 1))
    target = {"aligned": al, "reversed": al[::-1].copy(), "flat": np.full(K, 10.0)}[profile]
    kern, C, lam2, par = [], np.zeros(K), np.zeros(K), []
    for k in range(K):
        p, u = sm["P"][k], -sm["logq"][k]
        if kind == "L":
            rho = (target[k] - 1) / (target[k] + 1)
            T = ch.lazy_kernel(p, rho)
            C[k], lam2[k] = target[k], rho
            par.append(dict(rho=float(rho)))
        else:
            w, lam, g = ch.tune_metropolis(p, u, target[k], wmax=100)
            T = ch.metropolis_kernel(p, w, lam)
            C[k], lam2[k] = g, ch.slem(T, p)
            par.append(dict(w=int(w), laziness=float(lam)))
        kern.append(T)
    stride = np.ceil(C - 1e-9).astype(int)
    a = sm["cost"]
    budget = B_STEPS * a.mean()
    out = dict(cell=cell, sm=sm, K=K, kind=kind, target=target, kern=kern, C=C, slem=lam2, par=par,
               stride=stride, a=a, budget=budget, costly=bool(np.ptp(a) > 0))
    out["n_equal"] = np.full(K, int(round(budget / a.sum())))
    _CACHE[cell] = out
    return out


# ----------------------------------------------------------------------------- exact asymptotics
def potential(sm, m):
    nu = pop.contrast_measure(sm["P"], sm["c"])
    V, h, _ = pop.solve_dual(sm["P"], np.asarray(m, float), nu)
    return V, h


def asym_var(st, steps, stride, thin=True):
    """Exact asymptotic variance of MBAR on the samples kept at the given strides (thin=False: all
    samples), for stationary chains: sum_k m_k Var_k(z_m) g'_k(z_m), g' the exact inefficiency of the
    MBAR potential z_m under the thinned kernel."""
    sm, K = st["sm"], st["K"]
    steps = np.asarray(steps, float)
    strd = np.asarray(stride if thin else np.ones(K), int)
    m = steps / strd
    V, h = potential(sm, m)
    tot = 0.0
    for k in range(K):
        if m[k] <= 0:
            continue
        p = sm["P"][k]
        var = p @ (h - p @ h) ** 2
        Tt = np.linalg.matrix_power(st["kern"][k], int(strd[k]))
        tot += m[k] * var * ch.inefficiency(Tt, p, h)
    return float(tot)


def a12b_var(st, steps):
    """The formula of Proposition A12(b): V_c(steps / C), C the inefficiency of the own-state energy."""
    return potential(st["sm"], np.asarray(steps, float) / st["C"])[0]


def rule_allocation(P, nu, n0_kept, cost, budget, mode, blind_like=False):
    """The second-stage rule of d9mbar.estimators.pilot_allocation with the distributions P given
    (used with the true P for the predictions and with fitted ones in the experiment)."""
    K = len(cost)
    n0 = np.asarray(n0_kept, float)
    rem = budget - cost @ n0
    uni = np.full(K, rem / cost.sum()) if mode == "equal_counts" else rem / (K * cost)
    s, V, info = pop.optimal_allocation(P, nu, cost=cost, budget=budget, lower=n0, kind="measure",
                                        iters=3000, tol=1e-6)
    if not np.isfinite(V):
        raise ValueError("plug-in variance infinite")
    plug = np.maximum(s - n0, 0.0)
    plug *= rem / max(cost @ plug, 1e-300)
    return (1 - SAFE) * plug + SAFE * uni, rem


def pilot_steps(st):
    """Pilot allocation in steps: equal steps (unit costs) or equal cost per state (costly systems)."""
    a, K = st["a"], st["K"]
    if st["costly"]:
        return np.maximum(np.floor(PILOT * st["budget"] / (K * a)).astype(int), 2)
    return np.full(K, int(round(PILOT * st["budget"] / a.sum())))


def perfect_knowledge(st):
    """Allocations (in steps) that each arm produces when its plug-in quantities are the true ones."""
    sm, K, a, B = st["sm"], st["K"], st["a"], st["budget"]
    nu = pop.contrast_measure(sm["P"], sm["c"])
    strd = st["stride"].astype(float)
    n0 = pilot_steps(st).astype(float)
    mode = "equal_cost"
    out = {"EQUAL": st["n_equal"].astype(float)}
    cost_kept = a * strd                                   # cost of one kept sample
    extra, _ = rule_allocation(sm["P"], nu, n0 / strd, cost_kept, B, mode)
    out["PILOT_G"] = n0 + extra * strd
    extra, _ = rule_allocation(sm["P"], nu, n0, a, B, mode)                  # blind: every step a sample
    out["PILOT_BLIND"] = n0 + extra
    g = pop.state_variances(sm["P"], n0 / strd, nu)
    rem = B - cost_kept @ (n0 / strd)
    ney = (n0 / strd) * np.sqrt(np.maximum(g, 0) / cost_kept)
    ney *= rem / max(cost_kept @ ney, 1e-300)
    out["NEYMAN1_G"] = n0 + ((1 - SAFE) * ney + SAFE * rem / (K * cost_kept)) * strd
    s, _, _ = pop.optimal_allocation(sm["P"], nu, cost=cost_kept, budget=B, kind="measure", iters=20000, tol=1e-9)
    out["ORACLE"] = s * strd
    if st["costly"]:
        out["EQUALCOST"] = B / (K * a)
    return out


def oracle_steps(st):
    s = perfect_knowledge(st)["ORACLE"] / st["stride"]
    kept = integer_counts(s, st["budget"], st["a"] * st["stride"])
    return kept * st["stride"]


def predict(cells):
    rows = []
    for cell in cells:
        st = setup(cell)
        sm, K, B = st["sm"], st["K"], st["budget"]
        nu = pop.contrast_measure(sm["P"], sm["c"])
        alloc = perfect_knowledge(st)
        s_un, V_un, _ = pop.optimal_allocation(sm["P"], nu, cost=st["a"] * st["C"], budget=B, kind="measure",
                                               iters=20000, tol=1e-9)
        base = alloc["EQUAL"]
        row = dict(cell=list(cell), K=K, target_inefficiency=st["target"].tolist(), inefficiency_own_energy=st["C"].tolist(),
                   stride=st["stride"].tolist(), slem=st["slem"].tolist(), chain_parameters=st["par"],
                   budget=B, costs=st["a"].tolist(), pilot_steps=pilot_steps(st).tolist(),
                   unconstrained_ratio_A12b=V_un / a12b_var(st, base), arms={})
        v_eq_a12, v_eq_ref = a12b_var(st, base), asym_var(st, base, st["stride"])
        for name, steps in alloc.items():
            row["arms"][name] = dict(steps=np.round(steps, 1).tolist(),
                                     ratio_A12b=a12b_var(st, steps) / v_eq_a12,
                                     variance_refined=asym_var(st, steps, st["stride"]),
                                     ratio_refined=asym_var(st, steps, st["stride"]) / v_eq_ref)
        v_raw = asym_var(st, base, st["stride"], thin=False)
        row["arms"]["EQUAL_IID"] = dict(steps=base.tolist(), variance_refined=v_raw, ratio_refined=v_raw / v_eq_ref)
        row["prediction_P1_judged"] = row["arms"]["PILOT_G"]["ratio_A12b"]
        rows.append(row)
        print(cell, "C", np.round(st["C"], 2).tolist(), "| P1 (A12b, rule)", round(row["prediction_P1_judged"], 3),
              "| refined", round(row["arms"]["PILOT_G"]["ratio_refined"], 3),
              "| unconstrained", round(row["unconstrained_ratio_A12b"], 3),
              "| blind/informed (refined)", round(row["arms"]["PILOT_BLIND"]["variance_refined"] / row["arms"]["PILOT_G"]["variance_refined"], 3),
              "| raw/thinned (equal steps)", round(row["arms"]["EQUAL_IID"]["ratio_refined"], 3),
              "| oracle (refined)", round(row["arms"]["ORACLE"]["ratio_refined"], 3), flush=True)
    return rows


# ----------------------------------------------------------------------------- simulation
def simulate(st, set_id, k, r, n, x_prev=None):
    """Trajectory (grid indices) of state k for replicate r: n steps of its chain."""
    if n <= 0:
        return np.zeros(0, dtype=np.int16)
    rng = np.random.default_rng([SEED + r, cell_id(st["cell"]), set_id, k])
    p = st["sm"]["P"][k]
    if st["kind"] == "L":
        return ch.lazy_chain(rng, p, st["par"][k]["rho"], n, x_prev)
    start = rng.choice(len(p), p=p) if x_prev is None else x_prev
    return ch.kernel_chains(st["kern"][k], np.array([start]), rng.random((1, n)))[0]


def simulate_block(st, set_id, k, rs, ns, x_prev=None):
    """The same trajectories as `simulate`, for several replicates at once (Metropolis chains are
    advanced together; every replicate keeps its own generator)."""
    if st["kind"] == "L":
        return [simulate(st, set_id, k, r, int(n), None if x_prev is None else x_prev[i]) for i, (r, n) in enumerate(zip(rs, ns))]
    nmax = int(max(ns))
    if nmax <= 0:
        return [np.zeros(0, dtype=np.int16) for _ in rs]
    p = st["sm"]["P"][k]
    u = np.empty((len(rs), nmax))
    start = np.empty(len(rs), dtype=np.int64)
    for i, (r, n) in enumerate(zip(rs, ns)):
        rng = np.random.default_rng([SEED + r, cell_id(st["cell"]), set_id, k])
        start[i] = rng.choice(len(p), p=p) if x_prev is None else x_prev[i]
        row = rng.random((1, int(n)))[0] if n > 0 else np.zeros(0)
        u[i, :int(n)] = row
        u[i, int(n):] = 0.5
    xs = ch.kernel_chains(st["kern"][k], start, u)
    return [xs[i, :int(n)] for i, n in enumerate(ns)]


def estimate(st, trajs, thin=True):
    """The common final estimator: MBAR on each state's samples thinned by its estimated inefficiency."""
    sm, K = st["sm"], st["K"]
    counts = np.zeros((K, sm["J"]))
    ghat = np.ones(K)
    for k in range(K):
        x = trajs[k]
        if thin:
            ghat[k] = ch.ips_inefficiency(-sm["logq"][k][x])
            x = x[::int(np.ceil(ghat[k] - 1e-9))]
        counts[k] = np.bincount(x, minlength=sm["J"])
    f, info = ch.mbar_grid(sm["logq"], counts)
    if not info["converged"]:
        U, y, _ = ch.expand(sm["logq"], counts)
        f, _ = mbar(U, y)
        f = f - f[0]
    err = float(sm["c"] @ f - sm["c"] @ sm["f"])
    cols = counts.sum(axis=0) > 0
    Pg = ch.fitted_grid(sm["logq"], counts, f)[:, cols]
    se = float(np.sqrt(max(pop.variance(Pg, counts.sum(axis=1), pop.contrast_measure(Pg, sm["c"])), 0.0)))
    return err, se, ghat, counts.sum(axis=1)


def second_stage(st, counts_kept, cost_kept, mode, rule):
    """Extra kept samples per state from the pilot (fitted distributions on the grid)."""
    sm, K, B = st["sm"], st["K"], st["budget"]
    n0 = counts_kept.sum(axis=1)
    rem = B - cost_kept @ n0
    uni = rem / (K * cost_kept)
    try:
        f, info = ch.mbar_grid(sm["logq"], counts_kept)
        if not info["converged"]:
            raise ValueError("pilot fit")
        cols = counts_kept.sum(axis=0) > 0
        Pg = ch.fitted_grid(sm["logq"], counts_kept, f)[:, cols]
        nu = pop.contrast_measure(Pg, sm["c"])
        if rule == "design":
            extra, _ = rule_allocation(Pg, nu, n0, cost_kept, B, mode)
        else:                                   # one-step Neyman
            g = pop.state_variances(Pg, n0.astype(float), nu)
            ney = n0 * np.sqrt(np.maximum(g, 0) / cost_kept)
            ney *= rem / max(cost_kept @ ney, 1e-300)
            extra = (1 - SAFE) * ney + SAFE * uni
        fb = False
    except (ValueError, RuntimeError, np.linalg.LinAlgError):
        extra, fb = uni, True
    return integer_counts(extra, rem, cost_kept), fb


def run_chunk(args):
    cell, rs = args
    st = setup(cell)
    sm, K, a = st["sm"], st["K"], st["a"]
    R = len(rs)
    out = [dict(r=int(r)) for r in rs]

    def record(i, arm, trajs, thin=True, extra=None):
        err, se, ghat, kept = estimate(st, trajs, thin)
        d = dict(err=err, se=se, steps=[int(len(t)) for t in trajs], kept=kept.astype(int).tolist())
        if thin:
            d["ghat"] = np.round(ghat, 3).tolist()
        if extra:
            d.update(extra)
        out[i][arm] = d

    # set 0: equal steps (arms 1 and 2 share the trajectories)
    eq = [simulate_block(st, 0, k, rs, [st["n_equal"][k]] * R) for k in range(K)]
    for i in range(R):
        tr = [eq[k][i] for k in range(K)]
        record(i, "EQUAL", tr)
        record(i, "EQUAL_IID", tr, thin=False)
    del eq
    if st["costly"]:
        nec = np.floor(st["budget"] / (K * a)).astype(int)
        ec = [simulate_block(st, 5, k, rs, [nec[k]] * R) for k in range(K)]
        for i in range(R):
            record(i, "EQUALCOST", [ec[k][i] for k in range(K)])
        del ec
    # set 1: the pilot shared by arms 3, 4, 5
    n0 = pilot_steps(st)
    pil = [simulate_block(st, 1, k, rs, [n0[k]] * R) for k in range(K)]
    plans = {arm: np.zeros((R, K), dtype=int) for arm in ("PILOT_G", "PILOT_BLIND", "NEYMAN1_G")}
    info = [dict() for _ in rs]
    for i in range(R):
        g0 = np.array([ch.ips_inefficiency(-sm["logq"][k][pil[k][i]]) for k in range(K)])
        s0 = np.ceil(g0 - 1e-9).astype(int)
        kept = np.stack([np.bincount(pil[k][i][::s0[k]], minlength=sm["J"]) for k in range(K)])
        full = np.stack([np.bincount(pil[k][i], minlength=sm["J"]) for k in range(K)])
        t0 = time.time()
        ex, fb = second_stage(st, kept, a * s0, "equal_cost", "design")
        dt = time.time() - t0
        plans["PILOT_G"][i] = ex * s0
        info[i]["PILOT_G"] = dict(ghat_pilot=np.round(g0, 3).tolist(), fallback=bool(fb), design_seconds=dt)
        ex, fb = second_stage(st, full, a.copy(), "equal_cost", "design")
        plans["PILOT_BLIND"][i] = ex
        info[i]["PILOT_BLIND"] = dict(fallback=bool(fb))
        ex, fb = second_stage(st, kept, a * s0, "equal_cost", "neyman")
        plans["NEYMAN1_G"][i] = ex * s0
        info[i]["NEYMAN1_G"] = dict(fallback=bool(fb))
    last = np.array([[pil[k][i][-1] for k in range(K)] for i in range(R)])
    for j, arm in enumerate(("PILOT_G", "PILOT_BLIND", "NEYMAN1_G")):
        sec = [simulate_block(st, 2 + j, k, rs, plans[arm][:, k], x_prev=last[:, k]) for k in range(K)]
        for i in range(R):
            record(i, arm, [np.concatenate([pil[k][i], sec[k][i]]) for k in range(K)], extra=info[i][arm])
        del sec
    # set 6: oracle
    no = oracle_steps(st)
    orc = [simulate_block(st, 6, k, rs, [no[k]] * R) for k in range(K)]
    for i in range(R):
        record(i, "ORACLE", [orc[k][i] for k in range(K)])
    return out


def _set_seed(seed):
    globals()["SEED"] = seed


def boot_ratio(e_num, e_den, rng, nb=2000):
    e_num, e_den = np.asarray(e_num) ** 2, np.asarray(e_den) ** 2
    n = len(e_num)
    idx = rng.integers(n, size=(nb, n))
    r = e_num[idx].mean(axis=1) / e_den[idx].mean(axis=1)          # paired resampling of replicates
    return float(e_num.mean() / e_den.mean()), [float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975))]


def summarise(cell, rows):
    st = setup(cell)
    arms = [a for a in ("EQUAL", "EQUAL_IID", "EQUALCOST", "PILOT_G", "PILOT_BLIND", "NEYMAN1_G", "ORACLE") if a in rows[0]]
    rng = np.random.default_rng(1)
    S = dict(cell=list(cell), replicates=len(rows), arms={})
    for arm in arms:
        e = np.array([r[arm]["err"] for r in rows])
        se = np.array([r[arm]["se"] for r in rows])
        ratio, ci = boot_ratio(e, [r["EQUAL"]["err"] for r in rows], rng)
        S["arms"][arm] = dict(mse=float(np.mean(e ** 2)), bias=float(e.mean()), mse_ratio_vs_equal=ratio, ci95=ci,
                              asy_coverage=float(np.mean(np.abs(e) <= 1.96 * se)),
                              mean_steps=np.mean([r[arm]["steps"] for r in rows], axis=0).round(1).tolist(),
                              mean_kept=np.mean([r[arm]["kept"] for r in rows], axis=0).round(1).tolist())
        if "ghat" in rows[0][arm]:
            S["arms"][arm]["median_ghat"] = np.median([r[arm]["ghat"] for r in rows], axis=0).round(2).tolist()
        if "fallback" in rows[0][arm]:
            S["arms"][arm]["fallbacks"] = int(sum(r[arm]["fallback"] for r in rows))
    r43, ci43 = boot_ratio([r["PILOT_BLIND"]["err"] for r in rows], [r["PILOT_G"]["err"] for r in rows], rng)
    S["blind_over_informed"] = dict(ratio=r43, ci95=ci43)
    r21, ci21 = boot_ratio([r["EQUAL_IID"]["err"] for r in rows], [r["EQUAL"]["err"] for r in rows], rng)
    S["raw_over_thinned"] = dict(ratio=r21, ci95=ci21)
    if "EQUALCOST" in rows[0]:
        rc, cic = boot_ratio([r["PILOT_G"]["err"] for r in rows], [r["EQUALCOST"]["err"] for r in rows], rng)
        S["informed_over_equalcost"] = dict(ratio=rc, ci95=cic)
    S["median_design_seconds"] = float(np.median([r["PILOT_G"]["design_seconds"] for r in rows]))
    S["inefficiency_own_energy"] = st["C"].tolist()
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["predict", "run"])
    ap.add_argument("--cells", default="frozen", help="frozen | suppl | all | comma list of indices into ALL")
    ap.add_argument("--reps", type=int, default=1000)
    ap.add_argument("--procs", type=int, default=3)
    ap.add_argument("--chunk", type=int, default=25)
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed-base", type=int, default=SEED, help="7000 is the registered value; anything else is a smoke test")
    a = ap.parse_args()
    globals()["SEED"] = a.seed_base
    cells = {"frozen": FROZEN, "suppl": SUPPL, "all": ALL}.get(a.cells) or [ALL[int(i)] for i in a.cells.split(",")]
    if a.what == "predict":
        rows = predict(cells)
        out = a.out or os.path.join(RES, "local_controls_predictions.json")
        with open(out, "w") as fh:
            json.dump(dict(budget_steps=B_STEPS, pilot_fraction=PILOT, safeguard=SAFE, cells=rows), fh, indent=1)
        print("written", out)
        return
    out = a.out or os.path.join(RES, "local_controls.json")
    report = dict(replicates=a.reps, seed_base=a.seed_base, cells=[])
    for cell in cells:
        t0 = time.time()
        chunks = [(cell, list(range(i, min(i + a.chunk, a.reps)))) for i in range(0, a.reps, a.chunk)]
        with Pool(a.procs, initializer=_set_seed, initargs=(a.seed_base,)) as pool:
            rows = [r for part in pool.map(run_chunk, chunks, chunksize=1) for r in part]
        S = summarise(cell, rows)
        S["seconds"] = round(time.time() - t0, 1)
        report["cells"].append(S)
        print(cell, {k: (round(v["mse_ratio_vs_equal"], 3), [round(x, 2) for x in v["ci95"]]) for k, v in S["arms"].items()},
              "blind/informed", round(S["blind_over_informed"]["ratio"], 3), [round(x, 2) for x in S["blind_over_informed"]["ci95"]],
              "asy cov raw", round(S["arms"]["EQUAL_IID"]["asy_coverage"], 3), "thinned", round(S["arms"]["EQUAL"]["asy_coverage"], 3),
              "sec", S["seconds"], flush=True)
        with open(out, "w") as fh:
            json.dump(report, fh, indent=1)
        arms = [k for k in rows[0] if k != "r"]
        np.savez_compressed(out.replace(".json", "_rows_%d.npz" % cell_id(cell)), arms=np.array(arms),
                            err=np.array([[r[k]["err"] for k in arms] for r in rows]),
                            se=np.array([[r[k]["se"] for k in arms] for r in rows]),
                            steps=np.array([[r[k]["steps"] for k in arms] for r in rows], dtype=np.int32),
                            kept=np.array([[r[k]["kept"] for k in arms] for r in rows], dtype=np.int32),
                            ghat=np.array([[r[k].get("ghat", [np.nan] * len(r[k]["steps"])) for k in arms] for r in rows], dtype=np.float32))
    print("written", out)


if __name__ == "__main__":
    main()
