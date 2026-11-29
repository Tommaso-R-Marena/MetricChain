# Part III — The arithmetic of the Boltzmann factor: one unmagnified call suffices when the Boltzmann factor has a transcendence measure, and cannot suffice in general when it is algebraic

Labels: **[P]** proved here, **[K]** quoted from the literature.  Written by an AI session; read by no
human.  An AI referee report on Parts II–IV is `06_reviews/REVIEW_C_parts_II_IV.md`.

**Attribution, stated first.**  Theorem III.2 below is an *application of a published technique*.
That one sufficiently precise value of a partition function at inverse temperature 1 determines all
level degeneracies in polynomial time — by Cijsouw's transcendence measure for `e` and the LLL
algorithm — is Lemma 42 of T. Reinhart and G. De les Coves, *Going deep, reaching further: What can
Boltzmann machines efficiently represent?*, arXiv:2610.39731v1 (29 Oct 2026), proved there for an Ising
model.  What is done here is to state it for arbitrary integer level sets and Boltzmann factors
`e^α`, `α ≠ 0` algebraic, with the oracle conventions of the frozen problem statement, and to draw the
consequences for the reductions of Ducloz–Shalaby–Woods.  Theorem III.5 (the obstruction at algebraic
Boltzmann factors) is elementary; we did not find it in the literature and claim nothing more.

---

## III.1 Setting

An *integer-level model* (in a fixed setting: which strands, which structures form the ensemble
`Ω_s`) is given by an energy quantum `δ > 0` and a map `S ↦ ε(S) ∈ ℤ` on the structures of each input
`s`, with `ΔG(S) = −δ·ε(S)` independent of the temperature, such that for inputs with `n` bases

```
|ε(S)| ≤ K(n),        |Ω_s| ≤ 2^{h(n)},
```

`K`, `h` polynomials.  Put `θ := e^{δ/(k_B T)}`.  Then

```
PF(s, T) = Σ_{k=−K}^{K} N_k θ^k,        N_k = N_k(s) := #{S ∈ Ω_s : ε(S) = k} ∈ [0, 2^h],
```

`#SSEL(s, −δk) = N_k`, and `MFE(s) = −δ·max{k : N_k > 0}`.  The base-pair matching model (`ε = |S|`) and
the base-pair stacking model (`ε = BPS(S)`) are of this kind, with `δ = 1`, `K = n/2`, `h(n) = n log_2 n`
([DSW] Lemma 21: fewer than `n!` structures), in every setting; so is the nearest-neighbour model with
loop energies and association penalty in `δ·ℤ` when the rotational-symmetry term is absent (one strand,
or strands regarded as distinguishable; the ensemble there is that of connected structures).

**Hypothesis (TM).**  `θ > 0` is a real number for which there is a constant `C ≥ 1` with

```
|P(θ)| ≥ exp( −C · d² · (d + ln H) )
```

for every non-constant polynomial `P ∈ ℤ[X]` of degree at most `d ≥ 1` and with coefficients of absolute
value at most `H ≥ 1`.

**Hypothesis (TM⁺).**  (TM) holds and rational approximations of `θ` to within `2^{−p}` are computable in
time polynomial in `p`.

(TM) fails for every algebraic `θ` (take `P` a multiple of the minimal polynomial).  It holds for
`θ = e^α`, `α ≠ 0` real algebraic (Theorem III.1), and for Lebesgue-almost every `θ` (Lemma III.6).
Transcendental numbers without such a measure exist (Liouville numbers); "transcendental" alone is not
the right hypothesis.  Note that the hypothesis is on the Boltzmann factor `θ = e^{δ/(k_B T)}`, not on
the temperature: see the remark after Theorem III.5.

**Theorem III.1 (Cijsouw 1974) [K].**  If `α ≠ 0` is an algebraic number, then `θ = e^α` satisfies
(TM): "there exists an effectively computable number `C_4 = C_4(α) > 0` such that
`exp{−C_4 N² S}` is a transcendence measure of `e^α`", where `S = N + log H` and a transcendence measure
`f` of `σ` is a positive function with `|P(σ)| > f(N, H)` "for all non-constant polynomials `P` of degree
at most `N` and with integral coefficients of absolute values at most `H`".
(P. L. Cijsouw, Compositio Math. 28 (1974) 163–178, Theorem 1 and §1; statement read in the original.
For real algebraic `α`, `e^α` is real and its approximations are computable in polynomial time.)

So (TM⁺) holds for `θ = e^{δ/(k_B T)}` whenever `δ/(k_B T)` is a non-zero real algebraic number — in
particular whenever it is rational, e.g. for every rational temperature when `δ` and `k_B` are rational
in the chosen units (with the exact SI values of the Boltzmann and Avogadro constants and the
thermochemical calorie, `k_B` in kcal/(mol·K) is rational).

---

## III.2 Decoding one value

**Theorem III.2 (decoding) [P]; technique of Reinhart–De les Coves, Lemma 42.**  Let `θ` satisfy (TM).
There are polynomials `p*(K, h)`, `p**(K, h)` and a polynomial-time algorithm with the following
property.  Given integers `K, h ≥ 1`, a rational `θ̃` with `|θ̃ − θ| ≤ 2^{−p**(K, h)}`, and a rational `z`
such that

```
| z − Σ_{k=−K}^{K} N_k θ^k | ≤ 2^{−p*(K, h)}
```

for some integers `0 ≤ N_k ≤ 2^h`, the algorithm outputs `(N_{−K}, …, N_K)`.  (Under (TM⁺) the
algorithm computes `θ̃` itself.  The constant `C` of (TM) and rational bounds `0 < θ_− ≤ θ ≤ θ_+` are
built into the algorithm.)

*Proof.*  Put `D := 2K ≥ 2`, `a*_l := N_{l−K}` (`0 ≤ l ≤ D`), and `F(a) := Σ_{l=0}^{D} a_l θ^{l−K}` for
`a ∈ ℝ^{D+1}`; `Z := F(a*)` is the number approximated by `z`.

*Parameters* (all computable in polynomial time from `K`, `h`, as integer upper bounds where needed):

```
M := D + 2,                       G  := 2 (D + 1) 2^h + 3,
Bd := 2^{(M−1)/2} · G,            H* := Bd · (2^h + 1),
Φ := exp( −C D² (D + ln H*) ),    A  := an integer ≥ (D + 5) · Bd · θ^{K} / Φ,
p* := ⌈log_2 A⌉.
```

`log_2 A` is bounded by a polynomial in `K`, `h`; the constants `C` and `|ln θ|` depend only on `θ`.
(For `Φ` and `θ^K` the algorithm uses the rational bounds `θ_±`: any integer
`A ≥ (D + 5)·Bd·T_0^{K}·e^{C D²(D + ln H*)}` with `T_0 := max(θ_+, 1)` will do.)

*Powers of `θ`.*  Let `p_0 ≥ 0` be an integer with `2^{−p_0} ≤ θ_−/2`, `T_1 := max(2θ_+, 2/θ_−, 1)` and
`p** := p_0 + ⌈log_2(2 A K T_1^{K+1})⌉`.  If `|θ̃ − θ| ≤ 2^{−p**}`, then `θ̃` and `θ` lie in
`[θ_−/2, 2θ_+]`; on this interval `u ≤ T_1` and `1/u ≤ T_1`, and `T_1 ≥ 1`, so for an integer `e` with
`1 ≤ |e| ≤ K` the derivative `e u^{e−1}` of `u ↦ u^e` is at most `K·T_1^{K+1}` in absolute value.  So
`|A θ̃^e − A θ^e| ≤ A K T_1^{K+1} 2^{−p**} ≤ 2^{−p_0}/2 ≤ 1/2`, and rounding `A θ̃^e` to the nearest
integer gives `q` with `|q − A θ^e| ≤ 1`.

*Lattice.*  Compute in this way integers `q_l` with `|q_l − A θ^{l−K}| ≤ 1` (`0 ≤ l ≤ D`) and `q_z` with
`|q_z − A z| ≤ 1`.  Let `Λ ⊂ ℤ^{D+3}` be the lattice spanned by the `M` linearly independent rows
`(e_l, 0, q_l)`, `0 ≤ l ≤ D`, and `(0, …, 0, 1, q_z)`.  Its vectors are
`v(a, y) = (a, y, Q(a, y))`, `a ∈ ℤ^{D+1}`, `y ∈ ℤ`, with

```
Q(a, y) = Σ_l a_l q_l + y q_z = A·(F(a) + y z) + ρ(a, y),      |ρ(a, y)| ≤ ‖a‖_1 + |y| .
```

*A short vector.*  For `v(a*, −1)`: `|Q| ≤ A·|Z − z| + ‖a*‖_1 + 1 ≤ 1 + (D+1) 2^h + 1`, so
`‖v(a*, −1)‖_2 ≤ ‖a*‖_2 + 1 + |Q| ≤ G`.  Hence `λ_1(Λ) ≤ G`.

*LLL.*  The LLL algorithm (A. K. Lenstra, H. W. Lenstra, L. Lovász, Math. Ann. 261 (1982) 515–534, [K])
returns in polynomial time a non-zero `v = v(a, y) ∈ Λ` with `‖v‖_2 ≤ 2^{(M−1)/2} λ_1(Λ) ≤ Bd`.  Hence
`|a_l| ≤ Bd`, `|y| ≤ Bd`, `|Q(a, y)| ≤ Bd`.

*The vector found is a multiple of the short one.*  Suppose `b := a + y a* ≠ 0`.  Then
`P(X) := Σ_l b_l X^l` is a non-zero integer polynomial of degree at most `D` whose coefficients have
absolute value at most `Bd + Bd·2^h = H*`.  If `P` is constant, `|P(θ)| ≥ 1 ≥ Φ`; otherwise
`|P(θ)| ≥ Φ` by (TM).  Since `F(a) + y Z = Σ_l (a_l + y a*_l) θ^{l−K} = θ^{−K} P(θ)`,

```
|F(a) + y z| ≥ θ^{−K} Φ − |y|·|Z − z| ≥ θ^{−K} Φ − Bd/A ,
|Q(a, y)| ≥ A θ^{−K} Φ − Bd − (‖a‖_1 + |y|) ≥ (D + 5) Bd − Bd − (D + 2) Bd = 2 Bd > Bd ,
```

contradicting `|Q(a, y)| ≤ Bd`.  So `a = −y a*`.  As `v ≠ 0`, `y ≠ 0` (if `y = 0` then `a = 0`, hence
`Q = 0` and `v = 0`).  The algorithm outputs `−a/y = a*`.  ∎

(The proof is that of Reinhart–De les Coves with a general `θ`, levels in `[−K, K]` and explicit
constants; it is included so that the dependence on (TM) is visible.)

**Corollary III.3 (the red arrows at (TM)-temperatures) [P].**  Let `θ = e^{δ/(k_B T)}` satisfy (TM⁺) and
let `M` be an integer-level model with quantum `δ`.  Then, with all oracle calls at the temperature `T`,
for the unmagnified model `M`, **and on the input `s` itself**:

1. `#SSEL ≤_T PF`: one call to an oracle returning `PF(s, T, M)` with absolute error `2^{−p*(K(n), h(n))}`;
2. `dMFE ≤_T dPF` and `PF ≤_T dPF` (the latter in the sense of returning all `N_k`): a binary search with
   the oracle "`PF(s, T, M) ≥ k`?" on rational thresholds `k` in `[0, (2K+1) 2^h max(θ, 1/θ)^K]` gives `z`
   with the required accuracy after polynomially many calls; then decode by Theorem III.2;
   `MFE = −δ·max{k : N_k > 0}`.

So at such temperatures all three magnification-based reductions of [DSW] can be replaced by
magnification-free, instance-preserving ones, for every integer-level model.

*Without computability of `θ` (thermometer instances).*  If `θ` satisfies (TM) but is not known to be
computable, the same reductions work for every model that has an input `s_0` whose partition function
is a known non-constant function `c_0 + c_1 θ` of `θ`, with one additional oracle call on `s_0` to
obtain `θ̃` (oracles of F3: the precision is requested in unary).  For the base-pair model with several
strands, `s_0 = (A, T)`: `PF = 1 + θ`.  For the stacking model with one strand and pseudoknots,
`s_0 = CCAGG`: `PF = 6 + θ` (the empty structure, four structures with one pair, the two structures with
two pairs, of which `{(1,5), (2,4)}` has one stacking).  The same value is obtained for `CCGG` with
[DSW]'s definition of pairs as tuples `(i, j)`, `i < j`, and for `CCAAAGG`; `CCAGG` gives `6 + θ` under
every convention on adjacent pairs and is the one we use (checked by enumeration by us and by referee
C).  The reduction is then instance-preserving up to this one call.  *Padded thermometers:* for
`N ≥ 5` the strand `A^{N−5}CCAGG` contains no `T`, so its structures are those of `CCAGG` and
`PF = 6 + θ`; for (H1), `(A^{N−1}, T)` has `PF = 1 + (N − 1)θ` (Part I §9).  They are needed when the
precision of the oracle is tied to the length of its input.

**Corollary III.4 (fixed-temperature hardness in the two hard settings, at (TM)-temperatures)
[P, given the theorems quoted].**  Let `θ = e^{1/(k_B T)}` satisfy (TM).  Then approximating
`PF(s, T, BPS)` (one strand, all structures, pseudoknots allowed) to within `2^{−p*(n/2, n log_2 n)}`,
`n` the length of the strand, is #P-hard.  The analogous statement holds for `PF(s, T, BPM)` for
unpseudoknotted structures of many strands by [DSW] Theorem 37 — or, without that theorem, for
**every** `θ > 0` and with its own precision polynomial, by Theorem 1′ of Part I.

*Proof.*  The number of structures with a given number of stackings is #P-complete ([DSW] Theorem 32,
[K]); by Theorem III.2 it is obtained from one approximation of `PF` on the input strand and an
approximation `θ̃` of `θ` to within `2^{−p**(n/2, n log_2 n)}`.  If `θ` is computable in polynomial time,
`θ̃` is computed.  Otherwise (pointed out by referee C: the oracle of this task returns on a strand of
length `n′` only `p*(n′/2, n′ log_2 n′)` bits) query the padded thermometer `A^{N−5}CCAGG` with `N` so
large that `p*(N/2, N log_2 N) ≥ p**(n/2, n log_2 n) + 3 + log_2(6 + θ_+)`; such an `N` is polynomial in
`n` because `p*(N/2, ·) ≥ N` and `p**` is a polynomial.  For (H1) use `(A^{N−1}, T)` in the same way.  ∎

*Remark (the nearest-neighbour model and Shalaby–Woods 2026).*  For `c = O(1)` strands the
nearest-neighbour partition function is computable in polynomial time (Dirks et al.), and so is its
magnified version (Shalaby–Woods, Theorem 1), from which they decode the energy landscape with
`α = Θ(N)`.  Corollary III.3 says that, when loop energies lie in `δ·ℤ`, strands are regarded as
distinguishable, and `δ/(k_B T)` is algebraic, the *unmagnified* value, computed to polynomially many
bits, already determines all level counts.  With the symmetry term `k_B T log R` the Boltzmann weights
are `θ^{k}/R`; then only the combinations `Σ_R N_{k,R}·(lcm/R)` are determined, which still gives the
set of occupied loop-energy levels.  This is a statement about information, not a practical algorithm:
the decoding is a lattice reduction in dimension `Θ(N)` on numbers of `poly(N)` bits.

---

## III.3 Algebraic Boltzmann factors: no model-independent magnification-free reduction

If `θ` is algebraic, one value does not determine the level counts: with `q(X) ∈ ℤ[X]` a non-zero
multiple of the minimal polynomial of `θ`, the count vectors `N` and `N + q` (coefficientwise) give the
same value.  (For the base-pair model itself, in the convention of [DSW] in which adjacent bases of a strand may
pair: at `x = 2` the strands `TCAAAA` and `ATCG` have the partition polynomials `1 + 4x` and
`1 + 2x + x²` and the same value `9`; checked by enumeration.)  A reduction may of course
query other strands; the next theorem shows that for *general* energy models this cannot help.

**Theorem III.5 (obstruction) [P].**  Let `θ > 0` be a real algebraic number.  There
is an energy model `M_θ` in the sense of [DSW] Definition 6 — single strands, ensemble all
unpseudoknotted structures, `ΔG(S) = −δ·ε(S)` with `ε(S) ∈ ℤ` computable in polynomial time from the
strand and `S`, `|ε(S)|` bounded by a constant, temperature independent — such that, at the Boltzmann
factor `θ`, i.e. for `PF(s) := Σ_S θ^{ε(S)}` (if `θ > 1` this is the partition function at the
temperature `T` with `e^{δ/(k_B T)} = θ`; `θ = 1` is `T = ∞`; for `θ < 1` replace `ε` by `−ε` and `θ` by
`1/θ`):

1. `s ↦ PF(s, T, M_θ) = Σ_S θ^{ε(S)}` is computable in polynomial time, exactly as an element of `ℚ(θ)`
   and hence to any number of bits;
2. `#SSEL(·, T, M_θ)` is #P-hard;
3. `dMFE(·, T, M_θ)` is NP-hard.

Consequently, in the bit model (reductions are polynomial-time oracle Turing machines; the PF oracle
is that of F3), unless every #P function is polynomial-time computable, there is **no** polynomial-time
Turing reduction from `#SSEL_{T, M_θ}` to `PF_{T, M_θ}` (no grey replacement of [DSW] Theorem 22 for
this model); and unless P = NP there is none from `dMFE_{T, M_θ}` to any problem in P, in particular to
`dPF_{T, M_θ}` whenever thresholds are compared exactly in polynomial time (Remark (2) below).  For
`θ ≠ 1` the magnified reductions of [DSW] do exist for `M_θ`.

*Proof.*  *Step 1: two multisets of exponents.*  Let `p ∈ ℤ[X]` be the minimal polynomial of `θ` and
`q(X) := (X − 1)·p(X)`; `q ≠ 0`, `q(θ) = 0`, `q(1) = 0`.  Write `q = q⁺ − q⁻` with `q⁺, q⁻ ∈ ℕ[X]` of
disjoint supports.  Then `q⁺(θ) = q⁻(θ)`, `q⁺(1) = q⁻(1) =: κ ≥ 1`, and the degree of `q` belongs to
exactly one of the supports; exchanging the names if necessary, let it belong to `supp q⁺`.  Let
`e⁺_0, …, e⁺_{κ−1}` list the exponents of `q⁺`, each as often as its coefficient, and `e⁻_0, …, e⁻_{κ−1}`
those of `q⁻`.  Let `ϱ := ⌈log_2 κ⌉` and `e_pad := −1` (all `e^±_i ≥ 0`).  These data depend only on `θ`.

*Step 2: the model.*  Call a strand *well-formed* if it is `u·(GAC)^{t}` with `u ∈ {A, T}^*` the
encoding (in a fixed polynomial-time decodable format) of a Boolean formula `φ` in conjunctive normal
form with `n` variables, and `t = n + ϱ`.  For `i ≤ t` let `d_i` be the pair formed by the `G` and the
`C` of the `i`-th block `GAC`.  The sets `S ⊆ {d_1, …, d_t}` are unpseudoknotted structures of the
strand (the pairs are disjoint intervals); call them *legal*.  For a legal `S` let
`a_i := [d_i ∈ S]` (`i ≤ n`) and `ι := Σ_{i=1}^{ϱ} [d_{n+i} ∈ S]·2^{i−1} ∈ [0, 2^ϱ)`, and put

```
ε(S) := e⁺_ι   if ι < κ and φ(a) is true;     ε(S) := e⁻_ι   if ι < κ and φ(a) is false;
ε(S) := e_pad  if ι ≥ κ.
```

For every other structure of a well-formed strand `ε(S) := e_pad`; for every structure of a strand
that is not well-formed `ε(S) := 0`.  `ε` is computable in polynomial time and takes finitely many
values.

*Step 3: the partition function is easy.*  The number `|Ω_s|` of unpseudoknotted structures of a single
strand is computable in polynomial time by the classical dynamic programme (the partition function of
the base-pair model at `x = 1`; [K], e.g. [DSW] Table 1).  For a strand that is not well-formed,
`PF = |Ω_s|`.  For a well-formed strand,

```
PF = Σ_{a ∈ {0,1}^n} ( [φ(a)]·q⁺(θ) + [¬φ(a)]·q⁻(θ) ) + ( 2^n (2^ϱ − κ) + |Ω_s| − 2^{n+ϱ} )·θ^{e_pad}
   = 2^n q⁺(θ) + ( |Ω_s| − 2^n κ )·θ^{−1},
```

because `q⁺(θ) = q⁻(θ)`.  This is an explicit element of `ℚ(θ)`.

*Step 4: counting and minimising are hard.*  Let `e*` be the degree of `q`; `e* ∈ supp q⁺ ∖ supp q⁻`
and `e* ≠ e_pad`.  The number of structures of a well-formed strand with `ε(S) = e*` is
`c·#SAT(φ)`, `c ≥ 1` the leading coefficient of `q⁺`; so #SSEL is #P-hard.  And `max_S ε(S) = e*` iff
`φ` is satisfiable (all other levels are smaller), i.e. `MFE = −δ e*` iff `φ` is satisfiable; so dMFE is
NP-hard.

*Step 5.*  A polynomial-time Turing reduction from `#SSEL_{T,M_θ}` to `PF_{T,M_θ}` would, with Step 3,
compute `#SAT` in polynomial time.  If `θ ≠ 1`, there is an integer `j ≥ 2` with `q(θ^j) ≠ 0` (`q` has
finitely many roots and the `θ^j` are distinct); under magnification by `j` the same computation gives `PF_j = 2^n q⁻(θ^j) + #SAT(φ)·(q⁺(θ^j) − q⁻(θ^j)) + (…)θ^{−j}`, which reveals
`#SAT(φ)`: the red reductions exist, as [DSW] Theorem 22 says they must.  ∎

*Remarks.*  (1) `θ = 1` (infinite temperature) is included in statements 1–3: `q = (X − 1)²` gives
`q⁺ = X² + 1`, `q⁻ = 2X`.  There the partition function is the number of structures for every model, and
magnification does not help either.  (2) Whether `dPF_{T,M_θ}` is
in P depends on how real thresholds are given; if `k` is rational, comparing the explicit algebraic
number of Step 3 with `k` is possible in polynomial time (an exact zero test in `ℚ(θ)` followed by a
numerical comparison whose precision is bounded by Liouville's inequality, [K]).  (3) The model `M_θ`
is contrived: its purpose is only to show that an answer to the question "can the red arrows be made
grey", if it is to hold "for any energy model" as the red arrows do, must depend on the arithmetic of
`θ`; it says nothing about the base-pair or nearest-neighbour models at algebraic `θ`.
(4) *An unconditional form for model-independent reductions* (suggested by referee C).  Let `M′_θ` be
`M_θ` with "`φ(a)` is true" replaced by "false" throughout, i.e. `ε′(S) := e⁻_ι` for every legal `S` with
`ι < κ`.  Then `PF_{M′_θ} = PF_{M_θ}` on every strand, because `q⁺(θ) = q⁻(θ)`, while the number of
structures at the level `e*` is `0` for `M′_θ` and `c·#SAT(φ)` for `M_θ`.  So a reduction from #SSEL to
PF that uses the model only through the oracle and through a candidate level set common to the two
models (for instance all levels `−δe`, `−1 ≤ e ≤ deg q`) — as the reductions of [DSW], which are stated
"for any energy model", do — returns the same answer for both models and is wrong for one of them on
every well-formed strand with satisfiable `φ`.  No complexity assumption is needed for this statement.
(This remark and the padded thermometers of Corollary III.4 are arguments of referee C; they are a few
lines each and have not been read by an independent referee.)
(5) *The dichotomy is in `θ`, not in the temperature.*  For every temperature `T_0 > 0`, rational or
not, the model `M_2` with the quantum `δ := k_B T_0 ln 2` is a temperature-independent integer-level
model whose Boltzmann factor at `T_0` is `2`; so at every temperature there is a model for which the
reduction `#SSEL ≤ PF` fails unless #P ⊆ FP.  Corollary III.3 covers the models whose quantum `δ` makes
`δ/(k_B T)` algebraic.  (6) `M_θ` uses [DSW]'s convention that any `i < j` may pair (the pair inside
`GAC` closes a hairpin with one unpaired base); under a minimum-hairpin convention use blocks `GAAAC`.

---

## III.4 Almost every temperature

**Lemma III.6 (metric) [P; standard].**  The set of real `θ > 0` that do not satisfy (TM) has Lebesgue
measure zero.

*Proof.*  For a non-constant `P ∈ ℤ[X]` let `d(P) ≥ 1` be its degree and `H(P) ≥ 1` the largest absolute
value of its coefficients, and put `ε(P) := exp(−C d(P)² (d(P) + ln H(P)))` for a given `C`.  If
`|P(θ)| ≥ ε(P)` for all non-constant `P`, then (TM) holds for `θ` with the constant `C`: for `P` of
degree at most `d` with coefficients bounded by `H`, `ε(P) ≥ exp(−C d² (d + ln H))`.

*Sublevel sets.*  Let `P` have degree `d ≥ 1`, leading coefficient `a_d ∈ ℤ ∖ {0}` and complex roots
`α_1, …, α_d`, and let `0 < ε ≤ 1`.  If `θ` is real and `|P(θ)| < ε`, then
`Π_i |θ − α_i| = |P(θ)|/|a_d| < ε`, so `|θ − Re α_i| ≤ |θ − α_i| < ε^{1/d}` for some `i`.  Hence
`{θ ∈ ℝ : |P(θ)| < ε}` is covered by `d` intervals of length `2 ε^{1/d}` and has measure at most
`2 d ε^{1/d}`.  For `ε = ε(P)`: `ε^{1/d} = e^{−C d²} H(P)^{−C d}`.

*Counting.*  There are at most `(2H + 1)^{d+1} ≤ (3H)^{d+1}` polynomials with `d(P) = d`, `H(P) = H`.
Let `C ≥ 4` and let `E_C` be the set of real `θ` with `|P(θ)| < ε(P)` for some non-constant `P`.  Then

```
|E_C| ≤ Σ_{d ≥ 1} Σ_{H ≥ 1} (3H)^{d+1} · 2d · e^{−C d²} H^{−C d}
      = Σ_{d ≥ 1} 2d · 3^{d+1} e^{−C d²} · Σ_{H ≥ 1} H^{d + 1 − C d}
      ≤ Σ_{d ≥ 1} 4d · 3^{d+1} e^{−C d}  =  12 q/(1 − q)²   with q := 3 e^{−C} < 1/2,
```

because `d + 1 − C d ≤ 1 − 3d ≤ −2` and `Σ_H H^{−2} < 2`.  So `|E_C| ≤ 144 e^{−C}`.  The sets `E_C`
decrease as `C` increases, and a `θ` that fails (TM) lies in every `E_C`, `C ≥ 4`; the intersection has
measure zero.  ∎

(This is the first step of the metric theory of Mahler's classification; nothing here is new.  For a
`θ` in the full-measure set the constant `C` is not known explicitly.)

**Corollary III.7 (the stacking model with pseudoknots at almost every temperature) [P, given [DSW]
Theorem 32].**  In the setting (H2) — one strand, all structures, base-pair stacking model — let
`θ = e^{1/(k_B T)}` satisfy (TM); this holds for every `T` with `1/(k_B T)` algebraic and for
Lebesgue-almost every `T > 0`.  Then, with the oracles of F3 and all oracle calls at the temperature
`T` for the unmagnified model, on the input strand and on the strand `CCAGG`:
`#SSEL ≤_T PF`, `dMFE ≤_T dPF`, `PF ≤_T dPF`; and approximating `PF(·, T, BPS)` to polynomially many
bits is #P-hard.

*Proof.*  Corollary III.3 in its thermometer form and Lemma III.6 (the map `T ↦ e^{1/(k_B T)}` is a
diffeomorphism of `(0, ∞)` onto `(1, ∞)` and preserves null sets); hardness from Corollary III.4.  For
`dPF`, the value `PF(CCAGG) = 6 + θ` is obtained by binary search on rational thresholds.  ∎

For each such `θ` this is a statement of existence of a reduction: the algorithm has the constant `C`
and rational bounds for `θ` built in, and for a generic `θ` we cannot name `C`.

---

## III.5 Summary of this part

| Boltzmann factor `θ = e^{δ/(k_B T)}` | magnification-free reductions for *every* integer-level model |
|---|---|
| satisfies (TM⁺) — e.g. `δ/(k_B T)` a non-zero algebraic number | **exist**, instance-preserving, one PF call (Corollary III.3) |
| satisfies (TM) — Lebesgue-almost every `θ` | **exist** for models with a thermometer instance (BPM, BPS), with one extra call (Corollaries III.3, III.7) |
| algebraic (including rational, including `1`) | **do not exist** for `#SSEL ≤ PF` unless #P ⊆ FP, nor for `dMFE ≤ dPF` unless P = NP (Theorem III.5) |
| transcendental without (TM) (a null set containing the Liouville numbers) | not treated |
