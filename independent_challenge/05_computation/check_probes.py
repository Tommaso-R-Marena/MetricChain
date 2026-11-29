"""Checks, by exhaustive enumeration, of the two statements behind the probe-strand
method (Lemmas E and P of ../04_proofs):

(E) for an unpseudoknotted structure the set of exposed unpaired bases (bases on a
    face of the polymer graph that contains a nick) does not depend on the strand
    order chosen;
(P) if r single-base strands of letter L are added to a system, the number of
    unpseudoknotted structures with k pairs of the enlarged system is
        sum over structures S of the old system, and i >= 0, with |S| + i = k, of
        C(r, i) * e_L(S) * (e_L(S)-1) * ... * (e_L(S)-i+1),
    where e_L(S) is the number of exposed unpaired bases of S complementary to L;
    for two probe letters that are not complementary to each other the two factors
    multiply.

Run:  python3 check_probes.py        (about a minute)
"""
import sys
from math import comb
from bpm_enum import enumerate_structures, exposure, partition_polynomial, poly_trim

COMPL = {"A": "T", "T": "A", "C": "G", "G": "C"}


def falling(a, i):
    out = 1
    for t in range(i):
        out *= (a - t)
    return out


def exposed_counts(strands, same_strand_adjacent_ok=True):
    """list of (number of pairs, {letter: number of exposed unpaired bases with that letter})
    over all structures; also checks statement (E)."""
    res = enumerate_structures(strands, same_strand_adjacent_ok)
    out = []
    n_multi = 0
    for s, orders in res.items():
        exps = [frozenset(exposure(strands, s, o)) for o in orders]
        if len(set(exps)) != 1:
            raise AssertionError(("exposure depends on the order", strands, sorted(s), orders))
        if len(orders) > 1:
            n_multi += 1
        cnt = {"A": 0, "C": 0, "G": 0, "T": 0}
        for (t, i) in exps[0]:
            cnt[strands[t][i]] += 1
        out.append((len(s), cnt))
    return out, len(res), n_multi


def predicted(core_stats, probes):
    """probes: dict letter -> r.  The probe letters must be pairwise non-complementary."""
    letters = list(probes)
    for a in letters:
        for b in letters:
            assert COMPL[a] != b
    poly = {}
    for k, cnt in core_stats:
        # product over probe letters of sum_i C(r,i) [e]_i x^i
        terms = {0: 1}
        for L, r in probes.items():
            e = cnt[COMPL[L]]
            new = {}
            for d, c in terms.items():
                for i in range(0, min(r, e) + 1):
                    new[d + i] = new.get(d + i, 0) + c * comb(r, i) * falling(e, i)
            terms = new
        for d, c in terms.items():
            poly[k + d] = poly.get(k + d, 0) + c
    out = [0] * (max(poly) + 1)
    for d, c in poly.items():
        out[d] = c
    return poly_trim(out)


def run():
    cases = [
        # (core strands, probes, adjacent pairs inside a strand allowed?)
        (["AAGAA", "TT", "TT"], {"C": 1}, True),
        (["AAGAA", "TT", "TT"], {"A": 2}, True),
        (["AAGAA", "TT", "TT"], {"C": 1, "A": 2}, True),
        (["AAGAAGAA", "TT", "T"], {"C": 2, "A": 1}, True),
        (["GATC", "CTAG"], {"C": 2}, True),
        (["GATC", "CTAG"], {"A": 1, "G": 1}, False),
        (["AATT", "AT"], {"T": 2}, True),
        (["ACGT", "CG", "T"], {"C": 2}, True),
        (["ACGTACGT"], {"G": 3}, True),
        (["ACGTACGT"], {"G": 2, "T": 1}, False),
        (["GGAACC", "TT"], {"C": 2}, True),
        (["GCATGC", "AT", "GC"], {"A": 2}, False),
    ]
    ok = True
    for core, probes, adj in cases:
        stats, nstruct, nmulti = exposed_counts(core, adj)
        pred = predicted(stats, probes)
        full = list(core)
        for L, r in probes.items():
            full += [L] * r
        brute = poly_trim(partition_polynomial(full, same_strand_adjacent_ok=adj))
        good = (brute == pred)
        ok &= good
        print(("OK  " if good else "FAIL"), core, probes, "adjacent" if adj else "no-adjacent",
              "| core structures:", nstruct, "(with several valid orders:", str(nmulti) + ")",
              "| polynomial:", brute if good else (brute, pred))
        sys.stdout.flush()
    print("ALL OK" if ok else "SOME CHECK FAILED")
    return ok


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
