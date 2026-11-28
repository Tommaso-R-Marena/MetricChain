# Referee A — the mathematics of `MBAR_INTEGRATION.md`

*Independent referee report, Phase III, 2026-11-28.  Reviewed: `docs/engineering/phase2/MBAR_INTEGRATION.md`
(530 lines; sha256 `45bf9e81bd66ad36…`), sections 0–7 and 10 in full, sections 8, 9, 11 for context; from
`docs/engineering/phase2/CERTIFIED_INFERENCE.md` only §1 (the class), §4 (the functional `Ψ`, Theorem 4.1), §5
(Theorems 5.1, 5.4) and §7.  The referee did not write the note.  The author's implementation
(`src/metricchain_eng/certinf/multistate.py`), its tests and `experiments/eng/phase2_mbar/` were **not read**, on
instruction: a second referee examines the code.  Every number below comes from the referee's own programs in
`experiments/eng/phase3/referee_a/`, written from the statements; "exact" means full enumeration of the samples
of a small discrete model (through the exact law of the pooled counts), not Monte Carlo.  Line numbers refer to
the note.*

## 0. Outcome in one paragraph

No fatal error.  Theorem M1 (identity, enclosure, certificate with level `α_f + δ`), the likelihood-ratio
region, the bridge intervals with their level accounting, Proposition M2 with its corollary, and parts (i)–(ii)
of Proposition M3 are **correct**; each proof was re-derived step by step and attacked numerically without a
single violation.  Two things are **major**: (1) the numerical recipe of §3.2 does not deliver the "upper bound
from above" that the text claims — the inner minimisation errs in the unsafe direction, so the reported ends
are not *proven* outer bounds (the size of the effect is negligible when the inner solve has converged); (2)
Theorem M1(c) is true only with two hypotheses that its statement does not spell out — validation counts fixed
before the validation draws are seen, and weights built with the proportions of the draws that enter the
product — and it is false without either (exact counterexamples).  The rest are false or overstated remarks
(Remark 3, Consequence (a) of M3, the headline of M3, the "supremum, not a variance" of §4) and missing
precision.  Proved errors and suspicions are kept apart in §2.

## 1. Verdicts

(A) correct as stated; (B) correct after a repair, stated in §2; (C) false, counterexample in §2; (D) not
decidable from the text.

| # | statement | lines | verdict | finding |
|---|---|---|---|---|
| 1 | Weak duality `Ψ_k(τ,η) ≤ 0 ⇒ V⁺ ≤ τ`; `Ψ_k(V⁺,η) ≥ 0` | 64–67 | A (needs `f` and `φ` integrable against `υ q_k`; tacit) | m2 |
| 2 | M1(a) identity; `W_k ≤ 1/s_k`; pooled sum | 72–74, 98 | A | — |
| 3 | M1(b) `W_k = W⁰ρ`, `ρ_lo ≤ ρ ≤ ρ_hi`, `W⁰ρ_hi ≤ 1/s_k`; unbounded sides; unsampled states | 76–82, 99–101 | A (convention `0·∞ = 0` where `q_k = 0`) | W5 |
| 4 | M1(c): probability of a returned `τ̂ < V⁺` is at most `α_f + δ` | 84–96, 102–115 | **B**: two hypotheses missing from the statement; one case missing from the proof | **F2**, m2 |
| 5 | Remark 1 (K = 1 is Theorem 5.1 with two improvements) | 118–121 | A as a statement about the library routine (`certify_upper` in `certify.py` does bound `U` and the range separately and starts at the declared lower end); Theorem 5.1 itself already bounds the product | W6 |
| 6 | Remark 2 (sub-mixtures; intervals from all states; pilot chooses the subset) | 122–124 | A | — |
| 7 | Remark 3 ("both `ρ_lo` and `ρ_hi` are close to one however wide the intervals are") and §0 item 1, last sentence | 125–128, 25 | **C** for `ρ_lo`, A for `ρ_hi` | m1 |
| 8 | Remark 4 (composition of envelopes) | 129–132 | A | — |
| 9 | Remark 5 (levels add, no independence needed) | 133–134 | A (paper check only; it holds even when `R` depends on the validation draws, the statement being then about the value of the true ensemble) | — |
| 10 | Remark 7 (what the theorem needs) | 136–139 | B: the list omits fixed counts and matching proportions | **F2** |
| 11 | §3.1 bridge identity; Chernoff–Hoeffding interval; level `t = ln(4E/α_f)` for `E` pairs; closure along paths | 149–158 | A ("with probability at least `1 − α_f`"; an edge without overlap gives an unbounded side) | W3 |
| 12 | §3.2 the likelihood-ratio region covers `f*` with probability `≥ 1 − α` | 175–183 | A | m9 (conservative) |
| 13 | §3.2 "every difference has a largest and a smallest value" on `C_α` | 185 | B: the supremum can be `+∞`, and is never attained (`C_α` is open) | m3 |
| 14 | §3.2 duality inequality for the ends | 187–188 | A | — |
| 15 | §3.2 "each end is computed from above … an inexact search over `μ` only loosens it" | 187–190 | **B/C**: true for `μ`, false for the inner minimisation; not a proven outer bound | **F1** |
| 16 | §4 "`B` must bound `U(s⁰ − τ_lo)₊` over the whole configuration space" | 201–207 | B: sufficient; what the proof needs is stated in m4(i) | m4 |
| 17 | §4 sample-size heuristic; "This is a supremum, not a variance" | 209–217 | **B** (declared a heuristic): the supremum term is a provable floor, but the variance term is missing | m4 |
| 18 | M2 bound `ln(1 + (e^{2ε} − 1)TV) ≤ min(2ε, (e^{2ε} − 1)TV)` | 235–245 | A | — |
| 19 | M2 "exact extremes … by one sort" | 240–247 | A ("level set" means super-level set) | W2 |
| 20 | M2 first order `2ε·TV`; sharp to first order | 241, 247–248 | A | — |
| 21 | M2 "the full `2ε` is attained" between disjoint regions of one state | 280–281 | A | — |
| 22 | Corollary to M2 (from samples), level `α_1 + α_2`, reuse of `l` | 250–256 | A (draws must be of the *model* laws `p̃`; unstated) | m7 |
| 23 | M3(i) one state, no normaliser | 286–288, 297 | A | — |
| 24 | M3(ii) validity of the pooled product | 289–290, 297–299 | A (holds under a weaker support condition) | m5 |
| 25 | M3(ii) "never exceeds what the best single state gives" | 290–292 | A for one product with fixed bets, in expected log-wealth, equal cost per draw; **C** for the mean over several bets used by Theorem M1 | m5 |
| 26 | M3(iii) and §0 item 4 ("states cannot cooperate") | 39–42, 293–295 | **D**: not a mathematical statement; no impossibility is proved | m5 |
| 27 | M3 Consequence (a) "…is best given the bet zero" | 301–303 | **C** unless the window has no mass at all where `g < 0` | m5 |

## 2. Findings, by severity

### Fatal

None.

### Major

**F1 — §3.2, lines 187–190 (and §10, lines 508–509): the recipe for the ends of the intervals errs on the
unsafe side in its inner step; the reported ends are not proven outer bounds.**

*What is right.*  The inequality `max_{C_α} c·f ≤ μ(κ − inf_f[ℓ(f) − (c/μ)·f])`, `κ = ℓ(f′) + ln(1/α)/N`, holds
for every `μ > 0` (weak duality; checked on 119 037 pairs (point of the region, `μ`) of 60 random problems with
`K = 2…4`, no violation; the minimum over `μ` equals the true maximum to `3·10⁻¹⁰`).  An inexact search over `μ`
does only loosen it.

*What is wrong.*  The right-hand side needs a **lower** bound of the inner infimum.  An iterative minimiser
returns the value of the objective at a point, which is an **upper** bound of the infimum; the reported number
`μ(κ − value)` is then **below** the dual bound.  The two inexactnesses have opposite signs, and the text
mentions only the harmless one.  At the optimal multiplier the reported number is below the true supremum of
the region whenever the inner solve is not exact (`duality_checks.py`; Newton stopped when the sup-norm of the
gradient is below `tol`; reported number minus the value at an actual point of the region, 60 problems):

| `tol` | at the optimal `μ`: worst / median | share of problems below the true maximum | at `1.2 ×` optimal `μ`: worst |
|---|---|---|---|
| `1e-1` | `−0.62` / `−2.3·10⁻²` | 100 % | `−0.68` |
| `1e-2` | `−4.5·10⁻³` / `−1.3·10⁻⁴` | 100 % | `+7.6·10⁻³` |
| `1e-3` | `−1.3·10⁻⁴` / `−1.1·10⁻⁷` | 95 % | `+7.7·10⁻³` |
| `1e-4` | `−2.9·10⁻⁷` / `−3·10⁻¹⁰` | 63 % | `+7.7·10⁻³` |
| `1e-6` | `−4·10⁻¹³` / `+9·10⁻¹¹` | 0 % (within rounding) | `+7.7·10⁻³` |

*How much it matters.*  The deficit is second order in the gradient residual (`≈ ½ μ rᵀH⁻¹r`): with a converged
inner solve it is at rounding level, and the slack of an inexact outer search usually covers it.  So in normal
operation the reported ends are numerically indistinguishable from outer bounds.  But (i) nothing in the text
proves that the inner solve has converged — "rejection of anything it cannot vouch for" (line 190) is a list of
heuristics, and the guard "rejects any bound below a known point of the region" (line 466) catches only gross
failures; (ii) the one recorded failure, the defect of §8.2 (an "upper bound" of `−2.9·10¹³`, lines 458–464), is
this direction of error; (iii) the note calls the result a certificate.  The claim "computed from above" is
therefore unproven, and literally false at the optimal multiplier.

*What the numerics must deliver for a proven outer end:* (1) `κ⁺ ≥ ℓ(f′) + ln(1/α)/N`; (2) for the multiplier
used, a number `I⁻ ≤ inf_f[ℓ(f) − (c/μ)·f]`; (3) the product `μ(κ⁺ − I⁻)` rounded upwards; (4) knowledge that the
end is finite at all (m3).  The recipe delivers (2) from the wrong side.

*Repair (checked).*  Use the tangent plane instead of the value.  For any point `f_a` (for instance the last
Newton iterate) convexity gives `ℓ(f) ≥ ℓ(f_a) + ∇ℓ(f_a)·(f − f_a)` for all `f`, with
`∇ℓ(f)_r = (1/N)Σ_n π_r(f, x_n) − s_r`.  Write `r = ∇ℓ(f_a) − c/μ` (so `r·1 = 0`).  Then every `f ∈ C_α` satisfies

    c·f  <  c·f_a + μ(κ − ℓ(f_a)) + μ |r·(f_a − f′)| + μ ‖r‖₁ · D,

where `D ≥ sup_{f∈C_α} max_i |(f − f′)_i − (f − f′)_k|`.  A valid `D` follows from the same inequality applied to
the `2(K − 1)` directions `±(e_i − e_k)`: with `A_c` the first three terms (minus `c·f′`) and `m_c = μ_c‖r_c‖₁` for
direction `c`, `D ≤ max_c A_c / (1 − max_c m_c)` provided `max_c m_c < 1` and `C_α` is bounded modulo constants
(true when every sampled state has positive density at every sampled point).  With `r = 0` this is the dual
bound; with `r ≠ 0` it stays valid, and a non-converged solve is rejected by `max_c m_c ≥ 1` instead of by a
heuristic.  In `duality_checks.py` this repaired bound was never below the true maximum for any tolerance
(excess over the true maximum: median `7·10⁻²` at `tol = 1e-2`, `5·10⁻⁸` at `1e-6`, `1·10⁻⁹` at `1e-8`).  For a
proof in floating point, `ℓ`, `∇ℓ` and the final sum still need outward rounding.

**F2 — Theorem M1(c), lines 84–96, with §1 lines 54–55, the proof line 103 and Remark 7 lines 136–139: two
hypotheses are used and not stated; without either the bound is false.**

(a) *Proportions.*  §1 defines `s_j = n_j/N` for "the sample"; (c) then splits the sample; the proof writes
`Σ_n E z_τ(x_n) = N Ψ_k/Z_k` for the validation draws.  That is identity (a) only if `W⁰`, `ω_j` (and the `π_j` of
§3.2) are built with the proportions **of the draws that enter the product** (resp. the region) — of the
validation part, or of the pooled subset in Remark 2, which does say so.  With any other proportions the
identity fails (`envelope_checks.py`) and so does the certificate.  Exact, with the true free energies and
`δ = 0.05` (`m1_exact.py`, II.7):

| validation counts (target, window) | proportions used in the weights | P(value below `V⁺` returned) |
|---|---|---|
| (30, 4) | (½, ½) | **0.619** |
| (20, 20) | (0.15, 0.85) | **0.790** |
| (20, 20) | (½, ½) (correct) | 0.00018 |
| (4, 30) | (½, ½) | 0.00000 |

Harmless when every split is proportional, as §8.1 describes ("half of the draws for the pilot", equal counts).

(b) *Fixed counts.*  The steps "`E W = mean_r Π_n(1 − λ_r E z(x_n)) ≤ mean_r exp(−λ_r NΨ_k/Z_k)`" (line 111) and
"`Π_j b_j^{n_j} ≤ 1`" (line 183) use counts that are not random, and `W_k` itself is defined through them.  The
counts of the validation part may depend on the pilot, but not on the validation draws.  If they do, the bound
is false.  Exact counterexample (`m1_exact.py`, II.10; two points, event `A`; target `p_0(A) = 0.1207`, window
`p_1(A) = 0.3912`; `Γ = 1`, true free energies, a valid `B` for each design, one bet at 0.999 of its cap for
the target-only design and at 0.7 for the pooled one): draw 5 times from the target; if exactly one of the
five is in `A`, draw 8 times from the window, otherwise 8 more times from the target; analyse with the
realised proportions.  Then

    P(value below V⁺ returned) = 0.19456  >  δ = 0.18804,

while each of the two fixed designs satisfies the bound (0.18775 and 0.06770).  The excess is small in this
two-branch scheme (3.5 %; the best of 6 000 random designs with `δ > 0.01`), but the statement is false as soon
as counts follow the data — which is what "run each window until it looks converged" or data-dependent
subsampling do.  For the likelihood-ratio region the corresponding fact is that `E T` exceeds one (up to 1.35
in two-stage designs, `lr_region_exact.py` G), so the proof does not extend; no loss of coverage was found
there (largest miss probability `0.52 α` over 1 500 random designs).

*Repair.*  Add to the statement of (c): "the numbers `n_j` of validation draws are fixed given the pilot; `s_j`,
`W⁰`, `ω_j` and the `π_j` of §3.2 are computed with the proportions of the draws that enter the product (resp.
the region); the split into pilot and validation part does not depend on the values of the draws", and add
both to Remark 7.

### Minor

**m1 — Remark 3, lines 125–128, and §0 item 1, line 25: false for `ρ_lo`.**  "Where the target dominates the
mixture (`ω_k(x) ≈ 1`) both `ρ_lo` and `ρ_hi` are close to one however wide the intervals are."  For `ρ_hi` this
is true and uniform: `ρ_hi ≤ 1/ω_k` whatever the intervals, even with `a_j = −∞`.  For `ρ_lo` it is false:
`ρ_lo = 1/(ω_k + Σ_{j≠k} ω_j e^{b_j}) → 0` as any `b_j → ∞` with `ω_j(x) > 0`.  Counterexample: two states,
`ω_k = 0.99`, interval `[−5, 5]`: `ρ_lo = 0.404`; `[−10, 10]`: `ρ_lo = 0.0045` (`envelope_checks.py`).  Intervals of
`±5` do occur in the note (line 389).  *Repair:* "`ρ_hi ≤ 1/ω_k` for any intervals;
`ρ_lo ≥ 1/(1 + (1 − ω_k)(e^{max_j b_j} − 1))`, which is close to one only when `(1 − ω_k)e^{max_j b_j} ≪ 1`."  The
lower envelope `L`, which carries the bulk in an upper certificate, is therefore *not* protected by
self-normalisation against wide intervals.

**m2 — proof of M1(c), lines 105–108: one case and two tacit conditions.**  (i) The chain
`z̄_{τ°} ≤ U(s⁰ − τ_lo)₊` needs `τ° ≥ τ_lo`.  If `V⁺ < τ_lo` it fails, but then no returned value can be below
`V⁺`; one sentence closes the case.  (ii) "By continuity `Ψ_k(V⁺, η) ≥ 0`" and identity (a) need
`∫ q_k υ (|f| + |φ|) dμ < ∞`.  (iii) `τ_hi` must be fixed like the other pilot quantities when `V⁺ = +∞`; for
bounded `f` it need not be.  None of these affects the result.

**m3 — §3.2, line 185.**  "`C_α` is convex and every difference `f_j − f_k` has a largest and a smallest value
on it."  `C_α` is open, so the extremes are suprema that are not attained (harmless); and they are infinite
when the sample does not connect the two states — if no draw of another state falls where `q_j > 0`, `ℓ` is
non-increasing along `+e_j` and the region is unbounded there (with exactly disjoint supports `T ≡ 1` and the
region is everything: `lr_region_exact.py` F).  The inner problem of line 188 is moreover unbounded below for
`μ < max(1/s_k, 1/(1 − s_j))`.  A solver that returns a finite number in these cases returns a wrong one; the
envelope of Theorem M1(b) handles infinite ends correctly (checked), so they should be reported as infinite.

**m4 — §4, lines 201–217: what `B` must bound, and "a supremum, not a variance".**
(i) *What the proof uses.*  Two things: (α) `B ≥ sup_x z_{τ°}(x)` for the **true** weights, over the whole space
(`m`-almost everywhere suffices) — this makes `W(τ°)` non-negative with expectation at most one; (β)
`z̄_{τ°}(x_n) ≤ B` at the **sampled** points — this gives the factor-by-factor comparison `W̄ ≤ W` and the
monotonicity in `τ`.  The theorem's rule (abstain unless the supremum over the whole space of the *computed*
envelope is below `B`) implies both on the event that the intervals hold; it is sufficient, not necessary.  A
check at the sampled points alone gives (β) only, and then (α) is an assumption about the truth that cannot be
derived from the bias functions alone, since `W_k` contains the unknown free energies (only `W_k ≤ 1/s_k` is
free).  Without (α) the procedure is void: with a declared `B` that is too small and the envelope checked at
the draws only, or with `B` taken from the draws, the exact probability of a wrong value is 0.215 (target
alone, 30 draws) and 0.293 (target and window, 20 + 20) at `δ = 0.05`; with the theorem's rule and the same
false `B` the run abstains with probability one (`m1_exact.py`, II.4).  The sentence "a draw that exceeds it
voids the statement" (line 204) describes (β); it should not be read as replacing the supremum.
(ii) *The supremum is a provable floor.*  Since `1 − λ_r z̄_τ ≤ 1 + L(τ − s⁰)₊/B ≤ exp(L(τ − min s⁰)/B)`,

    every returned value satisfies   τ̂ − min_x s⁰(x)  ≥  B ln(1/δ) / Σ_n L(x_n).

No exception in any enumerated outcome of `m1_exact.py`.  For an indicator, with `Σ_n L(x_n) ≈ N_v E_m L ≤ N_v`,
this is `τ̂ ≳ ln(1/δ)(1 − τ_lo) sup_A(U)/N_v`: the criterion of line 214 is also *necessary*, with
`c ≈ (1 − τ_lo)/(1 + κ)` for a certified value `(1 + κ)p_k(A)`.
(iii) *But the variance term is missing.*  The formula of line 211 has only the term linear in `1/N_v`.  When
the best bet is below the cap, the excess is governed by a second moment,
`N_v ≈ 2 ln(1/δ) E_m[U²1_A]/(κ p_k(A))²`, as in Proposition 5.2 of the main note.  The required number of draws
is the larger of the two.  On a Gaussian target with harmonic windows (`section4_checks.py`; the referee's
parameters; expected log-wealth of the best admissible bet, exact population quantities): for a tail event
whose density ratio is very uneven the supremum term gives the requirement exactly for every `κ` from 10 to
0.03 (the variance formula is too small by four to six orders of magnitude) — the note's point, confirmed; for
a thin slice (`sup/avg = 1.4`) the requirement follows the second-moment formula within 11–17 % for `κ ≤ 0.1`
and exceeds the supremum formula by factors 6.7, 18 and 56 at `κ = 0.3, 0.1, 0.03`, so "`θ` of order one" fails
there.  *Repair:* "a supremum in addition to a variance; the supremum dominates when
`κ ≳ 2E_{m|A}W²/(sup_A W · E_{m|A}W)`".

**m5 — Proposition M3, lines 289–303, and §0 item 4, lines 39–42: scope.**
(i) *Validity (ii) holds under less.*  It suffices that `q_j > 0` wherever `q_k g > 0`: a state that misses part
of `{g < 0}` has `E_{p_j}Y_j ≥ Ψ_k/Z_j` and the test stays valid (conservative); a state that misses part of
`{g > 0}` makes it invalid (exact: rejection probability 1.000 at `δ = 0.05`; `m3_checks.py`).
(ii) *"Never exceeds what the best single state gives"* is exact for **one product with fixed bets**, for the
**expected logarithm**, at equal cost per draw, against the best state picked by an oracle (linearity checked
to `10⁻¹⁴`).  It is not a statement about all normaliser-free tests, and it is false for the statistic that
Theorem M1 actually uses, the mean over several bets, at finite `N`: with a fixed menu of bets a mixed
allocation can have a strictly larger expected log-wealth than either single state (`m3_checks.py`: with five
draws and a menu of two to three bets, 1.493 for two draws of one state and three of the other, against 1.428
and 1.411 for the single states; with the usual geometric menu `0.9·2^{−r}/B_j` the largest gain found is
small, 0.0107 against 0.0094 with four draws).  Asymptotically the claim is right again, since the best bet
dominates the mean.
(iii) *Consequence (a), "a window that only visits the event … is best given the bet zero"*, is false for any
window that satisfies (i): then `G_j′(0) = −Ψ_k/Z_j > 0` whenever the test has anything to find, so the best bet
is positive.  Example (`m3_checks.py`): a window with 95 % of its mass on the event, 95 % of its factors below
one, best bet 2.08, growth per draw `1.13·10⁻²` — *larger* than the target state's `9.2·10⁻³`.  The sentence is
true only for a window with no mass at all on `{g < 0}`, which (i) excludes.
(iv) *(iii) of the proposition and the headline "without free energies, states cannot cooperate"* are not
mathematical statements: nothing is proved impossible.  What is proved is that one particular product does
not gain from pooling.  (When supports are complementary and disjoint, impossibility is in fact easy — the
sign of `Ψ_k` then depends on `Z_j/Z_k`, which the data do not identify — but the note does not say this.)

**m6 — The guarantee is joint, not conditional on returning a value (lines 95–96).**  The theorem bounds
`P(no abstention and τ̂ < V⁺)`.  The abstention rule looks at the validation draws (through the intervals), and
that is covered: the proof bounds the joint event.  But nothing bounds the error rate *among returned values*:
`P(wrong | returned) ≤ (α_f + δ)/P(returned)` only.  Exact example (`m1_exact.py`, II.9b; two points, target
`p_0(A) = 0.1`, window `p_1(A) = 0.15`, 20 + 20 draws, `α_f = δ = 0.2`, `B` placed between the envelope's
supremum without and with one event draw, 0.9501 and 0.9549, so that the run returns a value exactly when no
draw fell in the event): a value is returned with probability 0.0047, and **every** returned value is wrong; the joint
probability 0.0047 respects the bound 0.4.  The example is contrived (`B` tuned to half a per cent), and in the
note's experiments abstentions were absent, but the wording "the probability that a value `τ̂ < V⁺` is
returned" must not be turned into "a returned value is wrong with probability at most `α_f + δ`".  Not covered
either: abstaining and then repeating with another `B`, other bets or more draws.

**m7 — Corollary to M2, lines 250–256.**  Correct, including the reuse of `l` (monotonicity argument).  Unstated:
the draws are of the **model** laws `p̃_i`, `p̃_j` (if they were of the true laws no correction would be needed);
the lower Chernoff end is one-sided, so `t = ln(1/α_2)` suffices.  Exact check on 45 configurations: no miss
probability above `α_1 + α_2`; the construction is very conservative (largest exact miss probability
`< 10⁻⁴`); a deliberately wrong variant (upper end `u` in place of `l`) gives `P(T̄ < TV) = 0.84`.

**m8 — Theorem M1 asks for more than it needs (lines 84–86).**  Of the pilot quantities only `η`, the bets (hence
`B`), the reference point `f′` of §3.2 (or the vector `a` of §3.1) and the pool must be independent of the
validation draws.  The centre `f⁰` may be fitted on the validation draws, provided the region is not centred
on it, and `τ_lo` may be chosen on them (for instance the smallest `τ` with `sup_x U(s⁰ − τ)₊ ≤ B`): `f⁰` only
re-parametrises a valid region, and `τ_lo` only decides where the search starts.  Both checked exactly
(`m1_exact.py`, II.2, II.3).  This is useful: the centre can then be the best available fit.

**m9 — The likelihood-ratio region is conservative under stratified sampling (observation, not an error).**
`E T = Π_j b_j^{n_j}` is strictly below one unless all `b_j = 1`, and Markov's inequality adds its own slack.
Over all reference points tried, the largest exact miss probability was `0.21 α` (weakly overlapping chain,
`α = 0.5`) and at most `0.13 α` for `α ≤ 0.2` (`lr_weak_overlap.py`, `lr_region_exact.py`).  This is what a
Gaussian approximation of `ln T` predicts for any fixed reference (the referee's calculation, not checked
further): the miss probability is at most about `Φ(−√(2 ln(1/α)))`, that is `0.14 α` at `α = 0.05` and `0.24 α`
at `α = 0.5`.  The widths reported in §3.2 and §8.2 are thus wider than a sharp region at the same nominal
level would be; the level `δ` of the product test, by contrast, is attained (single state: exact probability
`0.282430` against `δ = 0.282430`).

### Wording

* **W1** — §0 item 1 and the title of §2, "acts exactly like an energy envelope": it acts like an envelope for
  validity; the pointwise box is an outer relaxation (each side is attained by one corner of the box of
  free-energy values, the two sides by different corners), as lines 193–194 admit for the correlations.
* **W2** — line 240, "on a level set of `p̃_j/p̃_i`": a super-level set (threshold set); ties in the ratio are
  harmless (checked).
* **W3** — line 156, "hold together with probability `1 − α_f`": at least.
* **W4** — line 274, "is attained when the states do not overlap": with unrelated errors `ε_i + ε_j` is attained
  for any overlap (constant errors of opposite sign); the sentence is right only for a shared error.
* **W5** — lines 72–82: `W_k`, `W⁰`, `ρ` are defined where `m > 0`; with unbounded sides the conventions
  `e^{−∞} = 0` and `0·∞ = 0` (where `ω_j = 0` or `q_k = 0`) are needed; with them the enclosure holds (6 000
  random models with zero densities, infinite sides and unsampled states, no violation).
* **W6** — lines 118–121: the "two improvements" are over the library routine, not over Theorem 5.1, whose
  statement already has `τ_min` and a bound on the product `ψ_{τ_min,η}`.

## 3. The statements with every hypothesis explicit

**Theorem M1(c).**  *Model.*  `q_j ≥ 0` measurable, `0 < Z_j < ∞`, `p_j = q_j/Z_j`; `0 ≤ λ ≤ υ` bounded; `f`, `φ` with
`∫ q_k υ(|f| + |φ|) < ∞`; `R` closed convex.  *Pilot objects* (deterministic, or independent of the validation
sample): `η` with `h_R(η) < ∞`, `τ_lo ≤ τ_hi`, `B > 0`, bets `λ_r ∈ (0, 1/B)`, the pool `J ∋ k`, the integers
`n_j ≥ 0` (`n_k ≥ 1`).  *Validation sample.*  `x_{j,i}`, `i ≤ n_j`, mutually independent (within and between
states), `x_{j,i} ∼ p_j` exactly; `s_j = n_j/Σ_{J} n` for `j ∈ J`.  *Intervals.*  Random `[a_j, b_j] ⊂ [−∞, ∞]`,
`j ∈ J`, with `P(a_j ≤ h_j − h_k ≤ b_j for all j ∈ J) ≥ 1 − α_f`; they may be functions of the same validation
draws, of draws of states outside `J`, and of a centre `f⁰` fitted on any of them.  *Procedure.*  As in the note,
with the supremum of the abstention rule over all `x` (or `m`-essentially).  *Conclusion.*

    P(no abstention, a value is returned, τ̂ < V⁺)  ≤  P(intervals fail) + δ·mean_r Π_j (1 − λ_r E_{p_j} z_{τ°})^{n_j}  ≤  α_f + δ.

The proof in the note is correct with m2(i) added.  The product over the same draws as the intervals is
legitimate because the comparison variable `W(τ°)` is built from the true weights and the pilot only.

**Likelihood-ratio region.**  `n_j` fixed, draws independent with `x ∼ p_j`, `s_j = n_j/N` over the sampled
states, `f′` deterministic or independent of these draws.  Then `P(f* ∉ C_α) = P(T ≥ 1/α) ≤ α Π_j b_j^{n_j} ≤ α`.
With i.i.d. labels of known probabilities `s_j`, `E T = 1` exactly; with i.i.d. labels and realised fractions
the stratified statement applies conditionally on the labels.  `C_α` is open, convex, invariant under
`f ↦ f + c·1`; its projections may be unbounded.

**Bridge intervals.**  `a` fixed independently of the draws used; for each pair two averages of `[0, 1]`-valued
functions of independent draws of one state; `t = ln(4|E|/α_f)`.  Independence *between* states is not needed
here (union bound).  All intervals and their closure along paths hold together with probability at least
`1 − α_f`.

**Proposition M2 / corollary.**  As stated, `d` measurable with values in `[−ε, ε]`, the same for both states;
in the corollary the draws are of the model laws.

## 4. The owner's questions on Theorem M1 and on dependence

| question | answer | evidence |
|---|---|---|
| Region and product test on the **same** draws? | Covered.  Union bound; no independence between the two is used. | every scenario of `m1_exact.py` Part I |
| **Pilot draws reused** in the certificate? | Not covered.  What breaks: the pool, `η`, the bets and `B` (if they follow the draws), the reference point `f′`.  What does not: `f⁰`, `τ_lo` (m8). | II.2–II.6, II.11; `lr_weak_overlap.py` 3 |
| **Reference point of the region depends on the data?** | For `f′` (or `a`): not covered, and coverage is lost as `K` grows: with the fitted point of the same draws as reference the exact miss probability is `0.07α` and `0.43α` for `K = 2, 3`, `0.82α` for `K = 4` and **`1.18α`–`1.51α`** for `K = 5` (`α = 0.2`, weak overlap; `1.34α` at `α = 0.05`).  Wilks' heuristic, which these exact values stay 2–5 times below, gives `0.25` at `α = 0.02` for the seven states of §8.  For the centre `f⁰`: harmless. | `lr_weak_overlap.py` 2, 4 |
| `τ̂` **chosen from the data?** | Covered: monotonicity of the wealth in `τ` reduces every `τ` to the single level `τ° = min(V⁺, τ_hi)`; no multiplicity. | Part I |
| **Unconditional or conditional on not abstaining?** | Unconditional (joint).  Abstaining after looking at the validation draws does not break it; the rate among returned values is not controlled (m6); retries are not covered. | II.9b |
| `B`: **whole space or sampled points?** | See m4(i): the proof uses the whole space for the true `z_{τ°}` and the sampled points for the computed `z̄`.  The theorem's rule gives both. | II.4 |

| assumption | used for | stated? | without it |
|---|---|---|---|
| all validation draws mutually independent | `E Π = Π E` in the product test and in `E T` | yes (§1, Remark 7) | each draw counted twice: exact probability `0.531 = √δ` instead of `δ = 0.282` (II.8) |
| independence within each state only | bridge intervals (union bound over averages) | — | — |
| exact laws `p_j`, exact `q_j` | everywhere | yes | not tested |
| validation counts fixed given the pilot | lines 111, 183; definition of `W_k` | **no** | F2(b): `0.1946 > δ = 0.1880` |
| proportions of the draws in the product / region | identity (a) | **no** (only in Remark 2) | F2(a): `0.62`, `0.79` at `δ = 0.05` |
| stratified rather than i.i.d. mixture | not needed: both are valid | — | i.i.d. labels: `E` of one factor `= 1.000000000000000`; realised fractions: valid (`lr_region_exact.py` F) |
| pilot independent of the validation part; split not by value | conditioning on the pilot | "split" only | see "pilot draws reused" |
| a state with zero draws, nearly disjoint or disjoint supports, ties, `K = 2`, `λ = υ`, far reference | — | — | all valid (Part I; `lr_region_exact.py` A, F) |

## 5. The numerical attack

All programs are in `experiments/eng/phase3/referee_a/`, outputs in `out/` there (`.log` and `.json`);
`run_all.sh` regenerates them.  Double precision throughout; ties were examined in exact rational arithmetic
where they matter.  One thread, at most two programs at a time; on the shared machine the longest program
(`lr_weak_overlap.py`, section 4) took 11 minutes of wall time for 4 minutes of processor time, the others
between ten seconds and six minutes.

| program | what it does | result |
|---|---|---|
| `lr_region_exact.py` | §3.2: exact miss probability of the region for 7 tiny models (`K = 2…4`), reference points at and up to 8 units from the truth, `α = 0.01…0.5` (168 cases); search over the reference point; reference fitted on the same draws; pilot reference, independent and reused; disjoint and nearly disjoint supports, a state with zero draws, i.i.d. labels, exact ties with `α = 1/T₀` in rational arithmetic; two-stage designs with data-dependent counts | never above `α`; largest `0.096α` (fixed references), `0.11α` (search); `E T ≤ 1` and equal to `Π b_j^{n_j}` in all; ties: worst `0.37α`; data-dependent counts: `E T` up to 1.35, miss probability up to `0.52α` |
| `lr_weak_overlap.py` | the same for weakly overlapping chains (`K = 2…5`): search over the reference; same-draw reference against `α` and Wilks' value; pilot reused inside the region | fixed reference: at most `0.21α`; same-draw reference at `α = 0.2`: `0.07α` (`K = 2`), `0.43α` (`K = 3`), `0.82α` (`K = 4`), **`1.18α` and `1.51α`** (`K = 5`, neighbour weight 0.1 and 0.05), and `1.34α` at `α = 0.05`; pilot reused inside the region: 10–40 times the miss probability of an independent pilot, up to `0.47α` |
| `envelope_checks.py` | M1(a), (b), Remarks 2–4 on 10 000 random models with zero densities, infinite sides, unsampled states, sub-mixtures; Remark 3 as stated | identities to `2·10⁻¹⁴`; no violation of the enclosures; Remark 3 false for `ρ_lo` (m1); identity (a) lost with other proportions |
| `bridge_exact.py` | §3.1: bridge identity; exact miss probability of the Chernoff–Hoeffding interval (Bernoulli and three-valued draws); exact joint failure probability for three states, three pairs, with closure; vector `a` fitted on the same draws | identity to `1.3·10⁻¹⁵`; interval: at most `0.63 × 2e^{−t}`; joint failure `< 10⁻⁴ α_f` in 18 cases (very conservative); closure never fails when the edges hold; fitted `a`: `0.0036` at `α_f = 0.9` (no violation found, not covered by the proof) |
| `duality_checks.py` | §3.2: weak and strong duality; inexact inner solves; the repaired bound | F1 |
| `m1lib.py`, `m1_exact.py` | a minimal implementation of the complete procedure of M1(c) (`K ≤ 3`; likelihood-ratio box, bridge, or exact intervals; measured average with `R` an interval; sub-mixtures) and the exact probability of a returned value below `V⁺`: 23 named scenarios and 300 random configurations (Part I), twelve variants (Part II) | never above `α_f + δ`; the sharper `P(wrong and intervals hold) ≤ δ` holds in all — largest `0.21δ` with two states pooled, `0.09δ` in the random search, and `1.000δ` for a single state (`0.282430` against `0.282430`: the level `δ` is attained); the floor of m4(ii) holds in every outcome; Part II: F2, m4, m6, m8 |
| `m2_checks.py` | M2 on 5 945 (pair, `ε`) cases with all `2^M` sign patterns (`M ≤ 10`), zeros and ties; first order; the two-bin example; the corollary exactly (45 configurations) | bound never violated; one sort equals exhaustive search to `3·10⁻¹⁴`; exact/bound: median 0.94, minimum 0.025, maximum 1; first-order ratios `1 ± 10⁻⁴` at `ε = 10⁻⁴`; `2ε` attained; corollary: m7 |
| `m3_checks.py` | M3(i), (ii) exactly; support conditions; allocation for one product and for the mean over bets; Consequence (a) | m5 |
| `section4_checks.py` | §4: the two regimes on a Gaussian/harmonic configuration | m4 |

*Deliberate attempts to break the statements* and their outcome: nearly disjoint supports — valid, intervals
wide; exactly disjoint supports — region is everything, valid; a state with zero draws — valid, its free
energy unconstrained and irrelevant; ties — valid (rational arithmetic); `K = 2`, `λ = υ` — valid; reference
point 8 units from the truth — valid, region large; pilot centre 3 units off — valid, certified value 13–15
times `V⁺`; counts that depend on the data — **bound violated** (F2(b)); pilot quantities taken from the
validation draws — coverage of the region lost at `K = 5` (0.236 and 0.302 against `α = 0.2`), bound of M1 not
violated in the `K = 2` model (II.11: 0.08597 against 0.08586 for the legitimate run); proportions of the whole
sample after an uneven split — **bound violated** (F2(a)); duplicated draws — **bound violated**; `B` from the
sampled points — **bound violated** (m4).

## 6. What was not checked

* The author's implementation, its tests, its experiments and their stored results (on instruction).  Whether
  the code uses a pilot-only reference point, validation proportions, a supremum over the whole grid, and a
  converged inner solve is for the second referee; the mathematics requires all four.
* §8 (measured tables), §9 (relations to the MBAR division's package and its Lean statements), §11.  Only the
  arithmetic of lines 362–363 and the bound column of the table at lines 262–268 were recomputed (both
  right).
* `CERTIFIED_INFERENCE.md` beyond the parts named above; Theorems 4.1 and 5.1 were read and used, and
  exercised numerically only through the single-state case; of `certify.py` only `certify_upper` was read
  (for Remark 1).
* Continuous state spaces.  All enumerations are on spaces of at most five points (the regime check of §4
  uses population integrals on a grid); measurability, essential suprema and integrability were checked on
  paper only.
* The complete procedure for `K ≥ 4`, vector-valued `η`, ellipsoidal `R`, the lower end `V⁻`, and `η` or the
  pool chosen on the validation draws (argued on paper, not run).
* Correlated draws other than exact duplication; replica exchange; chains.
* Rounding.  Everything here is double precision without interval arithmetic; the exact probabilities are
  sums of at most a few hundred thousand terms and are trusted to about ten digits, not proved.
* The note's three configurations of §4 (their parameters are in a script that was not to be read); the
  heuristic was tested on the referee's own configuration and only through the expected log-wealth.
* The literature (Hoeffding's Theorem 1 was used from memory); no search for prior art.
