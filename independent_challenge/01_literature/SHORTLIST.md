# Literature investigation and ranked shortlist

Written 2026-11-29 (committed 01:13 US Eastern) by the independent research session, **before** the main
proof work.  Everything here was produced by an AI session.  "Read in full" means the session read a text
conversion (`pdftotext -layout`) of the PDF from the publisher or arXiv; "sections read" names them;
"search summary" means only the summary returned by a web search was seen.

## 1. What was inspected, and how

| # | source | how inspected | used for |
|---|---|---|---|
| S1 | G. Ducloz, A. Shalaby, D. Woods, *Algorithmic hardness of the partition function for nucleic acid strands*, DNA 31 (2025), LIPIcs 347, 1:1–1:23, doi:10.4230/LIPIcs.DNA.31.1; full version arXiv:2506.19756v1 (24 Jun 2025; one arXiv version) | arXiv PDF, **read in full** (29 pages, including Appendix A) | the open problem; definitions; Theorems 20, 22–24, 32, 33, 37, 38 |
| S2 | A. Shalaby, D. Woods, *One partition function call to rule them all: Efficiently computing the equilibrium (energy) landscape of multiple nucleic acid strands*, arXiv:2611.27945v2 (v1 20 Nov 2026, v2 23 Nov 2026), cs.DS, 51 pages | arXiv PDF: **abstract, §1 (all subsections including §1.5 Future work), Table 1, start of §2 read**; the rest searched for the words *magnif-*, *red*, *grey*, *fixed temperature*, *hard*, *open* | whether S1's question 3 was resolved (it was not: see §3) |
| S3 | A. Condon, M. Hajiaghayi, C. Thachuk, *Predicting minimum free energy structures of multi-stranded nucleic acid complexes is APX-hard*, DNA 27 (2021), LIPIcs 205, 9:1–9:21, doi:10.4230/LIPIcs.DNA.27.9 | publisher PDF: **§2, §4, §5, §6, §7 read**; §3 (string designs) and the appendix skimmed | the construction behind S1 Theorem 37; the energy model with several complexes |
| S4 | T. Reinhart, G. De les Coves, *Going deep, reaching further: What can Boltzmann machines efficiently represent?*, arXiv:2610.39731v1 (29 Oct 2026) | arXiv PDF: **Appendix, Lemmas 41–43 with proofs read** (found by a prior-art search for the technique, see §4) | prior art for decoding an exact partition function from one high-precision value by a transcendence measure of `e` and lattice reduction |
| S5 | P. L. Cijsouw, *Transcendence measures of exponentials and logarithms of algebraic numbers*, Compositio Math. 28 (1974) 163–178 (Numdam) | scanned PDF: **§1, §2 (statements of Theorems 1, 2) and the last page of the proof of Theorem 1 read** | the transcendence measure `exp(−C N²(N + log H))` of `e^α`, `α ≠ 0` algebraic |
| S6 | S. Fischler, T. Rivoal, *A new transcendence measure for the values of the exponential function at algebraic arguments*, arXiv:2502.17992v1 (25 Feb 2025) | arXiv PDF: **abstract, §1, statement of Proposition 1 and §3 examples read** | an independent restatement of S5 Theorem 1; explicit constants |
| S7 | MetricChain archive at `fe9f58c`: `consolidated/00_MASTER_INDEX.md` (read in full); complexity division `OPEN_PROBLEMS.md`, `PRIOR_ART.md` (read in full), `STRANDS_NN_HARDNESS.md` (§§0–2, 4–5 read), science workstream `ws_R20/NOTES.md` (literature part) | local files | the archive's own record of S1/S2 and its formalisation "A3′" of the fixed-temperature question, registered there as "OPEN; no approach" |
| S8 | the four phase-2 branches (`research/phase2-foundations`, `-adaptive-hierarchy`, `-certified-inference`, `-certified-mbar`) | lists of files added relative to the theory head, titles only | none of their new documents concerns nucleic-acid complexity; **not used** |

Limitation recorded at the time: until about 00:25 the session's network policy blocked `arxiv.org` and
`drops.dagstuhl.de`; the research owner then opened network access and S1–S6 were downloaded directly.

Web searches (2026-11-29; "ext" = extended mode):
1. (ext) title of S1 + "magnification", "open questions" — S1 only.
2. (ext) title of S2 + "magnification", "future work" — S2 abstract and its §7.5.
3. (ext) S1 authors + "#P-hard", "magnification", "red arrows", "without magnification", "fixed temperature", 2026 — S1, S2; nothing resolving question 3.
4. (ext) "partition function" "#P-hard" "fixed temperature" RNA/DNA secondary structure, interpolation, 2025–2026 — nothing relevant.
5. (ext) "transcendence measure" "partition function" "#P-hard" lattice reduction LLL — **found S4**.
6. (ext) Cijsouw's title — S5, S6.
7. (ext) multi-stranded "pseudoknot-free" NP-hard "3-PARTITION"/"bin packing" base pair maximization homopolymer — S1, S3 and the 3-partition literature only; no bin-packing reduction for the base-pair model found.
8. (std) HP-model approximability; (std) Michelen–Perkins and non-repulsive potentials; (std) query complexity of normalising constants — used only for the shortlist below.

A failed search is recorded as a failed search, not as evidence of novelty.

## 2. Ranked shortlist

Criteria (the owner's): explicitly posed in credible published research; still unresolved; consequences for
computational biophysics; a precise statement; attackable by mathematics; room for original technique;
respectable if resolved.  The last column is this session's judgement of the chance of a rigorous,
non-trivial result within the bounded resources (hours, not weeks).

| rank | problem | where posed | status found | significance | odds here |
|---|---|---|---|---|---|
| **1** | **Remove energy magnification from the thermodynamic reductions** (`#SSEL ≤ PF`, `dMFE ≤ dPF`, `PF ≤ dPF`): equivalently, in the hard settings, hardness of the partition function **at a fixed temperature** | S1 §1.3, Future work 3 (peer-reviewed, DNA 31) | not addressed by S2 (Nov 2026), which instead builds a *magnifiable* algorithm and uses magnification `α = Θ(N)`; no other resolution found; registered in the MetricChain archive as open with "no approach" | the published #P-hardness of the partition function needs the temperature (or a scaled energy model) as part of the oracle's input; practitioners compute at one temperature with one parameter table | **good**: a concrete attack exists (see the frozen statement, §8) |
| 2 | NP-hardness of minimum free energy in the nearest-neighbour model for unboundedly many strands or one strand with pseudoknots, and the counting versions | S1 §1.3, Future work 1 | the MetricChain complexity division has an internally reviewed, unpublished answer for a class of energy functions (its B1); the pseudoknotted half is ill-posed (the model has no pseudoknot energy rule) | high | low headroom here: an answer already exists in the archive |
| 3 | Dependence on the number of strands beyond `(c−1)!`; polynomial time for more than `O(1)` strands | S2 §1.5, Future work 3–4 | S2 is one week old; the archive claims `3^c` and bounded-species results (its B3), unpublished; fixed-parameter tractability in the number of species open | algorithmic, practical | moderate, but mostly engineering of dynamic programmes |
| 4 | Drop the logarithmic-precision assumption for loop energies in the nearest-neighbour model | S1 §1.3, Future work 4 | no resolution found | narrow | moderate; related to the arithmetic ideas of problem 1, kept as a possible by-product |
| 5 | Approximability of the HP lattice protein model (ratio 1/4 Hart–Istrail 1995, 1/3 Newman 2002 on the square lattice; PTAS or APX-hardness unknown) | long-standing; search summary only | open as far as one search shows | high, classical | low: decades of attempts |
| 6 | Extend the recursion-based analyticity bound for classical gases (Michelen–Perkins 2020/2023, repulsive potentials; He 2024, locally stable with hard core) to stable potentials such as Lennard-Jones | implicit in those papers; search summary only | open as far as one search shows | high for molecular thermodynamics | low in the time available (hard analysis) |
| 7 | Tight query complexity of estimating normalising constants / sampling log-concave densities | Ge–Lee–Lu 2020; Chewi et al.; search summary only | active area | high for sampling theory | low: crowded, and partly overlapping the archive's own query-complexity line |

Not shortlisted: certified MBAR / free-energy estimation questions (the phase-2 branches are working on
them; a separate branch would duplicate that work).

## 3. Evidence that problem 1 is unresolved (as of 2026-11-29)

* S2 (the authors' own follow-up, 23 Nov 2026) states in its abstract "We asked whether there is a
  generalised magnifiable partition function algorithm [DNA31, 2025], which we answer here in the
  affirmative" — that is S1's Future work **2**, not 3.  Its footnote 6: "Results in this paper use only
  three values α = 0, α = 1, α = k_B T N/ε = O(N)".  Its Table 1 still lists, for unboundedly many strands,
  "#P hard [16]" with the caption "negative/hardness results in the simpler base pair matching (BPM)
  model [5, 16]".  Its own list of future work (§1.5, four items) does not mention removing
  magnification.  So the follow-up makes magnification *more* central and leaves question 3 untouched.
* Searches 1–4 above found no other paper addressing it.
* The MetricChain complexity division formalised the hard-setting version as its problem A3′ and closed
  with "Open; no approach" (`06_biological_complexity/docs/complexity/OPEN_PROBLEMS.md`, A3;
  `RESEARCH_LOG.md`, last entry).

## 4. Prior art found for techniques that bear on problem 1

* **S4, Lemma 42** (Oct 2026, preprint): for an Ising model at inverse temperature 1, a rational
  approximation of the partition function to additive accuracy `2^{−poly(n)}` allows polynomial-time
  recovery of the whole vector of level degeneracies, by Cijsouw's transcendence measure for `e` (S5) and
  the LLL algorithm.  The same argument applies, word for word, to any energy model with polynomially
  many integer levels at a temperature whose Boltzmann factor is `e^α`, `α ≠ 0` algebraic.  **Any use of
  this idea for problem 1 is an application of a published technique and must be labelled so.**
* S3/S1: the only published hardness reduction for the base-pair model with many strands is from
  3-dimensional matching, with code-word domains; S1's Theorem 37 shows it weakly parsimonious and says
  "Since this reduction contains many details, we do not recall all of them here".
* Interpolation with gadgets at a fixed parameter value is the classical route to fixed-parameter
  hardness of partition functions (Valiant; Jaeger–Vertigan–Welsh; Jerrum–Sinclair — from memory, not
  re-read).  S1 itself points to the Ising dichotomy (its reference [14]).

## 5. Selection

**Primary problem: number 1.**  Exactly one problem is selected; problems 2–7 are not pursued.
The frozen statement is `../02_problem/FROZEN_PROBLEM_STATEMENT.md`.

## 6. Addendum (2026-11-29, after the independent prior-art assessment)

Sections 1–5 above are the state of the literature study when the problem was selected and are left
unchanged.  The independent assessment (`../06_reviews/PRIOR_ART_ASSESSMENT.md`: 38 web searches, about
45 database queries, 27 sources, each with its level of inspection) found the following sources that
the first study did not cite or cited only generically "from memory".  They do not change the
selection — no source states or proves the selected question — but they change the attribution of the
techniques, and Part I §11 and the manuscript now cite them.

| source | relevance | how inspected (by the assessor; quotations re-checked by us) |
|---|---|---|
| L. G. Valiant, *The complexity of enumeration and reliability problems*, SIAM J. Comput. 8 (1979) 410–421, reductions 3, 6, 10, 14 | pendant vertices + interpolation in their number (ancestor of the probe strands); chains simulating weights and multiplicities (ancestor of the length scaling) | sections; pp. 415–416 as page images |
| M. Jerrum, *Two-dimensional monomer-dimer systems are computationally intractable*, J. Stat. Phys. 48 (1987) 121–134 | same devices; "hard for any fixed rational number z" | sections |
| A. Sinclair, lecture notes CS294 *Partition Functions*, note 2 (Theorems 2.4–2.6); M. Jerrum, *Counting and Markov chains*, Prop. 7.7 | blow-up, dominance, truncation; matching polynomial #P-hard at every fixed `λ ≠ 0` | sections (class notes, not refereed) |
| R. Curticapean, arXiv:1607.08192 (ESA 2016), §1.3 | apex vertices count `k`-defect matchings with a factor `k!` (a common pool of auxiliary vertices) | section |
| L. A. Goldberg, M. Jerrum, arXiv:cs/0605140, §3 (after Jaeger–Vertigan–Welsh 1990) | stretching and thickening; a `k`-thickening is magnification by `k` performed on the instance | section; Jaeger–Vertigan–Welsh itself not opened |
| A. Condon, M. Hajiaghayi, C. Thachuk, DNA 27 (2021), pp. 9:11–9:13 | sequence design `Trm = G^E` / `C^E`, `Sep = A^{6E}` / `T^{6E}`; "or a pseudoknot would form" — the wall principle | sections; two pages as images |
| K. Boehmer, S. Berkemer, S. Will, Y. Ponty, WABI 2024 (Theorem 19) and Algorithms Mol. Biol. 2025 | multi-strand MFE is NP-complete for repeat strands by a reduction from a numerical partition problem, in an energy model with association and multiloop terms | §4.3 in full |
| J. Maňuch, C. Thachuk, L. Stacho, A. Condon, energy barrier problem (Natural Computing) | 3-PARTITION in a base-pair-model hardness proof | search only |
| E. Demaine et al., DNA 30 (2024), Theorem 23 | domain-level model: counting structures of a given energy is #P-complete via bipartite matchings; fixed-temperature hardness there follows from the classical results | sections |
| J. Bosboom et al., arXiv:1803.01176 (Graphs Combin. 2020) | Numerical 3-/4-dimensional matching strongly #P-complete (counting versions of the Garey–Johnson chain) | search only |
| A. Shalaby, D. Woods, arXiv:2407.09676 (ICALP 2025), §1.3 | poses: "are there settings where partition function, or problems counting numbers of structures, are #P-complete?" | section |

Not accessible to either search: R. B. Lyngsø, ICALP 2004 (known only through [DSW]'s description);
the theses of M. Hajiaghayi (UBC 2017) and of A. Shalaby (Maynooth, defended November 2026, "to
appear"); Google Scholar's lists of citing works.
