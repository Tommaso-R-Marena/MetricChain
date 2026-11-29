# Register of statements and their status

One row per statement of `04_proofs/`.  Columns:

* **proof** — P: complete written proof in the text; K: quoted from the literature; A: application of
  a published technique (the proof is written out, the idea is not ours).
* **Lean** — yes / part / no (details in `04_proofs/LEAN_REGISTER.md`).
* **computation** — whether the statement was tested by exact enumeration, and by whom (au = the
  authors' scripts in `05_computation/`; A, B, C = the referees' code in `06_reviews/review_*_code/`).
* **referee** — which AI referee read the proof line by line, and the outcome.

No statement has been checked by a human.  "No error found" by an AI referee is not a certificate.

## Part I — fixed-temperature hardness in the multi-strand base-pair model

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Lemma 2.1 (rotation) | P | part (the shift of four positions) | A: all `c!` orders, 326 systems | A: correct |
| Lemma 2.2 (walls) | P | part (the inequalities) | A: 4 141 wall patterns | A: correct; "pairwise different" necessary |
| Lemma 3.2 (structures of a walled packing system) | P | no | A: 265 systems, 1.35 M structures; au | A: correct after stating the empty-set convention |
| Proposition 3.4 (probes count free sites) | P | no | A: 86 systems, literal; au (exposure form) | A: correct |
| Lemma 3.5 (isolating the saturated part) | P | yes, in two-step form | A: 9 systems; B: 17 systems; au | A: correct, `κ` re-derived |
| Lemma 4.1, 4.1′ (generating function; closed form of `Ψ`) | P | no | A, B, au | A: correct (4.1′ is the referee's remark) |
| Proposition 4.2 (soft packing) | P | no | A: 19 systems by brute force + 9 by transfer; au | A: correct |
| §5.1, identity (5.1) | P | no | B: 8 640 exact cases | B: correct |
| Lemma 5.2 (moments) | P | part (the algebra) | B | B: correct for all `x > 0` |
| Lemma 5.3 (lower tail) | P | yes | B: 7 071 exact tail events | B: correct |
| Lemma 5.5 (domination) | P | part (inputs and last step) | B: every step at moderate `j`; the true ratio for `j ≤ 6000`.  au and, independently, B (`t8`, `t9`): the conclusion at and beyond the threshold (`j` up to `10^{35}`), numerically, from the formula of Prop. 4.2, on small instances including those of Lemma 6.1 for graphs with `n = 2`, `x` from `1/100` to `100`; the two computations agree.  Not testable by enumeration of structures at that size | B: every inequality and constant correct |
| Lemma 6.1 (matchings → exact packings) | P | part (arithmetic core) | A: 430 graphs; au | A: correct |
| Proposition 7.1 (maximum structures = exact packings) | P | no | A: 12 systems; au | A: correct after adding "unpseudoknotted" |
| **Theorem 1** (#P-hardness of `Z_x`, rational `x`, exact oracle) | P | no | B: the two halves separately; au: the last step at the algorithm's `j` returns `pm(G)` for two graphs (numerical); no end-to-end run with an oracle is possible | B: correct |
| **Theorem 1′** (every real `x`, approximate oracle) | P | no | B: bounds of §9; pipeline for `m = 1` | B: correct after fixing the length of the oracle's answers |
| Corollary 1.1 (counting structures is #P-complete) | P (membership via II.6) | no | — | B: hardness correct; membership given II.6 |
| Corollary 10.1 (grey reductions in (H1)) | P | no | — | B: correct; (b) given II.6 |

## Part II — general tools

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Lemmas II.1–II.3 (faces) | P (classical objects, Dirks et al. 2007) | no | C: 147 M pairs of links; 20.7 M two-nick faces | C: correct |
| Lemma II.4 (successor walk; uniqueness of the strand order) | P (re-proves part of the representation theorem of Dirks et al.) | no | C: 18.7 M checks | C: correct |
| Lemmas II.5a, II.5b, Theorem II.5 (exposure; probe strands in general) | P | no | C: 5 400 polynomial identities on 225 systems; au: 12 systems | C: correct; the hypothesis on probe letters is necessary |
| Proposition II.6 (unpseudoknottedness decidable in polynomial time) | P | no | C: 3 686 072 structures of 61 455 systems against all `c!` orders, no disagreement | C: correct |
| Lemma II.7, Corollary II.8 (deletion identities; known) | P | no | C | C: correct |

## Part III — arithmetic of the Boltzmann factor

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Theorem III.1 (transcendence measure of `e^α`) | K: Cijsouw 1974, Theorem 1 | — | — | C: quotation checked against the scanned pages; (TM) follows |
| Theorem III.2 (decoding all level counts from one value) | A: Reinhart–De les Coves 2026, Lemma 42 | no | C: run with the parameters of the proof and an assumed `C`; fails, as it must, at `θ = 2` | C: correct; two slips in "Powers of θ" fixed |
| Corollary III.3, III.4 (red arrows grey at (TM⁺); hardness in the two hard settings) | A | no | C, au: thermometer instances | C: III.3 correct; III.4 had a gap for non-computable `θ`, filled with padded thermometers |
| Theorem III.5 (obstruction at algebraic Boltzmann factors) | P | no | C: the model implemented for six `θ` and seven formulas; au: the example | C: correct; restated in terms of the Boltzmann factor |
| Lemma III.6 (almost every `θ` satisfies (TM)) | P (standard) | no | C: the series numerically | C: correct |
| Corollary III.7 ((H2) at almost every temperature) | A | no | — | C: correct, an existence statement |

## Part IV — indistinguishable strands; status

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Lemma IV.1 (structures of tagged systems) | P | no | C: 39 453 structures of 63 systems; au | C: correct |
| Proposition IV.2 (classes) | P | no | C: 58 systems, classes formed literally; au | C: **false for `τ = A`**; correct for `|τ| ≥ 2` — hypothesis added |
| Lemma IV.3 | P | no | C: 9 systems; au | C: correct |
| Lemma IV.4 (canonical representatives) | P (proof by referee C) | no | C: 7 089 classes | supplied by C; re-read by us |
| Theorem 1-ind, Corollary 10.1-ind | P | no | — | C: correct (the first version over-claimed membership; repaired) |
| Remark: (H2) at `θ = 1` is in FP | P | no | C: 40 strands; au: 6 | C: correct |
| Status table and the two readings (IV.2) | — | — | — | C: three overstatements found and corrected |

## Open

| statement | status |
|---|---|
| (R1)–(R3) in (H2) at Boltzmann factors without (TM), in particular algebraic `θ > 1` | **open**; conjectured true for `θ ≠ 1`; failed approaches F12–F21 |

All referee findings and the responses: `06_reviews/RESPONSE_TO_REVIEWS.md`.
