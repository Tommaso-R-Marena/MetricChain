#!/bin/bash
# Referee B: paired stage-3 runs (Gamma = 1 and 3 from the same draws).  Usage: stage3_driver2.sh PAIRCELL START TARGET
# runs chunks of 15 repetitions starting at START until TARGET repetitions exist for cell PAIRCELL + 2.
D=experiments/eng/phase3/referee_b
c=$1; st=$2; target=$3
while true; do
  have=$(python - "$((c+2))" <<'PY'
import glob, json, sys
c = sys.argv[1]; s = set()
for fn in glob.glob(f"experiments/eng/phase3/referee_b/out_stage3/cell{c}_*.json"):
    s |= {r["rep"] for r in json.load(open(fn))["rows"]}
print(len(s))
PY
)
  [ "$have" -ge "$target" ] && break
  timeout 590 python -W ignore $D/stage3_repro.py --pair $c --reps 15 --start $st
  st=$((st+15))
done
