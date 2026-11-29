import Mathlib

/-!
# The probe inversion (Part I, Lemma 3.5)

`g x r b = Σ_i C(r, i) [b]_i x^i` is the weight contributed by `r` probes that may be attached to
`b` free sites.  By Proposition 3.4,
`Z r s = Σ_{b < m} Σ_{a ≤ W} Q b a · g x r b · g x s a`.

* `IMC.alt_choose_choose` : `Σ_{r ≤ i} (−1)^{i−r} C(i, r) C(r, t) = [i = t]`.
* `IMC.binom_inversion` : binomial inversion.
* `IMC.g_inversion` : `Σ_{r ≤ i} (−1)^{i−r} C(i, r) g x r b = [b]_i x^i`.
* `IMC.Zeq_eq` : the "saturated" combination `Z^=(i, l)` equals
  `Σ_{b, a} Q b a · [b]_i x^i · [a]_l x^l`.
* `IMC.saturated_part` : **Lemma 3.5** in the form used in its proof,
  `Σ_{l ≤ W} (−1)^l / (l! x^l) · Z^=(m − 1, l) = (m − 1)! · x^{m−1} · Q (m − 1) 0`.
-/

open Finset

namespace IMC

/-- `Σ_{r ≤ i} (−1)^{i−r} C(i, r) C(r, t) = [i = t]` (over `ℤ`). -/
theorem alt_choose_choose (i t : ℕ) :
    ∑ r ∈ range (i + 1), ((-1 : ℤ) ^ (i - r) * (i.choose r : ℤ)) * (r.choose t : ℤ)
      = if i = t then 1 else 0 := by
  have h1 := fwdDiff_iter_eq_sum_shift (1 : ℕ) (fun x : ℕ => (x.choose t : ℤ)) i 0
  have h2 := fwdDiff_iter_choose_zero t i
  rw [h2] at h1
  rw [h1]
  apply Finset.sum_congr rfl
  intro r _
  simp

/-- The same over `ℚ`. -/
theorem alt_choose_choose_rat (i t : ℕ) :
    ∑ r ∈ range (i + 1), ((-1 : ℚ) ^ (i - r) * (i.choose r : ℚ)) * (r.choose t : ℚ)
      = if i = t then 1 else 0 := by
  have h := alt_choose_choose i t
  have h' := congrArg (Int.cast : ℤ → ℚ) h
  push_cast at h'
  rw [h']

/-- **Binomial inversion.** -/
theorem binom_inversion (c : ℕ → ℚ) (i : ℕ) :
    ∑ r ∈ range (i + 1), ((-1 : ℚ) ^ (i - r) * (i.choose r : ℚ)) *
        (∑ t ∈ range (r + 1), (r.choose t : ℚ) * c t) = c i := by
  -- extend the inner sums to `range (i + 1)`
  have hext : ∀ r ∈ range (i + 1),
      (∑ t ∈ range (r + 1), (r.choose t : ℚ) * c t) = ∑ t ∈ range (i + 1), (r.choose t : ℚ) * c t := by
    intro r hr
    have hr' : r + 1 ≤ i + 1 := by
      have := Finset.mem_range.mp hr
      omega
    apply Finset.sum_subset (Finset.range_subset_range.mpr hr')
    intro t _ ht
    have ht' : r < t := by
      have := Finset.mem_range.not.mp ht
      omega
    simp [Nat.choose_eq_zero_of_lt ht']
  rw [Finset.sum_congr rfl (fun r hr => by rw [hext r hr])]
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  have hinner : ∀ t ∈ range (i + 1),
      (∑ r ∈ range (i + 1), (-1 : ℚ) ^ (i - r) * (i.choose r : ℚ) * ((r.choose t : ℚ) * c t))
        = (if i = t then 1 else 0) * c t := by
    intro t _
    rw [← alt_choose_choose_rat i t, Finset.sum_mul]
    apply Finset.sum_congr rfl
    intro r _
    ring
  rw [Finset.sum_congr rfl hinner]
  simp

/-- `g x r b = Σ_i C(r, i) [b]_i x^i`. -/
def g (x : ℚ) (r b : ℕ) : ℚ :=
  ∑ i ∈ range (r + 1), (r.choose i : ℚ) * ((b.descFactorial i : ℚ) * x ^ i)

/-- `Σ_{r ≤ i} (−1)^{i−r} C(i, r) g x r b = [b]_i x^i`. -/
theorem g_inversion (x : ℚ) (i b : ℕ) :
    ∑ r ∈ range (i + 1), ((-1 : ℚ) ^ (i - r) * (i.choose r : ℚ)) * g x r b
      = (b.descFactorial i : ℚ) * x ^ i := by
  unfold g
  exact binom_inversion (fun t => (b.descFactorial t : ℚ) * x ^ t) i

/-- One-variable form: the alternating combination of `Σ_b F b · g x r b`. -/
theorem inv_one (x : ℚ) (i : ℕ) (B : Finset ℕ) (F : ℕ → ℚ) :
    ∑ r ∈ range (i + 1), ((-1 : ℚ) ^ (i - r) * (i.choose r : ℚ)) * (∑ b ∈ B, F b * g x r b)
      = ∑ b ∈ B, F b * ((b.descFactorial i : ℚ) * x ^ i) := by
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro b _
  rw [← g_inversion x i b, Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro r _
  ring

/-- The partition functions with `r` and `s` probes, written through `Q` (Proposition 3.4). -/
def Zrs (x : ℚ) (m W : ℕ) (Q : ℕ → ℕ → ℚ) (r s : ℕ) : ℚ :=
  ∑ b ∈ range m, ∑ a ∈ range (W + 1), Q b a * g x r b * g x s a

/-- The combination `Z^=(i, l) = Σ_{r ≤ i} Σ_{s ≤ l} (−1)^{i−r+l−s} C(i, r) C(l, s) Z(r, s)`. -/
def Zeq (x : ℚ) (m W : ℕ) (Q : ℕ → ℕ → ℚ) (i l : ℕ) : ℚ :=
  ∑ r ∈ range (i + 1), ((-1 : ℚ) ^ (i - r) * (i.choose r : ℚ)) *
    ∑ s ∈ range (l + 1), ((-1 : ℚ) ^ (l - s) * (l.choose s : ℚ)) * Zrs x m W Q r s

/-- `Z^=(i, l) = Σ_{b, a} Q b a · [b]_i x^i · [a]_l x^l`. -/
theorem Zeq_eq (x : ℚ) (m W : ℕ) (Q : ℕ → ℕ → ℚ) (i l : ℕ) :
    Zeq x m W Q i l
      = ∑ b ∈ range m, ∑ a ∈ range (W + 1),
          Q b a * ((b.descFactorial i : ℚ) * x ^ i) * ((a.descFactorial l : ℚ) * x ^ l) := by
  unfold Zeq
  -- first the sum over `s`
  have hs : ∀ r, (∑ s ∈ range (l + 1), ((-1 : ℚ) ^ (l - s) * (l.choose s : ℚ)) * Zrs x m W Q r s)
      = ∑ b ∈ range m,
          (∑ a ∈ range (W + 1), Q b a * ((a.descFactorial l : ℚ) * x ^ l)) * g x r b := by
    intro r
    unfold Zrs
    simp only [Finset.mul_sum]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro b _
    rw [Finset.sum_mul]
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro a _
    have := g_inversion x l a
    calc (∑ s ∈ range (l + 1), (-1 : ℚ) ^ (l - s) * (l.choose s : ℚ) * (Q b a * g x r b * g x s a))
        = Q b a * g x r b * ∑ s ∈ range (l + 1), ((-1 : ℚ) ^ (l - s) * (l.choose s : ℚ)) * g x s a := by
          rw [Finset.mul_sum]
          apply Finset.sum_congr rfl
          intro s _
          ring
      _ = Q b a * ((a.descFactorial l : ℚ) * x ^ l) * g x r b := by
          rw [this]
          ring
  simp only [hs]
  rw [inv_one x i (range m)
    (fun b => ∑ a ∈ range (W + 1), Q b a * ((a.descFactorial l : ℚ) * x ^ l))]
  apply Finset.sum_congr rfl
  intro b _
  rw [Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro a _
  ring

/-- `Σ_{l ≤ W} (−1)^l [a]_l / l! = [a = 0]` for `a ≤ W`. -/
theorem alt_descFactorial (a W : ℕ) (ha : a ≤ W) :
    ∑ l ∈ range (W + 1), (-1 : ℚ) ^ l * ((a.descFactorial l : ℚ) / (l.factorial : ℚ))
      = if a = 0 then 1 else 0 := by
  have hterm : ∀ l, ((a.descFactorial l : ℚ) / (l.factorial : ℚ)) = (a.choose l : ℚ) := by
    intro l
    rw [Nat.descFactorial_eq_factorial_mul_choose]
    push_cast
    field_simp
  simp only [hterm]
  have hsub : ∑ l ∈ range (W + 1), (-1 : ℚ) ^ l * (a.choose l : ℚ)
      = ∑ l ∈ range (a + 1), (-1 : ℚ) ^ l * (a.choose l : ℚ) := by
    symm
    apply Finset.sum_subset (Finset.range_subset_range.mpr (by omega))
    intro l _ hl
    have hl' : a < l := by
      have := Finset.mem_range.not.mp hl
      omega
    simp [Nat.choose_eq_zero_of_lt hl']
  rw [hsub]
  have h := @Int.alternating_sum_range_choose a
  have h' := congrArg (Int.cast : ℤ → ℚ) h
  push_cast at h'
  rw [h']

/-- **Lemma 3.5** (two-step form).  For `m ≥ 1` and `x ≠ 0`:
`Σ_{l ≤ W} (−1)^l / (l! x^l) · Z^=(m − 1, l) = (m − 1)! · x^{m−1} · Q (m − 1) 0`. -/
theorem saturated_part (x : ℚ) (hx : x ≠ 0) (m W : ℕ) (hm : 1 ≤ m) (Q : ℕ → ℕ → ℚ) :
    ∑ l ∈ range (W + 1), ((-1 : ℚ) ^ l / ((l.factorial : ℚ) * x ^ l)) * Zeq x m W Q (m - 1) l
      = ((m - 1).factorial : ℚ) * x ^ (m - 1) * Q (m - 1) 0 := by
  simp only [Zeq_eq]
  -- collapse the sum over `b` to `b = m − 1`
  have hb : ∀ l, (∑ b ∈ range m, ∑ a ∈ range (W + 1),
        Q b a * ((b.descFactorial (m - 1) : ℚ) * x ^ (m - 1)) * ((a.descFactorial l : ℚ) * x ^ l))
      = ∑ a ∈ range (W + 1),
          Q (m - 1) a * (((m - 1).factorial : ℚ) * x ^ (m - 1)) * ((a.descFactorial l : ℚ) * x ^ l) := by
    intro l
    rw [Finset.sum_eq_single (m - 1)]
    · rw [Nat.descFactorial_self]
    · intro b hb hne
      have hlt : b < m - 1 := by
        have := Finset.mem_range.mp hb
        omega
      simp [Nat.descFactorial_eq_zero_iff_lt.mpr hlt]
    · intro hnot
      exact absurd (Finset.mem_range.mpr (by omega)) hnot
  simp only [hb]
  -- exchange the sums over `l` and `a`
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  have ha : ∀ a ∈ range (W + 1),
      (∑ l ∈ range (W + 1), (-1 : ℚ) ^ l / ((l.factorial : ℚ) * x ^ l) *
          (Q (m - 1) a * (((m - 1).factorial : ℚ) * x ^ (m - 1)) * ((a.descFactorial l : ℚ) * x ^ l)))
        = Q (m - 1) a * (((m - 1).factorial : ℚ) * x ^ (m - 1)) * (if a = 0 then 1 else 0) := by
    intro a hamem
    have haW : a ≤ W := by
      have := Finset.mem_range.mp hamem
      omega
    rw [← alt_descFactorial a W haW, Finset.mul_sum]
    apply Finset.sum_congr rfl
    intro l _
    have hxl : x ^ l ≠ 0 := pow_ne_zero l hx
    have hfl : (l.factorial : ℚ) ≠ 0 := by exact_mod_cast Nat.factorial_ne_zero l
    field_simp
  rw [Finset.sum_congr rfl ha]
  simp
  ring

end IMC
