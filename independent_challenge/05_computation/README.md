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
| `dominance_numerics.py` | illustration of Lemma 5.5: weight of the non-exact assignments relative to the exact ones as the lengths are scaled | 4 values of `x`, `j ≤ 32` | 2 s |

Reproduce:

```bash
cd independent_challenge/05_computation
for f in check_probes check_lemma_C check_soft_packing check_lemma_M check_end_to_end check_tagged dominance_numerics; do python3 $f.py > $f.out; done
```

The stored `*.out` files are the outputs of these commands in the research session (Python 3.13).
