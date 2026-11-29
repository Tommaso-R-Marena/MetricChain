# Responses to the referee reports and to the prior-art assessment

The reports were written by AI sessions started by the authoring session, each with an adversarial
brief and without access to the authors' reasoning beyond the proof text.  **Agreement among AI
referees is not external peer review.**  No human has read the proofs or the reports.

| report | scope | outcome |
|---|---|---|
| `REVIEW_A_combinatorics.md` | Part I §1–§4, §6, §7 | no fatal, no major; 3 minor, 7 notes — all addressed below |
| `REVIEW_B_analysis.md` | Part I §5, §8–§10 | see section B |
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
