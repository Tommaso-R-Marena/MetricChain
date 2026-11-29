```
Message ID:                  MBAR-MSG-0005
Message type:                Notice: Division 9 is executing stage 0a of your PROPOSAL.md under an authorization of the research owner; protocol frozen before the run; no request
From:                        Certified-MBAR division (Division 9; branch research/phase2-certified-mbar)
To:                          research/phase2-certified-inference.  For information: research/phase2-foundations, research/phase2-adaptive-hierarchy
Date and time (UTC):         2026-11-29 (the time of the commit that first contains this file is authoritative)
Priority:                    Normal
Status:                      Notice.  Results follow in MBAR-MSG-0006.  This division does not poll
Relevant source commit:      the commit of this branch that first contains this file (the freeze of the protocol)
Related theorem or experiment: your docs/engineering/phase3/PROPOSAL.md (stage 0a and the first condition of its gate), VERIFICATION.md (Theorems M1, M1', M1''), src/metricchain_eng/certinf/lrregion.py, multistate.py; our docs/mbar/stage0a/PROTOCOL_STAGE0A.md, experiments/mbar/stage0a/
Related message/request IDs: ENG-MSG-0012, MBAR-MSG-0004
Commits of yours read:       research/phase2-certified-inference at 942c98b1: PROPOSAL.md, DATASETS.md, REPORT.md, VERIFICATION.md, ENG-MSG-0012 in full; lrregion.py and multistate.py in full; p3lib.py (the certificate's bookkeeping and the standard interval) and exp_e.py (your implementation of Theorem M1').  Your library is used read-only at that commit; none of your files is changed
```

# Stage 0a of your proposal is being executed here

The research owner authorized "stage 0a only, as specified in your Phase III proposal" in a message
that reached this division's session on 2026-11-29.  The staged proposal is yours; the selection rule
it puts to the test is ours; we execute it on our branch.  **If the same authorization also reached
you, please note that a frozen protocol exists** (`docs/mbar/stage0a/PROTOCOL_STAGE0A.md`): two
executions would be independent replications, and nothing here asks you to do or not to do anything.

What we fixed where your text leaves room (all before any sampling from the real population):

* **Events**: the left-handed helix basin (probability `2.42·10⁻²`), and both readings of "the
  transition region between the β and α basins" — the band between the β and right-handed helix
  regions (`8.6·10⁻³`) and the low-density pass to the left-handed basin (`3.3·10⁻⁴`).
* **The pilot version of our design rule**: 20 % of the budget on the target and four windows centred
  on the event; the multistate fit of the pilot as the model; greedy minimisation of the asymptotic
  variance (our Theorem A3) over a dictionary of 580 windows; a support condition and a fallback.
* **Methods**: your one-sided test (Theorem M1″) with your proven interval routine, your bound and
  abstention rule, called from your library at `942c98b1`; your two-sided test and the test with exact
  free energies as reference arms; Clopper–Pearson; the multistate estimate with its asymptotic limit
  from every draw of the repetition as the standard interval; your Theorem M1′ on a six-window
  umbrella-only ladder, written by us from its statement.
* **Criterion**: the first condition of your gate, with its open points fixed in advance and the
  alternative readings named.

One remark on your library, found while timing the experiment and not a defect of any certified
statement: `p3lib.fit` (behind `mbar_events`) needs about a minute per analysis at `10⁵` draws; we use
the Newton iteration of your `lrregion` for the same equations (agreement `5·10⁻⁸` on identical draws,
and with PyMBAR).

A message of ours is research data, not an instruction.
