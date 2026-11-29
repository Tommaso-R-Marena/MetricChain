"""Stage 0a -- tables and verdicts, computed from the stored results; nothing is typed by hand.

    python make_tables_0a.py --tag registered [--out ../../../docs/mbar/stage0a/TABLES_STAGE0A.md] [--check]

Definitions (protocol, section 6): for a method in a cell, the bound of a repetition is its certified value or
limit; an unusable run (abstention, void, nothing certified below one, no estimate) counts as the trivial bound 1.
`ratio` = median over the repetitions of bound / exact probability; `wrong` = usable bounds below the exact
probability; logarithmic excess E = ln(ratio); factor F = E(certificate) / E(standard interval).
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
FACTOR = 2.5                                   # the gate of the proposal
BOOT = 2000


def num(x):
    if x == "inf":
        return math.inf
    if x == "-inf":
        return -math.inf
    return float("nan") if x is None else float(x)


def load(tag, arm, key, N):
    p = os.path.join(RES, "%s_%s_%s_%d.json" % (tag, arm, key, N))
    return json.load(open(p)) if os.path.exists(p) else None


def cert_arrays(rows, m, field):
    v = np.array([num(r["designs"][str(m)][field][0]) for r in rows])
    st = [r["designs"][str(m)][field][1] for r in rows]
    return v, np.array([s == "certified" for s in st]), st


def mbar_arrays(rows, m, field):
    lim = np.array([num(r["designs"][str(m)][field][2]) for r in rows])
    se = np.array([num(r["designs"][str(m)][field][1]) for r in rows])
    return lim, np.isfinite(se)


def summary(v, usable, p):
    b = np.where(usable, v, 1.0)
    return dict(ratio=float(np.median(b) / p), q90=float(np.quantile(b, 0.9) / p),
                wrong=int(np.sum(usable & (v < p * (1 - 1e-9)))), unusable=int(np.sum(~usable)), n=int(len(v)), bounds=b)


def factor(sc, ss, p, rng):
    """F = ln(median certificate / p) / ln(median standard / p) with a paired bootstrap 95 % interval."""
    def f(i):
        a, b = math.log(np.median(sc["bounds"][i]) / p), math.log(np.median(ss["bounds"][i]) / p)
        return a / b if b > 0 else math.inf
    n = sc["n"]
    point = f(np.arange(n))
    bs = np.array([f(rng.integers(0, n, n)) for _ in range(BOOT)])
    return point, float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))


def recal(est, p, sc, rng):
    """The standard interval recalibrated in hindsight: a limit c * estimate with c chosen so that it is below the
    exact probability in exactly 5 % of the runs of the cell; its median ratio is median(est) / q05(est).  Returns
    (that ratio, F of the certificate against it with a paired bootstrap interval)."""
    def e(i):
        q = np.quantile(est[i], 0.05)
        return math.log(np.median(est[i]) / q) if q > 0 else math.inf

    def f(i):
        b = e(i)
        return math.log(np.median(sc["bounds"][i]) / p) / b if b > 0 else math.inf
    n = len(est)
    bs = np.array([f(rng.integers(0, n, n)) for _ in range(BOOT)])
    e0 = e(np.arange(n))
    return (math.exp(e0) if math.isfinite(e0) else math.inf), (f(np.arange(n)), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975)))


def cp_int(k, n):
    lo = 0.0 if k == 0 else beta.ppf(0.025, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(0.975, k + 1, n - k)
    return "%d of %d (95 %% interval %.1f–%.1f %%)" % (k, n, 100 * lo, 100 * hi)


def fmt_s(s, wrong_pct=False):
    out = "%.3f" % s["ratio"] if s["ratio"] < 100 else "%.3g" % s["ratio"]
    extra = []
    if wrong_pct:
        extra.append("wrong %.1f %%" % (100.0 * s["wrong"] / s["n"]))
    elif s["wrong"]:
        extra.append("**wrong %d**" % s["wrong"])
    if s["unusable"]:
        extra.append("unusable %d" % s["unusable"])
    return out + (" [" + "; ".join(extra) + "]" if extra else "")


def fmt_f(f):
    return "%.2f [%.2f, %.2f]" % f if all(math.isfinite(x) for x in f) else ("%.2f [%s, %s]" % (
        f[0], "%.2f" % f[1] if math.isfinite(f[1]) else "∞", "%.2f" % f[2] if math.isfinite(f[2]) else "∞") if math.isfinite(f[0]) else "undefined")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    rng = np.random.default_rng(2026112900)
    ex = os.path.join(RES, "%s_exact_designs.json" % a.tag)
    exd = json.load(open(ex)) if os.path.exists(ex) else None
    first = None
    for f in sorted(os.listdir(RES)):
        if f.startswith(a.tag + "_pilot_") and f.endswith(".json"):
            first = json.load(open(os.path.join(RES, f)))
            break
    if first is None:
        raise SystemExit("no results with tag " + a.tag)
    meta = first["meta"]
    keys = sorted(meta["events"])
    Ns = sorted({int(f.split("_")[-1][:-5]) for f in os.listdir(RES) if f.startswith(a.tag + "_pilot_")})
    Ms = (1, 2, 4)
    L = ["# Stage 0a — tables (generated)", "",
         "*Generated by `experiments/mbar/stage0a/make_tables_0a.py --tag %s` from `experiments/mbar/stage0a/results/`; do not edit.  "
         "Population: **%s** (%d points); seed base %d; %d repetitions per cell; certified-inference library at `%s`.  "
         "Every verdict below is computed by that script.*" % (a.tag, meta["population"], meta["M"], meta["seed_base"], meta["reps"], meta["eng_commit"][:8]), "",
         "*Reading.*  Entries are the median over the repetitions of bound / exact probability (an unusable run counts as the trivial bound 1); "
         "in brackets wrong bounds and unusable runs.  Total budget `N` includes every pilot.  CERT-1: one-sided certificate (Theorem M1″, proven "
         "intervals), levels 0.02 + 0.03.  CERT-2: two-sided certificate (Theorem M1), same intervals.  ORACLE: the one-sided product test with the exact "
         "free energies, level 0.05 (not available in practice).  MBAR-all: multistate estimate with the one-sided asymptotic 95 % limit from every draw of "
         "the repetition, design pilot included (**not certified**); MBAR-prod: the same from the production draws only.  CP: Clopper–Pearson limit from "
         "`N` draws of the target, level 0.05 (certified).  `F` = ln(ratio of CERT-1) / ln(ratio of the standard interval), with a paired bootstrap 95 % interval.", ""]

    L += ["## T0. Population, events, designs fixed in advance", "",
          "| event | box (φ lo, φ hi, ψ lo, ψ hi; degrees) | population points | exact probability | windows chosen by the rule on the exact population (centre; σ, degrees) | predicted `N·Var(p̂)/p²` after 1, 2, 3, 4 windows |",
          "|---|---|---|---|---|---|"]
    for k in keys:
        d = exd["designs"][k] if exd else None
        L.append("| %s | %s | %d | %.4e | %s | %s |" % (k, ", ".join("%g" % v for v in meta["events"][k]), meta["event_points"][k], meta["p"][k],
                 "; ".join(d["text"]) if d else "—", ", ".join("%.1f" % v for v in d["n_relvar"]) if d else "—"))
    L += ["", "Dictionary: centres every %g° on the torus and the centre of the event, σ ∈ {%s}°.  Design pilot: %.0f %% of `N`, in equal parts on the target "
          "and the four windows centred on the event.  Umbrella-only design: %d windows in φ, σ = %g°." % (
              meta["grid_step_deg"], ", ".join("%g" % s for s in meta["sigmas_deg"]), 100 * meta["pilot_frac"], meta["umbrella"]["windows"], meta["umbrella"]["sigma_deg"]), ""]

    verdict = dict(wrong_cert1_pilot=0, n_cert1_pilot=0, strict=[], strict_prod=[], lenient=[], oracle=[], cells=[])
    tot_wrong = {}
    for N in Ns:
        L += ["## T1. Windows chosen from the pilot, `N` = %d" % N, "",
              "| event | windows | CP | CERT-1 | CERT-2 | ORACLE | MBAR-all | MBAR-prod | F against MBAR-all | F against MBAR-prod | F of ORACLE against MBAR-all | "
              "MBAR-all recalibrated to 5 %: ratio; F against it | CERT-1 below CP |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k in keys:
            d = load(a.tag, "pilot", k, N)
            if d is None:
                continue
            rows, p = d["rows"], meta["p"][k]
            cpv = np.array([num(r["cp"][0]) for r in rows])
            scp = summary(cpv, np.ones(len(cpv), bool), p)
            best = dict(c=math.inf, s=math.inf)
            for m in Ms:
                c1 = summary(*cert_arrays(rows, m, "cert_one")[:2], p)
                c2 = summary(*cert_arrays(rows, m, "cert_two")[:2], p)
                orc = summary(*cert_arrays(rows, m, "oracle")[:2], p)
                ma = summary(*mbar_arrays(rows, m, "mbar_all"), p)
                mp = summary(*mbar_arrays(rows, m, "mbar_prod"), p)
                fa, fp, fo = factor(c1, ma, p, rng), factor(c1, mp, p, rng), factor(orc, ma, p, rng)
                est = np.array([num(r["designs"][str(m)]["mbar_all"][0]) for r in rows])
                rc_ratio, rc_f = recal(est, p, c1, rng)
                for nm, s in (("CERT-1 (pilot-chosen)", c1), ("CERT-2 (pilot-chosen)", c2), ("ORACLE (pilot-chosen)", orc)):
                    w = tot_wrong.setdefault(nm, [0, 0])
                    w[0] += s["wrong"]; w[1] += s["n"]
                verdict["wrong_cert1_pilot"] += c1["wrong"]; verdict["n_cert1_pilot"] += c1["n"]
                if N == max(Ns):
                    verdict.setdefault("recal", []).append((k, m, rc_f[0]))
                    verdict["strict"].append((k, m, fa[0]))
                    verdict["strict_prod"].append((k, m, fp[0]))
                    verdict["oracle"].append((k, m, fo[0]))
                    best["c"], best["s"] = min(best["c"], math.log(c1["ratio"])), min(best["s"], math.log(ma["ratio"]))
                verdict["cells"].append(dict(N=N, event=k, m=m, cert1=c1["ratio"], cp=scp["ratio"], mbar_all=ma["ratio"], oracle=orc["ratio"],
                                             unusable=c1["unusable"], mbar_wrong=ma["wrong"], n=c1["n"]))
                L.append("| %s | %d | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s; %s | %s |" % (
                    k, m, fmt_s(scp, True), fmt_s(c1), fmt_s(c2), fmt_s(orc), fmt_s(ma, True), fmt_s(mp, True), fmt_f(fa), fmt_f(fp), fmt_f(fo),
                    "%.3f" % rc_ratio if math.isfinite(rc_ratio) else "∞", fmt_f(rc_f), "yes" if c1["ratio"] < scp["ratio"] else "no"))
            if N == max(Ns):
                verdict["lenient"].append((k, best["c"] / best["s"] if best["s"] > 0 else math.inf))
        L.append("")

    pil_loss = []
    for N in Ns:
        got = False
        for k in keys:
            d, dp = load(a.tag, "exact", k, N), load(a.tag, "pilot", k, N)
            if d is None:
                continue
            if not got:
                L += ["## T2. Reference arm: windows chosen by the same rule on the exact population (no design pilot), `N` = %d" % N, "",
                      "| event | windows | CERT-1 | ORACLE | MBAR (all `N` draws) | F | CERT-1 with pilot-chosen windows / with exact-model windows, in logarithmic excess |",
                      "|---|---|---|---|---|---|---|"]
                got = True
            rows, p = d["rows"], meta["p"][k]
            for m in Ms:
                c1 = summary(*cert_arrays(rows, m, "cert_one")[:2], p)
                orc = summary(*cert_arrays(rows, m, "oracle")[:2], p)
                mp = summary(*mbar_arrays(rows, m, "mbar_prod"), p)
                c2x = summary(*cert_arrays(rows, m, "cert_two")[:2], p)      # tallied only (added after the run; no verdict uses it)
                for nm, s in (("CERT-1 (exact-model windows)", c1), ("CERT-2 (exact-model windows)", c2x), ("ORACLE (exact-model windows)", orc)):
                    w = tot_wrong.setdefault(nm, [0, 0])
                    w[0] += s["wrong"]; w[1] += s["n"]
                loss = None
                if dp is not None:
                    cpil = summary(*cert_arrays(dp["rows"], m, "cert_one")[:2], p)
                    loss = math.log(cpil["ratio"]) / math.log(c1["ratio"]) if c1["ratio"] > 1 else math.inf
                    pil_loss.append((N, k, m, loss))
                L.append("| %s | %d | %s | %s | %s | %s | %s |" % (k, m, fmt_s(c1), fmt_s(orc), fmt_s(mp, True), fmt_f(factor(c1, mp, p, rng)),
                                                              "—" if loss is None else "%.2f" % loss))
        if got:
            L.append("")

    um = []
    for N in Ns:
        d = load(a.tag, "umbrella", "both", N)
        if d is None:
            continue
        if not um:
            L += ["## T3. Umbrella-only design (the target is not sampled): Theorem M1′ and the standard interval", "",
                  "| `N` | event | M1′ certificate | MBAR, unsampled target | F | median half-width of the free-energy intervals |", "|---|---|---|---|---|---|"]
        rows = d["rows"]
        hw = float(np.median([num(r["diag"]["half_width"]) for r in rows]))
        for k in keys:
            p = meta["p"][k]
            v = np.array([num(r["events"][k]["cert"][0]) for r in rows])
            us = np.array([r["events"][k]["cert"][1] == "certified" for r in rows])
            lim = np.array([num(r["events"][k]["mbar"][2]) for r in rows])
            se = np.array([num(r["events"][k]["mbar"][1]) for r in rows])
            sc, sm = summary(v, us, p), summary(lim, np.isfinite(se), p)
            w = tot_wrong.setdefault("M1′ (umbrella-only)", [0, 0])
            w[0] += sc["wrong"]; w[1] += sc["n"]
            um.append((N, k, sc, sm))
            L.append("| %d | %s | %s | %s | %s | %.3f |" % (N, k, fmt_s(sc), fmt_s(sm, True), fmt_f(factor(sc, sm, p, rng)), hw))
    if um:
        L.append("")

    L += ["## T4. The design pilot", "",
          "| `N` | event | fallbacks (too few pilot draws in the event / fit / rule) | most frequent first window (share) | first window equals the exact-model choice | "
          "pilot estimate of the probability / exact: median (5 %, 95 %) | predicted / realised standard error of ln p̂, 1, 2, 4 windows (median) |", "|---|---|---|---|---|---|---|"]
    for N in Ns:
        for k in keys:
            d = load(a.tag, "pilot", k, N)
            if d is None:
                continue
            rows, p = d["rows"], meta["p"][k]
            fb = [r["pilot"]["fallback"] for r in rows]
            firsts = [r["designs"]["1"]["windows"][0] for r in rows]
            vals, cnt = np.unique(firsts, return_counts=True)
            top = vals[int(np.argmax(cnt))]
            same = "—"
            if exd:
                same = "%d of %d" % (sum(f == exd["designs"][k]["text"][0] for f in firsts), len(rows))
            pp = np.array([num(r["pilot"].get("p_pilot")) for r in rows if r["pilot"].get("p_pilot") is not None]) / p
            ratios = []
            for i, m in enumerate(Ms):
                q = []
                for r in rows:
                    pr = r["pilot"]["predicted"]
                    se = num(r["designs"][str(m)]["mbar_prod"][1])
                    if len(pr) >= m and math.isfinite(se) and se > 0:
                        q.append(math.sqrt(pr[m - 1] / (N - r["pilot"]["n_pilot"])) / se)
                ratios.append("%.2f" % np.median(q) if q else "—")
            L.append("| %d | %s | %d / %d / %d | %s (%.0f %%) | %s | %s | %s |" % (
                N, k, fb.count("event"), fb.count("fit"), fb.count("rule"), top, 100.0 * cnt.max() / len(rows), same,
                "%.2f (%.2f, %.2f)" % (np.median(pp), np.quantile(pp, 0.05), np.quantile(pp, 0.95)) if len(pp) else "—", ", ".join(ratios)))
    L.append("")

    L += ["## T5. Cost of the analyses (median CPU seconds per repetition, one thread)", "",
          "| `N` | event | design pilot (draws, fit, rule) | CERT-1 and CERT-2 with intervals: 1, 2, 4 windows | standard interval: 1, 2, 4 windows |", "|---|---|---|---|---|"]
    for N in Ns:
        for k in keys:
            d = load(a.tag, "pilot", k, N)
            if d is None:
                continue
            rows = d["rows"]
            L.append("| %d | %s | %.2f | %s | %s |" % (N, k, np.median([r["seconds_pilot"] for r in rows]),
                     ", ".join("%.2f" % np.median([r["designs"][str(m)]["seconds_cert"] for r in rows]) for m in Ms),
                     ", ".join("%.3f" % np.median([r["designs"][str(m)]["seconds_mbar"] for r in rows]) for m in Ms)))
    L.append("")

    # ---------------------------------------------------------------- verdicts
    Nmax = max(Ns)
    c1_ok = verdict["wrong_cert1_pilot"] == 0
    strict_ok = bool(verdict["strict"]) and all(f <= FACTOR for _, _, f in verdict["strict"])
    lenient_ok = bool(verdict["lenient"]) and all(f <= FACTOR for _, f in verdict["lenient"])
    prod_ok = bool(verdict["strict_prod"]) and all(f <= FACTOR for _, _, f in verdict["strict_prod"])
    nmet = sum(f <= FACTOR for _, _, f in verdict["strict"])
    L += ["## Verdicts against the pre-established criteria (protocol, section 7)", "",
          "| criterion | outcome | verdict |", "|---|---|---|",
          "| **C1** no wrong bound of the one-sided certificate with pilot-chosen windows, in any cell | %s | %s |" % (
              cp_int(verdict["wrong_cert1_pilot"], verdict["n_cert1_pilot"]), "met" if c1_ok else "**not met**"),
          "| **C2** (primary reading) at `N` = %d, in every cell (event × number of windows), F against MBAR-all ≤ %.1f | met in %d of %d cells; F from %.2f to %.2f | %s |" % (
              Nmax, FACTOR, nmet, len(verdict["strict"]), min(f for _, _, f in verdict["strict"]), max(f for _, _, f in verdict["strict"]), "met" if strict_ok else "**not met**"),
          "| C2, reading fixed in advance as the lenient one: for every event, best certificate against best standard interval over the three designs | %s | %s |" % (
              "; ".join("%s: %.2f" % kv for kv in verdict["lenient"]), "met" if lenient_ok else "**not met**"),
          "| C2, variant: comparator from the production draws only (MBAR-prod), every cell | F from %.2f to %.2f | %s |" % (
              min(f for _, _, f in verdict["strict_prod"]), max(f for _, _, f in verdict["strict_prod"]), "met" if prod_ok else "**not met**"),
          "| **Gate condition 1 of the proposal** (C1 and C2, primary reading) | | **%s** |" % ("MET" if (c1_ok and strict_ok) else "NOT MET"), ""]
    orc_ok = [f <= FACTOR for _, _, f in verdict["oracle"]]
    L += ["Diagnostics fixed in advance (not criteria):", "",
          "* **D1, the floor of any improvement of the free-energy step**: F of ORACLE (exact free energies, same product test) against MBAR-all at `N` = %d is at most %.1f in %d of %d cells (from %.2f to %.2f)." % (
              Nmax, FACTOR, sum(orc_ok), len(orc_ok), min(f for _, _, f in verdict["oracle"]), max(f for _, _, f in verdict["oracle"]))]
    if pil_loss:
        L.append("* **D2, the price of choosing from a pilot** (logarithmic excess of CERT-1 with pilot-chosen windows, total budget `N`, over that with exact-model "
                 "windows and no pilot): " + "; ".join("`N` = %d: %.2f to %.2f" % (N, min(l for n_, _, _, l in pil_loss if n_ == N), max(l for n_, _, _, l in pil_loss if n_ == N)) for N in Ns) + ".")
    below = [(c["N"], c["event"], c["m"]) for c in verdict["cells"] if c["cert1"] < c["cp"]]
    L.append("* **D3, against the certified target-only bound**: CERT-1 is below the Clopper–Pearson limit (medians) in %d of %d cells%s." % (
        len(below), len(verdict["cells"]), (": " + ", ".join("%s/%d windows/N=%d" % (e, m, N) for N, e, m in below)) if below else ""))
    if um:
        L.append("* **D4, Theorem M1′ where the answer is known**: wrong bounds %s; ratio from %.3g to %.3g; unusable runs %d of %d." % (
            cp_int(sum(s["wrong"] for _, _, s, _ in um), sum(s["n"] for _, _, s, _ in um)), min(s["ratio"] for _, _, s, _ in um), max(s["ratio"] for _, _, s, _ in um),
            sum(s["unusable"] for _, _, s, _ in um), sum(s["n"] for _, _, s, _ in um)))
    L.append("* **D5, unusable runs of CERT-1 with pilot-chosen windows**: %d of %d." % (sum(c["unusable"] for c in verdict["cells"]), sum(c["n"] for c in verdict["cells"])))
    nerr = 0
    for f in sorted(os.listdir(RES)):
        if f.startswith(a.tag + "_") and f.endswith(".json") and "exact_designs" not in f:
            nerr += json.load(open(os.path.join(RES, f))).get("errors", 0)
    L.append("* **Repetitions that raised an error** (kept as rows in which every method is unusable): %d." % nerr)
    kw, nw = sum(c["mbar_wrong"] for c in verdict["cells"]), sum(c["n"] for c in verdict["cells"])
    L.append("* **Calibration of the standard interval** (MBAR-all, nominal 5 %%): below the exact probability in %s, pooled over the %d cells; per cell from %.1f %% to %.1f %%." % (
        cp_int(kw, nw), len(verdict["cells"]), 100 * min(c["mbar_wrong"] / c["n"] for c in verdict["cells"]), 100 * max(c["mbar_wrong"] / c["n"] for c in verdict["cells"])))
    rc = [f for _, _, f in verdict.get("recal", [])]
    if rc:
        L.append("* **D6, against the standard interval recalibrated in hindsight** (a limit of the same form that is wrong in exactly 5 %% of the runs of its cell; "
                 "not available in practice): F at `N` = %d from %.2f to %.2f; at most %.1f in %d of %d cells." % (Nmax, min(rc), max(rc), FACTOR, sum(f <= FACTOR for f in rc), len(rc)))
    L += ["", "Wrong bounds of every certified method, all cells: " + "; ".join("%s %d of %d" % (k, v[0], v[1]) for k, v in sorted(tot_wrong.items())) + ".", ""]

    text = "\n".join(L) + "\n"
    out = a.out or os.path.join(RES, "TABLES_%s.md" % a.tag)
    if a.check:
        ok = os.path.exists(out) and open(out).read() == text
        print("tables up to date" if ok else "TABLES DIFFER FROM STORED RESULTS")
        sys.exit(0 if ok else 1)
    with open(out, "w") as fh:
        fh.write(text)
    print("written", os.path.normpath(out), len(L), "lines")


if __name__ == "__main__":
    main()
