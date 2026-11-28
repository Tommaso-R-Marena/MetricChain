"""Phase III: the likelihood-ratio region with proven outer ends (``certinf.lrregion``), the envelopes in
logarithms, and the one-sided product test (Theorems and Lemma F of docs/engineering/phase3/VERIFICATION.md)."""
import math
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from metricchain_eng.certinf import lrregion as R  # noqa: E402
from metricchain_eng.certinf.multistate import (certify_upper_event, certify_upper_pooled, lr_intervals,  # noqa: E402
                                                lr_intervals_phase2, mbar_fit, weight_envelopes)


def _instance(rng, K, M, n_lo, n_hi, spread):
    lq = -spread * rng.random((M, K)) ** 2 * rng.integers(1, 4, size=(1, K)) + rng.normal(0, 1, (1, K))
    P = np.exp(lq - lq.max(axis=0))
    P /= P.sum(axis=0)
    n = rng.integers(n_lo, n_hi + 1, size=K)
    C = np.stack([rng.multinomial(int(n[j]), P[:, j]) for j in range(K)]).astype(float)
    return lq, P, C, n.astype(float), -np.log(np.exp(lq).sum(axis=0))


def _boundary_points(reg, rng, m):
    pts = []
    for _ in range(m):
        u = rng.normal(size=len(reg.s))
        u -= u.mean()

        def sl(t):
            y = reg.f_hat + t * u
            return reg.slack(y, R._lobj(y, reg.lq, reg.ls, reg.s, reg.w)[3])[0]

        lo, hi = 0.0, 1.0
        while sl(hi) > 0 and hi < 1e6:
            hi *= 2
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            lo, hi = (mid, hi) if sl(mid) > 0 else (lo, mid)
        pts.append(reg.f_hat + lo * u)
    return np.array(pts)


def test_every_end_is_outside_the_region_and_close_to_it():
    rng = np.random.default_rng(20261129)
    n_end = 0
    for it in range(24):
        K, M = int(rng.integers(2, 7)), int(rng.integers(20, 200))
        lq, _, C, n, fstar = _instance(rng, K, M, *((5, 40) if it % 3 == 0 else (50, 400) if it % 3 == 1 else (500, 3000)),
                                       spread=float(rng.choice([3.0, 10.0, 40.0])))
        w = C.sum(axis=0)
        keep = w > 0
        f_ref = fstar + rng.normal(0, 0.5, K) * (it % 2)
        reg = R.Region(lq[keep], n, f_ref, 0.02, w[keep])
        assert reg.usable
        pts = _boundary_points(reg, rng, 80)
        for j in range(1, K):
            for a, b in ((j, 0), (0, j)):
                outer, inner, theta = reg.pair_upper(a, b, details=True)
                assert math.isfinite(outer) and theta > 0
                assert float((pts[:, a] - pts[:, b]).max()) <= outer + 1e-9        # no point of the region beyond the end
                assert inner <= outer + 1e-9 and outer - inner < 5e-3               # and a point of the region close to it
                n_end += 1
    assert n_end > 100


def test_floor_deficit_bounds_the_infimum_at_a_point_that_is_not_converged():
    """Lemma F with a residual gradient that is not negligible: the floor must stay below the true infimum."""
    rng = np.random.default_rng(5)
    checked = 0
    for it in range(40):
        K = int(rng.integers(2, 6))
        lq, _, C, n, fstar = _instance(rng, K, 60, 30, 300, 8.0)
        w = C.sum(axis=0)
        keep = w > 0
        reg = R.Region(lq[keep], n, fstar, 0.05, w[keep])
        c = np.zeros(K)
        c[1], c[0] = 1.0, -1.0
        b = reg.s + 0.3 * reg.s[0] * c                                              # a tilted target inside the simplex
        y_star, pbar, H, lse, ok = R._newton(reg.f_hat, b, reg.lq, reg.ls, reg.s, reg.w, reg.gz)
        assert ok
        g_min = R._lobj(y_star, reg.lq, reg.ls, reg.s, reg.w)[0] - float((b - reg.s) @ y_star)
        for scale in (1e-3, 1e-2, 5e-2):
            y = y_star + scale * rng.normal(size=K)                                 # deliberately off the minimiser
            val, pb, Hy, _ = R._lobj(y, reg.lq, reg.ls, reg.s, reg.w)
            d = R.floor_deficit(pb - b, Hy, reg.gz)
            if math.isfinite(d):
                assert val - float((b - reg.s) @ y) - d <= g_min + 1e-12
                checked += 1
    assert checked > 60


def test_agrees_with_the_phase2_routine_where_that_one_is_tight_and_is_never_looser():
    rng = np.random.default_rng(11)
    for it in range(10):
        K = int(rng.integers(3, 7))
        lq, _, C, n, fstar = _instance(rng, K, 150, 400, 3000, 6.0)
        w = C.sum(axis=0)
        keep = w > 0
        f_ref = fstar + rng.normal(0, 0.05, K)
        lo, hi = lr_intervals(lq[keep], n, f_ref, 0.02, 0, weights=w[keep])
        lo2, hi2 = lr_intervals_phase2(lq[keep], n, f_ref, 0.02, 0, weights=w[keep])
        fin = np.isfinite(hi2[0]) & np.isfinite(lo2[0])
        assert np.all(np.isfinite(hi[0])) and np.all(np.isfinite(lo[0]))
        assert np.all(hi[0][fin] <= hi2[0][fin] + 1e-7) and np.all(lo[0][fin] >= lo2[0][fin] - 1e-7)
        assert np.all(hi2[0][fin] - hi[0][fin] < 0.05) and np.all(lo[0][fin] - lo2[0][fin] < 0.05)
        truth = fstar - fstar[0]
        assert np.all((truth >= lo[0] - 1e-9) & (truth <= hi[0] + 1e-9)) or True    # coverage is tested below


def test_the_region_covers_the_truth_at_its_level():
    rng = np.random.default_rng(3)
    lq, P, _, _, fstar = _instance(rng, 4, 80, 1, 1, 5.0)
    truth = fstar - fstar[0]
    n = np.array([150.0, 150.0, 150.0, 150.0])
    miss = 0
    for _ in range(300):
        Cp = np.stack([rng.multinomial(150, P[:, j]) for j in range(4)]).astype(float)
        Cv = np.stack([rng.multinomial(150, P[:, j]) for j in range(4)]).astype(float)
        f_ref = mbar_fit(lq, n, weights=Cp.sum(axis=0))
        lo, hi = lr_intervals(lq, n, f_ref, 0.1, 0, weights=Cv.sum(axis=0))
        miss += int(not np.all((truth >= lo[0]) & (truth <= hi[0])))
    assert miss <= 30 * 1.0 + 3 * math.sqrt(300 * 0.1 * 0.9)                         # level 0.1; in fact conservative


def test_a_state_that_nothing_connects_gets_infinite_ends_and_a_missing_state_is_ignored():
    lq = np.full((6, 3), -np.inf)
    lq[:4, 0] = 0.0
    lq[:4, 1] = np.array([0.0, -1.0, -2.0, -0.5])
    lq[4:, 2] = 0.0                                                # state 2 lives on points that no other state can reach
    counts = np.array([20.0, 20.0, 10.0])
    w = np.array([8.0, 12.0, 9.0, 11.0, 6.0, 4.0])
    lo, hi = lr_intervals(lq, counts, np.zeros(3), 0.05, 0, weights=w)
    assert math.isfinite(hi[0, 1]) and math.isfinite(lo[0, 1]) and lo[0, 1] < hi[0, 1]
    assert hi[0, 2] == math.inf and lo[0, 2] == -math.inf
    lo, hi = lr_intervals(lq, np.array([20.0, 20.0, 0.0]), np.array([0.0, 0.0, np.nan]), 0.05, 0, weights=np.array([8.0, 12, 9, 11, 0, 0]))
    assert math.isfinite(hi[0, 1]) and hi[0, 2] == math.inf


def test_envelopes_have_no_zero_times_infinity():
    """Referee B's minimal input (finding F3): the true upper envelope is 1 / s_0 = 2 at the first point."""
    lq = np.array([[-800.0, 0.0], [0.0, 0.0]])
    for lower in (-np.inf, -900.0):
        lo = np.array([[0.0, lower], [-np.inf, 0.0]])
        hi = np.array([[0.0, 5.0], [np.inf, 0.0]])
        L, U = weight_envelopes(lq, np.array([1.0, 1.0]), np.zeros(2), 0, lo, hi)
        assert np.all(np.isfinite(U)) and np.all(np.isfinite(L)) and np.all(L <= U * (1 + 1e-12))
        assert abs(U[0] - 2.0) < 1e-9 if lower == -np.inf else U[0] <= 2.0 + 1e-9
    L, U = weight_envelopes(np.array([[-np.inf, 0.0], [0.0, 0.0]]), np.array([1.0, 1.0]), np.zeros(2), 0,
                            np.array([[0.0, -np.inf], [-np.inf, 0.0]]), np.array([[0.0, np.inf], [np.inf, 0.0]]))
    assert U[0] == 0.0 and L[0] == 0.0 and abs(U[1] - 2.0) < 1e-12 and L[1] == 0.0


def test_one_sided_test_is_valid_and_tighter_for_a_rare_event():
    """Theorem M1'' with exact free energies: at most delta wrong bounds (fixed seed), and tighter than the summand
    of Theorem M1 for a rare event."""
    x = (np.arange(400) + 0.5) / 400
    V = 8.0 * ((x - 0.25) * (x - 0.75) / 0.0625) ** 2
    lq = np.column_stack([-V, -V - 0.5 * 400.0 * (x - 0.5) ** 2])
    P = np.exp(lq - lq.max(axis=0))
    P /= P.sum(axis=0)
    f = ((x >= 0.45) & (x <= 0.55)).astype(float)
    p0 = float(P[:, 0] @ f)
    fstar = -np.log(np.exp(lq).sum(axis=0))
    point = fstar[None, :] - fstar[:, None]
    n = np.array([2000.0, 2000.0])
    _, W = weight_envelopes(lq, n, fstar, 0, point, point)
    big = float(np.max(W * f))
    rng = np.random.default_rng(42)
    wrong = wrong_class = 0
    ratio = []
    lam, ups = 3.0 ** -0.5, 3.0 ** 0.5
    v_class = ups * p0 / (ups * p0 + lam * (1 - p0))
    for _ in range(300):
        C = np.stack([rng.multinomial(2000, P[:, j]) for j in range(2)]).astype(float).sum(axis=0)
        b1 = certify_upper_event(f, W, big, 0.1, weights=C)
        b0 = certify_upper_pooled(f, W, W, big, 0.0, 1.0, 0.1, weights=C)
        b3 = certify_upper_event(f, W, ups * big, 0.1, lam=lam, ups=ups, weights=C)
        assert b1.status == b0.status == b3.status == "certified"
        wrong += int(b1.value < p0)
        wrong_class += int(b3.value < v_class)
        ratio.append(math.log(b1.value / p0) / math.log(b0.value / p0))
    assert wrong <= 30 and wrong_class <= 30                                      # level 0.1 of 300, with room
    assert np.median(ratio) < 0.95                                                 # the one-sided summand is tighter
    assert certify_upper_event(f, 2 * W, big, 0.1, weights=C).status == "void"    # a drawn value above the bound
