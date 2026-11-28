"""Tests of the Phase III rare-event code: the grid region against d9mbar.certificates, and exact
identities behind Theorem M1 of the certified-inference division on the population of a model."""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import chains as ch                                   # noqa: E402
import rare_event as re_                              # noqa: E402
from d9mbar.certificates import lr_confidence_region   # noqa: E402

rng = np.random.default_rng(5)
mod = re_.eng_model("R10")
K, J = mod["K"], mod["J"]

# 1. population identities of Theorem M1(a),(b)
s = rng.dirichlet(np.ones(K))
m = s @ mod["P"]
W = mod["P"][0] / m
assert np.all(W <= 1 / s[0] + 1e-12)
assert abs(m @ (W * mod["event"]) - mod["p_event"]) < 1e-15
f0 = mod["f"] + rng.normal(scale=0.4, size=K)
lt = np.log(s)[:, None] + f0[:, None] + mod["logq"]
lden = np.logaddexp.reduce(lt, axis=0)
W0 = np.exp(f0[0] + mod["logq"][0] - lden)
om = np.exp(lt - lden)
h = mod["f"] - f0
rho = 1.0 / (om * np.exp(h - h[0])[:, None]).sum(axis=0)
assert np.max(np.abs(W0 * rho / W - 1)) < 1e-10
print("Theorem M1 (a), (b): identities hold on the population of R10 to 1e-10; p(event) = %.4g" % mod["p_event"])

# 2. the grid region = the region of d9mbar.certificates (two batches and eight batches)
worst = 0.0
for trial in range(3):
    n = 320
    idx = [rng.choice(J, size=n, p=mod["P"][j]) for j in range(K)]
    U = np.vstack([-mod["logq"][:, d].T for d in idx])
    y = np.repeat(np.arange(K), n)
    pos = np.arange(K * n).reshape(K, n)
    for parts in (2, 8):
        batches = [np.concatenate([pos[j][(n * b) // parts:(n * (b + 1)) // parts] for j in range(K)]) for b in range(parts)]
        lib = lr_confidence_region(U, y, alpha=0.02, batches=batches)
        mine = re_.GridRegion(mod["logq"], re_.split_counts(idx, J, parts), 0.02)
        assert lib.status == "OK" and mine.status == "OK"
        # the two objectives differ by a constant (the library's is the exact negative log-likelihood);
        # the regions are the same set: compare level minus the value at one point
        assert abs((lib.level - lib.phi(mine.fhat)) - (mine.level - mine.phi(mine.fhat))) < 1e-6
        for j in (1, 3, 6):
            c = np.zeros(K); c[j], c[0] = 1.0, -1.0
            a1, b1 = lib.interval(c)
            a2, b2 = mine.interval(c)
            worst = max(worst, abs(a1 - a2), abs(b1 - b2))
print("grid region against d9mbar.certificates: largest difference of an interval end %.1e" % worst)
assert worst < 5e-6
print("ALL RARE-EVENT TESTS PASSED")
