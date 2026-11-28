# Phase III — existing public molecular-simulation data sets for the combined method

*Priority 8 of directive D-13.  Survey of 2026-11-28 by web search and by reading the pages named in the
last column; one AI session; nothing was downloaded except what §3 says.  "Stated" means stated on the
page read; where only a search snippet was seen the entry says so.  No data set below has anything to do
with the sealed held-out material of the programme.*

## 1. What the method needs from a data set

| | requirement | why |
|---|---|---|
| R1 | for every stored sample, the density ratio of every sampled state and of the target: either the reduced potentials at all states (`u_nk`), or the collective variable together with the bias functions | the label likelihood (free-energy region) and the weights of Theorem M1 |
| R2 | a bound of the density ratio target/mixture on the event, valid on the whole configuration space | the declared bound `B`.  Automatic when all ratios are functions of a collective variable with a bounded range (umbrella sampling); **not** automatic when they depend on energies (alchemical states, temperatures) |
| R3 | draws that are independent, or time series long enough to be thinned, and preferably independent replicates | the hypothesis of the theorem (experiment D) |
| R4 | a reference value for a small probability: a long unbiased simulation of the same model, or an exact computation | without it only usability can be measured, not validity |

## 2. What exists

| data set | content | licence | R1 | R2 | R3 | R4 | read |
|---|---|---|---|---|---|---|---|
| **PyMBAR example `umbrella-sampling-fes`**: χ torsion of valine 111, T4 lysozyme L99A with benzene (Mobley et al. 2007) | 26 umbrellas at 300 K, 501 snapshots each, 0.2 ps apart; torsion time series, centres and spring constants | MIT (repository licence file) | yes | yes | weak: 100 ps per umbrella, one run each | no | repository page; the files themselves (copy on Division 9's branch) |
| PyMBAR example `parallel-tempering-2dfes`: alanine dipeptide, parallel tempering | potential energies and (φ, ψ) by temperature (as described by the older README of the example) | MIT | yes | no (ratios depend on the potential energy) | not known | no | search snippet and repository listing only |
| PyMBAR examples `alchemical-free-energy`, `heat-capacity`, `constant-force-optical-trap`, `harmonic-oscillators` | not described on the page read | MIT | — | — | — | the harmonic oscillators are analytic | repository listing only |
| **alchemtest** (alchemlyb's test data), GROMACS: benzene in water (5 Coulomb + 16 van der Waals windows, 40 ns per window); absolute binding of n-phenylglycinonitrile to T4 lysozyme (11 restraint + 5 + 16 windows, 1 ns and 5 ns); CB7/C3 host–guest, expanded ensemble (32 states, 100 ns and 2 × 50 ns) and replica exchange (32 × 5 ns); water particle (17 + 20 windows, 10 ns per window) | derivatives and energy differences to the other states; `u_nk` stated explicitly only for the water-particle sets | CC0 (stated per data set) | yes where `u_nk` is stored | no | yes for benzene and the water particle (long time series) | no; a long-run estimate can serve as reference for short blocks | documentation pages `gmx.html`, `amber.html` |
| alchemtest, AMBER: BACE (12; 5 + 12 + 5 windows), a solvated small molecule (5 + 12), 1 ns per window | as above | CC0 | not stated | no | weak | no | `amber.html` |
| **mdshare ALA2**: alanine dipeptide in explicit water, unbiased | 3 independent runs of 250 ns, frames 1 ps apart, AMBER ff99SB-ILDN, 651 TIP3P waters, 300 K (ACEMD); coordinates, backbone dihedrals, distances; no energies stated | CC BY 4.0 | no biased states | — | 3 replicates | **yes**, for probabilities of regions of (φ, ψ) of that model | data-set page |
| Zenodo 10220083, "Umbrella sampling" (Aho, Groenhof, Buslaev: convergence issues in umbrella sampling) | one archive of 1.2 GB; the description says input files to run the simulations of the paper; outputs not mentioned; systems not stated | CC BY 4.0 | only after rerunning | — | — | — | record page |
| FreeSolv (hydration free energies) | database, input files; GROMACS energy files for the 2017 update only in the archived version | CC BY 4.0 for the raw-data deposit (snippet) | probably, in the archive | no | not known | experimental values, which test the force field and not the statistics | search snippets only |
| Zenodo 29617 (adenylate kinase potential of mean force), Zenodo 7567882 (MEMENTO) | WHAM output; four systems | not read | no per-window time series stated | — | — | — | search snippets only |

Not found in this survey: any public data set of umbrella sampling with stored collective-variable
time series, replicates, **and** an unbiased reference of the same model.  A record of the University of
Stuttgart with "time series of collective variables" for umbrella sampling and double decoupling
appeared in a search snippet; its page was not opened.  D. E. Shaw Research's long trajectories are
distributed on request and were not considered public.

## 3. What was used, and what each set can decide

* **Used now** (experiment E, `experiments/eng/phase3/exp_e.py`): the valine torsion set.  It is the only
  set found that satisfies R1 and R2 as it stands.  It cannot decide validity (no reference), and its
  100 ps per umbrella make it a hard case rather than a typical one.
* **Free-energy regions on real time series** (Division 9's subject, and the input of Theorem M1):
  alchemtest's benzene and water-particle sets have 10–40 ns per window; a region computed from short
  blocks can be compared with the estimate from the full length, which gives an approximate R4 for
  free energies.  This is the "replay" route (b) of ENG-RES-0021; R2 fails, so the rare-event
  certificate itself cannot be evaluated on them without an additional bound on the energies.
* **A reference for rare torsion regions**: mdshare ALA2.  Two uses, neither carried out here.
  (i) As an *exact finite population*: the 750 000 frames with uniform weights are the target, tilted
  weights `exp(−bias_j(φ, ψ))` define window states exactly, and draws with replacement are exact
  independent draws — an enumerable model with a real two-dimensional free-energy landscape.  It tests
  the method on realistic geometry, not on realistic sampling.  (ii) As the reference of a new, small
  umbrella-sampling simulation of the same model — the proposal of `PROPOSAL.md`; differences of
  thermostat, cut-offs or code between the reference and new runs would have to be controlled, since
  they act as an energy-model error.
* **Convergence failures of umbrella sampling in practice**: the input files of Zenodo 10220083 are a
  ready-made set of cases in which a hidden slow coordinate defeats the sampling hypothesis; using them
  needs new molecular dynamics.

*Added at the end of the checkpoint.*  Experiment E was run (`REPORT.md` §5): on the valine torsion set the
certificate is 78 to 7 000 times the estimate or abstains, 10 to 25 times with a sub-ladder chosen by the
pilot.  Division 9 carried out the replay of free-energy regions on three `alchemtest` systems (benzene in
water, two legs; ethanol in water): block against rest, 24 comparisons, its region and the standard
intervals both covered in 24 of 24 (its `PHASE3_REPORT.md` §5); the data are too short to replay
allocations.  The finite-population use of mdshare ALA2 is stage 0a of `PROPOSAL.md`; it was not carried out.

## 4. Conclusion

No existing public data set meets R1–R4 together.  The method can be *run* on public umbrella-sampling
data today (experiment E), and its free-energy ingredient can be replayed on public alchemical time
series; its *validity under real sampling* cannot be decided from existing data and needs either the
finite-population construction on mdshare ALA2 (independent draws only) or new simulations of a small
system with a matching unbiased reference.

## Sources

* PyMBAR examples: <https://github.com/choderalab/pymbar/tree/master/examples>
* alchemtest documentation: <https://alchemtest.readthedocs.io/en/latest/gmx.html>,
  <https://alchemtest.readthedocs.io/en/latest/amber.html>; repository <https://github.com/alchemistry/alchemtest>
* mdshare alanine dipeptide: <https://markovmodel.github.io/mdshare/ALA2>
* Zenodo 10220083: <https://zenodo.org/records/10220083>
* FreeSolv (search snippets only): <https://escholarship.org/uc/item/2wm8n1xd>,
  <https://ftp.mi.fu-berlin.de/pub/cmb-data/bgmol/tmp/FreeSolv/README.md>
* Zenodo 29617 and 7567882 (search snippets only): <https://zenodo.org/record/29617>, <https://zenodo.org/record/7567882>
