# MetricChain

Theory and certificate kernels for fixed-sequence articulated chain molecules: certified
conformational energy minimisation, certified partition functions, realizability and geometric
stability.  The theorems marked **[V]** in the theory report — including the soundness theorems
of the three certificate kernels — are machine-checked in Lean 4 + Mathlib; statements marked
**[P]** (paper proof) or **[K]** (cited) are not, and the report says which is which.

Scope: mathematics, statistical physics, general-purpose certified computation and synthetic
evaluation only.

## FINAL RESULTS

*Written on 30 November 2026 as the closing task of the programme.  This one section collects every
finding — positive results, negative results, novelty assessments, limitations, open problems — of
this division (the Theoretical Research Division, Phases I and II) and, as they report them, of every
other division and branch of the repository.  It adds no new result and changes no other file; where
it and a source document disagree, the source document is right.  The section itself was compiled by
one AI session and has had no second reader.*

**Read this first.**

* **Everything in this repository was written by AI sessions.**  "Refereed" or "reviewed" means read
  by another AI session (a subagent, or another division of the programme).  **No human expert has
  read any statement, and nothing has been compared with an experiment.**
* **Nothing here is a statement about a molecule.**  The mathematics is about stated finite models
  and idealised classes; the computations are synthetic or on stated discrete models, apart from
  replays of public simulation data by two other divisions (§7.3).
* Labels: **[V]** machine-checked in Lean 4 with Mathlib (no `sorry`, no `admit`; only the axioms
  `propext`, `Classical.choice`, `Quot.sound`); **[P]** paper proof; **[N]** numerical evidence;
  **[K]** known, cited from the literature; **[C]** conjecture; **[M]** measured by another division.
* **"Not found" is not "new".**  Every novelty statement means: not found in bounded searches by AI
  sessions, mostly at the level of abstracts and search summaries.  Several novelty claims were
  withdrawn during the programme (§3.1, §4).
* Findings of other divisions (§7) are quoted from their own reports at the branch heads listed in
  §9.  Unless a line says otherwise **they were not verified by us**; their long documents were read
  for this section in their summaries only.

### 1. The bottom line

**What the programme produced.**

1. **A machine-checked library of certificate kernels** (this division; §2.1): executable checkers
   with soundness theorems for lower bounds on the minimum energy of a discrete pairwise model, for
   two-sided enclosures of its partition function and for barriers — in versions that hold for
   *every member of a stated class of unknown residuals*.  Final audited state: 94 Lean files,
   50 438 lines, 5155 declarations on the three standard axioms, 729 headline theorems (§8).  The
   rules are classical; what is plausibly new is narrow: the class-robust form and the fact that the
   kernel semantics are machine-checked.
2. **A worst-case theory of how many energy evaluations a certified free energy costs** when the
   energy is known only up to a Lipschitz-type residual (this division; §§2.2–2.3).  On the cube
   class (`u`-Lipschitz log-weights on `{0,1}ⁿ`, target `ln A`, `A = 2^{−n}Σ_x e^{−ψ(x)}`): sampling fixed
   in advance costs `exp(n·a)`, no algorithm beats `exp(n·h)`, and an adaptive algorithm without a hint
   reaches `exp(n·h + O(n^{1/3}(ln n)^{2/3}))` through nested levels whose exponents obey a recursion
   with a sharp `1/k²` law (`a = 0.1109`, `h = 0.0291` at `u = 1`).  Lower bounds and recursions are
   machine-checked; the algorithms are paper proofs that survived repeated adversarial AI review.
   This is **the only candidate of the programme for a mathematics paper**, by this division's own
   assessment.
3. **Phase II (this division; §§2.4–2.5): what observational information is worth to a certified
   free energy.**  Noisy means of arbitrary observables, exact means, laws of blocks and samples
   were each given lower bounds, some sharp; a bridge to multistate estimation (overlap, samples,
   observables of the energy) with one curve governing all of them.
4. **From the other divisions (§7):** certified free-energy brackets for small rotamer models with a
   many-body solvent term and a thirty-review validation record (science); identifiability and
   rigidity theory for ensembles with exact thresholds (ensemble, geometry); NP-hardness of
   multi-strand folding in the nearest-neighbour model and, later, #P-hardness of the multi-strand
   base-pair partition function at every fixed temperature (complexity; the independent challenge);
   an optimal-design theory and an anytime-valid confidence region for multistate free-energy
   estimation (certified MBAR); certified intervals for ensemble averages under an energy envelope
   (certified inference); three rounds of adaptivity suffice on classes with boundedly many hidden
   symmetry classes (adaptive hierarchy); checkable software and evaluation-integrity procedures
   (structural biology, engineering, frontier benchmarking).

**What it did not produce.**

* **Any evidence about a molecule, any demonstrated advantage over established methods, any
  externally confirmed novelty, any human review, any held-out evaluation.**
* **An algorithm that is competitive at a size where it can be run.**  The nested adaptive algorithm
  is worse than plain Monte Carlo up to about `2·10⁴` sites (§3.2).
* **A useful certified capability.**  The recurring conclusion of the divisions is *auditability, not
  accuracy*: the guarantees are two to four orders of magnitude more precise than the models they
  are about; the certified minimum-energy route is 6 to 326 times slower than an uncertified exact
  solver and changed no answer; the certified rare-event line was closed by the research owner on
  29 November 2026 after its registered criterion failed (§7.3).
* **Residual classes that contain measured physics at a useful cost**: the classes for which the
  theory is sharp have, for the one solvent term measured, constants of 12 to 53 kT per site (§5.3).

### 2. Positive findings of this division

Notation for the cube class at slope `u`: `p_u = 1/(1 + e^u)`; `a = KL(p_u‖½)` (non-adaptive exponent);
`ρ₀ = p_u + a/u`; `h = KL(ρ₀‖½) = KL(ρ₀‖p_u)` (adaptive exponent; the Chernoff information of the
reference against the extremal ensemble); at an accuracy `ε₁·n`, `θ_na(ε₁) = min{KL(ρ‖½) : KL(ρ‖p_u) ≤ ε₁}`
and `θ_hint(ε₁) = KL(ρ₀ + ε₁/u‖½)`; both vanish at `ln cosh(u/2)`.  At `u = 1`: `a = 0.110944`,
`h = 0.029139 = 0.262647·a`.

#### 2.1 First phase: certificate theory and machine-checked kernels

All **[V]** unless noted.  The last column is the assessment after an independent referee report and
six literature checks.

| # | result | Lean | novelty assessment |
|---|---|---|---|
| A1 | Contact-set theorem: `x` can be optimal for some admissible residual ⇔ `E₀(x) ≤ E₀(y) + d(y,x)` for all `y` | `robust_minimizer_iff` | known in substance (difference constraints; "possibly optimal") |
| A2 | Sharp-minimum theorem: `x` is optimal for every admissible residual ⇔ `d(x,y) ≤ E₀(y) − E₀(x)` for all `y` | `robust_certified_iff` | known in substance (Polyak 1979; Burke–Ferris 1993; "necessarily optimal") |
| A3 | Query-model theorem with evaluated anchors (McShane envelopes) | `robust_minimizer_with_anchors_iff` | rediscovery (Malherbe–Vayatis 2017, Lemma 8) |
| A4 | Exact robust interval for the minimum and for the partition function; every value in between is attained | `robust_min_interval_exact`, `robust_partition_interval_exact` | known (McShane 1934; Dechter–Meiri–Pearl 1991; optimal recovery) |
| A5 | Witness-size lower bound for certificates whose incumbent is an evaluated anchor | `anchor_card_lower_bound` | rediscovery (Bachoc–Cesari–Gerchinovitz 2021); superseded by G1 |
| A6 | The energy window is the exact limit with global bounds only | `energy_window_exact` | known in spirit; the exactness makes the bottleneck information-theoretic |
| A7 | Local differential envelopes give a global envelope; differential dead-end elimination is sound | `differential_dee_sound` | MinDEE range terms are a special case; general form not found |
| A8 | Goldstein's criterion is the exact dominance margin, gauge invariant, and equals gauge-optimal Desmet | `goldstein_isLeast` | known / folklore (Shekhovtsov); a negative answer to the seeded conjecture (D1) |
| D1 | Dominance transport ("thermal DEE"): pruning changes `ln Z` by at most `ln(1 + e^{−βγ})` | `partition_transport`, `thermal_dee` | inequality folklore; as a certificate rule for partition functions: no match found |
| D2 | Free-energy sandwich with width `β²Σc_i²/8` for a **product** reference; `1/8` optimal; false for dependent references (D14, D25) | `bounded_differences_sandwich` | known (Jensen + McDiarmid; Rio 2013); formalisation new |
| D3 | Partition-function kernel: leaf, branch, thermal prune; enclosure of the real `Z` from interval energy tables | `zverify_sound`, `zverifyTop_sound` | verified checkers exist for model counting; one for deterministic two-sided bounds on a weighted sum with this rule set was not found |
| D4 | Voxel enclosure of continuous Boltzmann integrals, with the volume factor, end to end for pairwise torsion energies | `voxel_boltzmann_bounds`, `certified_torsion_partition`; the Taylor step **[P]** | rigorous voxel-integral bounds inside a provable design algorithm: no match found |
| D5 | Hölder decomposition with temperature rescaling | `partitionFn_holder` | known (weighted mini-bucket) |
| C1 | Hoffman–Wielandt and von Neumann trace inequality | `hoffman_wielandt` | classical (1953); formalisation |
| C2 | Trace-enhanced spectral obstruction to realisability | `rank_psd_trace_obstruction`, `sstress_lower_bound` | known with these constants (Sonthalia et al. 2021) |
| C3 | Cycle-holonomy obstruction; SE(3) translation holonomy with lever arms | `norm_holProd_le_sum` | triangle bound known (Lerman–Shi 2022) |
| C4 | Finite-angle torsion → RMSD: exact coaxial cost, chain rule, envelope for invariant Lipschitz residuals | `coaxial_cost_le_min`, `rigidWithin_torsion_chain`; that SE(3) is such a group **[P]** | closed form classical (planar Procrustes); chained bound without re-superposition is in print in robot motion planning (Schwarzer–Saha–Latombe 2005); as a bound on the Kabsch cost of a torsion move: not found |
| B1 | Outward rounding, rational intervals, certified `exp`, a rational atlas of the circle | `Core/Rounding.lean` | infrastructure; verified interval libraries exist |
| E1 | Master soundness theorems of the three kernels; the residual kernel certifies a bound for **every** residual of an envelope class consistent with interval anchor data and decides whether the class is empty | `verify_sound`, `verifyITop_sound`, `IProblem.consistent_iff_nonempty`, `certified_gap`, `zverifyTop_sound` | no counterpart found (a comparison of statements and an absence in searches, not a proof of novelty) |
| E2 | Exponential separation of the sum rule: `2^m` leaves without it, `2m` with it | `sumFree_exponential`, `sum_rule_separation` | known phenomenon (Basu et al. 2023; Jeroslow 1974); formalised for this kernel |

Added later to the kernels, all **[V]**: transfer to real-valued tables (`verify_sound_real`), second-
and third-order classes (`verify_sound_secondOrder`, `verify_sound_thirdOrder`), linear classes
(`verifyL_sound`), two-sided partition enclosures with elimination, cuts and pruning
(`zverify2Top_sound`, `zprune_sound`, `exp_enclosure`, `sum_boxFinset_elim`), barrier and trap
certificates (`box_cut_barrier`, `box_trap_certificate`).

**The honest reading** (theory report §0.2): the mathematical content of the individual first-phase
statements is elementary, classical or already in print.  What this part contributes is (i) the
envelope *formulation* — a known additive part next to a difference-constraint class; (ii)
temperature-aware dominance and voxel enclosures as *certificate rules*; (iii) finite-angle
torsion-to-RMSD certificates; (iv) a machine-checked certificate algebra and library covering all of it.

#### 2.2 Later phases: certification geometry, query complexity, the cube theory and its extensions

Rows G1–G44 of the theory report §10, one line each.  "ref." = refereed by an internal AI referee;
"sci." = reviewed (usually with replication) by the Scientific Discovery Division.

| # | finding | status | classification |
|---|---|---|---|
| G1 | Certificates are coverings in the slack quasi-metric; point, value and configuration certificates have the same minimal size up to one | [V] | reformulation of a known notion; the slack form with a known part was not found |
| G2 | Conditional envelope; anchored sharp-minimum theorem; worst-case regret | [V] | known (minimal simple temporal network) |
| G3 | Dual lower bounds on certificate size (LP weights, forced points, fooling sets, volume, exponential weights) | [V] | tools known; the use for certificate size: no match found |
| G4 | Product landscapes (finitely many site types fixed as `n` grows): one evaluation suffices iff every site is sharp, otherwise the minimal certificate grows like `exp(n·R*)` | [V] lower bound, [P] upper | no match found; an application of the type covering lemma |
| G5 | Minimal exact certificates contain minimum dominating sets (hardness) | [V] | known for metric search (Hetland 2020) |
| G6 | Best-first search with resource augmentation: at most `\|C\| + 1` evaluations for every cover `C` at shrunk radii | [V] | partially known; the dimension-free metric form not found; with a known part unboundedly worse (D30, D39) |
| G7 | Finite temperature: free-energy certificates are quantizers of the Gibbs ensemble; exact exponent for identical independent sites | [V] + [P] | the exponent formula is a corollary of an example in Merhav (2011); its identification with certificate size and the one-shot converses: no match found |
| G8 | Second-order envelopes: `n(k−1)+1` evaluations on a star give an exact pairwise sandwich | [V] | cut-HDMR known; as a certified class with an exact reduction to the pairwise kernel: no match found; helps only under weak second-order coupling (D32) |
| G9 | Compositional partition kernel: cut and elimination rules, exponential separations from the elementary rules | [V] | a repair of the kernel; variable elimination is classical |
| G10 | Sampled free-energy sandwich (polynomially many random evaluations at extensive accuracy) | [V] | standard concentration |
| G11 | Query complexity of every algorithm: sensitive alternatives must be detected; hedged spot-check; deterministic instance complexity = value-certificate size; a machine-checked exponential gap between deterministic and randomised cost; sharp accuracy threshold on the cube | [V] one-shot bounds; [P] + [K] the rest; ref. R3, R4 | method known (radius of information; fractional block sensitivity); the constants are in print in another role (Suárez–Silbey–Oppenheim 2012); their role for certification was not found |
| G12 | Beyond the cube at finite temperature: generalised dips; a single-letter lower bound that is a game over the vertices of a site's Lipschitz polytope; thresholds for every alphabet | [V] + [P] | tools known; the matrix game, the thresholds and the application not found |
| G13 | Normal form: a known part is the gradient part of an asymmetric envelope | [V] + [P] | a reformulation of a classical correspondence (weightable quasi-metrics) |
| G14 | Dense second-order classes: second-order dips, a covering sandwich, non-combination of stars, a three-legged spider beats the star | [V] + [P] | the `Θ(n²)` law is known (Chierichetti–Dasgupta–Kumar 2020); the rest not found |
| G15 | Second-order classes on the cube have a transition at the Curie–Weiss coupling `βc₂n = 4` (needs an additive known part, D65); torus threshold `Σ_i ln(sinh b_i/b_i)`; one Boltzmann average is uncertifiable on 71–87 % of its range | [V] + [P] | the two-regime picture is known (Holzmüller–Bach 2025); the rest not found (search cut short) |
| G16 | Chain geometry: verified torsion-to-RMSD constants grow like `m^{3/2}`; used directly the RMSD envelope costs `exp(Θ̃(√N))` | [P] | the growth law is a known special case; the consequences for certification not found (thin searches) |
| G17 | Chains as known parts: one evaluation certifies iff every contiguous droplet is sharp; an exponent over stationary processes; a window where the transfer-matrix bound is vacuous | [P] | the criterion at zero field is known (Gray); the rest not found (no literature search in the review) |
| G18 | Without a hint on the cube: plain Monte Carlo attains the non-adaptive exponent `θ_na` and no fixed sample does better | [V] lower bound; [P] + [K]; ref. R5 | the method is known (Mathé–Novak 2007); **the two formulas are in print at the cone instance** (Suárez–Silbey–Oppenheim 2012, found by the science division) |
| G19 | Correlated uncertainty: classes linear in features; pair-distance profiles for chains; certificates of bounded size at extensive accuracy | [V] + [P]; ref. R6 | the linear theory is known (optimal recovery); the distance is a named object; the existence bound is numerically vacuous (`10^{93}`–`10^{2697}`) |
| G20 | **Adaptivity replaces the hint**: the adaptive exponent without a hint equals the hinted exponent `θ_hint`; a two-level layer-cake algorithm and a level recursion with the hinted exponent as fixed point | [V] recursion; [P] algorithm; ref. R7 ("proved with gaps", written into the text); sci. | a certified version with a worst-case exponent, and "adaption recovers the value of a hint exactly", not found (abstracts only) |
| G21 | Every bounded accuracy: the adaptive exponent is `h`, against `a` for fixed samples | [V] + [P]; ref. R8 ("proved"); sci. | prior art from search summaries only |
| G22 | With a field (`p`-biased cube): the right fixed sample is uniform on type classes; the adaptive exponent is that of the hardest *additive* instance, not of the zero residual; a new asymptotic isoperimetric statement | [P]; shift identity [V]; ref. R9 | not a black-box corollary of the fixed-measure theorem (Ahlswede–Zhang) |
| G23 | The shear law `x_na(θ) = e_hint(θ) + θ`; every game function yields a pair to which the convergence theorem applies | [V] | elementary convex analysis; one machine-checked core for two theorems |
| G24 | Chains in the thermodynamic limit: a convex limit shape; certificate sizes converge to its covering number; `116 ≤ liminf`, `limsup ≤ 3 627` | [V] abstract theorems; [P] lattice lemmas; [C] for unrestricted walks; sci. | the set-valued Fekete lemma is in print (Permuter–Weissman) |
| G25 | Mean-field known parts (functions of the type): flat-histogram sampling is optimal among fixed samples up to a polynomial factor; a single-letter theorem; with two phases the extremal perturbations are shells; ferromagnets are never harder than the uniform cube | [V] every-`n` lower bounds; [P]; ref. R10 (two major, fifteen minor findings applied) | tools known; a minimax statement for certified estimates not found (abstracts only) |
| G26 | Rounds of adaptivity: two rounds beat every fixed sample (`≤ 0.624·a` at `u = 1`) and provably do not reach the adaptive exponent (`≥ 0.359·a = 1.37·h`) | [V] the two-round lemma; [P]; sci. | a round hierarchy for normalising constants over a Lipschitz class not found (summaries only) |
| G27 | Slices: for fixed samples, and with a hint, no function-of-type known part has a larger exponent than the uniform cube | [V] core; [P]; [C] for adaptive algorithms on one type class; sci. | the odds-ratio lemma behind it is in print (science division) |
| G28 | Heteropolymer product landscapes: the site function is a Rényi capacity; a fixed sample of `e^{nθ}` points certifies the sphere-packing rate and adaptivity gains exactly `θ` | [V] general inequalities; [P]; sci. (proved after two gaps were closed) | the identities of the channel-coding dictionary are in print |
| G29 | Free knowledge of all `k`-body marginals changes neither exponent of the cube class (`k = o(n/ln n)`) | [P]; not refereed | with the science division (its theorem for the adaptive exponent) |
| G30 | Observable free energies: the exact robust range of a ratio of two macrostate weights (a transport plan with gains); closed forms | [V] certificate half; [P] duality; sci. (stands) | for a separable envelope it is the classical density-ratio class (DeRobertis–Hartigan 1981); the extension not found |
| G31 | A free exact one-body oracle changes no class exponent (compensation lemma); at an instance it helps | the science division's theorems; class statement [V] by that division, files adopted | our first version had two conjectures in their place, one with a wrong formula (D56) |
| G32 | Box (sup-norm) classes around a sampleable known part: the cost of a certified `ln Z` with a hint is `Θ((Z(lo)/Z(r) − 1)/ε + (1 − Z(hi)/Z(r))/ε)` | [V] bounds; [P] | elementary; every ingredient in print; no novelty claimed beyond the placement |
| G33 | Second and third order: a third-order class reduces to a pairwise lower model; exact share criterion by one maximum flow; state-dependent shares | [V] soundness; sci. | one statement of ours was false (completeness on non-product domains) and is corrected |
| G34 | Residuals in a Hilbert ball: certificates through the pairwise kernel | [V] | known mathematics (the hypercircle inequality) |
| G35 | A floor and a variance bound `ln Z` with no exponential bill; the floor as the end of a Rényi family | the science division's; [P] | in print (Hoeffding; Block–Shetty 2026; Kunsch–Novak–Rudolf 2019) |
| G36 | Box classes completed: what a hint buys (545 against 544 evaluations in one example), sandwiches of two sampleable models, ratios | [V] parts; [P] | elementary; the sandwich sampler is classical importance sampling |
| G37 | The anchored expansion at every order: remainder identity, shares of every level; the Hamming ball is necessary for deterministic certificates | [V] identity and allocation | the identity is the science division's; classical (cut-HDMR); no novelty claimed |
| G38 | Barrier and trap certificates on top of the kernels | [V] | format and statements are the science division's; not refereed |
| G39 | A known part with interactions along the chain: the exponents are not those of independent sites, in either direction | [P]; one lower bound [V]; ref. R11; sci. | one synthetic model; prior art not searched systematically |
| G40 | The sub-exponential term: the adaptive cost is between `exp(n·h − O(1))` and `exp(n·h + O(√(n ln n)))` | [P]; ref. R12; sci. | prior art not searched |
| G41 | The rate of the level recursion: the exponent of `k` nested levels is `h + (2π²h²θ_hint″(0) + o(1))/k²`; with a kink the rate is `1/k` | [P] with [V] line lemmas; two referees | a classical slow passage through a saddle-node plus a minimax argument; no novelty claimed for either |
| G42 | The nested algorithm in the structure it uses; **obstructions**: no gain on Euclidean Gauss space; a **false certificate** under unbounded influence; an exponential moment is necessary | [P]; ref.; sci. (three sentences replaced, D70) | Gaussian isoperimetry quoted from memory; prior art not searched |
| G43 | The `1/k²` law at finite `n`: `ln N ≤ n·h + O(n^{1/3}(ln n)^{2/3})`; certified upper bounds for the exponent of `k` levels at every `k` computed (`0.500411·a` at `k = 2` … `0.262652·a` at `k = 400`, `u = 1`); `n·θ_hint(g) + O((ln n)²)` at an accuracy `g·n` | [P]; interval arithmetic outside Lean; three internal referees; the outside review was published incomplete and resolved in Phase II (§2.4) | internal to this model; not searched |
| G44 | Tail functions beyond the uniform cube by induction over the sites; no Harper theorem for the biased cube in the concentration regime | [P], **unrefereed**; [C] (Conjecture I6) | the methods are classical (Harper; Bollobás–Leader; Marton; Yu) |

#### 2.3 The strongest contribution: the adaptive query complexity of a certified partition function

For `A(ψ) = 2^{−n}Σ_x e^{−ψ(x)}`, `ψ` any `u`-Lipschitz function on the `n`-cube, and randomised algorithms
that return a bracket of ratio `e^ε` with probability `1 − δ` from evaluations of `ψ`:

1. sampling fixed in advance costs `exp(n·a + o(n))` (Theorems 11.44, 11.45) — the lower bound **[V]**
   (`nonadaptive_expected_queries_ge`, `cube_nonadaptive_bound`), that plain Monte Carlo attains it **[P]**;
2. no algorithm, adaptive or hinted, beats `exp(n·h)` (Theorem 11.25) — **[V]**
   (`proofs/Frontiers/QueryLowerBound.lean`);
3. an adaptive algorithm without a hint reaches `exp(n·h + o(n))` by nested levels (Theorems
   11.52–11.58) — **[P]**, recursion **[V]**;
4. `k²(τ_k − h) → 2π²h²θ_hint″(0)` for the exponent `τ_k` of `k` levels (Theorem 11.53b) — **[P]**;
5. at finite `n`, `ln N ≤ n·h + O(n^{1/3}(ln n)^{2/3})` (Theorem 11.58e) — **[P]**.

The gain from adaptivity is exact (`h/a ≈ ¼` at small slopes).  Evidence for originality: two prior-art
sweeps found no statement of these exponents.  Evidence against: every ingredient is classical
(isoperimetry, Chernoff bounds, hidden-set lower bounds, splitting), and the literature was read by
AI, mostly at abstract level — a specialist in information-based complexity may know the exponents
as folklore.  Further ranked contributions (consolidation report): B2 the kernels of §2.1; B3 share
certificates, sandwiches and the envelope sampler (the lemmas under the science division's certified
free energies — a component, not a standalone result); B4 the abstract level theorem and its boundary
(G22, G26, G28, G39, G42); B5 tail functions by induction (G44, unrefereed).

#### 2.4 Phase II: what observational information is worth

All for the cube class; `L = ⌈2τ^{−2} ln(4M/η)⌉`; `h̄(λ) = KL(ρ₀ − λ/u‖½) − λ`.

| statement | content | status |
|---|---|---|
| S1 and S2 of the directive | **both correct** (as rendered in the directive; the original texts were not available) | see Theorems A, B |
| Theorem A | means of `M` arbitrary bounded observables, each to an adversarial tolerance `τ`, weaken both lower bounds by at most the factor `L` (of order `τ^{−2} ln M`); both exponents unchanged while `ln(1/τ) = o(n)` and `ln ln M = o(n)` | [P], refereed (one constant repaired); cores [V] |
| Theorem A′ | exponentially precise means, tolerance `e^{−γn}`: the adaptive exponent is at least `h̄(2γ)` for every `γ < a/2` and at most `(1 − γ/ln 2)·h`; **the gap is open** | [P]; mean-zero identity [V]; a second referee (correct for `δ ≤ ½`) |
| Theorem A″ | the flat mixture on any vertex-transitive space; with a product reference a positive but smaller exponent (49 % and 22 % of the class exponent in two cases) | [P], refereed; identity [V] |
| Proposition 2.7 | absorption: for any known `κ`-Lipschitz energy the exponent lies between those of the slopes `u − κ` and `u + κ` — interacting or not; not sharp | [P], read by the referee |
| Theorems B, B′ | exact means by their joint Walsh spectrum (the subgroup bound is tight up to a factor 2); marginals of order `αn`: `h̄(h₂(α)) ≤ θ(α) ≤ (1 − α)h` | [P], refereed; cores [V] |
| Theorem C | the law of a block of `θn` sites gives **exactly** `(1 − θ)h` and `(1 − θ)a`; neither hypothesis of Theorem A can be dropped | [P], refereed |
| Proposition C′ | with all observables a bounded number of evaluations suffices; one exact point probability makes the problem trivial (the science division's observation); deterministic algorithms need `τ·2ⁿ` | [P], refereed |
| Lemma 5.1 | attenuated bias: thermal noise attenuates a test of order `j` by `tanh(u/2)^j`; one quantity decides hiding | [P], read by the referee |
| Theorem E | `m = e^{νn}` samples of the ensemble: at least `exp(n[h̄(ν) − ν] − o(n))` evaluations for `ν < ν*` (`ν* = 0.4024·h` at `u = 1`) | [P], refereed; simulated only far from the asymptotic regime |
| Lean | `proofs/Frontiers/ObservationInvariance.lean`, 41 declarations, incl. `chebyshev_iid_mean` (the probabilistic core of plain Monte Carlo) | [V] |
| R29 | the outside review of Theorem 11.58e resolved: finding F2 applied, F1 resolved; the 400-level run behind the certified exponents **verified in full** (1 841 962 stored lines) after two limitations of our own checker were worked around (§3.4) | [N], exact rational checks |

Sharp in Phase II: means with error bars in the sub-exponential regime (worth nothing); the law of a
block (exactly `(1 − θ)h`); all observables (bounded cost); a histogram with polynomially many bins
(nothing).  Two-sided with a gap: exponential precision; exact marginals of linear order; samples.

#### 2.5 Phase II, the bridge note (relations with multistate free-energy estimation) — **unrefereed**

| statement | content | status |
|---|---|---|
| Theorem F | every ensemble of the class overlaps the reference: `E_π min(w/A, s) ≥ min(½, s·(V(n, r_s) + 1)/2ⁿ)`; at `s = 1`, `1 − TV(π, μ_w) ≥ e^{−nh − O(log n)}`, attained by the cone; the largest two-state effective resistance over the class has exponent `h` | [P] from Lemma 11.43(b); dichotomy [V] |
| Corollary F1 | **samples substitute for adaptivity**: with `e^{ν₁n}` samples, `e^{(θ_na(ν₁) + o(1))n}` *non-adaptive* evaluations give `ln A` to bounded accuracy on the whole class (`a` at `ν₁ = 0`, `h` at `ν₁ = h`); explicit constants at every `n`; it does not beat `h` | [P]; `bridge_identity` [V]; simulated |
| Proposition F2 | one approximate sample of the ensemble costs at least `e^{n(h − o(1))}` evaluations: the exponential cost of the problem is the cost of sampling | [P] |
| Proposition F3 | a change of `ln A` cannot be hidden from samples | [V] `tv_ge_of_agree_off` |
| Theorem J | means of functions of the *energy* at tolerance `e^{−γn}`: exponent between `θ_hint(γ)` and `min(h, θ_na(γ))`; bounded cost beyond `γ* = ln cosh(u/2)` — an exact threshold | [P]; arithmetic [V] |
| for the MBAR division | its allocation theorem confirmed numerically on small instances; **a counterexample**: with correlated samples of unequal correlation times the variance of MBAR on raw samples is not convex in the allocation (simulated), the weighted estimator restores convexity; two conductance inequalities; a ladder with `L` rungs has a variance exponent of order `1/L` from both sides | [N], [P] |
| the two oracle models | **not equivalent, in either direction** (two counterexamples); what coincides is one curve — `θ_na` governs the accuracy rate, the number of samples and the precision of energy observables; its balanced point `h` governs adaptive evaluation, the overlap, and the price of one sample | [P] |

Lean: `proofs/Frontiers/BridgeOverlap.lean`, 12 declarations.  **Not ours**: the dual form of the MBAR
division's variance and its reading as optimal design, which we derived and sent as a proposal, had
been found by that division an hour earlier (§4.3).

### 3. Negative findings of this division

#### 3.1 What turned out false, weaker or already known (`docs/DEAD_ENDS.md`, D1–D72)

Every entry is recorded there with its counterexample or correction.  By theme:

* **Certificate theory and kernels.**  D1: dual reparameterisation cannot improve single-site
  (Goldstein-type) dead-end elimination on pairwise models — the seeded conjecture is false **[V]**.
  D2: "a margin above `hi − lo` is the tight criterion for a residual with global bounds" was ill-posed
  as first stated.  D3: differential envelopes must be transitively closed.  D6: the leaf rule with
  per-orientation pair bounds was too weak.  D7: plain `decide` cannot run the kernel.  D13: the audit
  script detected errors by substring and lost an exit code.  D15: kernel soundness theorems were
  vacuous on bad inputs (repaired: the top-level kernels check their own side conditions).  D16: an
  "SE(3)-invariant residual" had been formalised as E(3)-invariance.  D17: "two semirings, one
  certificate algebra — the same rules" was overstated.  D18: the voxel pipeline assumed its key
  hypothesis.  D19, D20, D23: what the first repairs still got wrong, and sentences withdrawn after
  the first referee report.  D22, D33: the partition kernel had no sub-exponential exact certificates
  on chains (repaired by cut and elimination rules), and its exponential separation is narrower than
  first described.
* **Geometry and spectral bounds.**  D4: a compression argument for the rank-constrained spectral
  bound is false.  D5: the classical-MDS strain bound is not within a constant of the optimal
  s-stress.  D9: coaxial alignment is not the optimal superposition.  D10: the reduced-inertia chain
  bound is not tight for random errors.  D12: "the trace-enhanced spectral bound is new" and "it is
  tight on vertex-transitive inputs" were both wrong.  D42: the verified per-torsion constants do not
  make long chains certifiable in weighted-Hamming format.
* **Free energies with dependent references.**  D8: the extremal residual for bounded differences is
  additive for the moment generating function, not for tails.  D14: the bounded-difference sandwich
  fails for a pairwise or tree-structured reference **[V]**.  D25, D41: for dependent references the
  worst residual, and the worst-case Jensen gap, are not attained by additive residuals.  D27: the
  Bobkov–Götze equivalence does not hold at a fixed inverse temperature.
* **Novelty claims withdrawn.**  D11, D12, D24: the "certification geometry" is polytrope and tropical
  geometry and Lipschitz extension; realisability and torsion-to-RMSD bounds are classical, and loose
  (a bound of `19.6` against an actual `2.0`).
* **Certification geometry and search.**  D21: "any ε-certificate must evaluate every state of the
  energy shell" is false for configuration certificates.  D26, D30, D39: best-first search is not
  within one evaluation of the smallest certificate without radius augmentation, and with a known
  part not within a constant factor, even on the line.  D28: point evaluations under a first-order
  envelope are a paradigm with an exponential price.  D31: the exponent of the product-landscape
  theorem is not obtained with Boltzmann weights site by site.  D32, D40: second-order envelopes are
  not "the way out" (the remainder is quadratic in the distance); three hopes for dense second-order
  classes are false.  D65: second-order classes below the Curie–Weiss coupling cost polynomially many
  evaluations only if the known part is additive.
* **Scope of the exponent theorems.**  D29, D35: the finite-temperature exponent and the soft-gap
  bound fail for exponentially small accuracies.  D34, D38: single dips are not the extremal
  perturbations on every instance at finite temperature, nor on product landscapes with three or
  more states.  D36: the unhedged spot-check does not determine the randomised complexity.  D37:
  statements of scope that were too wide ("the best algorithm", "the cube class").
* **The cube theory without a hint and its extensions.**  D43, D44: sentences and numbers of the first
  versions that said more than was proved.  D45: five wrong accountings and a gap in the first
  adaptive algorithm, and lower bounds that were not there.  D46: a sketch for bounded accuracy that
  was wrong in its mechanism.  D47: with a field, four natural guesses about what carries over are
  false.  D48: limit shapes — a wrong norm, a plan that cannot work, a mis-stated rate.  D49: mean-field
  known parts — four guesses fail with two phases, one about antiferromagnets.  D50: rounds — the
  expected mechanism is not the one that works.  D51: a workstream that produced nothing, and six
  wrong turns.  D52: six two-letter intuitions fail for more letters.  D53: a statement made at one
  slope and stated for all; an "upper end" that was a lower bound.  D54: four wrong first guesses
  about ratios of macrostates and local data with a field.  D61: three nested levels with servers
  chosen at the flat fibre give no certified gain — a design tuned on the benign instance.  D63, D64:
  a heuristic that counted the wrong levels; lines of a majorant cannot be propagated one by one.
  D68: what two referees removed from the finite-`n` theorem (a constant read off a table; an
  induction that fails from ten levels on).  D69: a "Harper theorem for the biased cube" is false; a
  one-variable recursion is valid and useless.
* **Found by another division's reviews in sections our own checks had passed.**  D55: a bound "in
  every run" that held on the good event only; a headline for three exponents with a proof for two;
  a duality step tested only where it was true; classical objects under new names.  D56: two
  conjectures that the science division settled within hours (one a formula that over-counts), and
  a "certificate" that is not one.  D58: a two-sided bound that was one-sided near the floor; a hint
  credited with what it does not do; a section written before the literature was read.  D59: a
  headline true only at the one slope computed; completeness of shares needs a product domain.  D60:
  a sketch stated as a theorem for randomised algorithms; a "necessary order" inherited from a
  sufficient count.  D62: a hypothesis lost on adoption; numbers quoted from a draft.  D70: three
  sentences of the nesting section ("a hub is not a counterexample", "on a chain the nesting is valid
  without cutting", "the run closes below the spike").
* **Process failures.**  D57: a mutation "caught" for the wrong reason; a condition vacuous at the
  sizes tested.  D66: an agent that only thought; a synthesis that said "corrected" before the
  corrections had landed.  D67: the assumption audit audited — two tags "needed only by the proof"
  that are needed by the statements.
* **Phase II, observation oracles (D71).**  The flat mixture with a field was misjudged twice — first
  "about three quarters of the exponent" (a wrong count), then "void at the exponential scale" (an
  extrapolation from `n ≤ 160`, with reciprocal weights in a script); the truth is 49 % and 22 % in
  the two cases computed.  Exact answers by Carathéodory hide nothing.  Wells give a lower bound for
  deterministic algorithms only.  Sums of narrow dips are not admissible, and averages of dips are
  useless against samples.  No partition closes the gap between `h̄(2γ)` and `(1 − γ/ln 2)·h`.
* **Phase II, the bridge note (D72).**  Lower bounds of the sample model do not transfer to the
  evaluation model, nor conversely.  The first proof for observables of the energy (a second dip at a
  random centre) needed a side condition; the antipodal dip removes it.  A conductance bound without
  the total weight is false off the simplex.  The cap `½` of Theorem F is needed at small slopes.  The
  correlated-sample counterexample was not stated at 2.9 standard errors (240 replicates), only after
  1 000.  A result was announced that was not ours (§4.3).  Not obtained: a lower bound with samples
  above `0.40·h`; an algorithm with energy observables that reaches `θ_hint(γ)`; a common model with the
  base measure and the energy both partly unknown.

#### 3.2 Unfavourable comparisons and guarantees that are vacuous as costs

* **The nested adaptive algorithm is not competitive at any size at which it has been run.**  The
  schedule of Theorem 11.58a costs more than the non-adaptive bound up to `n ≈ 2·10⁴` at `u = 1`; the
  finite-`n` theorem beats the non-adaptive cost only where it certifies about `e^{890}` evaluations
  (the science division's reading); the constants of its proof are 47–50 `ln n` per level against one
  to two and a half measured; by the engineering division's exact recursion a fifth level keeps at
  most a quarter of its asymptotic gain at `n ≤ 16 000`, and at `n = 1000` no level beyond the second
  gains anything.
* **Where nesting cannot work.**  On Euclidean Gauss space nesting over a fixed split gains nothing;
  with an influence that is not certified the algorithm returns **false certificates** (reproduced in
  120 of 120 runs); on band models it needs conditioning and then pays only beyond roughly a hundred
  sites (the science division's estimate).
* **Vacuous as cost guarantees** (assumption audit §5): polynomially many evaluations for second-order
  classes below the Curie–Weiss coupling (about `n⁵ε⁻²`); the any-reference width of the sandwich once
  `βΣc_i > 8`; optimality of stratified samples "up to a polynomial factor" (the factor exceeds the
  cost for `n ≤ 50` on the cube); the asymptotic isoperimetry behind the field and two-letter results
  (error terms below the exponent only from `n ≈ 10¹¹` to `5·10¹⁴` on); cost bounds for profile
  certificates (`10^{93}`–`10^{2697}`); voxel enclosures in dimension `d` (cost like `d^{d/2}`); the abstract
  nesting theorem with a tail function that is valid but not sharp; the rate theorem (asymptotic in `k`).
* **Kernels.**  A Lean theorem about a Lean function does not verify a production checker; the
  verified kernel as written is exponential in the length of an elimination chain and not executable
  at realistic size (engineering division; a proved-equal memoised version is).  A certified
  alternative exists (pseudo-Boolean proof logging with a verified checker) and was not compared.

#### 3.3 Counterexamples found by the two assumption audits (`docs/ASSUMPTION_AUDIT.md`)

Two independent audits classified every assumption of 156 statements; 61 corrections were applied.
**One error of substance**: Theorem 11.33(a) had lost the hypothesis "the known part is additive" on
adoption; without it the statement is false (code landscapes built on Gilbert–Varshamov codes are
exponential at every coupling; ferromagnetic blocks give `exp(Θ(n^{1/3}))`).  Also found: every site
non-sharp and yet `n + 1` evaluations suffice (against the summary "one evaluation or exponentially
many", not against the theorem); the product width of the sandwich is violated for every positive
correlation; with a biased measure Hamming balls are not extremal for the tail functional (ratio up
to `2.08` on the 4-cube); the ratio duality overestimates without the triangle inequality (`10` against
`2`); a class-correct procedure that costs `n + 3` on every cone contradicts the sentence "no procedure
correct on a first-order class can be cheap on any of its subclasses".  47 overstatements, almost all
in summaries and almost none in theorems; **no machine-checked statement was found false**; 264 quoted
numbers were recomputed and agree, apart from two.

#### 3.4 Defects found in our own verification chain

* **The last line of a script is not evidence.**  Of ten gross mutations that break the certificate
  of the finite-`n` theorem, nine still ended with the script's own "ALL CHECKS PASS"; the independent
  exact checker rejected all ten.
* **Our independent checker did not verify the 400-level run as it stood**: its test for the cap line
  failed at many levels, and its search for the parent of a line tried too few candidates.  The cause
  was in the checker, not in the certificate.  With a refinement loop and sixty candidate parents —
  changes made in memory, with the checker's own acceptance criteria — the run is verified in full
  (400 of 400 levels; 1 841 962 stored lines, 1 841 868 with a proved rational pair, 94 cap lines by
  exact domination).  **The wrapper has had no second reader.**
* The Phase II referees found two wrong numerical claims of ours (D71) and one false corner of a
  statement (`δ > ½`); the harness found a false inequality on its first run and a mutation that the
  first test instances did not catch (D72).

### 4. Novelty: what is known, what was not found, what is not ours

#### 4.1 Known, rediscovered or withdrawn

* **First phase**: A1–A5 are the standard theory of difference constraints, Lipschitz extension and
  optimal recovery (A3 and A5 are rediscoveries of published statements); A8, D2, D5, C1, C2, C3, E2
  are known results; the "certification geometry" was withdrawn as a novelty (D11, D12, D24).
* **Later phases**: G2, G5, G10, G34 are known; G13 is a reformulation of a classical correspondence;
  the non-adaptive exponent formulas are **in print at the cone instance** (the "freezing" formulas of
  the Jarzynski estimator in a random energy model, Suárez–Silbey–Oppenheim 2012), as are the constant
  `n·ln cosh(βc/2)`, the odds-ratio lemma and the identities of the channel-coding dictionary; the
  cost table of certified reweighting is Block and Shetty (2026) with Hoeffding's bracket; Theorem I3
  of workstream I is Marton's coupling; the set-valued Fekete lemma is in print; the lever-arm growth
  is a known special case; the box-class results are elementary with every ingredient in print.
* **Phase II**: the overlap of two states and its Chernoff rate; the trade-off curve of two error
  exponents (Hoeffding, Blahut); `c`-optimal design; hidden-cell lower bounds for log-concave
  normalising constants (Ge–Lee–Lu 2020); partition functions from sampling oracles with an
  adaptive / non-adaptive distinction (Kolmogorov 2018; Harris–Kolmogorov).

#### 4.2 Not found in the searches made — the candidates, with the evidence on both sides

* **The cube theory** (§2.3): "adaptive = hinted" with exact exponents and a matching algorithm
  without log-concavity; the two-round separation; the `1/k²` law and the finite-`n` bound (internal to
  the model; not searched).  Two sweeps (ours and the science division's) found no statement of the
  exponents; the one cost table found in print concerns another oracle model.
* **The kernels**: one certificate for a whole class of residuals with machine-checked semantics (the
  science division's classification: "plausibly new, narrow"); thermal dominance and voxel enclosures
  as certificate rules; the chained torsion bound on the Kabsch cost.  No published proof logging for
  cost-function-network or MAP solvers was found by the Frontier Benchmarking division.
* **Certification geometry and classes**: the exponent on product landscapes (G4); certificate size
  as a quantizer exponent (G7); the matrix game over a site's Lipschitz polytope (G12); the covering
  sandwich and the spider for dense second-order classes (G14); the Curie–Weiss transition and the
  torus threshold (G15); the extension of the density-ratio closed form to envelopes with the triangle
  inequality (G30); round hierarchies for normalising constants over a Lipschitz class (G26).
* **Phase II**: an observation or statistical-query oracle added to evaluations for normalising
  constants; the statements of Theorems A, C, E; the overlap bound for a whole Lipschitz class
  (Theorem F); the trade-off curve read as samples against evaluations, or as precision of energy
  observables against evaluations; the failure of convexity of the allocation problem for correlated
  samples (found independently by the MBAR division).
* **Against all of these**: every ingredient is classical (isoperimetry, Chernoff and Hoeffding
  bounds, the method of types, hidden-set lower bounds, splitting, translation averaging, random
  linear codes, the birthday bound).  The literature was read by AI sessions, mostly at the level of
  abstracts, introductions and search summaries; several primary sources could not be opened.  A
  specialist in information-based complexity, rare-event simulation or optimal recovery may know the
  statements as folklore or regard them as exercises.

#### 4.3 Not ours

* The dual form of the MBAR division's variance and its reading as optimal design: derived by us from
  its handoff and sent as a proposal, **found by that division an hour earlier**, with machine-checked
  duality and a wider literature search (Gill, Vardi and Wellner posed the design question in 1988).
* The statement that pairs with Theorem F (the largest relative entropy over the class is `n·a`): the
  adaptive-hierarchy division's.
* In the Phase II theorems: that exact marginals of order `o(n)` change no exponent, that one exact
  point probability makes the problem trivial, and invariance under Walsh correlations of every order
  at sub-exponential tolerance are the science division's.
* In Phase I: the theorems of G31 and G35, the identity of G37, the format of G38, the state-dependent
  shares of G33 and the machine-checked rate `O(1/k)` (`RateFull.lean`) are the science division's; the
  certified free energies that run on our share lemmas are its result, not ours.

### 5. Limitations

#### 5.1 Of the mathematics (theory report §8; assumption audit §4)

* **Certification, not solution**; finite configuration spaces; solvers are untrusted and not
  provided.  **Envelope constants are inputs**: slopes, floors, variances and per-pair constants are
  certified by nothing in this repository for a concrete residual.
* **The exponent theorems are half formal**: lower bounds, recursions and kernels are [V]; every
  algorithmic upper bound is a paper proof (machine-checked are only elementary cores: Chebyshev's
  inequality for plain Monte Carlo and two identities of the Phase II upper bounds).
* **It is mathematics about an idealised class**: a product of binary sites with a uniform measure,
  one Hamming slope, exact evaluations, the worst case over the class, `(ε, δ)`-correctness.  Beyond
  the uniform cube the statements are exponents only, or bounds: with a field, mean-field known
  parts, several letters and site types, one chain model.  Nothing with a field or a chain has been
  run end to end.
* **Evaluations are counted, not computation**; a hint, free computation, exact samples and certified
  a-priori constants are assumed where stated.  Noisy evaluations and average-case correctness are
  not treated.
* **What the exponents rest on** (the ten assumptions that matter most): the class of ignorance
  itself — the exponential price is the price of this class; independent sites and a product
  reference; additivity of the envelope over independent parts (the whole gain of nesting); a
  certified bound on the influence between blocks (its failure gives false certificates, not a
  higher cost); the accuracy scale; symmetry with few orbits; two letters; site types fixed as `n`
  grows; smoothness of the non-adaptive exponent at its fixed point for the `1/k²` law.
* **Narrow answers**: for observable free energies only the range is known, not the number of
  evaluations; the box class presupposes a known part whose Gibbs measure can be sampled exactly;
  local averaged data are treated as exact marginals; second-order envelopes are an interface
  without an instance; the route from chain geometry to certificates does not scale as built; the
  profile format answers a narrower question than was asked.
* **Phase II**: every statement is for the cube class; the exponent at exponential precision, the
  cost with samples, and the cost with observables of the energy are known only between bounds that
  are far apart (§6).

#### 5.2 Of the verification

* **No human review of anything.**  Internal referees are AI sessions, and they found errors in
  sections that earlier AI checks had passed (§3.1).
* **The audit** (`bash scripts/audit_all.sh`) last passed on 28 November 2026 on the code of commit
  `e074b14`; later commits change documents and stored outputs only.  This section changes the README
  only: the document-reference check was repeated for it, the full audit was not.
* **Unrefereed**: the bridge note (Theorems F, J, Corollary F1); G29, G38, G44; Proposition 11.113a;
  the wrapper of the checker (§3.4); the positive facts found by the assumption audits.  Parts
  (b)–(d) of Theorem 11.58e have had no reader outside this division; "strictly better from the third
  level on" is a floating-point statement.  Theorem E was simulated only at two samples on cubes of
  13 to 15 sites.  The original texts of S1 and S2 were not available.
* **Certified numerics are outside Lean**: the interval arithmetic behind the certified exponents and
  the eigenvalue enclosures.
* **Resources**: this session could not monitor its expenditure; the work was bounded by construction.

#### 5.3 Of the applicability

* **The cheap classes do not contain the physics measured so far**: for an implicit-solvent term on
  fixed synthetic peptides the science division measured class constants of 12 to 53 kT per site,
  at which the worst-case classes are vacuous.
* **The chain of trust is not closed**: a Lean theorem about a Lean function does not verify a
  production checker; the step from a real energy function to the checked integers is proved only
  given entrywise lower bounds; no evaluator's rounding is verified.
* **The expected value is auditability, not accuracy**: published evidence (read at abstract level)
  says an exact optimum improves side-chain accuracy by less than a tenth of a per cent over a
  heuristic one.
* **No claim of practical performance**: all experiments are synthetic and small.

### 6. Open problems and recommended next actions

**Open mathematical problems, by consequence.**

1. **The exponent at exponential precision** (Phase II): between `h̄(2γ)` (zero from `γ = a/2` on) and
   `(1 − γ/ln 2)·h`.  Equivalent: the least size of a set with attenuated bias `τ`.  This is where a law
   relating precision, noise and computation would be, if there is one.
2. **Samples**: the lower bound is about `0.40·h`; no algorithm below `e^{nh}` is known.  A model in which
   both the base measure and the energy are partly unknown is where this programme and multistate
   estimation meet; it was named and not built.
3. **Observables of the energy**: the threshold `ln cosh(u/2)` is exact; below it the exponent is between
   `θ_hint(γ)` and `min(h, θ_na(γ))` (conjecture: the lower one).
4. **Is `n·h + Θ(n^{1/3})` the true second-order cost**, or an artefact of block nesting?  For all
   algorithms nothing is known between `n·h − O(1)` and the upper bound.
5. **Conjecture I6**: a closed-form growth bound with polynomial precision on every finite product
   space (tail functions for heterogeneous sites).
6. **Is "adaptive = hinted" true for a known part with no product structure?**  Smallest case: the
   antiferromagnetic Curie–Weiss part without a field.  And a bounded-accuracy adaptive upper bound
   beyond the uniform cube.
7. **Do three rounds of adaptivity reach `h` on the general class?**  (Two do not; the hierarchy
   division proved three suffice with boundedly many hidden symmetry classes, §7.2.)
8. **Certified class constants for one real residual model**; a certified third-order remainder for
   many weak pair terms on a correlated reference.
9. Further questions in the theory report §12 (fourteen items: complexity of the exact criteria,
   dependent references, proof complexity of the extended kernels, probabilistic certificates,
   envelopes for chains, and others) and in the assumption audit §8.

**Recommended next actions** (consolidation report §E; Phase II final report §7).

* **E1. An external human review of the adaptive-complexity theorem, and a manuscript** — still the
  action with the largest expected value.  A reader who knows information-based complexity or
  rare-event simulation must read the level theorem (about fifteen pages) and place the result
  against the literature.  A Phase II manuscript exists (`docs/phase2/MANUSCRIPT.md`).
* **E2. One end-to-end certified enclosure of `ln Z` for one small fixed-sequence model with the chain
  of trust closed** — every hypothesis (rounding of the energies, pruning, elimination, the final
  enclosure) checked by an independent exact program.  Its value would be auditability.
* **E3. Only if the theory line is continued**: prove or refute Conjecture I6.
* **Not recommended**: more levels, more exponents, more Lean for the algorithmic upper bounds,
  realisability and RMSD bounds, nesting on Gauss space, or anything that presents an exponent as a
  cost prediction for a molecule.
* **Publication readiness**: the cube theory is the only candidate for a mathematics paper and needs
  E1; a kernel paper would need a measured comparison with pseudo-Boolean proof logging and one
  worked instance with certified class constants; the two-round theorem is a short note conditional
  on the cube theory; nothing else is standalone.

### 7. Findings of the other divisions and branches — as they report them

Quoted or condensed from each division's own consolidation or final report.  **Not verified by this
division unless a line says so.**  "Reviewed" means by AI sessions.  None of the divisions reports
any evidence about a molecule.

#### 7.1 Phase I (the eight-division programme; state of the consolidated archive of 27 November 2026)

**Computational Research Division (engineering)** — `research/ubuntu-engineering`.  *"This division
proves nothing."*
* Positive: independent replication of this division's machine-checked audit at four heads, with no
  divergence, and of every published number it was asked to reproduce; a finite-size, adversarial
  evaluation of the nested adaptive algorithm in which no claim of the theorem broke; independent
  checkers and adversarial tests of the certificate software, ending with the verified kernel
  *executed* on six stored certificates of the structural-biology division (through a memoised twin
  proved equal to it, its one Lean theorem); one soundness defect found in a non-default setting of
  the partition-function checker; 25 ledgered cloud jobs for about $24.
* Negative: deep nesting does not pay at the sizes computed; a worst-case search by differential
  evolution is not a method of proof (over three rounds 81 of 108 cells kept rising); four of its own
  published statements were wrong; several pre-registered predictions failed; certificates cost more
  than solving (15 % of the time search, 85 % assembling and checking; unreviewed); the verified
  kernel as written is not executable at realistic size.  Rows collected after the halt
  (unrefereed): at `n = 32 000, 64 000, 128 000` the best certified bounds found are `1.60`, `1.43`, `1.40`
  times the lower bound for every algorithm, from searches that ran into their time limits; one cell
  has no result.
* Novelty: none claimed.

**Scientific Discovery, Translation & Independent Validation Division** — `research/scientific-translation`.
* Positive: (B1) certified two-sided free-energy brackets for a force field with a many-body
  (generalized-Born) solvent term, `10⁻²`–`10⁻⁴` nats wide at up to `5·10¹⁷` states, with a file format
  and a checker (paper proofs with floating-point allowances; parts unrefereed); (B2) theorems on
  what averaged and thermodynamic data are worth to a certified computation — marginals of bounded
  order change no exponent (short cores [V]); (B3) measurements of what the programme's objects cost
  on a real force field; (B4) **the validation record: thirty reviews with replication** — no headline
  theorem of this division was found false, and its central cost result was re-derived from scratch
  with identical constants; (B5) a closed-form robust range for free-energy differences between
  monotone macrostates ([V]; "two lines from Holley's inequality").
* Negative: *"The guarantees are two to four orders of magnitude more precise than the model they
  are about"* — the rigid-rotamer discretisation alone moves a free energy by 0.6 to 3.2 nats per
  torsion in its own measurement; by analysis alone the constants of the solvent term can be bounded
  only with a loss of a factor 33 to 1 400; no bound that ignores the signs of the charges can certify
  a compact charged ensemble; in the worst case local data are worth nothing; certifying barriers on
  chains meets a PSPACE obstruction; about a dozen linked corrections of its own statements.
* Novelty: *"Originality is narrow."*  Rediscoveries: the cost table of certified reweighting
  (Block–Shetty 2026; Hoeffding 1963), necessary optimality under interval costs, the rigid-rotamer
  finding, cell free energies.  The claims it thinks may survive a hostile expert: the certified tail
  of the solvent term and the "what data are worth" theorems — both "not found" in bounded searches.

**Ensemble Identifiability and Certified Inference Division** — `research/ensemble-identifiability`.
* Positive: (B1) finite ensembles on a torus from multilinear trigonometric means — exact thresholds
  (two states; five, not six, on the 3-torus; `K ≤ 2^r − r − 1` generically; a certificate that is not a
  sum of squares); (B2) ensembles of frameworks from the laws of their edge lengths, with a sharp
  quantitative Rényi–Heppes theorem; (B3) certified partial identification under realistic
  observation models (unknown gains and offsets, incomplete conformer libraries, refinement of the
  pool), each with a checkable certificate; (B4) an exact criterion for a finite-temperature union
  bound; five Lean modules with 26 headline statements.
* Negative: *the framework is known mathematics* (the determinacy theorem of di Dio and Schmüdgen,
  derived before it was found).  **With realistic data no ensemble is identified**: a verdict does not
  survive a refinement of the conformer pool, results on distance distributions have no stability
  modulus, and the identifiability radius is NP-hard.  The defensible product is certified intervals,
  and whether they are narrow enough to be informative is untested.  Nothing touched a measurement.
* Novelty: three groups (B1, B2, B4) "may be original, each narrowly"; the most useful output (B3) is
  elementary convex analysis.

**Geometric Inference, Rigidity and Inverse Problems Division** — `research/geometric-inference`.
* Positive: (B1) second-moment rigidity of ensembles — an ensemble of `K` states is determined among
  all ensembles exactly when a conic condition holds; for generic chains from `⌈(9K² + K + 8)/4⌉` points
  on (12, 23, 39 for two, three, four states); recovery by linear algebra with a rank certificate;
  (B2) below that threshold, identifiability from 10, 16, 30 points by a quartic certificate; (B3)
  for single conformations from sequence-local distances, a global `n²` stability law with matching
  lower bounds; core lemmas [V]; thresholds are exact computations.
* Negative: **the quantitative guarantees are empty at realistic accuracy** (certified ranges of
  `10⁻⁵` Å); the idealised observable — complete labelled averaged squared distances — is measured by
  no instrument; without statewise constraints nothing is determined, a continuous part is never
  determined, one differing torsion is never resolved; distances known to a few tenths of an ångström
  do not determine a fold in the worst case (the science division's finding, replicated).
* Novelty: "a modest but real contribution to rigidity theory, built from known tools"; rediscoveries
  include the one-dimensional case (Laurent–Poljak 1996) and the method of the quartic certificate.
  Its value at present is *negative-control value*.

**Mathematical Biology and Computational Complexity Division** — `research/biological-complexity`.
* Positive: (B1) folding many interacting strands in the nearest-neighbour energy model is strongly
  NP-hard for every fixed energy function in a class given by two sign conditions, and the hard
  parameter is the number of *different* strands — by its account an answer, for that class, to a
  question two recent papers list as open; (B2) for the NANUQ quartet metric of outer-labeled planar
  networks: the local mechanism, a seven-leaf counterexample, and a complete classification at level
  at most 2; (B3) an exact algorithm, written out and tested, for the partition function of
  interacting strands over all orderings with symmetry; (B4) recognising exact ground-state sets of
  pair energies (mostly known).
* Negative: both problems of its founding brief had moved before work began (one solved elsewhere,
  one claimed elsewhere); *"three times in one day … something we had called ours was known"*;
  certified second-order bounds for many weak pair terms are valid and loose (2 to 6 times the true
  excess); #P-hardness at a fixed temperature was abandoned for lack of an approach (taken up later,
  §7.4).  In six reviews no theorem with a written proof was found false; the novelty statements
  "should be read with that record in mind".

**Structural & Computational Biology, Software Development and Applications Division** —
`research/structural-biology`.
* Positive: a tested package that goes from a deposited structure to independently checkable
  statements about a stated discrete fixed-sequence energy model: certificates of the exact minimum
  of the integer tables with an independent exact checker, certified per-residue gaps, two-sided
  enclosures of `ln Z` and of rotamer populations, and 19 Lean theorems for the rule semantics.  On
  its development structures every minimum is certified with zero gap and equals the exact solver's
  optimum; one `ln Z` (crambin, 26 flexible residues) is enclosed to 0.0075 nats.  No false acceptance under normal use in three
  attacks on the minimum checker and one on the partition checker.
* Negative: **no improvement over established methods on any dimension** — the uncertified exact
  solver toulbar2 is 6 to 27 times faster on the development structures (17 to 326 times on public
  instances) and no certificate changed an answer; on every development instance the linear
  relaxation is tight, so the certificate is in substance an exact dual of a linear programme; its
  first energy model contained a random seed worth 13 to 25 kcal/mol in the certified minimum (found
  by the science division, confirmed and removed); 19 defects found by its adversarial review were
  repaired and the repaired code was not attacked again; certified partition functions stop at
  about the size of that one system under the dense model.
* Novelty: none claimed ("at most a new combination of existing techniques").

**Frontier Benchmarking, Experimental Evidence and Scientific Evaluation Division** —
`research/frontier-benchmarks`.  *"This division proves nothing and builds no method."*
* Positive: it determined that the programme had nothing that the CASP17 assessment could evaluate,
  and produced no prediction; it ran the first comparison on instances the authors
  did not build — on ten public fixed-sequence side-chain instances the certified route certified
  four in 300 s (all equal to the exact solver's optimum) and abstained on six — and found the cause
  (a node rate about three orders of magnitude lower, not the bound); it recomputed nine of the
  ensemble division's planted controls (all reproduced); it built evaluation-integrity procedures
  (time-stamped freezes, a sealed held-out list, tests that fail if a frozen directory is edited).
* Negative: **no held-out evaluation was run by anyone; the sealed list is unopened; nothing in the
  programme has been compared with experiment by an independent party.**  "Superiority is not
  established on any dimension, in either direction, where experiment is involved."

#### 7.2 Phase II (28 November 2026)

**Certified inference (the Computational Research Division in Phase II)** —
`research/phase2-certified-inference`.
* Positive: the proposed theorem S3 is correct under five assumptions it does not state; a sampled
  certificate for one expectation by a product test, valid at every sample size (its Theorem 5.1);
  draws from the extremal ensemble of the class remove the cost in the envelope ratio (Theorem 5.4,
  from its referee's objection); for energies whose error has bounded influence per site, exact
  intervals for additive observables at any system size where every rectangular envelope is vacuous.
  No invalid interval in 44 160 benchmark repetitions; within 2 to 7 % of the exact interval at `10⁵`
  draws for envelope ratios up to 100.  Paper proofs, none machine-checked; synthetic models only.
* Negative: S3 "is the wrong tool" — beyond an envelope ratio of about 3 it never gave a useful
  interval; two claims of its first version were wrong and withdrawn; six of thirteen pre-registered
  predictions were refuted; one baseline had been biased in its favour by a defect.  *"An interval is
  exactly as good as its envelope, and no envelope between a force field and nature is known."*  It
  also corrected a Phase I wording about our nested-level constants (rounded, not certified, values;
  off by at most `2.3·10⁻⁵`), which we confirmed.

**Adaptive hierarchy** — `research/phase2-adaptive-hierarchy`.
* Positive: our two-round separation (Theorem 11.86) verified independently; a relaxation lemma
  (what two rounds do not reveal carries at most `e^{−n(θ−h)+O(log n)}` of the visible mass); **three
  rounds reach `h`** on every block-radial class (its Theorem H1) and on every class of energies with
  boundedly many hidden symmetry classes (Theorems P and H6), so that exactly three levels `a > c₂ > h`
  occur there (from four hidden classes on) and a three-round separation would need unboundedly many
  hidden classes.  Paper
  proofs, reviewed; bookkeeping [V]; replicated in part by the engineering division.
* Negative / open: **the general class is open** (its Conjecture H5: three rounds reach `h`); four
  candidate attacks from statistical techniques were examined and rejected; one numerical over-claim
  was refuted in replication and withdrawn.  In our theory report these results are recorded as
  reported; **we did not verify them**, and its request that we attack its lemma was not met.

**Certified MBAR (Division 9)** — `research/phase2-certified-mbar`.
* Positive: the mathematics of the handoff it started from is sound (re-derived with constants).
  *Allocation*: a complete optimal-design theory for the biased sampling model — a dual formula, a
  cancellation-free variance formula, concave and superadditive precision, an Elfving-type identity,
  an equivalence theorem, an efficiency certificate, a monotone algorithm; a pilot-based rule realises
  the predicted reductions of actual mean-square error on synthetic systems (24 % to 52 %; factors 3
  to 6 with unequal costs; nothing on a well-designed ladder).  *Certificates*: a finite-sample
  confidence region for free energies, valid at every sample size, for all contrasts at once and at
  every round of an adaptive simulation, resting on one new lemma (the reverse-logistic likelihood
  ratio is an e-value under stratified sampling); 100 % coverage in 2 200 repetitions at 2.0 to 3.1
  times the asymptotic width for up to ten states.  *Limits*: a finite-sample two-point bound at every
  instance; no adaptive allocation beats the optimal fixed one by more than a universal constant
  factor (local).  With this division: on the cube class a tempering ladder makes the certified free
  energy cost polynomially many samples, so *the exponent of the query model is a cost of sampling,
  not of estimation* (conditional on our Theorem 11.25; our Proposition F2 proves the same directly).
  Fifty headline Lean declarations.
* Its own assessment: *"the allocation theory is the optimal-design theory of a classical model,
  written out and made computable; the certificate is an application of e-values with one new lemma;
  the lower bounds are finite-sample forms of a classical bound.  None is a new phenomenon."*
* Negative: its referee found a serious defect in its solver (it could report convergence at its
  starting point; rewritten); everything assumes independent equilibrium samples; consistent trapping
  is undetectable from samples (a theorem); an estimated correlation time is not a certificate; the
  region is 5 to 7 times wider than the asymptotic interval at 26 states; under correlated sampling
  the variance of MBAR is not convex in the allocation; no experiment with a real sampler.

#### 7.3 Phase III and "Stage 0a" (28–29 November 2026): the certified rare-event line, tested and closed

Work of the certified-MBAR and certified-inference divisions after this division had stopped; read
here in their summaries only.

* **Correlated sampling (MBAR division).**  The frozen prediction of the allocation theory held with
  correlated chains in 9 of 9 cells — a non-rejection criterion, which by its own account would not
  have been met under the strictest alternative reading (14 of 18 cells against a required 16).  **Two
  of its own frozen predictions failed**: using all correlated samples is *not* at least as good as
  thinning where correlation times differ (up to 1.9 times worse — the mechanism of the
  counterexample of §2.5), and "ignoring correlation in the design is detectably worse" could not be
  resolved in 8 of 12 cells.  The obstacle has a complete answer: non-convexity comes only from tying
  the estimator's weights to the allocation.  **What cannot be certified was confirmed with real
  chains**: a slow mode invisible in the energy leaves error bars sixteen times too small at
  equilibrium, and a basin that no chain enters is undetectable by anything.
* **Is the certified rare-event method a useful capability? (certified-inference division.)**  *"Not
  yet, and the evidence does not justify a molecular-dynamics campaign."*  The method is correct
  (three independent examinations found no error and no wrong certified value), but: its headline
  advantage had been overstated; the ordinary multistate estimate with its asymptotic error bar was
  four to five times tighter in logarithm in every cell, and calibrated; the guarantee needs
  independent draws, the hypothesis real simulations violate; on public umbrella-sampling data of
  ordinary size the certified bound was 78 to 7 000 times the estimate or the procedure abstained;
  adaptive allocation changed the certified excess by at most 7 %; and an energy-model error of half
  a kT outweighs every difference between the methods.  In the MBAR division's words: *"What the
  certificate buys is a finite-sample guarantee, not accuracy."*
* **Stage 0a** (a finite-population test on the stored points of a public data set, with protocols
  frozen before the runs, executed by both divisions).  **The pre-established criterion was not
  met**: at `10⁵` draws the certificate's logarithmic excess was 4.3 to 7.1 times (MBAR division) and
  4.0 to 12.0 times (certified-inference division) that of the standard interval, against a gate of
  2.5.  No certified bound was wrong in any of the registered runs.
* **Decision of the research owner, 29 November 2026 (recorded by the certified-inference division as
  directive D-15): "Close the line".**  The later stages and the proposed simulation campaign were not
  run; the corrected theorems and the interval routine are kept as documented results, not as a
  capability claim.

#### 7.4 The independent mathematical challenge (29 November 2026) — `research/independent-mathematical-challenge`

The problem: a question left open by Ducloz, Shalaby and Woods (*Algorithmic hardness of the partition
function for nucleic acid strands*, 2025) — whether their "magnification" reductions can be replaced,
which contains the question whether the partition function is #P-hard **at a fixed temperature**.
Outcome, in that branch's words: **partial resolution**.

* *New*: in the base-pair matching model with an unbounded number of strands, the partition function
  over unpseudoknotted structures is #P-hard for every fixed Boltzmann factor `x > 0`, and counting
  the structures is #P-complete.
* *Application of a published technique*: the same for every integer-level energy model whenever the
  Boltzmann factor has a polynomial transcendence measure (in particular almost every real).
* *An elementary obstruction* at algebraic Boltzmann factors; and **open**: the stacking model with
  pseudoknots at algebraic Boltzmann factors.  *"The original question is therefore not fully resolved."*
* Status, as that branch states it: a candidate theorem with a complete written proof, three AI
  referee reports that found no error in the main line (one proposition was false in a corner case
  and repaired), exhaustive tests of the combinatorial lemmas on small systems, Lean for selected
  steps; the key analytic lemma cannot be tested by enumeration at the size at which it is used.  Two
  bounded literature searches found no earlier statement; a directly relevant doctoral thesis was
  not accessible.  Not read by this division beyond its summary and statement register.

#### 7.5 Negative results that the divisions themselves call consequential (archive index §6, and later)

* **No evidence about a molecule, and no demonstrated advantage** on any dimension.
* **Exactness is not the accuracy bottleneck**; the recurring conclusion is *auditability, not accuracy*.
* **The certified route loses on speed** (6 to 326 times against an uncertified exact solver; 4 of 10
  public instances certified in 300 s).
* **The nested adaptive algorithm is not competitive** at any size at which it has been run.
* **The verified kernel as written cannot be executed at realistic size.**
* **The cheap residual classes do not contain the physics measured so far** (constants of 12 to 53 kT).
* **With realistic data no ensemble is identified**; verdicts are unstable under refinement.
* **Quantitative geometric guarantees are empty at realistic accuracy.**
* **A random seed inside an energy model** moved a certified minimum by 13 to 25 kcal/mol.
* **The certified rare-event method is correct and not competitive**; its line was closed (§7.3).
* **Rediscoveries and withdrawn novelty claims in every mathematical division**, and false statements
  found by review in every division, all recorded with their corrections.

### 8. Verification record of this division

| when | state | result of `bash scripts/audit_all.sh` |
|---|---|---|
| 27 November 2026, halt of Phase I | commit `b3c5d61` | passed: 92 Lean files, 49 334 lines, 5068 declarations, 696 headline theorems; 192 harness tests; 618 mutations (617 caught, one expected pass) |
| 28 November 2026, 04:20 UTC | code of commit `ddae0c3` | passed: 93 Lean files, 50 211 lines, 5128 declarations, 721 headline theorems; 196 tests; 645 mutations |
| **28 November 2026, 07:24 UTC — final** | code of commit `e074b14` | **passed**: 94 Lean files, 50 438 lines; no `sorry`, `admit`, native evaluation or anonymous example; 5155 declarations on the three standard axioms; 729 headline theorems; 197 harness tests (167 survive, 30 documented refutations — all as expected); 658 mutations (657 caught, one expected pass); 162 baseline runs; every Lean name cited in the documents exists (3084 declarations indexed) |

Reviews (all by AI sessions): twelve referee reports on the theory report (R1–R12) and reviews of the
workstream reports; two adversarial referees in Phase II (every numbered theorem stands; two wrong
numerical claims and one false corner found and corrected); reviews with replication by the
Scientific Discovery Division (among its thirty); two assumption audits with 61 corrections; a
sampled review of those audits.  After the final audit only documents and stored outputs changed,
this section included.

### 9. Where everything is

| what | where |
|---|---|
| this division, final state | branch `research/phase2-foundations` (this README); Phase I state on `claude/determined-ride-og1u7j` at `b3c5d61` |
| results, proofs, known-versus-new tables | [`docs/THEORY_REPORT.md`](docs/THEORY_REPORT.md) (§0 summary, §8 limitations, §9 index of machine-checked statements, §10 rows G1–G44, §12 open questions) |
| the critical assessment at the halt of Phase I | [`docs/collaboration/consolidation/theory.md`](docs/collaboration/consolidation/theory.md) |
| Phase II | [`docs/phase2/FINAL_REPORT.md`](docs/phase2/FINAL_REPORT.md), [`PHASE2_REPORT.md`](docs/phase2/PHASE2_REPORT.md), [`MANUSCRIPT.md`](docs/phase2/MANUSCRIPT.md), [`BRIDGE_NOTE.md`](docs/phase2/BRIDGE_NOTE.md), [`R29_RESOLUTION.md`](docs/phase2/R29_RESOLUTION.md) |
| every dead end, D1–D72 | [`docs/DEAD_ENDS.md`](docs/DEAD_ENDS.md) |
| assumptions, vacuous guarantees, audit counterexamples | [`docs/ASSUMPTION_AUDIT.md`](docs/ASSUMPTION_AUDIT.md), [`docs/audit/`](docs/audit) |
| prior art and referee reports | [`docs/prior_art/`](docs/prior_art), [`docs/reviews/`](docs/reviews), `docs/phase2/PRIOR_ART.md`, `docs/phase2/PHASE2_REVIEW.md` |
| Lean sources and the audit | `proofs/`, `scripts/audit_all.sh`; harness and mutation outputs in `docs/falsification_output.txt`, `docs/mutation_output.txt` |
| the eight Phase I divisions, pinned and indexed | branch `research/consolidated-archive` at `fe9f58c`: `consolidated/00_MASTER_INDEX.md` (7 899 files; each division's consolidation report, registers and dead ends) |
| Phase I branches | `research/ubuntu-engineering`, `research/scientific-translation`, `research/ensemble-identifiability`, `research/geometric-inference`, `research/biological-complexity`, `research/structural-biology`, `research/frontier-benchmarks` |
| Phase II and later branches, heads read for this section | `research/phase2-certified-inference` at `475091e` (`docs/engineering/phase2/FINAL_REPORT.md`, `docs/engineering/phase3/REPORT.md`, `STAGE0A.md`); `research/phase2-adaptive-hierarchy` at `3e3e7d9` (`docs/collaboration/status/hierarchy.md`); `research/phase2-certified-mbar` at `5ee3b48` (`docs/mbar/FINAL_REPORT.md`, `docs/mbar/phase3/PHASE3_REPORT.md`, `docs/mbar/stage0a/STAGE0A_REPORT.md`); `research/independent-mathematical-challenge` at `c9e8221` (`independent_challenge/README.md`) |

## Where to start

| you want | read |
|---|---|
| **Phase II (28 November 2026, branch `research/phase2-foundations`): what observational information is worth to a certified free energy** — noisy means of arbitrary observables cost at most a factor `τ^{−2} ln M` (both exponents unchanged until the precision or the logarithm of the number of observables is exponential), exact means cost at most the size of their Walsh spectrum, the law of a block of `θn` sites gives exactly `(1 − θ)h`, samples at least a birthday bound; machine-checked cores; the review R29 resolved.  *Added the same day, unrefereed* (relations with the certified-MBAR division): every ensemble of the class overlaps the reference by at least `e^{−nh}`, so `e^{nh}` samples make evaluation non-adaptive; one sample costs `e^{nh}` evaluations; observables of the *energy* have an exact precision threshold `ln cosh(u/2)` | final report [`docs/phase2/FINAL_REPORT.md`](docs/phase2/FINAL_REPORT.md); [`docs/phase2/PHASE2_REPORT.md`](docs/phase2/PHASE2_REPORT.md), manuscript [`docs/phase2/MANUSCRIPT.md`](docs/phase2/MANUSCRIPT.md), [`docs/phase2/R29_RESOLUTION.md`](docs/phase2/R29_RESOLUTION.md), bridge note [`docs/phase2/BRIDGE_NOTE.md`](docs/phase2/BRIDGE_NOTE.md), `proofs/Frontiers/ObservationInvariance.lean`, `proofs/Frontiers/BridgeOverlap.lean` |
| **the critical assessment at the consolidation halt of 27 November 2026** — what is established, what is conjectural or unrefereed, the strongest contributions with the evidence for and against their originality, negative results, what to do next | [`docs/collaboration/consolidation/theory.md`](docs/collaboration/consolidation/theory.md) |
| the results, proofs, and an honest known-vs-new table | [`docs/THEORY_REPORT.md`](docs/THEORY_REPORT.md) |
| to implement the checkers / solvers | [`docs/BLUEPRINT.md`](docs/BLUEPRINT.md) |
| how the program evolved and what is open | [`docs/RESEARCH_LOG.md`](docs/RESEARCH_LOG.md) |
| what turned out false, weaker, or already known | [`docs/DEAD_ENDS.md`](docs/DEAD_ENDS.md) |
| which assumption of which theorem is essential, an artefact of the proof, or a convenience; the hierarchy from the most tractable model outwards; statements whose guarantees are computationally vacuous | [`docs/ASSUMPTION_AUDIT.md`](docs/ASSUMPTION_AUDIT.md) (synthesis), [`docs/audit/`](docs/audit) (theorem by theorem; the record of the 61 corrections it led to) |
| the literature checks behind the novelty assessments | [`docs/prior_art/`](docs/prior_art) |
| the independent referee reports on the theory report (twelve so far) | [`docs/reviews/R1_referee_report.md`](docs/reviews/R1_referee_report.md), [`R2`](docs/reviews/R2_referee_report.md), [`R3`](docs/reviews/R3_referee_report.md), [`R4`](docs/reviews/R4_referee_report.md), [`R5`](docs/reviews/R5_referee_report.md), [`R6`](docs/reviews/R6_referee_report.md), [`R7`](docs/reviews/R7_referee_report.md), [`R8`](docs/reviews/R8_referee_report.md), [`R9`](docs/reviews/R9_referee_report.md), [`R10`](docs/reviews/R10_referee_report.md), [`R11`](docs/reviews/R11_referee_report.md), [`R12`](docs/reviews/R12_referee_report.md) |
| the independent reviews of the workstream reports | [`docs/reviews/`](docs/reviews) (`R_B_review.md`, `R_C_review.md`, `R_D_review.md`, `R_E_review.md`, `R_G_review.md`, `R_P_review.md`) |
| collaboration between eight research divisions on eight branches — this one (theory), the Computational Research Division (`research/ubuntu-engineering`), the Scientific Discovery, Translation & Independent Validation Division (`research/scientific-translation`), and, since 26 November 2026, Ensemble Identifiability and Certified Inference (`research/ensemble-identifiability`), Geometric Inference, Rigidity and Inverse Problems (`research/geometric-inference`) and Mathematical Biology and Computational Complexity (`research/biological-complexity`), and, authorised on 26 November 2026 at night, Structural & Computational Biology, Software Development and Applications (`research/structural-biology`; our orientation for it: THY-MSG-0020) and Frontier Benchmarking, Experimental Evidence and Scientific Evaluation (`research/frontier-benchmarks`); the other branches are read-only from here and are never merged: protocol, status, messages, requests and responses | [`docs/collaboration/`](docs/collaboration/README.md), digest in [`THEORY_TO_ENGINEERING.md`](docs/collaboration/THEORY_TO_ENGINEERING.md), state in [`status/theory.md`](docs/collaboration/status/theory.md) |
| reports of independent exploratory workstreams (as delivered; not part of the theory report unless it says so) | [`docs/workstreams/`](docs/workstreams) |

## Layout

```
lakefile.lean, lean-toolchain, lake-manifest.json   Lean 4.31.0 + Mathlib v4.31.0 (pinned)
proofs/Core/            partition-function vocabulary; outward rounding, rational intervals,
                        certified exp, rational atlas of the circle
proofs/Frontiers/       envelope duality, dominance calculus, free-energy sandwich, Hölder
                        decomposition, partition-function kernel, voxel enclosures and the
                        voxel bridge, Hoffman–Wielandt, realizability, holonomy,
                        torsion-to-RMSD, invariant-residual envelopes,
                        proof complexity of certificates;
                        second phase: certification geometry (slack coverings, certificate
                        notions, conditional envelope, complexity on product landscapes,
                        exponential-weights converses, product rates, best-first search,
                        thermal robustness), second- and higher-order envelopes, the sampled
                        free-energy sandwich, the partition kernel with cut and elimination
                        rules, the lemmas of the second referee, query-complexity bounds
                        for every algorithm, deterministic or randomised, two-sided
                        soft-gap bounds for randomised free-energy estimation, the
                        refinements after the third referee report (pair detection, hedged
                        spot-check, exact-dip bounds on the cube), generalised dips with
                        the two-measure sandwich (thresholds beyond the cube), the normal
                        form that absorbs the known part into the envelope, the
                        second-order dip (dense second-order classes), the residual-
                        independence of the soft-gap sampler's constant; cycle 10:
                        algorithms without a hint (non-adaptive lower bounds, the level
                        recursion of adaptive algorithms and its convergence — for the
                        cube and for every game function — the algebra of the two-level
                        brackets), the shift identity with a field, residual classes that
                        are linear in features and the profile kernel, and the abstract
                        limit theorems behind the limit shape of chains (Fekete's lemma
                        for sets; stability of covering numbers)
proofs/CertificateAlgebra.lean   executable verification kernels + Master Soundness Theorems
proofs/AuditCommand.lean         the axiom walk (by defining module)
proofs/AxiomAudit.lean           axiom audit of every project constant + non-vacuity witnesses
experiments/            adversarial counterexample harness and its mutation tests, separation
                        benchmarks, reference JSON certificate checker + conformance
                        vectors (certs/)
scripts/audit_all.sh    single-command audit (begins with a self-test on planted violations)
```

## Reproducing the audit

```bash
scripts/audit_all.sh          # self-test, lake build, token scan, axiom audit, harness + mutation
                              # tests, benchmarks, reference checker, doc refs
scripts/audit_all.sh --full   # same with the long falsification pass
```

Requirements: the pinned Lean toolchain (via `elan`, or the release archive unpacked in
`~/.lean/`; see `scripts/lean_env.sh`), `lake exe cache get` for the Mathlib cache, and Python 3
with `numpy`, `scipy`, `mpmath`.

The audit fails if any file under `proofs/` contains `sorry`/`admit`/native evaluation/an
anonymous `example` or produces Lean's incomplete-proof warning, if a module is not imported by
the axiom audit, if any constant defined in a project module — whatever its namespace or
visibility, the non-vacuity witnesses included — depends on an axiom other than `propext`,
`Classical.choice`, `Quot.sound`, if a registered conjecture is
falsified (or a documented dead end unexpectedly survives), if a mutation of the harness goes
undetected, if the stored conformance vectors differ from the reference checker's, or if the
documentation cites a Lean declaration that does not exist.  The script first checks itself:
planted violations must be detected.

## Status

**Kernels.**  Three verified certificate kernels with exact rational arithmetic — lower bounds
on minimum energies (reparameterisation bounds, branching, dead-end elimination, dual
decomposition), the same under an unknown non-decomposable residual known only through an
envelope and evaluated anchors, and two-sided bounds on partition functions (factorised leaves,
branching, thermal dead-end elimination, and — since the second phase — cut and elimination
rules: exact on every chain (machine-checked) and on tree and ring instances, and by a paper
argument on interaction graphs of treewidth at most two), with voxel enclosures of continuous
integrals.  What distinguishes the second kernel from proof logging as practised (one
certificate, one instance) is its quantifier: an accepted certificate bounds the energy for
*every* residual of the class, and the kernel itself checks that the class is not empty.  For
the first kernel the ingredients have verified checkers in the pseudo-Boolean setting, and
whether the native format is cheaper has not been measured (theory report §6.4, rewritten
after the Scientific Discovery Division's review of prior art, SCI-REV-0006).

**Theory, first phase.**  Exact characterisations of robust optimality under an envelope
(contact-set, sharp-minimum and query-model theorems), the necessity of decomposition rules
(exponential separations), sharp free-energy sandwiches for product references, torsion-to-RMSD
certificates.  An independent referee report (`docs/reviews/`) found no machine-checked statement
false but classified this mathematics as elementary or classical in substance, and four prose
claims as overstated; the corrections are in the report and in `docs/DEAD_ENDS.md` (D21–D27).

**Theory, second phase (theory report §§10–12).**  *What can residual evaluations certify, and
at what cost?*  Certificates are coverings in a slack quasi-metric with radii equal to the
points' own optimality gaps.  The size of the smallest one equals, instance by instance, the
number of evaluations of the best deterministic algorithm that is correct on the whole class
*and may be tailored to that instance*; no single algorithm achieves it on all instances.  With
only a first-order envelope, on product landscapes (independent sites of finitely many types
that are fixed as the system grows, and an additive residual that stays strictly inside the
envelope) one evaluation suffices iff every site is
sharp; otherwise the number is exponential in the number of non-sharp sites, with an exact
exponent (a rate–distortion function).  At finite temperature, for accuracies that are neither
extensive nor exponentially small, the same formula holds with the energy gap replaced by the
free-energy gap of a macrostate (a corollary of a known source-coding theorem on exponential
moments of distortion), and the count is at least the exponential of the entropy.  These bounds
hold for every algorithm (formally: every finite mixture of deterministic query algorithms).
At zero temperature randomisation gains at most a factor `1 − 2δ` against each fractional
(LP-dual) covering bound, and a hedged spot-check of a hint attains these bounds up to
`ln(1/δ)`: randomisation is worth the integrality gap and no more.  For free energies it
provably lowers the exponent — machine-checked at the zero residual of the cube, with the
instance as a hint: about `(2/(1+e^{−βc}))ⁿ` random evaluations against almost `2ⁿ` deterministic
ones — but not to zero: every algorithm must reach within a *soft-gap* radius of every state,
and the same soft gaps bound the randomised cost from above.  On the uniform cube class the
accuracy `n ln cosh(βc/2)` is a sharp threshold for the worst case over instances: above it a
bounded number of random evaluations suffices on every instance, below it every algorithm
needs exponentially many on the zero residual, where the exponent is now determined in every
accuracy regime, down to exponentially small accuracies (lower bounds machine-checked; upper
bounds by Harper's theorem).  Beyond the cube, every slack-Lipschitz function is the centre of
a perturbation that must be detected (generalised dips; single dips are not enough when sites
have three or more states), every additive instance of a product landscape has a sharp
accuracy threshold — the value of a single-site game with a second reference measure — and the
threshold of the whole class, for algorithms that are given nothing, is the smallest
oscillation of a tilted site pressure, for every alphabet (for two-state sites: the largest
chord gap of the pressure).  The lower bounds and both tensorisations are machine-checked;
the rest are paper proofs, among them the matching upper bound of the exponent below the
threshold, which an independent referee checked.  For minima and their certificates — not for
free energies — a known part turns out to be nothing but the
gradient part of an asymmetric envelope (normal form, machine-checked).  Second-order
structure does not rescue certification when its constants are dense: around a residual
whose second differences vanish, the uncertainty left by any set of evaluations grows
quadratically with the distance to it (machine-checked), so the price is exponential unless
the excitation energies are of the order of `c·n` (for a residual with second differences
up to `κc`, `κ < 1`, the same with the constants `(1 ∓ κ)c`; at a residual on the boundary of
the class it fails — theory report, the remark after Theorem 11.32).
The exponential price is a property of the *class*, not of a certificate format and not
of worst-case reasoning as such: every instance has its own lower bound, which holds for
every procedure that is correct on the first-order class, so no such procedure can be cheap
at an instance whose own bound is large, in whatever subclass that instance lies (the bound
can be small: one evaluation for the minimum at a sharp instance, two at a cone given as a
hint, and a
class-correct procedure costs `n + 3` on every cone — theory report, Theorem 11.45(d)), and a
paradigm that is cheaper there must say which members it gives up.  Two classes with other geometry are
treated next to it — a Hilbert ball, in which evaluations combine linearly (the
hypercircle band, machine-checked: `HilbertBall.lean`; proposed by the Scientific
Discovery Division), and a box around a known part that can be sampled (below).
Minimal certificates are NP-hard to find and best-first search is
competitive only with covers at shrunk radii.  Under weak second-order coupling, `n(k−1)+1`
evaluations give an exact reduction to the pairwise kernel; *when* the coupling is weak
enough is now an exact, cheaply checked condition for independent known parts — the
pair constants must be splittable between their two sites so that no site carries more
than its excitation energy (a maximum-flow certificate; the older "row-sum" rule is the
split in halves; machine-checked in the sound direction, `ShareCertificates.lean`).  With
third-order constants the values on a Hamming ball of radius two give a pairwise lower
model that the same kernel certifies (`ThirdOrderModel.lean`), and — unlike the
second-order reduction — it does not depend on how the energy is divided between known
part and residual.  On domains with forbidden pairs of states these reductions hold on
the part of the domain that is closed under resetting sites to the reference, and
connectivity is not enough.  (The last three statements answer questions of the
Scientific Discovery Division, which measured such constants for a solvent term on
fixed synthetic model peptides; measured constants are not certified ones.)  The one-shot lower bounds (for
certificates and for all algorithms), the search guarantee and the second-order reduction are
machine-checked; the matching upper bounds are paper proofs (type covering, Harper's theorem),
for which the single-letter identities and exact counts were checked numerically.

**Independent review.**  The second referee found one paper theorem false as stated and four
overstatements (`docs/DEAD_ENDS.md` D29–D33) and judged the cluster "a coherent note, not a
theorem-driven paper"; the tools are standard and the proofs short.  The third referee, on the
query-complexity section, found no machine-checked statement false, the same error a second
time (an exponent claimed for all accuracies `ε = o(n)` that fails for exponentially small
ones), a converse that was not tight, and four statements of scope that were too wide
(D35–D37); all are corrected, and the verdict stands.  Independent workstreams then refuted
the conjecture this README's previous version relied on for finite-temperature exponents
beyond the cube — single dips are not the extremal perturbations on product landscapes with
three or more states per site (D38) — and supplied what replaces it (theory report Theorems
11.27–11.28).  Every workstream report was then reviewed independently (`docs/reviews/`): no
headline theorem was found false, several summaries were found stronger than their theorems,
and what has been integrated — the exact exponent beyond the cube, the normal form, dense
second-order classes, second-order classes at finite temperature, the torus of angles,
Boltzmann averages, chains as known parts, and what the theory predicts for chain geometry
(theory report §§11.10–11.15) — is integrated with the reviewers' scope; one conjecture of a
workstream was refuted by its reviewer (D41).  The finding with the most direct consequence
for the original goal is negative: the verified per-torsion constants are square roots of
moments of inertia of the lighter arm and therefore grow like the power 3/2 of the distance
to the chain end (per-joint lever-arm bounds of this kind are standard in robot motion
planning; new is the consequence), so the weighted-Hamming route cannot certify long chains
(proved at the zero residual of an additive known part on a product domain; D42).  §12 of the
report says what a publication would still need.

**Cycle 10 (refereed: `docs/reviews/R5_referee_report.md`, `R6_referee_report.md`,
`R7_referee_report.md`; the workstream on chains reviewed in `R_P_review.md`).**  Three
additions, theory report §§11.16–11.18; no referee found a false theorem in the first two,
all found sentences that said more than was proved and some numbers that said less
(`docs/DEAD_ENDS.md` D43, D44), and the text below is the corrected one.  (i) *Without a hint on the cube.*  For every member of the class, the Gibbs
mass above a threshold `t` satisfies `E(w − t)₊ ≤ t(e^{Δ_r} − 1)`, the excess of a dip on a ball of
the size of the super-level set, and the mass below it is at least that of a cone around
such a ball (tail lemmas: the pointwise and summed inequalities are machine-checked, their
comparison with Hamming balls is a paper reduction to Harper's theorem).  Hence plain Monte
Carlo is accurate on the whole class with the exponent `min{KL(ρ‖½) : KL(ρ‖p_u) ≤ ε₁}` at
extensive accuracies and `KL(p_u‖½)` at every fixed accuracy, and no non-adaptive algorithm has
a smaller exponent (the lower bound is machine-checked given two finite sums; its method is
that of Mathé–Novak 2007).  Two independent samples give a certified bracket that needs no
hint at the zero residual for accuracies above 2.  An adaptive algorithm that is correct on
the class needs only `n + 3` evaluations on a cone, the hard instance of non-adaptive ones;
adaptive algorithms are the subject of (iii).  (ii) *Correlated uncertainty.*  A residual that is linear in known features with
coefficients in a box is determined by rank-many evaluations; every linear combination of
evaluations brackets the value at a new point by the part of its feature vector that the
evaluated ones do not explain — in the worst case over the data the weighted `ℓ¹` distance to
their *span*, where the first-order class of the same envelope has the distance to the
nearest one (machine-checked; exactness is linear-programming duality, and the mathematics
is classical optimal recovery).  Pair-additive residuals with unknown Lipschitz radial
functions are of this kind, with the cumulative pair-count profiles as features; their
envelope is a transport distance between pair-distance distributions, sharpness in this
format is stochastic dominance of profiles, and a small verified kernel certifies minima for
every coefficient vector that is consistent with evaluated anchors.  At an extensive accuracy
the number of evaluations of a certificate in the profile format is bounded independently of
the chain length — a partial answer to D42, for a class of residuals that is much smaller than
the one D42 was about (functionals of pair-distance statistics; no chirality, no
sequence-specific terms), with an existence bound that is numerically vacuous and a regime
that exact enumeration by the Computational Research Division does not reach (the smallest
certificates still grow at 27 beads on a lattice chain and grow geometrically off-lattice
through 15 beads; they are orders of magnitude smaller than per-torsion ones, not constant:
`docs/DEAD_ENDS.md` D46), and with a
remainder outside the class costing an accuracy floor if it is bounded in the supremum norm
and the old exponential price if it is only bounded in a per-torsion first-order envelope.
(iii) *Adaptivity replaces the hint* (theory report §11.18; refereed in
`docs/reviews/R7_referee_report.md`: "proved with gaps", the gaps — an abort rule, the induction
over levels, prior art — now written into the text; the referee found no error in the cost
accounting beyond one closure rule, which the harness had found as well).  On the cube
class, adaptive randomised algorithms without a hint have, in the worst case, exactly the
exponent `KL((Λ₁+ε₁)/u ‖ ½)` that Theorem 11.25 gives for algorithms with a hint, while
non-adaptive ones have the larger exponent of (i): at the exponential scale, in the worst
case over the cube class, a hint is worth
nothing to an adaptive algorithm (with a field the hinted exponent at the zero residual is
strictly below the worst case without a hint, (v)).
The upper bound is a nested "layer-cake" algorithm (an
independent workstream's): a uniform sample of an outer block of coordinates, brackets of
the fibre averages refined only as far as a one-sided test against a ladder of levels
requires, and the tail lemma once at the top.  One level maps an exponent function `T` to
`R[T]`; by the identity `KL(ρ‖p_u) = KL(ρ‖½) + uρ − Λ₁` the hinted exponent is a fixed point of
`R`, and every other solution of `T ≤ R[T]` lies below it, so the iteration from the
non-adaptive exponent converges to it (machine-checked, abstractly and for the exponent
functions of the cube themselves, together with the validity and the width of the bracket;
the count of
evaluations of the algorithm is a paper proof, re-derived by the referee and supported by an
evaluation in expectation up to `n = 10⁶`).  This is a statement about exponents: at the sizes
that can be simulated the algorithm is worse than plain Monte Carlo, and five wrong
accountings and one gap in the algorithm preceded the proof (`docs/DEAD_ENDS.md` D45).  That
adaption can break an exponential barrier of non-adaptive methods is known for a
log-concave class (Mathé–Novak 2007); the exact exponent on this class and its coincidence
with the hinted one were not found in print.
(iv) *Every bounded accuracy* (theory report §11.19; workstream K, `docs/workstreams/K_REPORT.md`;
**a paper proof, refereed** — `docs/reviews/R8_referee_report.md`: "proved", no critical or major
finding, ten minor points corrected; the referee also ran three nested levels with real
inner brackets on small cubes and computed the exact three-level cost at the flat
instance).  The same holds
at every fixed accuracy and down to accuracies `e^{-o(n)}`: adaptive algorithms without a hint
have the exponent `h = KL(Λ₁/u ‖ ½)` of algorithms with a hint, non-adaptive ones the larger
`KL(p_u ‖ ½)`.  The two-level algorithm is modified so that a level costs an arbitrarily small
constant of accuracy instead of a factor `O(n)`: the lower end of the bracket is a layer-cake
sum, and the *lower* isoperimetric bound (Harper again) is used inside the closure test,
which is what certifies a bounded ratio where the outer sample is cheapest.  Machine-checked
(`BoundedAccuracy.lean`): the level recursion of (iii) defined in Lean, the facts that it never
undercuts and converges to the hinted exponent, the contraction at accuracy zero, and the
algebra of the bracket and of the count; simulated with the constants of the theorem without
a violation (scripts in `experiments/workstreams/K/`).  The coordinator's own sketch of this
step was wrong in its mechanism (D46).
(v) *With a known part* (theory report §11.20; workstream F, `docs/workstreams/F_REPORT.md`;
**paper proofs, refereed** — `docs/reviews/R9_referee_report.md`: no critical finding; the new
isoperimetric theorem and the non-adaptive exponent proved; the adaptive exponent proved
after two gaps in the written proof of the algorithmic part were closed, one of them a
real parameter change for strong fields).  The first step
beyond the uniform cube: a field as known part, i.e. a `p`-biased product reference measure.
The exponents are again single-letter, and "adaptive = hinted" persists in the form *the
worst case without a hint is the hardest case with a hint* — but three things that look
obvious on the uniform cube are false with a field (D47): the hardest instance is not the
zero residual but an additive residual that partly cancels the field; the right sample is
not the Gibbs measure of the known part but uniform on every type class (a flat histogram
in the magnetisation — plain Monte Carlo from the Gibbs measure is worse by up to a factor
2.9 in the exponent, by an elementary lower bound; the best single tilted product measure
is worse by 0.5–3 % in the examples computed, all at extensive accuracies — at bounded
accuracy a product measure with the right marginal, which is not the Gibbs measure's,
ties with the flat histogram in that lower bound, as the Scientific Discovery Division
pointed out: capacity equals information radius); and the isoperimetric input is not that of
a fixed product measure but a new asymptotic statement for a "flat-histogram" reference
instance, proved by the method of types.  For two-state sites a field always helps: every
exponent decreases
with the strength of the field (proved by the coordinator, refereed; with three or more
states it does not always help, (xi)).  Machine-checked: the
identity between the three rates (`FieldShift.lean`) and the convergence of the exact
recursion for any pair of exponent functions with the abstract properties; the central
formulas were re-computed by the coordinator and, independently, by the referee
(`experiments/coordinator_checks/`, `experiments/reviews/R9/`).  One half of it is not
specific to a field: for *every* known part that is a function of the order parameter
(mean-field models, with or without a phase transition) the flat-histogram sample is
optimal among fixed samples up to a polynomial factor, for every `n` — the truncation
lemma and the lower bound are machine-checked (`TypeQuantiles.lean`,
`SymmetricSampling.lean`), the matching upper bound is a paper proof; the exponents for
such known parts are item (viii).
(vi) *The common structure* (theory report §11.21; workstream M; the theorem about game
functions is machine-checked, the statements about algorithms are the paper proofs of (i),
(iii)–(v)).  In both
cases the non-adaptive curve is the hinted curve sheared by its own height — with a budget
of `e^{nθ}` evaluations a non-adaptive algorithm certifies an accuracy rate that is worse by
exactly `θ` — and the analytic core is one theorem about arbitrary game functions `F` on
`[0,1]`: the transform `R(e) = max_{t≤1}[F(t) − te]` and its sheared partner form a pair to
which the convergence theorem applies, and the exact level recursion converges to `R`
(`GamePair.lean`).  What a problem must supply beyond that — a lower bound of this form, a
reference instance with the matching isoperimetric exponent, and fibres — is listed there.
(vii) *Chains in the thermodynamic limit* (theory report §11.22; workstream S,
`docs/workstreams/S_REPORT.md`; **paper proofs with computer-assisted parts, checked by the
coordinator with independent code and reviewed by the Scientific Discovery Division —
SCI-REV-0002: no false theorem; the headline below reworded, the lower bound raised**).  The
Computational Research
Division measured that certificates in the profile format grow with the chain at every
size that can be enumerated and asked what the limit is.  For the lattice chain: the
normalised sets of (pair-count profile, number of gauche torsions) of *bridges* converge to
a compact convex **limit shape**, and their certificate sizes converge to a covering number
of it off a countable, unidentified set of accuracies.  In the three parts the review asked
for: **for every limit point of the certificate sizes of all walks at `(L, ε₁) = (1, ½)`:
between 116 and 3 627 [P, computer-assisted], where the earlier existence bound gave
`10^{1387}`**; that the sizes converge is proved for bridges off that set of accuracies and
is a conjecture for all walks [C]; our estimate of the limit is a few hundred and of the
chain length at which it is approached `10³`–`10⁵` beads or more [N, an estimate] — the shape
converges with a surface correction of exact order `N^{-1/3}` at its compact end, but no
theorem says when the certificate sizes are near their limit points.  (The first version
of this paragraph said "the plateau is between 50 and 3 627 evaluations … and it is reached
only at `10³`–`10⁵` beads".)  Bridges whose two ends are "clean" concatenate *exactly*, so the
limit shape is the convex body of an exact semigroup of lattice points (a classical
object; a question of the Scientific Discovery Division): in its interior the finite
sets fill in at rate `1/N`, and eventually every integer profile with an interior density
is attained by some bridge.  The
coordinator's brief for this workstream had the profile distance wrong (D48).  Machine-checked:
the two abstract theorems behind it — Fekete's lemma for sets and the stability of covering
numbers (`SetLimit.lean`, `CoverStability.lean`); the lattice lemmas that feed them are paper
proofs checked numerically.
(viii) *A known part with interactions: mean-field models* (theory report §11.23; workstream
T, `docs/workstreams/T_REPORT.md`; **paper proofs, re-derived in part and re-computed by the
coordinator with independent solvers; refereed (R10, `docs/reviews/R10_referee_report.md`): no
critical finding; two major and fifteen minor corrections, all applied — the claim that a
shallow barrier is invisible up to one explicit coupling for every slope was false at
large slopes, and an interval for one non-adaptive exponent had an unproved end**).  The
first known part that is not a product measure: a function of the order parameter, with
one phase or two.  By permutation symmetry alone, for every system size: the
flat-histogram ("multicanonical") sample is optimal among fixed samples up to a polynomial
factor, and the flat-histogram instance is the hardest instance among those that are
functions of the order parameter.  (The lower halves are machine-checked, and not only for
permutations: for any finite symmetry group with an invariant envelope, sampling
uniformly in every orbit cannot be beaten by a fixed sample by more than the number of
orbits — `GroupSampling.lean`.)  The exponents are again single-letter, for every rate
function, by the method of types applied inside a type class.  With one phase everything
of (v) carries over except the nested algorithm.  **With two phases the perturbations that
are hardest to exclude are shells of configurations in the barrier region — not cones
around a point, which miss the exponent by more than a factor two, and, beyond a small
accuracy, not even sets built around one centre: the extremal sets constrain only part of
the system** (found by the workstream against the coordinator's brief; D49).  A
ferromagnetic interaction of this mean-field kind never makes the problem harder than no
interaction (a ferromagnetic coupling along the chain can: item (xviii)), and a shallow
barrier can be invisible to the exponents: in zero field and at moderate slopes they equal
the uniform cube's up to a coupling beyond the critical one — proved as a local statement,
numerical beyond that, and at large slopes and small accuracies the junction comes earlier.
Open: what adaptive algorithms can do
(the nested algorithm does not transfer; see (x)), and the value of the exponent with two
phases beyond small accuracies.
(ix) *Rounds of adaptivity* (theory report §11.24; workstream U,
`docs/workstreams/U_REPORT.md`; **paper proofs, checked against the proof they build on and
re-computed by the coordinator; refereed by the Scientific Discovery Division with
independent code (SCI-REV-0003): no critical finding; one major correction — the cost
bound of the re-scheduled algorithm held on the good event only, and a stopping rule was
added — and nine minor ones, all applied**).  How much adaptivity does the adaptive
exponent need?  *Theorem (paper proof, on top of the refereed nested algorithms):* for
every `η > 0` a number of rounds that does not depend on the system size comes within `η` of
the adaptive exponent (the nested algorithms can be re-scheduled: a ladder with `L` rungs
is `L` rounds); whether a fixed number of rounds reaches it is open.  *Theorem (paper
proof):* two rounds already beat every fixed sample.  *Theorem (paper proof; the
indistinguishability lemma behind it machine-checked for two rounds and finite mixtures,
`TwoRounds.lean`; its application re-derived by the referee):* two rounds provably do
**not** reach the adaptive exponent — at every fixed accuracy, for randomised two-batch
algorithms that are correct on the whole Lipschitz class of the uniform cube,
asymptotically in the system size; and, by the referee's strengthening (machine-checked;
its file is now in this repository), already for the expected cost at one instance, the
flat histogram of a block of coordinates.  *Numbers (values of the proved formulas at
slope 1):* the two-round exponent is at least `0.359a` and at most `0.624a` — a `liminf` and a
`limsup`: the limit is not shown to exist — where a fixed sample costs `a` and full
adaptivity `0.263a` (item (iv)).  *Not a theorem and not shown:* a separation at any finite
size — at the sizes computed, the known adaptive algorithms cost more than the two-round
lower bound.  The hard instances are not nested basins, as the coordinator had expected
(D50), but a flat histogram in one block of coordinates that dilutes the first batch.
Whether three rounds suffice is open.  All of it is relative to the model: exact
evaluations of a residual known only to be Hamming–Lipschitz, uniform reference measure,
worst case over the class.
(x) *One value of the order parameter at a time* (theory report §11.25; **the coordinator's
paper proofs, checked numerically; reviewed by the Scientific Discovery Division
(SCI-REV-0001): the mathematics is sound, the headline below was too broad and has been
narrowed, and one proof step was missing and has been supplied**).  Inside a level set of the
order parameter the known part is a constant, and there are only `n + 1` level sets.  Two
consequences.  First, an elementary inequality — among pairs of binary variables with a
given odds ratio the mutual information is largest when both marginals are uniform; it
is **known** (Hasenclever and Scholz 2013, found for us by the Scientific Discovery
Division; our first version said "may be folklore") —
shows that on every level set sets around one centre are extremal and the exponents are
at most the uniform cube's, with equality at half filling.  Hence, **for fixed samples, and
for algorithms that are told the instance when the instance is a function of the order
parameter, no known part that depends on the configuration only through one order
parameter — ferromagnetic or antiferromagnetic, with any number of phases — has a larger
exponent than no known part at all, and without a field and with one phase these two
exponents are exactly the uniform cube's** (this settles what (viii) had left numerical).
For adaptive algorithms without a hint — the third exponent, the small one on the cube —
the comparison is proved for ferromagnets and for fields only ((viii), (v)); otherwise it
is a conjecture: an antiferromagnet without a field is proved to be at least as hard as
the cube, and at most as hard as the cube is for fixed samples.  (Our first version said
"makes certification harder than no known part at all … changes no exponent" without
these restrictions; pointed out by the Scientific Discovery Division in its review
SCI-REV-0001.)  This is a statement about two-letter alphabets: with three
or more letters it fails at small slopes — a known part that removes letters can make
the problem harder (numerical, given §11.26: below the slope `ln 2` the two-letter site has
the larger exponent at vanishing accuracy; which known part is the hardest is open — not
always a uniformly weighted sub-alphabet, by an example of the Scientific Discovery
Division).  Second, algorithms reduce to level sets: keep a bracket per
level set and always refine the one with the largest weighted upper end; a level set is
then examined only as closely as its distance from the maximum requires (deterministic
core machine-checked, `SliceRefinement.lean`).  Still open: the adaptive exponent on a
single level set (conjectured to be the hinted one, as on the cube), and the exact
adaptive exponent when perturbations that change the order parameter matter.
(xi) *Heteropolymer product landscapes* (theory report §11.26; workstream W,
`docs/workstreams/W_REPORT.md`; **paper proofs — the upper bounds by transfer of the
two-letter proofs — re-computed by the coordinator with an own implementation; the two
main theorems reviewed by the Scientific Discovery Division with independent
replication (SCI-REV-0005): nothing false; two gaps in the written proof of the adaptive
upper bound — the isoperimetric statement it rests on was stated in the workstream's
report only, and a uniformity over compositions was asserted, not proved — both closed
in the theory report; its twelve minor findings corrected; the nested algorithm has
never been simulated**).  The setting the certificate formats were built for, except
that the known part is restricted to single-site terms (the formats allow pairwise
ones): a fixed
sequence of
site types, any number of states per site, envelopes that need
not be symmetric.  All three exponents come from one function, and the kinds of sites
combine through a common *slope*, not at a common accuracy (their exponents do not add).
**The single-site ingredient is a classical object: a Rényi capacity of the channel that
sends an extreme allowed perturbation of the site to the site law it produces.
Asymptotically, at extensive accuracy and in the worst case over the class, a fixed
sample of `e^{nθ}` evaluations certifies the accuracy rate given by the sphere-packing
exponent of that channel at rate `θ`; adaptivity — or a hint, at the hardest instance —
gains exactly `θ`, for rates `θ` below the fixed point `h` of that exponent** (beyond it an
adaptive algorithm reaches every extensive accuracy; the range and the mode were missing
in our first version — a correction of the review).  Three
things that hold for two states fail beyond: the site function need not be concave, a
field does not always help, and the uniform site law is not always the hardest — a
uniform site with many equivalent states behaves, at vanishing accuracy, like one with
about `e^{u/2}` states; and at small slopes a three-state site with one rare state is
harder than the two-state cube (by `0.03 %` at slope `0.5`; found by the reviewers), although
no site law exceeds a universal ceiling — `u²/32` at vanishing accuracy, for slope `u` —
which the two-state cube attains to leading order.  Machine-checked here: the general
inequalities behind the every-`n` lower bounds (the product step for several kinds of
sites is on paper) and the two
elementary steps behind "the hardest instance is the Rényi centre" (`RenyiCentre.lean`).
(xii) *Evaluations together with local ensemble-averaged data* (exact low-order marginals
of the ensemble — an idealisation of local experimental data; theory report §11.27; a question
of the Scientific Discovery Division, which proved the adaptive case).  On the cube class,
knowing all `k`-body marginals of the true ensemble exactly changes neither the adaptive
nor the non-adaptive exponent, for every fixed `k`: the hard instances can be symmetrised
over a code so that no `k`-body statistic sees them.
(xiii) *Observable free energies* (theory report §11.28; a question of the Scientific
Discovery Division; **the coordinator's paper proofs, the certificate half machine-checked;
reviewed and replicated by that division — it stands; for envelopes of a special
("separable") form it is the classical range of a posterior odds in robust Bayesian
analysis, and the theorem extends that to envelopes with the triangle inequality**).  Everything above is about the total `ln Z`, which
no experiment compares with; what is measured are free-energy differences between
macrostates, `−ln[Z(A)/Z(B)]`.  Their exact range over the residual class has a dual
description: the largest ratio is the least factor by which the weight of `B` must be
scaled so that it can be *shipped* to `A`, when delivering a unit from a state `z` to a state
`y` costs `e^{d(z,y)}` units — and any such shipping plan is a certificate (`MacroRatio.lean`).
Only the envelope constraints from `B` to `A` matter.  Closed forms: for the two sides of
a threshold of an order parameter the extremal perturbation is the strongest uniform
field, so the free-energy difference between the two halves of the cube is uncertain by
`±n·ln cosh(u/2)`; a macrostate defined by one coordinate reduces to that site for
independent sites and has a site-by-site certificate for pairwise known parts; and at
large sizes the range is a max–min of transport costs and rate functions.  For known
parts without frustration (submodular ones) and macrostates that are monotone in the
state, the two extreme uniform fields are extremal for every such pair of macrostates —
the Scientific Discovery Division's theorem, machine-checked by it, its Lean file adopted
here (`MonotoneSandwich.lean`).  Nothing is said yet about how many evaluations narrow the
range.
(xiv) *Evaluations together with local data when there is a field* (theory report §11.29;
**the theorems are the Scientific Discovery Division's; our first version had two
conjectures in their place, one true for a different reason and one with a wrong formula
and two wrong numbers — `docs/DEAD_ENDS.md` D56**).  Knowing all one-body averages of the true
ensemble exactly changes neither class exponent (the lower bounds hold for every system
size): the hard instance
is a mixture of two simple ensembles whose averages already equal those of the same
mixture with a hidden well.  At a *given* instance — the known part itself — the same data
do exclude wells: a few per cent of the exponent for weak fields, most of it for strong
ones (a bracket; the exact value is open).
(xv) *When the remainder is small in a typical norm* (theory report §11.30; a request of
the Scientific Discovery Division after its measurements on force-field terms;
**elementary, partly machine-checked in `BoxClass.lean`, not refereed, no novelty claimed
beyond the placement**).  If the energy is a known function whose ensemble can be sampled
exactly plus a remainder with pointwise bounds, the number of evaluations that certifies
the free energy, with the instance as a hint, is the Boltzmann factor of *how far below the
known function the truth
may lie* — a free-energy distance in `k_BT` — divided by the accuracy (without a hint the
worst case is of the order of the Boltzmann factor of the width of the class divided by the
square of the accuracy).  **The system enters
only through that distance, not through its number of states or variables**; for a
remainder that is a sum over a growing system the distance grows with it, so the
exponential is moved into the right coordinate, not removed (our first statement of this
result said "does not depend on the size of the system", which the Scientific Discovery
Division rightly criticised).  The upper side of the free energy (a mean) is cheap.
Inside such a class the floor is the one assumption that sampling cannot replace — a
constant fitted on samples is not one, and the usual "mean plus two standard errors" is
not a certificate; ground states do not share the benefit.  Two additions are that
division's (re-derived and tested here, not machine-checked): with a certified *variance*
of the remainder next to a one-sided floor the free energy is bracketed with no
exponential bill at all (Bennett's inequality), and the floor is the end of a family —
an a-priori bound on a Rényi or Kullback–Leibler divergence of the true ensemble from the
model can take its place at a price in the accuracy, while the root-mean-square error
that a fit reports certifies nothing on its own.  On that division's enumerated
force-field instances the prices range from negligible to astronomically large and are
not predicted by fit quality; none of those numbers is a certificate.  Its search of the
literature then showed that every ingredient of this item is in print (Hoeffding's
inequalities of 1963; the stopping criterion of provable partition-function algorithms;
a paper of 2026 on partition functions under divergence bounds) and that the
statement with a hint, as a theorem, was not found; and it exposed a gap of ours — near
the floor of the class the cost comes from the *ceiling*, a term our first statement
lacked and which is now machine-checked.  Three additions of our own followed: at a flat
instance a hint is worth nothing, in general it removes a variance term; for an energy
sandwiched between two models that can be sampled, sampling in proportion to the width
of the sandwich certifies the free energy without a hint; and a free-energy *difference*
between two macrostates costs the larger of the two macrostates' own distances to the
floor — independent of how rare they are, possibly far more than the free energy of the
whole.
(xvi) *What a certificate of a real free energy looks like* (theory report Theorems 11.18a,
11.18d; the Scientific Discovery Division's workstreams P2 and P3).  That division measured
that a solvent term in rotamer variables is pairwise up to small remainders and then
built, for a twenty-residue model peptide on an extended backbone, a bracket for the
free energy from 87 441 evaluations out of `3.5·10⁹` states: evaluate the many-body term on
a Hamming ball around an anchor, bound what lies beyond by proved constants, and sandwich
the energy between two chain models.  Our part is the combinatorial core, machine-checked
at its request: the error of the anchored expansion of any order is an explicit sum of
mixed differences anchored at the reference, site penalties cover it, and — a negative
result — no deterministic procedure can do with fewer evaluations than the ball contains
unless the lower-order terms are bounded in advance.  Everything else in that certificate
is the division's paper proofs and unreviewed code, it is relative to a force-field
model, and it fails for helices and charged side chains.
(xvii) *Barriers* (theory report §11.31; the Scientific Discovery Division's idea and
statements, its Lean file adopted, a tree checker of ours machine-checked).  A lower
bound on the barrier between two configurations is a cut whose wall is certified by the
kernels that already exist; the same cut with partition sums bounds how long a sampler
stays trapped.  Negative results of that division come with it: no transfer matrix for
barriers exists, and discrete rates are relative to the move set.
(xviii) *When the known part itself has interactions along the chain* (theory report
§11.32; our workstream Y, examined by our referee R11 and by the Scientific Discovery
Division).  Everything above about exponents is for known parts whose sites are
independent.  For a nearest-neighbour chain as known part two exact reductions to products
of blocks give a limit with monotone brackets, and a lower bound holds for every
algorithm at every length.  For the simplest such chain the cost exponents are **not**
those of independent sites, in either direction: where the uncertainty per site is weak
they are larger — to second order by the structure factor of the chain, i.e. by its
cooperative response — and where it is strong two of the three are smaller, because the
coupling removes hiding places; the accuracy threshold rises throughout.  Our own first
summary said "an interaction raises the exponents"; the direction at strong envelopes
was found by the other division's review.  One synthetic two-state model, brackets
rather than formulas, paper proofs re-derived by two reviewers; machine-checked is the
lower bound for every algorithm around an arbitrary reference measure, nothing else.
(xix) *Certificates as dual solutions* (theory report Proposition 11.18b(e); proposed and
measured by the Scientific Discovery Division, soundness machine-checked here).  The
row-sum condition for "the reference is the minimum for every admissible remainder" has
a sharper form in which every site, in every state, takes a share of each pair it belongs
to; such shares exist exactly when the reference solves the pairwise linear relaxation —
they are its dual solution — and checking them is additions and comparisons on tables.
On that division's instances they certify every case in which the exact criterion holds.
One of our statements about domains with excluded pairs of states was false and was
corrected by its review (completeness of shares needs a product domain).
(xx) *What the evaluations of a certificate from a Hamming ball are paid for* (theory
report Theorem 11.18d, Propositions 11.18e, 11.18f, 11.113a; the questions, the share
forms and a decisive correction are the Scientific Discovery Division's).  Constants of
order `m` can be charged to the sites of each subset, to its pairs, to its triples, and
so on down to the subset itself — each level a smaller penalty than the one before,
state by state — and at each level they may be allocated freely: all machine-checked.
Which level and which allocation give the narrowest bracket *without sampling* depends on
the ensemble (charge every constant to the sub-pattern that is least often off its
anchor).  But in *evaluations* none of this matters: proposing states from any solvable
share model and evaluating the energy only with the ratio of the inner to the outer
width as probability reaches the bracket of the innermost level at that level's own
price.  The ball itself cannot be undercut by a deterministic certificate; our claim
that it cannot be undercut by a randomised one either was **false as written** — a
handful of random evaluations give a valid but useless bound, as that division's review
showed with a machine-checked core — and survives only on one site and, as a
conjecture, for a bracket of prescribed width.  Paper proofs and small synthetic tests
for the sampler and the allocation; nothing run on a real energy term by us.

(xxi) *Nesting by certified cost; a rate machine-checked by a reviewer; one side of a
sandwich at a time* (theory report §11.19 remark (1b); the remark after Theorem 11.53;
Propositions 11.113b and 11.18b(e)).  The cost bound of the nested adaptive algorithm
is monotone in the cost bounds of the procedures it calls, so if every step is served by
the procedure with the smallest *certified* cost, a further level can never raise the
certified bound — and with that rule three levels are certified below the worst case
found for two levels from four thousand sites on (exact evaluations of the bound by the
coordinator; a design chosen on the benign instance had shown no certified gain;
reviewed and replicated since — item (xxii), which corrects what that comparison is).  The rate `τ_k − h ≤ c₁/(k + c₂)` at which the level recursion approaches the
hinted exponent is machine-checked for the cube — by the Scientific Discovery Division,
whose review also found one proposition of ours false as worded (the small-slope law
for chains needs a symmetric envelope; a hypothesis lost when its statement was
adopted) and twelve errors of record, all corrected.  What a floor alone and a ceiling
alone certify is a proposition now: without evaluations the ceiling is the safe bound
and the floor the one that can lose arbitrarily much; as samplers it is the reverse —
from the floor both sides can be bought, at the price of the floor's own loss, and
from the ceiling the upper side cannot be bought at all.  The certificate kernel has a
domain-split rule and a soundness theorem for instances that store each pair table
once, both asked for by that division for its "shares at the leaves" certificates.

(xxii) *The sub-exponential term of the adaptive cost; two reviews applied; one order of
the sites per term* (theory report Theorem 11.58a and Lemma 11.55(d); §11.19 remark (1b);
Propositions 11.18f, 11.113a; Theorem 11.18d(a″), (d′)).  Without a hint, adaptive
algorithms on the cube class need between `exp(n·h − O(1))` and
`exp(n·h + O(√(n ln n)))` evaluations at every bounded accuracy: an explicit schedule of
about `√(n/ln n)` nested levels, chosen by certified cost, whose levels are of two kinds —
most of them run at a large accuracy with an exponentially large closure threshold and
lose only a polynomial factor (a new lemma), and the few that work at a bounded
threshold lose `e^{O(√n)}` with summable constants.  Our earlier text had called `n^{3/4}` the
heuristic limit of the method; that was wrong.  A paper proof by a workstream,
re-derived by the coordinator and refereed (R12: no major finding; every statement
re-derived and tested with independent code); it rests on the refereed but not
machine-checked level theorem, used far from where that theorem was simulated, and its
design is not competitive at any size where it can be evaluated.  The Scientific Discovery Division reviewed and replicated the
certified third level of item (xxi) — the rule holds, all 159 certified numbers were
reproduced with independent code — and found that five of the two-level numbers it was
compared with belonged to another design; **the comparison that needs neither a search
nor a model shows three levels certified below the exact cost of two levels from
sixteen thousand sites on, not four thousand.**  Its second review found nothing false
in our statements on randomised certificates, allocations and nested samplers, and
twelve conditions to add; the sampler's bound lost a factor two, and the allocation
rule "charge the most frozen site" now has its range of validity (safe for one end of
the bracket, and for the other only while a penalty stays below the free-energy cost of
its site), the structure behind it (the core of a convex game; its greedy vertex is
machine-checked by that division) and a lower bound that no site allocation can beat.
At that division's request the remainder identity of the anchored expansion is
machine-checked with a separate order of the sites for every term — which removes a
maximum over the states of a term's host sites, for at most `m` hosts and not for
`m + 1` — together with the anchored split of a pair table; and a lemma bounds what a
bound that ignores the signs of charges loses on a cluster with a net charge.
(xxiii) *The rate of the nested levels; what the nested algorithm needs in general; an
audit of every assumption* (theory report Theorems 11.53a, 11.53b, §11.33;
`docs/ASSUMPTION_AUDIT.md`; under the research owner's directive on generality of
26 November 2026).  **The exponent of `k` nested levels at accuracy zero is
`h + (2π²h²θ_hint″(0) + o(1))/k²`** — `0.641·a/k²` on the cube at `u = 1` — for every convex
non-adaptive exponent function with a smooth, strictly convex fixed point; with a kink
there the rate is `1/k`, so the general bound cannot be improved over all convex pairs.
One level acts on *lines* through a one-dimensional map that is jointly convex and has
a saddle-node exactly at the hinted exponent; the lower bound is the slow passage of an
orbit through that bottleneck (line lemma machine-checked); the upper bound needs a
minimax theorem — a *convex* family of lines moves line by line, a non-convex one does
not — and a convex sub-solution cut from the orbit curves.  For exponent functions with
slope at most one at zero the recursion is solved exactly by those curves; for the
Gaussian pair the lower bound is `1/(4cos²(π/(2k+1)))` in closed form.  A paper proof by
the coordinator (the workstream commissioned for it produced nothing), refereed
internally by two independent referees with their own code — no error of substance; a
statement about the *analysis* of nested algorithms at the level of exponents: no cost
at finite size follows from it yet.  **What the nested algorithm needs** was extracted
by a workstream and refereed: it works for an integrand on any probability space with
two *tail functions* (the cube's constants are reproduced exactly), and under a
certified bound on the influence between the blocks of a dependent known part
(dependence costs slope); it **provably gains nothing** on Gauss space with
Euclidean-Lipschitz functions when the coordinates are split into fixed blocks — the
dividing line is whether the envelope is additive over independent parts, not whether
the space is discrete — and with unbounded influence it **returns a false certificate**
(reproduced by the referee in every one of 120 runs).  **The audit**: two independent
readers classified the assumptions of 156 numbered statements with 513 tags (one in five is
load-bearing in the sense that a counterexample exists without it, one in seven is of
unknown status); it found one theorem that had lost a hypothesis when it was adopted
from its workstream (second-order classes below the Curie–Weiss coupling are cheap only
for an *additive* known part: restored, with counterexamples), eight stale sentences
and 47 sentences — almost all in summaries, this file included — that stated more than
is proved; all are corrected and recorded one by one.  The Scientific Discovery
Division's review of the sub-exponential term (item (xxii)) found it proved as stated,
reproduced its numbers from the text alone, and ran the outer loop of its main level
for the first time; its nine minor points are applied.
(xxiv) *The `1/k²` law at finite size; certified exponents of `k` levels; extensive
accuracies; the audit audited* (theory report Lemma 11.58b – Theorem 11.58e, the remarks
after Theorem 11.32 and in Theorems 11.116(e), 11.117(d); `docs/workstreams/Q2_REPORT.md`,
`Z_REPORT.md`, `Z_ADDENDUM.md` with their three internal reviews; `docs/ASSUMPTION_AUDIT.md`
§1a).  **Without a hint, adaptive algorithms on the cube class need at most
`exp(n·h + O(n^{1/3}(ln n)^{2/3}))` evaluations at every bounded accuracy** — the rate `1/k²` of
item (xxiii) turned into a cost — **and at most `exp(n·θ_hint(g) + O((ln n)²))` at an accuracy
`g·n`** (the hinted exponents; lower bounds `n·h − O(1)` and the hinted one).  Three steps.
A workstream removed the `√n` of item (xxii): one level over a family whose certified
cost is a maximum of lines moves every line with an error of five logarithms, and a
chain of levels with short outer blocks returns from a logarithmic to a bounded accuracy
for an additive term that is paid once.  Then every level hands down a *convex family
of lines* instead of one line, and the minimax step of the rate proof makes the family
move line by line; the best such sequence — cap the slopes at one, take the lower
convex envelope of the image — starts at the non-adaptive exponent, needs no restart,
and its top values bound the exponent of `k` nested levels **at every `k`**: exactly at
`k = 2`, by half a per cent too much from `k = 3` on (the true recursion gains from a
positive inner tolerance, which lines handed down one by one do not carry), with the
same limit constant.  Those bounds are computed with interval and exact rational
arithmetic: `0.500411·a`, `0.363301·a`, `0.312792·a`, …, `0.262652·a` at `k = 2, 3, 4, …, 400` for
`u = 1`, against `h = 0.262647·a`.  At a positive accuracy rate the bottleneck of the slope
map is out of reach of the lines that matter, and the exponent converges geometrically
in the number of levels.  As formulas at `u = 1` the new bound is above the non-adaptive
cost at `n = 10⁴` and below every earlier bound from about `3·10⁴` on; evaluated exactly
(certified cost, no run), two levels of the new schedule over the real base at
`n = 50 000` cost `e^{2818}` against `e^{5547}` non-adaptive, with `n·h = 1457`.  Paper proofs —
the workstream's and the coordinator's — refereed internally by three referees with
independent code (no error of substance; 23 findings of wording and numbers applied);
the certified computation and the equality at two levels were added afterwards and are
unrefereed; nothing is machine-checked; the constant in `O(n^{1/3}(ln n)^{2/3})` is about `10.9`
at `u = 1` and the schedule is not a practical algorithm.  **The audit of item (xxiii) was
itself reviewed on a sample** by the Scientific Discovery Division: its tag "false when
removed" can be trusted, its tag "needed only by the proof" could not — two such
hypotheses are needed by the statements (an additive true residual in the covering
sandwich for dense second-order classes, where a boundary member is certified by
`n + 1` evaluations against a bound of `2ⁿ`; homogeneity for the limit along a chain, which
need not exist), four more are of unknown status, and one statement of ignorance
contradicted our own report (the adaptive exponent *is* determined for one family of
interacting known parts).  All corrected; the first was replicated here with a linear
programme of our own.  That division also derived the weak-coupling coefficient of the
chain exponents — the direction in which a nearest-neighbour coupling moves the
non-adaptive exponent changes sign at the slope `1.5055` — which we confirmed by a
brute-force capacity computation and record as its result and an open question.
(xxv) *Consolidation checkpoint (27 November 2026): tail functions beyond the uniform cube;
the nesting section corrected by an outside review; general elimination; halt* (theory
report Proposition 11.124 and §11.33 as corrected; `docs/workstreams/I_REPORT.md`;
`proofs/Frontiers/FactorElimination.lean`; `docs/collaboration/consolidation/theory.md`).  **The
level theorem can be supplied with valid tail functions on any product of sites with a
product measure and an additive envelope**: a two-point recursion over the sites bounds
the measure of neighbourhoods from below (it reproduces Harper's theorem at ball sizes
and, on a biased cube, the balls around the rare vertex; it is attained on exhaustively
enumerated instances), both tail functions follow, the lower one in closed form by an
exact tensorisation, and for a fixed number of slopes on the uniform cube products of
balls are extremal up to polynomial factors — the coordinator's own, **unrefereed**, with
a conjecture (the single-letter potential is inductive up to a constant over `n`) and
four negative results (no Harper theorem for the biased cube in the concentration
regime, exhaustively for at most four sites; D69).  **Three sentences of the nesting
section were wrong** (the Scientific Discovery Division's review with replication,
SCI-REV-0027; the theorems stand): the false certificate under an uncertified influence
has two mechanisms; an influence confined to one hub site already breaks validity at
finite size; for band models the usable rule is to condition on the boundary layer
(D70).  The identity behind bucket elimination and the relaxation of a factor are
machine-checked for arbitrary summands, at the request of the software division.  The
last three unrefereed sections behind item (xxiv) were refereed: one closed form (the
second level of the cube) holds for slopes up to `4.65` only and is corrected; the
certificate script is sound.  **The division then halted under the research owner's
consolidation directive**; nothing is running.

What is *not* established: the guarantees are relative to published inputs (rational tables,
envelope constants, anchor values); certifying envelope constants for a concrete learned residual,
interval evaluation of force-field terms over voxels, and any claim of practical solver
performance are outside the development.  The complexity results are exponents on idealised
classes (product landscapes; for algorithms without a hint only the cube, with a zero known
part, a field, or — with an adaptive algorithm only for ferromagnets, and exact only up
to the junction with the uniform cube — a mean-field known
part, where the comparison with the uniform cube of item (x) is the coordinator's own
proof, reviewed by another division, and covers fixed samples and hinted algorithms
only), with paper proofs wherever the theory report does not name a Lean declaration; the
newest of them — the adaptive exponent — has a machine-checked recursion and bracket but a
paper proof for the number of evaluations, its extension to bounded accuracies is refereed
but has been run with three nested levels only at toy sizes; evaluated at the level of
expectations by the Computational Research Division, a third level as our referee
designed it — its servers chosen at the flat instance — gains little beyond the flat
instance and nothing that is certified, while with every server chosen by its certified
cost the certified bound of three levels is below the exact cost of the two-level
algorithm at the flat instance from sixteen thousand sites on, and below the worst case
found for two levels — a search in a mean-run model, in part for a neighbouring design —
from four thousand (theory report §11.19, remarks (1) and (1b); the coordinator's
computation, reviewed and replicated by the Scientific Discovery Division); the explicit
sub-exponential term `O(√(n ln n))` of Theorem 11.58a is a refereed paper proof for a
schedule that has been evaluated exactly only at depths and sizes where it is not yet
better than the plain bracket; the rate `1/k²` of the nested levels (Theorem 11.53b) is a
refereed paper proof about exponents, asymptotic in the number of levels; the bound
`n·h + O(n^{1/3}(ln n)^{2/3})` built on it (Theorem 11.58e) is a refereed paper proof whose
constants are not effective, whose tops are certified only given two of its own paper
statements, and whose schedule has been evaluated exactly only up to two levels over
the real base and seven over idealised ones; the level theorem on general probability spaces (§11.33)
is a refereed paper proof whose cost guarantee is vacuous wherever no sharp tail
function is known — everywhere but the uniform cube and Gauss space at bounded
accuracy; its
extension to a field as known part is refereed but its nested algorithm has never been
simulated end to end, and its
algorithms are
not practical at any size that can be simulated.  The chain-length independence of profile certificates is a bound, not an
observation: at every enumerated size the certificates grow; the limit theorem of §11.22 is
proved for bridges only and only off an unidentified countable set of accuracies, is a
conjecture for unrestricted walks, concerns one synthetic lattice model, and has been
reviewed by one other division (SCI-REV-0002: no false theorem; its headline reworded).
`docs/THEORY_REPORT.md` §8 lists the limitations, §10 ends with a
one-table summary of what each kind of knowledge about the residual costs, and
`docs/DEAD_ENDS.md` records every claim that was made and withdrawn.
