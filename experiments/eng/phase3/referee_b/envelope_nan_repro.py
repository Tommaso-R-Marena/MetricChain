"""Referee B: minimal input on which multistate.weight_envelopes returns NaN for U although the true
upper envelope is finite (<= 1/s_k).  Run from the repository root with PYTHONPATH=src."""
import json, os
import numpy as np
from metricchain_eng.certinf.multistate import weight_envelopes

logq = np.array([[-800.0, 0.0], [0.0, 0.0]])       # two points, two states; at point 0 q_0 = e^-800 q_1
counts = np.array([1.0, 1.0]); f0 = np.zeros(2)
out = {}
for name, lo_ in (("unbounded interval", -np.inf), ("finite interval -900", -900.0), ("finite interval -50", -50.0)):
    lo = np.array([[0.0, lo_], [-np.inf, 0.0]]); hi = np.array([[0.0, np.inf], [np.inf, 0.0]])
    if np.isfinite(lo_):
        hi = np.array([[0.0, -lo_], [lo_, 0.0]])
    with np.errstate(all="ignore"):
        L, U = weight_envelopes(logq, counts, f0, 0, lo, hi)
    # exact upper envelope: q_0 / (s_0 q_0 + s_1 e^{lo} q_1), computed in log space
    s = 0.5
    lu = logq[:, 0] - np.logaddexp(np.log(s) + logq[:, 0], np.log(s) + (lo_ if np.isfinite(lo_) else -np.inf) + logq[:, 1])
    out[name] = dict(author_U=[float(v) for v in U], exact_U=[float(v) for v in np.exp(lu)], author_L=[float(v) for v in L])
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out_envelope_nan.json"), "w"), indent=1)
