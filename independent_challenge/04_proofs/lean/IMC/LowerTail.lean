import Mathlib

/-!
# Lemma 5.3 (lower tail of a sum of non-negative independent variables)

For independent non-negative random variables `X i` (`i ∈ s`) with `E (X i)² ≤ V` and `t > 0`:

  `P( Σ_{i ∈ s} X i ≤ Σ_{i ∈ s} E (X i) − t ) ≤ exp( − t² / (2 |s| V) )`.

This is the only probabilistic inequality used in the proof of Lemma 5.5 besides Chebyshev's
inequality.  (The text states it for identically distributed variables; that is not needed.)
-/

open MeasureTheory ProbabilityTheory Finset

namespace IMC

/-- For `u ≥ 0`: `exp (−u) ≤ 1 − u + u²/2`. -/
theorem exp_neg_le_quadratic (u : ℝ) (hu : 0 ≤ u) : Real.exp (-u) ≤ 1 - u + u ^ 2 / 2 := by
  have h1 : 1 + u + u ^ 2 / 2 ≤ Real.exp u := Real.quadratic_le_exp_of_nonneg hu
  have hpos : 0 < 1 + u + u ^ 2 / 2 := by positivity
  have hexp : 0 < Real.exp u := Real.exp_pos u
  rw [Real.exp_neg]
  have hq : 0 < 1 - u + u ^ 2 / 2 := by nlinarith [sq_nonneg (u - 1)]
  rw [inv_le_comm₀ hexp hq]
  have h2 : (1 - u + u ^ 2 / 2)⁻¹ ≤ 1 + u + u ^ 2 / 2 := by
    rw [inv_le_iff_one_le_mul₀ hq]
    nlinarith [sq_nonneg (u ^ 2)]
  linarith

variable {Ω : Type*} [MeasurableSpace Ω] {μ : Measure Ω}

/-- Bound on the moment generating function of a non-negative variable at `−λ ≤ 0`. -/
theorem mgf_neg_le [IsProbabilityMeasure μ] (X : Ω → ℝ) (hnn : ∀ ω, 0 ≤ X ω)
    (hint : Integrable X μ) (hint2 : Integrable (fun ω => X ω ^ 2) μ) (V : ℝ)
    (hV : ∫ ω, X ω ^ 2 ∂μ ≤ V) (lam : ℝ) (hlam : 0 ≤ lam) :
    mgf X μ (-lam) ≤ Real.exp (-lam * ∫ ω, X ω ∂μ + lam ^ 2 * V / 2) := by
  have hpt : ∀ ω, Real.exp (-lam * X ω) ≤ 1 - lam * X ω + lam ^ 2 * X ω ^ 2 / 2 := by
    intro ω
    have h := exp_neg_le_quadratic (lam * X ω) (mul_nonneg hlam (hnn ω))
    have e1 : -lam * X ω = -(lam * X ω) := by ring
    have e2 : (lam * X ω) ^ 2 = lam ^ 2 * X ω ^ 2 := by ring
    rw [e1]
    linarith
  have hi1 : Integrable (fun ω => lam * X ω) μ := hint.const_mul lam
  have hi2 : Integrable (fun ω => lam ^ 2 * X ω ^ 2 / 2) μ := (hint2.const_mul (lam ^ 2)).div_const 2
  have hi3 : Integrable (fun ω => (1 : ℝ) - lam * X ω) μ := (integrable_const (1 : ℝ)).sub hi1
  have hintR : Integrable (fun ω => 1 - lam * X ω + lam ^ 2 * X ω ^ 2 / 2) μ := hi3.add hi2
  have hle : mgf X μ (-lam) ≤ ∫ ω, (1 - lam * X ω + lam ^ 2 * X ω ^ 2 / 2) ∂μ := by
    unfold mgf
    apply integral_mono_of_nonneg
    · exact Filter.Eventually.of_forall (fun ω => (Real.exp_pos _).le)
    · exact hintR
    · exact Filter.Eventually.of_forall hpt
  have hcalc : ∫ ω, (1 - lam * X ω + lam ^ 2 * X ω ^ 2 / 2) ∂μ
      = 1 - lam * ∫ ω, X ω ∂μ + lam ^ 2 * (∫ ω, X ω ^ 2 ∂μ) / 2 := by
    rw [integral_add hi3 hi2, integral_sub (integrable_const (1 : ℝ)) hi1, integral_const_mul,
      integral_div, integral_const_mul]
    simp
  have h3 : lam ^ 2 * (∫ ω, X ω ^ 2 ∂μ) ≤ lam ^ 2 * V :=
    mul_le_mul_of_nonneg_left hV (sq_nonneg lam)
  have h4 := Real.add_one_le_exp (-lam * ∫ ω, X ω ∂μ + lam ^ 2 * V / 2)
  linarith

/-- **Lemma 5.3.**  Lower tail bound for a sum of independent non-negative variables with bounded
second moments. -/
theorem lower_tail [IsProbabilityMeasure μ] {ι : Type*} (s : Finset ι) (X : ι → Ω → ℝ)
    (hindep : iIndepFun X μ) (hmeas : ∀ i, Measurable (X i)) (hnn : ∀ i ω, 0 ≤ X i ω)
    (hint : ∀ i, Integrable (X i) μ) (hint2 : ∀ i, Integrable (fun ω => X i ω ^ 2) μ)
    (V : ℝ) (hVpos : 0 < V) (hV : ∀ i, ∫ ω, X i ω ^ 2 ∂μ ≤ V)
    (hcard : 0 < s.card) (t : ℝ) (ht : 0 < t) :
    μ.real {ω | ∑ i ∈ s, X i ω ≤ (∑ i ∈ s, ∫ ω, X i ω ∂μ) - t}
      ≤ Real.exp (-(t ^ 2) / (2 * s.card * V)) := by
  have hcpos : (0 : ℝ) < s.card := by exact_mod_cast hcard
  set lam : ℝ := t / (s.card * V) with hlamdef
  have hlam0 : 0 ≤ lam := by positivity
  set E : ℝ := ∑ i ∈ s, ∫ ω, X i ω ∂μ with hE
  -- the sum as a function
  have hsum_fun : ∀ ω, (∑ i ∈ s, X i) ω = ∑ i ∈ s, X i ω := fun ω => Finset.sum_apply ω s X
  have hSmeas : Measurable (∑ i ∈ s, X i) := by
    have h : Measurable (fun a => ∑ i ∈ s, X i a) := Finset.measurable_sum s (fun i _ => hmeas i)
    have heq : (∑ i ∈ s, X i) = (fun a => ∑ i ∈ s, X i a) := funext hsum_fun
    rw [heq]
    exact h
  have hSnn : ∀ ω, 0 ≤ (∑ i ∈ s, X i) ω := by
    intro ω
    rw [hsum_fun]
    exact Finset.sum_nonneg (fun i _ => hnn i ω)
  -- integrability of exp(−λ S): it is bounded by 1
  have hSint : Integrable (fun ω => Real.exp (-lam * (∑ i ∈ s, X i) ω)) μ := by
    apply Integrable.mono' (integrable_const (1 : ℝ))
    · exact ((measurable_const.mul hSmeas).exp).aestronglyMeasurable
    · apply Filter.Eventually.of_forall
      intro ω
      rw [Real.norm_eq_abs, abs_of_pos (Real.exp_pos _)]
      apply Real.exp_le_one_iff.mpr
      have := mul_nonneg hlam0 (hSnn ω)
      linarith
  -- Chernoff bound
  have hch := measure_le_le_exp_mul_mgf (μ := μ) (X := ∑ i ∈ s, X i) (t := -lam) (E - t)
    (by linarith) hSint
  have hset : {ω | (∑ i ∈ s, X i) ω ≤ E - t} = {ω | ∑ i ∈ s, X i ω ≤ E - t} := by
    ext ω
    simp only [Set.mem_setOf_eq, hsum_fun]
  rw [hset] at hch
  -- the moment generating function of the sum
  have hmgf : mgf (∑ i ∈ s, X i) μ (-lam) = ∏ i ∈ s, mgf (X i) μ (-lam) :=
    hindep.mgf_sum hmeas s
  have hprod : ∏ i ∈ s, mgf (X i) μ (-lam)
      ≤ ∏ i ∈ s, Real.exp (-lam * ∫ ω, X i ω ∂μ + lam ^ 2 * V / 2) :=
    Finset.prod_le_prod (fun i _ => mgf_nonneg)
      (fun i _ => mgf_neg_le (X i) (hnn i) (hint i) (hint2 i) V (hV i) lam hlam0)
  have hprod_eq : ∏ i ∈ s, Real.exp (-lam * ∫ ω, X i ω ∂μ + lam ^ 2 * V / 2)
      = Real.exp (-lam * E + s.card * (lam ^ 2 * V / 2)) := by
    rw [← Real.exp_sum]
    congr 1
    rw [Finset.sum_add_distrib, ← Finset.mul_sum, Finset.sum_const, nsmul_eq_mul]
  have hfinal : Real.exp (-(-lam) * (E - t)) * Real.exp (-lam * E + s.card * (lam ^ 2 * V / 2))
      = Real.exp (-(t ^ 2) / (2 * s.card * V)) := by
    rw [← Real.exp_add]
    congr 1
    rw [hlamdef]
    field_simp
    ring
  calc μ.real {ω | ∑ i ∈ s, X i ω ≤ E - t}
      ≤ Real.exp (-(-lam) * (E - t)) * mgf (∑ i ∈ s, X i) μ (-lam) := hch
    _ = Real.exp (-(-lam) * (E - t)) * ∏ i ∈ s, mgf (X i) μ (-lam) := by rw [hmgf]
    _ ≤ Real.exp (-(-lam) * (E - t)) * Real.exp (-lam * E + s.card * (lam ^ 2 * V / 2)) := by
        rw [← hprod_eq]
        exact mul_le_mul_of_nonneg_left hprod (Real.exp_pos _).le
    _ = Real.exp (-(t ^ 2) / (2 * s.card * V)) := hfinal

end IMC
