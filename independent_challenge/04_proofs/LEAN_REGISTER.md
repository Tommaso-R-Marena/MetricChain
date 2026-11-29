# Lean register

Toolchain: Lean 4.31.0 (commit `68218e876d2a`), Mathlib `v4.31.0` (revision
`fabf563a7c95a166b8d7b6efca11c8b4dc9d911f`) — the pins of the main MetricChain project.  Project:
`04_proofs/lean` (`lakefile.lean`, `lean-toolchain`, `lake-manifest.json`).  Build and audit:

```bash
cd independent_challenge/04_proofs/lean
lake exe cache get
lake build
lake env lean Audit.lean
```

Stored logs of the research session: `lean/logs/build.log` (last lines of the build),
`lean/logs/axioms.log` (output of the audit), `lean/logs/versions.log`.  The sources contain no
`sorry` and declare no axiom; every audited statement depends only on `propext`, `Classical.choice`,
`Quot.sound` (some on fewer).

## What is machine-checked

| Lean statement | file | statement of the text | coverage |
|---|---|---|---|
| `IMC.crosses_iff_sorted` | `IMC/Crossing.lean` | definition of crossing, Part I §1.1 | the symmetric definition used in Lean equals the one of the text for sorted pairs |
| `IMC.crosses_shift`, `IMC.shift_injOn`, `IMC.shift_mem` | `IMC/Crossing.lean` | Lemma 2.1 (rotation) | complete for one rotation step, as a statement about positions; the passage "a rotation of the strand order is this shift of positions" is not formalised |
| `IMC.walls` | `IMC/Crossing.lean` | Lemma 2.2 (walls) | the inequality argument after the reduction "`X` first, `Y` an interval not containing `z`" |
| `IMC.size_bounds_edge`, `_x`, `_y`, `IMC.Dn_ge` | `IMC/PackingArithmetic.lean` | Lemma 6.1(a): all sizes in `[9D, 12D]`, `D ≥ 420` | complete for these bounds (the bounds `B_0/4 < size < B_0/2` follow) |
| `IMC.length_eq_three` | `IMC/PackingArithmetic.lean` | Lemma 6.1(b): a set of items of total size `B_0` has three elements | complete |
| `IMC.residues_sum`, `IMC.residues_perm` | `IMC/PackingArithmetic.lean` | Lemma 6.1(b): the residues modulo `R` are `1, 2, 4` | complete |
| `IMC.triple_sum_iff` | `IMC/PackingArithmetic.lean` | Lemma 6.1(b): a triple has total `B_0` iff indices agree and both vertex items are actual or both dummy | complete |
| `IMC.alt_choose_choose`, `IMC.binom_inversion`, `IMC.g_inversion` | `IMC/ProbeInversion.lean` | binomial inversion used in Lemma 3.5 | complete |
| `IMC.Zeq_eq`, `IMC.alt_descFactorial`, `IMC.saturated_part` | `IMC/ProbeInversion.lean` | Lemma 3.5, in the two-step form of its proof: `Σ_l (−1)^l/(l! x^l)·Z^=(m−1, l) = (m−1)!·x^{m−1}·Q(m−1, 0)` for every function `Q` | complete for `x ∈ ℚ`, `x ≠ 0`; the collected form with the coefficients `κ_{r,s}` is not formalised (it is checked numerically by `05_computation/check_end_to_end.py`) |
| `IMC.final_estimate` | `IMC/FinalEstimate.lean` | last step of Lemma 5.5: `j ≥ 4Λ²c_0²m²B_0 + 40Λm²` implies `18m² + m + c_0 m √(jB_0) − j/Λ ≤ −1` | complete for this step |

## What is not machine-checked (register of unformalised statements)

| statement | status | independent evidence |
|---|---|---|
| Lemma 3.2 (characterisation of the structures of a walled packing system) | paper proof | exhaustive: `check_lemma_C.py`, `check_tagged.py` |
| Proposition 3.4 (probes count free sites) | paper proof (from Lemma 3.2) | exhaustive: `check_probes.py`, `check_end_to_end.py` |
| Lemma 4.1 (generating function of `Ω_x`) and Proposition 4.2 (soft packing) | paper proof | exhaustive, as polynomial identities: `check_soft_packing.py` |
| §5.1 (probabilistic form of `Ψ_x`), Lemmas 5.2, 5.3 | paper proof | reviewer's numerical checks (see `06_reviews`) |
| Lemma 5.5 except its last step | paper proof | `dominance_numerics.py` (illustration); reviewer's checks |
| Lemma 6.1: the sum of the sizes; the count of exact maps | paper proof | exhaustive on small graphs: `check_lemma_M.py` |
| Proposition 7.1 | paper proof | exhaustive: `check_soft_packing.py` (W) |
| Theorem 1, Theorem 1′ (assembly, running time, error analysis) | paper proof | — |
| Part II (faces, exposure, probe theorem, recognition) | paper proof | `check_probes.py` for II.5a and II.5 |
| Part III (decoding by LLL; obstruction) | paper proof; Theorem III.2 follows a published proof | — |
| Part IV (tagged systems) | paper proof | exhaustive: `check_tagged.py` |

Imported theorems (not formalised, not re-proved): Valiant (permanent), Cijsouw (transcendence
measure), Lenstra–Lenstra–Lovász, [DSW] Theorem 32, the polynomial-time count of single-strand
structures, Cook–Levin and #SAT.  See Part IV §IV.3.
