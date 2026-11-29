# Stage 0a — a finite-population test on stored frames of a public data set

Directive D-14 (`docs/engineering/DIRECTIVES.md`); stage 0a of `docs/engineering/phase3/PROPOSAL.md`.
Read `PROTOCOL.md` first (frozen before the run), then `docs/engineering/phase3/STAGE0A.md` (the result).

| file | what |
|---|---|
| `PROTOCOL.md` | events, pilot-selection procedure, comparison methods, decision criteria, predictions — committed before any draw from the real population |
| `s0a.py` | the population, exact samplers, the multistate estimate and its error, the design rule, the campaigns (certificates through `metricchain_eng.certinf`) |
| `exp_s0a.py` | the experiment (`--population real` or `surrogate`) |
| `tables_s0a.py` | tables, the decision criteria and the predictions, computed from the result file |
| `posthoc_s0a.py` | **added after the run**: an independent recount of the criteria and descriptive figures (none enters a criterion) |
| `enumerate_population.py` | histograms and exact event probabilities (no sampling) |
| `results/` | `population_enumeration.txt`; `s0a_<population>.json.gz` (every repetition; the scripts write and read the plain `.json`, the repository stores it compressed), `s0a_<population>_summary.json`, `TABLES_<population>.md`, logs; `POSTHOC_real.md` (post hoc).  `real` is the registered run, `surrogate` the rehearsal on a synthetic stand-in population (not evidence) |
| `tests/eng/test_stage0a.py` (repository root) | six tests of the machinery on small populations |

## The data

The file is not stored here.  It is public (mdshare collection, "alanine dipeptide", CC BY 4.0, data-set page
<https://markovmodel.github.io/mdshare/ALA2>):

    mkdir -p experiments/eng/phase3/data/mdshare_ala2
    curl -o experiments/eng/phase3/data/mdshare_ala2/alanine-dipeptide-3x250ns-backbone-dihedrals.npz \
         http://ftp.imp.fu-berlin.de/pub/cmb-data/alanine-dipeptide-3x250ns-backbone-dihedrals.npz
    sha256sum experiments/eng/phase3/data/mdshare_ala2/*.npz
    # f5ad30768a7cf3451b3061cb2ecb7f7d1de8c13044534376d26a6653d4cd5717   (6 000 544 bytes)

It is treated as untrusted input: kept in a directory of its own, read with `allow_pickle=False`, by a Python
started with `-I` (isolated mode; the scripts add the package path themselves).

## Commands

    D=experiments/eng/phase3/data/mdshare_ala2/alanine-dipeptide-3x250ns-backbone-dihedrals.npz
    python -I experiments/eng/phase3/stage0a/enumerate_population.py $D
    python -I experiments/eng/phase3/stage0a/exp_s0a.py --population surrogate --reps 42 --chunk 2     # rehearsal, not evidence
    python -I experiments/eng/phase3/stage0a/exp_s0a.py --population real --data $D                    # the registered run
    python -I experiments/eng/phase3/stage0a/tables_s0a.py real > experiments/eng/phase3/stage0a/results/TABLES_real.md
    python -I experiments/eng/phase3/stage0a/posthoc_s0a.py real $D > experiments/eng/phase3/stage0a/results/POSTHOC_real.md
    PYTHONPATH=src python -m pytest tests/eng/test_stage0a.py

The registered run takes about ten CPU-hours (seven processes: about an hour and three quarters); the run of
2026-11-29 took 1 h 46 min.  Both table scripts read the compressed per-repetition file stored here, so the
tables can be regenerated without repeating the run and without the data file (the last section of
`POSTHOC_real.md` needs the data file).

**Result** (`docs/engineering/phase3/STAGE0A.md`): the first clause of the gate is not met — the
certificate is 4.0, 12.0 and 4.4 times wider than the standard interval in logarithmic excess (allowed:
2.5) — and no certified value was wrong.  This is a test on an exact finite population with independent
draws; it is not a validation of molecular-dynamics sampling.
