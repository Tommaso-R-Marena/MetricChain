import IMC

/-!
Axiom audit of the headline statements.  Run with `lake env lean Audit.lean`.
Every statement should depend only on `propext`, `Classical.choice`, `Quot.sound`.
-/

#print axioms IMC.crosses_iff_sorted
#print axioms IMC.crosses_shift
#print axioms IMC.shift_injOn
#print axioms IMC.shift_mem
#print axioms IMC.walls
#print axioms IMC.residues_sum
#print axioms IMC.residues_perm
#print axioms IMC.size_bounds_edge
#print axioms IMC.size_bounds_x
#print axioms IMC.size_bounds_y
#print axioms IMC.length_eq_three
#print axioms IMC.triple_sum_iff
#print axioms IMC.alt_choose_choose
#print axioms IMC.binom_inversion
#print axioms IMC.g_inversion
#print axioms IMC.Zeq_eq
#print axioms IMC.alt_descFactorial
#print axioms IMC.saturated_part
#print axioms IMC.final_estimate
#print axioms IMC.exp_neg_le_quadratic
#print axioms IMC.mgf_neg_le
#print axioms IMC.lower_tail
#print axioms IMC.mu_z1
#print axioms IMC.second_moment_bound_z1
#print axioms IMC.second_moment_bound_mono
#print axioms IMC.z_lower_bound
#print axioms IMC.V_gt_five
