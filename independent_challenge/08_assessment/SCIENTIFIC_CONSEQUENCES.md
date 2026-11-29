# Assessment of the actual scientific consequences

Written by the authoring AI session, 2026-11-29.  Deliberately conservative.  Everything here is
conditional on the correctness of proofs that no human has read.

## 1. What changes, if the proofs are correct

1. **Hardness of the multi-strand partition function no longer depends on varying the temperature.**
   The published #P-hardness (Ducloz–Shalaby–Woods, Theorem 38) is for an oracle that can be queried at
   polynomially many temperatures (equivalently, at scaled energies).  Theorem 1 shows that, in the
   base-pair matching model with an unbounded number of strands, the partition function at one fixed
   temperature — any temperature — is already #P-hard.  This is the form of the statement that matches
   what thermodynamic software computes (one temperature, one parameter table).
2. **Counting secondary structures of many strands is #P-complete** (Corollary 1.1), answering, for the
   total count in the base-pair model, a question raised by Shalaby and Woods (ICALP 2025).
3. **For the reduction map of Ducloz–Shalaby–Woods:** in the multi-strand base-pair setting every arrow
   that used magnification can be drawn without it, at every temperature (Corollary 10.1).  In the
   single-strand stacking setting with pseudoknots the same holds at every temperature with rational
   `1/(k_B T)` and at almost every temperature, by a published technique that we only apply.  For
   arbitrary energy models it is impossible at algebraic Boltzmann factors (Theorem III.5): the answer
   to "can all red arrows be made grey?" depends on the arithmetic of the Boltzmann factor unless the
   structure of the model is used.
4. **By-products of possible independent use:** a short reduction from bin packing to multi-strand
   base-pair maximisation that avoids code-word domains (Proposition 7.1); the notion of exposed bases
   and the probe-strand identity (Part II, Theorem II.5), which expresses the effect of adding free
   single nucleotides to a system as an exact polynomial weight on the structures of the original
   system; the closed soft-packing formula (Proposition 4.2).

## 2. What does not change

* **Practice.**  Algorithms for a bounded number of strands (the regime of NUPACK-type software and of
  the polynomial algorithms of Dirks et al. and Shalaby–Woods) are unaffected: the hardness needs the
  number of strands to grow with the input.
* **The nearest-neighbour model.**  Nothing here is proved for it.  The construction uses that the
  base-pair model has no loop penalties, no strand-association penalty and no symmetry correction; we
  have not analysed any richer model.
* **Typical instances.**  The hard instances are a long strand `A^B G A^B G ⋯`, homopolymers `T^w` and
  very many single nucleotides `C` and `A`.  They are designed, not natural.
* **Approximation.**  The hardness is for the exact value (rational `x`) or for polynomially many
  correct bits.  Whether the multi-strand partition function at fixed temperature can be approximated
  within a constant factor in polynomial time (for example by sampling) is not addressed and is, as far
  as we know, open.

## 3. How far the reduction is from anything computable

The reduction is polynomial but its constants are enormous and were not optimised.  For the Boltzmann
factor `x = 2` and a bipartite graph with 3 + 3 vertices and 5 edges, the scaling factor is
`j ≈ 1.3·10^{27}`, each bin has `B ≈ 6.4·10^{31}` bases and the reduction makes about `1.6·10^{33}`
oracle calls; for 2 + 2 vertices and 3 edges, `j ≈ 9.6·10^{25}`.  The dominance of exact packings
(Lemma 5.5) therefore **cannot be observed by enumerating structures** at the size where it is proved:
at every size we can enumerate, the non-exact assignments still dominate.  What can be done, and was:
from the closed formula of Proposition 4.2 the conclusion of Lemma 5.5 was evaluated numerically at
the algorithm's own scaling factor for four small instances (among them the reduction instances of a
graph with three edges and of `K_{2,2}`) and five values of `x`; the non-exact assignments weigh less
than `e^{−10^{10}}` of one exact assignment, and the final rounding step returns the correct number of
perfect matchings (`05_computation/check_domination_at_threshold.py`; `K_{2,2}` at two values of `x`).
Referee B did the same kind of evaluation independently, on three graphs, for `x` from `1/100` to
`100` and all scales, with matching numbers.  This supports the lemma at its own scale but is a
numerical evaluation on a few instances.  The theorem stands or falls with the
written proofs — of Lemma 5.5 (refereed by AI only; its probabilistic input, Lemma 5.3, and its final
inequality are machine-checked in Lean) and of the combinatorial statements that lead to the formula
of Proposition 4.2 (tested by enumeration on small systems only).

## 4. Relation to the MetricChain programme

* The complexity division registered the fixed-temperature question for the base-pair and stacking
  models as its open problem A3′ ("no approach").  If the proofs are correct, A3′ is **closed for the
  multi-strand base-pair model** and **remains open for the single-strand stacking model at algebraic
  Boltzmann factors** (closed there only at Boltzmann factors with a transcendence measure, by an
  applied technique).  The register under `consolidated/` was not edited (this branch modifies nothing
  outside `independent_challenge/`); the owner may wish to update it after human review.
* Nothing here bears on the molecular-simulation, certified-inference or MBAR parts of the programme.

## 5. Open problems that this work makes precise

1. Is the partition function of the base-pair **stacking** model (one strand, pseudoknots) #P-hard at
   algebraic Boltzmann factors `θ ≠ 1`, e.g. `θ = 2`?  (`θ = 1` is easy.)  Conjectured yes; see Part IV
   and `03_research/FAILED_APPROACHES.md`, F12–F21, for what fails and why domination cannot work there.
2. Fixed-temperature hardness for the nearest-neighbour model with unboundedly many strands (hardness
   with magnification is itself only conjectured there).
3. A reduction with reasonable constants, or a proof that a large blow-up is necessary.
4. Approximability of the multi-strand partition function at a fixed temperature.
5. For models whose energy quantum shrinks with the input (logarithmic precision), is there a
   transcendence measure uniform enough to make the arithmetic route work?

## 6. Limits of this assessment

All mathematics was produced and checked by AI sessions within one day.  Referee reports are by AI
sessions launched by the author session; they are adversarial in brief but share its blind spots.
The Lean formalisation covers selected load-bearing steps, not the theorem.  The literature search is
bounded and one directly relevant thesis was inaccessible.  The result should be treated as a
**candidate theorem with a complete written proof awaiting human verification**, not as an established
fact.
