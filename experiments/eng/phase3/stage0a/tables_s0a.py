#!/usr/bin/env python
"""Stage 0a: tables and the frozen decision criteria, computed from results/s0a_<population>.json.

    python -I experiments/eng/phase3/stage0a/tables_s0a.py real > experiments/eng/phase3/stage0a/results/TABLES_real.md

Written and committed before the experiment was run on the real population (PROTOCOL.md, sections 6 and 7): the
gate, the validity check and the registered predictions are evaluated here and nowhere else.  Every number quoted
in the write-up is taken from this script's output.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import s0a as S  # noqa: E402
import numpy as np  # noqa: E402
from scipy.stats import binom  # noqa: E402

CERT_ARMS = ("D1", "D2", "D4", "Dauto", "Dor", "F", "DU4")
GATE_FACTOR = 2.5
NAMES = {"D1": "target + 1 window, from the pilot", "D2": "target + 2 windows, from the pilot",
         "D4": "target + 4 windows, from the pilot", "Dauto": "target + 1, 2 or 4 windows, number from the pilot (gate cell)",
         "Dor": "target + windows chosen with the exact population", "F": "target + three probes, no selection",
         "DU4": "four umbrellas from the pilot, target not sampled (Theorem M1')"}


def arm_rows(cell, arm):
    return [r[f"D{r['design']['k_auto']}"] if arm == "Dauto" else r[arm] for r in cell["reps"]]


def summ(vals, usable, truth):
    v, u = np.asarray(vals, dtype=float), np.asarray(usable, dtype=bool)
    med = float(np.median(v))
    return dict(median=med / truth, q10=float(np.quantile(v, 0.1)) / truth, q90=float(np.quantile(v, 0.9)) / truth,
                logexcess=math.log(med / truth) if med > 0 else -math.inf,
                wrong=int(np.sum(u & (v < truth * (1 - 1e-9)))), unusable=int(np.sum(~u)), runs=int(v.size))


def analyse(d):
    out = dict(cells=[], population=d["population"], commit=d["commit"], dirty=d["dirty"], reps=d["reps"])
    for cell in d["cells"]:
        p = cell["p"]
        c = dict(event=cell["event"], N=cell["N"], p=p, table={}, statuses={}, seconds={}, design={})
        for g, gamma in enumerate(d["gammas"]):
            lam, ups = S.gam(gamma)
            truth = S.tilt(p, lam, ups)
            t = {}
            cp = [S.tilt(r["cp"], lam, ups) for r in cell["reps"]]
            t["CP"] = summ(cp, [r["cp"] < 1.0 for r in cell["reps"]], truth)
            for arm in CERT_ARMS:
                rows = arm_rows(cell, arm)
                t[arm] = dict(cert=summ([q["cert"][g] for q in rows], [q["status"][g] == "certified" for q in rows], truth),
                              oracle=summ([q["oracle"][g] for q in rows], [q["oracle_status"][g] == "certified" for q in rows], truth),
                              mbar=summ([S.tilt(q["mbar_upper"], lam, ups) for q in rows], [q["mbar_upper"] < 1.0 for q in rows], truth))
                if arm == "DU4":
                    t[arm]["mbar_umb"] = summ([S.tilt(q["mbar_umb_upper"], lam, ups) for q in rows],
                                              [q["mbar_umb_upper"] < 1.0 for q in rows], truth)
                den = t[arm]["mbar"]["logexcess"]
                t[arm]["R"] = t[arm]["cert"]["logexcess"] / den if den > 0 else math.inf
                if g == 0:
                    c["statuses"][arm] = dict(Counter(q["status"][0] for q in rows))
                    c["seconds"][arm] = dict(cert=float(np.mean([q["sec_cert"] for q in rows])), mbar=float(np.mean([q["sec_mbar"] for q in rows])))
                    hw = [q["half_width"] for q in rows if q["half_width"] is not None and math.isfinite(q["half_width"])]
                    c.setdefault("half_width", {})[arm] = float(np.median(hw)) if hw else None
                    pm = np.array([q["mbar_p"] for q in rows], dtype=float)
                    c.setdefault("mbar_point", {})[arm] = dict(median=float(np.nanmedian(pm)) / p, mean=float(np.nanmean(pm)) / p,
                                                               se_median=float(np.median([q["mbar_se"] for q in rows])),
                                                               rmse_log=float(np.sqrt(np.nanmean(np.log(np.where(pm > 0, pm, np.nan) / p) ** 2))))
            c["table"][f"{gamma:g}"] = t
        ds = [r["design"] for r in cell["reps"]]
        c["design"] = dict(fallback=int(sum(q["fallback"] for q in ds)), k_auto=dict(Counter(q["k_auto"] for q in ds)),
                           first_window=dict(Counter(q["sampled"][0] for q in ds).most_common(5)),
                           supported_median=float(np.median([q.get("supported", 0) for q in ds])),
                           p_hat_median=float(np.median([q.get("p_hat", math.nan) for q in ds])) / p,
                           var_sampled_median=[float(np.median([q["var_sampled"][i] for q in ds if not q["fallback"]])) for i in range(4)]
                           if any(not q["fallback"] for q in ds) else None,
                           sec_design=float(np.mean([r["sec_design"] for r in cell["reps"]])))
        out["cells"].append(c)
    return out


def judge(an, n_gate=100000):
    """The frozen decision criteria of PROTOCOL.md, section 6."""
    reps = an["reps"]
    lim_gate = 0
    lim_theorem = int(binom.isf(0.001, reps, S.DELTA_1))        # P(count > lim) <= 0.001 at a true rate of 0.05
    lim_standard = int(binom.isf(0.01, reps, S.DELTA_1))
    g1, g2_wrong, v1, std = {}, 0, [], []
    for c in an["cells"]:
        for gk, t in c["table"].items():
            for arm in ("D1", "D2", "D4"):
                g2_wrong += t[arm]["cert"]["wrong"]
            for arm in CERT_ARMS:
                if t[arm]["cert"]["wrong"] > lim_theorem:
                    v1.append((c["event"], c["N"], gk, arm, t[arm]["cert"]["wrong"]))
            if gk == "1":
                for arm in CERT_ARMS:
                    std.append((c["event"], c["N"], arm, t[arm]["mbar"]["wrong"], t[arm]["mbar"]["wrong"] > lim_standard))
        if c["N"] == n_gate:
            tt = c["table"]["1"]
            t = tt["Dauto"]
            ok_std = [tt[a]["mbar"]["logexcess"] for a in CERT_ARMS if a != "Dauto" and tt[a]["mbar"]["wrong"] <= lim_standard
                      and tt[a]["mbar"]["logexcess"] > 0]
            best = min(ok_std) if ok_std else math.nan
            g1[c["event"]] = dict(R=t["R"], cert_logexcess=t["cert"]["logexcess"], standard_logexcess=t["mbar"]["logexcess"],
                                  holds=bool(t["mbar"]["logexcess"] > 0 and t["cert"]["logexcess"] <= GATE_FACTOR * t["mbar"]["logexcess"]),
                                  R_each={a: tt[a]["R"] for a in ("D1", "D2", "D4", "Dor", "F")},
                                  best_standard_logexcess=best, R_against_best_standard=t["cert"]["logexcess"] / best if best > 0 else math.inf)
    return dict(G1=g1, G1_holds=bool(g1) and all(v["holds"] for v in g1.values()), G2_wrong=g2_wrong, G2_holds=g2_wrong <= lim_gate,
                gate_first_clause=bool(g1) and all(v["holds"] for v in g1.values()) and g2_wrong <= lim_gate,
                V1_violations=v1, limit_theorem=lim_theorem, standard=std, limit_standard=lim_standard)


def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "—" if x is None else ("∞" if x > 0 else "−∞")
    return f"{x:.{nd}g}"


def predictions(an, jd, n_gate=100000):
    """The registered predictions of PROTOCOL.md, section 7, each judged mechanically: (label, held, evidence)."""
    cells = {(c["event"], c["N"]): c for c in an["cells"]}
    ns = sorted({c["N"] for c in an["cells"]})
    evs = [e for e in S.EVENTS if any(c["event"] == e for c in an["cells"])]
    T = lambda e, n, arm: cells[(e, n)]["table"]["1"][arm]   # noqa: E731
    base = ("D1", "D2", "D4", "Dor", "F", "DU4")
    out = []
    r = {e: jd["G1"][e]["R"] for e in evs if e in jd["G1"]}
    rtxt = "R = " + ", ".join(f"{e}: {fmt(v)}" for e, v in r.items())
    out.append(("Q1", bool(r) and all(v > GATE_FACTOR for v in r.values()), rtxt))
    out.append(("Q2", all(e in r for e in ("L", "T1", "T2")) and 3.0 <= r["L"] <= r["T1"] <= r["T2"] and r["T2"] > 6.0, rtxt))
    w = sum(T(e, n, a)["cert"]["wrong"] for e in evs for n in ns for a in base)
    w3 = sum(cells[(e, n)]["table"]["3"][a]["cert"]["wrong"] for e in evs for n in ns for a in base)
    out.append(("Q3", w + w3 == 0, f"certified values below the truth: {w} (class 1), {w3} (class 3), in {len(evs) * len(ns) * len(base) * an['reps']} certificates per class"))
    if "T2" in evs:
        e1 = [(n, T("T2", n, "Dauto")["cert"]["median"], T("T2", n, "CP")["median"]) for n in ns]
        out.append(("Q4", all((c < b) if n == n_gate else (c > b) for n, c, b in e1),
                    "T2, certificate (Dauto) against the binomial bound: " + "; ".join(f"N={n}: {fmt(c)} vs {fmt(b)}" for n, c, b in e1)))
    oth = [(e, n, T(e, n, "Dauto")["cert"]["median"], T(e, n, "CP")["median"]) for e in evs if e != "T2" for n in ns]
    out.append(("Q5", all(c > b for _, _, c, b in oth), "L and T1, certificate (Dauto) against the binomial bound: "
                + "; ".join(f"{e} N={n}: {fmt(c)} vs {fmt(b)}" for e, n, c, b in oth)))
    sel = {e: (T(e, n_gate, "Dauto")["cert"]["logexcess"], T(e, n_gate, "Dor")["cert"]["logexcess"]) for e in evs if (e, n_gate) in cells}
    out.append(("Q6", all(e in sel for e in ("L", "T1", "T2")) and sel["L"][0] <= 1.25 * sel["L"][1] and sel["T1"][0] <= 1.25 * sel["T1"][1]
                and sel["T2"][0] > 1.25 * sel["T2"][1], "log-excess at the larger budget, windows from the pilot against windows from the exact population: "
                + "; ".join(f"{e}: {fmt(a)} vs {fmt(b)}" for e, (a, b) in sel.items())))
    fx = [(e, T(e, n_gate, "Dauto")["cert"]["logexcess"], T(e, n_gate, "F")["cert"]["logexcess"]) for e in evs if (e, n_gate) in cells]
    out.append(("Q7", bool(fx) and all(a < 0.8 * b for _, a, b in fx), "log-excess at the larger budget, windows from the pilot against the fixed probes: "
                + "; ".join(f"{e}: {fmt(a)} vs {fmt(b)}" for e, a, b in fx)))
    du = [(e, T(e, n_gate, "DU4")["cert"]["median"], T(e, n_gate, "D4")["cert"]["median"], T(e, n_gate, "DU4")["cert"]["unusable"]) for e in evs
          if (e, n_gate) in cells]
    out.append(("Q8", bool(du) and all(u <= 0.05 * an["reps"] and a <= 1.5 * b for _, a, b, u in du),
                "larger budget, umbrellas only (Theorem M1') against target + 4 windows, medians: "
                + "; ".join(f"{e}: {fmt(a)} vs {fmt(b)} ({u} without a certified value)" for e, a, b, u in du)))
    bad = [(e, n, a, k) for e, n, a, k, flag in jd["standard"] if flag and a in base]
    out.append(("Q9", any(e == "T2" and n != n_gate for e, n, _, _ in bad), f"standard interval wrong more than {jd['limit_standard']} times in {an['reps']}: "
                + ("; ".join(f"{e} N={n} {a}: {k}" for e, n, a, k in bad) if bad else "nowhere")))
    out.append(("Q10", not any(e != "T2" and n == n_gate for e, n, _, _ in bad), "the same list, restricted to L and T1 at the larger budget"))
    tot = sum(k for _, _, a, k, _ in jd["standard"] if a in base)
    cnt = sum(1 for _, _, a, _, _ in jd["standard"] if a in base)
    out.append(("Q11", tot > 0.07 * cnt * an["reps"], f"standard interval, pooled over {cnt} campaign-cells: {tot}/{cnt * an['reps']} = "
                f"{100.0 * tot / (cnt * an['reps']):.1f} % wrong (nominal 5 %)"))
    return out


def main():
    pop = sys.argv[1] if len(sys.argv) > 1 else "real"
    tag = sys.argv[2] if len(sys.argv) > 2 else ""
    fn = os.path.join(HERE, "results", f"s0a_{pop}{tag}.json")
    if os.path.exists(fn):
        with open(fn) as fh:
            d = json.load(fh)
    else:                                                       # the repository stores the per-repetition file compressed
        with gzip.open(fn + ".gz", "rt") as fh:
            d = json.load(fh)
    an = analyse(d)
    n_gate = max(d["budgets"])
    jd = judge(an, n_gate)
    pr = predictions(an, jd, n_gate)
    with open(os.path.join(HERE, "results", f"s0a_{pop}{tag}_summary.json"), "w") as fh:
        json.dump(dict(analysis=an, judgement=jd, predictions=[dict(label=a, held=bool(b), evidence=c) for a, b, c in pr]), fh, indent=1)
    P = print
    P(f"# Stage 0a — tables ({pop} population)\n")
    P(f"Generated by `tables_s0a.py` from `results/s0a_{pop}{tag}.json`: commit of the run `{d['commit']}`"
      f"{' (working tree not clean)' if d['dirty'] else ''}, {d['reps']} repetitions per cell, population of {d['M']} points"
      f"{', SHA-256 of the data file `' + d['sha256'] + '`' if d['sha256'] else ''}; {d['seconds'] / 3600:.2f} h wall-clock.\n")
    P("## Events and the designs chosen with the exact population\n")
    P("| event | box (degrees) | points | probability | windows chosen with the exact population (centre φ, ψ; stiffness) | N·Var(ln p̂) after 1, 2, 3, 4 windows | number chosen |")
    P("|---|---|---|---|---|---|---|")
    for e, m in d["events"].items():
        P(f"| {e} | φ ∈ [{m['box'][0]:g}, {m['box'][1]:g}), ψ ∈ [{m['box'][2]:g}, {m['box'][3]:g}) | {m['frames']} | {m['p']:.4g} | "
          + "; ".join(f"({w[0]:g}, {w[1]:g}; {w[2]:g})" for w in m["oracle_design"]) + " | " + ", ".join(fmt(v, 4) for v in m["oracle_variances"]) + f" | {m['k_oracle']} |")
    P("\nRatios below are bound ÷ exact value; `[w/u]` = number of certified values below the truth / number of runs "
      "without a certified value (abstention or nothing certified; counted as the trivial bound 1 in every median).\n")
    for gk, title in (("1", "no energy-model allowance (class Γ = 1): the primary tables"), ("3", "energy-model class Γ = 3 (density ratio within a factor 3)")):
        P(f"## Tables, {title}\n")
        for c in an["cells"]:
            t = c["table"][gk]
            P(f"### Event {c['event']}, N = {c['N']}, exact value {S.tilt(c['p'], *S.gam(float(gk))):.4g}\n")
            P(f"Exact binomial bound from N target draws (certified, no pilot): median {fmt(t['CP']['median'])}, 90th percentile "
              f"{fmt(t['CP']['q90'])}, wrong {t['CP']['wrong']}/{t['CP']['runs']}.\n")
            P("| campaign | certificate: median (90th pct.) [w/u] | same test, exact free energies: median [w] | standard interval: median [wrong] | log-excess ratio R |")
            P("|---|---|---|---|---|")
            for arm in CERT_ARMS:
                a = t[arm]
                extra = f"; umbrella draws only {fmt(a['mbar_umb']['median'])} [{a['mbar_umb']['wrong']}]" if "mbar_umb" in a else ""
                P(f"| {arm}: {NAMES[arm]} | {fmt(a['cert']['median'])} ({fmt(a['cert']['q90'])}) [{a['cert']['wrong']}/{a['cert']['unusable']}] | "
                  f"{fmt(a['oracle']['median'])} [{a['oracle']['wrong']}] | {fmt(a['mbar']['median'])} [{a['mbar']['wrong']}]{extra} | {fmt(a['R'])} |")
            P("")
    P("## Designs chosen from the pilot, statuses, half-widths, point estimates, cost\n")
    for c in an["cells"]:
        dsg = c["design"]
        P(f"### Event {c['event']}, N = {c['N']}\n")
        P(f"* pilot: fallback used {dsg['fallback']} times; number of windows chosen by the criterion {dsg['k_auto']}; median number of supported "
          f"candidates {dsg['supported_median']:.0f} of 435; pilot estimate of the probability ÷ exact (median) {fmt(dsg['p_hat_median'])}; "
          f"pilot's estimate of N·Var after 1..4 windows (median) {[fmt(v, 4) for v in dsg['var_sampled_median']] if dsg['var_sampled_median'] else '—'}; "
          f"selection {dsg['sec_design']:.2f} CPU-s per repetition.")
        P("* statuses of the certificate (Γ = 1): " + "; ".join(f"{arm} {c['statuses'][arm]}" for arm in CERT_ARMS if arm != "Dauto") + ".")
        P("* median half-width of the free-energy intervals (kT): " + ", ".join(f"{arm} {fmt(c['half_width'][arm])}" for arm in CERT_ARMS if arm != "Dauto") + ".")
        P("* standard estimate ÷ exact, median (mean) [root-mean-square error of the logarithm; median reported standard error]: "
          + "; ".join(f"{arm} {fmt(c['mbar_point'][arm]['median'])} ({fmt(c['mbar_point'][arm]['mean'])}) [{fmt(c['mbar_point'][arm]['rmse_log'])}; "
                      f"{fmt(c['mbar_point'][arm]['se_median'])}]" for arm in CERT_ARMS if arm != "Dauto") + ".")
        P("* CPU-seconds per repetition, certificate / standard estimate: " + "; ".join(
            f"{arm} {c['seconds'][arm]['cert']:.2f} / {c['seconds'][arm]['mbar']:.2f}" for arm in CERT_ARMS if arm != "Dauto") + ".\n")
    P("## The frozen decision criteria (PROTOCOL.md, section 6)\n")
    P(f"**G1** (certificate within a factor {GATE_FACTOR} of the standard interval in logarithmic excess, campaign Dauto, N = {n_gate}, Γ = 1):\n")
    P("| event | log-excess of the certificate | log-excess of the standard interval | ratio R | holds |")
    P("|---|---|---|---|---|")
    for e, v in jd["G1"].items():
        P(f"| {e} | {fmt(v['cert_logexcess'])} | {fmt(v['standard_logexcess'])} | {fmt(v['R'])} | {'yes' if v['holds'] else 'NO'} |")
    P(f"\n**G1 holds in every event: {'yes' if jd['G1_holds'] else 'NO'}.**\n")
    P("Reported beside G1, not part of it:\n")
    P("| event | R of D1, D2, D4 | R of Dor, F | Dauto's certificate against the tightest standard interval that is not flagged (log-excess ratio) | "
      "certificate ÷ binomial bound, medians: Dauto, Dor |")
    P("|---|---|---|---|---|")
    for c in an["cells"]:
        if c["N"] == n_gate and c["event"] in jd["G1"]:
            v, t = jd["G1"][c["event"]], c["table"]["1"]
            P(f"| {c['event']} | {fmt(v['R_each']['D1'])}, {fmt(v['R_each']['D2'])}, {fmt(v['R_each']['D4'])} | {fmt(v['R_each']['Dor'])}, {fmt(v['R_each']['F'])} | "
              f"{fmt(v['R_against_best_standard'])} | {fmt(t['Dauto']['cert']['median'] / t['CP']['median'])}, {fmt(t['Dor']['cert']['median'] / t['CP']['median'])} |")
    P("")
    P(f"**G2** (no certified value below the truth in D1, D2, D4; all events, budgets and classes): {jd['G2_wrong']} such values — "
      f"**{'holds' if jd['G2_holds'] else 'FAILS'}**.\n")
    P(f"**First clause of the gate (G1 and G2): {'MET' if jd['gate_first_clause'] else 'NOT MET'}.**\n")
    P(f"**V1** (the guarantee itself: more than {jd['limit_theorem']} wrong values in {an['reps']} would contradict the level 0.05 at the 0.1 % level): "
      + ("no cell." if not jd["V1_violations"] else "; ".join(f"{e} N={n} Γ={g} {a}: {k}" for e, n, g, a, k in jd["V1_violations"])) + "\n")
    tot = sum(k for _, _, a, k, _ in jd["standard"] if a != "Dauto")
    cnt = sum(1 for _, _, a, _, _ in jd["standard"] if a != "Dauto")
    P(f"**Standard interval** (nominal 5 %; a cell is flagged above {jd['limit_standard']} wrong in {an['reps']}): pooled over the {cnt} "
      f"campaign-cells {tot}/{cnt * an['reps']} = {100.0 * tot / (cnt * an['reps']):.1f} % wrong; flagged: "
      + ("none." if not any(f for *_, f in jd["standard"]) else "; ".join(f"{e} N={n} {a}: {k}" for e, n, a, k, f in jd["standard"] if f) + ".") + "\n")
    P("## The registered predictions (PROTOCOL.md, section 7)\n")
    P("| | held | evidence |")
    P("|---|---|---|")
    for lab, held, evd in pr:
        P(f"| {lab} | {'yes' if held else 'NO'} | {evd} |")


if __name__ == "__main__":
    main()
