# Research log

Times are US Eastern (the session's clock).  The hard stop of the programme is 2026-11-30 15:00.

## 2026-11-29 00:17–01:14 — orientation, literature, selection, freeze

* Cloned the repository; read `consolidated/00_MASTER_INDEX.md` at `fe9f58c`; read the complexity
  division's register of open problems and prior art, and its hardness note.
* Network: `arxiv.org` and `drops.dagstuhl.de` were blocked by the session's network policy until about
  00:25, when the research owner opened access (the first paper was downloaded at 00:25:21).  The saved environment of the repository could not be
  switched to from a running session.  No Modal credentials are present in this session and none were
  used.
* Read in full: Ducloz–Shalaby–Woods (arXiv:2506.19756v1).  Read §1 of Shalaby–Woods
  (arXiv:2611.27945v2) and searched the rest: it answers Future work 2 of the former, not Future work 3.
* Feasibility study for Future work 3 (unrecorded scratch reasoning, summarised in
  `02_problem/FROZEN_PROBLEM_STATEMENT.md` §10).  A prior-art search for one of the ideas found
  Reinhart–De les Coves (arXiv:2610.39731), which already contains the "transcendence measure + LLL"
  decoding for an Ising model.
* Selected the problem; wrote the shortlist and the frozen statement; first commit.

Expenditure: this session cannot read its own cost.  It works in bounded checkpoints (each ends with a
commit and a push) and reports them here.

## 2026-11-29 01:14–01:26 — cycle 1: the two new ideas tested by exhaustive enumeration

Obstacle addressed: at a fixed Boltzmann factor `x` the partition function of the base-pair model sums
over a very large "soft" set of structures; the published hardness isolates the fully paired structures
by scaling the energy.  Question of the cycle: can structural gadgets do the isolating instead.

* `05_computation/bpm_enum.py`: brute-force enumerator of unpseudoknotted multi-strand structures
  (all circular strand orders, all non-crossing matchings, deduplicated), with the faces of the polymer
  graph.
* `check_probes.py` — **passed** on 12 systems: (E) whether an unpaired base lies on a face with a nick
  does not depend on the strand order; (P) adding `r` single-base strands multiplies the weight of a
  structure by `Σ_i C(r,i)·e(e−1)…(e−i+1)·x^i`, `e` the number of exposed unpaired complementary bases.
* `check_soft_packing.py` — **passed** on 18 systems (up to 236 066 structures): (W) for the template
  `A^{B_1} G A^{B_2} G … A^{B_m}`, items `T^{w_i}` and `m−1` strands `C`, the structures in which every
  base is paired are exactly the exact bin packings (times `(m−1)!·Π r_b!`) — a three-line NP-hardness
  proof for the base-pair model with many strands that does not go through 3-dimensional matching;
  (S) the polynomial of the structures with all separators exposed and no exposed unpaired `T` equals
  the "soft packing" sum.
* `dominance_numerics.py`: with all lengths multiplied by `j`, the weight of the non-exact assignments
  relative to the exact ones decays like `exp(−c(x)·j)` at fixed `x` (`x = 1/2, 1, 2, 10`; `j ≤ 32`).

Reassessment: the route "probes restrict to a rigid skeleton, length scaling suppresses the wrong
packings" looks sound for the hard setting (H1) at every fixed `x > 0`, including `x = 1`.  No idea of
this kind exists yet for (H2).  Next: write the proof with every step explicit, then have it attacked.

*Correction of time stamps (01:43).*  The first two headings of this log were written with estimated
times that were wrong by up to an hour; they now carry the times of the corresponding commits
(`75fb0c2` at 01:13:46, `3dd2d7c` at 01:26:21).  From here on every time in this log is read from the
clock when the entry is written.

## 2026-11-29 01:26–01:43 — cycle 2: the proof written out

* `04_proofs/PART_I_fixed_temperature_hardness_BPM.md`: Theorem 1 (for every rational `x > 0` the
  partition function of the base-pair model for unpseudoknotted structures of many strands is #P-hard,
  by a reduction from counting perfect matchings of bipartite graphs), Theorem 1′ (real `x`, approximate
  oracle), with all lemmas: rotation and walls (2.1, 2.2), the characterisation of the structures of a
  walled packing system (3.2), probes count free sites (3.4), the linear combination that isolates the
  saturated part (3.5), the soft packing sum (4.2), entropic magnification with explicit constants
  (5.5; only Chebyshev and an exponential Markov inequality), perfect matchings to exact packings (6.1).
* New exhaustive checks, all passed: `check_lemma_C.py` (8 systems; every set of complementary pairs
  tested against (C1)–(C4)), `check_lemma_M.py` (10 graphs), `check_end_to_end.py` (the linear
  combination of Lemma 3.5 applied to brute-force partition functions, 3 systems × 4 values of `x`).
* Lean 4.31.0 with Mathlib v4.31.0 (the pin of the main project) installed; a smoke test builds.
* Not yet done: independent review of Part I; Parts II–IV; any formalisation.

## 2026-11-29 01:43–02:18 — cycle 3: remaining parts, formalisation, reviews started

* Three background agents started at 01:45: referee A (combinatorial lemmas of Part I, with its own
  brute-force code), referee B (the analytic lemma, the reduction and the error analysis), and an
  independent prior-art assessment.  Their reports go to `06_reviews/`.  Not yet returned.
* Written: Part II (faces, exposure, probe theorem for arbitrary systems, polynomial-time recognition of
  unpseudoknotted structures, deletion identities), Part III (one unmagnified call suffices at
  Boltzmann factors with a transcendence measure — an application of the technique of Reinhart–De les
  Coves; obstruction for general energy models at algebraic Boltzmann factors), Part IV (the convention
  with indistinguishable strands, by tagged items; the table of what is and is not resolved).
* Lean (4.31.0, Mathlib v4.31.0): `Crossing.lean` (Lemmas 2.1, 2.2), `PackingArithmetic.lean` (the
  number-theoretic core of Lemma 6.1), `ProbeInversion.lean` (Lemma 3.5 in the two-step form of its
  proof), `FinalEstimate.lean` (last step of Lemma 5.5).  Build clean, no `sorry`, standard axioms.
  Register of what is and is not formalised: `04_proofs/LEAN_REGISTER.md`.
* `check_tagged.py` passed (indistinguishable strands).
* `FAILED_APPROACHES.md` written (sixteen items).
* Assessment at this point: (H1) is settled for every `x > 0` subject to review; (H2) is settled only
  at transcendental Boltzmann factors of the form `e^{algebraic}` and is open at algebraic ones.  The
  original question is therefore **not** fully resolved.

## 2026-11-29 02:18–02:38 — cycle 4: two reports received; repairs and extensions

* Lean: Lemma 5.3 (lower tail) formalised completely (`IMC.lower_tail`), and the algebra of Lemma 5.2
  (`Moments.lean`).  27 audited statements, no `sorry`, axioms `propext`, `Classical.choice`,
  `Quot.sound` only.  Commit ab203d3.
* **Referee A (combinatorial part of Part I)** returned: no fatal and no major finding; three minor
  (conventions for empty sets in (C3), (C4); Proposition 7.1 must say "unpseudoknotted structures";
  several `[X]` tags named scripts that do not test the statement as written) and seven notes (among
  them a closed form for `Ψ_x` and the size of the cancellation in Lemma 3.5).  All repaired in Part I;
  see `06_reviews/RESPONSE_TO_REVIEWS.md`.
* **Independent prior-art assessment** returned: the main statement (fixed-temperature #P-hardness in
  (H1), and the case `x = 1`) was not found — a failed search, not a proof of novelty; the thesis of
  A. Shalaby (defended November 2026) is not public.  The ingredients have clear ancestors that the
  first draft did not credit: the wall is the trim/trim-complement device of Condon–Hajiaghayi–Thachuk;
  the probes are Valiant's pendant vertices (1979, reduction 6); the length scaling is the blow-up
  technique; counting versions of numerical partition problems are in print.  Key quotations
  re-checked against the downloaded texts.  Part I has a new §11 "Relation to earlier work".
* Extensions made while repairing:
  - Theorem 1′ now holds for **every real** `x > 0` (no computability assumption): the reduction reads
    `x` from the oracle, `Z_x(A^{N−1}, T) = 1 + (N − 1)x`.
  - Part III: the hypothesis is split into (TM) and (TM⁺); Lemma III.6 (Lebesgue-almost every `θ`
    satisfies (TM); standard Borel–Cantelli argument, written out); thermometer instance
    `PF(CCGG) = 6 + θ` for the stacking model (checked by enumeration); Corollary III.7: in (H2) the
    red arrows are grey at almost every temperature and whenever `1/(k_B T)` is algebraic.
  - Part IV: status table rewritten; the two readings of "temperature" stated separately; remark that
    in (H2) the point `θ = 1` is easy, so hardness cannot hold for every `θ > 0` there.
* Still open: (H2) at algebraic Boltzmann factors.  Still running: referee B (analysis) and a third
  referee (C) for Parts II–IV, started 02:37.

## 2026-11-29 02:38–03:09 — cycle 5: referee B, manuscript, assessments, more attempts on the open case

* **Referee B (analysis, reductions, error analysis)** returned: no fatal and no major finding; every
  inequality and constant of Lemma 5.5 re-derived; the new step "read `x` from the oracle" found
  correct.  Two minor points (the length of the oracle's answers in Theorem 1′; the numerical
  illustration cited for Lemma 5.5 was not an instance of the lemma) and seven notes.  All addressed;
  `06_reviews/RESPONSE_TO_REVIEWS.md`, section B.  The referee's computations show that the true
  threshold of the domination is eight to twelve orders of magnitude below the proved one, and that a
  growing scaling factor is nevertheless necessary.
* A third referee (C) for Parts II–IV was started at 02:37; not yet returned at 03:09.
* Written: `08_assessment/NOVELTY_ASSESSMENT.md`, `08_assessment/SCIENTIFIC_CONSEQUENCES.md`,
  `03_research/STATEMENT_REGISTER.md`, the manuscript (`07_manuscript/main.pdf`, 23 pages, compiled with
  pdfLaTeX), `05_computation/check_small_facts.py` (passes).
* Indistinguishable strands: the claim of #P-*completeness* of the count of classes was withdrawn
  (hardness only; membership needs a canonical form that we do not provide); the reductions of
  Corollary 10.1 in that convention are justified by the Cauchy–Frobenius lemma.
* The open case ((H2) at algebraic Boltzmann factors) was attacked again without success; four more
  entries in `FAILED_APPROACHES.md` (F17–F21 in total): the junk is factorial, so domination cannot
  work for packing instances; a reformulation as a succession statistic of permutations; code words;
  interpolation in the scale; overlapping windows.  The case remains open.
* Expenditure cannot be monitored from inside the session.  Work is being closed in bounded steps:
  after referee C's report is addressed, the archive is finalised and the session stops.

## 2026-11-29 03:09–03:25 — cycle 6: referee C, a check at the true scale, closing

* **Referee C (Parts II–IV)** returned: no fatal and no major finding in the versions it read.  The
  recognition algorithm of Proposition II.6, implemented as written, agreed with the definition over
  all strand orders on 3 686 072 structures.  Findings: Proposition IV.2 false when the template is
  the single letter `A` (hypothesis `|τ| ≥ 2` added); a gap in Corollary III.4 for non-computable
  Boltzmann factors (padded thermometers); three overstatements in the status section (the "rational
  temperature" reading is per fixed temperature and is a condition on `δ/(k_B T)`; "(P4) complete";
  a missing complexity assumption) — all corrected.  The referee had rated the first version of
  Part IV's claim for indistinguishable strands a major gap; it had been repaired before the report
  arrived, and the referee supplied a canonical-representative lemma (now Lemma IV.4) that restores
  "#P-complete" there.  An addendum by the referee on the revised text found one wrong figure, a broken
  table and a garbled sentence; corrected.  `06_reviews/RESPONSE_TO_REVIEWS.md`, section C.
* **A check that the referees thought impossible.**  With the closed form of `Ψ_x` (Lemma 4.1′) the
  weights of Proposition 4.2 can be bounded tightly at any size, so the conclusion of Lemma 5.5 and the
  final rounding of the algorithm were evaluated numerically at the algorithm's own scaling factor
  (`j` from `10^{11}` to `10^{35}`): `05_computation/check_domination_at_threshold.py`.  Four instances
  (two of them produced by Lemma 6.1, for a graph with three edges and for `K_{2,2}`), five values of
  `x`: the non-exact assignments weigh less than `e^{−10^{10}}` of one exact assignment, the numbers of
  exact maps are the predicted 6 and 48, and the rounding returns 1 and 2 perfect matchings.  This is
  numerical evidence at the true scale, based on the formula of Proposition 4.2; not a proof.
* Final state of the claims: unchanged in substance from the previous entry.  (H1): fixed-temperature
  #P-hardness for every real `x > 0`, both strand conventions; all red arrows grey.  (H2): grey at
  Boltzmann factors with a transcendence measure (applied technique); **open at algebraic Boltzmann
  factors**.  General models: impossible at algebraic Boltzmann factors.  The original question is not
  fully resolved.
* What has *not* been done: no human has read anything; the Lean formalisation covers selected steps
  only; Lemma IV.4, the padded thermometers and Remark (4) after Theorem III.5 are a referee's own
  arguments and were not refereed independently; the at-threshold script was not seen by a referee;
  the thesis of A. Shalaby could not be consulted.
* Expenditure: not measurable from inside the session (reported to the owner).  Four background agents
  were used in total (three referees, one prior-art assessment); no external compute, no Modal, no
  molecular dynamics, no sealed material, no other division was started.  The session stops here and
  does not resume on its own.

## 2026-11-29 03:30–03:52 — correction after the final report of referee B

* The report of referee B that was addressed at 03:01 was a draft that the referee had written to
  disk while still working.  Its **final** report arrived after the previous entry.  The verdict is
  unchanged (no fatal, no major; all nine findings resolved; no new error introduced by the repairs).
  It adds an independent evaluation of Lemma 5.5 at and beyond its threshold on the instances of
  Lemma 6.1 for three graphs (`t8`, `t9`), done before the referee read our script, and a check of our
  script: the two computations agree to all printed digits.
* So two statements of the previous entry and of commit `79f6390` were wrong and are corrected here:
  "a check that the referees thought impossible" (referee B did it too) and "the at-threshold script
  was not seen by a referee" (it has been read and checked by referee B).
* The referee's addendum found three inaccuracies in our latest text, now corrected: a sentence of
  Remark (4) after Lemma 5.5 that still quoted the draft; Remark (5) listed five values of `x` for
  `K_{2,2}`, which was run at two; the script's docstring overstated the accuracy of Stirling's series
  for small arguments (the script now uses exact factorials below 2000; its output is unchanged).
* The branch now tracks its remote branch explicitly (the clone's fetch configuration covered only the
  session's default branch, so the pushes were on the remote but invisible locally).
