#!/usr/bin/env python3
"""Referee: the 'self-consistent n/g(z)' column of the table in D4(c) (Metropolis cells of the frozen protocol).

check_correlated_allocation.py iterates w <- n / g(z_w) exactly 50 times with no convergence test.  Here the
same iteration is run to convergence with the author's kernels (local_controls.setup is deterministic and
writes nothing) and the referee's formulas for z_w and the long-run forms; reported: the residual after 50
sweeps, the change of the variance between sweep 50 and the fixed point, identity D4(b) at the fixed point,
and the step sizes / holding probabilities of the 'M' chains (Addendum A, item 4).
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.path.join(HERE, "..")
sys.path.insert(0, PH)
sys.path.insert(0, os.path.join(PH, "..", "src"))
import local_controls as lc          # noqa: E402

t0 = time.time()
out = []


def lap(P, w):
    m = w @ P
    pi = w[:, None] * P / m
    L = -((pi * m) @ pi.T)
    np.fill_diagonal(L, 0.0)
    np.fill_diagonal(L, -L.sum(1))
    return L, pi


def zfun(P, w, c):
    L, pi = lap(P, w)
    v = np.zeros(len(w))
    v[:-1] = np.linalg.solve(L[:-1, :-1], c[:-1])
    return v @ pi


def var_k(P, h):
    mu = P @ h
    return np.einsum("kx,kx->k", P, (h[None, :] - mu[:, None]) ** 2)


def longrun(p, T):
    Jn = len(p)
    Pi = np.tile(p, (Jn, 1))
    Z = np.linalg.inv(np.eye(Jn) - T + Pi)
    C = np.eye(Jn) - Pi
    G = C.T @ np.diag(p) @ (2 * Z - np.eye(Jn)) @ C
    return (G + G.T) / 2


for cell in (("widths", "M", "aligned"), ("widths", "M", "reversed"), ("homogeneous", "M", "aligned"), ("bottleneck", "M", "aligned")):
    st = lc.setup(cell)
    sm, K = st["sm"], st["K"]
    P, c, n = sm["P"], sm["c"], st["n_equal"].astype(float)
    Gs = [longrun(P[k], st["kern"][k]) for k in range(K)]

    def gz(w):
        z = zfun(P, w, c)
        zc = z[None, :] - (P @ z)[:, None]
        return np.array([zc[k] @ Gs[k] @ zc[k] for k in range(K)]) / var_k(P, z)

    def Jf(w):
        z = zfun(P, w, c)
        r = w[:, None] * ((P @ z)[:, None] - z[None, :])
        return float(sum(r[k] @ Gs[k] @ r[k] / n[k] for k in range(K)))

    w = n / st["C"]
    d50 = w50 = None
    for it in range(1, 20001):
        w2 = n / gz(w)
        d = float(np.max(np.abs(np.log(w2) - np.log(w))))
        w = w2
        if it == 50:
            d50, w50 = d, w.copy()
        if d < 1e-13:
            break
    if w50 is None:                       # converged in fewer than 50 sweeps
        d50, w50 = d, w.copy()
    Vcw = float(w @ var_k(P, zfun(P, w, c)))
    row = dict(cell=list(cell), sweeps_to_1e13=it, residual_after_50_sweeps=d50, rel_change_of_variance_sweep50_to_fixed_point=Jf(w50) / Jf(w) - 1,
               identity_b_rel_error=Jf(w) / Vcw - 1, g_own_energy=np.round(st["C"], 2).tolist(), g_potential_at_fixed_point=np.round(gz(w), 2).tolist(),
               metropolis_step=[p_["w"] for p_ in st["par"]], holding_probability=[round(p_["laziness"], 4) for p_ in st["par"]],
               variance_raw_over_selfconsistent=Jf(n) / Jf(w), variance_ownenergy_over_selfconsistent=Jf(n / st["C"]) / Jf(w))
    out.append(row)
    print("%-36s sweeps %4d | residual after 50 sweeps %.1e | J(w50)/J(w*) - 1 = %.1e | identity (b): %.1e | step w %s | holding prob. %s | "
          "g(own energy) %s | g(z) %s | J(raw)/J(self-cons.) %.3f | J(own-energy weights)/J(self-cons.) %.4f"
          % (cell, it, d50, row["rel_change_of_variance_sweep50_to_fixed_point"], row["identity_b_rel_error"], row["metropolis_step"],
             row["holding_probability"], row["g_own_energy"], row["g_potential_at_fixed_point"], row["variance_raw_over_selfconsistent"],
             row["variance_ownenergy_over_selfconsistent"]))

with open(os.path.join(HERE, "cells_check_out.json"), "w") as fh:
    json.dump(out, fh, indent=1)
print("done in %.1f s" % (time.time() - t0))
