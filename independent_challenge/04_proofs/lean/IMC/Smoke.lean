import Mathlib.Tactic

/-- Smoke test of the toolchain. -/
theorem imc_smoke (a b : ℕ) (h : a < b) : a + 1 ≤ b := by omega
