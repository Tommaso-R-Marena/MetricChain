#!/usr/bin/env python
"""Stage 0a: enumeration of the population (no sampling).  The events of PROTOCOL.md were fixed from this output.

    python -I experiments/eng/phase3/stage0a/enumerate_population.py <path of the public .npz>
"""
from __future__ import annotations

import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import s0a as S  # noqa: E402
import numpy as np  # noqa: E402


def main():
    path = sys.argv[1]
    with open(path, "rb") as fh:
        print("file:", os.path.basename(path), "sha256", hashlib.sha256(fh.read()).hexdigest())
    d = np.load(path, allow_pickle=False)
    runs = [d[k].astype(np.float64) for k in ("arr_0", "arr_1", "arr_2")]
    X = np.concatenate(runs)
    deg = np.degrees(X)
    np.set_printoptions(linewidth=250)
    print("points", len(X), "distinct", len(np.unique(X, axis=0)), "dtype in the file", d["arr_0"].dtype)
    H = np.histogram2d(deg[:, 0], deg[:, 1], bins=[np.arange(-180, 181, 30)] * 2)[0].astype(int)
    print("counts; rows: phi in 30-degree bins from -180; columns: psi in 30-degree bins from -180")
    print(H)
    print("psi, phi < 0, 10-degree bins from -180:")
    print(np.histogram(deg[deg[:, 0] < 0, 1], bins=np.arange(-180, 181, 10))[0])
    print("phi, 10-degree bins from -180:")
    print(np.histogram(deg[:, 0], bins=np.arange(-180, 181, 10))[0])
    for name, box in S.EVENTS.items():
        m = S.event_mask(X, box)
        per = [float(S.event_mask(r, box).mean()) for r in runs]
        print(f"event {name}: box {box}: {int(m.sum())} points, probability {m.mean():.6e}; in the three stored runs separately: "
              + ", ".join(f"{v:.3e}" for v in per))
        for st in S.probes(box):
            print(f"    probe {st}: exact probability of the event {S.Model(X).prob(st, m):.4f}")


if __name__ == "__main__":
    main()
