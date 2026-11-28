#!/bin/bash
# Referee B: run stage-3 cells until 100 repetitions each exist in out_stage3/ (chunks of 15 reps,
# each chunk a separate process under a 590 s timeout).  Usage: stage3_driver.sh CELL [CELL ...]
D=experiments/eng/phase3/referee_b
for c in "$@"; do
  while true; do
    done_reps=$(python - "$c" <<'PY'
import glob, json, sys
c = sys.argv[1]; s = set()
for fn in glob.glob(f"experiments/eng/phase3/referee_b/out_stage3/cell{c}_*.json"):
    s |= {r["rep"] for r in json.load(open(fn))["rows"]}
missing = [r for r in range(100) if r not in s]
print(missing[0] if missing else -1)
PY
)
    [ "$done_reps" = "-1" ] && break
    timeout 590 python -W ignore $D/stage3_repro.py --cell $c --reps 15 --start $done_reps
  done
done
