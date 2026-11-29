# Exact computations

Everything here is brute force in pure Python 3 (standard library only) with exact integer or rational
arithmetic.  The scripts test statements of `../04_proofs`; they prove nothing.  Each script exits with
status 0 and prints `ALL OK` when every comparison is an exact equality.

| script | statement tested | size of the test | run time |
|---|---|---|---|
| `bpm_enum.py` | (library) all unpseudoknotted structures of a multi-strand system, by trying every circular strand order and every non-crossing matching; faces of the polymer graph | — | — |
| `check_probes.py` | Part II: exposure does not depend on the strand order; adding `r` single-base strands multiplies the weight of a structure by `Σ_i C(r,i)[e]_i x^i` | 12 systems | 2 s |
| `check_lemma_C.py` | Part I, Lemma 3.2 (and Lemma 2.2): the unpseudoknotted structures of a walled packing system are those satisfying (C1)–(C4) | 8 systems, every set of complementary pairs tested | 2 s |
| `check_soft_packing.py` | Part I, Proposition 4.2 (soft packing sum) and Proposition 7.1 (fully paired structures = exact packings) | 18 systems, up to 236 066 structures | 1 min |
| `check_lemma_M.py` | Part I, Lemma 6.1 (perfect matchings → exact packing) | 10 graphs | < 1 s |
| `check_end_to_end.py` | Part I, Lemma 3.5 (the linear combination of the `Z(r,s)` that equals the saturated part), on brute-force values of `Z(r,s)` | 3 systems × 4 values of `x` | 2 min |
| `check_tagged.py` | Part IV, Lemma IV.1, Proposition IV.2, Lemma IV.3 (tagged items; strands of equal sequence identified) | 4 + 47 + 9 comparisons | 9 min |
| `check_small_facts.py` | small facts quoted in the text: `Z_x(A^{N−1}, T) = 1 + (N−1)x`; the example `TCAAAA` / `ATCG` at `x = 2`; `PF(CCGG) = 6 + θ` in the stacking model with pseudoknots; the closed count of structures at `θ = 1` in that model; the closed form of `Ψ_x` (Lemma 4.1′) | 7 + 2 + 3 + 6 systems, 192 triples | 2 s |
| `check_domination_at_threshold.py` | the **conclusion of Lemma 5.5 and the last step of the algorithm of §8 at the scaling factor that the algorithm uses** (`j ≈ 10^{11}`–`10^{35}`): an upper bound for `ln(Σ_{β not exact} ω(β)/ω*)` from tight bounds on `Ψ_x` (largest term located exactly; Stirling's series in 60-digit arithmetic), and the count of exact maps.  Numerical evaluation, not exact arithmetic | 2 instances of setting 5.4 and 2 instances of Lemma 6.1 (3 and 4 edges), `x ∈ {1/2, 1, 2, 27/10, 10}`; every map `β` (up to `4^{12}`) | 4 min |
| `dominance_numerics.py` | illustration of Lemma 5.5: weight of the non-exact assignments relative to the exact ones as the lengths are scaled | 4 values of `x`, `j ≤ 32` | 2 s |

Reproduce:

```bash
cd independent_challenge/05_computation
for f in check_probes check_lemma_C check_soft_packing check_lemma_M check_end_to_end check_tagged check_small_facts check_domination_at_threshold dominance_numerics; do python3 $f.py > $f.out; done
```

The stored `*.out` files are the outputs of these commands in the research session (Python 3.13).

**Limits of these scripts.**  (1) `bpm_enum.py` only tries strand orders that begin with strand 0, i.e.
it presupposes Lemma 2.1 of Part I.  (2) `check_probes.py` and `check_soft_packing.py` test the statements
in the "exposure" form of Part II, not literally as Proposition 3.4 and Proposition 4.2 are written.
Both points were raised by referee A, whose own tests (`../06_reviews/review_A_code/`, written from the
definitions, trying all `c!` strand orders) check Lemmas 2.1, 2.2, 3.2, 3.5, 6.1 and Propositions 3.4,
4.2, 7.1 literally and on more and larger systems; they are the tests cited in Part I.  The referees'
directories `../06_reviews/review_B_code/` and `review_C_code/` contain their numerical checks of §5,
§8–§9 and of Parts II–IV.  (3) Lemma 5.5 cannot be tested **by enumeration of structures** at the size
at which Theorem 1 uses it (`j ≈ 10^{26}` already for a graph with three edges and `x = 2`).
`check_domination_at_threshold.py` evaluates its conclusion at that size from the formula of
Proposition 4.2 with rigorous-in-principle bounds on `Ψ_x` evaluated in 60-digit arithmetic; it does
not test Proposition 4.2, Lemma 3.5 or an oracle.  `dominance_numerics.py` is only an illustration.
