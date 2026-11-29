"""Stage 0a (experiments/eng/phase3/stage0a): the finite-population machinery, checked on small populations where
everything can be enumerated or simulated many times."""
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "experiments", "eng", "phase3", "stage0a")))
import s0a as S  # noqa: E402

BOX = (20.0, 100.0, -20.0, 80.0)


def small_population(M=600, seed=3):
    rng = np.random.default_rng(seed)
    a = rng.normal([-80.0, 120.0], [30.0, 35.0], size=(int(0.85 * M), 2))
    b = rng.normal([60.0, 30.0], [25.0, 30.0], size=(M - len(a), 2))
    X = (np.vstack([a, b]) + 180.0) % 360.0 - 180.0
    return S.Model(np.radians(X))


def direct_variance(pi, E, cols, n_sampled):
    """N Var(ln p_hat) written out for one design: cols = density ratios of the sampled states, then of the target if
    it is not sampled; equal allocation among the first n_sampled columns."""
    pA = float(pi @ E)
    R = np.column_stack(list(cols) + [E / pA])
    s = np.zeros(R.shape[1])
    s[:n_sampled] = 1.0 / n_sampled
    m = R @ s
    O = (R.T * (pi / m)) @ R
    ev, V = np.linalg.eigh(O)
    A = (V * np.sqrt(np.clip(ev, 0, None))) @ V.T
    Th = A @ np.linalg.pinv(np.eye(len(O)) - (A * s) @ A, rcond=1e-9, hermitian=True) @ A
    t = 0 if n_sampled == len(cols) else len(cols) - 1
    return float(Th[t, t] + Th[-1, -1] - 2 * Th[t, -1])


def test_sampler_is_exact_and_candidates_agree():
    model = small_population(M=60)
    st = (50.0, 20.0, 16.0)
    rng = np.random.default_rng(1)
    n = 400000
    freq = np.bincount(model.draw(rng, st, n), minlength=model.M) / n
    p = np.exp(S.logq(model.X, st) - model.logZ(st))
    assert abs(p.sum() - 1.0) < 1e-12
    assert np.max(np.abs(freq - p) / np.sqrt(np.maximum(p * (1 - p), 1e-12) / n)) < 5.0
    cands = S.dictionary(BOX)
    LQ = S.cand_logq(model.X, BOX)
    assert LQ.shape == (model.M, len(cands)) == (60, 435)
    for j in (0, 17, 143, 144, 300, 431, 432, 433, 434):
        assert np.allclose(LQ[:, j], S.logq(model.X, cands[j]), rtol=0, atol=1e-10)


def test_batched_design_variance_matches_the_direct_formula():
    model = small_population()
    mask = S.event_mask(model.X, BOX)
    pi = np.full(model.M, 1.0 / model.M)
    E = mask.astype(float)
    LQ = S.cand_logq(model.X, BOX)[:, ::29]
    Rc = S.normalised_ratios(np.log(pi), LQ)
    one = np.ones(model.M)
    r1 = Rc[:, 3]
    v = S.design_variances(pi, E, [one, r1], Rc, True)
    u = S.design_variances(pi, E, [r1], Rc, False)
    for j in range(Rc.shape[1]):
        assert math.isclose(v[j], direct_variance(pi, E, [one, r1, Rc[:, j]], 3), rel_tol=1e-7)
        assert math.isclose(u[j], direct_variance(pi, E, [r1, Rc[:, j], one], 2), rel_tol=1e-6)


def test_greedy_on_weighted_atoms_equals_greedy_on_the_exact_population():
    model = small_population(M=300)
    mask = S.event_mask(model.X, BOX)
    pi = np.full(model.M, 1.0 / model.M)
    Rc = S.normalised_ratios(np.log(pi), S.cand_logq(model.X, BOX))
    for sampled in (True, False):
        a, va, _ = S.greedy(pi, mask.astype(float), Rc, 3, sampled, ess_min=0.0)
        b, vb = S.greedy_exact(model, mask, BOX, 3, sampled)
        assert a == b
        assert np.allclose(va, vb, rtol=1e-8)


@pytest.mark.parametrize("sampled", [True, False])
def test_variance_formula_and_delta_method_agree_with_simulation(sampled):
    model = small_population()
    mask = S.event_mask(model.X, BOX)
    p = float(mask.mean())
    # Without the target the limit is dominated by points far from every window (a stiff pair gives 2e6 here, which
    # no simulation of this size sees: those points are never drawn and the estimate is biased instead).  The check of
    # the formula therefore uses two very soft windows on the two clusters, where the limit is reached.
    w1, w2 = ((60.0, 30.0, 4.0), None) if sampled else ((60.0, 30.0, 1.0), (-80.0, 120.0, 1.0))
    states = [S.TARGET, w1] if sampled else [w1, w2]
    pi = np.full(model.M, 1.0 / model.M)
    ratio = lambda s: np.exp(S.logq(model.X, s) - model.logZ(s) + math.log(model.M))   # noqa: E731
    exact = direct_variance(pi, mask.astype(float), [ratio(s) for s in states] + ([] if sampled else [np.ones(model.M)]), 2)
    rng = np.random.default_rng(11)
    n, reps = 3000, 300
    lp, se2 = [], []
    for _ in range(reps):
        idx = np.concatenate([model.draw(rng, s, n) for s in states])
        lq = S.rows(model.X, idx, states)
        f, ok = S.fit(lq, [n, n])
        assert ok
        ph, se = S.mbar_event(lq, [n, n], f, mask[idx], 0 if sampled else None)
        lp.append(math.log(ph))
        se2.append(se * se)
    emp = float(np.var(lp)) * 2 * n
    assert abs(np.mean(lp) - math.log(p)) < 4 * math.sqrt(exact / (2 * n) / reps) + exact / (2 * n)
    assert 0.75 < emp / exact < 1.3                              # 300 repetitions: one standard error is 8 %
    assert 0.9 < float(np.mean(se2)) * 2 * n / exact < 1.1


def test_campaigns_are_valid_and_the_one_sided_test_is_tight_with_exact_inputs():
    model = small_population(M=2000, seed=5)
    mask = S.event_mask(model.X, BOX)
    p = float(mask.mean())
    envs = [S.gam(g) for g in S.GAMMAS]
    rng = np.random.default_rng(21)
    w1, w2 = (60.0, 30.0, 4.0), (-20.0, 80.0, 4.0)
    wrong = {"s": 0, "u": 0, "so": 0, "uo": 0}
    vals = {"s": [], "u": [], "so": [], "uo": []}
    reps = 60
    for _ in range(reps):
        pre = [(S.TARGET, model.draw(rng, S.TARGET, 300)), (w1, model.draw(rng, w1, 300))]
        a = S.campaign_sampled(model, rng, mask, [S.TARGET, w1], pre, 500, 1500, envs)
        b = S.campaign_unsampled(model, rng, mask, [w1, w2], 0, pre, 500, 1500, envs)
        for key, r, fld in (("s", a, "cert"), ("so", a, "oracle"), ("u", b, "cert"), ("uo", b, "oracle")):
            for g, (lam, ups) in enumerate(envs):
                wrong[key] += r[fld][g] < S.tilt(p, lam, ups) * (1 - 1e-9)
            vals[key].append(r[fld][0] / p)
        assert a["status"][0] == "certified" and b["status"][0] == "certified"
        assert 0.5 < a["mbar_p"] / p < 2.0 and 0.5 < b["mbar_umb_p"] / p < 2.0
    assert wrong["s"] == 0 and wrong["u"] == 0                     # the certificates: level 0.05, conservative
    assert wrong["so"] <= 0.15 * 2 * reps and wrong["uo"] <= 0.15 * 2 * reps
    assert 1.0 < np.median(vals["so"]) < np.median(vals["s"]) < 2.5    # the oracle is tighter; both are informative
    assert 1.0 < np.median(vals["uo"]) < np.median(vals["u"]) < 4.0
