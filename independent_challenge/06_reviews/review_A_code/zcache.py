#!/usr/bin/env python3
"""Brute-force data with an on-disk cache (cache is only for speed; delete zcache.json to recompute).

 Zbf(B, w, r, s)   : coefficient list N[k] of Z_x(S(B; w; r, s)), by enumeration of ALL structures
                     and exhaustive search over strand orders (bf.unpk_search).
 core_table(B, w)  : dict {(b, a): coefficient list of Q(b, a)} where the core structures are found
                     as the unpseudoknotted structures of the probe-free system S(B; w; 0, 0) by the
                     same brute force, and b, a are evaluated literally from section 3.3.
"""
import json
import os
import time
from bf import base_list, all_structures, unpk_search, walled, core_b_a

_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'zcache.json')
_cache = None


def _load():
    global _cache
    if _cache is None:
        if os.path.exists(_PATH):
            with open(_PATH) as f:
                _cache = json.load(f)
        else:
            _cache = {}
    return _cache


def _save():
    with open(_PATH, 'w') as f:
        json.dump(_cache, f)


def Zbf(B, w, r, s, verbose=False):
    c = _load()
    key = f"Z|{tuple(B)}|{tuple(w)}|{r}|{s}"
    if key not in c:
        t0 = time.time()
        system = walled(B, w, r, s)
        bl = base_list(system)
        n = sum(len(x) for x in system)
        N = [0] * (n // 2 + 1)
        tot = 0
        for S in all_structures(system):
            tot += 1
            if unpk_search(system, bl, S):
                N[len(S)] += 1
        while len(N) > 1 and N[-1] == 0:
            N.pop()
        c[key] = {'N': N, 'structures': tot, 'sec': round(time.time() - t0, 2)}
        _save()
    if verbose:
        print(f"   Z{tuple(B)}{tuple(w)} r={r} s={s}: {c[key]['structures']} structures, "
              f"{sum(c[key]['N'])} unpseudoknotted")
    return list(c[key]['N'])


def core_table(B, w):
    c = _load()
    key = f"Core|{tuple(B)}|{tuple(w)}"
    if key not in c:
        t0 = time.time()
        system = walled(B, w, 0, 0)
        bl = base_list(system)
        tab = {}
        tot = 0
        ncore = 0
        for S in all_structures(system):
            tot += 1
            if unpk_search(system, bl, S):
                ncore += 1
                b, a = core_b_a(B, w, bl, S)
                lst = tab.setdefault(f"{b},{a}", [])
                while len(lst) <= len(S):
                    lst.append(0)
                lst[len(S)] += 1
        c[key] = {'tab': tab, 'structures': tot, 'core': ncore, 'sec': round(time.time() - t0, 2)}
        _save()
    out = {}
    for k, v in c[key]['tab'].items():
        b, a = k.split(',')
        out[(int(b), int(a))] = list(v)
    return out, c[key]['structures'], c[key]['core']
