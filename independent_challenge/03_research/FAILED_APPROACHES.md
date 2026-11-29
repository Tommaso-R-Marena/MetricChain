# Failed approaches, counterexamples and abandoned lines

Recorded so that nobody repeats them.  "Fails" means: this session could not make it work, with the
reason found; it does not mean a proof of impossibility unless one is given.  `x` is the Boltzmann
factor per base pair (or per stacking); `Z_x(s) = Σ_S x^{|S|}`.

The common obstacle.  At a fixed `x`, `Z_x` sums over an enormous "soft" set of structures.  Hardness is
known for the count of the *extremal* structures (all bases paired / maximum number of stackings).
Magnification isolates them by scaling the energy.  Without it one must either (a) extract the top
coefficient exactly by algebra on several instances, or (b) change the instance so that the extremal
structures dominate entropically.  The lines below are attempts at (a) unless marked (b).

## A. Simulating a scaled energy by changing the strands

**F1. Blow-up of bases (`b ↦ b^j`).**  Hope: `Z_x(s^{[j]})` is a function of the polynomial of `s`
evaluated at `x^j`.  Counterexample: `s = AT` has polynomial `1 + x`; `s^{[2]} = AATT` has
`1 + 4x + x²`.  The blown-up system has "fractional" structures (a block paired partly with one block
and partly with another) that correspond to no structure of `s`.  In the stacking model the blow-up of
a structure with `p` pairs and `q` stackings has `(j−1)p + q` stackings: it magnifies pairs, not
stackings.

**F2. Private decoys.**  Give every base an adjacent complementary base so that an unpaired base gets
an extra weight `1 + x`.  With four letters every decoy is a globally available partner; the decoys
pair with all other bases and the structure space changes uncontrollably.

**F3. Flanking detectors.**  Put `A` before and `T` after every `C`: the pair of the two flanks is
possible iff the `C` is unpaired (a paired `C` separates them), independently of whether the `C` is
hidden.  Fails by cross-talk: the `A` of one site pairs with the `T` of another; the weight of a core
structure becomes a product over faces of non-crossing matching polynomials of flank letters and
depends on the whole geometry.

**F4. Markers on every backbone bond, counted by probes.**  With a marker `G` after every base of an
`{A,T}` core and `r` strands `C`, the number of exposed markers of a structure `S` is
`const + a(S) + κ(S)` (`a` = exposed unpaired bases, `κ` = number of (pair, side) incidences on faces
with a nick).  The number `h(S)` of *hidden* unpaired bases cancels: opening a pair inside a helix
merges two faces without nick into one with the same bonds.  Markers on bonds cannot see hidden
defects.

**F5. Deleting bases.**  `Z_x(s ∖ D)` is the partition function restricted to "all of `D` unpaired"
(Part II, Lemma II.7), so `Σ_{|D| = d} Z_x(s ∖ D) = Σ_S x^{|S|} C(u(S), d)`, and inclusion–exclusion
over *all* subsets gives every level count — with exponentially many oracle calls.  Random deletion
gives `E Z_x(s ∖ D) = Z_{x(1−π_0)}(s)`: it *raises* the temperature.  The sums become polynomial only if
the bases of one letter of each complementary pair fall into `O(1)` classes of interchangeable bases
(a bounded number of homopolymer runs, or short strands of boundedly many kinds).  For such families
`#SSEL ≤ PF` at fixed `x` does hold, but we found no hardness proof on them: with one letter of each
pair confined to runs or to short identical strands the base-pair model loses its sequence
specificity (tested families: template `A^a C^b` with arbitrary `{G,T}` strands — the paired pattern is
forced to `T…TG…G`; strands whose only `A`/`C` are their two end bases; long `{G,T}` strands with a soup
of dimers `AC`).  Abandoned, not refuted.

**F6. Moments.**  The same identity gives the `d`-th factorial moment of the number of pairs with
`O(n^d)` calls (the mean with `n + 1`).  Bounded-order moments do not determine the top coefficient.

**F7. Residues at rational `x = p/q`.**  `q^K Z_x(s) ≡ p^K N_K (mod q)` for the top level `K`: one call
gives `N_K mod q`.  Useless here: with distinguishable strands `N_K` carries factorial multiplicities
divisible by `q`, and in any case this gives `Mod_q` information, not the count.

## B. Using the reduction of Condon–Hajiaghayi–Thachuk at a fixed temperature

**F8. Probes on the 3-dimensional-matching instance.**  In their instance all `C`'s are in identical
strands `C^E` and the structures with the maximum number of pairs are those with every `A`, `T`, `C`
paired.  Probes resolve only *exposed* unpaired bases.  (i) Unpaired `A`/`T` hide in interior loops of
the domain helices, so the ensemble "no exposed unpaired `A`, `T`, `C`" is not the set of maximum
structures.  (ii) Its exact description is soft: the structure space factorises as
`Z = Σ_{S_e} x^{|S_e|} Π_F ω_x(F)` over "exterior-only" structures `S_e` (pairs adjacent to a face with
a nick) with a weight `ω_x(F)` — the full non-crossing matching polynomial of the boundary — for every
face without nick; a support strand may then cover a stretch of template of *any* length, so nothing
forces the intended alignment at fixed `x`.  (iii) Even on the intended structures the weights differ
from one matching to another (the hairpin of an unused triple has a sequence-dependent `ω`), so one
would get a weighted count of matchings with uncontrolled weights.  (iv) Replacing the trim
complements `C^E` by single bases makes the `C`-count measurable but does not help with (i)–(iii).

The pocket factorisation in (ii) is what led to the construction that works (Part I): choose an
instance whose pockets all have the same simple shape (a `T`-run against an `A`-run), make the
skeleton rigid by walls, and let the pocket weights do the selecting.

## C. Design decisions in Part I that replaced failed variants

**F9. Which exposure conditions to impose.**  Requiring "no exposed unpaired template `A`" (probes `T`)
is unnecessary: gaps between items cost only polynomial factors.  Dropping "no exposed unpaired item
`T`" is fatal for the scaling argument: an item may then overhang, a deficit of one base in a bin
costs only a constant factor, and non-exact packings are no longer suppressed exponentially in the
scale.  Using probes `T` and `A` together is possible but they pair with each other.

**F10. Lower bound for the weight of an exact packing.**  First attempt: a local limit theorem for
`P(S_N = N)`.  Replaced by tilting to mean `1 − η`, `η ≈ N^{−1/2}`, and Chebyshev's inequality; the
loss is `e^{−O(√N)}`, which the scaling absorbs.

**F11. Indistinguishable strands without tags.**  With identical items, structures with unattached
equal items have stabilisers, the number of classes of probe attachments is not binomial, and the
linear relation between the `Z(r, s)` and the `Q(b, a)` is lost.  Variants tried: perturbing the item
lengths by small distinct amounts (exact packings then have slightly different weights, and their
number cannot be read off exactly); private dummy items with a "trash" bin (the exact packings then
correspond to *all* matchings of the graph and have occupancy profiles of different weights).  Adopted:
tails `G^i` on the items (Part IV), which are always exposed and only shift the number of sites for the
probes `C`.

## D. The stacking model with pseudoknots (H2) at algebraic `x` — open

**F12. Probes.**  In the single-strand setting with all structures allowed, isolated bases appended to
the strand (separated by a letter without partner) act as probes for *all* unpaired bases — there is
no geometry and nothing is hidden.  They give the partition function restricted to structures with
prescribed numbers of unpaired bases, in particular to perfect matchings.  But the energy is the number
of stackings, and among perfect matchings `σ` the sum `Σ_σ x^{BPS(σ)}` is still a polynomial in `x`
whose top coefficient is the hard one; probes cannot see how the paired bases are arranged.

**F13. Cluster expansion.**  With `z = x − 1`, `Σ_σ x^{BPS(σ)} = Σ_H z^{ev(H)} m(free)` over sets `H` of
disjoint glued helices; varying the number of probes gives `A_h(z) = Σ_{H with h paired bases} z^{ev(H)}`
for every `h`.  For `h = n` this is the ensemble of structures in which every base lies in a helix of
length `≥ 2` ("all-helix perfect"); the structures with the fewest helices are the exact packings.
But helices can be cut: an item may be split into pieces of length `≥ 2` placed in different bins, each
cut costing a factor `1/z` and gaining a factor of the order of the length.  At fixed `z` the cut
configurations dominate, and scaling the lengths makes it worse — the opposite of (H1), where walls
and non-crossing forbid splitting an item between bins.  Cuts cannot be excluded by the sequence:
over four letters every dinucleotide occurs many times.

**F14. Breaking runs.**  Inserting a letter without partner between two adjacent bases switches off
the stackings across that adjacency.  Forcing "every adjacency of every item is stacked" by
inclusion–exclusion over the sets of broken adjacencies needs one instance per composition of every
item — exponentially many.

**F15. Scaling.**  Among all matchings the generic ones (with `O(1)` stackings) dominate at any fixed
`x`; no restriction available through probes changes this.

No idea beyond the arithmetic route (Part III, transcendental Boltzmann factors only) was found for
(H2).  The question at algebraic `x` is left open.

## E. The arithmetic route at algebraic Boltzmann factors

**F16.**  One value cannot determine the level counts when `x` is algebraic: at `x = 2` the single
strands `TCAAAA` and `ATCG` have the polynomials `1 + 4x` and `1 + 2x + x²` (adjacent bases allowed to
pair, as in [DSW]) and the same value `9`.
For general energy models no magnification-free reduction exists at algebraic `x` (Theorem III.5).
