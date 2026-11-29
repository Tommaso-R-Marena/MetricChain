import Mathlib

/-!
# The last step of Lemma 5.5 (entropic magnification)

After the probabilistic estimates, the proof of Lemma 5.5 ends with the bound

  `ln(Σ_{β not exact} ω(β)/ω*) ≤ 18 m² + m + c₀ m √(j B₀) − j/Λ`

and concludes that this is `≤ −1` when `j ≥ 4 Λ² c₀² m² B₀ + 40 Λ m²`.  This file checks that
conclusion.
-/

namespace IMC

theorem final_estimate (m B0 j Λ c0 : ℝ) (hm : 1 ≤ m) (hB : 0 ≤ B0) (hΛ : 0 < Λ) (hc : 0 ≤ c0)
    (hj : 4 * Λ ^ 2 * c0 ^ 2 * m ^ 2 * B0 + 40 * Λ * m ^ 2 ≤ j) :
    18 * m ^ 2 + m + c0 * m * Real.sqrt (j * B0) - j / Λ ≤ -1 := by
  have hm0 : 0 ≤ m := by linarith
  have hj0 : 0 ≤ j := by
    have h1 : 0 ≤ 4 * Λ ^ 2 * c0 ^ 2 * m ^ 2 * B0 := by positivity
    have h2 : 0 ≤ 40 * Λ * m ^ 2 := by positivity
    linarith
  set s := Real.sqrt j with hs
  set b := Real.sqrt B0 with hb
  have hs0 : 0 ≤ s := Real.sqrt_nonneg j
  have hb0 : 0 ≤ b := Real.sqrt_nonneg B0
  have hs2 : s ^ 2 = j := Real.sq_sqrt hj0
  have hb2 : b ^ 2 = B0 := Real.sq_sqrt hB
  have hsqrt : Real.sqrt (j * B0) = s * b := by
    rw [hs, hb]
    exact Real.sqrt_mul hj0 B0
  rw [hsqrt]
  -- `2 Λ c₀ m b ≤ s`
  have hkey : 2 * Λ * c0 * m * b ≤ s := by
    have hsq : (2 * Λ * c0 * m * b) ^ 2 ≤ s ^ 2 := by
      have h1 : (2 * Λ * c0 * m * b) ^ 2 = 4 * Λ ^ 2 * c0 ^ 2 * m ^ 2 * B0 := by
        rw [← hb2]; ring
      have h2 : 0 ≤ 40 * Λ * m ^ 2 := by positivity
      rw [h1, hs2]
      linarith
    have hnn : 0 ≤ 2 * Λ * c0 * m * b := by positivity
    exact (pow_le_pow_iff_left₀ hnn hs0 (by norm_num)).mp hsq
  -- hence `c₀ m s b ≤ j / (2Λ)`
  have h1 : c0 * m * (s * b) ≤ j / (2 * Λ) := by
    rw [le_div_iff₀ (by positivity)]
    have : (2 * Λ * c0 * m * b) * s ≤ s * s := mul_le_mul_of_nonneg_right hkey hs0
    nlinarith
  -- and `18 m² + m + 1 ≤ j / (2Λ)`
  have h2 : 18 * m ^ 2 + m + 1 ≤ j / (2 * Λ) := by
    rw [le_div_iff₀ (by positivity)]
    have h3 : 0 ≤ 4 * Λ ^ 2 * c0 ^ 2 * m ^ 2 * B0 := by positivity
    have h4 : 40 * Λ * m ^ 2 ≤ j := by linarith
    have h5 : (18 * m ^ 2 + m + 1) ≤ 20 * m ^ 2 := by nlinarith
    calc (18 * m ^ 2 + m + 1) * (2 * Λ) ≤ 20 * m ^ 2 * (2 * Λ) :=
          mul_le_mul_of_nonneg_right h5 (by positivity)
      _ = 40 * Λ * m ^ 2 := by ring
      _ ≤ j := h4
  have h6 : j / Λ = j / (2 * Λ) + j / (2 * Λ) := by
    field_simp
    ring
  linarith

end IMC
