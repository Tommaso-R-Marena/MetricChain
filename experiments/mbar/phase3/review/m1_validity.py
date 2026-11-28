#!/usr/bin/env python3
"""Referee check of section E0 of MATHEMATICS_PHASE3.md (Theorem M1 of the certified-inference division)
and of the author's implementation experiments/mbar/phase3/rare_event.py (certify, product_bound, GridRegion).

 1. An independent implementation of the certificate for K = 2 written from the statement of the theorem
    (1-d root finding, no code shared) is compared with the author's `certify` on the same draws.
 2. B depends on the pilot half only (the validation half is redrawn with the pilot fixed).
 3. K = 3: the author's intervals against a brute-force grid evaluation of the region.
 4. Monte Carlo frequency of "a value below the exact probability is returned" (level 0.05), both regions
    ('LR2val', 'LR8all'), default parameters, on small enumerable models of the referee's design.
 5. The same with parameters that are legal under the theorem but far less conservative (one bet 0.999/B,
    B = 1.05 max_A W0, target dominating the mixture on the event): there Markov's inequality is nearly
    tight and the failure frequency should approach delta = 0.03 without exceeding alpha_f + delta = 0.05.
The author's module is imported read-only; its global BETS is patched in memory for item 5 only.
"""
import json
import os
import sys
import time
import warnings

import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import chains as ch            # noqa: E402
import rare_event as rev       # noqa: E402

warnings.simplefilter("ignore")
rng = np.random.default_rng(2026112903)
t0 = time.time()
out = {}
MYBETS = 0.5 ** np.arange(1, 15)


def make_model(name, P, event, logZ=None):
    P = np.asarray(P, float)
    P = P / P.sum(1, keepdims=True)
    K, J = P.shape
    logZ = np.linspace(0.0, 2.0, K) if logZ is None else np.asarray(logZ, float)
    f = -logZ
    return dict(name=name, logq=np.log(P) + logZ[:, None], P=P, f=f - f[0], K=K, J=J, event=np.asarray(event, bool),
                p_event=float(P[0][np.asarray(event, bool)].sum()))


x10, x12 = np.arange(10), np.arange(12)
MA = make_model("A: K=2 J=10, uneven ratio on the event", [np.exp(-1.2 * x10), np.exp(-0.6 * np.abs(x10 - 8))], x10 >= 6)
MB = make_model("B: K=3 J=12, weak overlap", [np.exp(-1.5 * x12), np.exp(-1.5 * np.abs(x12 - 5)), np.exp(-1.5 * np.abs(x12 - 10))], x12 >= 10)
MC = make_model("C: K=2 J=4, strong overlap", [[0.7, 0.2, 0.08, 0.02], [0.1, 0.2, 0.3, 0.4]], [0, 0, 0, 1])
MD = make_model("D: K=2 J=6, two event points, ratio differs 600-fold", [[0.5, 0.3, 0.15, 0.04, 0.0099, 0.0001], [0.02, 0.03, 0.05, 0.1, 0.1, 0.7]],
                [0, 0, 0, 0, 1, 1])
ME = make_model("E: K=2 J=3, target dominates the mixture on the event", [[0.94, 0.05, 0.01], [0.3, 0.001, 0.699]], [0, 1, 0])
MF = make_model("F: as E with p = 0.01", [[0.98, 0.01, 0.01], [0.3, 0.001, 0.699]], [0, 1, 0])


def draw(model, n):
    return [rng.choice(model["J"], size=int(n[j]), p=model["P"][j]) for j in range(model["K"])]


# ------------------------------------------------------------------ own implementation, K = 2
def my_certify(model, idx, alpha_f=0.02, delta=0.03, bound_factor=4.0, bets=MYBETS):
    q, J, A = np.exp(model["logq"]), model["J"], model["event"]
    pil = np.stack([np.bincount(d[:len(d) // 2], minlength=J) for d in idx]).astype(float)
    val = np.stack([np.bincount(d[len(d) // 2:], minlength=J) for d in idx]).astype(float)

    def mbar2(cnt):
        N0, N1 = cnt.sum(1)
        nx = cnt.sum(0)
        if N0 == 0 or N1 == 0:
            return None
        h = lambda th: float(nx @ (N1 * np.exp(th) * q[1] / (N0 * q[0] + N1 * np.exp(th) * q[1]))) - N1      # noqa: E731
        if h(-60.0) >= 0 or h(60.0) <= 0:
            return None
        return brentq(h, -60.0, 60.0, xtol=1e-13)

    thp = mbar2(pil)
    if thp is None:
        return dict(status="ABSTAIN", value=1.0)
    Nv = val.sum(1)
    s = Nv / Nv.sum()
    nv = val.sum(0)
    Phi = lambda th: float(nv @ np.log(s[0] * q[0] + s[1] * np.exp(th) * q[1])) - Nv[1] * th      # noqa: E731
    level = np.log(1 / alpha_f) + Phi(thp)
    thv = mbar2(val)
    if thv is None:
        return dict(status="ABSTAIN_INFINITE", value=1.0)
    if Phi(thv) > level:
        return dict(status="REJECT", value=1.0)
    gf = lambda th: Phi(th) - level      # noqa: E731
    if gf(thv - 60.0) <= 0 or gf(thv + 60.0) <= 0:
        return dict(status="ABSTAIN_INFINITE", value=1.0)
    lo, hi = brentq(gf, thv - 60.0, thv, xtol=1e-12), brentq(gf, thv, thv + 60.0, xtol=1e-12)
    W0 = q[0] / (s[0] * q[0] + s[1] * np.exp(thp) * q[1])
    U = q[0] / (s[0] * q[0] + s[1] * np.exp(lo) * q[1])          # W_k at the end of the interval that makes it largest
    L = q[0] / (s[0] * q[0] + s[1] * np.exp(hi) * q[1])
    B = bound_factor * W0[A].max()
    if U[A].max() > B:
        return dict(status="ABSTAIN_BOUND", value=1.0, B=B)
    lam = np.asarray(bets) / B
    target = np.log(1 / delta)

    def logwealth(tau):
        lw = [nv[A] @ np.log1p(-l * U[A] * (1 - tau)) + nv[~A] @ np.log1p(l * L[~A] * tau) for l in lam]
        return logsumexp(lw) - np.log(len(lam))

    if logwealth(1.0) < target:
        return dict(status="OK", value=1.0, B=B)
    a_, b_ = -40.0, 0.0
    if logwealth(np.exp(a_)) >= target:
        return dict(status="OK", value=float(np.exp(a_)), B=B)
    for _ in range(80):
        mid = 0.5 * (a_ + b_)
        if logwealth(np.exp(mid)) >= target:
            b_ = mid
        else:
            a_ = mid
    return dict(status="OK", value=float(np.exp(b_)), B=B, lo=lo, hi=hi)


# ------------------------------------------------------------------ 1. cross-check
worst, mism, both_ok, nontriv = 0.0, 0, 0, 0
tc = time.time()
for model in (MA, MC, MD, ME):
    for nps in (16, 40, 200):
        for _ in range(40):
            idx = draw(model, [nps, nps])
            ra = rev.certify(model, idx, region="LR2val")
            rm = my_certify(model, idx)
            sa = ra["status"]
            sm = rm["status"]
            same = (sa == sm) or (sa == "REJECT_MODEL" and sm == "REJECT") or (sa.startswith("ABSTAIN") and sm.startswith("ABSTAIN"))
            mism += int(not same)
            if sa == "OK" and sm == "OK":
                both_ok += 1
                nontriv += int(rm["value"] < 1.0)
                worst = max(worst, abs(np.log(ra["value"]) - np.log(rm["value"])))
                worst = max(worst, abs(np.log(ra["B"]) - np.log(rm["B"])))
out["1_crosscheck"] = dict(samples=4 * 3 * 40, status_mismatches=mism, both_ok=both_ok, nontrivial=nontriv, max_abs_log_difference_value_or_B=worst,
                           seconds_per_pair=(time.time() - tc) / 480)
print("1. author's certify vs referee's independent K=2 implementation on 480 samples: status mismatches %d; both OK %d (non-trivial %d); "
      "max |log value_author - log value_referee| (and B): %.2e; %.1f ms per pair"
      % (mism, both_ok, nontriv, worst, 1e3 * (time.time() - tc) / 480))

# ------------------------------------------------------------------ 2. B is a function of the pilot only
Bs = set()
idx0 = draw(MA, [200, 200])
for _ in range(25):
    idx = [np.concatenate([idx0[j][:100], rng.choice(MA["J"], size=100, p=MA["P"][j])]) for j in range(2)]
    for region in ("LR2val", "LR8all"):
        r = rev.certify(MA, idx, region=region)
        if "B" in r:
            Bs.add(round(r["B"], 12))
out["2_B_depends_on_pilot_only"] = dict(distinct_values_of_B_over_25_validation_redraws=len(Bs))
print("2. pilot fixed, validation half redrawn 25 times, both regions: distinct values of B: %d (1 = fixed by the pilot)" % len(Bs))

# ------------------------------------------------------------------ 3. K = 3 intervals against brute force
disc, narrower, done3 = 0.0, 0, 0
for _ in range(6):
    idx = draw(MB, [240, 240, 240])
    pil, val = rev.split_counts(idx, MB["J"], 2)
    reg = rev.GridRegion(MB["logq"], [pil, val], 0.02)
    if reg.status != "OK":
        continue
    fp = ch.mbar_grid(MB["logq"], pil)[0]
    q = np.exp(MB["logq"])
    Nv = val.sum(1).astype(float)
    beta = Nv / Nv.sum()
    nv = val.sum(0).astype(float)

    def Phi(F):                                             # F: (..., 3)
        mix = np.einsum("...j,jx->...x", beta * np.exp(F), q)
        return np.log(mix) @ nv - F @ Nv

    level = np.log(1 / 0.02) + Phi(fp)
    iv = [reg.interval(np.array(cc, float)) for cc in ((-1, 1, 0), (-1, 0, 1))]
    if not np.all(np.isfinite(iv)):
        continue
    G = 500
    t1 = np.linspace(iv[0][0] - 0.3, iv[0][1] + 0.3, G)
    t2 = np.linspace(iv[1][0] - 0.3, iv[1][1] + 0.3, G)
    F = np.zeros((G, G, 3))
    F[:, :, 1], F[:, :, 2] = t1[:, None], t2[None, :]
    inside = Phi(F) <= level
    bf = [(t1[inside.any(1)].min(), t1[inside.any(1)].max()), (t2[inside.any(0)].min(), t2[inside.any(0)].max())]
    steps = (t1[1] - t1[0], t2[1] - t2[0])
    for j in range(2):
        disc = max(disc, abs(iv[j][0] - bf[j][0]) / steps[j], abs(iv[j][1] - bf[j][1]) / steps[j])
        narrower += int(iv[j][0] > bf[j][0] + 1e-9) + int(iv[j][1] < bf[j][1] - 1e-9)
    done3 += 1
out["3_K3_intervals_vs_bruteforce"] = dict(samples=done3, max_discrepancy_in_grid_steps=float(disc), ends_narrower_than_bruteforce=narrower)
print("3. K=3 (model B), %d samples: author's interval ends vs brute-force projection of {Phi <= level} on a 500x500 grid: "
      "max discrepancy %.2f grid steps; ends strictly inside the brute-force projection (would be invalid): %d" % (done3, disc, narrower))


# ------------------------------------------------------------------ 4./5. Monte Carlo
def mc(model, n, region, tcap, bound_factor=4.0, bets=None, reps_max=4000):
    saved = rev.BETS
    if bets is not None:
        rev.BETS = np.asarray(bets, float)
    res = dict(model=model["name"], n=list(n), region=region, bound_factor=bound_factor, bets="default" if bets is None else list(bets),
               reps=0, fail=0, nontrivial=0, notcover=0, status={})
    ratios = []
    t1 = time.time()
    try:
        while res["reps"] < reps_max and time.time() - t1 < tcap:
            r = rev.certify(model, draw(model, n), region=region, bound_factor=bound_factor)
            res["reps"] += 1
            res["status"][r["status"]] = res["status"].get(r["status"], 0) + 1
            if r.get("covers") is False:
                res["notcover"] += 1
            if r["status"] == "OK" and r["value"] < 1.0:
                res["nontrivial"] += 1
                ratios.append(r["value"] / model["p_event"])
                if r["value"] < model["p_event"] * (1 - 1e-9):
                    res["fail"] += 1
    finally:
        rev.BETS = saved
    res["median_value_over_truth"] = float(np.median(ratios)) if ratios else None
    res["min_value_over_truth"] = float(np.min(ratios)) if ratios else None
    return res


rows = []
print("4. default parameters (alpha_f = 0.02, delta = 0.03, bound_factor = 4, the author's bets); failure = OK status and value < exact probability")
for model, n in ((MA, [40, 40]), (MA, [200, 200]), (MB, [240, 240, 240]), (MC, [16, 16]), (MC, [64, 64]), (MD, [100, 100]), (ME, [160, 160]),
                 (ME, [152, 8])):
    for region in ("LR2val", "LR8all"):
        r = mc(model, n, region, tcap=3.5)
        rows.append(r)
        print("   %-55s n=%-15s %-6s reps %4d | fail %3d | non-trivial %4d | region misses truth %3d | median value/truth %s | min %s | %s"
              % (r["model"], r["n"], region, r["reps"], r["fail"], r["nontrivial"], r["notcover"],
                 None if r["median_value_over_truth"] is None else round(r["median_value_over_truth"], 2),
                 None if r["min_value_over_truth"] is None else round(r["min_value_over_truth"], 3), r["status"]))
out["4_default"] = rows

rows = []
print("5. legal but aggressive parameters: one bet 0.999/B, bound_factor 1.05")
for model, n in ((ME, [152, 8]), (ME, [160, 16]), (MF, [742, 16]), (MF, [800, 16]), (MC, [64, 64]), (MA, [200, 200])):
    for region in ("LR2val", "LR8all"):
        r = mc(model, n, region, tcap=5.0, bound_factor=1.05, bets=[0.999])
        rows.append(r)
        print("   %-55s n=%-15s %-6s reps %4d | fail %3d (%.4f) | non-trivial %4d | region misses truth %3d | min value/truth %s | %s"
              % (r["model"], r["n"], region, r["reps"], r["fail"], r["fail"] / max(r["reps"], 1), r["nontrivial"], r["notcover"],
                 None if r["min_value_over_truth"] is None else round(r["min_value_over_truth"], 3), r["status"]))
out["5_aggressive"] = rows

# the referee's own implementation, many more replicates, on the two nearly tight designs
rows = []
for model, n in ((ME, [152, 8]), (MF, [742, 16])):
    t1, reps, fail, ok = time.time(), 0, 0, 0
    while time.time() - t1 < 14.0:
        r = my_certify(model, draw(model, n), bound_factor=1.05, bets=[0.999])
        reps += 1
        ok += int(r["status"] == "OK")
        fail += int(r["status"] == "OK" and r["value"] < model["p_event"] * (1 - 1e-9))
    se = np.sqrt(max(fail, 1)) / reps
    rows.append(dict(model=model["name"], n=n, reps=reps, ok=ok, fail=fail, rate=fail / reps, se=se))
    print("5b. referee's implementation, aggressive parameters, %s n=%s: %d replicates, OK %d, failures %d: rate %.4f +- %.4f (bound: 0.05; delta alone: 0.03)"
          % (model["name"], n, reps, ok, fail, fail / reps, se))
out["5b_referee_implementation"] = rows

out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "m1_validity_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
