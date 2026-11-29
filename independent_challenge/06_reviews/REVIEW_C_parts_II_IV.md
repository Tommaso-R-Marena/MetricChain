# Review C — Parts II, III, IV (general tools; arithmetic of the Boltzmann factor; indistinguishable strands and status)

**This report was written by an AI referee session.  It has been read by no human.**

Reviewed files (in `04_proofs/`):

| file | version reviewed | lines |
|---|---|---|
| `PART_II_general_tools.md` | md5 `6abe1ac611d4f362fdc6c10fd984b1df` (unchanged during the review) | 236 |
| `PART_III_arithmetic.md` | md5 `c5b50cc099376670cc7a551f7d19edb2` (unchanged during the review) | 322 |
| `PART_IV_status.md` | **edited twice by the authors while I was reviewing.**  I read three versions: v1 (13 162 bytes), v2 (md5 `48cc8246…`, 192 lines: adds F17 and the Conjecture), v3 (md5 `07358ebc57cb6df2c2dd0dc78900d55a`, 203 lines: restricts Theorem 1-ind to hardness and adds Corollary 10.1-ind). | 203 |

**While this report was being written the authors revised all three files again in response to it** (v4:
Part II md5 `faab734a…`, Part III md5 `9f13b007…`, Part IV md5 `f7b16f39…`; copies in
`review_C_code/reviewed_snapshot_v4/`).  §1–§4 describe the versions in the table above; **§5 (Addendum)
says what v4 changes, whether each change is right, and what is new in it.**

Line numbers below refer to the copies saved in `06_reviews/review_C_code/reviewed_snapshot/` (Part IV = v3).
Part I was taken as given (it changed during the review too — md5 `e8243fb7…`, 873 lines at the end; I
checked that every statement of Part I that Parts II–IV cite still exists with the content they use).
Sources consulted as data: the text conversion of [DSW] (arXiv:2506.19756), Cijsouw 1974 (text conversion
**and** the scanned pages 163–164 of the PDF, because the conversion drops the displayed formulas),
Reinhart–De les Coves (arXiv:2610.39731, Lemma 42 and its proof), the frozen problem statement §3, §6–§8.

**Bottom line.**  I tried to break every statement, by re-deriving each proof and by brute force written
from the definitions (my code shares nothing with the authors' or the other referees').

* **No FATAL finding.  No MAJOR finding in the versions listed above.**
* The load-bearing **Proposition II.6 is correct**: the algorithm, implemented exactly as written, agrees
  with brute force over all `c!` strand orders on **3 686 072 structures of 61 455 systems, with no
  disagreement**.  Lemmas II.1–II.5b, Theorem II.5, II.7, II.8 are correct as stated.
* **Theorem III.2 is correct**; every constant checks.  Theorem III.1 is quoted accurately and (TM) follows
  from it.  Theorem III.5, Lemma III.6, Corollaries III.3, III.7 are correct.  Corollary III.4 is correct
  but its proof is incomplete when `θ` is not computable (Finding 3).
* **Proposition IV.2 is false as stated** in a degenerate case (`τ = "A"`, Finding 2); it is correct, and
  correctly used, whenever `|τ| ≥ 2`.
* The one serious gap I found — v1/v2 of Part IV claimed (R1) and "#P-complete" in the indistinguishable
  convention with no proof that the number of *classes* is in #P or FP^{#P} — **was repaired by the authors
  during the review** (v3: Corollary 10.1-ind by the Cauchy–Frobenius count).  I checked that repair; it is
  correct.  I also supply and test a canonical-representative lemma that settles the point v3 leaves open
  ("#P-complete" does hold in that convention): Finding 1.
* The remaining findings are five MINOR points (one false statement in a degenerate case, one proof gap,
  three overstatements in the status section) and thirteen NOTES.

---

## 1. Verdict table

"Correct" = correct as stated, proof complete.  Numbers in the last column are from my own runs (§3).

### Part II

| # | Statement | Verdict | Justification / test |
|---|---|---|---|
| 1 | Lemma II.1 | **correct** | Case analysis re-done (`q = b`, `q` unpaired, `q` paired). |
| 2 | Lemma II.2 (faces = classes of unseparated links) | **correct** | Induction re-done; the conjugation `σ′∘ι = ι∘σ` checked in the four cases `p = a`, `a < p < b−1`, `p = b−1`, and `b = a+1`.  Brute force: 147 492 444 pairs of links, all structure/order pairs with a non-crossing order. |
| 3 | Lemma II.3 | **correct** | 20 662 220 two-nick faces, never a bond/pair across; 793 484 connected (structure, order) pairs, never two nicks on a face. |
| 4 | §II.2: unpseudoknotted ⇔ each complex is | **correct** | Trivial both ways. |
| 5 | Lemma II.4 (successor walk; uniqueness of the cyclic order) | **correct** | `σ^{−1}(p) = τ(p) − 1` and the induction `q_l = τ(p_l)` re-done.  18 738 844 checks: for every complex and every non-crossing order, `succ` = cyclic successor in the induced order. |
| 6 | Lemma II.5a (exposure is intrinsic) | **correct** | 19 018 checks on 4 651 structures (3 640 hidden unpaired bases occurred), both statements. |
| 7 | Lemma II.5b (hypothetical probes) | **correct** | 66 216 (structure, set of ≤ 3 target bases) cases, all orders of `s⁺`. |
| 8 | Theorem II.5 (probe strands) | **correct** | 5 400 polynomial identities on 225 systems, all eight admissible letter sets, up to three probes.  The hypothesis "no two probe letters complementary" is necessary and is the only one needed (Finding N1). |
| 9 | Remarks (1), (2), (3) after II.5 | **correct** | Remark (1): 1 350 identities; Remark (3): 18 200 attempts to pair a hidden base with a base of an added strand of length 2 or 3, all pseudoknotted. |
| 10 | **Proposition II.6** (recognition in polynomial time; #P and NP consequences) | **correct** | See §3.1.  One branch of the algorithm is dead (Finding N2). |
| 11 | Lemma II.7, Corollary II.8, the averaging remark | **correct** | 1 030 single deletions, 632 + 179 instances of II.8. |

### Part III

| # | Statement | Verdict | Justification / test |
|---|---|---|---|
| 12 | §III.1 integer-level models; BPM, BPS are such, `K = n/2`, `h = n log_2 n` | **correct**; the sentence on the nearest-neighbour model is incomplete | Finding N6. |
| 13 | (TM) fails for every algebraic `θ`; holds for `e^α` | **correct** (read "α real algebraic") | Finding N5. |
| 14 | Theorem III.1 (quotation of Cijsouw) and "(TM) follows" | **correct** | Checked against the scanned pages: definition `∣P(σ)∣ > f(N, H)` "for all non-constant polynomials `P` of degree at most `N` and with integral coefficients of absolute values at most `H`"; Theorem 1: `exp{−C_4 N² S}`, `S = N + log H`, `C_4 = C_4(α) > 0` effectively computable, `α` any non-zero algebraic number.  (TM) follows with `C := max(1, C_4)` (real `H`: use `⌊H⌋`).  Height = maximum modulus of the coefficients in both texts. |
| 15 | Rational temperatures and exact SI constants (lines 63–66) | **correct** | `N_A k_B = 8.31446261815324 J/(mol K)` exactly, `1 kcal_th = 4184 J` exactly. |
| 16 | **Theorem III.2** (decoding) | **correct** | Every constant re-derived (§A.1).  Two harmless slips in "Powers of θ" (Finding N3).  Run with the parameters of the proof and an *assumed* `C` (§3.3). |
| 17 | Corollary III.3, items 1, 2 | **correct** | Conversions between the relative error of F3 and the absolute error `2^{−p*}` cost `h + K log_2 max(θ, 1/θ) + O(log K)` bits. |
| 18 | Thermometer paragraph (lines 153–161) | **correct** in the oracle model F3 | `PF(CCGG) = 6 + θ` under [DSW]'s definitions (pairs are tuples `(i, j)`, `i < j`); enumeration §3.3.  See Findings 3, N9. |
| 19 | Corollary III.4 | **correct, proof has a gap** | For a non-computable `θ` with (TM) the reduction must read `θ̃` from an oracle whose precision is tied to the input length; this needs a *padded* thermometer.  Filled in Finding 3. |
| 20 | Remark on the nearest-neighbour model (lines 170–178) | correct as far as I checked (the `lcm` argument); not load-bearing | — |
| 21 | **Theorem III.5** (obstruction) | **correct** for `θ ≥ 1`; for `θ < 1` "the temperature with `e^{δ/(k_B T)} = θ`" does not exist | Steps 1–5 re-derived; model implemented and enumerated for six values of `θ` (§3.3).  No hidden use of the encoding of reals (§A.3).  Findings N4, N7. |
| 22 | Remarks (1)–(3) after III.5; the example `TCAAAA` / `ATCG` | **correct** | Enumeration: `1 + 4x`, `1 + 2x + x²`, both `9` at `x = 2`. |
| 23 | **Lemma III.6** (metric) | **correct** | Line by line in §A.2. |
| 24 | Corollary III.7 | **correct** given [DSW] Theorem 32; existence statement only (the authors say so, lines 310–311) | Null sets are preserved by the diffeomorphism `T ↦ e^{1/(k_B T)}`. |
| 25 | Summary table III.5 | **consistent with the proofs** | Title of Part III overstates (Finding N5). |

### Part IV

| # | Statement | Verdict | Justification / test |
|---|---|---|---|
| 26 | IV.1.1: list (I)–(IV) of complementary pairs; "items pairwise different, different from `τ` and from the probes" | **correct** — but `τ` itself can equal an A-probe | My enumeration asserts that no other pair type occurs.  Finding 2. |
| 27 | Lemma IV.1 | **correct** | Sufficiency order re-derived case by case (§A.4); 39 453 structures of 65 tagged systems: (C1)–(C3), (C4′) ⇔ unpseudoknotted, no exception. |
| 28 | **Proposition IV.2** | **false as stated** when `m = 1`, `B_1 = 1`, `s ≥ 1` (counterexample below); **correct** when `τ` has at least two bases | 58 non-degenerate systems agree; 5 degenerate counterexamples.  Finding 2. |
| 29 | Lemma IV.3 | **correct** (given IV.2) | Re-derived; exact identity on brute-force `Z^ind` for 9 systems (up to 11 strands), and as an algebraic identity for 300 random `Q`. |
| 30 | Theorem 1-ind (v3: Theorems 1, 1′ and the hardness part of Corollary 1.1 with `Z^ind`) | **correct** | `Q(m−1, 0)` is the same number; coefficient bound re-derived (`∣κ∣ ≤ 2X′^{m+Γ+W}`).  Findings 1, N10. |
| 31 | Remark (tagged systems in the distinguishable convention) | **correct** | Same 58 systems with `g` in place of `ĝ`. |
| 32 | Corollary 10.1-ind (new in v3) | **correct** | The count of pairs `(γ, S)` with `γ·S = S` is a #P function and `Γ_s` acts on the structures of `Ω(s)` with `K` pairs; checked numerically in 976 cases. |
| 33 | Status table, row (H1) every `x > 0` | **supported** (given Part I), in v3 also for both strand conventions | — |
| 34 | Status table, rows (H1) with (TM), (H2) with (TM), integer-level with (TM⁺) | **supported**; existence-only for generic `θ` | Finding N11. |
| 35 | Status table, rows (H2) without (TM), (H2) `θ = 1`, integer-level `θ` algebraic, trivial settings | **supported** | `θ = 1` count formula verified on 40 random strands. |
| 36 | "(P4): … a complete answer" (line 135) | **overstated** | Finding 5. |
| 37 | Reading 1 (lines 157–165) | **overstated / ambiguous** | Finding 4. |
| 38 | Reading 2 (lines 166–172) | correct with the complexity assumption that is omitted | Finding 6. |
| 39 | Conjecture (lines 146–151), pointer to F17 | labelled as a conjecture; fine | Finding N12. |
| 40 | IV.3 table of dependencies | accurate; a few classical facts used are not listed | Finding N13. |

---

## 2. Findings

No FATAL finding.  No MAJOR finding in the versions reviewed (the gap described in Finding 1 was MAJOR in
v1/v2 of Part IV and is repaired in v3).

### Finding 1 — (was MAJOR in v1/v2; repaired in v3; one open remark of v3 can be closed) — membership for the indistinguishable convention

*Location.*  `PART_IV_status.md`, Theorem 1-ind (v1/v2: "Theorems 1 and 1′ and Corollary 1.1 of Part I
hold with `Z^ind_x`"), status table row 1 and (P1) ("in both strand conventions"); v3 lines 70–72, 86–94.

*Problem in v1/v2.*  Corollary 1.1 contains "#P-complete", and (R1) `#SSEL ≤_T PF` needs the number of
*classes* with `K` pairs to be in FP^{#P}.  Proposition II.6 gives this only for labelled structures.
Nothing in v1/v2 proved it for classes, so "(R1) in both strand conventions" was unsupported.

*Status in v3.*  Theorem 1-ind now claims hardness only, and the new Corollary 10.1-ind obtains (R1) from
`#classes = |Γ_s|^{−1} · #{(γ, S) : γ ∈ Γ_s, S ∈ Ω(s), |S| = K, γ·S = S}`.  This is correct: `Γ_s` acts on
`{S ∈ Ω(s) : |S| = K}` (a permutation of equal strands transports orders, hence non-crossing), the pairs
`(γ, S)` are polynomial-size certificates checkable by Proposition II.6, and `|Γ_s|` is a product of
factorials.  (I verified the count identity numerically, 976 cases; it is Burnside's lemma.)

*The remark v3 leaves open* (line 71–72: "Whether counting the classes … is in #P is not addressed: it
would need a polynomial-time canonical representative of a class") *can be closed.*

> **Lemma C.1.**  There is a polynomial-time map `S ↦ S_can(S)` on `Ω(s)` such that `S_can(S)` lies in
> the class of `S`, and `S_can(S) = S_can(S′)` iff `S`, `S′` are in the same class.  Hence the number of
> classes with `K` pairs equals `#{S ∈ Ω(s) : |S| = K, S = S_can(S)}`, a #P function, and counting the
> classes of unpseudoknotted structures is #P-complete.
>
> *Proof.*  The map `succ` of Lemma II.4 is defined from `S` alone, so `succ_{f(S)} ∘ f = f ∘ succ_S` for
> every sequence-preserving permutation `f` of the strands; on each complex it is a cyclic permutation
> (Lemma II.4).  For a complex `K` and a strand `Y ∈ K` let `code_Y(K)` be the list of the words of
> `Y, succ(Y), succ²(Y), …` together with the pairs of `K` written as `((slot, position), (slot,
> position))`, slot = index in this list; `code(K) := min_Y code_Y(K)` and `inv(S)` := the sorted list of
> the codes of the complexes.  If `S′ = f(S)` then `code_Y(K) = code_{f(Y)}(f(K))`, so `inv` is a class
> invariant.  If `inv(S) = inv(S′)`, matching complexes with equal codes slot by slot is a
> sequence-preserving bijection of the strands that carries `S` to `S′`.  Define `S_can` from `inv(S)` by
> giving the slots, in order, the smallest unused strand index with the required word.  ∎

Tested (`test_ind_membership.py`): 317 systems with repeated strands (260 with a non-trivial `Γ_s`),
22 860 unpseudoknotted structures, 7 089 classes computed literally (minimum over all sequence-preserving
permutations): `inv` separates exactly the classes, and exactly one member of each class is its own
canonical representative.

*Residual remark.*  Corollary 10.1-ind is stated through Corollary 10.1, i.e. for rational `x`; for real
`x` it needs the paragraph after Corollary 10.1 with Theorem 1′ in its `Z^ind` form.  One sentence.

### Finding 2 — MINOR — Proposition IV.2 is false when the template is the single letter `A`

*Location.*  `PART_IV_status.md` lines 22–25, 48–57.  The parameters are "as in Part I §3.1" (`m ≥ 1`,
`B_b ≥ 1`), and the proof begins "The only strands with equal sequences are the C-probes among themselves
and the A-probes among themselves."  For `m = 1`, `B_1 = 1` the template is `τ = A`, the same strand as
an A-probe.

*Counterexample.*  `𝒮^tag((1); (1); 0, 1)` = strands `A` (template), `TG`, `A` (probe).  Labelled
structures: `∅`, `τ–T`, probe–`T`.  Classes: `∅` and "an `A` paired with the `T`", so `Z^ind = 1 + x`.
The formula gives `ĝ_0(1)·ĝ_1(1) + x·ĝ_0(1)·ĝ_1(0) = 1 + 2x`.  Further cases in
`out_test_IV.txt`: `(B; w; r, s) = ((1); (1); 1, 1)`: `1 + 2x + x²` against `1 + 3x + 2x²`;
`((1); (2); 1, 2)`: `1 + 3x + 3x² + x³` against `1 + 5x + 7x² + 3x³`.  (The distinguishable formula of
the Remark is right in all of them.)

*Consequence.*  None for Theorem 1-ind (`B = jB_0` is huge).  *Repair:* assume `|τ| ≥ 2` (i.e. `m ≥ 2`
or `B_1 ≥ 2`) in IV.1.1, and say in line 24–25 that `τ` differs from the probes under this assumption.

### Finding 3 — MINOR — Corollary III.4 (and the hardness sentence of III.7): where does `θ̃` come from?

*Location.*  `PART_III_arithmetic.md` lines 163–168, 303–308.

*Problem.*  Corollary III.4 assumes only (TM) and asserts that approximating `PF(s, T, BPS)` "to within
`2^{−p*(n/2, n log_2 n)}`" is #P-hard.  The decoder of Theorem III.2 also needs `θ̃` to within
`2^{−p**(K, h)}`, and `p** > p*`.  If `θ` is computable this is free; if it is not (and (TM) holds for
almost every `θ`, most of them non-computable) the reduction must get `θ̃` from the oracle.  In the task
of Corollary III.4 the oracle's accuracy on an input of length `n′` is `2^{−p*(n′/2, n′ log_2 n′)}`: on
`CCGG` it returns `p*(2, 8)` bits and no more.  The thermometer paragraph covers only the oracles of F3,
where the precision is a separate input.  The proof given ("because the number of structures with a given
number of stackings is #P-complete") does not mention this.

*Repair.*  Use padded thermometers: for `N ≥ 5` the strand `A^{N−5} CCAGG` has no `T`, so its only
structures are those of `CCAGG`, and `PF = 6 + θ`.  Query it with `N` so large that
`p*(N/2, N log_2 N) ≥ p**(n/2, n log_2 n) + 3 + log_2(6 + θ_+)`; `N` is polynomial in `n` because
`p*(N/2, ·) ≥ N` and `p**` is a polynomial.  For (H1) the padded thermometer is `(A^{N−1}, T)`, as in
Part I §9.  Also: "The same holds for `PF(s, T, BPM)` … by Theorem 1′" — Theorem 1′ gives hardness for
*its own* polynomial `q` and relative accuracy, not for `2^{−p*}`; say "the analogous statement".

### Finding 4 — MINOR — Reading 1 is per-temperature, not uniform in an input `T`; and it needs `δ/(k_B T)` algebraic, not just `T` rational

*Location.*  `PART_IV_status.md` lines 157–165.

(a) The sentence calls rational `T` "the natural bit-model reading of 'Input: … a temperature `T`'" and
concludes in bold that all three red arrows can be made grey.  What Corollary III.3 gives is, **for each
fixed** rational `T`, a reduction with `C = C_4(δ/(k_B T))` and bounds `θ_±` built in.  If `T` is an
input, nothing is proved about the dependence of the running time on the bit length of `T`: Cijsouw's
theorem says only that `C_4(α)` is effectively computable (and that it "will be chosen very large").  The
paragraph makes exactly this caveat for a quantum that shrinks with the input, and omits it for `T`.
*Repair:* "for every fixed rational `T`"; add that uniformity in `T` is not claimed.

(b) "for every integer-level energy model with a fixed quantum" is true only if `δ/(k_B T)` is a non-zero
algebraic number; the parenthesis "energy unit rational" has to be read as "the quantum `δ` is rational".
The dichotomy of Part III is in `θ = e^{δ/(k_B T)}`, not in `T`.  For **every** temperature `T_0 > 0`,
rational or not, Theorem III.5 with `θ = 2` and the quantum `δ := k_B T_0 ln 2` is a
temperature-independent integer-level model, with irrational real energy levels — which [DSW]
Definition 6 allows — for which (R1) fails at `T_0` unless #P ⊆ FP (the level being passed to #SSEL by
its integer index `ε`).  So a rational temperature alone does not make the model-independent question
positive; what matters is that the levels are algebraic multiples of `k_B T`.  This should be said where
Reading 1 is stated; otherwise "temperature rational ⇒ everything grey for every model" is read into it.

(c) "needs partition-function values with `Θ(n³ log n)` correct bits": this is the precision that *this*
reduction requests (`p* ≈ (C/ln 2)·n²·(n + ln H*)`, `ln H* = Θ(n log n)`), with the unknown constant
`C_4(α)` as a factor; it is an upper bound for this method, not a lower bound.  "uses", not "needs".

### Finding 5 — MINOR — "(P4): … has a complete answer" is too strong

*Location.*  `PART_IV_status.md` lines 135–137.  What is proved: (i) for `θ` with (TM⁺), grey reductions
for every **integer-level** model with that quantum (levels in `δ·ℤ`, polynomially bounded, temperature
independent); (ii) for `θ` with (TM) but not computable, only for models that have a thermometer
instance; (iii) for algebraic `θ`, failure for one contrived model, conditionally.  Not covered: models
whose levels are not in a lattice `δ·ℤ` (two incommensurable loop energies, real-valued parameters, the
nearest-neighbour model with its symmetry term in general), models with a quantum depending on `n`,
non-computable (TM)-numbers for models without thermometer, and transcendental `θ` without (TM).  The
frozen statement's "model-agnostic form" asks for a characterisation of pairs (temperature, class of
models); what is given is a dichotomy for one class.  *Repair:* "has an answer for integer-level models
with a fixed quantum: yes at (TM⁺), no (conditionally) at algebraic `θ`".

### Finding 6 — MINOR — Reading 2 drops the complexity assumption

*Location.*  `PART_IV_status.md` lines 168–170: "**no for general energy models at algebraic `θ`**
(Theorem III.5), so that no model-independent magnification-free reduction can exist".  Theorem III.5 is
conditional (unless #P ⊆ FP; unless P = NP); the sentence is not.  Either add the assumption, or make it
unconditional for reductions that access the model only through the oracle, which is true and easy: let
`M′_θ` be `M_θ` with "`φ(a)` is true" replaced by "false" everywhere.  Then `PF_{T,M′_θ} = PF_{T,M_θ}` on
every strand (because `q⁺(θ) = q⁻(θ)`), while `#SSEL(·, −δe*)` differs on every well-formed strand with
satisfiable `φ`; a reduction that does not look inside the model returns the same answer for both.

### Notes

**N1 (Theorem II.5, admissible probe letters).**  The admissible sets are the four singletons and
`{A, C}`, `{A, G}`, `{T, C}`, `{T, G}`; so `h ≤ 2`.  Independence of the probes — of the same letter and
of different letters — is exactly the "if" part of Lemma II.5b, which does not involve letters; the only
place where letters enter is "two probes are never complementary".  With complementary probe letters the
formula is false (`s = (G)`, probes `A`, `T`: `Z = 1 + x`, formula `1`) and Remark (1) is the right
replacement (verified).  The system `s` may itself contain one-letter strands equal to the probes.

**N2 (Proposition II.6, line 195–196).**  "if a walk makes `n` steps without reaching a first base,
reject" never happens, for any structure, pseudoknotted or not: `q ↦ τ(pred(q))` is injective on the
non-first bases and `q_0 = τ(ν)` has no predecessor under it (`ν` is a last base), so the `q_i` are
pairwise distinct and the walk ends within `n` steps.  For the same reason `succ` is always a permutation
of the strands.  In 3 686 072 runs the branch fired 0 times; rejections were "not cyclic" (787 618) and
"crossing in the tested order" (360 840).  The second number shows that the final non-crossing test is
needed.

**N3 (Theorem III.2, "Powers of θ", lines 101–106).**  (i) `p_0` must be chosen `≥ 0`: if `θ_− ≥ 4` the
text allows `p_0 = −1`, and then `A K T_1^{K+1} 2^{−p**} ≤ 2^{−p_0}/2 = 1`, not `1/2`.  (At 37 °C with
`δ = 1 kcal/mol`, `θ ≈ 5.07`, so this is not academic.)  (ii) The parenthetical bounds
`e u^{e−1} ≤ K(2θ_+)^K` and `|e| u^{−|e|−1} ≤ K(2/θ_−)^{K+1}` are wrong when `2θ_+ < 1`, resp.
`2/θ_− < 1`; the bound actually used, `K·T_1^{K+1}` with `T_1 ≥ 1`, is right.

**N4 (Theorem III.5, statement).**  For `0 < θ < 1` there is no `T ∈ (0, ∞)` with `e^{δ/(k_B T)} = θ`
when `δ > 0`; that case is the case `1/θ` with `ε` replaced by `−ε`.  State the theorem for `θ ≥ 1`, or
in terms of the function `s ↦ Σ_S θ^{ε(S)}`.

**N5 (wording in Part III).**  Title: "at transcendental temperatures … at algebraic ones".  It is the
Boltzmann factor `θ`, not the temperature, that is transcendental or algebraic; "transcendental" should be
"with a transcendence measure of type (TM)" (Liouville numbers are transcendental and excluded); and see
Finding 4(b).  Line 52–53: "It holds for `θ = e^α`, `α ≠ 0` algebraic" — real algebraic.

**N6 (§III.1, lines 36–38).**  For the nearest-neighbour model also `ΔG^assoc ∈ δ·ℤ` is needed (it is not
a loop energy), and the ensemble is that of connected structures.

**N7 (Theorem III.5, legitimacy of `M_θ`).**  `M_θ` is an energy model in the sense of [DSW] Definition 6,
which allows any real function of `(s, S, T)`, and it has a constant-size candidate level set
(Definition 12), so [DSW] Theorem 22 applies to it.  It uses [DSW]'s convention that any `i < j` may pair
(the pair inside `GAC` closes a hairpin with one unpaired base); under a minimum-loop convention use
`GAAAC`.  The conclusion has the right quantifiers: one model, all polynomial-time Turing reductions,
"unless #P ⊆ FP" — in the bit model F3 (§A.3); the statement should name the model.  The claim "for `θ ≠ 1` the magnified reductions do exist" is [DSW] Theorem 22 in
[DSW]'s exact-real model; the displayed `PF_j` is right.

**N8 (Proposition IV.2, the tag `[X]`).**  `05_computation/check_tagged.py` does not compute classes from
the definition: `Z_indist` *defines* the class of a structure as the triple (core, set of C-sites, set of
A-sites), which is the statement of the proof, and fixes the template first.  It therefore tests "which
triples occur" (Lemma IV.1), not the identification, and would not see Finding 2.  My test applies all
sequence-preserving permutations of the strands.

**N9 (thermometer `CCGG`).**  `PF(CCGG) = 6 + θ` relies on [DSW] writing pairs as tuples `(i, j)`, `i < j`
([DSW] §2.1): for the adjacent pair `(2, 3)` the tuple `(3, 2)` is not a pair, so it does not stack with
itself.  Read with unordered pairs the level counts would be `{0: 5, 1: 1, 2: 1}`.  `CCAGG` gives `6 + θ`
under either reading and under "no adjacent pairs"; I would use it as the standard thermometer.

**N10 (Theorem 1-ind).**  (i) The second sentence of Theorem 1 (form of the queried systems) changes:
items are `T^w G^i`.  (ii) Only `r ∈ {m − 2 + Γ, m − 1 + Γ}` is needed, `2(W + 1)` calls; the range
`0 ≤ r ≤ m − 1 + Γ` is harmless.  (iii) The coefficient of `Z(i′, s)` in Lemma IV.3 is
`±x^{−(m−1+Γ)−s}(1 + x^{−1}[s < W])`, so `|κ| ≤ 2X′^{m+Γ+W}` and `|κ′| ≤ 2(m + Γ + W)X′^{m+Γ+W+1}`; in §9
`N_0` becomes `3mB + 2m + 2Γ`, and `Z^ind ≤ Z` keeps bound (i).

**N11 (status table).**  The rows "(H1)/(H2), `θ` with (TM)" say "grey" without the caveat of lines
310–311 of Part III (existence only; for a generic `θ` neither `C` nor the algorithm can be named).  The
caveat belongs in the table.  "[DSW] Theorem 37" in row 2 and "Theorem 32" in row 3 are needed for the
hardness of PF, not for the reductions (R1)–(R3).

**N12 (Conjecture and F17).**  "`θ = 1` is the only point where the sum collapses to a closed form" is an
assertion; F17 is a heuristic about "every sum we know how to access".  Both are labelled as expectation;
keep it that way in any summary.

**N13 (IV.3).**  Not listed: polynomial-time approximation of real algebraic numbers and of `e^α`
((TM⁺), Theorem III.5(1)); Liouville's inequality (Remark (2) after III.5); [DSW] Lemma 21 (`h(n)`);
Burnside's lemma (Corollary 10.1-ind).  All classical.

---

## 3. What was verified by computation, and what was not

All code: `06_reviews/review_C_code/`, Python 3 standard library, exact integer/rational arithmetic.
Unpseudoknottedness by brute force means: the literal crossing test of Part I §1.1 over **all** `c!`
orders (no rotation lemma), unless stated.

### 3.1 Proposition II.6 and Lemmas II.2–II.4 (`test_II6.py`)

| run | systems | structures | unpseudoknotted | disagreements |
|---|---|---|---|---|
| 29 special systems (identical strands, strands without pairs, self-paired strands, 1–6 strands) | 29 | 18 167 | 6 869 | 0 |
| exhaustive: every strand over ACGT of length ≤ 7; all 2-strand systems of total length ≤ 6; 3 strands ≤ 5; 4 strands ≤ 5; all systems over `{A, T}` with 2–5 strands of length ≤ 5 and ≤ 8 bases in total | 39 926 | 682 394 | 527 896 | 0 |
| random, seed 20261129: 2–6 strands, 6–11 bases, alphabets ACGT / AT / CG / three letters / AATTCG | 1 500 | 217 992 | 148 564 | 0 |
| random, seed 777, same distribution | 20 000 | 2 767 519 | 1 854 285 | 0 |
| **total** | **61 455** | **3 686 072** | **2 537 614** | **0** |

2 368 412 of the structures have at least two complexes; 2 217 851 contain a pair inside a strand; 21 846
systems are single strands.  The same runs check Lemmas II.2, II.3, II.4 on every (structure, non-crossing
order) pair — in the special and ACGT-exhaustive parts for all systems, in the `{A, T}`-exhaustive part up
to 4 strands, in the random part up to 4 strands and 9 bases (counts in the verdict table).

### 3.2 Probes and deletion (`test_II5.py`)

225 systems (25 fixed, 200 random; 1–3 strands, ≤ 8 bases, plus up to 3 probes, so up to 6 strands, all
orders): numbers in the verdict table, rows 6–9 and 11.  No failure.

### 3.3 Part III (`test_III.py`)

* Enumerations: `CCGG`, `CCAGG`, `CCAAAGG` (with and without a minimum hairpin size): level counts
  `{0: 6, 1: 1}`; `(A, T)`: `1 + x`; `TCAAAA`, `ATCG`; the `θ = 1` count formula on 40 random strands.
* Theorem III.5: `M_θ` implemented literally for `θ ∈ {2, 1, 3/2, √2, golden ratio, 1/2}` and seven CNF
  formulas with 1–3 variables (40 cases with `t ≤ 5`): the level counts of **all** unpseudoknotted
  structures of the well-formed strand equal `2^n q⁺ − (2^n − #SAT)·q + (|Ω| − 2^n κ)X^{−1}`; `N_{e*} =
  c·#SAT`; the top level is `e*` iff satisfiable.
* Theorem III.2: the algorithm with the parameters of the proof (integer upper bounds for `Bd`, `Φ`, `A`),
  an integral LLL whose output is re-checked to be LLL-reduced by exact rational Gram–Schmidt, inputs
  perturbed by `0.9·2^{−p*}` and `0.9·2^{−p**}`: 25 count vectors (including the two extreme ones) for
  `θ = e, e^{1/3}, e^{−1/2}`, `K ≤ 3`, `h ≤ 8`, and the stacking level counts of `CCGG`, `CCGGCG`,
  `GGCACC` with `K = ⌊n/2⌋`, `h = ⌈n log_2 n⌉` (`p*` = 516 and 1 785 bits) — all recovered.  **The constant
  `C` was assumed (`C = 1`, `2`); the true `C_4(α)` is not known explicitly.**  This tests the lattice,
  the bounds and the rounding, not the transcendence measure.  Control: with the algebraic `θ = 2` the same
  procedure fails on 6/6 inputs, as it must.
* Lemma III.6: the double series evaluated numerically for `C = 4, 5, 8` lies below `12q/(1 − q)²`.

### 3.4 Part IV (`test_IV.py`, `test_ind_membership.py`)

* Lemma IV.1: 39 453 structures of 65 tagged systems, the 7 degenerate ones included (brute force over all
  orders of the strands that carry a pair; these systems have at most 7 strands).
* Proposition IV.2 and the Remark: 58 systems `(B; w; r, s)` with 1–3 items, 1–3 bins, `r ≤ 3`, `s ≤ 2`;
  classes by all sequence-preserving permutations.  Degenerate case: 5 counterexamples (Finding 2).
* Lemma IV.3: 9 systems as exact identities of Laurent polynomials, the largest `B = (2, 2)`,
  `w = (2, 2)`, `r ≤ 4`, `s ≤ 4`, 11 strands.  For systems with more than 7 strands unpseudoknottedness is
  decided by the algorithm of Proposition II.6 (1 933 967 structures), not by brute force; for more than
  300 strand permutations the classes are formed by the "set of occupied sites" invariant, cross-checked
  against the literal method on the 124 smaller systems.
* Lemma C.1 and the Burnside count: §Finding 1.

### 3.5 Not verified

* Cijsouw's theorem (only the statement, against the scan), the size of `C_4(α)`, and therefore
  Theorem III.2 at its true parameters.  LLL's guarantee is quoted from memory, as in the text.
* [DSW] Theorem 32 / Lemma 31 (`#BPS` is #P-complete), on which every hardness statement in (H2) rests.  I
  read the proof in the text conversion and did not referee it.
* Reinhart–De les Coves, Lemma 42: I compared the construction (same lattice, same use of Cijsouw and LLL)
  with Theorem III.2 and did not referee it.  The attribution in Part III is accurate.
* Theorem 1-ind end to end: the reduction's `j` is far beyond any computation.
* Dirks et al. (2007) was not read.  The Lean files were not read.  Part I was not re-refereed.
* Polynomial-time approximability of real algebraic numbers and `e^α`, and Liouville's inequality: from
  memory.

---

## 4. How to re-run

```
cd 06_reviews/review_C_code
python3 test_II6.py special                 #   3 s   -> out_test_II6_special.txt
python3 test_II6.py exhaustive              #  45 s   -> out_test_II6_exhaustive.txt
python3 test_II6.py random 20261129 1500    #  12 s   -> out_test_II6_random.txt
python3 test_II6.py random 777 20000        # 140 s   -> out_test_II6_random_seed777_20000.txt
python3 test_II5.py 5 200                   #  31 s   -> out_test_II5.txt
python3 test_III.py                         #   2 s   -> out_test_III.txt
python3 test_IV.py                          # 285 s   -> out_test_IV.txt
python3 test_ind_membership.py 11 300       #   2 s   -> out_test_ind_membership.txt
```

`rc_lib.py` is the library (literal crossing test, enumeration of structures, the algorithm of
Proposition II.6 as written, faces and exposure).  The stored `out_*.txt` files are the outputs of these
commands.  `reviewed_snapshot/` holds the versions of Parts II–IV to which the line numbers refer.

---

## 5. Addendum — the authors' revision v4, made in response to this report

Versions: Part II md5 `faab734aefc5733f13dbf61d2e120a8e` (247 lines), Part III md5
`9f13b0074b737ca9d3ec3ba845917ffc` (352 lines), Part IV md5 `f7b16f39810c71c933aff74eeef56598` (255 lines);
copies in `review_C_code/reviewed_snapshot_v4/`.  I read the complete diff against the versions of §1–§4.

| finding | what v4 does | verdict on the change |
|---|---|---|
| 1 | Lemma C.1 is inserted as Lemma IV.4; Theorem 1-ind again includes Corollary 1.1 in full; Corollary 10.1-ind gets the sentence for real `x` | correct — **but see A5** |
| 2 | IV.1.1 assumes that `τ` has at least two bases | correct; Proposition IV.2 is now **correct as stated** |
| 3 | padded thermometers in the thermometer paragraph; Corollary III.4 gets a proof; "the analogous statement … with its own precision polynomial" | correct; Corollary III.4 is now **correct with a complete proof** (the bound "`p*(N/2, ·) ≥ N`" uses `θ ≥ 1`, true in (H1), (H2)) |
| 4 | Reading 1 rewritten: fixed `T`, `δ/(k_B T)` rational, four caveats; Remark (5) after Theorem III.5 | correct |
| 5 | (P4) restricted to integer-level models with a fixed quantum, with the list of what is not covered | correct |
| 6 | "unless #P ⊆ FP" added; Remark (4) (the pair `M_θ`, `M′_θ`); table row updated | correct — see A4 |
| N1, N2 | remarks added after Theorem II.5 and Proposition II.6 | correct |
| N3 | `p_0 ≥ 0`; the derivative bound is now derived from `u ≤ T_1`, `1/u ≤ T_1`, `T_1 ≥ 1` | correct |
| N4, N5, N6 | statement of Theorem III.5 in terms of `Σ_S θ^{ε(S)}`; title; "real algebraic"; association penalty | correct |
| N7 | Remark (6) (`GAAAC`) | correct; the statement still does not name the bit model (§A.3) |
| N8, N10, N11, N13 | `[X]` paragraph, proof of Theorem 1-ind, table rows, dependency table | correct — see A1, A2 |
| N9 | `CCAGG` is the thermometer throughout | correct (`{(1,5), (2,4)}` is the structure with one stacking) |
| N12 | unchanged | — |

New points in v4:

* **A1 (wrong figure, my fault).**  Part IV, `[X]` paragraph after Theorem 1-ind: "Lemma IV.1 on 39 453
  structures of 63 tagged systems".  The "63" was a slip in a draft of this report.  The correct figures:
  **39 396 structures of the 58 systems with `|τ| ≥ 2`**, plus 57 structures of the 7 systems with
  `τ = A`, which are no longer tagged systems in the sense of IV.1.1 (65 systems, 39 453 structures in
  all).
* **A2 (typography).**  Part IV §IV.3: a blank line splits the table of dependencies; the three new rows
  will not render as rows.
* **A3 (wording).**  Part IV, IV.1.1: "there are two classes with one pair in the labelled count but one
  class" should read "two labelled structures with one pair, but one class".
* **A4 (Remark (4) after Theorem III.5).**  "uses the model only through the oracle — as the reductions of
  [DSW] … do": [DSW]'s reductions also use the candidate level set `G_s^M`.  This does not hurt: one set
  (e.g. `{−δe : −1 ≤ e ≤ deg q}`) serves both `M_θ` and `M′_θ`.  Say "through the oracle and a candidate
  level set common to the two models".
* **A5 (who checked what).**  Lemma IV.4, Remark (4) after Theorem III.5 and the padded-thermometer
  argument are **this referee's own arguments**, now part of the text.  A referee cannot referee his own
  lemma.  Lemma IV.4 is supported by the computation of Finding 1 (317 systems) and by the authors'
  re-reading; the other two are a few lines each.  None of the three has been read by an independent
  referee, and Theorem 1-ind's "#P-complete" in the indistinguishable convention now rests on Lemma IV.4.
  (The (R1)–(R3) claims do not: Corollary 10.1-ind has the independent Cauchy–Frobenius argument.)

With v4, the verdicts of §1 change as follows: row 19 (Corollary III.4) and row 28 (Proposition IV.2)
become "correct"; rows 36–38 become "supported"; row 30 becomes "correct, with #P-membership resting on
Lemma IV.4".  I found no new mathematical error in the revised passages.  The files may change again
after this addendum; the md5 sums above identify what was read.

---

## Appendix — steps re-derived by hand

**A.1 Theorem III.2.**  `‖v(a*, −1)‖_2 ≤ ‖a*‖_1 + 1 + |Q| ≤ (D+1)2^h + 1 + (A·2^{−p*} + (D+1)2^h + 1) ≤ G`,
using `2^{p*} ≥ A`.  LLL on a lattice of rank `M = D + 2` gives `‖v‖ ≤ 2^{(M−1)/2}λ_1 ≤ Bd`.  If
`b = a + y a* ≠ 0`: `|b_l| ≤ Bd + Bd·2^h = H*`; `|P(θ)| ≥ Φ` (constant `P`: `|P| ≥ 1 ≥ Φ`; otherwise (TM)
with `d = D`, `H = H*`); `F(a) + yZ = θ^{−K}P(θ)`; `|Q| ≥ A(θ^{−K}Φ − Bd·2^{−p*}) − (‖a‖_1 + |y|) ≥
(D + 5)Bd − Bd − (D + 2)Bd = 2Bd`, a contradiction.  Then `a = −y a*`, `y ≠ 0`, and `−a/y = a*` for every
admissible `a*`, so the `N_k` are unique.  `log_2 A = O(C·K²(K + h))`.  Negative exponents enter only
through the factor `θ^{−K}` and through `q_l ≈ Aθ^{l−K}`.

**A.2 Lemma III.6.**  `|{θ : |P(θ)| < ε}| ≤ 2dε^{1/d}` because `Π|θ − α_i| < ε/|a_d| ≤ ε`; `ε(P)^{1/d} =
e^{−Cd²}H^{−Cd}`; at most `(3H)^{d+1}` polynomials; `Σ_H H^{d+1−Cd} ≤ Σ_H H^{−2} < 2` for `C ≥ 4`;
`Σ_d 4d·3^{d+1}e^{−Cd} = 12q/(1 − q)² < 48q = 144e^{−C}`.  `E_C` is a countable union of open sets and
decreases in `C`; `θ ∉ E_C` implies (TM) with that `C` because `ε(P)` is monotone in `d(P)`, `H(P)`.

**A.3 Theorem III.5 and the encoding of reals.**  In the bit model F3 a reduction must work with every
valid PF oracle, in particular with the polynomial-time one that approximates the explicit number
`2^n q⁺(θ) + (|Ω_s| − 2^n κ)θ^{−1}`; so a reduction would be a polynomial-time algorithm without oracle.
Nothing about the encoding is used beyond this.  In [DSW]'s exact-real setting the oracle can be
eliminated in the same way (PF depends on the strand only through `n` and `|Ω_s|`), but the conclusion
"unless #P ⊆ FP" then needs the exact-real machine to be no stronger than a Turing machine on integer
problems, which unit-cost real arithmetic is not known to be.  The theorem is a statement in the bit
model; the text should say so in its statement (it does so only through "polynomial-time Turing
reduction" and Remark (2)).

**A.4 Lemma IV.1, sufficiency.**  With the order `τ, Bl(Y_t), …, Bl(Y_1)`, blocks of unattached items,
unpaired probes, where `Bl(U)` now contains the C-probes on the tag of `U` (all at positions
`u > w_U ≥ max R_U`, hence after `U`): type (I)–(I) same item nested by (C1); (I)/(II) of different
members of `𝒜` nested; a probe pair of `U` against a `τ`-pair of `U` is nested (probe before `U`) or
disjoint (probe after `U`); two probe pairs of one item nested or disjoint; different items disjoint.
