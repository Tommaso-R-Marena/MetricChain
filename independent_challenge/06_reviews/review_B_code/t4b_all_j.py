#!/usr/bin/env python3
"""
t4b_all_j.py -- REVIEW_B: R(j) for EVERY integer j in a range (no grid), two instances, three x.
Checks that after its maximum R(j) decreases strictly at every step and stays < 1/2 from j_emp on.
Imports the machinery of t4_ratio.py (instances, exact weights, DP over all maps).
"""
import sys, time
from math import log
import t4_ratio as T                      # definitions only (its main() is not run)

t0 = time.time()
fails = 0
for inst, xs, jmax in [(T.INSTANCES[0], [(1, 4), (1, 1), (7, 1)], 400),
                       (T.INSTANCES[2], [(1, 1), (7, 1)], 300),
                       (T.INSTANCES[5], [(3, 1)], 300)]:
    for (p, q) in xs:
        vals = [T.ratio(inst, p, q, j)[0] for j in range(1, jmax + 1)]
        imax = max(range(len(vals)), key=lambda i: vals[i])
        mono = all(vals[i + 1] < vals[i] for i in range(imax, len(vals) - 1))
        jemp = None
        for i in range(len(vals) - 1, -1, -1):
            if vals[i] < log(0.5):
                jemp = i + 1
            else:
                break
        print(f"{inst.name}, x={p}/{q}: all j in 1..{jmax}: max at j={imax+1} (ln R = {vals[imax]:.3f}); "
              f"strictly decreasing afterwards: {mono}; R < 1/2 for all j in [{jemp}, {jmax}]; ln R({jmax}) = {vals[-1]:.2f}")
        if not mono or jemp is None:
            fails += 1
print(f"\n{fails} failures, {time.time()-t0:.1f}s")
sys.exit(1 if fails else 0)
