"""Referee B: aggregate out_stage3/cell*_*.json (deduplicated by repetition) into out_stage3_summary.json."""
import glob, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PUBLISHED = {("R10", 1.0, 40000): 1.44, ("R10", 1.0, 200000): 1.19, ("R10", 3.0, 40000): 1.43, ("R10", 3.0, 200000): 1.20,
             ("R14", 1.0, 40000): 1.57, ("R14", 1.0, 200000): 1.23, ("R14", 3.0, 40000): 1.55, ("R14", 3.0, 200000): 1.24}
out = []
for c in range(8):
    rows, meta = {}, None
    for fn in glob.glob(os.path.join(HERE, "out_stage3", f"cell{c}_*.json")):
        d = json.load(open(fn)); meta = d
        for r in d["rows"]:
            rows[r["rep"]] = r
    if not rows:
        continue
    truth = meta["truth"]
    rs = [rows[k] for k in sorted(rows)]
    taus = np.array([r["tau"] for r in rs if r["status"] == "ok"])
    out.append(dict(cell=c, model=meta["model"], gamma=meta["gamma"], N=meta["N"], truth=truth, reps=len(rs),
                    median_ratio=float(np.median(taus) / truth) if len(taus) else None,
                    q10_q90_ratio=[float(np.quantile(taus, 0.1) / truth), float(np.quantile(taus, 0.9) / truth)] if len(taus) else None,
                    wrong=int(np.sum(taus < truth * (1 - 1e-9))), not_certified=int(len(rs) - len(taus)),
                    statuses={s: sum(r["status"] == s for r in rs) for s in set(r["status"] for r in rs)},
                    truth_outside_box=int(sum(not r.get("truth_in_box", True) for r in rs if r["status"] == "ok")),
                    median_halfwidth_lo=float(np.median([r["halfwidth_lo"] for r in rs if "halfwidth_lo" in r])),
                    published_median_ratio=PUBLISHED[(meta["model"], meta["gamma"], meta["N"])]))
    print(out[-1])
json.dump(out, open(os.path.join(HERE, "out_stage3_summary.json"), "w"), indent=1)
