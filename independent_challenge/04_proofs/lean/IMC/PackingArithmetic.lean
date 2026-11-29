import Mathlib.Tactic

/-!
# The arithmetic of Lemma 6.1 (perfect matchings → exact packings)

With `R = n + 13`, `D = 2 n R (R + 1)`, `B₀ = 30 D + 7`, the items have the sizes

* `10 D − i R − j R² + 4`   (edge `x_i y_j`),
* `10 D + i R + 1`, `11 D + i R + 1`   (actual / dummy item of `x_i`),
* `10 D + j R² + 2`, `9 D + j R² + 2`   (actual / dummy item of `y_j`).

This file proves the number-theoretic core of Lemma 6.1(b):

* `IMC.size_bounds_*` : every size lies in `[9 D, 12 D]`, and `D ≥ 2`;
* `IMC.length_eq_three` : a list of numbers in `[9 D, 12 D]` with sum `30 D + 7` has length `3`;
* `IMC.residues_sum` and `IMC.residues_perm` : three numbers `≡ 1, 2 or 4 (mod R)`, `R ≥ 14`, with
  sum `≡ 7 (mod R)` have residues `1, 2, 4` in some order — so the three items are one edge item,
  one `x`-item and one `y`-item;
* `IMC.triple_sum_iff` : such a triple has sum `B₀` iff the indices agree and the two vertex items
  are both actual or both dummy.

The counting of the exact maps from these facts (the last paragraph of the proof of Lemma 6.1) is not
formalised.
-/

namespace IMC

/-- If `R ≥ 14` divides a number of absolute value `< 14`, that number is `0`. -/
theorem mul_eq_small (R k c : ℤ) (hR : 14 ≤ R) (h : R * k = c) (hc1 : -14 < c) (hc2 : c < 14) :
    k = 0 ∧ c = 0 := by
  have hk : k = 0 := by
    by_contra hne
    rcases lt_or_gt_of_ne hne with hneg | hpos
    · have : R * k ≤ R * (-1) := mul_le_mul_of_nonneg_left (by omega) (by omega)
      omega
    · have : R * 1 ≤ R * k := mul_le_mul_of_nonneg_left (by omega) (by omega)
      omega
  subst hk
  simp at h
  exact ⟨rfl, h.symm⟩

/-- Three numbers congruent to `1`, `2` or `4` modulo `R ≥ 14` whose sum is congruent to `7` have
residues adding up to exactly `7`. -/
theorem residues_sum (R q1 q2 q3 Q r1 r2 r3 : ℤ) (hR : 14 ≤ R)
    (h1 : r1 = 1 ∨ r1 = 2 ∨ r1 = 4) (h2 : r2 = 1 ∨ r2 = 2 ∨ r2 = 4)
    (h3 : r3 = 1 ∨ r3 = 2 ∨ r3 = 4)
    (h : (R * q1 + r1) + (R * q2 + r2) + (R * q3 + r3) = R * Q + 7) :
    r1 + r2 + r3 = 7 := by
  have hk : R * (q1 + q2 + q3 - Q) = 7 - (r1 + r2 + r3) := by linear_combination h
  have := mul_eq_small R (q1 + q2 + q3 - Q) (7 - (r1 + r2 + r3)) hR hk (by omega) (by omega)
  omega

/-- Residues in `{1, 2, 4}` adding up to `7` are `1, 2, 4` in some order. -/
theorem residues_perm (r1 r2 r3 : ℤ)
    (h1 : r1 = 1 ∨ r1 = 2 ∨ r1 = 4) (h2 : r2 = 1 ∨ r2 = 2 ∨ r2 = 4)
    (h3 : r3 = 1 ∨ r3 = 2 ∨ r3 = 4) (h : r1 + r2 + r3 = 7) :
    (r1 = 1 ∧ r2 = 2 ∧ r3 = 4) ∨ (r1 = 1 ∧ r2 = 4 ∧ r3 = 2) ∨ (r1 = 2 ∧ r2 = 1 ∧ r3 = 4) ∨
    (r1 = 2 ∧ r2 = 4 ∧ r3 = 1) ∨ (r1 = 4 ∧ r2 = 1 ∧ r3 = 2) ∨ (r1 = 4 ∧ r2 = 2 ∧ r3 = 1) := by
  rcases h1 with rfl | rfl | rfl <;> rcases h2 with rfl | rfl | rfl <;>
    rcases h3 with rfl | rfl | rfl <;> simp at h ⊢

/-- The quantity `D = 2 n R (R + 1)` for `R = n + 13`. -/
def Dn (n : ℤ) : ℤ := 2 * n * (n + 13) * (n + 13 + 1)

theorem Dn_ge (n : ℤ) (hn : 1 ≤ n) : 420 ≤ Dn n := by
  unfold Dn
  nlinarith [mul_pos (show (0 : ℤ) < n by omega) (show (0 : ℤ) < n by omega)]

/-- `i R + j R² ≤ D / 2` for `1 ≤ i, j ≤ n`: here in the form `2 (i R + j R²) ≤ D`. -/
theorem index_part_le (n i j : ℤ) (hn : 1 ≤ n) (hi : 0 ≤ i ∧ i ≤ n) (hj : 0 ≤ j ∧ j ≤ n) :
    2 * (i * (n + 13) + j * (n + 13) ^ 2) ≤ Dn n := by
  unfold Dn
  have hR : (0 : ℤ) ≤ n + 13 := by omega
  have h1 : i * (n + 13) ≤ n * (n + 13) := mul_le_mul_of_nonneg_right hi.2 hR
  have h2 : j * (n + 13) ^ 2 ≤ n * (n + 13) ^ 2 := mul_le_mul_of_nonneg_right hj.2 (by positivity)
  nlinarith

theorem size_bounds_edge (n i j : ℤ) (hn : 1 ≤ n) (hi : 1 ≤ i ∧ i ≤ n) (hj : 1 ≤ j ∧ j ≤ n) :
    9 * Dn n ≤ 10 * Dn n - i * (n + 13) - j * (n + 13) ^ 2 + 4 ∧
    10 * Dn n - i * (n + 13) - j * (n + 13) ^ 2 + 4 ≤ 12 * Dn n := by
  have h := index_part_le n i j hn ⟨by omega, hi.2⟩ ⟨by omega, hj.2⟩
  have hD := Dn_ge n hn
  have hpos : 0 ≤ i * (n + 13) + j * (n + 13) ^ 2 := by
    have : 0 ≤ i * (n + 13) := mul_nonneg (by omega) (by omega)
    have : 0 ≤ j * (n + 13) ^ 2 := mul_nonneg (by omega) (by positivity)
    omega
  constructor <;> linarith

theorem size_bounds_x (n i c : ℤ) (hn : 1 ≤ n) (hi : 1 ≤ i ∧ i ≤ n) (hc : c = 10 ∨ c = 11) :
    9 * Dn n ≤ c * Dn n + i * (n + 13) + 1 ∧ c * Dn n + i * (n + 13) + 1 ≤ 12 * Dn n := by
  have h := index_part_le n i 0 hn ⟨by omega, hi.2⟩ ⟨le_refl 0, by omega⟩
  have hD := Dn_ge n hn
  have hpos : 0 ≤ i * (n + 13) := mul_nonneg (by omega) (by omega)
  rcases hc with rfl | rfl <;> constructor <;> nlinarith

theorem size_bounds_y (n j c : ℤ) (hn : 1 ≤ n) (hj : 1 ≤ j ∧ j ≤ n) (hc : c = 9 ∨ c = 10) :
    9 * Dn n ≤ c * Dn n + j * (n + 13) ^ 2 + 2 ∧ c * Dn n + j * (n + 13) ^ 2 + 2 ≤ 12 * Dn n := by
  have h := index_part_le n 0 j hn ⟨le_refl 0, by omega⟩ ⟨by omega, hj.2⟩
  have hD := Dn_ge n hn
  have hpos : 0 ≤ j * (n + 13) ^ 2 := mul_nonneg (by omega) (by positivity)
  rcases hc with rfl | rfl <;> constructor <;> nlinarith

theorem sum_ge_of_forall_ge (c : ℤ) (L : List ℤ) (hL : ∀ s ∈ L, c ≤ s) :
    (L.length : ℤ) * c ≤ L.sum := by
  induction L with
  | nil => simp
  | cons a t ih =>
    have ha := hL a (by simp)
    have ht := ih (fun s hs => hL s (by simp [hs]))
    simp only [List.length_cons, List.sum_cons]
    push_cast
    linarith

theorem sum_le_of_forall_le (c : ℤ) (L : List ℤ) (hL : ∀ s ∈ L, s ≤ c) :
    L.sum ≤ (L.length : ℤ) * c := by
  induction L with
  | nil => simp
  | cons a t ih =>
    have ha := hL a (by simp)
    have ht := ih (fun s hs => hL s (by simp [hs]))
    simp only [List.length_cons, List.sum_cons]
    push_cast
    linarith

/-- A list of numbers in `[9 D, 12 D]` whose sum is `30 D + 7` has exactly three elements
(`D ≥ 2`). -/
theorem length_eq_three (D : ℤ) (hD : 2 ≤ D) (L : List ℤ)
    (hL : ∀ s ∈ L, 9 * D ≤ s ∧ s ≤ 12 * D) (hsum : L.sum = 30 * D + 7) : L.length = 3 := by
  have hlow := sum_ge_of_forall_ge (9 * D) L (fun s hs => (hL s hs).1)
  have hhigh := sum_le_of_forall_le (12 * D) L (fun s hs => (hL s hs).2)
  rw [hsum] at hlow hhigh
  have h4 : (L.length : ℤ) < 4 := by
    by_contra hcon
    have h4' : (4 : ℤ) ≤ L.length := not_lt.mp hcon
    nlinarith
  have h2 : (2 : ℤ) < L.length := by
    by_contra hcon
    have h2' : (L.length : ℤ) ≤ 2 := not_lt.mp hcon
    nlinarith
  omega

/-- **The triples of total size `B₀`.**  An edge item of `x_i y_j`, an item of `x_{i'}` with
coefficient `c ∈ {10, 11}` and an item of `y_{j'}` with coefficient `c' ∈ {9, 10}` have total size
`30 D + 7` iff `i' = i`, `j' = j` and `c + c' = 20` (both actual: `10 + 10`; both dummy: `11 + 9`). -/
theorem triple_sum_iff (n i j i' j' c c' : ℤ) (hn : 1 ≤ n)
    (hi : 1 ≤ i ∧ i ≤ n) (hj : 1 ≤ j ∧ j ≤ n) (hi' : 1 ≤ i' ∧ i' ≤ n) (hj' : 1 ≤ j' ∧ j' ≤ n)
    (hc : c = 10 ∨ c = 11) (hc' : c' = 9 ∨ c' = 10) :
    (10 * Dn n - i * (n + 13) - j * (n + 13) ^ 2 + 4) + (c * Dn n + i' * (n + 13) + 1)
        + (c' * Dn n + j' * (n + 13) ^ 2 + 2) = 30 * Dn n + 7
      ↔ (c + c' = 20 ∧ i' = i ∧ j' = j) := by
  constructor
  · intro h
    -- the equation in the form  e D + a R + b R² = 0
    have hR : (14 : ℤ) ≤ n + 13 := by omega
    have heq : (c + c' - 20) * Dn n + (i' - i) * (n + 13) + (j' - j) * (n + 13) ^ 2 = 0 := by
      linarith
    -- |a R + b R²| ≤ (n − 1)(R + R²) < D
    have hb1 : (i' - i) * (n + 13) ≤ (n - 1) * (n + 13) :=
      mul_le_mul_of_nonneg_right (by omega) (by omega)
    have hb2 : -((n - 1) * (n + 13)) ≤ (i' - i) * (n + 13) := by
      have : (-(n - 1)) * (n + 13) ≤ (i' - i) * (n + 13) :=
        mul_le_mul_of_nonneg_right (by omega) (by omega)
      linarith
    have hb3 : (j' - j) * (n + 13) ^ 2 ≤ (n - 1) * (n + 13) ^ 2 :=
      mul_le_mul_of_nonneg_right (by omega) (by positivity)
    have hb4 : -((n - 1) * (n + 13) ^ 2) ≤ (j' - j) * (n + 13) ^ 2 := by
      have : (-(n - 1)) * (n + 13) ^ 2 ≤ (j' - j) * (n + 13) ^ 2 :=
        mul_le_mul_of_nonneg_right (by omega) (by positivity)
      linarith
    have hDbig : (n - 1) * (n + 13) + (n - 1) * (n + 13) ^ 2 < Dn n := by
      unfold Dn
      nlinarith [mul_pos (show (0 : ℤ) < n + 13 by omega) (show (0 : ℤ) < n + 13 by omega)]
    -- hence c + c' = 20
    have he : c + c' = 20 := by
      rcases hc with rfl | rfl <;> rcases hc' with rfl | rfl
      · exfalso; nlinarith
      · norm_num
      · norm_num
      · exfalso; nlinarith
    -- then a + b R = 0
    have hab : (n + 13) * ((i' - i) + (j' - j) * (n + 13)) = 0 := by
      have : (c + c' - 20) = 0 := by omega
      rw [this] at heq
      linarith [heq]
    have hab' : (i' - i) + (j' - j) * (n + 13) = 0 := by
      rcases mul_eq_zero.mp hab with h0 | h0
      · omega
      · exact h0
    -- |a| < R forces b = 0
    have hbz : j' - j = 0 := by
      by_contra hne
      rcases lt_or_gt_of_ne hne with hneg | hpos
      · have : (j' - j) * (n + 13) ≤ (-1) * (n + 13) :=
          mul_le_mul_of_nonneg_right (by omega) (by omega)
        omega
      · have : 1 * (n + 13) ≤ (j' - j) * (n + 13) :=
          mul_le_mul_of_nonneg_right (by omega) (by omega)
        omega
    have haz : i' - i = 0 := by
      rw [hbz] at hab'
      simpa using hab'
    exact ⟨he, by omega, by omega⟩
  · rintro ⟨he, rfl, rfl⟩
    have : c' = 20 - c := by omega
    subst this
    ring

end IMC
