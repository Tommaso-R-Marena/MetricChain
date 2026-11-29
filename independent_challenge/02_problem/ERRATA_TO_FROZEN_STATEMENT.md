# Errata to the frozen problem statement

The frozen statement is `FROZEN_PROBLEM_STATEMENT.md` as committed in `75fb0c2`
(2026-11-29 01:13:46 US Eastern).  It is not edited.  Corrections are listed here.

| date (US Eastern) | what | correction | reason |
|---|---|---|---|
| 2026-11-29 01:43 | header: "Frozen 2026-11-29, about 01:30 US Eastern" | the file was committed at 01:13:46 | the time in the header was an estimate written before the commit; the commit time is authoritative |
| 2026-11-29 03:01 | F3: "a *PF oracle* receives the strand(s) and a precision `p` in unary and returns a rational `z` with `|z − PF| ≤ 2^{−p}·PF`" | add: "of bit length polynomial in the input size and `p`" — for instance a dyadic rational `a/2^{p+2}` (one exists because `PF ≥ 1` in the models considered: the empty structure has weight 1) | pointed out by referee B: without a bound on the length of the answers a reduction cannot read them in polynomial time.  This is a clarification of the oracle model, standard in the bit model; it does not change the targets (R1)–(R3) or the definition of "grey" |

Apart from this clarification of F3, no correction to the mathematical content of the statement has
been made, and the targets have not been weakened.  How the results obtained compare with the frozen
targets is stated in `../04_proofs/PART_IV_status.md`, section IV.2: the complete resolution defined in
§8 of the frozen statement was **not** achieved.
