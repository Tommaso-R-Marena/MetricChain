"""Proposition M2 and its corollary (section 5 of MBAR_INTEGRATION.md).

  1. the bound |change| <= ln(1 + (e^{2 eps} - 1) TV) <= min(2 eps, (e^{2 eps}-1) TV):
     exhaustive over all sign patterns d = +-eps on small spaces, plus interior d;
  2. "the exact extremes are attained at d = -+eps on a level set of the ratio and are
     computed by one sort": threshold sets of p_j/p_i against the exhaustive extremes,
     with ties in the ratio and zero densities;
  3. first order: exact / (2 eps TV) and bound / (2 eps TV) as eps -> 0; when the bound is attained;
  4. "for disjoint regions of one state the full 2 eps is attained";
  5. the corollary from samples: EXACT probability (enumeration of both samples) that
     [l - beta, u + beta] misses the true difference for the worst admissible error,
     against alpha_1 + alpha_2; and a deliberately wrong variant as a power check.

Run: python m2_checks.py      (under a minute)
"""
from __future__ import annotations

import itertools
import math

import numpy as np

from common import compositions, dump_json, kl_interval, multinomial_pmf

rng = np.random.default_rng(20261128)
OUT = {}


def change(pi, pj, d):
    """(f_j - f_i) - (ftilde_j - ftilde_i) = -ln( E_pj e^{-d} / E_pi e^{-d} )."""
    return -math.log(np.sum(pj * np.exp(-d)) / np.sum(pi * np.exp(-d)))


def exhaustive(pi, pj, eps):
    M = len(pi)
    best_hi, best_lo = -np.inf, np.inf
    arg_hi = arg_lo = None
    for signs in itertools.product((-1.0, 1.0), repeat=M):
        d = eps * np.array(signs)
        c = change(pi, pj, d)
        if c > best_hi:
            best_hi, arg_hi = c, d
        if c < best_lo:
            best_lo, arg_lo = c, d
    return best_lo, best_hi, arg_lo, arg_hi


def one_sort(pi, pj, eps):
    """Extremes over threshold sets of the ratio p_j/p_i (one sort, prefix sums)."""
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(pi > 0, pj / np.where(pi > 0, pi, 1.0), np.inf)
        ratio = np.where((pi == 0) & (pj == 0), 0.0, ratio)
    order = np.argsort(-ratio, kind="stable")
    gam = math.exp(2 * eps) - 1.0
    cj = np.concatenate([[0.0], np.cumsum(pj[order])])
    ci = np.concatenate([[0.0], np.cumsum(pi[order])])
    # R with weight e^{eps} on the top-t set, e^{-eps} elsewhere:
    R_top = (1 + gam * cj) / (1 + gam * ci)
    # R with weight e^{-eps} on the top-t set, e^{eps} elsewhere:
    R_bot = (1 + gam * (1 - cj)) / (1 + gam * (1 - ci))
    Rmax = R_top.max()
    Rmin = R_bot.min()
    return -math.log(Rmax), -math.log(Rmin)


def tv(pi, pj):
    return 0.5 * np.abs(pi - pj).sum()


def bound(eps, T):
    return math.log(1 + (math.exp(2 * eps) - 1) * T)


# ------------------------------------------------------------------ 1, 2
stats = dict(pairs=0, max_gap_sort_vs_exhaustive=0.0, bound_violations=0, interior_violations=0,
             min_ratio_exact_over_bound=1.0, chain_violations=0)
ratios = []
for trial in range(1200):
    M = int(rng.integers(2, 11))
    kind = trial % 4
    pi = rng.dirichlet(np.ones(M) * rng.choice([0.3, 1.0, 3.0]))
    pj = rng.dirichlet(np.ones(M) * rng.choice([0.3, 1.0, 3.0]))
    if kind == 1:                            # zero densities on either side
        pi = np.where(rng.random(M) < 0.3, 0.0, pi)
        pj = np.where(rng.random(M) < 0.3, 0.0, pj)
        if pi.sum() == 0 or pj.sum() == 0:
            continue
        pi, pj = pi / pi.sum(), pj / pj.sum()
    if kind == 2:                            # ties in the ratio: integer weights
        a = rng.integers(1, 4, size=M).astype(float)
        r = rng.choice([0.5, 1.0, 2.0], size=M)
        pi = a / a.sum()
        pj = a * r
        pj = pj / pj.sum()
    for eps in (0.01, 0.1, 0.5, 1.0, 2.5):
        lo, hi, dlo, dhi = exhaustive(pi, pj, eps)
        slo, shi = one_sort(pi, pj, eps)
        T = tv(pi, pj)
        b = bound(eps, T)
        stats["pairs"] += 1
        stats["max_gap_sort_vs_exhaustive"] = max(stats["max_gap_sort_vs_exhaustive"],
                                                  abs(lo - slo), abs(hi - shi))
        if max(abs(lo), abs(hi)) > b + 1e-12:
            stats["bound_violations"] += 1
        if b > min(2 * eps, (math.exp(2 * eps) - 1) * T) + 1e-12:
            stats["chain_violations"] += 1
        if b > 1e-12:
            ratios.append(max(abs(lo), abs(hi)) / b)
        for _ in range(20):                  # interior errors stay inside the extremes
            d = rng.uniform(-eps, eps, size=M)
            c = change(pi, pj, d)
            if c > hi + 1e-12 or c < lo - 1e-12:
                stats["interior_violations"] += 1
ratios = np.array(ratios)
stats["exact_over_bound_min"] = float(ratios.min())
stats["exact_over_bound_median"] = float(np.median(ratios))
stats["exact_over_bound_max"] = float(ratios.max())
del stats["min_ratio_exact_over_bound"]
OUT["bound_and_sort"] = stats
print(f"1-2. {stats['pairs']} (pair, eps) cases, exhaustive over all sign patterns (M <= 10):")
print(f"     bound violated: {stats['bound_violations']};  chain ln(.) <= min(2eps, .) violated: "
      f"{stats['chain_violations']};  interior d outside the vertex extremes: {stats['interior_violations']}")
print(f"     one sort vs exhaustive: max difference {stats['max_gap_sort_vs_exhaustive']:.2e}")
print(f"     exact/bound: min {stats['exact_over_bound_min']:.3f}, median "
      f"{stats['exact_over_bound_median']:.3f}, max {stats['exact_over_bound_max']:.6f}")

# ------------------------------------------------------------------ 3 first order; attainment
rows = []
pi = np.array([0.5, 0.3, 0.15, 0.05])
pj = np.array([0.1, 0.2, 0.3, 0.4])
T = tv(pi, pj)
for eps in (1e-1, 1e-2, 1e-3, 1e-4):
    lo, hi = one_sort(pi, pj, eps)
    rows.append(dict(eps=eps, exact_hi_over_2epsTV=hi / (2 * eps * T), exact_lo_over_2epsTV=-lo / (2 * eps * T),
                     bound_over_2epsTV=bound(eps, T) / (2 * eps * T)))
OUT["first_order"] = dict(TV=T, rows=rows)
print("3.   first order (TV = %.3f):" % T)
for r in rows:
    print(f"     eps={r['eps']:.0e}: exact/(2 eps TV) = {r['exact_hi_over_2epsTV']:.6f} / "
          f"{r['exact_lo_over_2epsTV']:.6f},  bound/(2 eps TV) = {r['bound_over_2epsTV']:.6f}")
# attainment: the bound is exact iff the set {p_j > p_i} carries no p_i mass (or symmetric)
pi = np.array([0.6, 0.4, 0.0])
pj = np.array([0.3, 0.2, 0.5])               # {p_j > p_i} = {2}, p_i({2}) = 0, TV = 0.5
lo, hi, _, _ = exhaustive(pi, pj, 0.7)
OUT["attained_example"] = dict(TV=tv(pi, pj), eps=0.7, exact_lo=lo, exact_hi=hi, bound=bound(0.7, tv(pi, pj)))
print(f"     attained when the set where p_j exceeds p_i has no p_i mass: exact [{lo:.6f}, {hi:.6f}], "
      f"bound {bound(0.7, tv(pi, pj)):.6f}  (one side attains it with 0 < TV < 1)")

# ------------------------------------------------------------------ 4 potential of mean force
p = np.array([0.2, 0.1, 0.4, 0.3])
A, Bb = [0, 1], [2, 3]
eps = 0.8
d = np.zeros(4)
d[A] = -eps
d[Bb] = +eps
pmf_model = -math.log(p[A].sum() / p[Bb].sum())
w = p * np.exp(-d)
pmf_true = -math.log(w[A].sum() / w[Bb].sum())
OUT["pmf_bins"] = dict(eps=eps, change=pmf_true - pmf_model)
print(f"4.   two disjoint bins of one state, d = -+eps: change = {pmf_true - pmf_model:+.6f} = -2 eps "
      f"(2 eps = {2*eps})")

# ------------------------------------------------------------------ 5 corollary, exact
print("5.   corollary from samples: exact miss probability")


def corollary_exact(qi, qj, ni, nj, a, eps, alpha1, alpha2, wrong_variant=False):
    """Model states i, j (draws come from the MODEL laws).  Bridge interval [l, u] for
    ftilde_j - ftilde_i with t = ln(4/alpha1) (two averages, two sides); Tbar from the draws of
    state i with a one-sided Chernoff lower end at t = ln(1/alpha2)."""
    M = len(qi)
    Zi, Zj = qi.sum(), qj.sum()
    pi, pj = qi / Zi, qj / Zj
    dtrue = -math.log(Zj) + math.log(Zi)          # ftilde_j - ftilde_i
    den = math.exp(a[0]) * qi + math.exp(a[1]) * qj
    wi = math.exp(a[0]) * qi / den
    wj = math.exp(a[1]) * qj / den
    ci = compositions(ni, M)
    cj = compositions(nj, M)
    Pi = multinomial_pmf(ci, pi)
    Pj = multinomial_pmf(cj, pj)
    yij = ci @ wj / ni                            # average of w_j over the draws of i
    yji = cj @ wi / nj
    t1 = math.log(4 / alpha1)
    lo_ij, hi_ij = kl_interval(yij, ni, t1)
    lo_ji, hi_ji = kl_interval(yji, nj, t1)
    # E_i[w_j]/E_j[w_i] = e^{a_j - a_i} Z_j/Z_i ;  ftilde_j - ftilde_i = -ln(Z_j/Z_i)
    with np.errstate(divide="ignore"):
        lnZ_lo = np.log(lo_ij)[:, None] - np.log(hi_ji)[None, :] - (a[1] - a[0])
        lnZ_hi = np.log(hi_ij)[:, None] - np.log(lo_ji)[None, :] - (a[1] - a[0])
    l = -lnZ_hi
    u = -lnZ_lo
    prob = Pi[:, None] * Pj[None, :]
    E1 = (l <= dtrue) & (dtrue <= u)
    # Tbar: average over the draws of i of min(1, e^{l} q_j/q_i)
    with np.errstate(divide="ignore", invalid="ignore"):
        lr = np.where(qi > 0, qj / np.where(qi > 0, qi, 1.0), 0.0)   # only x with q_i > 0 are drawn
    end = u if wrong_variant else l
    with np.errstate(over="ignore"):
        fun = np.minimum(1.0, np.exp(end)[:, :, None] * lr[None, None, :])    # (Ci, Cj, M)
    y = np.einsum("im,ijm->ij", ci.astype(float), fun) / ni
    ylow, _ = kl_interval(y, ni, math.log(1 / alpha2))
    Tbar = 1.0 - ylow
    TVtrue = 0.5 * np.abs(pi - pj).sum()
    beta = np.log1p((math.exp(2 * eps) - 1) * Tbar)
    cmin, cmax = one_sort(pi, pj, eps)
    miss = (l - beta > dtrue + cmin) | (u + beta < dtrue + cmax)
    return dict(p_miss=float(prob[miss].sum()), p_bridge_fails=float(prob[~E1].sum()),
                p_Tbar_below_TV=float(prob[Tbar < TVtrue - 1e-12].sum()), TV=TVtrue,
                exact_change=[cmin, cmax], level=alpha1 + alpha2)


resC = []
cases = {
    "overlap_M3": (np.array([1.0, 0.6, 0.1]), np.array([0.2, 1.2, 2.0]), 20, 20, (0.0, -0.3)),
    "overlap_M3_bad_pilot": (np.array([1.0, 0.6, 0.1]), np.array([0.2, 1.2, 2.0]), 20, 20, (0.0, 2.0)),
    "weak_overlap_M3": (np.array([1.0, 0.3, 0.01]), np.array([0.02, 0.5, 2.0]), 25, 25, (0.0, -0.5)),
    "zero_density_M3": (np.array([1.0, 0.5, 0.0]), np.array([0.0, 0.7, 1.5]), 20, 20, (0.0, 0.0)),
    "unequal_n_M3": (np.array([1.0, 0.6, 0.1]), np.array([0.2, 1.2, 2.0]), 30, 8, (0.0, -0.3)),
}
worst = 0.0
for name, (qi, qj, ni, nj, a) in cases.items():
    for eps in (0.1, 0.5, 1.5):
        for (a1, a2) in ((0.05, 0.05), (0.3, 0.3), (0.6, 0.39)):
            r = corollary_exact(qi, qj, ni, nj, a, eps, a1, a2)
            r.update(case=name, eps=eps, alpha1=a1, alpha2=a2)
            resC.append(r)
            worst = max(worst, r["p_miss"] / (a1 + a2))
            assert r["p_miss"] <= a1 + a2 + 1e-12
            assert r["p_bridge_fails"] <= a1 + 1e-12
print(f"     {len(resC)} cases: P(miss) <= alpha_1 + alpha_2 in all; largest P(miss)/(alpha_1+alpha_2) = "
      f"{worst:.4f}; largest P(bridge fails)/alpha_1 = "
      f"{max(r['p_bridge_fails']/r['alpha1'] for r in resC):.4f}; "
      f"largest P(Tbar < TV) = {max(r['p_Tbar_below_TV'] for r in resC):.4f}")
# power check: the variant with the UPPER end u in the min(1, e^{.} q_j/q_i) is not covered by the argument
rw = corollary_exact(*cases["overlap_M3"][:4], cases["overlap_M3"][4], 0.5, 0.6, 0.39, wrong_variant=True)
rr = corollary_exact(*cases["overlap_M3"][:4], cases["overlap_M3"][4], 0.5, 0.6, 0.39)
print(f"     power check (upper end u used instead of l): P(Tbar < TV) = {rw['p_Tbar_below_TV']:.4f} "
      f"against {rr['p_Tbar_below_TV']:.4f} for the stated rule")
OUT["corollary"] = dict(cases=resC, worst_ratio=worst, wrong_variant=rw, stated_rule_same_case=rr)

dump_json("out/m2_checks.json", OUT)
print("-> out/m2_checks.json")
