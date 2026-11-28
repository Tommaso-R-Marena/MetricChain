import Mathlib
import MBAR.EValue

/-!
# A joint e-value for free energies and an observable (finite support)

Certified MBAR, Phase III, `docs/mbar/phase3/MATHEMATICS_PHASE3.md` Theorem E1 and Corollary E1'.
Under stratified sampling with counts `n k`, for a label predictor `lam` (`Σ_k lam_k ≤ 1`) and a
nonnegative function `phi` of the point with `Σ_x phi(x) · Σ_j n_j p_j(x) ≤ N`
(i.e. `∫ phi · m ≤ 1` for the sampling mixture `m`):

* `joint_evalue`         : `E[ Π_k Π_i lam_k · phi · m / (s_k p_k) ] ≤ 1`;
* `joint_evalue_betting` : the case `phi = 1 − b·z` with `b·z ≤ 1` and `Σ_x z(x)·m(x) ≥ 0`
  (the null hypothesis of the product test): the label likelihood ratio and the betting factor may be
  multiplied **on the same draws**.

Both are instances of `Model.stratified_evalue`.  Not formalised: the sequential statement (Ville).
-/

open Finset

namespace MBAR

namespace Model

variable {ι α : Type*} [Fintype ι] [Fintype α] [DecidableEq ι] (M : Model ι α)

/-- `g_k(x) = lam_k(x) · phi(x) · (Σ_j n_j p_j(x)) / (n_k p_k(x))` on `p_k(x) > 0`, `n_k > 0`. -/
noncomputable def jointFactor (n : ι → ℕ) (lam : ι → α → ℝ) (phi : α → ℝ) (k : ι) (x : α) : ℝ :=
  if M.p k x = 0 ∨ n k = 0 then 0
  else lam k x * phi x * (∑ j, (n j : ℝ) * M.p j x) / ((n k : ℝ) * M.p k x)

omit [DecidableEq ι] in
lemma jointFactor_nonneg (n : ι → ℕ) {lam : ι → α → ℝ} {phi : α → ℝ}
    (hlam : ∀ k x, 0 ≤ lam k x) (hphi : ∀ x, 0 ≤ phi x) (k : ι) (x : α) :
    0 ≤ M.jointFactor n lam phi k x := by
  unfold jointFactor
  split_ifs with h
  · exact le_rfl
  · have h1 : 0 ≤ ∑ j, (n j : ℝ) * M.p j x :=
      Finset.sum_nonneg (fun j _ => mul_nonneg (Nat.cast_nonneg _) (M.nonneg j x))
    exact div_nonneg (mul_nonneg (mul_nonneg (hlam k x) (hphi x)) h1)
      (mul_nonneg (Nat.cast_nonneg _) (M.nonneg k x))

/-- **Joint e-value** (Theorem E1, finite support). -/
theorem joint_evalue {n : ι → ℕ} (hN : 0 < ∑ k, n k) {lam : ι → α → ℝ} {phi : α → ℝ}
    (hlam : ∀ k x, 0 ≤ lam k x) (hlam1 : ∀ x, ∑ k, lam k x ≤ 1) (hphi : ∀ x, 0 ≤ phi x)
    (hphi1 : ∑ x, phi x * (∑ j, (n j : ℝ) * M.p j x) ≤ ∑ j, (n j : ℝ)) :
    ∑ x : Sample n α, M.prob n x * stat n (M.jointFactor n lam phi) x ≤ 1 := by
  refine M.stratified_evalue hN (M.jointFactor_nonneg n hlam hphi) ?_
  have hm : ∀ x, 0 ≤ ∑ j, (n j : ℝ) * M.p j x :=
    fun x => Finset.sum_nonneg (fun j _ => mul_nonneg (Nat.cast_nonneg _) (M.nonneg j x))
  -- pointwise: n_k p_k(x) g_k(x) ≤ lam_k(x) phi(x) Σ_j n_j p_j(x)
  have hpt : ∀ k x, (n k : ℝ) * (M.p k x * M.jointFactor n lam phi k x)
      ≤ lam k x * (phi x * ∑ j, (n j : ℝ) * M.p j x) := by
    intro k x
    unfold jointFactor
    split_ifs with h
    · rw [mul_zero, mul_zero]
      exact mul_nonneg (hlam k x) (mul_nonneg (hphi x) (hm x))
    · have hp : M.p k x ≠ 0 := fun h0 => h (Or.inl h0)
      have hn0 : n k ≠ 0 := fun h0 => h (Or.inr h0)
      have hn : (n k : ℝ) ≠ 0 := by exact_mod_cast hn0
      have e : (n k : ℝ) * (M.p k x * (lam k x * phi x * (∑ j, (n j : ℝ) * M.p j x)
            / ((n k : ℝ) * M.p k x)))
          = lam k x * (phi x * ∑ j, (n j : ℝ) * M.p j x) := by
        field_simp
      rw [e]
  calc ∑ k, (n k : ℝ) * M.E k (M.jointFactor n lam phi k)
      = ∑ k, ∑ x, (n k : ℝ) * (M.p k x * M.jointFactor n lam phi k x) := by
        simp only [E, Finset.mul_sum]
    _ ≤ ∑ k, ∑ x, lam k x * (phi x * ∑ j, (n j : ℝ) * M.p j x) :=
        Finset.sum_le_sum (fun k _ => Finset.sum_le_sum (fun x _ => hpt k x))
    _ = ∑ x, (phi x * ∑ j, (n j : ℝ) * M.p j x) * ∑ k, lam k x := by
        rw [Finset.sum_comm]
        refine Finset.sum_congr rfl (fun x _ => ?_)
        rw [← Finset.sum_mul, mul_comm]
    _ ≤ ∑ x, (phi x * ∑ j, (n j : ℝ) * M.p j x) * 1 :=
        Finset.sum_le_sum (fun x _ =>
          mul_le_mul_of_nonneg_left (hlam1 x) (mul_nonneg (hphi x) (hm x)))
    _ = ∑ x, phi x * ∑ j, (n j : ℝ) * M.p j x := by simp only [mul_one]
    _ ≤ ∑ j, (n j : ℝ) := hphi1

/-- **The label likelihood ratio times a betting factor, on the same draws** (Corollary E1'):
`phi = 1 − b z` with `b z ≤ 1` and `Σ_x z(x) Σ_j n_j p_j(x) ≥ 0` (the null of the product test). -/
theorem joint_evalue_betting {n : ι → ℕ} (hN : 0 < ∑ k, n k) {lam : ι → α → ℝ} {z : α → ℝ}
    {b : ℝ} (hlam : ∀ k x, 0 ≤ lam k x) (hlam1 : ∀ x, ∑ k, lam k x ≤ 1) (hb : 0 ≤ b)
    (hz : ∀ x, b * z x ≤ 1) (hnull : 0 ≤ ∑ x, z x * (∑ j, (n j : ℝ) * M.p j x)) :
    ∑ x : Sample n α, M.prob n x * stat n (M.jointFactor n lam (fun x => 1 - b * z x)) x ≤ 1 := by
  refine M.joint_evalue hN hlam hlam1 (fun x => by linarith [hz x]) ?_
  have h1 : ∑ x, (1 - b * z x) * (∑ j, (n j : ℝ) * M.p j x)
      = (∑ x, ∑ j, (n j : ℝ) * M.p j x) - b * ∑ x, z x * (∑ j, (n j : ℝ) * M.p j x) := by
    rw [Finset.mul_sum, ← Finset.sum_sub_distrib]
    exact Finset.sum_congr rfl (fun x _ => by ring)
  have h2 : ∑ x, ∑ j, (n j : ℝ) * M.p j x = ∑ j, (n j : ℝ) := by
    rw [Finset.sum_comm]
    exact Finset.sum_congr rfl (fun j _ => by rw [← Finset.mul_sum, M.sum_one j, mul_one])
  rw [h1, h2]
  linarith [mul_nonneg hb hnull]

end Model

end MBAR
