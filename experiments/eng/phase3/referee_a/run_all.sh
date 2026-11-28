#!/usr/bin/env bash
# Regenerates every output of the referee-A numerical attack.  Run from this directory with the
# project's Python environment active.  Single thread; the two queues can run side by side
# (at most two processes).  Each program takes from a few seconds to a few minutes of processor
# time; the longest is lr_weak_overlap.py 4 (about four minutes).
#
#   bash run_all.sh A     # the complete procedure of Theorem M1(c): m1_exact.py I, S, II
#   bash run_all.sh B     # everything else
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p out
run() {            # run <log name> <program and arguments...>
    local log="out/$1.log"
    shift
    python -W ignore -u "$@" > "$log" 2>&1
    echo "$* -> $log (exit $?)"
}
case "${1:-}" in
A)
    run m1_exact_partI  m1_exact.py I
    run m1_exact_partS  m1_exact.py S
    run m1_exact_partII m1_exact.py II
    ;;
B)
    run lr_region_exact   lr_region_exact.py
    run lr_weak_overlap_1 lr_weak_overlap.py 1
    run lr_weak_overlap_2 lr_weak_overlap.py 2
    run lr_weak_overlap_3 lr_weak_overlap.py 3
    run lr_weak_overlap_4 lr_weak_overlap.py 4
    run envelope_checks   envelope_checks.py
    run bridge_exact      bridge_exact.py
    run duality_checks    duality_checks.py
    run m2_checks         m2_checks.py
    run m3_checks         m3_checks.py
    run section4_checks   section4_checks.py
    ;;
*)
    echo "usage: bash run_all.sh A|B" >&2
    exit 2
    ;;
esac
