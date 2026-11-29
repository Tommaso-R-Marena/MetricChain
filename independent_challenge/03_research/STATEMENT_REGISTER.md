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
| Lemma 5.5 (domination) | P | part (inputs and last step) | B: every step at moderate `j`; the true ratio for `j ≤ 6000`.  **Not testable for `j ≥ J`** | B: every inequality and constant correct |
| Lemma 6.1 (matchings → exact packings) | P | part (arithmetic core) | A: 430 graphs; au | A: correct |
| Proposition 7.1 (maximum structures = exact packings) | P | no | A: 12 systems; au | A: correct after adding "unpseudoknotted" |
| **Theorem 1** (#P-hardness of `Z_x`, rational `x`, exact oracle) | P | no | B: the two halves separately; no end-to-end run possible | B: correct |
| **Theorem 1′** (every real `x`, approximate oracle) | P | no | B: bounds of §9; pipeline for `m = 1` | B: correct after fixing the length of the oracle's answers |
| Corollary 1.1 (counting structures is #P-complete) | P (membership via II.6) | no | — | B: hardness correct; membership given II.6 |
| Corollary 10.1 (grey reductions in (H1)) | P | no | — | B: correct; (b) given II.6 |

## Part II — general tools

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Lemmas II.1–II.3 (faces) | P (classical objects, Dirks et al. 2007) | no | — | C |
| Lemma II.4 (successor walk; uniqueness of the strand order) | P (re-proves part of the representation theorem of Dirks et al.) | no | — | C |
| Lemmas II.5a, II.5b, Theorem II.5 (exposure; probe strands in general) | P | no | au: 12 systems | C |
| Proposition II.6 (unpseudoknottedness decidable in polynomial time) | P | no | C | C |
| Lemma II.7, Corollary II.8 (deletion identities; known) | P | no | — | C |

## Part III — arithmetic of the Boltzmann factor

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Theorem III.1 (transcendence measure of `e^α`) | K: Cijsouw 1974, Theorem 1 | — | — | C (quotation) |
| Theorem III.2 (decoding all level counts from one value) | A: Reinhart–De les Coves 2026, Lemma 42 | no | — | C |
| Corollary III.3, III.4 (red arrows grey at (TM⁺); hardness in the two hard settings) | A | no | au: thermometer instances | C |
| Theorem III.5 (obstruction at algebraic Boltzmann factors) | P | no | au: the example `TCAAAA`/`ATCG` | C |
| Lemma III.6 (almost every `θ` satisfies (TM)) | P (standard) | no | — | C |
| Corollary III.7 ((H2) at almost every temperature) | A | no | — | C |

## Part IV — indistinguishable strands; status

| statement | proof | Lean | computation | referee |
|---|---|---|---|---|
| Lemma IV.1, Proposition IV.2, Lemma IV.3 (tagged systems) | P | no | au: 4 + 47 + 9 comparisons | C |
| Theorem 1-ind (Theorems 1, 1′ for indistinguishable strands) | P | no | — | C |
| Remark: (H2) at `θ = 1` is in FP | P | no | au: 6 strands | C |
| Status table IV.2 | — | — | — | C |

## Open

| statement | status |
|---|---|
| (R1)–(R3) in (H2) at Boltzmann factors without (TM), in particular algebraic `θ > 1` | **open**; conjectured true for `θ ≠ 1`; failed approaches F12–F21 |

The outcome of referee C is recorded in `06_reviews/REVIEW_C_parts_II_IV.md` and in
`06_reviews/RESPONSE_TO_REVIEWS.md`, section C.
