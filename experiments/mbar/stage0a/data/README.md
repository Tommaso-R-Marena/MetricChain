# Public data used by stage 0a

`alanine-dipeptide-3x250ns-backbone-dihedrals.npz` — backbone dihedral angles (φ, ψ) of alanine
dipeptide from three independent molecular-dynamics runs of 250 ns each, one frame per picosecond:
three arrays `arr_0`, `arr_1`, `arr_2` of shape (250 000, 2), `float32`, radians.

| | |
|---|---|
| source | mdshare, Computational Molecular Biology Group, Freie Universität Berlin: <https://markovmodel.github.io/mdshare/ALA2/>; file <https://ftp.imp.fu-berlin.de/pub/cmb-data/alanine-dipeptide-3x250ns-backbone-dihedrals.npz> |
| downloaded | 2026-11-29, 03:29 UTC, unchanged |
| size, SHA-256 | 6 000 544 bytes, `f5ad30768a7cf3451b3061cb2ecb7f7d1de8c13044534376d26a6653d4cd5717` |
| licence | Creative Commons Attribution 4.0 International (stated on <https://markovmodel.github.io/mdshare/>: "Unless stated otherwise, the provided data … is licensed under a Creative Commons Attribution 4.0 International License") |
| citations asked for by the provider | F. Nüske et al., *Markov state models from short non-equilibrium simulations — analysis and correction of estimation bias*, J. Chem. Phys. 146 (2017) 094104; C. Wehmeyer and F. Noé, *Time-lagged autoencoders: deep learning of slow collective variables for molecular kinetics*, J. Chem. Phys. 148 (2018) 241703 |
| simulation, as stated on the data-set page | ACEMD; AMBER ff-99SB-ILDN; Langevin integrator, 2 fs; 300 K; 651 TIP3P waters in a periodic box of (2.3222 nm)³; PME; bonds to hydrogens constrained |

**How it is used.**  The 750 000 frames are treated as an *exact finite population*: the target state
is the uniform distribution on these points, window states are exponential tilts of it, and draws with
replacement are exact independent draws.  **No statement about the molecule, the force field or
molecular-dynamics sampling is made from it**: the three runs themselves differ (the fraction of
frames with φ > 0 is 3.2 %, 1.6 % and 4.1 %), so the population is not the equilibrium distribution of
the model, and it does not need to be for this use.

No new simulation was run.  Nothing in this file has anything to do with the sealed held-out material
of the programme.
