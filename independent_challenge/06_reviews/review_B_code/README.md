# review_B_code — the referee's own tests for REVIEW_B_analysis.md

Python 3 standard library only (run with Python 3.13).  Everything was written from the formulas in
`04_proofs/PART_I_fixed_temperature_hardness_BPM.md`; `05_computation/` was not opened until all the
tests of the first round had finished (afterwards one cross-check against the numbers printed in
`05_computation/dominance_numerics.out` was made; they agree to all printed digits).

The review was started on version `255ac96` of the text and carried out on version `b46a308`
(sha256 `00e83775…95c2e`), which appeared while the tests were running.  The tests marked † were added
or changed for the passages that are new in `b46a308` (Lemma 4.1′ used in §8; in §9 the approximation
of `x` read from the oracle).  The addendum of the report covers version `79f6390`; nothing in the
formulas tested here changed between `b46a308` and `79f6390`.  `t8`, `t9` were written before the
authors' `05_computation/check_domination_at_threshold.py` was read; the two agree (report, §5.3).

These scripts test statements; they prove nothing.  Every script exits with status 0 iff no check failed.

| file | what it tests | size | run time (one core) |
|---|---|---|---|
| `psi_lib.py` | library: `Ψ_x(a,r;N)` four ways (definition by power series; the binomial double sum printed in §8 of version `255ac96`; the referee's closed form `Σ_i C(a,i)(x−1)^i C(N−i+a+2r,a+2r)`; the referee's three-term recurrence for `[z^n]ρ^a`), `μ`, `E ξ²`, `V`, `ζ`, `z_1` | — | — |
| `brute_lib.py` | library: all unpseudoknotted structures of a walled packing system, straight from the definitions of §1.1 (no lemma of the text used); `κ_{r,s}` of Lemma 3.5; right-hand side of Prop. 4.2 | — | — |
| `t1_identity_51.py` → `.out` | (5.1) with the law of `S_a` obtained by convolution, edge cases `a=0`, `N=0`, `r=0`; the four evaluations of `Ψ`; Lemma 4.1; † Lemma 4.1′ and the formula for `Ψ_x(B−6,3;B−6)` of §8 | 16 548 exact rational checks | 2 s |
| `t2_lemma52_53.py` → `.out` | Lemma 5.2 (a)(b)(c), `V > 5`; Lemma 5.3 on exact laws of `S_a` with the tightest admissible `V` | 16 values of `x ∈ [10⁻⁶, 10⁶]`, 6 400 grid points; 7 071 tail events | 2 s |
| `t3_bins.py main` → `t3_bins_main.out` | every per-bin inequality in the proof of Lemma 5.5 at the smallest `j` with `N ≥ 16V(B_0+1)²`: (5.2), Chebyshev step, (5.4), `t ≥ d/2`, the three tail bounds, (5.5) | 11 pairs `(x, B_0)`, `x ∈ {1/100,…,100}`, `B_0 ≤ 30`, `B` up to 92 280 | 3 min |
| `t3_bins.py extreme_large_x` / `extreme_small_x` → `.out` | the same for `x = 10⁴` (`B = 80 778`) and `x = 10⁻³` (`B = 51 972`) | 3 overfull bins each | 10.5 min / 5.5 min |
| `t3_bins_x1e-4_PARTIAL_killed_at_15min.out` | the same for `x = 10⁻⁴` (`B = 159 168`): **incomplete** — stopped by the time limit after the exact bin and one overfull bin (both passed) | — | > 15 min |
| `t4_ratio.py part1..part4` → `t4_ratio_part*.out` | the true ratio `R(j) = Σ_{β not exact} ω(β)/ω*` for nine instances of setting 5.4 (`m ≤ 5`, `B_0 ∈ {7,9,13,16,20}`, one of them with no exact map), `x ∈ {10⁻⁴,…,10⁴}`, exact `Ψ`, all `m^k` maps (DP cross-checked against explicit enumeration) | `j` up to 6 000, `B` up to 54 260 | 3 + 3 + 4 + 10 min |
| `t4_ratio.py bounds` → `t4_ratio_bounds.out` | (5.4), (5.5), the per-β "Comparison" bound and the bound on the sum, for all maps of 8 (instance, x) pairs at the smallest `j` allowed by (5.2) | — | 35 s |
| `t4b_all_j.py` → `.out` | `R(j)` for **every** integer `j ≤ 300…400` (no grid): strictly decreasing after its maximum, `< 1/2` from `j_emp` on | 6 (instance, x) pairs | 2 min |
| `t5_bruteforce_chain.py full` → `.out` | `Σ_{r,s} κ_{r,s} Z(r,s) = Σ_β Π_b r_b! x^{2r_b} Ψ_x(…)` with `Z(r,s)` by brute force from the definitions; the reduced enumerator is validated against a fully naive one (labelled probes, all strand orders) | 17 systems, up to 3 bins / 3 items / 3 173 888 reduced structures; 4 values of `x` | 3.5 min |
| `t6_sec8_sec9.py` → `.out` | step 2 of §8; the last display of Lemma 5.5 at `j ≥ J` (80-digit decimals, 6 000 parameter sets); sizes produced by the algorithm of §8; §9 (ii), (iii); † §9 simulated with adversarial oracle answers on brute-forced systems, `x̃` read from the answer for `(A^{N−1}, T)` (whose `Z = 1 + (N−1)x` is confirmed by brute force); whole pipeline for three `m = 1` instances of setting 5.4 | see output | 3 min |
| `t7_precision_vs_size.py` → `.out` | † `p = log₂E_3 + 3` and `p + c_X` of §9 for the parameters of §8, against `N log₂ N` | 60 rows | < 1 s |
| `t8_lemma61_instances_x1.py` → `.out` | Lemma 5.5 on **genuine instances of Lemma 6.1** (`n = 2`, `B_0 = 28 807`: two disjoint edges, a path, `K_{2,2}`) and two toy instances at `x = 1`, where `Ψ` is one binomial coefficient: exact `R(j)` over all maps (subset DP, 90-digit Stirling series validated against exact integers) for `j = 1 … 5·10^{24}` **including `j = J`**; `n*` against Lemma 6.1(b) | up to `1.7·10^7` maps, `j` up to `5·10^{24}` | 3.5 min |
| `t9_lemma61_instances_any_x.py` → `.out` | the same instances at rational `x ≠ 1` by the rigorous bracket `T_max ≤ Ψ ≤ (min(a,N)+1)T_max` (Lemma 4.1′; maximising term by exact integer bisection): `R_up(j) < 1/2` at every grid `j ≥ J` | 11 (instance, `x`) pairs, `x ∈ {1/100,…,100}`, `j` up to `10^{31}` and `J` up to `2·10^{50}` | 45 s |

Reproduce:

```bash
cd independent_challenge/06_reviews/review_B_code
python3 t1_identity_51.py > t1_identity_51.out
python3 t2_lemma52_53.py  > t2_lemma52_53.out
for g in main extreme_large_x extreme_small_x; do python3 t3_bins.py $g > t3_bins_$g.out; done
for g in part1 part2 part3 part4 bounds; do python3 t4_ratio.py $g > t4_ratio_$g.out; done
python3 t4b_all_j.py > t4b_all_j.out
python3 t5_bruteforce_chain.py full > t5_bruteforce_chain.out
python3 t6_sec8_sec9.py > t6_sec8_sec9.out
python3 t7_precision_vs_size.py > t7_precision_vs_size.out
python3 t8_lemma61_instances_x1.py > t8_lemma61_instances_x1.out
python3 t9_lemma61_instances_any_x.py > t9_lemma61_instances_any_x.out
```

The stored `t4_ratio_part1..3.out` and `t4_ratio_bounds.out` were produced before `t4_ratio.py` was
wrapped into a `main()` function (no change of logic; `bounds` was re-run afterwards and is identical
up to timings).

Lean: the three files in the scope of this review (`IMC/LowerTail.lean`, `IMC/Moments.lean`,
`IMC/FinalEstimate.lean`) were re-checked with `lake env lean <file>` against the existing build cache
(exit status 0, no message, no `sorry`); nothing under `04_proofs/lean` was written.

What is **not** reached: `j ≥ J` with exact `Ψ` at `x ≠ 1` (only the bracket of `t9`); instances of
Lemma 6.1 with `n ≥ 3` (too many maps for the subset DP); an end-to-end run of the algorithm of §8
with more than one bin and an oracle computed from the definitions.
