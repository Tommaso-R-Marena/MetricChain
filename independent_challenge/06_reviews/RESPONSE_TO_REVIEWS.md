# Responses to the referee reports and to the prior-art assessment

The reports were written by AI sessions started by the authoring session, each with an adversarial
brief and without access to the authors' reasoning beyond the proof text.  **Agreement among AI
referees is not external peer review.**  No human has read the proofs or the reports.

| report | scope | outcome |
|---|---|---|
| `REVIEW_A_combinatorics.md` | Part I §1–§4, §6, §7 | no fatal, no major; 3 minor, 7 notes — all addressed below |
| `REVIEW_B_analysis.md` | Part I §5, §8–§10 (reviewed on the version with Theorem 1′ for every real `x`) | no fatal, no major; 2 minor, 7 notes — all addressed in section B |
| `REVIEW_C_parts_II_IV.md` | Parts II, III, IV | no fatal, no major in the versions reviewed (one gap that the referee rates major in the first version of Part IV had been repaired by us while the review was running, and the referee checked the repair); 5 minor, 13 notes — all addressed in section C |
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
independent code (`review_B_code/`).  It found no mathematical error.  (An earlier version of this
response, written from a draft of the report, said that Lemma 5.5 could not be tested numerically in
the range `j ≥ J` in which it is stated.  The referee's final report does test it there — `t8`, `t9`,
§3.4 of the report — and so does our script; see the last section of this file.)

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

## C. Referee C (Parts II, III, IV)

The referee re-derived the proofs and wrote independent brute-force code (`review_C_code/`).  The
load-bearing Proposition II.6 (recognition of unpseudoknotted structures), implemented as written, agreed
with the literal definition over all `c!` strand orders on 3 686 072 structures of 61 455 systems.
Theorem III.2 was run with the parameters of the proof (with an *assumed* constant `C`, since Cijsouw's
constant is not known explicitly).

| finding | severity | response | where |
|---|---|---|---|
| 1. Indistinguishable convention: the first version of Part IV claimed (R1) and "#P-complete" for classes of structures without proving that the number of classes is in FP^{#P} or #P | major in v1/v2; repaired in v3 | We had withdrawn "#P-complete" and added Corollary 10.1-ind (Cauchy–Frobenius count) before the report arrived; the referee checked that repair.  The referee also supplied a canonical-representative lemma, with tests, which gives membership in #P.  We re-read its proof, adopted it as Lemma IV.4 with attribution, and restored "#P-complete" in Theorem 1-ind on that basis.  The sentence for real `x` is added to Corollary 10.1-ind | Part IV, Lemma IV.4, Theorem 1-ind, Corollary 10.1-ind |
| 2. Proposition IV.2 is false when the template is the single letter `A` (then it equals an A-probe) | minor | Accepted.  IV.1.1 now assumes `|τ| ≥ 2` and records the counterexample.  No consequence for Theorem 1-ind (`B = jB_0`) | Part IV, IV.1.1 |
| 3. Corollary III.4: for a non-computable `θ` the decoder needs `θ̃`, and an oracle whose precision is tied to the input length gives only a few bits on `CCGG` | minor | Accepted, with the referee's repair: padded thermometers `A^{N−5}CCAGG` (and `(A^{N−1}, T)` for (H1)); Corollary III.4 now has a proof.  "The same holds … by Theorem 1′" is reworded | Part III, Corollary III.3 (thermometer paragraph), Corollary III.4 |
| 4. Reading 1 is per fixed temperature, not uniform in an input `T`; it needs `δ/(k_B T)` algebraic, not only `T` rational; "needs `Θ(n³ log n)` bits" should be "uses" | minor | Accepted in full.  Reading 1 is rewritten with four explicit caveats, including the observation that at *every* temperature some integer-level model (with another quantum) fails | Part IV, IV.2; Part III, Remark (5) after Theorem III.5 |
| 5. "(P4): … a complete answer" is too strong | minor | Accepted; replaced by the precise statement and the list of what is not covered | Part IV, IV.2 |
| 6. Reading 2 drops the complexity assumption | minor | Accepted: "unless #P ⊆ FP" added; and the referee's unconditional statement for reductions that use the model only through the oracle (the twin model `M′_θ`) is added as Remark (4) after Theorem III.5 | Part III, Part IV |
| N1. Admissible probe letter sets in Theorem II.5 | note | Added | Part II |
| N2. One branch of the algorithm of Proposition II.6 never fires | note | Recorded as a remark, with the size of the referee's test | Part II |
| N3. "Powers of θ": `p_0 ≥ 0` is needed; two parenthetical bounds wrong when `2θ_+ < 1` or `2/θ_− < 1` | note | Fixed: `p_0 ≥ 0`; the bound is now derived from `u ≤ T_1`, `1/u ≤ T_1`, `T_1 ≥ 1` | Part III, Theorem III.2 |
| N4. Theorem III.5 for `θ < 1`: no such temperature | note | The theorem is now stated for the function `Σ_S θ^{ε(S)}`, with the translation to temperatures | Part III |
| N5. Title and wording: it is the Boltzmann factor that is algebraic or has a transcendence measure; "α real algebraic" | note | Title and sentence changed | Part III |
| N6. Nearest-neighbour model: association penalty, connected structures | note | Added | Part III §III.1 |
| N7. Legitimacy of `M_θ`; hairpin convention | note | Remark (6) added (`GAAAC` under a minimum-hairpin convention) | Part III |
| N8. `check_tagged.py` does not form classes from the definition | note | The `[X]` line of Part IV now cites the referee's test and says what ours does not test | Part IV |
| N9. `CCGG` relies on ordered pairs; `CCAGG` is convention-free | note | `CCAGG` is now the standard thermometer everywhere | Part III, Part IV, manuscript |
| N10. Theorem 1-ind: form of the queried systems, range of `r`, constants | note | Added to the proof | Part IV |
| N11. Status table: existence-only caveat for generic `θ`; [DSW] Theorems 32/37 needed only for hardness | note | Added to the table | Part IV |
| N12. Conjecture and F17 are expectations | note | They are labelled so; unchanged | — |
| N13. Classical facts not listed in IV.3 | note | Added | Part IV, IV.3 |

**Addendum of referee C** (the referee re-read the revised Parts II–IV against the complete diff and
found no new mathematical error).

| point | response |
|---|---|
| A1. A figure copied from a draft of the report ("39 453 structures of 63 tagged systems") is wrong | Corrected to "39 396 structures of 58 tagged systems" |
| A2. A blank line split the table of dependencies in IV.3 | Fixed |
| A3. A garbled sentence in IV.1.1 | Reworded as the referee proposes |
| A4. Remark (4) after Theorem III.5: [DSW]'s reductions also use the candidate level set | The remark now says "through the oracle and through a candidate level set common to the two models" |
| A5. Lemma IV.4, Remark (4) after Theorem III.5 and the padded thermometers are the referee's own arguments and have not been refereed independently | Stated in the text at each of the three places, in the manuscript, and here.  Only the word "complete" in Theorem 1-ind depends on Lemma IV.4; the hardness statements and the reductions (R1)–(R3) do not |
| A.3. Theorem III.5 is a statement in the bit model | "in the bit model" added to the statement |

## After the reviews: one more check of the lemma that could not be tested

All three referees noted that Lemma 5.5 cannot be tested by enumeration at the size at which it is
used.  Using the closed form of Lemma 4.1′ (which is due to referee A), the conclusion of the lemma —
and the final rounding step of the algorithm — can be evaluated numerically at the algorithm's own
scaling factor from the formula of Proposition 4.2: `05_computation/check_domination_at_threshold.py`
(four instances, among them the reduction instances of a three-edge graph and of `K_{2,2}`; five values
of `x`; `j` up to `10^{35}`).  The non-exact assignments weigh less than `e^{−10^{10}}` of one exact
assignment in every case and the rounding returns the correct number of perfect matchings.

When this section was first written no referee had seen the script.  The final report of referee B
(§3.4, §5.3) contains an independent evaluation of the same kind, done before the referee read our
script — exact at `x = 1`, the same bracket at `x ≠ 1`, three graphs with `n = 2`, `x` from `1/100` to
`100`, all `j` from 1 to beyond `J` — and a check of our code; the two computations agree to all
printed digits at the seven common parameter sets.  The referee's addendum also found three
inaccuracies in our text, now corrected: a sentence in Remark (4) of Lemma 5.5 that still quoted the
draft ("cannot be observed in its own range"); Remark (5) listed five values of `x` for `K_{2,2}`,
which was run at `x = 1, 2` only; and the docstring of the script claimed a Stirling error "far below
1e-30 for n ≥ 30", which is true only for `n ≳ 1000` (the script now uses exact factorials below
`n = 2000`; no result changes).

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
