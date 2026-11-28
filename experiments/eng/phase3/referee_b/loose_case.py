"""Referee B: why the author's lr_intervals is loose on a benign instance (diff_test seed 2, it 4:
K = 7 states on 200 points, 10-35 draws per state, f_ref = exact f*, alpha = 0.02, target k = 1).
Traces the author's multiplier search (same logic as multistate.lr_intervals.top, all guards on)
and compares the multiplier it stops at with the optimal multiplier of the referee's bracket.
Run from the repository root with PYTHONPATH=src."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref_mbar as R
import diff_test as T
from metricchain_eng.certinf import multistate as A
from metricchain_eng.certinf.multistate import _label_objective, _min_tilted

rng = np.random.default_rng([2, 4])
u, counts, f_ref, k, alpha, kind = T.draw_case(rng, "plain")
nx = counts.sum(0); X = np.flatnonzero(nx > 0)
logq = (-u[:, X]).T; cnt = counts.sum(1); wts = nx[X]
lo, hi = A.lr_intervals(logq, cnt, f_ref, alpha, k, weights=wts)
act = np.flatnonzero(cnt > 0); N = cnt.sum(); s = cnt[act] / N; ls = np.log(s); lq = logq[:, act]
w = wts / wts.sum(); fr = f_ref[act]
level = _label_objective(fr, lq, ls, s, w)[0] + math.log(1 / alpha) / N
l_hat, f_hat = _min_tilted(fr, np.zeros(len(act)), lq, ls, s, w)
gap = max(level - l_hat, 1e-300); H = _label_objective(f_hat, lq, ls, s, w)[2]
kk = int(np.flatnonzero(act == k)[0]); j = 0; jj = int(np.flatnonzero(act == j)[0])
c = np.zeros(len(act)); c[jj], c[kk] = 1, -1
mu_min = float(np.max(-c[c < 0] / s[c < 0])) * (1 + 1e-9)
r = float(c[1:] @ np.linalg.solve(H[1:, 1:], c[1:])); guess = math.sqrt(r / (2 * gap))
grid = guess * np.exp(np.linspace(2.5, -2.5, 41)); grid = grid[grid > mu_min * (1 + 1e-6)]
trace = []; start = f_hat
for mu in grid:
    v, fm = _min_tilted(start, c / mu, lq, ls, s, w)
    trace.append(dict(mu=float(mu), finite=bool(math.isfinite(v)), bound=float(mu * (level - v)) if math.isfinite(v) else None))
    if not math.isfinite(v):
        break
    start = fm
b = R.lr_bracket(u, counts, f_ref, alpha, j, k)
out = dict(case="diff_test seed 2 it 4", n=cnt.tolist(), k=k, j=j, author_hi=float(hi[k, j]), ref_outer=b["outer"], ref_inner=b["inner"],
           ref_mu=b["mu"], mu_min=mu_min, guess=guess, grid_min=float(grid.min()), trace=trace)
print(json.dumps({kq: vq for kq, vq in out.items() if kq != "trace"}, indent=1))
for t in trace[-6:]:
    print(t)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_loose_case.json"), "w"), indent=1)
