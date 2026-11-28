"""Referee B, stage 3: independent reproduction of the L-all rare-event cells with the referee's own
implementation (ref_mbar: fit, likelihood-ratio brackets, envelopes, certificate).  Nothing of the
author's package is imported.  Protocol follows experiments/eng/phase2_mbar/multistate_certificate.py
(--lr, method L-all): models R10/R14, event 'barrier' = 1{0.45 <= x <= 0.55}, state 0 the target,
six umbrella windows, equal draws per state n = (N//7)//2*2, first half pilot, second half validation;
alpha_f = 0.02, delta = 0.03; centre and f_ref = pilot fit; declared bound
B = c * max_x U0(x) f(x) with U0 the pilot point envelope and c = 2 exp(2 max_j(-hl_j)), hl from the
likelihood-ratio intervals of the PILOT half; bets 0.9 * 2^-r / B, r = 0..15.
Seeds are the referee's own (SeedSequence([7_000_003, cell])).

    python experiments/eng/phase3/referee_b/stage3_repro.py --cell 0 --reps 25 --start 0
writes out_stage3/cell{c}_{start}.json.  Use the outer ends of the referee brackets (proved).
"""
import argparse, json, math, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R

M = 1000
CENTRES = (0.30, 0.35, 0.40, 0.44, 0.47, 0.50)
MODELS = {"R10": dict(h=10.0, kappa=1500.0), "R14": dict(h=14.0, kappa=2200.0)}
CELLS = [(m, g, N) for m in ("R10", "R14") for g in (1.0, 3.0) for N in (40000, 200000)]
ALPHA_F, DELTA = 0.02, 0.03
BETS = 0.9 * 2.0 ** -np.arange(16)


def model(name):
    p = MODELS[name]
    x = (np.arange(M) + 0.5) / M
    V = p["h"] * ((x - 0.25) * (x - 0.75) / 0.0625) ** 2 + 2.0 * x
    u = np.empty((1 + len(CENTRES), M))
    u[0] = V
    for j, c in enumerate(CENTRES, 1):
        u[j] = V + 0.5 * p["kappa"] * (x - c) ** 2
    return x, u


def intervals(u, counts, f_ref, which):
    """Outer ends (proved) of [min, max] of f_j - f_0 over the LR region, j = 1..K-1."""
    K = u.shape[0]
    fit, _ = R.mbar_fit(u, counts)
    A = np.zeros(K); B = np.zeros(K)
    for j in range(1, K):
        if "lo" in which:
            A[j] = -R.lr_bracket(u, counts, f_ref, ALPHA_F, 0, j, fit=fit, iters=40, fast=True)["outer"]
        if "hi" in which:
            B[j] = R.lr_bracket(u, counts, f_ref, ALPHA_F, j, 0, fit=fit, iters=40, fast=True)["outer"]
    return A, B


def one_rep(rng, u, f, P, lam, ups, N):
    return one_rep_multi(rng, u, f, P, [(lam, ups)], N)[0]


def one_rep_multi(rng, u, f, P, envs, N):
    """One repetition: the draws and the free-energy intervals do not depend on Gamma, so one set of
    draws serves several envelope pairs (lam, ups).  Returns one row per pair."""
    K = u.shape[0]
    n = (N // K) // 2 * 2
    Cp = np.zeros((K, M)); Cv = np.zeros((K, M))
    for j in range(K):
        d = rng.choice(M, size=n, p=P[j])
        Cp[j] = np.bincount(d[: n // 2], minlength=M); Cv[j] = np.bincount(d[n // 2:], minlength=M)
    f0, info = R.mbar_fit(u, Cp)
    s = Cp.sum(1) / Cp.sum()
    d0 = f0 - f0[0]
    # pilot: point envelope and the factor c from the pilot's own LR lower ends
    _, lU0 = R.envelopes_ref(u, s, 0, d0, d0)
    Ap, _ = intervals(u, Cp, f0, "lo")
    hl = Ap[1:] - d0[1:]
    c = 2.0 * math.exp(2.0 * max(0.0, float(np.max(-hl)))) if np.all(np.isfinite(hl)) else 8.0
    # validation: LR region with f_ref = pilot fit
    A, B = intervals(u, Cv, f0, "lohi")
    lWlo, lWhi = R.envelopes_ref(u, s, 0, A, B)
    fs = R.exact_f(u)
    truth_in = bool(np.all(A <= fs - fs[0] + 1e-12) and np.all(fs - fs[0] <= B + 1e-12))
    rows = []
    for lam, ups in envs:
        U0 = np.exp(lU0) * ups
        big = c * float(np.max(U0 * f))
        L, U = np.exp(lWlo) * lam, np.exp(lWhi) * ups
        if not np.all(np.isfinite(U)) or float(np.max(U * f)) > big:
            rows.append(dict(status="abstain", tau=None, A=A.tolist(), B=B.tolist()))
            continue
        res = R.certify_upper_ref(Cv.sum(0), f, L, U, 0.0, 1.0, big, BETS / big, DELTA)
        rows.append(dict(status=res["status"], tau=res["tau"], halfwidth_lo=float(np.max((d0 - A)[1:])),
                         truth_in_box=truth_in, fit_gmax=info["gmax"], c=c))
    return rows


def main_pair(a):
    """--pair c: cells c (Gamma = 1) and c + 2 (Gamma = 3) from the same draws, seeds of cell c."""
    c1, c3 = a.pair, a.pair + 2
    mname, g1, N = CELLS[c1]; _, g3, N3 = CELLS[c3]
    assert g1 == 1.0 and g3 == 3.0 and N3 == N
    x, u = model(mname)
    f = ((x >= 0.45) & (x <= 0.55)).astype(float)
    P = np.exp(-(u - u.min(axis=1, keepdims=True))); P /= P.sum(axis=1, keepdims=True)
    pA = float(P[0] @ f)
    envs, truths = [], []
    for g in (g1, g3):
        eps = 0.5 * math.log(g); lam, ups = math.exp(-eps), math.exp(eps)
        envs.append((lam, ups)); truths.append(ups * pA / (ups * pA + lam * (1 - pA)))
    children = np.random.SeedSequence([7_000_003, c1]).spawn(a.start + a.reps)[a.start:]
    rows = ([], []); t0 = time.time()
    for i, ch in enumerate(children):
        rr = one_rep_multi(np.random.default_rng(ch), u, f, P, envs, N)
        for q in range(2):
            rr[q]["rep"] = a.start + i; rr[q]["shared_draws_with_cell"] = (c3, c1)[q]
            rows[q].append(rr[q])
        if time.time() - t0 > 540:
            break
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_stage3")
    os.makedirs(od, exist_ok=True)
    for q, (cell, g) in enumerate(((c1, g1), (c3, g3))):
        json.dump(dict(cell=cell, model=mname, gamma=g, N=N, truth=truths[q], rows=rows[q], seed_cell=c1,
                       seconds=round(time.time() - t0, 1)), open(os.path.join(od, f"cell{cell}_{a.start}.json"), "w"), indent=0)
        taus = [r["tau"] for r in rows[q] if r["status"] == "ok"]
        print(mname, g, N, len(rows[q]), "median ratio", np.median(taus) / truths[q] if taus else None,
              "wrong", sum(t < truths[q] for t in taus), "not certified", len(rows[q]) - len(taus), round(time.time() - t0), "s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", type=int, default=None); ap.add_argument("--reps", type=int, default=25)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--pair", type=int, default=None)
    a = ap.parse_args()
    if a.pair is not None:
        return main_pair(a)
    mname, gamma, N = CELLS[a.cell]
    x, u = model(mname)
    f = ((x >= 0.45) & (x <= 0.55)).astype(float)
    P = np.exp(-(u - u.min(axis=1, keepdims=True))); P /= P.sum(axis=1, keepdims=True)
    eps = 0.5 * math.log(gamma); lam, ups = math.exp(-eps), math.exp(eps)
    pA = float(P[0] @ f)
    truth = ups * pA / (ups * pA + lam * (1 - pA))
    children = np.random.SeedSequence([7_000_003, a.cell]).spawn(a.start + a.reps)[a.start:]
    rows = []; t0 = time.time()
    for i, ch in enumerate(children):
        rows.append(one_rep(np.random.default_rng(ch), u, f, P, lam, ups, N))
        rows[-1]["rep"] = a.start + i
        if time.time() - t0 > 540:
            break
    od = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_stage3")
    os.makedirs(od, exist_ok=True)
    json.dump(dict(cell=a.cell, model=mname, gamma=gamma, N=N, truth=truth, rows=rows,
                   seconds=round(time.time() - t0, 1)), open(os.path.join(od, f"cell{a.cell}_{a.start}.json"), "w"), indent=0)
    taus = [r["tau"] for r in rows if r["status"] == "ok"]
    print(mname, gamma, N, len(rows), "median ratio", np.median(taus) / truth if taus else None,
          "wrong", sum(t < truth for t in taus), "not certified", len(rows) - len(taus), round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
