"""Stage 0a -- tests of the experiment code.  Synthetic populations only (never the public data).

    MC_ENG_LIB=<checkout of the certified-inference library at 942c98b1> python test_stage0a.py
"""
import math
import os
import sys
import warnings

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
warnings.filterwarnings("ignore")
import numpy as np                                             # noqa: E402
from scipy.special import logsumexp                            # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pop0a as P0                                             # noqa: E402
import stage0a as S                                            # noqa: E402
from d9mbar import population as pop                           # noqa: E402
from metricchain_eng.certinf.multistate import weight_envelopes  # noqa: E402

EV = {k: tuple(v) for k, v in S.SURROGATE_EVENTS.items()}
ok_all = True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    print(("ok   " if cond else "FAIL ") + name + ("  " + detail if detail else ""), flush=True)


def small_population(M=3000, seed=5):
    """A small sub-population of the surrogate with an event of probability about 2 % (cheap exact checks)."""
    phi, psi = P0.surrogate(seed=99, M=200_000)
    rng = np.random.default_rng(seed)
    left = np.flatnonzero(P0.box_event(phi, psi, (30, 90, 0, 90)))
    rest = np.flatnonzero(~P0.box_event(phi, psi, (30, 90, 0, 90)))
    idx = np.concatenate([rng.choice(left, size=int(0.02 * M), replace=False), rng.choice(rest, size=M - int(0.02 * M), replace=False)])
    return S.Population("small", {"L": (30, 90, 0, 90)}, arrays=(phi[idx], psi[idx]))


# 1. sampling: frequencies of a window on the cells of a coarse partition against the exact probabilities
P = S.Population("surrogate", EV)
rng = np.random.default_rng(11)
win = (60 * P0.DEG, 30 * P0.DEG, 45 * P0.DEG)
lq = P0.window_logq(P.phi, P.psi, win)
pr = np.exp(lq - lq.max()); pr /= pr.sum()
cell = (np.floor((P.phi / P0.DEG + 180) / 60).astype(int) % 6) * 6 + (np.floor((P.psi / P0.DEG + 180) / 60).astype(int) % 6)
exact = np.bincount(cell, weights=pr, minlength=36)
u, c = P.draw(rng, win, 200_000)
emp = np.bincount(cell[u], weights=c, minlength=36) / 200_000
z = (emp - exact) / np.sqrt(np.maximum(exact * (1 - exact) / 200_000, 1e-30))
check("draws of a window follow its exact law (36 cells)", np.max(np.abs(z[exact > 1e-4])) < 4.5, "largest |z| %.2f" % np.max(np.abs(z[exact > 1e-4])))
u, c = P.draw(rng, None, 200_000)
check("draws of the target are uniform on the points", abs(c.sum() - 200_000) < 1 and abs(P.ind["L"][u] @ c / 200_000 - P.p["L"]) < 5 * math.sqrt(P.p["L"] / 200_000))

# 2. the density ratio of the target to the mixture, from the library's envelopes at the exact free energies
wins = [(60 * P0.DEG, 30 * P0.DEG, 60 * P0.DEG), (15 * P0.DEG, 15 * P0.DEG, 30 * P0.DEG)]
lqp = P0.state_logq(P.phi, P.psi, wins)
fst = -logsumexp(lqp, axis=0); fst -= fst[0]
n = np.array([300.0, 500.0, 200.0])
point = fst[None, :] - fst[:, None]
Lw, Uw = weight_envelopes(lqp, n, fst, 0, point, point)
Pm = np.exp(lqp + (fst + logsumexp(lqp, axis=0)[0])[None, :])              # p_j(x): q_j e^{f*_j} normalised
Pm = np.exp(lqp - logsumexp(lqp, axis=0)[None, :])
m = Pm @ (n / n.sum())
check("envelopes at the exact free energies equal p_target / mixture", np.max(np.abs(Uw - Pm[:, 0] / m) / (Pm[:, 0] / m)) < 1e-9 and np.max(np.abs(Lw - Uw)) < 1e-12 * np.max(Uw),
      "sum over the population of m * W = %.12f" % float(m @ Uw))

# 3. the standard interval against PyMBAR (sampled target)
import pymbar                                                  # noqa: E402
rng = np.random.default_rng(12)
parts = [P.draw(rng, w, k) for w, k in zip([None] + wins, (3000, 3000, 3000))]
idx, C = S.pool(parts)
lqs, ev = P.logq(idx, wins), P.ind["L"][idx]
p_hat, se, lim = S.mbar_limit(lqs, C, ev)
rep = np.concatenate([np.repeat(np.arange(len(idx)), C[j].astype(int)) for j in range(3)])     # draws ordered by state
mb = pymbar.MBAR(-lqs[rep].T, C.sum(axis=1).astype(int))
r = mb.compute_expectations(ev[rep].astype(float))
check("multistate estimate equals PyMBAR's (sampled target)", abs(p_hat - r["mu"][0]) < 1e-8 * p_hat, "%.6e against %.6e" % (p_hat, r["mu"][0]))
check("standard error of the logarithm equals PyMBAR's", abs(se - r["sigma"][0] / r["mu"][0]) < 2e-3 * se, "%.5f against %.5f" % (se, r["sigma"][0] / r["mu"][0]))

# 4. the standard interval for an unsampled target against PyMBAR
uw = P0.umbrella_ladder(6, 30.0)
parts = [P.draw(rng, w, 1500) for w in uw]
idx, C = S.pool(parts)
lqu = np.column_stack([P0.phi_window_logq(P.phi[idx], w) for w in uw])
ev = P.ind["L"][idx]
p_hat, se, lim = S.mbar_limit_unsampled(lqu, C.sum(axis=1), C.sum(axis=0), ev)
rep = np.concatenate([np.repeat(np.arange(len(idx)), C[j].astype(int)) for j in range(len(uw))])
mb = pymbar.MBAR(-lqu[rep].T, C.sum(axis=1).astype(int))
r = mb.compute_expectations(ev[rep].astype(float), u_kn=np.zeros(len(rep)))
mu, sg = float(np.ravel(r["mu"])[0]), float(np.ravel(r["sigma"])[0])
check("estimate for an unsampled target equals PyMBAR's", abs(p_hat - mu) < 1e-8 * p_hat, "%.6e against %.6e" % (p_hat, mu))
check("its standard error of the logarithm equals PyMBAR's", abs(se - sg / mu) < 2e-3 * se, "%.5f against %.5f" % (se, sg / mu))

# 5. Theorem M1': with exact free energies the enclosed function is a constant times q_target / mixture
Ps = small_population()
uw = P0.umbrella_ladder(4, 45.0)
lqa = np.column_stack([P0.phi_window_logq(Ps.phi, w) for w in uw])        # all points of the small population
fst = -logsumexp(lqa, axis=0)                                              # exact f*_j up to one constant
s = np.array([0.4, 0.3, 0.2, 0.1])
f0 = fst + np.array([0.3, -0.2, 0.1, 0.0])                                 # a wrong centre
h = fst - f0
rr = 2
lW, rlo, rhi = S._env_unsampled(lqa, s, f0, h - h[rr], h - h[rr])
mix = np.exp(lqa - logsumexp(lqa, axis=0)[None, :]) @ s
ratio = np.exp(lW) * rhi * mix                                             # should be constant: C q_target (q_target = 1)
check("M1': W0~ rho = C q_target / m with exact differences", np.ptp(ratio) < 1e-9 * ratio.mean() and np.max(np.abs(rlo - rhi)) < 1e-12)

# 6. validity by simulation on the small population (all certified methods), 400 repetitions each
Ps = small_population()
key = "L"
truth = Ps.p[key]
wins2 = [(60 * P0.DEG, 45 * P0.DEG, 45 * P0.DEG)]
lq_ev = Ps.logq(Ps.where[key], wins2)
lq_pop = P0.state_logq(Ps.phi, Ps.psi, wins2)
fstar = -logsumexp(lq_pop, axis=0); fstar -= fstar[0]
wrong = dict(one=0, two=0, oracle=0, m1p=0, mbar=0)
usable = dict(one=0, two=0, oracle=0, m1p=0)
uw = P0.umbrella_ladder(4, 45.0)
lqf = lambda i: np.column_stack([P0.phi_window_logq(Ps.phi[i], w) for w in uw])      # noqa: E731
R = 400
for r in range(R):
    rng = np.random.default_rng([31, r])
    a = [Ps.draw(rng, w, 150) for w in [None] + wins2]
    b = [Ps.draw(rng, w, 150) for w in [None] + wins2]
    ip, Cp = S.pool(a); iv, Cv = S.pool(b)
    ce = S.certificate(Ps.logq(ip, wins2), Cp, Ps.logq(iv, wins2), Cv, Ps.ind[key][iv], lq_ev)
    for nm in ("one", "two"):
        if ce[nm][1] == "certified":
            usable[nm] += 1
            wrong[nm] += ce[nm][0] < truth
    ia, Ca = S.pool([S.merge(x, y) for x, y in zip(a, b)])
    o = S.oracle(Ps.logq(ia, wins2), Ca, Ps.ind[key][ia], lq_ev, fstar)
    usable["oracle"] += o[1] == "certified"; wrong["oracle"] += (o[1] == "certified") and o[0] < truth
    wrong["mbar"] += S.mbar_limit(Ps.logq(ia, wins2), Ca, Ps.ind[key][ia])[2] < truth
    a = [Ps.draw(rng, w, 100) for w in uw]; b = [Ps.draw(rng, w, 100) for w in uw]
    ip, Cp = S.pool(a); iv, Cv = S.pool(b)
    res, _ = S.certificate_unsampled(lqf(ip), Cp.sum(axis=1), Cp.sum(axis=0), lqf(iv), Cv.sum(axis=1), Cv.sum(axis=0), [Ps.ind[key][iv]], [lqf(Ps.where[key])])
    usable["m1p"] += res[0][1] == "certified"; wrong["m1p"] += (res[0][1] == "certified") and res[0][0] < truth
lim = 0.05 * R + 3 * math.sqrt(0.05 * 0.95 * R)
print("   small population, event probability %.4f, %d repetitions: wrong %s, usable %s (uncertified standard interval wrong %d)" % (truth, R, {k: v for k, v in wrong.items() if k != "mbar"}, usable, wrong["mbar"]))
check("no certified method is wrong more often than its level allows", all(wrong[k] <= lim for k in ("one", "two", "oracle", "m1p")))
check("the certified methods return values", all(usable[k] > 0.5 * R for k in ("one", "two", "oracle")))

# 7. the design rule: first greedy step against a direct evaluation; exact and lazily evaluated candidates agree
Pt = np.full(Ps.M, 1.0 / Ps.M)
dic = P0.dictionary(Ps.events[key])[:60]
cl = np.stack([P0.window_logq(Ps.phi, Ps.psi, w) for w in dic])
ch1, h1 = S.greedy_design(Pt, None, Ps.ind[key], cl, 2)
ch2, h2 = S.greedy_design(Pt, None, Ps.ind[key], lambda c: cl[c], 2, ncand=len(dic))
nu = (Ps.ind[key].astype(float) - truth) * Pt
direct = []
for c in range(len(dic)):
    Pc = np.exp(cl[c] - cl[c].max()); Pc /= Pc.sum()
    direct.append(pop.variance(np.vstack([Pt, Pc]), np.array([0.5, 0.5]), nu))
check("greedy step 1 is the minimiser of the variance over the dictionary", ch1[0] == int(np.argmin(direct)) and abs(h1[0] - min(direct) / truth ** 2) < 1e-9 * h1[0])
check("stored and lazily evaluated candidates give the same design", ch1 == ch2 and np.allclose(h1, h2))

# 8. the predicted variance of the rule against simulation (exact model, small population)
errs = []
for r in range(300):
    rng = np.random.default_rng([41, r])
    parts = [Ps.draw(rng, w, 400) for w in [None, dic[ch1[0]]]]
    idx, C = S.pool(parts)
    ph = S.mbar_limit(Ps.logq(idx, [dic[ch1[0]]]), C, Ps.ind[key][idx])[0]
    errs.append(math.log(ph / truth))
pred = math.sqrt(h1[0] / 800.0)
check("Theorem A3 predicts the error of the multistate estimate for the chosen design", abs(np.std(errs) / pred - 1) < 0.2, "simulated %.4f, predicted %.4f" % (np.std(errs), pred))

print("ALL STAGE 0a TESTS PASSED" if ok_all else "SOME STAGE 0a TESTS FAILED")
sys.exit(0 if ok_all else 1)
