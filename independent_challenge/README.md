# Independent mathematical challenge

Branch `research/independent-mathematical-challenge`, started from the consolidated baseline
`fe9f58c1f0bfe5de8c6434c3490a33cd1d94023f`.  Everything under `independent_challenge/` is new; nothing
under `consolidated/` and no other branch is modified.  **All text here was written by an AI research
session on 29 November 2026 (US Eastern time) and has been read by no human expert.**

## The problem

Ducloz, Shalaby, Woods, *Algorithmic hardness of the partition function for nucleic acid strands*,
DNA 31 (2025), arXiv:2506.19756, §1.3, Future work 3:

> "Figure 2 has arrows of two colours: red that means the reduction uses our magnification trick, and
> grey does not.  Can all red arrows be made grey?  This involves replacing our magnification trick with
> a completely different strategy."

In the two settings where the problems are hard this contains the question whether the partition
function is #P-hard **at a fixed temperature**.  The exact statement, its formalisation and the
definition of complete versus partial resolution were frozen and committed before the proof work:
`02_problem/FROZEN_PROBLEM_STATEMENT.md` (commit `75fb0c2`).

## The outcome, in one paragraph

**Partial resolution.**  (1) *New:* in the base-pair matching model with an unbounded number of strands,
the partition function `Σ_S x^{|S|}` over unpseudoknotted structures is #P-hard for **every fixed**
Boltzmann factor `x > 0` (Theorems 1, 1′), counting the structures (`x = 1`) is #P-complete, and all
three magnification-based reductions can be replaced by reductions at one temperature.  (2) *Application
of a published technique* (Reinhart–De les Coves 2026, with Cijsouw 1974): for every integer-level energy
model, and in particular for the single-strand stacking model with pseudoknots, the same holds whenever
the Boltzmann factor has a polynomial transcendence measure — `e^{rational}`, `e^{algebraic}`, and
Lebesgue-almost every real.  (3) *Elementary obstruction:* at every algebraic Boltzmann factor there is
an energy model for which no magnification-free reduction exists unless #P ⊆ FP.  (4) **Open:** the
stacking model with pseudoknots at algebraic Boltzmann factors (e.g. `x = 2`).  The original question is
therefore **not** fully resolved.  See `04_proofs/PART_IV_status.md`, section IV.2.

## Where everything is (the ten deliverables)

| # | deliverable | where |
|---|---|---|
| 1 | Exact original problem and provenance | `02_problem/FROZEN_PROBLEM_STATEMENT.md`, `02_problem/ERRATA_TO_FROZEN_STATEMENT.md`; selection: `01_literature/SHORTLIST.md` |
| 2 | Proofs: the strongest partial result | `04_proofs/PART_I_fixed_temperature_hardness_BPM.md` (main theorem), `PART_II_general_tools.md`, `PART_III_arithmetic.md`, `PART_IV_status.md`; status of every statement: `03_research/STATEMENT_REGISTER.md` |
| 3 | Novelty assessment | `08_assessment/NOVELTY_ASSESSMENT.md`; the independent search: `06_reviews/PRIOR_ART_ASSESSMENT.md` |
| 4 | Lean proofs and verification logs | `04_proofs/lean/` (sources, pinned toolchain, `logs/`), `04_proofs/LEAN_REGISTER.md` |
| 5 | Adversarial referee reports | `06_reviews/REVIEW_A_combinatorics.md`, `REVIEW_B_analysis.md`, `REVIEW_C_parts_II_IV.md`, with code in `review_*_code/`; responses: `06_reviews/RESPONSE_TO_REVIEWS.md` |
| 6 | Failed strategies and counterexamples | `03_research/FAILED_APPROACHES.md` (F1–F21); chronology: `03_research/RESEARCH_LOG.md` |
| 7 | Computational certificates and reproduction | `05_computation/` (scripts, stored outputs, `README.md`) |
| 8 | Manuscript | `07_manuscript/main.pdf` (LaTeX sources alongside; `pdflatex main.tex` twice) |
| 9 | Scientific consequences | `08_assessment/SCIENTIFIC_CONSEQUENCES.md` |
| 10 | Archive | this directory; file list with checksums: `MANIFEST.sha256` |

## How to check things

```bash
# exact computations (pure Python 3, a few minutes; check_tagged takes about 9 minutes)
cd independent_challenge/05_computation
for f in check_probes check_lemma_C check_soft_packing check_lemma_M check_end_to_end check_small_facts check_tagged; do python3 $f.py; done
```

```bash
# Lean (Lean 4.31.0, Mathlib v4.31.0; the first build downloads the Mathlib cache)
cd independent_challenge/04_proofs/lean
lake exe cache get
lake build
lake env lean Audit.lean
```

```bash
# manuscript
cd independent_challenge/07_manuscript
pdflatex main.tex
pdflatex main.tex
```

## What a reader should not conclude

* That the theorem is established.  It is a candidate theorem with a complete written proof, three AI
  referee reports that found no error, exhaustive tests of the combinatorial lemmas on small systems,
  and a Lean formalisation of selected steps.  The key analytic lemma (Part I, Lemma 5.5) cannot be
  tested by enumeration at the size at which it is used; its conclusion was evaluated numerically at
  that size, on a few small instances, from the closed formula of Proposition 4.2 — by the authoring
  session and, independently, by referee B.
* That the result is certainly new.  Two bounded literature searches found no earlier statement; a
  directly relevant doctoral thesis (defended November 2026) was not accessible.
* That the question of Ducloz–Shalaby–Woods is closed.  It is not.
