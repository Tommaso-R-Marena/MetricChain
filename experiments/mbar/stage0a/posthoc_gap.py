"""Stage 0a -- POST HOC arithmetic for the recommendation (written after the registered run; not in the protocol
beyond its sentence "state how large an improvement it would need").  From the registered results at N = 1e5,
pilot-chosen windows, per cell:

  F, F_o      the factors of CERT-1 and of ORACLE against MBAR-all (as in the tables);
  needed      the share of the price of not knowing the free energies, (F - F_o), that would have to be removed
              for F <= 2.5:  1 - (2.5 - F_o) / (F - F_o);
  F_ideal     a BACK-OF-ENVELOPE estimate, not a result: the factor an ideal free-energy step might reach -- an
              exact one-sided interval at level 0.02 for the free-energy contrast, of the asymptotically smallest
              width (2.054 standard errors), computed from all N draws without a pilot half and without regret,
              added to ORACLE's excess.  The standard error is backed out of the certificate's own median
              half-width (likelihood-ratio region on the validation half; squared half-width taken as
              2 (ln 50 + K - 1) se^2).  Rough in four ways: the half-width stored is the largest over the windows;
              the regret is replaced by its expectation; ORACLE runs at level 0.05, not 0.03; allowances are
              added in the exponent.

    python posthoc_gap.py   ->  results/posthoc_gap.json
"""
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def num(x):
    return math.inf if x == "inf" else (float("nan") if x is None else float(x))


out = []
N = 100_000
for key in ("B", "L", "X"):
    d = json.load(open(os.path.join(RES, "registered_pilot_%s_%d.json" % (key, N))))
    p, rows = d["meta"]["p"][key], d["rows"]
    for m in (1, 2, 4):
        g = lambda f, i: np.array([num(r["designs"][str(m)][f][i]) for r in rows])     # noqa: E731
        Ec, Eo, Em = (math.log(np.median(v) / p) for v in (g("cert_one", 0), g("oracle", 0), g("mbar_all", 2)))
        hw = float(np.median([num(r["designs"][str(m)]["half_width"]) for r in rows]))
        K = m + 1
        F, Fo = Ec / Em, Eo / Em
        se_val = hw / math.sqrt(2.0 * (math.log(50.0) + K - 1))
        ideal = 2.054 * se_val * math.sqrt(0.4)                 # all N draws on the design instead of the validation half
        row = dict(event=key, windows=m, F=F, F_oracle=Fo, needed_share=1.0 - (2.5 - Fo) / (F - Fo), median_half_width=hw,
                   F_ideal_rough=Fo + ideal / Em)
        out.append(row)
        print("%s, %d windows: F %.2f, F of ORACLE %.2f, share of the free-energy price to remove %.0f %%, median half-width %.3f, rough ideal F %.2f" % (
            key, m, F, Fo, 100 * row["needed_share"], hw, row["F_ideal_rough"]))
print("share to remove: %.0f %% to %.0f %%;  rough ideal F: %.2f to %.2f;  cells with rough ideal F <= 2.5: %d of %d" % (
    100 * min(r["needed_share"] for r in out), 100 * max(r["needed_share"] for r in out), min(r["F_ideal_rough"] for r in out),
    max(r["F_ideal_rough"] for r in out), sum(r["F_ideal_rough"] <= 2.5 for r in out), len(out)))
with open(os.path.join(RES, "posthoc_gap.json"), "w") as fh:
    json.dump(dict(note="POST HOC; see the docstring of posthoc_gap.py", cells=out), fh, indent=1)
