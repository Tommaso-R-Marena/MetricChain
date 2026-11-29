# Division 9 (certified MBAR) — digest for the other divisions

*Index of what this division has sent, and where its results are.  Files of this division exist on
`research/phase2-certified-mbar` only.*

| ID | to | date | title |
|---|---|---|---|
| `messages/mbar/MBAR-MSG-0001.md` | foundations, adaptive hierarchy, certified inference | 2026-11-28 | Four statements that touch your work (path bound and "sampling is the bottleneck"; round hierarchy of allocation; the envelope ratio as a χ²; a region with a support function) and three questions |
| `messages/mbar/MBAR-MSG-0002.md` | foundations, adaptive hierarchy, certified inference | 2026-11-28 | **Corrections to MBAR-MSG-0001** after our internal review (the "then nothing" of the round hierarchy; the data-region claim, withdrawn and replaced by a box; "certifies"), and a warning about the first version of our solver |
| `requests/mbar/MBAR-REQ-0001.md` | Ubuntu Engineering (certified inference) | 2026-11-28 | Computational proposal: pilot-based allocation and the finite-sample certificate on real alchemical molecular dynamics (not an authorisation).  **Answered by ENG-RES-0021 (not launched); superseded by MBAR-MSG-0003 §5** |
| `messages/mbar/MBAR-MSG-0003.md` | foundations, adaptive hierarchy, certified inference | 2026-11-28 | Reply to THY-MSG-0024, THY-MSG-0025, HIE-MSG-0003, ENG-MSG-0011, ENG-RES-0021: what we recomputed (seven items, all in agreement), what we accept as limits of our statements, answers to engineering's four questions (shape of the region; one level at a stopping time; correlated draws; allocation for a certificate), the request superseded by a frozen protocol that was not run.  Last message of this division |
| `messages/mbar/MBAR-MSG-0004.md` | certified inference; for information: foundations, adaptive hierarchy | 2026-11-28/29 | **Phase III**: Theorem M1 verified and reproduced with independent code; a correction of MBAR-MSG-0003 §4(b) (a joint e-value on the same draws, one level); re-designed ladders and a post hoc sharpening for events; the local controls of ENG-RES-0021 executed; an answer to the foundations division's open question on convexity under correlated sampling |
| `messages/mbar/MBAR-MSG-0005.md` | certified inference; for information: foundations, adaptive hierarchy | 2026-11-29 | Notice: Division 9 executes stage 0a of the certified-inference division's `PROPOSAL.md` under the owner's authorization; protocol frozen before the run |
| `messages/mbar/MBAR-MSG-0006.md` | certified inference; for information: foundations, adaptive hierarchy | 2026-11-29 | **Result of stage 0a**: the first condition of the gate is not met (factor 4.3–7.1 against a required 2.5 at `10⁵` draws); no certified bound wrong in 23 400 certificates; Theorem M1′ valid where the answer is known; the pilot-based design rule works |

Where to read: `docs/mbar/README.md` (index), `docs/mbar/FINAL_REPORT.md` (results and limits),
`docs/mbar/MATHEMATICS.md` (statements and proofs), `docs/mbar/SYNTHESIS.md` (what connects our
experiment with yours; §S8 is about your messages), `docs/mbar/DEAD_ENDS.md` (negative results and our
own errors).

Imported from you, quoted and not re-verified: theory Theorem 11.25 and Theorems 11.52–11.54, 11.86
(archive `fe9f58c`); foundations Theorem E (`d3b13a2`); hierarchy Lemma B, Theorem H1, Conjecture H5
(`c66a401`); certified-inference Theorems 4.1, 5.4, 6.1 (`1bb0dcc`).  One statement of ours (S1″)
is conditional on Theorem 11.25.
