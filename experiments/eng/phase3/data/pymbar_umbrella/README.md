# Public data used in experiment E: umbrella sampling of a valine side-chain torsion

`centers.dat` (26 umbrella centres in degrees and spring constants in kJ/mol/rad²), `prod{0..25}_dihed.xvg`
(501 snapshots of the χ torsion per umbrella, 0.2 ps apart) and `LICENSE.pymbar` (MIT) are byte-for-byte
copies of the files of the same names on the branch `research/phase2-certified-mbar` at commit `8d6bb08`,
directory `experiments/mbar/data/pymbar_umbrella/`.  According to that division's provenance note they were
copied unchanged from the PyMBAR repository, <https://github.com/choderalab/pymbar>, commit
`ed40ec3bbef03bb08938ad1a74d459b0d1ab81f7`, directory `examples/umbrella-sampling-fes/data/`; this division
did not download them again and did not compare them with the upstream repository.

Source of the simulations: D. L. Mobley, A. P. Graves, J. D. Chodera, A. C. McReynolds, B. K. Shoichet,
K. A. Dill, "Predicting absolute ligand binding free energies to a simple model site", J. Mol. Biol. 371
(2007) 1118–1134 (valine 111 of T4 lysozyme L99A with benzene bound).  All umbrellas are at 300 K, so the
energy files of the example are not needed and are not here.

An existing public data set with no ground truth: what is computed from it (`../../exp_e.py`) is
development evidence about usability, not an evaluation of correctness, and has nothing to do with the
sealed held-out material of the programme.
