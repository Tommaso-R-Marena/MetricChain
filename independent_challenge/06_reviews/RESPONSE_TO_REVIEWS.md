# Responses to the referee reports and to the prior-art assessment

The reports were written by AI sessions started by the authoring session, each with an adversarial
brief and without access to the authors' reasoning beyond the proof text.  **Agreement among AI
referees is not external peer review.**  No human has read the proofs or the reports.

| report | scope | outcome |
|---|---|---|
| `REVIEW_A_combinatorics.md` | Part I §1–§4, §6, §7 | no fatal, no major; 3 minor, 7 notes — all addressed below |
| `REVIEW_B_analysis.md` | Part I §5, §8–§10 (reviewed on the version with Theorem 1′ for every real `x`) | no fatal, no major; 2 minor, 7 notes — all addressed in section B |
| `REVIEW_C_parts_II_IV.md` | Parts II, III, IV | see section C |
| `PRIOR_ART_ASSESSMENT.md` | novelty of the main statement and of the four ideas | main statement not found (failed search); three ideas have clear ancestors that the first draft did not credit — addressed below |

---

## A. Referee A (combinatorial part of Part I)

| finding | severity | response | where |
|---|---|---|---|
| 1. `min`/`max` of possibly empty sets in (C3), (C4) and in "free separator" | minor | Accepted.  The statements now say "with `P_U ≠ ∅`" / "with `R_U ≠ ∅`", and a sentence states that (C3), (C4) say nothing about items with `P_U = R_U = ∅`.  "Free T" is reworded so that the two cases are explicit. | Part I, Lemma 3.2 and §3.3 |
| 2. Proposition 7.1 says "structures", proves the statement for unpseudoknotted ones; false as written (`B = (2,3)`, `σ = (2,3)`: 120 fully paired structures, one unpseudoknotted) | minor | Accepted.  The statement now says "unpseudoknotted structures".  The proposition is not used in Theorem 1. | Part I, Proposition 7.1 |
| 3. Some `[X]` tags named scripts that do not test the statement as written; the authors' enumeration library presupposes Lemma 2.1 | minor | Accepted.  Every `[X]` tag of Part I now names the test that checks the statement literally (the referee's scripts where ours did not), and says what our own script checks instead.  The header of Part I states that `bpm_enum.py` only tries orders beginning with strand 0.  Lemma 2.1 now has an `[X]` tag pointing to the referee's test over all `c!` orders, and Lemma 3.5 an `[X]` tag. | Part I, header and the `[X]` lines |
| 4. Two sentences in the necessity of (C2) in the wrong order | note | Accepted; reordered. | Part I, proof of Lemma 3.2 |
| 5. Injectivity of the probe maps uses "a base lies in at most one pair" for type (II) too | note | Accepted; one sentence added. | Part I, proof of Proposition 3.4 |
| 6. Distinguishable strands are essential; the instances are full of identical strands | note | Agreed; this is the convention of [DSW].  The other convention is treated in Part IV (tagged items), which referee C covers. | — |
| 7. Which hypotheses are needed (`w_i ≥ 2` only for Proposition 4.2; equal bins only from 5.4; `x ≠ 0` only) | note | Agreed; the necessity of `w_i ≥ 2` with the referee's example is now recorded after Proposition 4.2. | Part I, Proposition 4.2 |
| 8. Closed form `Ψ_x(a, r; N) = Σ_i C(a, i) C(N + 2r, 2r + i) x^i` | note | Adopted as Lemma 4.1′ (with proof) and used in §8 for the positivity of `Φ` and the running time. | Part I, Lemma 4.1′, §8 |
| 9. Heavy cancellation in Lemma 3.5 | note | Recorded as a remark after Lemma 3.5; it is the reason for exact arithmetic in §8 and for polynomially many bits in §9. | Part I, Lemma 3.5 |
| 10. Letters used with two meanings | note | A paragraph listing them is added to the conventions.  The letters were not renamed, to keep the Lean files, scripts and reports consistent with the text. | Part I, conventions |

The referee's tests are kept in `review_A_code/` with their outputs; they are cited from Part I.

---

## B. Referee B (the analytic lemma, the reductions, the error analysis)

The referee re-derived every step of §5, §8, §9, §10, re-ran the three Lean files in scope, and wrote
independent code (`review_B_code/`).  It found no mathematical error.  It could not, and nobody can,
test Lemma 5.5 numerically in the range `j ≥ J` in which it is stated.

| finding | severity | response | where |
|---|---|---|---|
| 1. In Theorem 1′ / §9 the length of the oracle's answers is not controlled ("a rational `z`" may have exponentially many digits); the sentence "all numbers handled have bit length polynomial" is then unjustified.  Same gap in F3 of the frozen statement | minor | Accepted, with the referee's first repair: the task of Theorem 1′ now asks for an integer `a` with `z = a/2^{q(N)+2}` (exists since `Z ≥ 1`; length polynomial).  §9 states the lengths.  Theorem 1: the oracle returns `Z_x(s)` in lowest terms.  The frozen statement is not edited; a clarification of F3 is recorded in `02_problem/ERRATA_TO_FROZEN_STATEMENT.md` | Part I, Theorem 1′ and §9; errata |
| 2. The `[X]` evidence cited for Lemma 5.5 (`dominance_numerics.py`) is not an instance of setting 5.4 and uses another normalisation | minor | Accepted.  The `[X]` line is replaced by Remark (4) after Lemma 5.5, which cites the referee's computations in the setting of the lemma (`t3`, `t4`, `t4b`), reports what they show, and says that the range `j ≥ J` is out of numerical reach.  The register and the computation README say the same | Part I, Lemma 5.5, Remark (4); `LEAN_REGISTER.md`; `05_computation/README.md` |
| 3. Degenerate input `n = 0`; simple graph assumed in the size bounds | note | Accepted: "if `n = 0` output 1"; "simple bipartite graph, `m ≤ n²`" in Theorem 1 and §8 | Part I, Theorem 1, §8 |
| 4. The precision of Theorem 1′ is `O(N log N)` bits | note | Recorded as Remark (2) of §9, attributed to the referee; not re-derived by us and not used | Part I, §9 |
| 5. `J` is correct but extremely conservative; a growing threshold is necessary; measured decay rate `√x/(2B_0)` | note | Recorded in Remark (4) after Lemma 5.5 and in `08_assessment/SCIENTIFIC_CONSEQUENCES.md`.  No optimisation was attempted | Part I, Lemma 5.5 |
| 6. Notation: `V` re-bound in Lemma 5.3 and Lemma 5.5; two more properties of `ζ` are used; `N_b < 0` does not occur; `q`, `p` used twice | note | Accepted: Lemma 5.3 is stated with a neutral letter `v`; the list "all that is used" now includes `0 < ζ ≤ 1` and `ln(1/ζ) = L′`; a sentence says that `N_b < 0` does not occur for `j ≥ J`; the accuracy in §9 is called `2^{−p′}`; in §10 `x = u/v` | Part I, §5, §9, §10 |
| 7. §10: (b), (c) are generic consequences of hardness; two missing clauses (rounding for rational `x` with an approximate oracle; a-priori bounds for the binary search) | note | Accepted; all three points are now stated in §10 | Part I, §10 |
| 8. The header of Part I cited this report before it existed | note | True at the time of commit `b46a308`.  The header is accurate from the commit that adds the report and this response | Part I, header |
| 9. List of hidden assumptions | note | Agreed with all entries; those that were unstated (simple graph, `n ≥ 1`, answers of polynomial length) are now stated | — |

The referee's observation that `x` enters Theorem 1′ only through finitely many built-in rational
constants, and that nothing in §5 needs `x > 1`, `x ≥ 1` or `x ≠ 1`, agrees with our reading.

---

## P. Prior-art assessment

| point of the assessment | response |
|---|---|
| Main statement (fixed-temperature #P-hardness in (H1); `x = 1`): not found — a failed search | We claim it as new *to the best of two bounded searches* and say so in those words everywhere (Part I §11, `08_assessment/NOVELTY_ASSESSMENT.md`, the manuscript).  The inaccessible thesis of A. Shalaby is named as a risk. |
| Sub-case `x = e^α`: a corollary of [DSW] Theorems 37–38 and Reinhart–De les Coves, Lemma 42 | Stated in Part I §11, qualification (i), and in Part III from the first line. |
| Walls: the trim / trim-complement device of Condon–Hajiaghayi–Thachuk with `E = 1` | Accepted.  Credited in a remark after Lemma 2.2, in Proposition 7.1 and in §11.  The first draft's sentence "we did not find this construction" is replaced by a description of which parts are theirs. |
| Numerical partition reductions exist nearby (Lyngsø; [DSW] Thm 32; Boehmer–Berkemer–Will–Ponty; Maňuch et al.) | Cited in §11 with the model each of them needs. |
| Probes: Valiant 1979, reduction 6; Jerrum 1987; Curticapean 2016 | Accepted.  §11 says that Proposition 3.4 / Theorem II.5 transpose Valiant's device and states the two differences. |
| "Entropic magnification" is the blow-up technique | Accepted.  §11 says that the name is a label for an instance of that technique and that only the domination lemma for strands was not found. |
| Domain-level model: fixed-temperature hardness is a two-line corollary of classical results | Accepted as a qualification (ii) in §11: Theorem 1 is a result for a sequence-level model with the non-crossing constraint, not "the first fixed-temperature hardness result for nucleic acids". |
| Lemma 6.1: counting versions of numerical partition problems are in print | Accepted.  A remark after Lemma 6.1 cites Garey–Johnson, [DSW] Lemma 31 and Bosboom et al., and says why the lemma is nevertheless proved in full. |
| Gaps in `01_literature/SHORTLIST.md` | An addendum to the shortlist lists the sources that the first search missed. |

We re-checked the following quotations of the assessment against the downloaded texts: Valiant's
reduction 6; the sequence design of Condon–Hajiaghayi–Thachuk (`Trm = G^E`, `C^E`, `A^{6E}`, `T^{6E}`,
"or a pseudoknot would form"); Boehmer et al., Theorem 19 and the sentence on the energy model;
Demaine et al., Theorem 23 and the disclaimer about the partition function; Sinclair's Theorem 2.6;
Jerrum 1987 ("any fixed rational number"); Curticapean (apex vertices); Maňuch et al. (3-partition);
Bosboom et al. (#P-completeness of numerical 3DM); Shalaby–Woods ICALP 2025 (the question about
counting structures).  All agree with the assessment.  Sources that the assessor read only in part,
and those neither of us could open (Lyngsø 2004; the theses), are listed in the assessment.
