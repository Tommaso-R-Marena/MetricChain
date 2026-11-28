"""Section 3.2 of MBAR_INTEGRATION.md: the likelihood-ratio region.

EXACT miss probabilities (full enumeration of the stratified sample through the
exact law of the pooled counts; no Monte Carlo) for tiny models.

  A. fixed reference points near and far, several alpha: P(f* not in C_alpha) <= alpha ?
     and the exact value of E T = prod_j b_j^{n_j} <= 1.
  B. random search over the reference point for the largest P(miss)/alpha.
  C. reference point chosen on the SAME draws (the maximum-likelihood point).
  D. reference point from an independent pilot (the note's recipe).
  E. pilot draws reused inside the region.
  F. edge cases: disjoint / nearly disjoint supports, a state with zero draws,
     i.i.d. mixture labels, exact ties in rational arithmetic.
  G. counts that depend on the data (two-stage design, analysis with realised proportions).

Run:  python -u lr_region_exact.py      (about two minutes; single thread)
"""
from __future__ import annotations

import itertools
import math
import time
from fractions import Fraction

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

from common import (compositions, dump_json, ell, log_sq, mle_batch, multinomial_pmf,
                    normalise, pooled_distribution)

OUT = {}
t00 = time.time()


def ladder(K, M, sigma, scales=None):
    xs = np.arange(M, dtype=float)
    cs = np.linspace(0.0, M - 1.0, K)
    q = np.exp(-0.5 * ((xs[None, :] - cs[:, None]) / sigma) ** 2)
    if scales is None:
        scales = 1.0 + 0.7 * np.arange(K)
    return q * np.asarray(scales)[:, None]


def miss_prob(q, n, fprime, alpha, counts=None, prob=None):
    """Exact P(ell(f*) >= ell(f') + ln(1/alpha)/N) and E T, for a fixed reference f'."""
    p, Z, fstar = normalise(q)
    n = np.asarray(n)
    N = n.sum()
    s = n / N
    if counts is None:
        counts, prob = pooled_distribution(p, n)
    lsq = log_sq(q, s)
    stat = N * (ell(counts, lsq, s, fstar) - ell(counts, lsq, s, np.asarray(fprime, float)))
    thr = math.log(1.0 / alpha)
    miss = stat >= thr
    near = np.abs(stat - thr) < 1e-9
    ET = float(np.sum(prob * np.exp(stat)))
    return float(prob[miss].sum()), ET, float(prob[near].sum())


def ET_formula(q, n, fprime):
    """prod_j b_j^{n_j}, b_j = E_{p_j}[pi_j(f')/pi_j(f*)] computed from the definition."""
    p, Z, fstar = normalise(q)
    n = np.asarray(n)
    s = n / n.sum()
    lsq = log_sq(q, s)

    def logpi(f):
        a = lsq + np.asarray(f, float)[:, None]
        return a - logsumexp(a, axis=0)[None, :]

    val = 0.0
    bs = []
    for j in range(len(n)):
        if n[j] == 0:
            continue
        with np.errstate(invalid="ignore", divide="ignore"):
            ratio = np.where(p[j] > 0, np.exp(logpi(fprime)[j] - logpi(fstar)[j]), 0.0)
        b = float(np.sum(p[j] * ratio))
        bs.append(b)
        val += n[j] * math.log(b)
    return math.exp(val), bs


# --------------------------------------------------------------------------
print("A. fixed reference points")
models = {
    "K2_M3_overlap": (np.array([[1.0, 0.5, 0.1], [0.3, 1.5, 3.0]]), [12, 12]),
    "K2_M3_unequal_n": (np.array([[1.0, 0.5, 0.1], [0.3, 1.5, 3.0]]), [20, 4]),
    "K2_M2_binary": (np.array([[0.8, 0.2], [0.6, 2.4]]), [15, 15]),
    "K3_M4_ladder": (ladder(3, 4, 1.0), [8, 8, 8]),
    "K3_M3_ladder_n30": (ladder(3, 3, 0.8), [10, 10, 10]),
    "K4_M4_ladder": (ladder(4, 4, 0.9), [5, 5, 5, 5]),
    "K2_nearly_disjoint": (np.array([[1.0, 1.0, 1e-6], [1e-6, 1.0, 1.0]]), [10, 10]),
}
rngA = np.random.default_rng(20261128)
resA = []
worstA = 0.0
for name, (q, n) in models.items():
    p, Z, fstar = normalise(q)
    counts, prob = pooled_distribution(p, n)
    K = q.shape[0]
    refs = {"truth": fstar.copy()}
    for sc in (0.1, 0.5, 1.0, 3.0, 8.0):
        d = rngA.normal(size=K)
        d -= d.mean()
        d /= np.abs(d).max()
        refs[f"truth+{sc}*u"] = fstar + sc * d
    for alpha in (0.01, 0.05, 0.2, 0.5):
        for rname, fp in refs.items():
            pm, ET, near = miss_prob(q, n, fp, alpha, counts, prob)
            ETf, bs = ET_formula(q, n, fp)
            resA.append(dict(model=name, n=list(n), alpha=alpha, ref=rname, p_miss=pm,
                             ratio=pm / alpha, ET_enum=ET, ET_formula=ETf, near_tie_mass=near))
            worstA = max(worstA, pm / alpha)
            assert abs(ET - ETf) < 1e-9 * max(1, ETf), (name, rname, ET, ETf)
            assert ET <= 1 + 1e-12
            assert pm <= alpha + 1e-12
print(f"  {len(resA)} cases; largest P(miss)/alpha = {worstA:.4f}; E T <= 1 in all; "
      f"enumerated E T equals prod b_j^n_j in all")
OUT["A_fixed_reference"] = dict(cases=resA, largest_ratio=worstA)

# --------------------------------------------------------------------------
print("B. search over the reference point for the largest P(miss)/alpha")
resB = []
rngB = np.random.default_rng(7)
for name in ("K2_M3_overlap", "K2_M2_binary", "K3_M4_ladder", "K3_M3_ladder_n30"):
    q, n = models[name]
    p, Z, fstar = normalise(q)
    counts, prob = pooled_distribution(p, n)
    K = q.shape[0]
    for alpha in (0.05, 0.2, 0.5):
        best = (0.0, None)
        for it in range(1200):
            d = rngB.normal(size=K) * rngB.choice([0.2, 0.5, 1.0, 2.0, 4.0])
            pm, ET, near = miss_prob(q, n, fstar + d, alpha, counts, prob)
            if pm > best[0]:
                best = (pm, d - d[0])
        # local refinement
        d0 = best[1] if best[1] is not None else np.zeros(K)
        for it in range(800):
            d = d0 + rngB.normal(size=K) * 0.05
            pm, ET, near = miss_prob(q, n, fstar + d, alpha, counts, prob)
            if pm > best[0]:
                best = (pm, d - d[0])
                d0 = d
        resB.append(dict(model=name, alpha=alpha, best_p_miss=best[0], ratio=best[0] / alpha,
                         offset=None if best[1] is None else best[1].tolist()))
        print(f"  {name:20s} alpha={alpha:4.2f}  sup over refs found: P(miss)={best[0]:.5f}"
              f"  = {best[0]/alpha:.3f} alpha")
OUT["B_search_reference"] = resB


# --------------------------------------------------------------------------
def mle_values(counts, lsq, s, K, check=40):
    """inf_f ell(f) for every pooled outcome (vectorised damped Newton, common.mle_batch),
    cross-checked on a random subset against L-BFGS-B.

    An inexact minimisation OVERestimates the infimum, hence UNDERestimates the miss
    probability of the data-dependent region: reported violations are lower bounds.
    Returns (values, argmins)."""
    vals, args = mle_batch(counts, lsq, s)
    rs = np.random.default_rng(1)
    for i in rs.choice(len(counts), size=min(check, len(counts)), replace=False):
        C = counts[i]
        N = C.sum()

        def fun(v):
            f = np.concatenate([[0.0], v])
            a = lsq + f[:, None]
            lse = logsumexp(a, axis=0)
            with np.errstate(invalid="ignore"):
                pi = np.exp(a - lse[None, :])
            pi = np.where(np.isfinite(pi), pi, 0.0)
            val = float(np.sum(np.where(C > 0, C * lse, 0.0)) / N - s @ f)
            grad = (pi @ C) / N - s
            return val, grad[1:]

        r = minimize(fun, np.zeros(K - 1), jac=True, method="L-BFGS-B",
                     bounds=[(-60, 60)] * (K - 1), options=dict(ftol=1e-15, gtol=1e-12, maxiter=3000))
        assert vals[i] <= r.fun + 1e-9, (i, vals[i], r.fun)
    return vals, args


print("C. reference point = maximum-likelihood point of the SAME draws")
resC = []
for name, (q, n) in {
    "K2_M3": (np.array([[1.0, 0.5, 0.1], [0.3, 1.5, 3.0]]), [12, 12]),
    "K2_M3_n60": (np.array([[1.0, 0.5, 0.1], [0.3, 1.5, 3.0]]), [30, 30]),
    "K3_M3": (ladder(3, 3, 0.8), [10, 10, 10]),
    "K3_M4": (ladder(3, 4, 1.0), [8, 8, 8]),
    "K4_M4": (ladder(4, 4, 0.9), [6, 6, 6, 6]),
    "K4_M4_n40": (ladder(4, 4, 0.9), [10, 10, 10, 10]),
    "K5_M5": (ladder(5, 5, 0.9), [4, 4, 4, 4, 4]),
}.items():
    p, Z, fstar = normalise(q)
    n = np.asarray(n)
    N = n.sum()
    s = n / N
    K = q.shape[0]
    counts, prob = pooled_distribution(p, n)
    lsq = log_sq(q, s)
    lmin, _ = mle_values(counts, lsq, s, K)
    stat = N * (ell(counts, lsq, s, fstar) - lmin)
    row = dict(model=name, K=K, n=n.tolist(), outcomes=len(counts))
    for alpha in (0.01, 0.05, 0.2):
        pm = float(prob[stat >= math.log(1 / alpha)].sum())
        row[f"p_miss_alpha_{alpha}"] = pm
    resC.append(row)
    print(f"  {name:10s} K={K} N={N:3d}: P(miss) at alpha=0.01/0.05/0.2 = "
          f"{row['p_miss_alpha_0.01']:.4f} / {row['p_miss_alpha_0.05']:.4f} / {row['p_miss_alpha_0.2']:.4f}")
OUT["C_same_draw_reference"] = resC

# --------------------------------------------------------------------------
print("D/E. reference point from a pilot: independent (D) and reused inside the region (E)")
resDE = []
for name, (q, npil, nval) in {
    "K3_M3": (ladder(3, 3, 0.8), [4, 4, 4], [8, 8, 8]),
    "K4_M4": (ladder(4, 4, 0.9), [3, 3, 3, 3], [4, 4, 4, 4]),
    "K4_M4_bigpilot": (ladder(4, 4, 0.9), [5, 5, 5, 5], [3, 3, 3, 3]),
}.items():
    p, Z, fstar = normalise(q)
    K = q.shape[0]
    npil = np.asarray(npil)
    nval = np.asarray(nval)
    sp = npil / npil.sum()
    sv = nval / nval.sum()
    cp, pp = pooled_distribution(p, npil)
    cv, pv = pooled_distribution(p, nval)
    _, fpil = mle_values(cp, log_sq(q, sp), sp, K)   # pilot reference points (clipped MLE)
    lsqv = log_sq(q, sv)
    ntot = npil + nval
    st = ntot / ntot.sum()
    lsqt = log_sq(q, st)
    Nv = nval.sum()
    Nt = ntot.sum()
    lv_star = ell(cv, lsqv, sv, fstar)
    row = dict(model=name, n_pilot=npil.tolist(), n_val=nval.tolist())
    for alpha in (0.05, 0.2):
        thr = math.log(1 / alpha)
        tot_D = 0.0
        worst_cond = 0.0
        tot_E = 0.0
        for i in range(len(cp)):
            fp = fpil[i]
            # D: region from validation draws only
            statD = Nv * (lv_star - ell(cv, lsqv, sv, fp))
            pmD = float(pv[statD >= thr].sum())
            tot_D += pp[i] * pmD
            worst_cond = max(worst_cond, pmD)
            # E: region from pilot + validation draws, proportions of the union
            ct = cv + cp[i][None, :]
            statE = Nt * (ell(ct, lsqt, st, fstar) - ell(ct, lsqt, st, fp))
            tot_E += pp[i] * float(pv[statE >= thr].sum())
        row[f"alpha_{alpha}"] = dict(independent_pilot=tot_D, worst_conditional_on_pilot=worst_cond,
                                     pilot_reused=tot_E)
        print(f"  {name:15s} alpha={alpha}: independent pilot {tot_D:.5f} (worst pilot outcome "
              f"{worst_cond:.5f});  pilot reused in the region {tot_E:.5f}")
    resDE.append(row)
OUT["DE_pilot_reference"] = resDE

# --------------------------------------------------------------------------
print("F. edge cases")
resF = {}
# F1 exactly disjoint supports: the region is everything
q = np.array([[1.0, 2.0, 0.0, 0.0], [0.0, 0.0, 1.0, 3.0]])
pm, ET, _ = miss_prob(q, [5, 5], np.array([0.0, 7.0]), 0.05)
resF["disjoint_supports"] = dict(p_miss=pm, ET=ET)
print(f"  disjoint supports: P(miss)={pm}, E T={ET:.6f} (T is identically 1)")
# F2 one state with zero draws
q = ladder(3, 4, 1.0)
p, Z, fstar = normalise(q)
for fp in (fstar + np.array([0.0, 1.0, -30.0]), fstar + np.array([0.0, -2.0, 50.0])):
    pm, ET, _ = miss_prob(q, [9, 9, 0], fp, 0.05)
    assert pm <= 0.05 and ET <= 1 + 1e-12
resF["zero_count_state"] = dict(p_miss=pm, ET=ET)
print(f"  a state with zero draws: P(miss)={pm:.5f}, E T={ET:.6f}; unaffected by f'_3 (checked)")
pm1, ET1, _ = miss_prob(q, [9, 9, 0], fstar + np.array([0.0, 1.0, -30.0]), 0.2)
pm2, ET2, _ = miss_prob(q, [9, 9, 0], fstar + np.array([0.0, 1.0, +30.0]), 0.2)
assert abs(pm1 - pm2) < 1e-15 and abs(ET1 - ET2) < 1e-12
# F3 i.i.d. mixture labels with design probabilities: E T = 1 exactly, and realised fractions
q = np.array([[1.0, 0.5, 0.1], [0.3, 1.5, 3.0]])
p, Z, fstar = normalise(q)
sdes = np.array([0.3, 0.7])
Ntot = 12
fp = fstar + np.array([0.0, 0.9])
lsq_des = log_sq(q, sdes)


def logpi(f, lsq):
    a = lsq + np.asarray(f, float)[:, None]
    return a - logsumexp(a, axis=0)[None, :]


# per-draw factor under design probabilities
ratio = np.exp(logpi(fp, lsq_des) - logpi(fstar, lsq_des))  # (K, M)
per_draw = float(np.sum(sdes[:, None] * p * ratio))
resF["iid_labels_design_probabilities_ET_per_draw"] = per_draw
print(f"  i.i.d. labels, design probabilities in pi: E of one factor = {per_draw:.15f} (exactly 1)")
# i.i.d. labels but the analysis uses the realised fractions: mixture over n_1 of stratified laws
tot = 0.0
totET = 0.0
alpha = 0.2
for n1 in range(0, Ntot + 1):
    w = math.comb(Ntot, n1) * sdes[0] ** n1 * sdes[1] ** (Ntot - n1)
    pm, ET, _ = miss_prob(q, [n1, Ntot - n1], fp, alpha)
    tot += w * pm
    totET += w * ET
resF["iid_labels_realised_fractions"] = dict(alpha=alpha, p_miss=tot, ET=totET)
print(f"  i.i.d. labels, realised fractions in pi: P(miss)={tot:.5f} <= {alpha}, E T={totET:.5f} <= 1")

# F4 exact ties in rational arithmetic: K=2, M=2, n=(2,2); alpha chosen so that T = 1/alpha
# is attained with positive probability.  Everything is a Fraction.
p1 = [Fraction(3, 4), Fraction(1, 4)]
p2 = [Fraction(1, 3), Fraction(2, 3)]
s1 = s2 = Fraction(1, 2)
tie_rows = []
for eD in (Fraction(1, 5), Fraction(1, 2), Fraction(2, 1), Fraction(7, 1)):
    # pi_1(f',x) = eD p1 / (eD p1 + p2), pi_2 = p2 / (eD p1 + p2); truth has eD = 1
    def r(j, x):
        den_true = p1[x] + p2[x]
        den_ref = eD * p1[x] + p2[x]
        return (eD if j == 0 else 1) * den_true / den_ref
    dist = {}
    for xs in itertools.product(range(2), repeat=4):  # (x11, x12, x21, x22)
        pr = p1[xs[0]] * p1[xs[1]] * p2[xs[2]] * p2[xs[3]]
        T = r(0, xs[0]) * r(0, xs[1]) * r(1, xs[2]) * r(1, xs[3])
        dist[T] = dist.get(T, 0) + pr
    ET = sum(T * pr for T, pr in dist.items())
    assert ET <= 1
    worst = Fraction(0)
    for T0 in dist:
        if T0 <= 1:
            continue
        alpha0 = 1 / T0                     # tie: T = 1/alpha exactly
        pmiss = sum(pr for T, pr in dist.items() if T >= T0)
        assert pmiss <= alpha0, (eD, T0, pmiss, alpha0)
        worst = max(worst, pmiss / alpha0)
    tie_rows.append(dict(eD=str(eD), ET=str(ET), worst_ratio_at_a_tie=float(worst)))
resF["exact_ties_rational"] = tie_rows
print("  exact ties (rational arithmetic, alpha = 1/T0 for every attainable T0 > 1): "
      "P(T >= 1/alpha) <= alpha in all; worst ratio "
      f"{max(r_['worst_ratio_at_a_tie'] for r_ in tie_rows):.4f}")
OUT["F_edge_cases"] = resF

# --------------------------------------------------------------------------
print("G. counts that depend on the data (two stages; realised proportions in the analysis)")


def adaptive_lr(p, q, n1, branches, fprime, alpha):
    """Stage 1: allocation n1.  Stage 2: allocation branches[d], d chosen from the stage-1
    pooled counts by the rule that maximises the miss probability (resp. E T).
    The analysis uses the realised totals.  Returns exact P_adapt(miss), E_adapt T and the
    values of the non-adaptive designs."""
    fstar = -np.log(q.sum(axis=1))
    c1, pr1 = pooled_distribution(p, n1)
    cond_miss = []
    cond_ET = []
    fixed = []
    for nb in branches:
        ntot = np.asarray(n1) + np.asarray(nb)
        N = ntot.sum()
        s = ntot / N
        lsq = log_sq(q, s)
        if sum(nb) > 0:
            c2, pr2 = pooled_distribution(p, nb)
        else:
            c2, pr2 = np.zeros((1, p.shape[1]), dtype=np.int64), np.array([1.0])
        cm = np.empty(len(c1))
        ce = np.empty(len(c1))
        for i in range(len(c1)):
            ct = c2 + c1[i][None, :]
            stat = N * (ell(ct, lsq, s, fstar) - ell(ct, lsq, s, fprime))
            cm[i] = pr2[stat >= math.log(1 / alpha)].sum()
            ce[i] = np.sum(pr2 * np.exp(stat))
        cond_miss.append(cm)
        cond_ET.append(ce)
        fixed.append((float(pr1 @ cm), float(pr1 @ ce)))
    cond_miss = np.array(cond_miss)
    cond_ET = np.array(cond_ET)
    return (float(pr1 @ cond_miss.max(axis=0)), float(pr1 @ cond_ET.max(axis=0)), fixed)


rngG = np.random.default_rng(11)
bestG = dict(ratio=0.0)
bestET = dict(ET=0.0)
trials = 0
for _trial in range(1500):
    trials += 1
    M = 3
    p = rngG.dirichlet(np.ones(M) * rngG.choice([0.3, 1.0]), size=2)
    q = p * np.array([[1.0], [rngG.uniform(0.2, 5)]])
    fstar = -np.log(q.sum(axis=1))
    fprime = fstar + np.array([0.0, rngG.normal() * rngG.choice([0.5, 1.5, 3.0])])
    alpha = float(rngG.choice([0.1, 0.2, 0.3, 0.5]))
    n1 = [int(rngG.integers(1, 4)), int(rngG.integers(0, 3))]
    tot2 = int(rngG.integers(2, 7))
    branches = [[tot2, 0], [0, tot2], [tot2 // 2, tot2 - tot2 // 2]]
    pa, ea, fixed = adaptive_lr(p, q, n1, branches, fprime, alpha)
    if pa / alpha > bestG["ratio"]:
        bestG = dict(ratio=pa / alpha, p_adapt=pa, alpha=alpha, p=p.tolist(), q=q.tolist(),
                     fprime_minus_fstar=(fprime - fstar).tolist(), n1=n1, branches=branches,
                     fixed_designs=fixed, E_T_adaptive=ea)
    if ea > bestET["ET"]:
        bestET = dict(ET=ea, p=p.tolist(), q=q.tolist(),
                      fprime_minus_fstar=(fprime - fstar).tolist(), n1=n1, branches=branches,
                      fixed_designs=fixed, alpha=alpha, p_adapt=pa)
print(f"  {trials} random two-stage designs: largest P_adapt(miss)/alpha = {bestG['ratio']:.4f}; "
      f"largest E_adapt T = {bestET['ET']:.4f} (fixed designs always <= 1)")
OUT["G_adaptive_counts"] = dict(trials=trials, best_miss=bestG, best_ET=bestET)

OUT["seconds"] = time.time() - t00
dump_json("out/lr_region_exact.json", OUT)
print(f"done in {OUT['seconds']:.0f} s -> out/lr_region_exact.json")
