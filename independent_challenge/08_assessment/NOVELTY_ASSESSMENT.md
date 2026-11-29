# Novelty assessment

Written by the authoring AI session on 2026-11-29, after the independent prior-art assessment
(`../06_reviews/PRIOR_ART_ASSESSMENT.md`) and using it.  Rule: **a failed search is reported as a failed
search; it is not evidence of novelty.**  "Not found" always means: not found by two bounded searches
carried out on 2026-11-29 (the selection search of `../01_literature/SHORTLIST.md` and the independent
assessment: 38 web searches, about 45 database queries, 27 sources opened).  No human expert was
consulted.

## 1. Statement by statement

| # | statement | where | novelty status | closest prior art and the difference |
|---|---|---|---|---|
| N1 | For every real `x > 0`, the partition function `Σ x^{|S|}` over the unpseudoknotted structures of a multiset of strands (base-pair matching model) is #P-hard at that fixed `x` (exact oracle for rational `x`; polynomially many bits otherwise) | Part I, Theorems 1, 1′ | **not found** | Ducloz–Shalaby–Woods (DSW), Thm 38: same model and ensemble, oracle queried at `N` temperatures; their Future work 3 asks to remove this.  For `x = e^α`, `α ≠ 0` algebraic, the statement is a corollary of DSW Thms 37–38 and the decoding technique of Reinhart–De les Coves (N7); what is new is every other `x` (rational `x`, `x = 1`, `x < 1`, arbitrary real `x`), the exact oracle, and independence from the reduction of Condon–Hajiaghayi–Thachuk |
| N2 | Counting all unpseudoknotted structures of an unbounded number of strands is #P-complete | Part I, Cor. 1.1 (membership: Part II, Prop. II.6) | **not found**, neither as hard nor as easy | Polynomial for `O(1)` strands (Shalaby–Woods 2026).  Shalaby–Woods (ICALP 2025) ask whether "problems counting numbers of structures" are #P-complete; DSW answer for structures with a prescribed number of pairs |
| N3 | In the multi-strand base-pair setting all three magnification-based reductions of DSW can be replaced by reductions at the same temperature | Part I, Cor. 10.1; Part IV | follows from N1 | DSW Future work 3 (open there) |
| N4 | Soft packing formula (Prop. 4.2) and the domination lemma (Lemma 5.5) | Part I | **not found**; the *technique* is the classical blow-up with a dominant term (Valiant 1979; Jaeger–Vertigan–Welsh; standard lecture-note proofs) | In the classical instances the blow-up gives an exact identity; here it is replaced by a large-deviation estimate.  The two-strand weight is the homogeneous generalised Poland–Scheraga weight studied in physics (only abstracts read) |
| N5 | Probe strands: one-letter strands pair exactly with the exposed complementary bases; the partition function with `r` probes is `Σ_S x^{|S|} g_r(e(S))` | Part I, Prop. 3.4; Part II, Thm II.5 | the device is **known** (Valiant 1979, reduction 6: pendant vertices; Jerrum 1987; Curticapean 2016: apex vertices); its transposition to strands was **not found** | Differences: one common pool (falling factorials, binomial inversion); the non-crossing constraint decides which bases are reachable ("exposure") |
| N6 | Direct reduction from exact bin packing to multi-strand base-pair maximisation with homopolymers and single-base wall strands | Part I, Prop. 7.1 | **not found**; every ingredient is **known** | Wall = the trim / trim-complement device of Condon–Hajiaghayi–Thachuk with `E = 1`; numerical partition reductions exist for one strand with pseudoknots (Lyngsø; DSW Thm 32), for energy barriers (Maňuch et al.) and for multi-strand MFE in a richer energy model (Boehmer–Berkemer–Will–Ponty) |
| N7 | At Boltzmann factors with a polynomial transcendence measure (`e^{algebraic}`; almost every real), one unmagnified high-precision partition-function value determines all level counts; hence the red arrows are grey and instance-preserving for every integer-level model, in particular for the stacking model with pseudoknots | Part III, Thm III.2, Cor. III.3, III.4, III.7 | the method is **found in print** (Reinhart–De les Coves, arXiv:2610.39731, Lemma 42, with Cijsouw 1974); its application to nucleic-acid models and to DSW's question was **not found** | A transposition; no new idea is claimed.  Lemma III.6 (almost every `θ`) is the standard first step of metric transcendence theory |
| N8 | For every algebraic Boltzmann factor there is an energy model with an easy partition function and #P-hard level counts, so no model-independent magnification-free reduction exists | Part III, Thm III.5 | **not found**; elementary | The observation that at algebraic `θ` distinct level-count vectors can give the same value is immediate; the theorem packages it with a SAT-encoding model.  We claim nothing more than that we did not find it |
| N9 | Counting exact packings into three-element bins is #P-hard, directly from bipartite perfect matchings | Part I, Lemma 6.1 | **known** in close forms (Garey–Johnson; DSW Lemma 31; Bosboom et al. 2020) | A variant with labelled bins, an explicit factor and the size window needed in §5; proved in full for self-containedness |
| N10 | Faces, exposure, uniqueness of the strand order of a connected structure, polynomial-time recognition | Part II | **known** (representation theorem of Dirks et al. 2007); re-proved in the form needed | — |
| N11 | The variant for indistinguishable strands by tagged items | Part IV | follows the same construction; **not found** | DSW Thm 37 treats both conventions for #SSEL |

## 2. What is claimed as the contribution

1. **N1–N3** — the statements.  To the best of two bounded searches they are new.
2. **N4** — the mathematics that makes N1 work: an instance family whose non-extremal structures can be
   summed in closed form, and a proof that scaling the instance makes the extremal ones dominate at
   every fixed temperature.

Everything else is either an adaptation of a known device (N5, N6), an application of a published
technique (N7), elementary (N8), or known (N9, N10), and is labelled so in the text.

## 3. Risks to the novelty claim

* **The thesis of A. Shalaby** (Maynooth; cited in arXiv:2611.27945 as "Defended Nov. 2026. To appear.")
  is not public.  Its author is a co-author of the paper that poses the question.  It could contain the
  result or a stronger one.  This cannot be checked from here.
* The question was posed in June 2025 by an active group; unpublished or submitted work is invisible.
* Database searches cover titles and abstracts; Google Scholar's "cited by" lists were inaccessible
  (only 2 works citing DSW were found through OpenAlex).
* A specialist in counting complexity may regard N1 as an expected consequence of standard techniques
  once the right instance family is found.  That would affect the assessment of difficulty, not of
  priority.
* Novelty of a statement says nothing about its correctness; see the referee reports and their limits.

## 4. What is not claimed

* That the original question is resolved.  It is not: the stacking model with pseudoknots at algebraic
  Boltzmann factors is open (Part IV).
* That the probe device, the wall device, the blow-up technique, or the decoding by a transcendence
  measure are new.
* That any statement here has been checked by a human.
