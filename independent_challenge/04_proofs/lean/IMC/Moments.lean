import Mathlib

/-!
# The algebra of Lemma 5.2

With `r = √x`, `z₁ = 1/(1 + r)`, `μ(z) = x z / ((1 − z)(1 − z + x z))`:

* `IMC.mu_z1` : `μ(z₁) = 1`;
* `IMC.second_moment_bound_z1` : `x z₁ (1 + z₁)/(1 − z₁)³ = (1 + r)(2 + r)/r` (the constant `V`);
* `IMC.second_moment_bound_mono` : `x z (1 + z)/(1 − z)³` is non-decreasing in `z ∈ (0, 1)`;
* `IMC.z_lower_bound` : if `0 < z ≤ z₁` and `μ(z) ≥ 1/2` then `z ≥ 1/(2 (1 + r)²)` (the constant `ζ`);
* `IMC.V_gt_five` : `(1 + r)(2 + r)/r > 5` for `r > 0`.

The series identities `Σ l z^l = z/(1−z)²` and `Σ l² z^l = z(1+z)/(1−z)³` behind the formulas for the
moments of `ξ` are not formalised here.
-/

namespace IMC

theorem mu_z1 (r : ℝ) (hr : 0 < r) :
    r ^ 2 * (1 / (1 + r)) / ((1 - 1 / (1 + r)) * (1 - 1 / (1 + r) + r ^ 2 * (1 / (1 + r)))) = 1 := by
  have h1 : (1 + r) ≠ 0 := by positivity
  have hr' : r ≠ 0 := ne_of_gt hr
  have e1 : 1 - 1 / (1 + r) = r / (1 + r) := by field_simp; ring
  have e2 : 1 - 1 / (1 + r) + r ^ 2 * (1 / (1 + r)) = r := by field_simp; ring
  rw [e2, e1]
  field_simp

theorem second_moment_bound_z1 (r : ℝ) (hr : 0 < r) :
    r ^ 2 * (1 / (1 + r)) * (1 + 1 / (1 + r)) / (1 - 1 / (1 + r)) ^ 3 = (1 + r) * (2 + r) / r := by
  have h1 : (1 + r) ≠ 0 := by positivity
  have hr' : r ≠ 0 := ne_of_gt hr
  have e1 : 1 - 1 / (1 + r) = r / (1 + r) := by field_simp; ring
  rw [e1]
  field_simp
  ring

theorem second_moment_bound_mono (x z w : ℝ) (hx : 0 ≤ x) (hz : 0 < z) (hzw : z ≤ w) (hw : w < 1) :
    x * z * (1 + z) / (1 - z) ^ 3 ≤ x * w * (1 + w) / (1 - w) ^ 3 := by
  have h1 : 0 < 1 - w := by linarith
  have h2 : 0 < 1 - z := by linarith
  have hnum : x * z * (1 + z) ≤ x * w * (1 + w) := by
    have : z * (1 + z) ≤ w * (1 + w) := by nlinarith
    nlinarith
  have hden : (1 - w) ^ 3 ≤ (1 - z) ^ 3 := by
    exact pow_le_pow_left₀ h1.le (by linarith) 3
  have hnum0 : 0 ≤ x * w * (1 + w) := by
    have : 0 ≤ w := by linarith
    positivity
  calc x * z * (1 + z) / (1 - z) ^ 3 ≤ x * w * (1 + w) / (1 - z) ^ 3 :=
        div_le_div_of_nonneg_right hnum (by positivity)
    _ ≤ x * w * (1 + w) / (1 - w) ^ 3 :=
        div_le_div_of_nonneg_left hnum0 (by positivity) hden

theorem z_lower_bound (r z : ℝ) (hr : 0 < r) (hz : 0 < z) (hz1 : z ≤ 1 / (1 + r))
    (hmu : 1 / 2 ≤ r ^ 2 * z / ((1 - z) * (1 - z + r ^ 2 * z))) :
    1 / (2 * (1 + r) ^ 2) ≤ z := by
  have h1r : 0 < 1 + r := by positivity
  have hzlt : z < 1 := by
    have : 1 / (1 + r) < 1 := by rw [div_lt_one h1r]; linarith
    linarith
  have h1z : 0 < 1 - z := by linarith
  have hden : 0 < (1 - z) * (1 - z + r ^ 2 * z) := by positivity
  -- from the hypothesis: (1 − z)(1 − z + r² z) ≤ 2 r² z, hence (1 − z)² ≤ 2 r² z
  have h2 : (1 - z) * (1 - z + r ^ 2 * z) ≤ 2 * (r ^ 2 * z) := by
    rw [div_le_div_iff₀ (by norm_num) hden] at hmu
    linarith
  have h3 : (1 - z) ^ 2 ≤ 2 * (r ^ 2 * z) := by
    have : 0 ≤ (1 - z) * (r ^ 2 * z) := by positivity
    nlinarith
  -- 1 − z ≥ r/(1 + r)
  have h4 : r / (1 + r) ≤ 1 - z := by
    have : 1 - 1 / (1 + r) = r / (1 + r) := by field_simp; ring
    linarith
  have h5 : (r / (1 + r)) ^ 2 ≤ (1 - z) ^ 2 := by
    exact pow_le_pow_left₀ (by positivity) h4 2
  have h6 : (r / (1 + r)) ^ 2 ≤ 2 * (r ^ 2 * z) := le_trans h5 h3
  have h7 : (r / (1 + r)) ^ 2 = r ^ 2 / (1 + r) ^ 2 := by rw [div_pow]
  rw [h7] at h6
  rw [div_le_iff₀ (by positivity)]
  have h8 : r ^ 2 ≤ 2 * (r ^ 2 * z) * (1 + r) ^ 2 := by
    rwa [div_le_iff₀ (by positivity)] at h6
  have hr2 : 0 < r ^ 2 := by positivity
  nlinarith

theorem V_gt_five (r : ℝ) (hr : 0 < r) : 5 < (1 + r) * (2 + r) / r := by
  rw [lt_div_iff₀ hr]
  nlinarith [sq_nonneg (r - 1.41)]

end IMC
