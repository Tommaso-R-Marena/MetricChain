"""Theorem M1(c) of MBAR_INTEGRATION.md: EXACT probability that the complete procedure
returns a value below V+ (full enumeration through the law of the pooled counts; no
Monte Carlo), in a minimal implementation written from the statement (m1lib.py).

Part I   - the theorem as stated: named scenarios and a random search; the bound is
           alpha_f + delta.
Part II  - what the proof uses: variants that the argument still covers (tau_lo or the
           centre f0 taken from the validation draws) and deliberate violations of the
           hypotheses (B checked at the sampled points only, bets chosen on the validation
           draws, reference point fitted on the validation draws, proportions that are not
           those of the validation draws, duplicated draws, counts chosen from the data),
           and the rate of wrong values AMONG RETURNED values when B is too small.

Run: python -u m1_exact.py I | S | II      (named scenarios of Part I; random search of Part I;
Part II).  Each takes one to six minutes on one thread.
"""
from __future__ import annotations

import math
import sys
import time

import numpy as np

from common import (compositions, dump_json, log_sq, lr_interval_K2, mle_batch,
                    multinomial_pmf, normalise, pooled_distribution)
from m1lib import (Certificate, bridge_intervals_K2, lr_intervals, run_m1, score0, t_root, v_plus)

t00 = time.time()
OUT = {"part_I": [], "part_II": {}}
ONLY = sys.argv[1] if len(sys.argv) > 1 else "all"          # "I", "S", "II" or "all"


def true_weight(q, s, k):
    p, Z, fstar = normalise(q)
    m = (s[:, None] * p).sum(axis=0)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(m > 0, p[k] / np.where(m > 0, m, 1.0), 0.0)


def setup(q, n, k, lam, ups, f, phi=None, R=None, eta=0.0):
    q = np.asarray(q, float)
    n = np.asarray(n)
    p, Z, fstar = normalise(q)
    s = n / n.sum()
    s0 = score0(f, phi, eta, R)
    vp = v_plus(q[k], lam, ups, f, phi, R)
    return q, n, p, fstar, s, s0, vp


def scenario(name, q, n, k, lam, ups, f, *, alpha_f, delta, f0_err, ref_err=None, tau_lo_frac=0.5,
             B_mode="predicted", B_factor=2.0, bet_fracs=(0.9, 0.45, 0.2), phi=None, R=None, eta=0.0,
             intervals="lr", n_extra=None, verbose=True, stats=True):
    """One exact evaluation of the theorem's procedure.  The 'pilot' is the tuple
    (f0, reference point, eta, tau_lo, B, bets): any fixed value must satisfy the bound.

    B_mode "predicted": B = B_factor x sup_x U(x)(s0 - tau_lo)_+ with U computed from the intervals
    that the EXPECTED counts would give (a quantity that a pilot can predict; the note uses
    "twice the inflation that the pilot's own intervals predict").  "true": B_factor x the
    supremum with the true weights."""
    q, n, p, fstar, s, s0, vp = setup(q, n, k, lam, ups, f, phi, R, eta)
    K, M = q.shape
    f0 = fstar + np.asarray(f0_err, float)
    fref = f0 if ref_err is None else fstar + np.asarray(ref_err, float)
    Wk = true_weight(q, s, k)
    tau_lo = tau_lo_frac * vp
    tau_hi = float(np.max(s0))
    truth = (fstar - f0) - (fstar - f0)[k]
    counts, prob = pooled_distribution(p, n)
    if n_extra is None:
        c_region, s_region, n_region = counts, s, n
        c_prod = counts
    else:
        # sub-mixture: the product uses the draws counted in n, the region also those in n_extra
        ne = np.asarray(n_extra)
        ce, pe = pooled_distribution(p, ne)
        c_prod = np.repeat(counts, len(ce), axis=0)
        c_region = c_prod + np.tile(ce, (len(counts), 1))
        prob = np.repeat(prob, len(ce)) * np.tile(pe, len(counts))
        n_region = n + ne
        s_region = n_region / n_region.sum()
    if intervals == "lr":
        a, b = lr_intervals(c_region, q, s_region, fref, f0, alpha_f, k)
    elif intervals == "oracle":
        a = np.tile(truth, (len(prob), 1))
        b = a.copy()
    else:
        raise ValueError(intervals)
    B_true = float(np.max(ups * Wk * np.maximum(s0 - tau_lo, 0)))
    if B_mode == "true" or intervals == "oracle":
        B = B_factor * B_true
    else:
        c_exp = (n_region[:, None] * p).sum(axis=0)[None, :]            # expected pooled counts
        a_e, b_e = lr_intervals(c_exp, q, s_region, fref, f0, alpha_f, k)
        cert_e = Certificate(q, s, k, f0, lam, ups, s0, a_e, b_e)
        B = B_factor * float(cert_e.sup_product(tau_lo)[0])
        if not np.isfinite(B) or B <= 0:
            B = B_factor * B_true
    bets = np.asarray(bet_fracs) / B
    res, wrong, abst = run_m1(c_prod, prob, a, b, q=q, s_prod=s, k=k, f0=f0, lam=lam, ups=ups, s0=s0,
                              tau_lo=tau_lo, tau_hi=tau_hi, B=B, bets=bets, delta=delta, vplus=vp,
                              truth_hk=truth, stats=stats)
    level = (alpha_f if intervals != "oracle" else 0.0) + delta
    res.update(name=name, level=level, alpha_f=alpha_f, delta=delta, vplus=vp, tau_lo=tau_lo, B=B,
               B_over_true_sup=B / B_true, outcomes=len(prob), ratio=res["p_wrong"] / level)
    if verbose:
        print(f"  {name:46s} P(wrong)={res['p_wrong']:.5f} level={level:.2f} ratio={res['ratio']:.3f} | "
              f"P(int. fail)={res.get('p_intervals_fail', 0):.5f} P(abstain)={res['p_abstain']:.3f} "
              f"P(returned)={res.get('p_returned', float('nan')):.3f} "
              f"med tau_hat/V+={res.get('median_tau_hat_over_vplus') or float('nan'):.2f}", flush=True)
    assert res["p_wrong"] <= level + 1e-12, (name, res)
    # the sharper statement that the proof gives: with valid intervals the product test alone errs
    # with probability at most delta, and P(wrong) <= P(intervals fail) + delta
    assert res["p_wrong_and_intervals_hold"] <= delta + 1e-12, (name, res)
    assert res.get("floor_violations", 0) == 0
    return res


ones3 = np.ones(3)
q2 = np.array([[0.70, 0.25, 0.05], [0.125, 0.875, 1.5]])        # target (k = 0) and a window on the event
q2b = np.array([[0.70, 0.25, 0.05], [0.60, 1.38, 0.02]])        # window on the bulk, rarely on the event
fA = np.array([0.0, 0.0, 1.0])                                    # event A = {2}, p_0(A) = 0.05

# ==========================================================================
if ONLY in ("I", "all"):
    print("PART I - the theorem as stated (LR intervals and product test on the SAME validation draws)")
    S = OUT["part_I"]
    S.append(scenario("K2 window on the event, Gamma=1, 0.05+0.05", q2, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.05, delta=0.05, f0_err=[0, 0.3]))
    S.append(scenario("K2 window on the event, Gamma=1, 0.2+0.2", q2, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3]))
    S.append(scenario("K2 window on the event, Gamma=3, 0.2+0.2", q2, [40, 40], 0, ones3, 3 * ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, -0.4]))
    S.append(scenario("K2 window on the bulk, Gamma=1, 0.2+0.2", q2b, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.2], tau_lo_frac=0.9))
    S.append(scenario("K2 window on the bulk, tau_lo~V+, bet at cap", q2b, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.4, delta=0.4, f0_err=[0, 0.0], tau_lo_frac=1 - 1e-6, B_factor=1.05,
                      bet_fracs=(0.999,)))
    S.append(scenario("K2 reference point far (+2.5), centre exact", q2, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.0], ref_err=[0, 2.5]))
    S.append(scenario("K2 pilot centre far from the truth (+3)", q2, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 3.0]))
    S.append(scenario("K2 pilot centre far from the truth (-3)", q2, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, -3.0]))
    S.append(scenario("K2 common observable f = x", q2, [40, 40], 0, ones3, ones3, np.array([0.0, 0.5, 1.0]),
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.2], tau_lo_frac=0.8))
    # measured average: phi = indicator of point 1, region excludes the model value, Gamma = 3
    lam3, ups3 = ones3, 3 * ones3
    phi = np.array([0.0, 1.0, 0.0])
    R = (0.30, 0.40)
    etas = np.linspace(-3, 3, 2401)
    Tvals = [t_root(q2[0], lam3, ups3, score0(fA, phi, e, R)) for e in etas]
    eta_opt = float(etas[int(np.argmin(Tvals))])
    vp_phi = v_plus(q2[0], lam3, ups3, fA, phi, R)
    print(f"  (measured average: V+ by linear programming = {vp_phi:.6f}; min over an eta-grid of the root "
          f"T(eta) = {min(Tvals):.6f} at eta = {eta_opt:.4f})")
    OUT["measured_average_duality"] = dict(vplus_lp=vp_phi, min_T_eta_grid=min(Tvals), eta=eta_opt)
    S.append(scenario("K2 Gamma=3, measured average, best eta", q2, [40, 40], 0, lam3, ups3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3], phi=phi, R=R, eta=eta_opt, tau_lo_frac=0.7))
    S.append(scenario("K2 Gamma=3, measured average, poor eta", q2, [40, 40], 0, lam3, ups3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3], phi=phi, R=R, eta=eta_opt + 0.8, tau_lo_frac=0.7))
    qnd = np.array([[1.0, 1.0, 1e-4], [1e-4, 1.0, 1.0]])
    S.append(scenario("K2 nearly disjoint supports", qnd, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.5]))
    qz = np.array([[1.0, 1.0, 0.2], [0.0, 1.0, 1.0]])
    S.append(scenario("K2 a state with a zero density", qz, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.5]))
    S.append(scenario("K2 zero draws of the second state", q2, [60, 0], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3], tau_lo_frac=0.99, B_factor=1.01, bet_fracs=(0.99,)))
    S.append(scenario("K2 target is the second state (k = 1)", q2, [40, 40], 1, ones3, ones3,
                      np.array([1.0, 0.0, 0.0]), alpha_f=0.2, delta=0.2, f0_err=[0.4, 0.0]))
    S.append(scenario("K2 unequal counts (70, 10)", q2, [70, 10], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3], tau_lo_frac=0.9))
    S.append(scenario("K2 exact free energies (alpha_f = 0)", q2b, [40, 40], 0, ones3, ones3, fA,
                      alpha_f=0.0, delta=0.3, f0_err=[0, 0.0], tau_lo_frac=1 - 1e-6, B_factor=1.0001,
                      bet_fracs=(0.5,), intervals="oracle"))
    q3 = np.array([[0.70, 0.25, 0.05], [0.2, 0.9, 0.9], [0.02, 0.5, 2.5]])
    S.append(scenario("K3 all states pooled, LR box", q3, [12, 12, 12], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3, -0.3]))
    S.append(scenario("K3 sub-mixture {0,2}, intervals from all", q3, [9, 0, 9], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3, -0.3], n_extra=[0, 6, 0]))
    S.append(scenario("K3 third state unsampled", q3, [15, 15, 0], 0, ones3, ones3, fA,
                      alpha_f=0.2, delta=0.2, f0_err=[0, 0.3, 9.0]))

    # K = 1: the level delta is approached (W takes the values ~0 and 1/delta)
    qk1 = np.array([[0.9, 0.1]])
    f1 = np.array([0.0, 1.0])
    Nn = 12
    vp1 = 0.1
    tau_c = vp1 - 1e-10
    bet = 0.999999 / (1 - tau_c)
    delta_tight = 1.0 / ((1 + bet * tau_c) ** Nn * (1 - 1e-9))
    cnt, pr = pooled_distribution(np.array([[0.9, 0.1]]), [Nn])
    a0 = np.zeros((len(pr), 1))
    res, wrong, abst = run_m1(cnt, pr, a0, a0, q=qk1, s_prod=np.array([1.0]), k=0, f0=np.zeros(1),
                              lam=np.ones(2), ups=np.ones(2), s0=f1, tau_lo=tau_c, tau_hi=1.0,
                              B=(1 - tau_c) / 0.999999 * 0.9999999, bets=np.array([bet]), delta=delta_tight,
                              vplus=vp1)
    res.update(name="K1 single state, tau_lo -> V+, bet -> cap", level=delta_tight,
               ratio=res["p_wrong"] / delta_tight)
    print(f"  {'K1 single state, tau_lo -> V+, bet -> cap':46s} P(wrong)={res['p_wrong']:.6f} "
          f"level={delta_tight:.6f} ratio={res['ratio']:.6f}")
    assert res["p_wrong"] <= delta_tight + 1e-12
    S.append(res)

    # bridge intervals, K = 2 (per-state enumeration)
    def bridge_scenario(name, q, n, k, f, alpha_f, delta, f0_err, avec_err, tau_lo_frac=0.5, B_factor=6.0,
                        bet_fracs=(0.9, 0.45, 0.2)):
        lam = ups = np.ones(q.shape[1])
        q, n, p, fstar, s, s0, vp = setup(q, n, k, lam, ups, f)
        f0 = fstar + np.asarray(f0_err, float)
        avec = fstar + np.asarray(avec_err, float)
        c0 = compositions(int(n[0]), q.shape[1])
        c1 = compositions(int(n[1]), q.shape[1])
        P0, P1 = multinomial_pmf(c0, p[0]), multinomial_pmf(c1, p[1])
        C0 = np.repeat(c0, len(c1), axis=0)
        C1 = np.tile(c1, (len(c0), 1))
        prob = np.repeat(P0, len(c1)) * np.tile(P1, len(c0))
        a, b = bridge_intervals_K2(C0, C1, q, n, avec, f0, alpha_f, k)
        Wk = true_weight(q, s, k)
        tau_lo = tau_lo_frac * vp
        B = B_factor * float(np.max(ups * Wk * np.maximum(s0 - tau_lo, 0)))
        truth = (fstar - f0) - (fstar - f0)[k]
        res, _, _ = run_m1(C0 + C1, prob, a, b, q=q, s_prod=s, k=k, f0=f0, lam=lam, ups=ups, s0=s0,
                           tau_lo=tau_lo, tau_hi=float(np.max(s0)), B=B, bets=np.asarray(bet_fracs) / B,
                           delta=delta, vplus=vp, truth_hk=truth)
        level = alpha_f + delta
        res.update(name=name, level=level, ratio=res["p_wrong"] / level, outcomes=len(prob))
        print(f"  {name:46s} P(wrong)={res['p_wrong']:.5f} level={level:.2f} ratio={res['ratio']:.3f} | "
              f"P(int. fail)={res['p_intervals_fail']:.5f} P(abstain)={res['p_abstain']:.3f} "
              f"P(returned)={res['p_returned']:.3f}", flush=True)
        assert res["p_wrong"] <= level + 1e-12
        return res

    S.append(bridge_scenario("K2 bridge intervals, 0.2+0.2", q2, [18, 18], 0, fA, 0.2, 0.2, [0, 0.3], [0, 0.3]))
    S.append(bridge_scenario("K2 bridge intervals, bulk window, 0.45+0.45", q2b, [18, 18], 0, fA, 0.45, 0.45,
                             [0, 0.1], [0, -1.0], tau_lo_frac=0.95))

if ONLY in ("S", "all"):
    # random search
    print("PART I (continued) - random search over models, pilots and levels (K = 2, LR intervals)", flush=True)
    rng = np.random.default_rng(20261128)
    best = dict(ratio=0.0)
    top = []
    n_search = 300
    bet_opts = [(0.999,), (0.9, 0.45, 0.2), (0.5,), (0.25,), (0.7, 0.1)]
    for it in range(n_search):
        M = 3
        qq = rng.dirichlet(np.ones(M) * rng.choice([0.5, 1.0, 2.0]), size=2) + 1e-3
        qq[1] *= rng.uniform(0.3, 4.0)
        k = int(rng.integers(2))
        ff = [np.array([0.0, 0.0, 1.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.5, 1.0])][int(rng.integers(3))]
        gam = float(rng.choice([1.0, 1.0, 3.0]))
        nn = [int(rng.integers(1, 41)), int(rng.integers(1, 41))]
        af = float(rng.choice([0.01, 0.05, 0.2, 0.4]))
        de = float(rng.choice([0.05, 0.2, 0.4]))
        err = rng.normal() * rng.choice([0.05, 0.5, 2.0])
        f0e = [0.0, err] if k == 0 else [err, 0.0]
        refe = None if rng.random() < 0.5 else list(np.array(f0e) + rng.normal(size=2) * 1.0)
        r = scenario(f"random {it}", qq, nn, k, np.ones(M), gam * np.ones(M), ff, alpha_f=af, delta=de,
                     f0_err=f0e, ref_err=refe, tau_lo_frac=float(rng.choice([0.5, 0.9, 1 - 1e-6])),
                     B_mode=["predicted", "true"][int(rng.integers(2))],
                     B_factor=float(rng.choice([1.02, 1.5, 3.0])),
                     bet_fracs=bet_opts[int(rng.integers(len(bet_opts)))], verbose=False, stats=False)
        r.update(q=qq.tolist(), n=nn, k=k, f=ff.tolist(), gamma=gam, f0_err=f0e, ref_err=refe)
        top.append(r)
    top.sort(key=lambda r_: -r_["ratio"])
    best = top[0]
    print(f"  {n_search} random configurations: P(wrong) <= alpha_f + delta in all; largest ratio "
          f"{best['ratio']:.3f} (P(wrong)={best['p_wrong']:.4f}, alpha_f={best['alpha_f']}, delta={best['delta']}, "
          f"n={best['n']}, P(intervals fail)={best['p_intervals_fail']:.4f})")
    sharp = max(top, key=lambda r_: r_["p_wrong_and_intervals_hold"] / r_["delta"])
    print(f"  sharper check, P(wrong and intervals hold) <= delta: holds in all; largest ratio "
          f"{sharp['p_wrong_and_intervals_hold'] / sharp['delta']:.3f} (n={sharp['n']}, delta={sharp['delta']})")
    OUT["part_I_sharper_check_largest"] = sharp
    both = [r_ for r_ in top if min(r_["n"]) >= 10]
    print(f"  among those with at least 10 draws of each state: largest ratio {both[0]['ratio']:.3f} "
          f"(P(wrong)={both[0]['p_wrong']:.4f}, alpha_f={both[0]['alpha_f']}, delta={both[0]['delta']}, n={both[0]['n']})")
    OUT["part_I_random_search"] = dict(configurations=n_search, top5=top[:5], top_with_10_draws_each=both[:3])

# ==========================================================================
if ONLY in ("II", "all"):
    print("PART II - what the proof uses")
    P2 = OUT["part_II"]
    lam = ups = ones3
    k = 0
    q, n, p, fstar, s, s0, vp = setup(q2b, [40, 40], 0, lam, ups, fA)
    Wk = true_weight(q, s, k)
    counts, prob = pooled_distribution(p, n)
    alpha_f, delta = 0.2, 0.3
    f0 = fstar + np.array([0.0, 0.1])
    truth = (fstar - f0) - (fstar - f0)[k]
    tau_lo = (1 - 1e-6) * vp
    tau_chk = vp - 1e-10
    B_true = float(np.max(ups * Wk * np.maximum(s0 - tau_lo, 0)))
    a_lr, b_lr = lr_intervals(counts, q, s, f0, f0, alpha_f, k)
    cert = Certificate(q, s, k, f0, lam, ups, s0, a_lr, b_lr)
    c_exp = (n[:, None] * p).sum(axis=0)[None, :]
    a_e, b_e = lr_intervals(c_exp, q, s, f0, f0, alpha_f, k)
    B_pred = float(Certificate(q, s, k, f0, lam, ups, s0, a_e, b_e).sup_product(tau_lo)[0])
    B_ref = 1.05 * B_pred                                  # "what the pilot's intervals predict"
    bets_ref = np.array([0.999]) / B_ref
    base = dict(q=q, s_prod=s, k=k, f0=f0, lam=lam, ups=ups, s0=s0, tau_hi=1.0, delta=delta, vplus=vp,
                truth_hk=truth)
    fail_lr = (a_lr[:, 1] > truth[1] + 1e-12) | (b_lr[:, 1] < truth[1] - 1e-12)
    p_fail_lr = float(prob[fail_lr].sum())

    # II.1 the theorem (reference)
    res, wrong_ref, _ = run_m1(counts, prob, a_lr, b_lr, tau_lo=tau_lo, B=B_ref, bets=bets_ref, **base)
    print(f"  1. reference (theorem as stated; alpha_f = {alpha_f}, delta = {delta}): P(wrong) = {res['p_wrong']:.5f}, "
          f"P(intervals fail) = {res['p_intervals_fail']:.5f}, P(wrong and intervals hold) = "
          f"{res['p_wrong_and_intervals_hold']:.5f}, P(abstain) = {res['p_abstain']:.3f}")
    assert res["p_wrong_and_intervals_hold"] <= delta + 1e-12
    P2["1_reference"] = res

    # II.2 tau_lo taken from the validation draws (smallest tau with sup U (s0 - tau)_+ <= B): covered
    rows2 = []
    for facB in (1.3, 1.0):
        Bfix = facB * B_pred
        bets = np.array([0.999]) / Bfix
        lo_t = np.zeros(len(prob))
        hi_t = np.ones(len(prob))
        for _ in range(60):
            mid = 0.5 * (lo_t + hi_t)
            okk = (cert.U * np.maximum(s0[None, :] - mid[:, None], 0)).max(axis=1) <= Bfix
            hi_t = np.where(okk, mid, hi_t)
            lo_t = np.where(okk, lo_t, mid)
        tau_lo_data = hi_t
        w = cert.wealth(tau_chk, counts, bets)
        with np.errstate(invalid="ignore"):
            wrong = (tau_lo_data <= tau_chk) & (w >= 1 / delta)
        p_w = float(prob[wrong].sum())
        p_w_hold = float(prob[wrong & ~fail_lr].sum())
        print(f"  2. tau_lo chosen on the validation draws, B = {facB} x predicted sup and the bet fixed: P(wrong) = "
              f"{p_w:.5f}, of which with valid intervals {p_w_hold:.5f} (<= delta = {delta}); "
              f"P(tau_lo(data) < V+) = {float(prob[tau_lo_data <= tau_chk].sum()):.3f}")
        assert p_w_hold <= delta + 1e-12 and p_w <= p_fail_lr + delta + 1e-12
        rows2.append(dict(B_over_predicted=facB, p_wrong=p_w, p_wrong_and_intervals_hold=p_w_hold,
                          p_intervals_fail=p_fail_lr, delta=delta))
    P2["2_tau_lo_from_validation_draws"] = rows2

    # II.3 centre f0 fitted on the validation draws, reference point of the region fixed: covered
    lsq = log_sq(q, s)
    _, fhat = mle_batch(counts, lsq, s)
    lo, hi, _ = lr_interval_K2(counts, lsq, s, f0[1] - f0[0], alpha_f)       # region for f_1 - f_0
    d0 = fhat[:, 1] - fhat[:, 0]
    a3 = np.zeros((len(prob), 2))
    b3 = np.zeros((len(prob), 2))
    a3[:, 1], b3[:, 1] = lo - d0, hi - d0
    p_w = p_ab = p_w_hold = 0.0
    for i in range(len(prob)):               # W0 and omega depend on the outcome: one certificate each
        c_i = Certificate(q, s, k, fhat[i], lam, ups, s0, a3[i:i + 1], b3[i:i + 1])
        if c_i.sup_product(tau_lo)[0] > B_ref:
            p_ab += prob[i]
            continue
        if c_i.wealth(tau_chk, counts[i:i + 1], bets_ref)[0] >= 1 / delta:
            p_w += prob[i]
            if not fail_lr[i]:
                p_w_hold += prob[i]
    print(f"  3. centre f0 fitted on the validation draws (region reference fixed): P(wrong) = {p_w:.5f}, of which "
          f"with valid intervals {p_w_hold:.5f} (<= delta = {delta}); P(abstain) = {p_ab:.3f}")
    assert p_w_hold <= delta + 1e-12 and p_w <= p_fail_lr + delta + 1e-12
    P2["3_centre_from_validation_draws"] = dict(p_wrong=p_w, p_wrong_and_intervals_hold=p_w_hold,
                                               p_abstain=p_ab, delta=delta)

    # II.4 B checked at the sampled points only / taken from the sampled points
    #      (free energies exact, so that only the handling of B is at fault)
    rows4 = {}
    for label4, q4_, n4 in (("target state only, 30 draws", q2, [30, 0]),
                            ("target + bulk window, 20 + 20 draws", q2b, [20, 20])):
        q4, nn4, p4, fs4, s4, s04, vp4 = setup(q4_, n4, 0, lam, ups, fA)
        c4, pr4 = pooled_distribution(p4, nn4)
        W4 = true_weight(q4, s4, 0)
        tl = 0.2 * vp4
        B_small = 0.05 * float(np.max(ups * W4 * np.maximum(s04 - tl, 0)))   # a declared bound that is false
        a4 = np.zeros((len(pr4), 2))
        kw4 = dict(q=q4, s_prod=s4, k=0, f0=fs4, lam=lam, ups=ups, s0=s04, tau_hi=1.0, delta=0.05, vplus=vp4)
        res_s, _, _ = run_m1(c4, pr4, a4, a4, tau_lo=tl, B=B_small, bets=np.array([0.9]) / B_small,
                             b_check="sampled", **kw4)
        res_n, _, _ = run_m1(c4, pr4, a4, a4, tau_lo=tl, B=1.0, bets=np.array([0.9]), b_check="none", **kw4)
        res_ok, _, _ = run_m1(c4, pr4, a4, a4, tau_lo=tl, B=B_small, bets=np.array([0.9]) / B_small,
                              b_check="space", **kw4)
        print(f"  4. exact free energies, delta = 0.05, {label4}:")
        print(f"     false declared B, envelope checked at the draws only:   P(wrong) = {res_s['p_wrong']:.5f}")
        print(f"     B taken from the draws (largest sampled value):         P(wrong) = {res_n['p_wrong']:.5f}")
        print(f"     the same false B with the theorem's rule (whole space): P(wrong) = {res_ok['p_wrong']:.5f}, "
              f"P(abstain) = {res_ok['p_abstain']:.4f}")
        rows4[label4] = dict(false_B_checked_at_draws=res_s, B_from_draws=res_n,
                             false_B_whole_space_rule=res_ok, delta=0.05)
    P2["4_B_handling"] = rows4

    # II.5 the bet chosen on the validation draws (best of a grid in hindsight); one state,
    #      exact search over tiny models with delta placed at every attainable value of the wealth
    rng5 = np.random.default_rng(2)
    best5 = dict(ratio=0.0)
    for it in range(1500):
        pp5 = rng5.dirichlet(np.ones(3) * rng5.choice([0.5, 1, 2])) + 1e-3
        pp5 /= pp5.sum()
        f5 = np.array([0.0, rng5.uniform(0.1, 0.9), 1.0])
        z5 = f5 - float(pp5 @ f5)                    # z at tau = V+ (K = 1, Gamma = 1)
        N5 = int(rng5.integers(3, 25))
        c5 = compositions(N5, 3)
        P5 = multinomial_pmf(c5, pp5)
        grid5 = np.array([0.999, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.05]) / z5.max()
        lw = np.stack([c5 @ np.log(1 - g * z5) for g in grid5], axis=1)
        mx = lw.max(axis=1)
        for lw0 in np.unique(np.round(mx[mx > 1e-9], 12)):
            d5 = math.exp(-lw0) * (1 + 1e-9)
            ph = float(P5[mx >= lw0 - 1e-12].sum())
            pf = max(float(P5[lw[:, r] >= lw0 - 1e-12].sum()) for r in range(len(grid5)))
            assert pf <= d5 + 1e-12
            if ph / d5 > best5["ratio"]:
                best5 = dict(ratio=ph / d5, delta=d5, p_hindsight=ph, best_fixed_bet=pf, p=pp5.tolist(),
                             f=f5.tolist(), N=N5)
    print(f"  5. bet chosen in hindsight from a grid of 11 (one state, 1500 random models, all tie values of delta): "
          f"largest P(wrong)/delta = {best5['ratio']:.4f} (no excess found; not covered by the proof)")
    P2["5_bet_in_hindsight"] = best5

    # II.6 reference point of the region fitted on the validation draws (K = 2)
    dhat = fhat[:, 1] - fhat[:, 0]
    lo, hi, _ = lr_interval_K2(counts, lsq, s, dhat, alpha_f)
    d0 = f0[1] - f0[0]
    a6 = np.zeros((len(prob), 2))
    b6 = np.zeros((len(prob), 2))
    a6[:, 1], b6[:, 1] = lo - d0, hi - d0
    res6, _, _ = run_m1(counts, prob, a6, b6, tau_lo=tau_lo, B=B_ref, bets=bets_ref, **base)
    print(f"  6. region centred at the fitted point of the same draws (K = 2): P(intervals fail) = "
          f"{res6['p_intervals_fail']:.5f} (alpha_f = {alpha_f}; with a fixed reference {p_fail_lr:.5f}), "
          f"P(wrong) = {res6['p_wrong']:.5f}, P(abstain) = {res6['p_abstain']:.3f}")
    P2["6_same_draw_reference_K2"] = res6

    # II.7 proportions that are not those of the validation draws (exact free energies), e.g. a
    #      split that is not proportional, analysed with the proportions of the whole sample
    rows7 = []
    for n_val, s_used in (([30, 4], [0.5, 0.5]), ([4, 30], [0.5, 0.5]), ([20, 20], [0.85, 0.15]),
                          ([20, 20], [0.15, 0.85]), ([20, 20], [0.5, 0.5])):
        qv, nv, pv_, fs, sv, s0v, vpv = setup(q2, n_val, 0, lam, ups, fA)
        cv, prv = pooled_distribution(pv_, nv)
        s_used = np.array(s_used)
        Wused = true_weight(qv, s_used, 0)             # exact free energies, the proportions under test
        tlo = 0.9 * vpv
        Bv = 1.0001 * float(np.max(Wused * np.maximum(s0v - tlo, 0)))
        av = np.zeros((len(prv), 2))
        r7, _, _ = run_m1(cv, prv, av, av, q=qv, s_prod=s_used, k=0, f0=fs, lam=lam, ups=ups, s0=s0v,
                          tau_lo=tlo, tau_hi=1.0, B=Bv, bets=np.array([0.999, 0.5, 0.2]) / Bv, delta=0.05,
                          vplus=vpv, stats=False)
        rows7.append(dict(n_validation=n_val, proportions_used=s_used.tolist(), p_wrong=r7["p_wrong"], delta=0.05))
        print(f"  7. validation counts {n_val}, weights computed with proportions {s_used.tolist()}: "
              f"P(wrong) = {r7['p_wrong']:.5f}   (delta = 0.05, exact free energies)")
    P2["7_wrong_proportions"] = rows7

    # II.8 dependent draws: every draw counted twice (one state, the level-attaining example of Part I)
    qk1 = np.array([[0.9, 0.1]])
    f1 = np.array([0.0, 1.0])
    vp1, Nn = 0.1, 12
    tau_c = vp1 - 1e-10
    bet = 0.999999 / (1 - tau_c)
    d8 = 1.0 / ((1 + bet * tau_c) ** Nn * (1 - 1e-9))
    kw8 = dict(q=qk1, s_prod=np.array([1.0]), k=0, f0=np.zeros(1), lam=np.ones(2), ups=np.ones(2), s0=f1,
               tau_lo=tau_c, tau_hi=1.0, B=(1 - tau_c) / 0.999999 * 0.9999999, bets=np.array([bet]), delta=d8,
               vplus=vp1, stats=False)
    c12, p12 = pooled_distribution(qk1, [Nn])
    c6, p6 = pooled_distribution(qk1, [Nn // 2])
    r8a, _, _ = run_m1(c12, p12, np.zeros((len(p12), 1)), np.zeros((len(p12), 1)), **kw8)
    r8b, _, _ = run_m1(2 * c6, p6, np.zeros((len(p6), 1)), np.zeros((len(p6), 1)), **kw8)
    print(f"  8. one state, delta = {d8:.4f}: 12 independent draws P(wrong) = {r8a['p_wrong']:.4f}; 6 draws each "
          f"counted twice P(wrong) = {r8b['p_wrong']:.4f} (= sqrt(delta) = {math.sqrt(d8):.4f})")
    P2["8_duplicated_draws"] = dict(independent=r8a["p_wrong"], duplicated=r8b["p_wrong"], delta=d8)

    # II.9 wrong values among RETURNED values, as a function of the declared B.  Model with the window
    #      on the event (there the envelope on the event moves with the intervals), B relative to
    #      the supremum for the TRUE weights: with B at that supremum the run abstains whenever the
    #      intervals are comfortably valid and returns a value mostly when they have failed.
    q9, n9, p9, fs9, s9, s09, vp9 = setup(q2, [40, 40], 0, lam, ups, fA)
    W9 = true_weight(q9, s9, 0)
    c9, pr9 = pooled_distribution(p9, n9)
    a_f9, d_9 = 0.05, 0.05
    f09 = fs9 + np.array([0.0, 0.3])
    truth9 = (fs9 - f09) - (fs9 - f09)[0]
    tl9 = 0.5 * vp9
    Bt9 = float(np.max(W9 * np.maximum(s09 - tl9, 0)))
    a9, b9 = lr_intervals(c9, q9, s9, f09, f09, a_f9, 0)
    rows9 = []
    for fac in (4.0, 2.0, 1.2, 1.0001, 0.7, 0.4, 0.2):
        r9, _, _ = run_m1(c9, pr9, a9, b9, q=q9, s_prod=s9, k=0, f0=f09, lam=lam, ups=ups, s0=s09, tau_lo=tl9,
                          tau_hi=1.0, B=fac * Bt9, bets=np.array([0.9, 0.45, 0.2]) / (fac * Bt9), delta=d_9,
                          vplus=vp9, truth_hk=truth9)
        cond = r9["p_wrong"] / r9["p_returned"] if r9["p_returned"] > 0 else float("nan")
        rows9.append(dict(B_over_true_sup=fac, p_wrong=r9["p_wrong"], p_returned=r9["p_returned"],
                          p_abstain=r9["p_abstain"], p_intervals_fail=r9["p_intervals_fail"],
                          wrong_among_returned=cond))
        print(f"  9. B = {fac:6.4f} x true sup: P(wrong) = {r9['p_wrong']:.3e}, P(a value is returned) = "
              f"{r9['p_returned']:.3e}, wrong among returned = {cond:.3f}   (alpha_f + delta = {a_f9 + d_9})")
    P2["9_conditional_on_returning"] = rows9

    # II.9b the same question on two points, where the abstention rule can be made to coincide with
    #       "an event draw was observed": target p_0 = (0.9, 0.1), window p_1 = (0.85, 0.15),
    #       20 + 20 draws, pilot exact.  With no draw in the event the likelihood-ratio interval sits
    #       higher, the envelope on the event is smaller, and a B placed between the two values makes
    #       the run return a value exactly when no event draw was seen.
    qb = np.array([[0.9, 0.1], [0.85, 0.15]])
    lam2 = ups2 = np.ones(2)
    fb2 = np.array([0.0, 1.0])
    qb_, nb, pb, fsb, sb, s0b, vpb = setup(qb, [20, 20], 0, lam2, ups2, fb2)
    cb, prb = pooled_distribution(pb, nb)
    afb, deb = 0.2, 0.2
    tlb = (1 - 1e-6) * vpb
    ab_, bb_ = lr_intervals(cb, qb_, sb, fsb, fsb, afb, 0)
    certb = Certificate(qb_, sb, 0, fsb, lam2, ups2, s0b, ab_, bb_)
    supb = certb.sup_product(tlb)
    sup0 = float(supb[cb[:, 1] == 0][0])
    sup1 = float(supb[cb[:, 1] == 1][0])
    Bb = math.sqrt(sup0 * sup1)
    r9b, wrong9b, abst9b = run_m1(cb, prb, ab_, bb_, q=qb_, s_prod=sb, k=0, f0=fsb, lam=lam2, ups=ups2, s0=s0b,
                                  tau_lo=tlb, tau_hi=1.0, B=Bb, bets=np.array([0.999]) / Bb, delta=deb, vplus=vpb,
                                  truth_hk=np.zeros(2))
    cond9b = r9b["p_wrong"] / r9b["p_returned"]
    print(f"  9b. two points, B between the envelope's supremum with 0 and with 1 event draws "
          f"({sup0:.4f}, {sup1:.4f}): P(wrong) = {r9b['p_wrong']:.5f} <= alpha_f + delta = {afb + deb}; "
          f"P(a value is returned) = {r9b['p_returned']:.5f}; wrong among returned = {cond9b:.3f}; "
          f"P(intervals fail) = {r9b['p_intervals_fail']:.5f}")
    assert r9b["p_wrong"] <= afb + deb + 1e-12
    P2["9b_all_returned_values_wrong"] = dict(r9b, wrong_among_returned=cond9b, B=Bb,
                                             sup_with_0_event_draws=sup0, sup_with_1_event_draw=sup1,
                                             returned_iff_no_event_draw=bool(np.all(abst9b == (cb[:, 1] > 0))))

    # II.10 counts chosen from the data.  Two points {bulk, A}; target p_0(A) = tau, window p_1(A) = om.
    # Stage 1: N0 draws of the target.  Stage 2: N1 more draws, of the target (design a) or of the
    # window (design b), the choice being a function of the number of stage-1 draws in A.  The
    # analysis is the theorem's with the realised proportions, exact free energies, one bet and a
    # valid B for each design.  delta is placed just above every attainable value of 1/wealth.
    from scipy.stats import binom

    def two_stage(tau, om, N0, N1, fa, fb):
        N = N0 + N1
        la = fa / (1 - tau)
        ga_c, ga_A = 1 + la * tau, 1 - la * (1 - tau)
        s0_, s1_ = N0 / N, N1 / N
        mA = s0_ * tau + s1_ * om
        WA, Wc = tau / mA, (1 - tau) / (1 - mA)
        lb = fb / ((1 - tau) * WA)
        gb_c, gb_A = 1 + lb * tau * Wc, 1 - lb * (1 - tau) * WA
        k1 = np.arange(N0 + 1)
        P1 = binom.pmf(k1, N0, tau)
        k2 = np.arange(N1 + 1)
        Pa2, Pb2 = binom.pmf(k2, N1, tau), binom.pmf(k2, N1, om)
        nA = k1[:, None] + k2[None, :]
        lwa = (N - nA) * math.log(ga_c) + nA * math.log(ga_A)
        lwb = (N - nA) * math.log(gb_c) + nA * math.log(gb_A)
        out = dict(ratio=0.0)
        cands = np.unique(np.concatenate([lwa.ravel(), lwb.ravel()]))
        for lw0 in cands[cands > 1e-9]:
            d_ = math.exp(-lw0) * (1 + 1e-9)
            ca = (lwa >= lw0 - 1e-12) @ Pa2
            cb = (lwb >= lw0 - 1e-12) @ Pb2
            pa, pb, pad = float(P1 @ ca), float(P1 @ cb), float(P1 @ np.maximum(ca, cb))
            assert pa <= d_ + 1e-12 and pb <= d_ + 1e-12
            if pad / d_ > out["ratio"]:
                out = dict(ratio=pad / d_, delta=d_, p_wrong_adaptive=pad, fixed_all_target=pa,
                           fixed_target_then_window=pb,
                           rule_window_if_stage1_event_draws_in=[int(i) for i in k1[cb > ca]])
        return out

    rng10 = np.random.default_rng(1)
    best10 = dict(ratio=0.0)
    for it in range(6000):
        tau_ = float(rng10.uniform(0.02, 0.6))
        om_ = float(rng10.uniform(0.01, 0.95))
        N0, N1 = int(rng10.integers(1, 10)), int(rng10.integers(1, 12))
        fa = float(rng10.choice([0.999, 0.9, 0.7, 0.5, 0.3]))
        fb = float(rng10.choice([0.999, 0.9, 0.7, 0.5, 0.3]))
        r10 = two_stage(tau_, om_, N0, N1, fa, fb)
        if 0.01 < r10.get("delta", 0) and r10["ratio"] > best10["ratio"]:
            best10 = dict(r10, tau=tau_, omega=om_, N0=N0, N1=N1, bet_fraction_target=fa, bet_fraction_pooled=fb)
    # cross-check of the best instance with the generic implementation (Certificate, M = 2 points)
    tau_, om_, N0, N1 = best10["tau"], best10["omega"], best10["N0"], best10["N1"]
    qq = np.array([[1 - tau_, tau_], [1 - om_, om_]])
    fA2 = np.array([0.0, 1.0])
    c1 = compositions(N0, 2)
    P1 = multinomial_pmf(c1, qq[0])
    conds = []
    for state2, frac in ((0, best10["bet_fraction_target"]), (1, best10["bet_fraction_pooled"])):
        ntot = np.array([N0 + N1, 0]) if state2 == 0 else np.array([N0, N1])
        ss = ntot / ntot.sum()
        Wk2 = true_weight(qq, ss, 0)
        Bd = float(np.max(Wk2 * np.maximum(fA2 - tau_, 0)))               # limit tau_lo -> V+
        c2 = compositions(N1, 2)
        P2_ = multinomial_pmf(c2, qq[state2])
        call = (c1[:, None, :] + c2[None, :, :]).reshape(-1, 2)
        certd = Certificate(qq, ss, 0, -np.log(qq.sum(axis=1)), np.ones(2), np.ones(2), fA2,
                            np.zeros((len(call), 2)), np.zeros((len(call), 2)))
        wd = certd.wealth(tau_ - 1e-12, call, np.array([frac / Bd])).reshape(len(c1), len(c2))
        conds.append((wd >= 1 / best10["delta"]) @ P2_)
    conds = np.array(conds)
    check = float(P1 @ conds.max(axis=0))
    best10["cross_check_generic_implementation"] = check
    print(f"  10. counts chosen from the data (two stages, exact free energies), 6000 random designs with "
          f"delta > 0.01:\n      largest P(wrong) = {best10['p_wrong_adaptive']:.5f} at delta = {best10['delta']:.5f} "
          f"(ratio {best10['ratio']:.3f}); fixed designs: {best10['fixed_all_target']:.5f} (all target), "
          f"{best10['fixed_target_then_window']:.5f} (target then window)\n      p_0(A) = {tau_:.4f}, p_1(A) = {om_:.4f}, "
          f"N0 = {N0}, N1 = {N1}; rule: take the window in stage 2 iff the number of stage-1 draws in A is in "
          f"{best10['rule_window_if_stage1_event_draws_in']}; generic implementation gives {check:.5f}")
    assert abs(check - best10["p_wrong_adaptive"]) < 1e-9
    P2["10_adaptive_counts"] = best10

    # II.11 everything chosen on the validation draws: reference point and centre fitted on them,
    #       B set from their own envelope (so the run never abstains), one bet at 0.999/B
    a11 = np.zeros((len(prob), 2))
    b11 = np.zeros((len(prob), 2))
    lo, hi, _ = lr_interval_K2(counts, lsq, s, dhat, alpha_f)            # reference = fitted point
    a11[:, 1], b11[:, 1] = lo - dhat, hi - dhat                           # centre = fitted point
    p_w = 0.0
    for i in range(len(prob)):
        c_i = Certificate(q, s, k, fhat[i], lam, ups, s0, a11[i:i + 1], b11[i:i + 1])
        B_i = 1.0000001 * c_i.sup_product(tau_lo)[0]
        if not np.isfinite(B_i) or B_i <= 0:
            continue
        if c_i.wealth(tau_chk, counts[i:i + 1], np.array([0.999 / B_i]))[0] >= 1 / delta:
            p_w += prob[i]
    print(f"  11. reference, centre and B all taken from the validation draws (K = 2): P(wrong) = {p_w:.5f}   "
          f"(alpha_f + delta = {alpha_f + delta}; reference run of II.1: {P2['1_reference']['p_wrong']:.5f})")
    P2["11_everything_from_validation_draws"] = dict(p_wrong=p_w, level=alpha_f + delta)

OUT["seconds"] = time.time() - t00
suffix = "" if ONLY == "all" else f"_part{ONLY}"
dump_json(f"out/m1_exact{suffix}.json", OUT)
print(f"done in {OUT['seconds']:.0f} s -> out/m1_exact{suffix}.json")
