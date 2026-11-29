import Mathlib.Tactic

/-!
# Crossing lemmas (Part I, §2)

Positions are natural numbers (the positions of the bases when the strands are written in a row).

* `IMC.Crosses a b c d` : the pairs `{a, b}` and `{c, d}` cross.
* `IMC.crosses_iff_sorted` : for `a < b`, `c < d`, `a < c` this is `c < b ∧ b < d`, the definition
  used in the text.
* `IMC.crosses_shift` : **Lemma 2.1** — crossing is invariant under the cyclic shift of the positions
  `1, …, n` that moves the first `ℓ` positions to the end (rotation of the strand order).
* `IMC.walls` : **Lemma 2.2** — if a strand `X` occupying the positions `1, …, lenX` has positions
  `i₁ < i₂ < i₃`, the first and third paired with positions `y₁, y₃` of a strand `Y` and the second
  with a position `z` of a third strand, where `z` lies outside the interval occupied by `Y`, then
  two of the three pairs cross.
-/

namespace IMC

/-- `c` lies strictly between `a` and `b` (in either order). -/
def Between (a b c : ℕ) : Prop := (a < c ∧ c < b) ∨ (b < c ∧ c < a)

/-- The pairs `{a, b}` and `{c, d}` cross: exactly one of `c`, `d` lies strictly between `a` and
`b`. -/
def Crosses (a b c d : ℕ) : Prop :=
  (Between a b c ∧ ¬ Between a b d) ∨ (¬ Between a b c ∧ Between a b d)

/-- For sorted pairs with distinct ends this is the definition of the text
(`pos(u) < pos(u') < pos(v) < pos(v')`). -/
theorem crosses_iff_sorted (a b c d : ℕ) (hab : a < b) (hcd : c < d) (hac : a < c)
    (hbd : b ≠ d) :
    Crosses a b c d ↔ (c < b ∧ b < d) := by
  unfold Crosses Between
  omega

/-- `Crosses` does not depend on the order inside the pairs nor on the order of the two pairs
(for four distinct positions). -/
theorem crosses_comm (a b c d : ℕ) (hac : a ≠ c) (had : a ≠ d) (hbc : b ≠ c)
    (hbd : b ≠ d) :
    Crosses a b c d ↔ Crosses c d a b := by
  unfold Crosses Between
  omega

/-- The cyclic shift of the positions `1, …, n` that moves the first `ℓ` positions to the end:
passing from the strand order `(t₁, t₂, …, t_c)` to `(t₂, …, t_c, t₁)` with `ℓ = |t₁|`. -/
def shift (n ℓ p : ℕ) : ℕ := if ℓ < p then p - ℓ else p + n - ℓ

/-- **Lemma 2.1 (rotation).**  Crossing is invariant under the cyclic shift. -/
theorem crosses_shift (n ℓ a b c d : ℕ) (hℓ : ℓ ≤ n)
    (ha : 1 ≤ a ∧ a ≤ n) (hb : 1 ≤ b ∧ b ≤ n) (hc : 1 ≤ c ∧ c ≤ n) (hd : 1 ≤ d ∧ d ≤ n)
    (hac : a ≠ c) (had : a ≠ d) (hbc : b ≠ c) (hbd : b ≠ d) :
    Crosses (shift n ℓ a) (shift n ℓ b) (shift n ℓ c) (shift n ℓ d) ↔ Crosses a b c d := by
  unfold Crosses Between shift
  split_ifs <;> omega

/-- The shift is injective on `1, …, n` (so it maps structures to structures). -/
theorem shift_injOn (n ℓ a b : ℕ) (hℓ : ℓ ≤ n) (ha : 1 ≤ a ∧ a ≤ n) (hb : 1 ≤ b ∧ b ≤ n)
    (h : shift n ℓ a = shift n ℓ b) : a = b := by
  unfold shift at h
  split_ifs at h <;> omega

/-- The shift maps `1, …, n` into itself. -/
theorem shift_mem (n ℓ a : ℕ) (hℓ : ℓ ≤ n) (ha : 1 ≤ a ∧ a ≤ n) :
    1 ≤ shift n ℓ a ∧ shift n ℓ a ≤ n := by
  unfold shift
  split_ifs <;> omega

/-- **Lemma 2.2 (walls).**  `X` occupies the positions `1, …, lenX`; `i₁ < i₂ < i₃` are positions of
`X`; `y₁`, `y₃` are positions of a strand `Y` and `z` a position of a third strand, all after `X`;
the positions of `Y` form an interval not containing `z`, so `z` is smaller than both `y₁`, `y₃` or
larger than both.  Then `{i₁, y₁}` crosses `{i₂, z}`, or `{i₂, z}` crosses `{i₃, y₃}`. -/
theorem walls (lenX i1 i2 i3 y1 y3 z : ℕ) (h12 : i1 < i2) (h23 : i2 < i3) (h3 : i3 ≤ lenX)
    (hy1 : lenX < y1) (hy3 : lenX < y3) (hz : lenX < z)
    (hint : (z < y1 ∧ z < y3) ∨ (y1 < z ∧ y3 < z)) :
    Crosses i1 y1 i2 z ∨ Crosses i2 z i3 y3 := by
  unfold Crosses Between
  omega

end IMC
