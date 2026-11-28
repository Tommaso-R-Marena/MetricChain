"""Tests of the Phase III chain machinery (exact quantities against simulation and against Phase II code)."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import chains as ch                                   # noqa: E402
from d9mbar.estimators import mbar, fitted_distributions   # noqa: E402

rng = np.random.default_rng(31)

# 1. kernels: rows sum to one, invariant law, reversibility
sysm = ch.harmonic_grid("widths")
for k in range(sysm["K"]):
    p = sysm["P"][k]
    for T in (ch.lazy_kernel(p, 0.8), ch.metropolis_kernel(p, 5), ch.metropolis_kernel(p, 30, 0.3)):
        assert np.allclose(T.sum(axis=1), 1) and T.min() >= 0
        assert np.allclose(p @ T, p, atol=1e-13)
        assert np.allclose(p[:, None] * T, (p[:, None] * T).T, atol=1e-15)
print("kernels: stochastic, invariant, reversible")

# 2. exact inefficiency: lazy chain = (1+rho)/(1-rho) for every function; lazy-Metropolis formula
p = sysm["P"][2]
u = -sysm["logq"][2]
for rho in (0.0, 0.5, 0.96):
    g = ch.inefficiency(ch.lazy_kernel(p, rho), p, u)
    assert abs(g - (1 + rho) / (1 - rho)) < 1e-9 * (1 + g)
g0 = ch.inefficiency(ch.metropolis_kernel(p, 7), p, u)
gl = ch.inefficiency(ch.metropolis_kernel(p, 7, 0.4), p, u)
assert abs(gl - (g0 + 0.4) / 0.6) < 1e-9 * gl
print("exact inefficiencies: lazy chains and the laziness formula agree")

# 3. tuning
for target in (2.0, 7.0, 50.0, 400.0):
    w, lam, g = ch.tune_metropolis(p, u, target, wmax=120)
    gmin = min(ch.inefficiency(ch.metropolis_kernel(p, ww), p, u) for ww in range(1, 121))
    assert abs(g - max(target, gmin)) < 1e-8 * g, (target, w, lam, g, gmin)
print("tuning: attained inefficiency = max(target, fastest attainable)", round(gmin, 3))

# 4. simulation against the exact inefficiency (variance of the mean) and stationarity
def var_of_mean(sim, n, reps):
    m = np.array([u[sim(n)].mean() for _ in range(reps)])
    return m.var() * n / (p @ (u - p @ u) ** 2)

rho = 0.9
g_sim = var_of_mean(lambda n: ch.lazy_chain(rng, p, rho, n), 4000, 600)
assert abs(g_sim / 19.0 - 1) < 0.2, g_sim
T = ch.metropolis_kernel(p, 4, 0.2)
g_ex = ch.inefficiency(T, p, u)
R, n = 600, 4000
x0 = rng.choice(len(p), size=R, p=p)
xs = ch.kernel_chains(T, x0, rng.random((R, n)))
g_sim2 = u[xs].mean(axis=1).var() * n / (p @ (u - p @ u) ** 2)
assert abs(g_sim2 / g_ex - 1) < 0.2, (g_sim2, g_ex)
freq = np.bincount(xs.ravel(), minlength=len(p)) / xs.size
assert np.abs(freq - p).max() < 0.004
# continuation of a lazy chain from a previous state
cont = np.array([ch.lazy_chain(rng, p, 0.9, 3, x_prev=17)[0] for _ in range(4000)])
assert abs((cont == 17).mean() - (0.9 + 0.1 * p[17])) < 0.02
print("simulation: lazy %.1f (exact 19.0), Metropolis %.2f (exact %.2f)" % (g_sim, g_sim2, g_ex))

# 5. inefficiency estimator: median over trajectories against the exact value
est = np.median([ch.ips_inefficiency(u[ch.lazy_chain(rng, p, 0.9, 12000)]) for _ in range(200)])
assert abs(est / 19.0 - 1) < 0.1, est
est2 = np.median([ch.ips_inefficiency(u[xs[r]]) for r in range(200)])
print("initial positive sequence estimator: lazy median %.1f (19.0), Metropolis median %.2f (%.2f)" % (est, est2, g_ex))
assert abs(est2 / g_ex - 1) < 0.25

# 6. MBAR on grid counts = MBAR on the samples; fitted distributions agree
worst_f, worst_P = 0.0, 0.0
for name in ("bottleneck", "widths", "homogeneous", "costly_middle"):
    sm = ch.harmonic_grid(name)
    for _ in range(5):
        n = rng.integers(40, 400, size=sm["K"])
        counts = np.stack([np.bincount(rng.choice(sm["J"], size=n[k], p=sm["P"][k]), minlength=sm["J"]) for k in range(sm["K"])])
        f1, info = ch.mbar_grid(sm["logq"], counts)
        assert info["converged"]
        U, y, xs_ = ch.expand(sm["logq"], counts)
        f2, _ = mbar(U, y)
        worst_f = max(worst_f, np.abs((f1 - f1[0]) - (f2 - f2[0])).max())
        Pg = ch.fitted_grid(sm["logq"], counts, f1)
        Ps = fitted_distributions(U, y, f2)                       # mass per sample
        agg = np.zeros_like(Pg)
        np.add.at(agg.T, xs_, Ps.T)
        worst_P = max(worst_P, np.abs(agg - Pg).max())
# unsampled states: free energies by reweighting, as d9mbar.estimators.mbar gives them
sm = ch.harmonic_grid("homogeneous")
counts = np.stack([np.bincount(rng.choice(sm["J"], size=(0 if k in (0, 4) else 300), p=sm["P"][k]), minlength=sm["J"]) for k in range(5)])
f1, info = ch.mbar_grid(sm["logq"], counts)
U, y, _ = ch.expand(sm["logq"], counts)
f2, _ = mbar(U, y)
assert info["converged"] and np.abs((f1 - f1[1]) - (f2 - f2[1])).max() < 1e-8, (f1, f2)
print("MBAR on grid counts against d9mbar.estimators.mbar: max |df| %.1e, fitted distributions %.1e" % (worst_f, worst_P))
assert worst_f < 1e-8 and worst_P < 1e-9
# 7. the second-stage rule on grid counts = d9mbar.estimators.pilot_allocation on the samples
import local_controls as lc                                    # noqa: E402
from d9mbar.estimators import pilot_allocation                 # noqa: E402
worst = 0
for cell in (("widths", "L", "aligned"), ("bottleneck", "L", "flat"), ("costly_middle", "L", "reversed")):
    st = lc.setup(cell)
    sm = st["sm"]
    for _ in range(3):
        n = rng.integers(150, 500, size=sm["K"])
        counts = np.stack([np.bincount(rng.choice(sm["J"], size=n[k], p=sm["P"][k]), minlength=sm["J"]) for k in range(sm["K"])])
        cost = st["a"] * rng.integers(1, 9, size=sm["K"])
        ex1, fb = lc.second_stage(st, counts, cost.astype(float), "equal_cost", "design")
        U, y, _ = ch.expand(sm["logq"], counts)
        ex2, info = pilot_allocation(U, y, sm["c"], st["budget"], cost=cost.astype(float), safeguard=0.25, safeguard_mode="equal_cost")
        assert not fb and info["fallback"] is None
        worst = max(worst, np.abs(ex1 - ex2).max() / max(ex2.max(), 1))
print("second-stage rule on grid counts against estimators.pilot_allocation: largest relative difference of a count %.1e" % worst)
assert worst < 2e-3
print("ALL CHAIN TESTS PASSED")
