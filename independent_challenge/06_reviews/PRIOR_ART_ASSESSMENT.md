# Prior-art (novelty) assessment — fixed-temperature #P-hardness of the multi-strand base-pair partition function

Date of the searches: 2026-11-29.  Written by an AI session acting as an independent, sceptical assessor; read
by no human.  The assessor did **not** check the mathematics of the result; this document is only about
where the result or its ideas already appear in the literature.

**Rule used throughout: a failed search is reported as a failed search.  It is not evidence of novelty.**

What was assessed (as stated by the requester, cross-read against
`04_proofs/PART_I_fixed_temperature_hardness_BPM.md`, which I read in full only to know the exact
statements; I did not rely on the literature claims in `01_literature/SHORTLIST.md` — I downloaded the
sources again and checked them myself):

* **(1) Main claim.**  For every fixed `x > 0` (also `x = 1`), computing
  `Z_x(s) = Σ_{S unpseudoknotted} x^{|S|}` for a multiset `s` of DNA/RNA strands (base-pair matching model,
  unbounded number of strands) is #P-hard.
* **(a)** "wall" construction, direct reduction from 3-PARTITION; **(b)** "probe strands";
  **(c)** "entropic magnification"; **(d)** transcendence measure of `e` + LLL (already known to the
  requester from Reinhart & De les Coves, arXiv:2610.39731, Lemma 42).

Verdict vocabulary: **found in print** / **closely related result found** (difference explained) /
**not found (failed search)**.

---

## 0. Verdicts at a glance

| item | verdict | closest prior art (details in §3) |
|---|---|---|
| (1) main claim, all fixed `x > 0` | **not found (failed search)** | Ducloz–Shalaby–Woods (DSW) Thm 38: same model, but the oracle is called at `N` different temperatures; they list removing this as open |
| (1), sub-case `x = e^α`, `α ≠ 0` algebraic | **closely related result found** — not stated in print, but a direct corollary of two printed results (DSW Thm 37/38 + the method of Reinhart–De les Coves Lemma 42) | |
| (1), corollary `x = 1` (count of all unpseudoknotted structures, unbounded strands) | **not found (failed search)**, neither as hard nor as polynomial | polynomial for `O(1)` strands (Shalaby–Woods 2026); the general question "are … problems counting numbers of structures #P-complete?" is posed in Shalaby–Woods (ICALP 2025) |
| (a) wall construction / 3-PARTITION | **closely related result found** | Condon–Hajiaghayi–Thachuk (CHT): template with poly-A/poly-T separators and `G^E` "trim" domains blocked by `C^E` strands, isolation "or a pseudoknot would form"; Boehmer–Berkemer–Will–Ponty (BBWP): numerical-partition reduction with repeat strands `(CAG)^{s_i}` for multi-strand MFE, but in a richer energy model; Lyngsø 2004 / DSW Thm 32: BIN PACKING / 4-PARTITION for one strand with pseudoknots (stacking model) |
| (b) probe strands | **closely related result found** (the technique is classical; no use in the nucleic-acid literature was found) | Valiant 1979, reduction 6 (pendant nodes, interpolation in their number); Jerrum 1987, Reduction C; Curticapean 2016 (apex vertices) |
| (c) entropic magnification | **closely related result found** (the principle "scale the instance instead of the weight, then let one term dominate" is classical; this particular mechanism and its large-deviation lemma were not found) | Valiant 1979 (chains simulate weights; multiplicities `k^p`, `(k!)^i`); Sinclair's notes Thm 2.4 (blow-up, dominance, truncation); Jerrum's notes Prop. 7.7 (vertex blow-up); stretch/thickening shifts of Jaeger–Vertigan–Welsh |
| (d) transcendence measure + LLL | **found in print** (Reinhart & De les Coves 2026, Lemma 42, with Cijsouw 1974 Thm 1) — its application to nucleic acids: **not found (failed search)** | |
| side lemma, not on the requester's list: counting exact 3-partitions is #P-hard (Part I, Lemma 6.1) | **closely related result found** (the statement is in print in neighbouring forms) | Bosboom et al. 2020 (Numerical 3DM/4DM strongly #P-complete, parsimonious Garey–Johnson chain); DSW Lemma 31 (#4-PARTITION) |

Items that the project's own literature note (`01_literature/SHORTLIST.md`) does **not** mention, or
mentions only generically and "from memory, not re-read", and that I consider necessary citations:
BBWP's NP-completeness theorem (numerical partition, repeat strands); the sequence design of CHT (it
already contains every ingredient of the wall system); Maňuch et al. (3-PARTITION in a base-pair-model
hardness proof); the specific passages of Valiant 1979 and Jerrum 1987 that contain the probe and
blow-up devices; Sinclair's Theorem 2.6 (matching polynomial #P-hard at every fixed `λ ≠ 0`), which
makes fixed-temperature hardness in the *domain-level* model of Demaine et al. a two-line corollary;
Bosboom et al. for the counting version of numerical partition problems.

---

## 1. Every query that was run

### 1.1 Web searches (search tool; "ext" = extended mode, "std" = standard mode).  Queries are verbatim.

| # | mode | query | what it returned |
|---|---|---|---|
| 1 | ext | `"partition function" "#P-hard" nucleic acid strands "fixed temperature" secondary structure multiple strands` | arXiv 2506.19756 (abs/html/pdf), arXiv 2611.27945, DROPS DNA.31.1, Dirks et al. 2007, Chitsaz et al. 2009.  Nothing on fixed-temperature hardness. |
| 2 | ext | `Ducloz Shalaby Woods "Algorithmic hardness of the partition function for nucleic acid strands" cited by` | DSW (DROPS, arXiv), arXiv 2611.27945 (pdf/html, a "bytez" copy), DNA 31 volume.  Only citing work surfaced: 2611.27945. |
| 3 | std | `Shalaby Woods "One partition function call to rule them all" arXiv 2026` | nothing relevant (unrelated partition-function pages). |
| 4 | ext | `Boehmer Berkemer Will Ponty "RNA Triplet Repeats: Improved Algorithms for Structure Prediction and Interactions" NP-hard bin packing` | Springer (Algorithms Mol. Biol.), PMC13014723, PubMed 41372930, DROPS WABI.2024.18, GitHub `soupfold`. |
| 5 | ext | `multi-stranded nucleic acid "3-partition" OR "bin packing" reduction base pair maximization unpseudoknotted NP-hard strands homopolymer` | DSW, CHT (DROPS pdf), BBWP, arXiv 2407.09676, Wikipedia "Numerical 3-dimensional matching".  No 3-PARTITION/bin-packing reduction for the multi-strand base-pair model. |
| 6 | std | `Lyngsø "Complexity of pseudoknot prediction in simple models" ICALP 2004 bin packing stacking base pairs pdf` | Crossref/Unpaywall records of doi:10.1007/978-3-540-27836-8_77; BRICS RS-00-1 (Lyngsø–Pedersen 2000).  No free copy of the ICALP paper. |
| 7 | ext | `"#P-hard" OR "#P-complete" counting "secondary structures" "multiple strands" OR "interacting strands" OR "multi-stranded" pseudoknot-free number of structures` | NanoFolder (PMC3263976), Bonnet et al. arXiv 1710.11513, bioRxiv 338921, Clote's page-number paper, NUPACK (Wikipedia), arXiv 1112.4610.  Nothing on the total count for unbounded strands. |
| 8 | ext | `Lyngsø 2004 pseudoknot "stacking" NP-hard "BIN PACKING" reduction sequence "C^" "G^" binary alphabet pseudoknots simple models` | Sheikh–Backofen–Ponty (CPM 2012), lecture slides, unrelated pages.  No full text of Lyngsø 2004. |
| 9 | ext | `"DNA 32" 32nd International Conference on DNA Computing and Molecular Programming 2026 LIPIcs accepted papers partition function hardness secondary structure` | DROPS volumes 387 (DNA 32) and 347 (DNA 31), the Woods group publication page, a Nature article, DNA.32.7.  No DNA 32 paper on partition-function hardness. |
| 10 | ext | `Ahmed Shalaby PhD thesis Maynooth University 2026 nucleic acid strands minimum free energy partition function algorithms hardness` | DSW, 2611.27945, ICALP.2025.130, DNA 29 volume.  The thesis itself not found (cited in 2611.27945 as "Defended Nov. 2026. To appear."). |
| 11 | ext | `Hajiaghayi PhD thesis UBC multi-stranded nucleic acid minimum free energy NP-hard "bin packing" OR "3-partition" OR "3-dimensional matching" interacting strands` | 2611.27945, DSW, DROPS DNA.30.2, unrelated UBC theses. |
| 12 | ext | `partition function "fixed temperature" "#P-hard" "temperature" "part of the input" Ising OR Potts OR "secondary structure" interpolation "single temperature"` | arXiv 1110.3639, Liu–Sinclair–Srivastava (FOCS 2017), Goldberg–Guo, Galanis et al. (MFCS 2020), lecture notes.  Nothing on nucleic acids. |
| 13 | std | `Monir Hajiaghayi thesis University of British Columbia nucleic acid secondary structure prediction "multiple strands" NP-hard pseudoknot-free open.library.ubc.ca` | Andronescu's MSc thesis, CHT (DROPS, core.ac.uk copy), other UBC theses. |
| 14 | ext | `"transcendence measure" "partition function" lattice reduction LLL recover degeneracies OR "density of states" OR coefficients single evaluation "#P-hard" temperature` | only lattice-field-theory "density of states" papers.  (Did not surface Reinhart–De les Coves.) |
| 15 | std | `Maňuch Thachuk Stacho Condon "NP-completeness of the direct energy barrier problem without pseudoknots" reduction from 3-PARTITION` | author copies (SFU, UBC), doi:10.1007/978-3-642-10604-0_11, slides.  Confirms a 3-PARTITION reduction for the energy-barrier problem. |
| 16 | ext | `Valiant reduction counting perfect matchings to counting all matchings "pendant" vertices attach k new vertices each vertex interpolation "(k+1)^" #Matchings #P-complete proof` | arXiv 1211.2376, Valiant "Accidental algorithms", arXiv 1511.07480, Curticapean's thesis, arXiv 2609.18132, Sinclair's CS294 note `n2.pdf`, Jerrum's "Counting and Markov chains" (CMU copy). |
| 17 | std | `Goldberg Jerrum "Inapproximability of the Tutte polynomial" "thickening" "stretching" "shift" implement weights fixed point` | arXiv cs/0605140, arXiv 0907.1724. |
| 18 | ext | `"RNA" OR "DNA" "secondary structures" "#P-hard" "partition function" interpolation "at any fixed temperature" OR "for every fixed temperature" OR "at fixed temperature" hardness strands 2026` | DSW, Lorenz–Clote (kinetically trapped structures), statistical-physics papers.  No fixed-temperature hardness result. |
| 19 | ext | `arXiv 2026 nucleic acid partition function "#P-hard" "magnification" Ducloz Shalaby Woods open question "without magnification" OR "fixed temperature" OR "red arrows"` | DSW, 2611.27945 (abs/pdf/html, bytez copy), arXiv 2407.09676.  Nothing else. |
| 20 | std | `Curticapean Xia "apices" perfect matchings "k-defect matchings" OR "defect-k matchings" adding k apex vertices adjacent to all vertices counts matchings with k unmatched vertices` | arXiv 1607.08192 (Curticapean, ESA 2016), arXiv 2212.09348, others. |
| 21 | ext | `nucleic acid complexity proof "probe strands" OR "single-nucleotide strands" OR "monomer strands" counting exposed unpaired bases partition function reduction interpolation "falling factorial"` | DSW, 2611.27945, NUPACK preprint, Dirks et al. 2003/2007, patents.  No hit for the probe idea. |
| 22 | ext | `counting number of unpseudoknotted secondary structures "unbounded number of strands" OR "many strands" OR "set of strands" "#P-complete" OR "#P-hard" OR "polynomial time" count all structures infinite temperature` | DSW, arXiv 1710.11513, 2407.09676, 2611.27945, cond-mat/0312515.  No statement on the total count.  (The search tool's summary conflated #SSEL with the total count; the paper does not.) |
| 23 | ext | `"#SSEL" OR "density of states" nucleic acid strands "#P-complete" base pair matching model "total number of secondary structures" unbounded strands hardness` | DSW and generic pages.  Nothing on the total count. |
| 24 | ext | `"3-PARTITION" reduction "strands" "pseudoknot-free" OR "unpseudoknotted" "base pairs" NP-hard multi-strand secondary structure "template strand" poly-A poly-T simple proof` | DSW, CHT, Bonnet et al. (RNA design), Dirks 2003/2007, Chitsaz 2009, arXiv 2407.09676.  No such construction. |
| 25 | std | `Condon Hajiaghayi Thachuk APX-hard multi-stranded journal version OR "full version" OR arXiv "Predicting minimum free energy structures of multi-stranded nucleic acid complexes" simpler reduction` | CHT (DROPS, core.ac.uk copy), DSW.  No journal/full version, no simpler reduction. |
| 26 | ext | `"#P-hard" partition function evaluated at "transcendental" point recover integer coefficients "LLL" OR "lattice basis reduction" OR "integer relation" exact from approximation Ising "inverse temperature"` | **arXiv 2610.39731 (Reinhart–De les Coves)**, McQuillan's thesis, arXiv 1806.11282, FOCS'17 paper, arXiv 1810.05907, 2608.23929, 1409.5627, 2005.11232. |
| 27 | std | `Reinhart "De les Coves" "Going deep, reaching further" Boltzmann machines "transcendence measure" Ising partition function approximating hardness Lemma` | earlier papers of the same authors (arXiv 2507.07669, 2503.21536); the target paper was not returned by this query. |
| 28 | ext | `nucleic acid strands partition function "#P-hard" "every temperature" OR "any temperature" OR "constant temperature" OR "each fixed temperature" OR "temperature is fixed" unpseudoknotted multiple strands base pair model` | DSW, 2611.27945, 2407.09676, Chitsaz 2009, Dirks 2003/2007.  Nothing stating hardness at a fixed temperature. |
| 29 | ext | `"counting" "secondary structures" "#P" hardness RNA "interaction" strands Ponty OR Will OR Marchand OR Bulteau 2025 2026 "partition function" complexity "strand soup" OR "multiple strands"` | DSW, DNA 31 volume, a 2026 bioRxiv preprint on structural ensembles, BBWP, 2611.27945, arXiv 1112.4610.  Nothing new. |
| 30 | std | `"thermodynamic binding networks" OR "strand displacement" partition function OR counting configurations "#P-hard" OR "#P-complete" stable configurations complexity` | DSW, arXiv 1709.07922, arXiv 1709.08731 (Breik et al.).  No #P result for that model. |
| 31 | ext | `"entropy" "length" scaling instance amplification hardness partition function polymer "fixed temperature" reduction "exponentially unlikely" counting complexity gadget "replace each" chain lengthen suppress wrong configurations` | polymer-physics pages, arXiv 2306.08974, arXiv 2111.03033.  Nothing matching. |
| 32 | std | `Valiant 1979 "The complexity of enumeration and reliability problems" pdf "imperfect matchings" "s-t paths" interpolation` | CMU-hosted copy of the paper (opened), Arora–Barak chapter copies, arXiv 1211.2376. |
| 33 | std | `"entropic magnification" OR "entropy magnification" OR "entropic amplification" hardness reduction partition function counting complexity` | DSW ("magnification"), ECCC reports on "hardness magnification" (a different notion).  The phrase was not found. |
| 34 | std | `Jerrum 1987 "Two-dimensional monomer-dimer systems are computationally intractable" fixed activity #P-complete lattice graph reduction technique edge replaced by chain` | author copy `StatPhys.pdf` (opened), index records, arXiv cond-mat/0610690, 2411.04147, Welsh's survey. |
| 35 | std | `"#3-Partition" OR "counting 3-partition" OR "#3-PARTITION" "#P-complete" OR "#P-hard" number of solutions 3-partition weakly parsimonious reduction` | Wikipedia "3-partition problem", arXiv 1803.01176 (opened), arXiv 2404.10712 (opened), arXiv 2506.12255, others. |
| 36 | std | `"Hajiaghayi" "Monir" dissertation "University of British Columbia" nucleic acid "kinetics" OR "secondary structure" OR "multi-stranded" thesis 2016 OR 2017 OR 2018 OR 2019 OR 2020 OR 2021` | UBC Open Collections item 1.0357130 (thesis "Study of two biochemical models…", 2017), other theses. |
| 37 | std | `"Algorithmic hardness of the partition function for nucleic acid strands" "Natural Computing" OR "journal version" OR "extended version" 2026 Ducloz Shalaby Woods` | DSW (arXiv v1, DROPS).  No journal or extended version. |
| 38 | std | `"#P-hard" OR "#P-complete" counting "non-crossing" matchings blocks "some ordering" OR "some permutation" of strings concatenation noncrossing for at least one order strands secondary structure` | Eppstein, "Counting polygon triangulations is hard" (arXiv 1903.04737), papers on crossings/nestings, FKT algorithm, arXiv 1901.10238.  Nothing on structures that are non-crossing for some order of the strands. |

The table is numbered for reference, not in the order in which the searches were run.

### 1.2 Database / API queries (verbatim; run with `curl`)

| # | service | query | result |
|---|---|---|---|
| D1 | OpenAlex | `works?filter=cites:W7110355968` (works citing DSW, DNA 31) | **2**: Kano & Seki, "Shape Reachability in Oritatami Is Complete for P" (DNA 32); Shalaby & Woods, arXiv 2611.27945 |
| D2 | OpenAlex | `works?filter=cites:W3201887253` (works citing CHT, DNA 27) | **8**: Shalaby–Woods (ICALP 2025); DSW; Demaine et al. (DNA 30); BBWP; Shalaby–Thachuk–Woods (DNA 29); P. Marcus, thesis "Toward Scalable DNA algorithms" (2024); Kano–Seki (DNA 32); Shalaby–Woods 2611.27945 |
| D3 | Semantic Scholar | `paper/arXiv:2506.19756/citations` | HTTP 429 twice, then **1** (Kano–Seki) |
| D4 | Semantic Scholar | `paper/DOI:10.4230/LIPIcs.DNA.27.9/citations` | **5** (BBWP; DSW; Shalaby–Woods 2024; Kano–Seki; Demaine et al.) |
| D5 | Semantic Scholar | `paper/DOI:10.4230/LIPIcs.DNA.31.1/citations` | "Paper … not found" |
| D6 | Google Scholar | `scholar?q="Algorithmic hardness of the partition function for nucleic acid strands"` | blocked ("Verifying your request") |
| D6b | DBLP search API | `partition function nucleic acid`; `partition function strands hardness`; `Shalaby Woods`; `Ducloz`; `nucleic acid #P-hard`; `nucleic acid partition function hardness` | HTTP 202 with no data each time (not usable) |
| D7 | arXiv API | `all:"nucleic acid" AND all:"#P-hard"` | 1 (DSW) |
| D8 | arXiv API | `all:"partition function" AND all:"nucleic acid" AND all:hardness` | 2 (DSW; 2407.09676) |
| D9 | arXiv API | `all:"secondary structure" AND all:"#P-hard"` | 1 (DSW) |
| D10 | arXiv API | `all:"secondary structures" AND all:"#P-complete"` | 0 |
| D11 | arXiv API | `all:"partition function" AND all:strands AND (all:RNA OR all:DNA OR all:"nucleic")` | 24; newest 2611.27945, DSW; none on fixed-temperature hardness |
| D12 | arXiv API | `all:"interacting strands"` | 4, none relevant |
| D13 | arXiv API | `all:"multi-stranded" AND (all:hard OR all:hardness OR all:complexity)` | 7, none relevant |
| D14 | arXiv API | `all:"secondary structure" AND all:"NP-hard" AND all:strands` | 3 (DSW; 2407.09676; 1310.4223) |
| D15 | arXiv API | `all:"fixed temperature" AND all:"#P-hard"` | 0 |
| D16 | arXiv API | `all:"transcendence measure" AND all:"partition function"` | 0 |
| D17 | arXiv API | `cat:cs.CC AND (all:RNA OR all:"nucleic acid" OR all:"DNA strands" OR all:"secondary structure")` | 20; none on fixed-temperature hardness |
| D18 | arXiv API | `all:"secondary structure" AND all:pseudoknot AND (all:"NP-hard" OR all:"NP-complete" OR all:"#P")` | 8 (incl. 2611.17602 "LinearKnot", abstract checked: an approximation algorithm) |
| D19 | arXiv API | `all:"3-partition" AND (all:RNA OR all:DNA OR all:strand)` | 0 |
| D20 | arXiv API | `all:"bin packing" AND (all:RNA OR all:"secondary structure" OR all:pseudoknot)` | 0 |
| D21 | arXiv API | `all:magnification AND all:"partition function"` | 2 (2611.27945; DSW) |
| D22 | arXiv API | `all:"multiple strands" AND (all:RNA OR all:DNA OR all:"nucleic acid")` | 6, nothing new |
| D23 | arXiv API | `all:Nussinov AND (all:hard OR all:hardness OR all:"#P")` | 37, author-name hits only |
| D24 | arXiv API | `all:"partition function" AND all:"#P-hard" AND all:temperature` | 3, none relevant |
| D25 | arXiv API | `all:"unpseudoknotted"` | 2 (2407.09676; 1301.1608) |
| D26 | arXiv API | `all:"pseudoknot-free" AND (all:hardness OR all:"NP-hard" OR all:"#P-hard" OR all:counting)` | 3, none relevant |
| D27 | arXiv API | `all:Lindemann AND all:"partition function"` | 1, irrelevant |
| D28 | arXiv API | `all:transcendental AND all:"#P-hard"` | 0 |
| D29 | arXiv API | `all:"transcendence" AND all:"partition function" AND (all:hardness OR all:"#P" OR all:complexity)` | 4, irrelevant |
| D30 | arXiv API | `all:"lattice reduction" AND all:"partition function"` | 0 |
| D31 | arXiv API | `all:LLL AND all:"partition function" AND all:"#P"` | 0 |
| D32 | arXiv API | `(cat:cs.CC OR cat:cs.DS OR cat:cs.ET OR cat:cs.DM OR cat:math.CO) AND submittedDate:[202607010000 TO 202611292359] AND (all:strands OR all:"nucleic acid" OR all:"secondary structure" OR all:"RNA folding")` | 15; only 2611.27945 and 2611.17602 concern nucleic-acid structure |
| D33 | arXiv API | `(cat:q-bio.BM OR cat:q-bio.QM OR cat:cond-mat.stat-mech OR cat:physics.bio-ph) AND submittedDate:[202607010000 TO 202611292359] AND (all:"#P" OR all:"NP-hard" OR all:hardness) AND (all:RNA OR all:DNA OR all:"nucleic acid" OR all:strands)` | 6, irrelevant |
| D34 | arXiv API | `all:"generalized Poland-Scheraga"` | 9 (physics of two strands of unequal length; used in §3.4) |
| D35 | Europe PMC | `"partition function" AND "#P-hard" AND (RNA OR DNA OR "nucleic acid")` | 3, none relevant |
| D36 | Europe PMC | `"secondary structure" AND ("#P-complete" OR "#P-hard")` | 137 hits, first 25 listed, none relevant |
| D37 | Europe PMC | `"multiple strands" AND "NP-hard" AND "secondary structure" AND FIRST_PDATE:[2021-01-01 TO 2026-12-31]` | 3 (BBWP; two unrelated) |
| D38 | Europe PMC | `"interacting strands" AND ("NP-hard" OR "NP-complete" OR "#P") AND FIRST_PDATE:[2020-01-01 TO 2026-12-31]` | 21 (NUPACK 2026; BBWP; rest unrelated) |
| D39 | HAL API | `authFullName_t:"Kimon Boehmer"`; `authFullName_t:"Yann Ponty" AND producedDateY_i:[2025 TO 2026]`; `text:"partition function" AND text:"#P-hard" AND text:(RNA OR "nucleic acid")`; `title_t:(RNA) AND title_t:(hardness OR hard OR complexity OR "NP") AND producedDateY_i:[2024 TO 2026]`; `title_t:"strand" AND title_t:(interaction OR interactions OR soup)` | 3; 13; 0; 2 (irrelevant); 24 (irrelevant).  No work on multi-strand partition-function hardness. |
| D39b | HAL API (record look-ups) | `title_t:"RNA triplet repeats"`; `title_t:"Impact of the energy model on the complexity of RNA folding with pseudoknots"`; `title_t:"Toward Scalable DNA algorithms"` | 2 records (hal-04589903, hal-04766560); 1 (hal-00670232, PDF blocked); 1 (tel-04702551, abstract read) |
| D39c | Crossref, OpenAlex, Semantic Scholar (record look-ups) | `10.1007/978-3-540-27836-8_77` (Lyngsø 2004) | closed access, no abstract; Semantic Scholar gives only a one-line machine summary |
| D39d | Europe PMC (record look-ups) | `PMC13014723/fullTextXML`; `EXT_ID:41926704`; `TITLE:"Counting distinguishable RNA secondary structures"` | full text of the BBWP journal version; abstracts of NUPACK 2026 and Nakajima–Smith 2023 |
| D40 | DROPS | table of contents of LIPIcs vol. 387 (DNA 32, Aug 2026) | 14 papers; none on partition-function hardness |
| D41 | Maynooth (MURAL) | simple search `Shalaby nucleic acid` | 3 hits, none by Shalaby (thesis not deposited) |
| D42 | Woods group page | `dna.hamilton.ie/publications.html` | lists 2611.27945, DSW, ICALP 2025, DNA 30, DNA 29; no fixed-temperature hardness item |

A full text log of the queries is at
`/tmp/claude-0/-home-user/76590adc-df3b-5949-8f00-bc449b2e983c/scratchpad/pa_notes/query_log_final.txt`.

---

## 2. Every source that was opened, and how

"Full" = I read a text conversion (`pdftotext -layout`) of the whole part named; "sections" = the named
parts were read, the rest only searched for keywords; "search only" = only lines matched by keyword
search were seen; "abstract" = abstract only.  Where typography mattered I rendered pages as images.

| # | source | how inspected | what it establishes |
|---|---|---|---|
| S1 | G. Ducloz, A. Shalaby, D. Woods, *Algorithmic hardness of the partition function for nucleic acid strands*, arXiv:2506.19756v1 (24 Jun 2025; single version) | **full** main text (§1–§5, pp. 1–22) and Appendix A up to the proof sketch of Lemma 43; rest of App. A.2.2 not read | the published hardness (Thm 38), its dependence on magnification (Thm 22, §3.5.2), the open problem (Future work 3), the 4-PARTITION/Lyngsø reduction (Thm 32), the isolation argument (Lemma 39) |
| S2 | same paper, proceedings version, LIPIcs 347 (DNA 31), 1:1–1:23, doi:10.4230/LIPIcs.DNA.31.1 | **search only** (to confirm wording and page numbers) | Future work 3 on p. 1:6; Thm 38 on p. 1:16 |
| S3 | A. Shalaby, D. Woods, *One partition function call to rule them all…*, arXiv:2611.27945v2 (v1 20 Nov 2026) | **sections**: abstract, Table 1 and footnotes 4–6, statement of Thms 2–3 and the list after them, §1.5 Future work, start of §2, §2.2, §7.5, reference list; rest searched for `#P, hard, fixed temp, red arrow, grey, unbounded, open, future, 3-partition, bin packing, transcend, Lindemann, probe, single-nucleotide, counting` | no fixed-temperature hardness; Table 1 still cites DSW for unbounded strands; total count is polynomial for `O(1)` strands; thesis of Shalaby "to appear" |
| S4 | A. Shalaby, D. Woods, *An efficient algorithm to compute the minimum free energy of interacting nucleic acid strands*, arXiv:2407.09676 (ICALP 2025) | **sections**: §1.3 Future work; rest search only | poses "are there settings where partition function, or problems counting numbers of structures, are #P-complete?" |
| S5 | A. Condon, M. Hajiaghayi, C. Thachuk, *Predicting MFE structures of multi-stranded nucleic acid complexes is APX-hard*, LIPIcs 205 (DNA 27), 9:1–9:21 | **sections**: §1, §2, §4, start of §5, §7 (text); pp. 9:11–9:12 also viewed as page images; §3, rest of §5, §6, appendix search only | the 3DM reduction; template, `Trm = G^E` / `C^E` strands, `Sep = A^{6E}` / `T^{6E}`; "or a pseudoknot would form" |
| S6 | K. Boehmer, S. J. Berkemer, S. Will, Y. Ponty, *RNA Triplet Repeats: Improved Algorithms for Structure Prediction and Interactions*, LIPIcs 312 (WABI 2024), 18:1–18:23 | **sections**: p. 18:2 (related work), §2.2, §4 intro, end of §4.1, §4.2, **§4.3 in full**, start of §4.4 and of §5; rest search only | Theorem 19 (NP-completeness for repeat strands), the energy model it needs, the reduction from "Summing Triples" |
| S7 | same, journal version, Algorithms Mol. Biol. 21:4 (publ. 10 Dec 2025), doi:10.1186/s13015-025-00292-8 | Europe PMC full-text XML: **subsection "Computational hardness" in full**; rest searched for `NP-, hard, Summing, bin pack, 3-partition, #P, open, future, base pair maximization model`; refs [17]–[23] | same theorem (there Theorem 6), same caveat on the energy model; no statement on partition-function hardness |
| S8 | E. Demaine, T. Gomez, E. Grizzell, M. Hecher, J. Lynch, R. Schweller, A. Shalaby, D. Woods, *Domain-Based Nucleic-Acid MFE: Algorithmic Hardness and Parameterized Bounds*, LIPIcs 314 (DNA 30), 2:1–2:24 | **sections**: §1.2–§1.4 (pp. 2:4–2:5), Theorem 23 with proof (p. 2:16); rest search only | NP-hardness via Directed 3-Cycle Cover (not a number problem); #FE #P-complete for 1-domain strands; explicit disclaimer about the partition function |
| S9 | T. Reinhart, G. De les Coves, *Going deep, reaching further: What can Boltzmann machines efficiently represent?*, arXiv:2610.39731v1 (29 Oct 2026) | **sections**: abstract; Appendix A.2 Lemma 41, Lemma 42 with its proof up to Eq. (A.21); rest of the proof and Lemmas 43–44 search only; reference list | prior art for idea (d) |
| S10 | P. L. Cijsouw, *Transcendence measures of exponentials and logarithms of algebraic numbers*, Compositio Math. 28 (1974) 163–178 (Numdam) | **sections**: §1 (definition), §2 statements of Theorems 1–2 | the transcendence measure `exp{−C N² (N + log H)}` of `e^α` |
| S11 | J. Maňuch, C. Thachuk, L. Stacho, A. Condon, *NP-completeness of the energy barrier problem without pseudoknots and temporary arcs*, Natural Computing (author copy, UBC) | **search only** (`3-partition`, `reduction`) | a 3-PARTITION reduction in a base-pair-model hardness proof (energy barrier, not MFE) |
| S12 | L. G. Valiant, *The complexity of enumeration and reliability problems*, SIAM J. Comput. 8 (1979) 410–421 (CMU-hosted copy) | **sections**: abstract, §1 start, Facts 5–6, reductions 3, 6, 10, 11, 13, 14 (pp. 415–416 also viewed as page images) | the classical forms of ideas (b) and (c) |
| S13 | A. Sinclair, *CS294 Partition Functions, Lecture Note 2* (Fall 2025, class notes; "not subjected to the usual scrutiny") | **sections**: §2.3 (Theorems 2.4, 2.5, 2.6 with proofs) | blow-up + dominance + truncation; pendant vertices; matching polynomial #P-hard at every fixed `λ ≠ 0` |
| S14 | M. Jerrum, *Counting and Markov chains* (draft lecture notes, CMU-hosted copy) | **sections**: the monomer–dimer paragraph (p. 45 of the file), Proposition 7.7 with proof (pp. 87–88) | vertex blow-up making maximum independent sets dominate the count |
| S15 | M. Jerrum, *Two-dimensional monomer-dimer systems are computationally intractable*, J. Stat. Phys. 48 (1987) 121–134 (author copy) | **sections**: abstract, start of §1, Reduction C (pp. 130–131), remark on p. 133 | pendant vertices + interpolation; "hard for any fixed rational number z" for the Ising generating function |
| S16 | L. A. Goldberg, M. Jerrum, *Inapproximability of the Tutte polynomial*, arXiv:cs/0605140 | **sections**: abstract, §3 pp. 10–11 (shifts, k-stretch, k-thickening) | exact weight changes by instance transformations (attributed there to Jaeger–Vertigan–Welsh) |
| S17 | R. Curticapean, *Counting matchings with k unmatched vertices in planar graphs*, arXiv:1607.08192 (ESA 2016) | **sections**: §1.3 | `k` apex vertices adjacent to everything count `k`-defect matchings (factor `k!`) |
| S18 | J. Bosboom et al., *Path Puzzles: Discrete Tomography with a Path Constraint is Hard*, arXiv:1803.01176 (Graphs Combin. 2020) | **search only** (theorem statements 2.2–2.4 and surrounding lines) | Numerical 3DM / 4DM strongly #P-complete by parsimonious reductions along the Garey–Johnson chain |
| S19 | MIT Hardness Group, E. Demaine, H. Hall, J. Li, *Tetris with Few Piece Types*, arXiv:2404.10712 | **sections**: abstract, §1.1 paragraph "Along the way…", Theorem 3.3 statement | 3-Partition with distinct integers strongly ASP-complete; notes the multiset version from Bosboom et al. |
| S20 | A. Shalaby, C. Thachuk, D. Woods, *MFE, partition function and kinetics simulation algorithms for a multistranded scaffolded DNA computer*, LIPIcs 276 (DNA 29) | **sections**: abstract; Definitions 5–6 and the ensemble assumptions (pp. 1:7–1:8) | a *polynomial* scaffold-plus-short-strands class; it requires all scaffold domains distinct, so it does not cover the hardness instances |
| S21 | K. Breik, C. Thachuk, M. Heule, D. Soloveichik, *Computing properties of stable configurations of thermodynamic binding networks*, arXiv:1709.08731 | **search only** + closing paragraph | counting questions for that model are posed as open there; no #P result |
| S22 | Wikipedia, "Tutte polynomial" (fetched 2026-11-29) | **search only** ("#P-hard", "thickening", "Jaeger") | summary of the Jaeger–Vertigan–Welsh dichotomy; no detail on thickening |
| S23 | arXiv abstracts: 1211.2376 (Sinclair–Srivastava), 2609.18132 (Liu–Meng), 2611.17602 (Gautam–Mathews–Huang), 1510.07996 (Giacomin–Khatib), 1703.10343 (Berger–Giacomin–Khatib), q-bio/0402037 (Garel–Orland) | **abstract** | context only; the last three: statistical mechanics of two strands of unequal length ("generalized Poland–Scheraga model") |
| S24 | Europe PMC records: NUPACK 2026 (doi:10.1021/acssynbio.5c00817), Nakajima–Smith 2023 (doi:10.1089/cmb.2022.0501); HAL record of P. Marcus's thesis (tel-04702551) | **abstract** | not about hardness of the multi-strand partition function |
| S25 | DROPS table of contents of DNA 32; Woods group publication list; MURAL search page | lists read | see D40–D42 |
| S26 | Semantic Scholar record of Lyngsø 2004 | one-line machine summary only | "proving it NP hard for binary strings in one model, and for strings over an unbounded alphabet in the other model" — **the paper itself was not opened** |
| S27 | R. Dirks, J. Bois, J. Schaeffer, E. Winfree, N. Pierce, *Thermodynamic analysis of interacting nucleic acid strands*, SIAM Rev. 49 (2007) 65–88 (nupack.org copy) | **search only** (`NP-, intractab, factorial, #P, exponential, number of strands, complexity`) | running times only; no hardness statement about many strands and nothing about a fixed temperature |

Downloaded files are under
`/tmp/claude-0/-home-user/76590adc-df3b-5949-8f00-bc449b2e983c/scratchpad/lit/` in the sub-directories
whose names begin with `pa_` (one per source).

---

## 3. Claim by claim: closest prior art, quotations, verdict

### 3.1 Main claim (1): #P-hardness of `Z_x` at every fixed `x > 0`

**Closest prior art: DSW (S1/S2).**  Same model (base-pair matching), same ensemble (unpseudoknotted,
unbounded number of strands), same conclusion (#P-hardness of the partition function) — but with the
temperature as an input that the reduction varies.

* Problem definition (arXiv v1 p. 9, Definition 15): "**Input:** Nucleic acid strand s of length n, a
  temperature T ≥ 0, and an energy model M."
* The reduction (proof of Theorem 22, arXiv p. 11): "We use our magnification trick to magnify the
  distances between energy levels: this idea imagines another energy model M_j, where ΔG^{M_j} = j · ΔG^M
  … which we assume a PF oracle can handle … We do this magnification N times with different
  magnification factors 1 ≤ j ≤ N."
* How the magnified model is realised for the base-pair model (§3.5.2, arXiv p. 15): "If the energy model
  is not PF-polynomially magnifiable, but is temperature independent (Note 10), we can achieve our
  magnification trick simply by instead reducing (i.e. inverse magnification) the partition function
  temperature as follows … Call PF(s, T′, M), with T′ = T/α."
* The theorem (Theorem 38, arXiv p. 19; LIPIcs p. 1:16): "#SSEL(·, ·, BPM) is #P-complete and
  PF(·, ·, BPM) is #P-hard, in the scenario of unpseudoknotted structures of an unbounded set of strands."
  Its proof: "The reduction map (Figure 2) and specifically Theorem 22 implies that computing the
  partition function is #P-hard in this scenario as well."
* The open problem (§1.3 Future work, item 3; arXiv p. 6, LIPIcs p. 1:6): "Figure 2 has arrows of two
  colours: red that means the reduction uses our magnification trick, and grey does not. Can all red
  arrows be made grey? This involves replacing our magnification trick with a completely different
  strategy."
* A sentence that could be misread as already claiming a fixed-temperature result (Note 10, arXiv p. 8):
  "temperature independent energy models are not good representations of typical temperature-varying
  scenarios, however they are a useful vehicle to show computational complexity results in a
  fixed-temperature setting."  In context this refers to energy functions that do not depend on `T`; the
  hardness proof of the partition function still queries `N` temperatures.

**The follow-up, Shalaby & Woods, arXiv:2611.27945v2 (S3).**  It does not address the question.  Table 1
(p. 3) has, for "Multiple strands, unbounded, i.e. c = O(N) strands", the entries "#P hard [16]",
"APX hard [5]", "#P complete [16]", with the caption "negative/hardness results in the simpler base pair
matching (BPM) model [5, 16]".  Footnote 6: "Results in this paper use only three values α = 0, α = 1,
α = k_B T N/ε = O(N)".  Its Future work (§1.5, four items) does not mention removing magnification; item 4:
"Can we increase the number of strands c beyond O(1) and still have a polynomial time partition function
or MFE algorithm? We know “not by much”, since for c = Θ(N) partition function is #P-hard [16] and MFE is
NP-complete [5] in the simple BPM model."

**Other things found that bear on the claim.**

1. *Transcendental `x`.*  For `x = e^α` with `α ≠ 0` algebraic (for instance every rational value of
   `1/(k_B T)`), fixed-temperature hardness (for an oracle returning `Z_x` to additive accuracy
   `2^{−poly}`) follows from DSW Theorems 37/38 by the argument of Reinhart & De les Coves, Lemma 42
   (§3.5 below).  I found this stated nowhere for nucleic acids, but it is a corollary of two printed
   results and should be presented as such (the project's own notes already say so).  What it does **not**
   give is the claim at algebraic `x` (e.g. `x = 2`, `x = 1`) or with an exact oracle.
2. *The same kind of theorem for other models is classical.*  Jerrum 1987 (S15), p. 133: "With a little
   more work, it is possible to show that evaluating the generating function C(z) is hard for any fixed
   rational number z other than 1 or −1."  Sinclair's notes (S13), p. 2-5: "Clearly, if we view λ as part
   of the input, then computing Z_G(λ) is #P-hard … But what about other fixed values of λ? We can show
   that this problem is in fact #P-hard at every fixed value of λ (except for λ = 0 when Z(0) is trivially
   1). The trick is to modify G so as to simulate different values of λ" and "**Theorem 2.6.** The problem
   of computing the matching polynomial Z_G(λ) at any fixed value λ ≠ 0 is #P-hard."  So the *programme*
   "parameter as input ⇒ hardness at each fixed parameter, by modifying the instance" is standard; DSW
   themselves point to the Ising dichotomy (their reference [14]).
3. *A coarser nucleic-acid model where the claim is essentially immediate.*  Demaine et al. (S8),
   Theorem 23 (p. 2:16): "Counting the number of structures with energy E is #P-Complete even with
   bipartite unit strength binding and encoded in unary", proved by "We reduce from Bipartite Matching.
   For each vertex, we create a domain v … The set of configurations of bonds is equivalent to the sets of
   edges."  Their introduction (p. 2:5) adds: "While this doesn't show hardness for computing the
   partition function (PF), these problems are related since an efficient algorithm for #FE can be used to
   compute PF in P^{#P} = P^{PP} when the range of energy levels is polynomial."
   *Assessor's inference (not a quotation):* in that domain-level model with one-domain strands and an
   arbitrary bipartite binding relation, structures are exactly the matchings of a bipartite graph and
   pendant vertices are again one-domain strands, so Valiant's reduction 6 and Sinclair's Theorem 2.6 give
   #P-hardness of the count of all structures and of the partition function at every fixed temperature in
   two lines.  This is a different model (arbitrary binding graph, no sequences, pseudoknots cannot occur)
   and does not contain the present claim; but a paper claiming "the first fixed-temperature hardness of a
   nucleic-acid partition function" without this qualification would be open to objection.
4. *`x = 1`: the number of unpseudoknotted structures.*  For `O(1)` strands it is polynomial — S3, p. 6:
   "The total number of secondary structures (… setting α = 0 in Theorem 1 gives Q_α = Q_0 in Eq. (1) which
   is the desired result)".  For an unbounded number of strands I found no statement either way.  S4
   (§1.3) asks: "More generally, the computational complexity of partition function for DNA/RNA strands is
   less well understood than MFE. For example, are there settings where partition function, or problems
   counting numbers of structures, are #P-complete?"  DSW answer this for the number of structures *with a
   prescribed number of pairs* (#SSEL, Theorem 38), not for the total.  For the different "strand soup"
   ensemble (multiplicities free), BBWP give a polynomial algorithm (S6, Theorem 20, and §5: "as well as
   its partition function equivalent").
5. *No conflict with published polynomial cases was found.*  The scaffold class of S20 requires "all N
   scaffold domains being distinct"; BBWP's algorithms are exponential in the number of strands
   (`O(3^m · n^3)`, Theorem 14) or XP in the number of distinct lengths (Theorem 16).
6. *Loose earlier statements.*  The abstract of S20 (2023, two years before DSW) already says "in complex
   multistranded or pseudoknotted systems, computing the minimum free energy (MFE), and partition
   function of nucleic acid systems is NP-hard", without proof or reference to a fixed temperature; it is
   an expectation, not a result.
7. *Convention.*  The claim is for distinguishable strands, as in DSW ("Each strand has a unique
   identifier", arXiv p. 6; their Theorem 37 treats both conventions).  S3 works with indistinguishable
   identical strands in the nearest-neighbour model (its footnote 2).  The hardness instances contain
   many identical one-letter strands, so the convention matters for the statement; I did not search
   separately for the indistinguishable variant.

**Verdict for (1): not found (failed search).**  Sub-case `x = e^α`: closely related result found
(corollary of printed results).  Corollary `x = 1`: not found (failed search).

### 3.2 Idea (a): the "wall" construction and the reduction from 3-PARTITION

**(i) CHT (S5) — the ingredients are all there.**  The only hardness proof for multi-strand base-pair
maximisation that I found in print is CHT's reduction from 3-dimensional matching (DSW reuse it; BBWP
and Demaine et al. work in other models).  Its instance already has a
template strand, homopolymer domains and separate complementary strands, and its correctness argument
already uses the wall principle.

* p. 9:11: "*Template strand*: One strand that is the concatenation of *triples*. There is one triple for
  each (x, y, z) ∈ T, which is the following concatenation of domains: Trm x Sep y Sep z Trm z̄ S̄ep ȳ S̄ep x̄
  Trm" (overlines checked on the page image), and "*Trim-complement strands*: 2m + n copies of T̄rm, which
  is the complement of the trim domain Trm."
* p. 9:12 (Sequence design): "The trim domain Trm = G^E, i.e., consisting of E copies of G, and
  T̄rm = C^E. The Sep domain is A^{6E}, and the S̄ep domain is the complement of the Sep domain, namely
  T^{6E}."  (`E = Θ(log n)`; the `x, y, z` domains are code words with large edit distance.)
* p. 9:13: "Since neither hogger nor flawed triples are trim-deprived, the support domains that are bound
  to or connected to either their 5′ or 3′ flanks cannot bind to other domains on the template strand, or
  a pseudoknot would form."
* DSW, who make this reduction counting-preserving, use the same argument (S1, proof of Lemma 39, arXiv
  p. 20): "Since there is no pseudoknot, bases of u can only be paired with each other."  They also say
  of the CHT reduction (proof of Theorem 37): "Since this reduction contains many details, we do not
  recall all of them here."

So "a `G`-stretch of the template paired with a separate `C`-strand is a wall that other strands cannot
straddle" is CHT's trim / trim-complement mechanism.  The walls of the present work (one template `G`
paired with a one-letter strand `C`) are the same device with `E = 1`; what differs from CHT is what
stands between the walls (homopolymer bins `A^B` and items `T^w` instead of code-word domains and their
complements).  This comparison is my reading of the two constructions, not a statement made in either
text.

**(ii) BBWP (S6/S7) — a numerical-partition reduction with repeat strands already exists for multi-strand
MFE, in a richer energy model.**  WABI 2024, §4.3 (pp. 18:11–18:13); journal version, subsection
"Computational hardness":

* "Our reduction requires more than the naive base pair maximization model, but to keep the reduction
  simple, we will not use the full Turner energy model. Instead, each base pair gives a free energy
  reward of E^bp = −m/3, where m > 0 is the number of interacting strands, while subdividing an interval
  into two intervals that are not strand-disjoint gives a multiloop penalty of K_multi = +1. Furthermore,
  each connected component reduces the strand association penalty by −K_assoc := −1."
* "Even if the following reduction does not work in the base pair maximization model, a DP algorithm for
  base pair maximization in this setting seems unlikely, as, under the assumption P ≠ NP, one would not be
  able to generalize the algorithm to more complex energy models."
* "We will show NP-hardness by reduction from the following problem: **Summing Triples.** Input: list of
  distinct positive integers s_1, …, s_3n, encoded in unary. Output: Is there a partition of the input
  into triples (a_i, b_i, c_i) such that a_i + b_i = c_i? This has been shown to be strongly NP-hard [18]."
  ([18] = C. McDiarmid, Discrete Appl. Math. 98 (1999).)  "The reduction is as follows: We create a strand
  r_i := (CAG)^{s_i} for each integer s_i."
* "▶ Theorem 19. Unary Triplet Repeat Multi-Strand MFE is NP-complete."  (Theorem 6 in the journal
  version.)

Difference from (a): BBWP's instance has no template and no wall strands; each triple is a separate
complex, and the proof needs the association and multiloop terms — the authors say themselves that it is
not a proof for the base-pair model.

**(iii) Number-partition reductions with homopolymer blocks in neighbouring settings.**

* One strand, pseudoknots, stacking model: DSW Theorem 32 (S1, arXiv pp. 17–18): "In 2004, Lyngsø [20]
  proved that the decision problem BPS is NP-complete, with a reduction from BIN-PACKING. We adapt his
  reduction from 4-PARTITION to BPS … We proceed exactly as Lyngsø, constructing the following DNA strand
  s: s = C^{w(a_1)} A C^{w(a_2)} A ··· A C^{w(a_k)} AAA G^B A G^B A ··· A G^B [k/4 substrings of G's]".
  (Lyngsø's paper itself could not be opened; this is a second-hand description.)
* Base-pair model, pseudoknot-free, *energy barrier* problem: Maňuch et al. (S11): "To show that the
  dpkf-eb problem is NP-hard, we provide a reduction from the 3-partition problem."
* Domain level, MFE: Demaine et al. (S8) reduce from Directed 3-Cycle Cover, not from a number problem.

**What was not found:** a reduction from 3-PARTITION (or bin packing) to multi-strand unpseudoknotted
*base-pair* maximisation; the specific system "template `A^B G A^B G … G A^B`, items `T^{w_i}`,
single-nucleotide `C` strands".

**Verdict for (a): closely related result found.**  The wall mechanism and the homopolymer design are in
CHT; a numerical-partition reduction with repeat strands for multi-strand MFE is in BBWP (richer model);
bin-packing/4-PARTITION with homopolymer blocks is in Lyngsø/DSW (one strand, pseudoknots).  The
combination that yields hardness in the pure base-pair model directly from 3-PARTITION was not found
(failed search).  "Simpler than CHT" is a fair description but the simplification consists of known parts.

### 3.3 Idea (b): probe strands

**Closest prior art: Valiant 1979 (S12), reduction 6, p. 415** (checked on the page image):

> "6. PERFECT MATCHINGS ≤ IMPERFECT MATCHINGS. Given G = (V, E) as in 3 we construct for each k
> (1 ≤ k ≤ n + 1) a graph G_k that consists of G with additional nodes {u_ij | 1 ≤ i ≤ n; 1 ≤ j ≤ k} and
> additional edges {(u_ij, v_i) | 1 ≤ i ≤ n; 1 ≤ j ≤ k}. If A_r is the number of matchings in G of size
> exactly n − r then these will be contained in exactly A_r · (k + 1)^r imperfect matchings obtainable by
> adding only new edges. Hence the number of matchings in G_k is Σ_{r=0}^{n} A_r · (k + 1)^r. If this
> could be evaluated for k = 1, ···, n + 1, then, by Fact 5, we could compute A_0, the number of perfect
> matchings."

This is the same device: add `k` auxiliary one-site particles, each configuration of the original system
is multiplied by a known function of the number of its *unsaturated* sites, vary `k`, invert, and read off
the saturated configurations — at a fixed weight.  The same construction is in Jerrum 1987 (S15),
Reduction C, pp. 130–131: "For each x-labeled vertex v of G^(x), introduce a − 1 new 1-labeled vertices …
and a − 1 new edges … The matching M may be extended in precisely a^k ways to a matching of G_a"; and in
Sinclair's notes (S13), proof of Theorem 2.5: "let G_s denote the graph obtained by appending to each
vertex v on the left side of G s new vertices, each connected only to v. Then the total number of
matchings in G_s is Σ_k m_k (s+1)^{n−k}".

A second classical relative, closer to the *global pool* of probes: Curticapean (S17), §1.3: "To count the
k-defect matchings in a planar graph G, we can equivalently count perfect matchings in the k-apex graph G′
obtained from G by adding k independent apex vertices adjacent to all vertices of G: Every perfect
matching of G′ then corresponds to a k-defect matching of G, and likewise, every k-defect matching of G
corresponds to precisely k! perfect matchings of G′."  The probe weight `Σ_i C(r, i) [e]_i x^i` is the
matching generating polynomial of the complete bipartite graph `K_{r,e}`, i.e. the weight contributed by
`r` such apices that are allowed to stay unmatched.

**Differences.**  (1) Strands cannot be attached to chosen bases, so the probes form one pool shared by
all exposed sites; the factor is a falling-factorial polynomial of the number `e` of exposed sites instead
of `(k+1)^{#unmatched}`, and the inversion is binomial instead of Vandermonde.  (2) The non-crossing
constraint decides which unpaired bases are reachable (those on a loop with a nick); I found no
counterpart of this characterisation in the matching literature I looked at.  (3) In the complexity literature on
nucleic acids I found no use of auxiliary strands for interpolation: DSW interpolate in the temperature,
Demaine et al. reduce parsimoniously, CHT's "support strands" are part of the gadget, not an
interpolation device (queries 21, 5, 24; D7–D14: failed searches).

**Verdict for (b): closely related result found** — the technique is Valiant's (1979); its transposition
to strands, with the pool/falling-factorial form and the exterior-loop characterisation, was not found
(failed search).

### 3.4 Idea (c): entropic magnification (scale the instance instead of the energy)

**The principle is classical; it appears under several names.**

* *Chains simulate weights* — Valiant 1979 (S12), reduction 10, p. 416: "if we can evaluate this for
  sufficiently small p and q (e.g. p = 2^{−2m}, q = 2^{−3m²} …) then we can compute {A_ij}. Such
  probabilities as 2^{−2m} can be simulated simply by replacing the edge by a chain of 2m edges of
  probability 1/2."  Reduction 11: "The points can be taken as 1 − p = 2^{−i} for i = 1, ···, k + 1 since
  chains of suitable length can simulate these probabilities."  This is exactly "replace a change of the
  weight by a change of the instance".
* *Multiplicities exponential in the size of the configuration* — Valiant 1979, reduction 14 (p. 416):
  "we generate a graph G_k by replacing each edge (u_i, u_j) by the graph with nodes {u_i, u_j} ∪
  {u_ij^1, ···, u_ij^k} and edges … Then each s-t path of length p in G corresponds to k^p s-t paths in
  G_k"; reduction 3 (p. 415): "to each matching of size i in G we intend there to correspond (k!)^i
  allowed matchings in G′ … Hence if Σ I_i is known then, by Fact 6(i), since k! = (2n)! > M_i², the
  value of M_n, the number of perfect matchings in G can be deduced."
* *Blow-up, dominance, truncation* — Sinclair's notes (S13), proof of Theorem 2.4 (p. 2-4): "Construct
  graph G′ by replacing each edge of G by a “chain of diamonds” of length k. Then each (s, t) path in G of
  length ℓ corresponds to 2^{kℓ} paths of length kℓ in G′ … Now we choose k large enough so that the final
  term p_{n−1} 2^{k(n−1)} dominates the sum of all the other terms … With this choice of k, we can read
  off the top coefficient p_{n−1} from the total number of paths in G′ by truncation".  This is the
  structure of the last step of the present proof ("the non-exact terms sum to less than half of one
  exact term; take the integer part").
* *Vertex blow-up at fugacity 1* — Jerrum's notes (S14), proof of Proposition 7.7: "The construction
  replaces vertices by blocks of r vertices and edges by complete bipartite graphs between blocks …
  typical independent sets in G′ reveal maximum independent sets in G."
* *Stretching and thickening* — Goldberg–Jerrum (S16), p. 10: "Informally, a k-stretch of G replaces each
  edge of G by a path of length k, while a k-thickening replaces each edge by a bundle of k parallel
  edges. Specifically, (x′, y′) = (x^k, q/(x^k − 1) + 1) for a k-stretch; (q/(y^k − 1) + 1, y^k) for a
  k-thickening", and p. 11: "Shifts play a key role in the classical study of the complexity of exact
  computation of the Tutte polynomial [10]" ([10] = Jaeger–Vertigan–Welsh 1990, not opened).  In the
  Potts/Ising reading `y = e^{βJ}`, a `k`-thickening is literally DSW's magnification by `k`, carried out
  on the instance at a fixed temperature.
* *In the nucleic-acid hardness literature*, length scaling is used to magnify the energy gap, not the
  entropy: CHT (S5), p. 9:12: "We also show that if the optimal matching of I has size n − i then the
  optimal structure has only P − Ω(iE) base pairs."
* *Physics of two strands of unequal length.*  The two-strand weight used in the proof
  (`Σ_j C(a, j) C(b, j) x^j`) is a homogeneous pairing model of two strands of different lengths; such
  models are studied as the "generalized Poland–Scheraga model" (S23; abstracts only): Garel–Orland
  2004, "a generalization of the PS model which allows for the binding of two strands of unequal lengths
  N_1 and N_2"; Giacomin–Khatib, "a homogeneous pinning model based on a bivariate renewal process";
  Berger–Giacomin–Khatib, "when the excess of bases is not absorbed in a homogeneous fashion along the
  double stranded chain, then it either condensates in a single macroscopic loop or it accumulates into
  an unbound single strand free end."  I did not read these papers; I cannot say whether the Gaussian
  cost `e^{−Θ((w−L)²/w)}` of a length mismatch is stated there in the form needed.

**Difference.**  In every classical instance above the instance transformation gives an *exact* identity
(weight ↦ weight^k, or multiplicity `k^ℓ`).  For strands no such identity exists — scaling the lengths
changes the structure space — and the present work replaces the identity by an asymptotic domination
statement proved by large-deviation bounds (Part I, Lemma 5.5).  I found neither this lemma nor the idea
"scale strand lengths so that inexact packings are exponentially suppressed at fixed temperature" in the
literature (queries 31, 33; failed searches).  DSW's own comment on what is needed is only "a completely
different strategy".

**Verdict for (c): closely related result found** — the technique is a known one (instance blow-up with a
dominant term, going back to Valiant 1979; "stretching/thickening" in the Tutte literature).  The word
"magnification" comes from DSW, where it denotes scaling the energy; the combination "entropic
magnification" and the specific large-deviation mechanism were not found (failed search).  It should be
presented as an adaptation of the blow-up technique, not as a new kind of technique.

### 3.5 Idea (d): one high-precision value at a transcendental Boltzmann factor

**Found in print: Reinhart & De les Coves (S9), Appendix A.2, pp. 37–42.**

> "**Lemma 42** (complexity of approximating Z(m)). Approximating partition functions of M_Ising, Z(m), to
> sufficient, additive precision is as hard as computing them exactly.  Specifically, there exists an
> efficiently computable accuracy δ_n = 2^{−poly(n)} such that, for every n-spin system S_m ∈ M_Ising, a
> rational approximation z satisfying |z − Z_n(m)| ≤ δ_n allows polynomial-time recovery of its energy
> degeneracy vector a(m), and hence its exact partition function in the symbolic form
> e^{−K} Σ_{l=0}^{2K} a_l(m) e^l, where K = n²."

From the proof: "At β = 1, the partition function is uniquely determined by the integer vector a(m) that
records the degeneracy of each energy level. A quantitative version of the transcendence of e implies
that, for a sufficiently small inverse-exponential error δ_n, there is a unique bounded integer vector a
whose corresponding partition-function value is compatible with z … Applying LLL [28] therefore produces
a vector from which a(m), and hence the exact partition function Z_n(m), can be recovered in polynomial
time", using "[8, Theorem 1] implies that there exists an effectively computable constant C > 0 such that
every nonzero integer polynomial q of degree at most d and coefficient height at most h satisfies
|q(e)| > exp(−C d² (d + log h))".  The cited theorem (S10, p. 164, with `S = N + log H`): "THEOREM 1: Let
α be a non-zero algebraic number. Then there exists an effectively computable number C_4 = C_4(α) > 0
such that exp{−C_4 N² S} is a transcendence measure of e^α."

**Relatives.**  Decoding all level counts from *one* value of the partition function is also in the
nucleic-acid papers, but at an instance-dependent magnification rather than at the physical temperature:
DSW Theorem 24 ("can be seen as a number written in base n!"), S3 §7.5 ("just one magnifiable partition
function call with α = k_B T N/ε is enough"); the classical form is Valiant's Fact 6(i) (S12, pp.
412–413: the `a_i` can be deduced from `Σ a_i x_0^i` "if x_0 ≥ A² or 0 < x_0 ≤ A^{−2}").

**Applied to nucleic acids, or stated as an answer to DSW's question?**  Not found: queries 14, 26, 27 and
D16, D27–D31 returned nothing; DSW mention the Lindemann–Weierstrass theorem only for the irrationality
of logarithmic loop energies (Appendix A.2); S3 contains neither "transcend" nor "Lindemann".

**Verdict for (d): found in print** (as the requester already knew).  Its application to the nucleic-acid
partition function: **not found (failed search)**; it is a word-for-word transposition and must be
labelled as an application of a published technique.

### 3.6 Components not on the requester's list, recorded for completeness

* **Counting exact 3-partitions is #P-hard (Part I, Lemma 6.1).**  Close statements are in print.
  Bosboom et al. (S18): "we newly establish strong ASP-hardness and #P-completeness for 3-Dimensional
  Matching, Numerical 4-Dimensional Matching, Numerical 3-Dimensional Matching", by parsimonious
  reductions following "3-Dimensional Matching → 4-Partition → 3-Partition, but replacing k-Partition
  with Numerical k-Dimensional Matching"; DSW Lemma 31: "#4-PARTITION is #P-complete" (weakly
  parsimonious version of Garey–Johnson); S19: 3-Partition and Numerical 3DM "were known to be
  ASP-complete with multisets of integers [BDD+20]".  Lemma 6.1 (from bipartite perfect matchings, with
  an explicit multiplicative factor, into *labelled* bins) is a variant of this standard chain, not a new
  result; a citation should accompany it.
* **Part I, Proposition 7.1** (count of saturated structures; NP-hardness of the decision problem) —
  these theorems are CHT's and DSW's (Theorem 37), as the proof text already says.

---

## 4. Sources I could not open

| source | why | consequence |
|---|---|---|
| R. B. Lyngsø, *Complexity of pseudoknot prediction in simple models*, ICALP 2004, LNCS 3142, 919–931 | Springer: closed access; CiteSeerX links: HTTP 404; author's former web page: not resolvable; Wayback Machine: HTTP 429 / connection reset | its bin-packing reduction is known to me only through DSW's description (Theorem 32) and a one-line machine summary |
| S. Sheikh, R. Backofen, Y. Ponty, *Impact of the energy model on the complexity of RNA folding with pseudoknots*, CPM 2012 (HAL hal-00670232) | HAL served a bot-challenge page instead of the PDF | not used |
| M. Hajiaghayi, PhD thesis, *Study of two biochemical models: chemical reaction networks, and nucleic acid systems*, UBC 2017 (doi:10.14288/1.0357130) | UBC Open Collections served a captcha page | I cannot say whether the thesis contains a different (e.g. number-theoretic) hardness reduction; the search snippet only says the problem "is APX-hard" |
| A. Shalaby, PhD thesis, *Efficiently Computing the Equilibrium Energy Landscape of Nucleic Acid Strands*, Maynooth University | not public: cited in arXiv:2611.27945 as "Defended Nov. 2026. To appear."; not in the Maynooth repository on 2026-11-29 | **an unverifiable risk**: a thesis by the first author of the follow-up, defended this month, on this subject |
| BBWP journal version at the publisher (link.springer.com) and at PubMed Central | publisher: "Client Challenge" page; PMC: reCAPTCHA page | full text obtained instead from Europe PMC's XML (S7) |
| Google Scholar "cited by" lists | "Verifying your request" page | citation lists come only from OpenAlex (2 citing works for DSW) and Semantic Scholar (1), which are known to be incomplete |
| F. Jaeger, D. Vertigan, D. Welsh, Math. Proc. Camb. Phil. Soc. 108 (1990); M. Jerrum, A. Sinclair, SIAM J. Comput. 22 (1993) | not attempted (paywalled); cited through Goldberg–Jerrum and through secondary summaries | the statements attributed to them in §3 are second-hand |
| S. Kano, S. Seki, *Shape Reachability in Oritatami Is Complete for P* (DNA 32) — one of the two works citing DSW | not opened (title and keywords only) | judged irrelevant from title/keywords (co-transcriptional folding model) |
| the other DNA 32 papers, e.g. on thermodynamic binding networks | titles and keywords only | not examined |
| the `WebFetch` tool for `pmc.ncbi.nlm.nih.gov`, `link.springer.com`, `unpaywall.org`, `en.wikipedia.org` | hosts not resolvable from that tool in this session (`curl` reached some of them) | pages were fetched with `curl` where possible |

---

## 5. Limits of this assessment

This was one session of a few hours by an AI system, working through a general web-search tool, the
public APIs of arXiv, OpenAlex, Semantic Scholar, Europe PMC and HAL, and direct downloads of open-access
PDFs.  The search tool returns machine-written summaries; at least two of them were wrong (one named a
wrong co-author of arXiv:2611.27945, one said that DSW prove hardness of counting *all* structures), so
nothing in §3 rests on a summary — only on texts I opened, as listed in §2.  The arXiv API searches
titles and abstracts, not full texts, so a paper that proves a
fixed-temperature result without saying so in its abstract would be missed; Google Scholar was
inaccessible, so the lists of works citing DSW and CHT are those of OpenAlex and Semantic Scholar and are
probably incomplete (theses, talks and very recent preprints are typically absent).  The two most
relevant recent items (arXiv:2610.39731, 29 Oct 2026; arXiv:2611.27945, 20–23 Nov 2026) are one month and
nine days old; anything posted since, anything under review, and anything circulated privately — in
particular the PhD thesis of A. Shalaby, defended this month and not yet public — is invisible to me.
Several sources were read only in part (the table in §2 says which), one requested source (Lyngsø 2004)
could not be opened at all, and quotations are taken from `pdftotext` conversions, in which overlines,
sub- and superscripts are lost; I restored them from page images for CHT pp. 9:11–9:12 and Valiant
pp. 415–416 and by inspection elsewhere, so small typographic deviations are possible.  For the technique
analogues (b) and (c) I sampled the classical counting-complexity literature from memory and then
verified the passages I quote; a specialist in that field may know closer analogues (for instance in the
literature on the monomer–dimer and hard-core models, on "implementations"/"shifts", or on polymer
models), and I did not read the physics literature on the generalized Poland–Scheraga model beyond three
abstracts.  The verdict "not found" for the main claim therefore means exactly this: in these searches,
on this date, I found no paper, preprint or thesis stating or proving #P-hardness of the multi-strand
base-pair partition function at a fixed temperature, and none proving or refuting #P-hardness of counting
all unpseudoknotted structures of an unbounded number of strands.  It does not mean that none exists.
Finally, I assessed the statements as described to me and as written in Part I; I did not verify their
proofs, and novelty of a statement says nothing about its correctness.

---

## 6. What a manuscript would have to cite, on this evidence

* For the problem and the open question: DSW (Future work 3); Shalaby–Woods 2611.27945 (state of the art
  one week before); Shalaby–Woods ICALP 2025 (the question about counting).
* For (a): CHT (template, trim/trim-complement walls, poly-A/poly-T separators); BBWP Theorem 19 (numerical
  partition with repeat strands, richer model — with their own caveat quoted); Lyngsø 2004 and DSW
  Theorem 32 (bin packing / 4-PARTITION, one strand with pseudoknots); Maňuch et al. (3-PARTITION for
  energy barriers).
* For (b) and (c): Valiant 1979 (reductions 6, 10, 14 and Fact 6); Jerrum 1987; Jaeger–Vertigan–Welsh
  1990 (thickening/stretching); optionally Curticapean 2016 (apices).  The text should say that the
  probes and the length scaling are adaptations of these devices.
* For the fixed-parameter programme and the domain-level remark: Jerrum 1987 / Jerrum–Sinclair 1993 /
  Jaeger–Vertigan–Welsh; Demaine et al. Theorem 23 with the observation of §3.1, item 3.
* For (d): Reinhart & De les Coves, Lemma 42; Cijsouw 1974, Theorem 1; Lenstra–Lenstra–Lovász.
* For Lemma 6.1: Bosboom et al. 2020; Garey–Johnson; DSW Lemma 31.
