#!/usr/bin/env python
"""Stage 0a: the experiment (frozen protocol: PROTOCOL.md in this directory).

    python -I experiments/eng/phase3/stage0a/exp_s0a.py --population real --data <path of the public .npz> [--workers 7]
    python -I experiments/eng/phase3/stage0a/exp_s0a.py --population surrogate --reps 6        (smoke test, not evidence)

``real``: the 750 000 stored (phi, psi) frames of the public alanine-dipeptide data set, used as an exact finite
population.  ``surrogate``: a synthetic population of the same size (a mixture written down by us), used to debug and
to time the code before the protocol was frozen, so that no draw from the real population was looked at earlier.
Per event and budget N, one repetition is: the binomial bound from N target draws; one design pilot (stage 1, N/5
draws) shared by the campaigns D1, D2, D4 (target and 1, 2, 4 windows chosen from the pilot), Dor (windows chosen
with the exact population), DU4 (four umbrellas chosen from the pilot, target not sampled); and F (target and the
three probes, no selection, its own N draws).  Output: results/s0a_<population>.json.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import s0a as S  # noqa: E402  (sets the thread variables before numpy is imported)
import numpy as np  # noqa: E402

BUDGETS = (10000, 100000)
ARMS = ("D1", "D2", "D4", "Dor", "DU4", "F")
POP = None            # the model, inherited by the forked workers
INFO = None           # per event: mask, exact probability, dictionary, design chosen with the exact population


def surrogate(M=750000, seed=7):
    """A synthetic stand-in population: wrapped normal components and a uniform background (degrees)."""
    rng = np.random.default_rng(seed)
    comps = [(-150.0, 150.0, 25.0, 20.0, 0.30), (-70.0, 145.0, 15.0, 18.0, 0.38), (-75.0, -30.0, 15.0, 20.0, 0.28),
             (55.0, 40.0, 10.0, 15.0, 0.03), (-90.0, 60.0, 60.0, 80.0, 0.0095)]
    w = np.array([c[4] for c in comps] + [0.0005])
    lab = rng.choice(len(w), size=M, p=w / w.sum())
    X = np.empty((M, 2))
    for i, (a, b, sa, sb, _) in enumerate(comps):
        sel = lab == i
        X[sel, 0] = rng.normal(a, sa, size=int(sel.sum()))
        X[sel, 1] = rng.normal(b, sb, size=int(sel.sum()))
    sel = lab == len(comps)
    X[sel] = rng.uniform(-180.0, 180.0, size=(int(sel.sum()), 2))
    X = (X + 180.0) % 360.0 - 180.0
    return np.radians(X).astype(np.float32).astype(np.float64)


def load_real(path):
    """The public file: three arrays [250000, 2] of float32 radians.  Read without unpickling."""
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    d = np.load(path, allow_pickle=False)
    arrs = [d[k] for k in ("arr_0", "arr_1", "arr_2")]
    for a in arrs:
        if a.shape != (250000, 2) or a.dtype != np.float32 or not np.all(np.isfinite(a)) or float(np.abs(a).max()) > math.pi + 1e-6:
            raise SystemExit("unexpected content of the data file")
    return np.concatenate(arrs).astype(np.float64), sha


def one_rep(ei, name, N, r):
    model, info = POP, INFO[name]
    mask, box, cands, p = info["mask"], S.EVENTS[name], info["cands"], info["p"]
    rngs = [np.random.default_rng(s) for s in np.random.SeedSequence([S.SEED, 10, ei, N, r]).spawn(10)]
    envs = [S.gam(g) for g in S.GAMMAS]
    res = dict(rep=r)
    hits = int(rngs[0].binomial(N, p))
    res["cp_hits"], res["cp"] = hits, S.cp_upper(hits, N, S.DELTA_1)
    # stage 1: the design pilot, N/5 draws: the target and the three probes
    pst = [S.TARGET] + S.probes(box)
    n1 = N // 20
    pidx = [model.draw(rngs[1], s, n1) for s in pst]
    idx = np.concatenate(pidx)
    t0 = time.process_time()
    des = S.pilot_design(model, S.rows(model.X, idx, pst), [n1] * len(pst), idx, mask, box)
    res["sec_design"] = time.process_time() - t0
    if des is None or len(des["sampled"]) < max(S.K_CHOICES) or len(des["unsampled"]) < max(S.K_CHOICES) or des["k_auto"] is None:
        fb = S.fallback_design(box)
        ch_s, ch_u, k_auto, r_ref = fb, fb, 1, 0
        res["design"] = dict(fallback=True, sampled=ch_s, unsampled=ch_u, k_auto=k_auto)
    else:
        ch_s, ch_u, k_auto = des["sampled"], des["unsampled"], des["k_auto"]
        r_ref = int(np.argmax(des["p_event"][ch_u]))
        res["design"] = dict(fallback=False, sampled=ch_s, unsampled=ch_u, k_auto=k_auto, var_sampled=des["var_sampled"],
                             var_unsampled=des["var_unsampled"], ess_sampled=[float(des["ess"][j]) for j in ch_s],
                             ess_unsampled=[float(des["ess"][j]) for j in ch_u], p_hat=des["p_hat"],
                             supported=int(np.sum(des["ess"] >= S.ESS_MIN)))
    res["design"]["reference"] = r_ref
    pre = list(zip(pst, pidx))
    # stage 2: 4N/5 draws, equal allocation; a quarter of each state's draws is the certificate's pilot
    for i, k in enumerate(S.K_CHOICES):
        states = [S.TARGET] + [cands[j] for j in ch_s[:k]]
        nj = (4 * N // 5) // len(states)
        res[f"D{k}"] = S.campaign_sampled(model, rngs[2 + i], mask, states, pre, nj // 4, nj - nj // 4, envs)
    states = [S.TARGET] + [cands[j] for j in info["oracle"][:info["k_oracle"]]]
    nj = (4 * N // 5) // len(states)
    res["Dor"] = S.campaign_sampled(model, rngs[5], mask, states, pre, nj // 4, nj - nj // 4, envs)
    states = [cands[j] for j in ch_u[:max(S.K_CHOICES)]]
    nj = (4 * N // 5) // len(states)
    res["DU4"] = S.campaign_unsampled(model, rngs[6], mask, states, r_ref, pre, nj // 4, nj - nj // 4, envs)
    # the fixed design: its own N draws, half of them the certificate's pilot, no design pilot
    nj = N // len(pst)
    res["F"] = S.campaign_sampled(model, rngs[7], mask, pst, [], nj // 2, nj - nj // 2, envs)
    return res


def oracle_job(name):
    info = INFO[name]
    t0 = time.time()
    ch, vals = S.greedy_exact(POP, info["mask"], S.EVENTS[name], max(S.K_CHOICES), True)
    return name, ch, vals, time.time() - t0


def work(job):
    ei, name, N, reps = job
    t0 = time.time()
    out = [one_rep(ei, name, N, r) for r in reps]
    return ei, name, N, out, time.time() - t0


def git_head():
    try:
        root = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
        head = subprocess.run(["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=20).stdout.strip()
        dirty = subprocess.run(["git", "-C", root, "status", "--porcelain", "--untracked-files=no", "--",
                                "experiments/eng/phase3/stage0a", "src/metricchain_eng/certinf"],
                               capture_output=True, text=True, timeout=20).stdout.strip()
        return head, bool(dirty)
    except Exception:
        return None, None


def main():
    global POP, INFO
    ap = argparse.ArgumentParser()
    ap.add_argument("--population", choices=("real", "surrogate"), required=True)
    ap.add_argument("--data")
    ap.add_argument("--reps", type=int, default=300)
    ap.add_argument("--workers", type=int, default=7)
    ap.add_argument("--chunk", type=int, default=5)
    ap.add_argument("--budgets", type=int, nargs="*", default=list(BUDGETS))
    ap.add_argument("--events", nargs="*", default=list(S.EVENTS))
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    t_start = time.time()
    if a.population == "real":
        X, sha = load_real(a.data)
    else:
        X, sha = surrogate(), None
    POP = S.Model(X)
    INFO = {}
    meta_events = {}
    for name in a.events:
        mask = S.event_mask(X, S.EVENTS[name])
        INFO[name] = dict(mask=mask, p=float(mask.mean()), cands=S.dictionary(S.EVENTS[name]))
    with ProcessPoolExecutor(max_workers=min(a.workers, len(a.events))) as ex:     # designs from the exact population
        orc = {name: (ch, vals, sec) for name, ch, vals, sec in ex.map(oracle_job, a.events)}
    for name in a.events:
        box = S.EVENTS[name]
        mask, cands = INFO[name]["mask"], INFO[name]["cands"]
        ch, vals, sec = orc[name]
        k_or = S.choose_k(vals)
        INFO[name].update(oracle=ch, k_oracle=k_or)
        meta_events[name] = dict(box=box, frames=int(mask.sum()), p=float(mask.mean()), centre=S.event_centre(box),
                                 oracle_design=[cands[j] for j in ch], oracle_indices=ch, oracle_variances=vals, k_oracle=k_or,
                                 oracle_proxies=[S.proxy(k, vals[k - 1]) for k in S.K_CHOICES if k <= len(vals)],
                                 probe_event_probabilities=[POP.prob(s, mask) for s in S.probes(box)])
        print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] event {name}: {int(mask.sum())} frames, p = {mask.mean():.4e}; design from the exact "
              f"population {[cands[j] for j in ch]} variances {['%.4g' % v for v in vals]} -> {k_or} window(s) "
              f"({sec:.0f} s)", file=sys.stderr, flush=True)
    jobs = []
    for N in sorted(a.budgets, reverse=True):
        for ei, name in enumerate(S.EVENTS):
            if name in a.events:
                for c0 in range(0, a.reps, a.chunk):
                    jobs.append((ei, name, N, list(range(c0, min(c0 + a.chunk, a.reps)))))
    got = {}
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(work, j) for j in jobs]
        for fu in as_completed(futs):
            ei, name, N, out, sec = fu.result()
            got.setdefault((name, N), []).extend(out)
            done += 1
            if done % max(1, len(jobs) // 40) == 0 or done == len(jobs):
                print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] {done}/{len(jobs)} chunks; last: {name} N={N} {sec:.0f} s for {len(out)} repetitions",
                      file=sys.stderr, flush=True)
    head, dirty = git_head()
    cells = []
    for (name, N), rows_ in sorted(got.items()):
        cells.append(dict(event=name, N=N, p=INFO[name]["p"], reps=sorted(rows_, key=lambda q: q["rep"])))
    res = dict(population=a.population, sha256=sha, M=int(POP.M), seed=S.SEED, commit=head, dirty=dirty,
               levels=dict(alpha_f=S.ALPHA_F, delta_p=S.DELTA_P, total=S.DELTA_1), gammas=S.GAMMAS, kappas=S.KAPPAS,
               grid=S.GRID, ess_min=S.ESS_MIN, k_choices=S.K_CHOICES, arms=ARMS, events=meta_events,
               reps=a.reps, budgets=sorted(a.budgets), seconds=time.time() - t_start, cells=cells)
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    fn = os.path.join(HERE, "results", f"s0a_{a.population}{a.tag}.json")
    with open(fn, "w") as fh:
        json.dump(res, fh)
    print(f"[{time.strftime('%H:%M:%S', time.gmtime())}] written {os.path.basename(fn)}; total {time.time() - t_start:.0f} s", file=sys.stderr, flush=True)


if __name__ == "__main__":
    main()
