#!/usr/bin/env python3
"""Referee: the POST HOC variant `certify(..., mass=True)` (summand W 1_A - tau) that was added to
rare_event.py at 21:16 UTC, after the referee had read the file.  Its docstring cites a 'Proposition E5 of
MATHEMATICS_PHASE3.md' that the note does not contain; the referee's paper check (same proof as Theorem M1,
because sum_n E[W_k - 1](x_n) = 0) is in REVIEW_P3_raw.md.  Here:
 1. cross-check against an independent K = 2 implementation (the referee's my_certify with the summand changed);
 2. Monte Carlo failure frequency, default parameters and the aggressive legal ones (one bet 0.999/B, B = 1.05 max_A W0).
"""
import json
import os
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "m1_validity.py")).read()
head = src.split("# ------------------------------------------------------------------ 1. cross-check")[0]
exec(compile(head, "m1_head", "exec"), globals())
old = "        lw = [nv[A] @ np.log1p(-l * U[A] * (1 - tau)) + nv[~A] @ np.log1p(l * L[~A] * tau) for l in lam]"
new = "        lw = [nv[A] @ np.log1p(-l * (U[A] - tau)) + nv[~A].sum() * np.log1p(l * tau) for l in lam]"
assert old in head
fsrc = "def my_certify(" + head.split("def my_certify(")[1]
exec(compile(fsrc.replace(old, new).replace("def my_certify(", "def my_certify_mass("), "m1_mass_fn", "exec"), globals())
rng = np.random.default_rng(2026112906)          # noqa: F811
t0 = time.time()
out = {}

assert "mass" in rev.certify.__code__.co_varnames, "the module no longer has the mass option"          # noqa: F821

# ------------------------------------------------------------------ 1. cross-check
worst, mism, both_ok, nontriv = 0.0, 0, 0, 0
for model in (MA, MC, MD, ME):                                                                          # noqa: F821
    for nps in (16, 40, 200):
        for _ in range(30):
            idx = draw(model, [nps, nps])                                                                # noqa: F821
            ra = rev.certify(model, idx, region="LR2val", mass=True)                                    # noqa: F821
            rm = my_certify_mass(model, idx)                                                             # noqa: F821
            same = (ra["status"] == rm["status"]) or (ra["status"] == "REJECT_MODEL" and rm["status"] == "REJECT") or \
                (ra["status"].startswith("ABSTAIN") and rm["status"].startswith("ABSTAIN"))
            mism += int(not same)
            if ra["status"] == "OK" and rm["status"] == "OK":
                both_ok += 1
                nontriv += int(rm["value"] < 1.0)
                worst = max(worst, abs(np.log(ra["value"]) - np.log(rm["value"])))
out["1_crosscheck_mass"] = dict(samples=360, status_mismatches=mism, both_ok=both_ok, nontrivial=nontriv, max_abs_log_difference=worst)
print("1. mass=True: author's certify vs referee's implementation on 360 samples: status mismatches %d; both OK %d (non-trivial %d); "
      "max |log value difference| %.2e" % (mism, both_ok, nontriv, worst))


# ------------------------------------------------------------------ 2. Monte Carlo
def wilson(k, n, zq=1.96):
    ph = k / n
    den = 1 + zq * zq / n
    mid = (ph + zq * zq / (2 * n)) / den
    half = zq * np.sqrt(ph * (1 - ph) / n + zq * zq / (4 * n * n)) / den
    return (mid - half, mid + half)


rows = []
for model, n, region, bf, bets, tcap in ((MA, [200, 200], "LR2val", 4.0, None, 5.0), (MC, [64, 64], "LR2val", 4.0, None, 5.0),
                                         (MD, [100, 100], "LR8all", 4.0, None, 5.0), (MB, [240, 240, 240], "LR2val", 4.0, None, 5.0),       # noqa: F821
                                         (ME, [160, 16], "LR2val", 1.05, [0.999], 8.0), (MF, [800, 16], "LR2val", 1.05, [0.999], 12.0),     # noqa: F821
                                         (MF, [800, 16], "LR8all", 1.05, [0.999], 12.0), (MF, [760, 16], "LR2val", 1.05, [0.999], 10.0)):   # noqa: F821
    t1, reps, fail, ok, nontr, ratios = time.time(), 0, 0, 0, 0, []
    while time.time() - t1 < tcap:
        r = rev.certify(model, draw(model, n), region=region, bound_factor=bf, mass=True, bets=None if bets is None else np.asarray(bets))   # noqa: F821
        reps += 1
        if r["status"] == "OK":
            ok += 1
            if r["value"] < 1.0:
                nontr += 1
                ratios.append(r["value"] / model["p_event"])
            fail += int(r["value"] < model["p_event"] * (1 - 1e-9))
    lo, hi = wilson(fail, reps)
    rows.append(dict(model=model["name"], n=n, region=region, bound_factor=bf, bets="default" if bets is None else bets, reps=reps, ok=ok,
                     nontrivial=nontr, fail=fail, rate=fail / reps, wilson95=[lo, hi], min_value_over_truth=float(min(ratios)) if ratios else None,
                     median_value_over_truth=float(np.median(ratios)) if ratios else None))
    print("2. mass=True %-55s n=%-15s %-6s bf %.2f bets %-9s: reps %4d, OK %4d, non-trivial %4d, failures %3d = %.4f [%.4f, %.4f], median value/truth %s, min %s"
          % (model["name"], n, region, bf, "default" if bets is None else bets, reps, ok, nontr, fail, fail / reps, lo, hi,
             None if not ratios else round(float(np.median(ratios)), 3), None if not ratios else round(float(min(ratios)), 3)))
out["2_mc_mass"] = rows
out["seconds"] = time.time() - t0
with open(os.path.join(HERE, "m1_mass_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
