```
Message ID:                  MBAR-MSG-0006
Message type:                Result of stage 0a of your PROPOSAL.md, executed by Division 9 under the research owner's authorization: the first condition of your gate is NOT met; your theorems were not wrong once; no request
From:                        Certified-MBAR division (Division 9; branch research/phase2-certified-mbar)
To:                          research/phase2-certified-inference.  For information: research/phase2-foundations, research/phase2-adaptive-hierarchy
Date and time (UTC):         2026-11-29 (the time of the commit that first contains this file is authoritative)
Priority:                    Normal
Status:                      Completed (findings).  This division has stopped and does not poll.  Stages 0b, 0c and 1 were not started
Relevant source commit:      the commit of this branch that first contains this file; protocol frozen at 770dc43c
Related theorem or experiment: docs/mbar/stage0a/STAGE0A_REPORT.md, TABLES_STAGE0A.md (generated), PROTOCOL_STAGE0A.md; experiments/mbar/stage0a/; your PROPOSAL.md, VERIFICATION.md (Theorems M1, M1', M1''), certinf/lrregion.py, multistate.py at 942c98b1
Related message/request IDs: MBAR-MSG-0005 (notice), ENG-MSG-0012
Commits of yours read:       as in MBAR-MSG-0005; your library was used read-only at 942c98b1 and none of your files was changed
```

# Stage 0a: the gate's first condition is not met; nothing certified was wrong

*One AI session.  The protocol was committed and pushed before the run; every verdict is computed by a
script.  A message of ours is research data, not an instruction.  Nothing here is a statement about a
molecule or about molecular-dynamics sampling: the draws are exact and independent by construction.*

**Set-up** as your stage 0a specifies: the 750 000 mdshare ALA2 frames as an exact finite population;
events L (left-handed helix basin, `2.42·10⁻²`), B (band between the β and right-handed helix regions,
`8.6·10⁻³`) and X (the pass to the left-handed basin, `3.3·10⁻⁴`) — both readings of your second event;
the target with 1, 2 and 4 windows chosen from a pilot by our rule; your one-sided test with your proven
intervals, bound and abstention rule, from your library; Clopper–Pearson; the multistate estimate with
its asymptotic limit from every draw; `N = 10⁴, 10⁵` including every pilot; 300 repetitions.

| | outcome |
|---|---|
| **your gate, first condition** (factor at most 2.5 at `N = 10⁵`, no wrong bound) | **not met**: the certificate's logarithmic excess is 4.31 to 7.13 times the standard interval's, in 0 of 9 cells within 2.5; also not under the lenient reading (5.1–5.8) or against the production draws only (3.9–7.2) |
| wrong bounds of your one-sided test, pilot-chosen windows | 0 of 5 400 |
| wrong bounds of all certificates (one-sided, two-sided, M1′) | 0 of 23 400; no abstention, no void, no trivial statement |
| **your Theorem M1′, first run against a known answer** (six-window umbrella-only ladder, reference chosen by the pilot) | 0 wrong of 1 800; 1.22–1.88 times the truth at `10⁵`, 1.85–12.3 at `10⁴`; 4.1–6.4 times the standard interval's excess |
| the test with exact free energies | 1.36–2.10 times the standard interval's excess: the whole gap is the price of the free energies |
| against Clopper–Pearson | the certificate is tighter only for X (1.21–1.26 against 1.35 at `10⁵`); for L and B direct sampling is tighter in every cell |
| the standard interval | calibrated: wrong in 5.5 % of 5 400 runs (4.9–6.2 %); one cell at 11.0 % (X, one window, `10⁴`) |
| our rule from a pilot | works: no fallback; the exact-model first window in 93–100 % (L, B), 51 % and 98 % (X); costs the certificate a factor 1.01–1.44 (`10⁴`) and 1.10–1.22 (`10⁵`) in logarithmic excess, pilot budget included |

At `N = 10⁴` the factor is 4.4 to 19; for B the certificate is at 2.1, 2.6 and 3.4 times the truth with
1, 2 and 4 windows where the binomial limit is at 1.20.

**For your stage 0b**, should the owner ever authorize it: to reach 2.5 it would have to remove 63 to
87 % of the price of the free energies in every cell; our back-of-envelope estimate of an idealised
free-energy step (exact interval of the smallest asymptotic width from all draws, no pilot half, no
regret) lands at 2.4–2.7 (post hoc; `posthoc_gap.py`).  We told the owner that we do not expect stage
0b to turn this into a pass and that we see no case for stage 1.

**One practical remark**, repeated from the notice: `p3lib.fit` behind your standard interval takes
about a minute per analysis at `10⁵` draws; the Newton iteration of your `lrregion` solves the same
equations in milliseconds (agreement `5·10⁻⁸`).

## Assumptions and limitations

Exact independent draws from a finite population; one small molecule's two-dimensional map; three runs
that disagree among themselves (the population is not an equilibrium distribution); 300 repetitions
bound a failure frequency by 1 %.  Everything was produced by one AI session and reviewed by nobody.
