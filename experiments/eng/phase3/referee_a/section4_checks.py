"""Section 4 of MBAR_INTEGRATION.md: "the number of pooled draws that fall in the event must
exceed c ln(1/delta) times the unevenness of the density ratio on the event.  This is a
supremum, not a variance."

The note calls this a heuristic.  Two things are checked here, with exact population
quantities on a fine grid (no sampling, no free-energy uncertainty: U = L = W_k = p_k/m).

  1. A provable floor (one line, see the report): every returned value satisfies
         tau_hat - min s0  >=  B ln(1/delta) / sum_n L(x_n).
     (Checked outcome by outcome in m1_exact.py.)  Here: its population reading
         tau_hat  >~  ln(1/delta) * (1 - tau_lo) * sup_A W / N_v,
     compared with the value p_k(A) to be certified.
  2. The regime.  For a target excess kappa (certify tau = (1 + kappa) p_k(A)) the number of
     validation draws at which the EXPECTED log-wealth of the best admissible bet reaches
     ln(1/delta) is computed exactly and compared with
         N_sup = ln(1/delta) B / (kappa p_k(A))          (bet capped at 1/B: the supremum)
         N_var = 2 ln(1/delta) E_m[W^2 1_A] / (kappa p_k(A))^2   (free bet: a second moment)
     for three configurations of the kind of the note's table (Gaussian target, harmonic windows;
     the parameters are this referee's, the note does not give its own in the text).

Run: python -u section4_checks.py      (a few seconds)
"""
from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize_scalar

from common import dump_json

OUT = {}
x = np.linspace(-8.0, 14.0, 44001)           # in units of the target's standard deviation
dx = x[1] - x[0]


def gauss(mean, sd):
    return np.exp(-0.5 * ((x - mean) / sd) ** 2) / (sd * math.sqrt(2 * math.pi))


def config(window_means, sd_w=0.5):
    """Target N(0,1) and harmonic windows (Gaussian laws with the given means, sd 0.5),
    equal numbers of draws."""
    dens = [gauss(0.0, 1.0)] + [gauss(mu, sd_w) for mu in window_means]
    s = np.full(len(dens), 1.0 / len(dens))
    m = sum(si * d for si, d in zip(s, dens))
    W = dens[0] / m
    return dens[0], m, W, s


def analyse(name, window_means, lo, hi, delta=0.03):
    p0, m, W, s = config(window_means)
    A = (x > lo) & (x <= hi)
    pA = float(np.sum(p0[A]) * dx)
    mA = float(np.sum(m[A]) * dx)
    supW = float(W[A].max())
    avgW = pA / mA
    m2 = float(np.sum((m * W * W)[A]) * dx)           # E_m[W^2 1_A]
    cv2 = m2 * mA / pA ** 2                           # E_{m|A} W^2 / (E_{m|A} W)^2
    rows = []
    for kappa in (10.0, 3.0, 1.0, 0.3, 0.1, 0.03):
        tau = (1 + kappa) * pA
        tau_lo = tau                                  # the most favourable start of the bracket
        B = (1 - tau_lo) * supW
        z = W * (A.astype(float) - tau)               # z_tau = W (1_A - tau), Gamma = 1

        def growth(lam_):
            return float(np.sum(m * np.log1p(-lam_ * z)) * dx)

        r = minimize_scalar(lambda l: -growth(l), bounds=(0.0, 0.999999 / B), method="bounded",
                            options=dict(xatol=1e-12 / B))
        gmax = -r.fun
        lam_star = r.x
        N_needed = math.log(1 / delta) / gmax
        N_sup = math.log(1 / delta) * B / (kappa * pA)
        N_var = 2 * math.log(1 / delta) * m2 / (kappa * pA) ** 2
        rows.append(dict(kappa=kappa, N_needed=N_needed, pooled_draws_in_event=N_needed * mA,
                         N_sup=N_sup, N_var=N_var, bet_over_cap=lam_star * B,
                         needed_over_max_of_terms=N_needed / max(N_sup, N_var)))
    # the floor: smallest certifiable value with N_v draws is about ln(1/delta) (1-tau) sup_A W / N_v
    N_floor_for_factor2 = math.log(1 / delta) * supW / (2 * pA)
    out = dict(name=name, p_event=pA, m_event=mA, sup_W=supW, avg_W=avgW, sup_over_avg=supW / avgW,
               second_moment_ratio=cv2, rows=rows,
               draws_below_which_factor2_is_impossible=N_floor_for_factor2,
               that_many_pooled_draws_in_event=N_floor_for_factor2 * mA)
    print(f"{name}: p_0(A) = {pA:.3e}, m(A) = {mA:.3e}, sup_A W / avg_A W = {supW/avgW:.1f}, "
          f"E_m|A W^2/(E_m|A W)^2 = {cv2:.2f}")
    print("    kappa   N needed (expected log-wealth)   pooled draws in A   N_sup      N_var      "
          "best bet / cap   needed / max(N_sup, N_var)")
    for r in rows:
        print(f"   {r['kappa']:6.2f}   {r['N_needed']:12.4g}                   {r['pooled_draws_in_event']:9.1f}"
              f"        {r['N_sup']:9.3g}  {r['N_var']:9.3g}   {r['bet_over_cap']:.3f}            "
              f"{r['needed_over_max_of_terms']:.2f}")
    print(f"    floor: a certified value below 2 p_0(A) is impossible with fewer than "
          f"{N_floor_for_factor2:.3g} validation draws ({N_floor_for_factor2*mA:.1f} pooled draws in A)")
    return out


res = []
# units: the note's event x > 0.68 with p_0 = 7.7e-7 is 4.8 standard deviations
res.append(analyse("tail x > 4.8 sd, target + 5 windows (means 1..5)", [1, 2, 3, 4, 5], 4.8, np.inf))
res.append(analyse("thin slice 4.8 < x <= 4.95, the same windows", [1, 2, 3, 4, 5], 4.8, 4.95))
res.append(analyse("tail x > 4.8 sd, two more windows (means 6, 7)", [1, 2, 3, 4, 5, 6, 7], 4.8, np.inf))
OUT["configurations"] = res
dump_json("out/section4_checks.json", OUT)
print("-> out/section4_checks.json")
