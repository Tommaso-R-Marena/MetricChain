# Frozen problem statement

Frozen 2026-11-29, about 01:30 US Eastern, **before** the main investigation.  After the commit that
introduces this file, the statement below is not edited; corrections, if any, go into
`ERRATA_TO_FROZEN_STATEMENT.md` with a date and a reason, and the original text stays.

Everything here was written by an AI session.  Quotations of the source are verbatim from a text
conversion of arXiv:2506.19756v1 (line breaks and typography of formulas adapted).

---

## 1. The original problem, verbatim

> **1.3 Future work** […]
> 3. Figure 2 has arrows of two colours: red that means the reduction uses our magnification trick, and
> grey does not. Can all red arrows be made grey? This involves replacing our magnification trick with a
> completely different strategy.

## 2. Source

G. Ducloz, A. Shalaby, D. Woods, *Algorithmic hardness of the partition function for nucleic acid
strands*.  31st International Conference on DNA Computing and Molecular Programming (DNA 31), LIPIcs
vol. 347, article 1, pp. 1:1–1:23, 2025, doi:10.4230/LIPIcs.DNA.31.1.  Full version: arXiv:2506.19756v1
[cs.CC], 24 June 2025 (the only arXiv version as of 2026-11-29).  The quotation is §1.3, item 3, of the
arXiv version.  Cited below as [DSW].

## 3. Definitions and assumptions of the source

**Structures** ([DSW] Defs 1, 2, 4, 5).  A DNA strand is a word over `{A, T, G, C}`; base pairs form
between `C–G` and `A–T` and are written `(i, j)`, `i < j`.
"Definition 1. For any DNA strand s, a secondary structure S of s is a set of base pairs, such that each
base appears in at most one pair".
"Definition 2. A secondary structure S of a strand s is unpseudoknotted if for any two base pairs (i, j)
and (k, l) ∈ S, i < k < j if and only if i < l < j. Otherwise, we call S pseudoknotted".
For a multiset of `c` strands, "Each strand has a unique identifier t ∈ {1, …, c}";
"Definition 4. For c ∈ N interacting strands, a secondary structure S is a set of base pairs such that
each base appears in at most one pair";
"Definition 5. For c ∈ N interacting strands, we call a secondary structure S unpseudoknotted if there
exists at least one ordering π of the c strands such that if we consider the c strands in a row as
forming one single long strand, with lexicographically ordered bases, then S is unpseudoknotted
according to Definition 2".

**Energy models** ([DSW] Def. 6, Note 7, Defs 8, 9, 11, Note 10).
"Definition 6 (Energy model). An energy model M defines a free energy function ∆G^M, such that
∆G^M : Ω_s × R⁺ → R, assigns a real value ∆G^M(S, T) to any secondary structure S of strand s, given a
temperature T (in Kelvin), where Ω_s is the set of all secondary structures (under interest) of s."
"Note 7 (Magnification of an energy model). For a positive real number α ∈ R⁺ the notation α · ∆G^M
simply means to multiply the free energy function ∆G^M(S, T) by α."
"Definition 8 (Base pair matching (BPM) model). […] ∆G^BPM(S) = −|S|."
"Definition 9 (Base pair stacking (BPS) model). […] BPS(S) = |{(i, j) ∈ S | (i + 1, j − 1) ∈ S}|. In the
BPS model, the free energy of a secondary structure S is ∆G^BPS(S) = −BPS(S)."
Definition 11 (nearest-neighbour, NN, model): for an unpseudoknotted *connected* structure of `c ≥ 1`
strands, `∆G^NN(S) = Σ_{l ∈ loops(S,s)} ∆G(l) + (c − 1)∆G^assoc + k_B T log R`.  Footnote 4: "In the NN
model, unlike the BPM and BPS models, multi-stranded secondary structures must be connected".
Note 10: "an energy model M is temperature independent if its energy function ∆G^M is not a function of
temperature. […] The BPM and BPS models are temperature independent, and the NN model (below) is not."

**Candidate energy levels** ([DSW] Def. 12, Note 13).  A finite superset `G_s^M` of the energies of all
structures of `s`; the source shows it can be taken of polynomial size and computed in polynomial time
for BPM, BPS (`{0, 1, …, ⌊n/2⌋}` up to sign, gap `δ = 1`) and, under the assumption "that individual loop
free energies are specified using logarithmic precision", for NN.

**Problems** ([DSW] Defs 14–18), stated for one strand, "the multi-stranded case is defined similarly".
"Definition 14 (MFE). Input: Nucleic acid strand s of length n, a temperature T ≥ 0, and an energy model
M. Output: The minimum free energy MFE(s, T, M) = min{∆G^M(S, T) | S ∈ Ω_s}".
"Definition 15 (PF). Input: [the same]. Output: The partition function PF(s, T, M) = Σ_{S∈Ω_s}
e^{−∆G^M(S,T)/k_B T}".
"Definition 16 (dMFE). Input: [the same] and a value k ∈ R. Output: Is MFE(s, T, M) ≤ k?"
"Definition 17 (dPF). Input: [the same] and a value k ∈ R. Output: Is PF(s, T, M) ≥ k?"
"Definition 18 (#SSEL). Input: [the same] and a value k ∈ R. Output: #SSEL(s, T, M, k): the number of
secondary structures S of s such that ∆G^M(S) = k."
"Definition 19 (Polynomial-time Turing reduction). […] an algorithm that solves problem A using a
polynomial number of calls to a subroutine for problem B, and polynomial time outside of those
subroutine calls."

**The arrows** ([DSW] Figure 2 and §3).  Grey: Theorem 20 ("dMFE to MFE, dPF to PF, MFE to dMFE, MFE to
#SSEL, and PF to #SSEL").  Red: Theorem 22 (`#SSEL ≤_T PF`), Theorem 23 (`dMFE ≤_T dPF`), Theorem 24
(`PF ≤_T dPF`).  In the red reductions the oracle is called on a magnified model: `PF(s, T, M_j)` with
`∆G^{M_j} = j·∆G^M`, `1 ≤ j ≤ N = |G_s^M|` (Theorem 22); `dPF(s, T, M′, k′)` with
`∆G^{M′} = (log(n!)/(βδ))·∆G^M` (Theorems 23, 24).  §3.5: "When we call a specific oracle using our
magnification trick, we ask the oracle to function under the same energy model M but magnified".
§3.5.2: for a temperature-independent model the magnification by `α` is obtained by calling the oracle
at the temperature `T′ = T/α`.

**Assumptions of the source that matter here.**  (a) The reductions are stated "for any energy model"
and, in the abstract, "for any energy model amenable to magnification".  (b) The oracles return and
compare exact real numbers; no encoding of reals is fixed ("the PF can have arbitrary precision since it
uses exponentials of e", §3.4).  (c) Strands are distinguishable ("unique identifier"); the proof of
Theorem 37 treats both conventions.

## 4. Strongest established results (as of 2026-11-29)

* **With magnification.**  [DSW] Theorems 22–24 (the red arrows) for every energy model with a
  polynomial-size candidate level set.  Consequently [DSW] Theorem 33: "#SSEL(·, ·, BPS) is #P-complete
  and PF(·, ·, BPS) is #P-hard" (one strand, pseudoknots allowed), and Theorem 38: "#SSEL(·, ·, BPM) is
  #P-complete and PF(·, ·, BPM) is #P-hard, in the scenario of unpseudoknotted structures of an unbounded
  set of strands".  In both, the hardness of PF is obtained through Theorem 22, i.e. with `N` oracle
  calls at `N` different magnifications (equivalently, for these temperature-independent models, at `N`
  different temperatures).
* **Positive side.**  [DSW] Corollary 26: if a model is "PF-polynomially magnifiable", all five problems
  are in P.  Shalaby–Woods (arXiv:2611.27945v2, Nov 2026) prove that the NN model with `c = O(1)` strands
  is magnifiable (their Theorem 1) and decode minimum free energy and level counts from **one magnified**
  call with `α = Θ(N)` (their Theorems 2, 3).
* **A technique from another field.**  Reinhart–De les Coves (arXiv:2610.39731v1, Oct 2026, Lemma 42):
  at inverse temperature 1, an Ising partition function known to additive accuracy `2^{−poly(n)}`
  determines, in polynomial time, all level degeneracies (transcendence measure of `e` after Cijsouw
  1974, plus LLL).  Not stated for nucleic-acid models; found by this session's prior-art search before
  this file was frozen.
* **Inside MetricChain.**  The complexity division registered the fixed-temperature question for BPM/BPS
  as its problem A3′, "OPEN … no approach" (`consolidated/06_biological_complexity/docs/complexity/
  OPEN_PROBLEMS.md`, §A3).

## 5. Evidence that the problem is unresolved

See `../01_literature/SHORTLIST.md` §3: the authors' own follow-up of November 2026 answers their
question 2 and not question 3, still attributes the hardness for unboundedly many strands to [DSW] in
the BPM model, and its own future-work list does not contain the question; four targeted searches found
no resolution.  A search can miss a paper; this is evidence, not proof.

## 6. Formalisation used in this investigation

The source's question is informal.  The following formalisation is **ours**; the reasons for each choice
are given so that a reader can disagree with them.

**F1 (restricted problems).**  Fix a *setting* (one strand or a multiset of strands; pseudoknots allowed
or not), an energy model `M` and a temperature `T > 0`.  For a problem `A ∈ {MFE, PF, dMFE, dPF, #SSEL}`
write `A_{T,M}` for `A` with its inputs `T` and `M` fixed to these values: the input is the strand(s)
(and the threshold `k` where there is one).

**F2 (grey reduction).**  A reduction from `A` to `B` is *grey at `(T, M)`* if it is a polynomial-time
Turing reduction from `A_{T,M}` to `B_{T,M}`: every oracle call is made at the temperature `T` and for
the unmagnified model `M`.  It is *instance-preserving* if moreover every oracle call is made on the
input strand(s) themselves (only `k` varies).
*Why.*  The grey arrows of [DSW] Theorem 20 are instance-preserving and never change `T` or `M`.
"Magnification" is, by [DSW] §3.5, a change of the model handed to the oracle, and by §3.5.2 it is
equivalent, for temperature-independent models, to a change of temperature; so a reduction "without
magnification" may change neither.  Allowing the reduction to query *other strands* is the weakest
restriction compatible with "same model, same temperature": positive answers are strongest when
instance-preserving, negative answers are strongest when they hold for all grey reductions.

**F3 (real numbers).**  The source computes with exact reals.  We work in the bit model: a *PF oracle*
receives the strand(s) and a precision `p` in unary and returns a rational `z` with
`|z − PF| ≤ 2^{−p}·PF`; a *dPF oracle* receives a rational `k`.  "Computing #SSEL" means returning
integers; "computing PF" means returning either such approximations or, where the text says so, the
exact value as the list of level counts.  Any reduction in this model is also a reduction in the
source's exact-real model.

**F4 (Boltzmann factor).**  For a model with levels in `δ·ℤ`, write `x = e^{δ/(k_B T)}` (so
`x = e^{1/(k_B T)} > 1` for BPM and BPS).  Then `PF = Σ_k N_k x^k`, `N_k` the number of structures with
`k` pairs (BPM) or `k` stackings (BPS).  "Fixed temperature" means fixed `x`.

## 7. What would constitute resolution

Let the *hard settings* be (H1) BPM, unpseudoknotted structures of an unbounded multiset of strands, and
(H2) BPS, all structures (pseudoknots allowed) of one strand — the two settings in which [DSW] prove
hardness.  In every other setting of [DSW] Table 1 for BPM/BPS, and in the NN model with `O(1)` strands,
all five problems are in P (FP), so every arrow exists trivially as a grey reduction (the reduction
ignores its oracle); the question has content only where the problems are hard.

**Target theorems (complete resolution, positive form).**  For every temperature `T > 0`:

* **(R1)** `#SSEL_{T,M} ≤_T PF_{T,M}` in (H1) and in (H2).  Because #SSEL is #P-complete in (H1) and (H2)
  ([DSW] Theorems 33, 38), (R1) at `(T, M)` is **equivalent** to: *`PF_{T,M}` is #P-hard* — i.e. hardness
  of the partition function **at the fixed temperature `T`**, for the fixed, unmagnified model.
* **(R2)** `dMFE_{T,M} ≤_T dPF_{T,M}` in (H1) and (H2).
* **(R3)** `PF_{T,M} ≤_T dPF_{T,M}` in (H1) and (H2).

**Complete resolution, negative form.**  A proof that one of (R1)–(R3) fails for some natural `(T, M)`
under a standard complexity assumption.

**Model-agnostic form.**  Since the source states its reductions "for any energy model", a
characterisation of the pairs (temperature, class of energy models) for which grey reductions exist for
*all* models of the class is also an answer to the question as posed; it does not replace (R1)–(R3) for
the natural models.

## 8. Complete resolution versus partial results

* **Complete:** (R1), (R2), (R3) in both (H1) and (H2) for every `T > 0` — or a refutation.
* **Partial results**, in decreasing strength, each to be labelled as partial:
  (P1) all of (R1)–(R3) in one of the two hard settings for every `T`;
  (P2) (R1)–(R3) for a restricted set of temperatures (for example those for which `x` is transcendental
  with a known transcendence measure, where the technique of Reinhart–De les Coves applies);
  (P3) grey reductions on restricted families of instances;
  (P4) model-agnostic statements (possibilities or obstructions) that do not settle BPM/BPS;
  (P5) reductions that change the instance but need an oracle stronger than `PF_{T,M}`.
* **Not a resolution:** a statement about a different energy model presented as (R1)–(R3); numerical
  evidence; a reduction that changes the temperature or scales the model.

## 9. Significance

The published hardness of the partition function ([DSW] Theorems 33, 38) holds for an oracle that can be
asked about polynomially many temperatures (or scaled models).  Thermodynamic software evaluates the
partition function at one temperature with one parameter table; whether *that* task is #P-hard is
exactly (R1).  The 2026 follow-up decodes the whole energy landscape from one *magnified* call; whether
the unmagnified partition function already carries, in an algorithmically accessible way, the same
information is (R1)–(R3) read positively.  A resolution would also be a template for fixed-temperature
hardness in the nearest-neighbour model, where hardness is conjectured but unproved.

## 10. Initial plan of attack (recorded for honesty about what was known at freeze time)

At freeze time the session had, from the feasibility study that led to the selection, three ideas, none
yet verified:
1. *(application of a published technique)* for `x = e^α`, `α ≠ 0` algebraic: one unmagnified,
   high-precision call and lattice-reduction decoding (Cijsouw + LLL, as in Reinhart–De les Coves);
2. *(new, unverified)* "probe strands": single-base strands added to an instance pair exactly with the
   bases that lie on loops containing a nick, which gives linear relations between partition functions
   of modified instances at the **same** temperature;
3. *(new, unverified)* for (H1): a bin-packing instance whose separators are walled by single-base
   strands, in which scaling all lengths by a factor `j` suppresses non-exact packings exponentially in
   `j` at any fixed `x` — an "entropic" substitute for magnification.
For (H2) no idea beyond 1 existed at freeze time.
