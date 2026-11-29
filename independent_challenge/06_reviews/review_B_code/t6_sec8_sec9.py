#!/usr/bin/env python3
"""
t6_sec8_sec9.py -- REVIEW_B: constants of §8, the last display of Lemma 5.5, the bounds of §9.

 A. step 2 of §8:  V^ >= V,  L^ >= ln(1/zeta),  c_0 = 12 + 4 L^ V^ >= 12 + 4 L^ sqrt(V^)  on a grid of x.
 B. the last display of the proof of Lemma 5.5, evaluated at j = J (and above) for many (m, B_0, x),
    80-digit decimals:  line0 <= line1 <= line2 <= line3 <= -1, and (5.2) holds, where
      line0 = k ln m + ln k! - m ln 6 + 2k ln(jB_0) + m ln(4/3) + 4 m L' sqrt(V' N) - j/Lambda
              (the log of  #maps * per-beta bound, before any simplification)
      line1..3 = the three lines printed in the text.
 C. the sizes produced by the algorithm of §8 for graphs with n = 1, 2, 3, 5, 10 (m = n and m = n^2).
 D. §9 (ii), (iii): |kappa| <= K, |kappa'| <= K', Phi_min <= Phi <= Phi_max, |Phi'| <= B X' Phi_max,
    Phi(y) has non-negative coefficients and degree <= B, constant term of Psi is C(B,6).
 E. §9 (version b46a308: x is NOT assumed computable; the reduction reads x~ from the oracle's answer
    on the two-strand system (A^{N-1}, T), Z = 1 + (N-1)x) simulated on brute-forced systems:
    Z(A^{N-1},T) by brute force; |x~ - x| <= 2^-p from an answer of relative accuracy 2^-(p+c_X);
    adversarial perturbation of all oracle answers; |Y~ - Y| <= E_1 2^-p; for m = 1 instances of
    setting 5.4 the whole pipeline floor(F~ + 1/4) = n*.
"""
from fractions import Fraction as F
from decimal import Decimal as D, getcontext
from math import comb, factorial, log, sqrt, log2
import random, sys, time
from psi_lib import psi_text, V_of, zeta_of
from math import ceil
from brute_lib import enumerate_reduced, Z_from_counts, kappa, soft_packing_sum, template, naive_Z_counts

getcontext().prec = 80
t00 = time.time()
fails = 0


def bad(msg):
    global fails
    fails += 1
    print("   FAIL:", msg)


# ------------------------------------------------------------------------------------------------
print("A. step 2 of §8 (x^ = max(x,1/x), V^ = (1+x^)(2+x^)x^, L^ = 2(1+x^)^2, c_0 = 12 + 4 L^ V^)")
nA = 0
for num in range(1, 400):
    for den in (1, 2, 3, 7, 50, 399):
        x = F(num, den)
        xh = max(x, 1 / x)
        Vh = (1 + xh) * (2 + xh) * xh
        Lh = 2 * (1 + xh) ** 2
        c0 = 12 + 4 * Lh * Vh
        V = V_of(float(x)); L = log(1 / zeta_of(float(x)))
        nA += 1
        if not (xh >= 1 and float(Vh) >= V and float(Lh) >= L and Vh >= 1
                and float(c0) >= 12 + 4 * float(Lh) * sqrt(float(Vh))
                and sqrt(float(x)) <= float(xh) and 1 / sqrt(float(x)) <= float(xh)):
            bad(f"step 2 constants at x={x}")
print(f"   {nA} rational x in [1/399, 399]: all inequalities hold")

# ------------------------------------------------------------------------------------------------
print("B. last display of Lemma 5.5 at j >= J  (80-digit decimals)")


def lemma55_lines(m, B0, Vp, Lp, c0, j):
    m_, B0_, j_ = D(m), D(B0), D(j)
    Lam = 8 * (B0_ + 1) * Vp
    k = 3 * m
    N = j_ * B0_ - 6
    lnk_fact = sum(D(i).ln() for i in range(2, k + 1)) if k >= 2 else D(0)
    line0 = (k * m_.ln() + lnk_fact - m_ * D(6).ln() + 2 * k * (j_ * B0_).ln() + m_ * (D(4) / 3).ln()
             + 4 * m_ * Lp * (Vp * N).sqrt() - j_ / Lam)
    line1 = (3 * m_ * m_.ln() + 3 * m_ * (3 * m_).ln() + 6 * m_ * (j_ * B0_).ln() + m_ * (D(4) / 3).ln()
             + 4 * m_ * Lp * (Vp * j_ * B0_).sqrt() - j_ / Lam)
    line2 = 18 * m_ * m_ + m_ + (12 + 4 * Lp * Vp.sqrt()) * m_ * (j_ * B0_).sqrt() - j_ / Lam
    line3 = 18 * m_ * m_ + m_ + c0 * m_ * (j_ * B0_).sqrt() - j_ / Lam
    cond52 = N >= 16 * Vp * (B0_ + 1) ** 2 and N > 4 * Vp
    return line0, line1, line2, line3, cond52


random.seed(12345)
nB = 0
worst = None
for trial in range(1500):
    m = random.choice([1, 1, 2, 3, 5, 10, 40, 1000])
    B0 = random.choice([3, 4, 6, 7, 9, 16, 20, 100, 12607, 28807, 10 ** 6])
    xnum = random.choice([1, 1, 2, 3, 5, 100, 10 ** 4]); xden = random.choice([1, 1, 2, 3, 7, 100, 10 ** 4])
    x = D(xnum) / D(xden)
    sx = x.sqrt()
    V = (1 + sx) * (2 + sx) / sx
    L = (2 * (1 + sx) ** 2).ln()
    which = random.choice(["tight", "sec8", "loose"])
    if which == "tight":
        Vp, Lp = V, L
        c0 = 12 + 4 * Lp * Vp.sqrt()
    elif which == "sec8":
        xh = max(x, 1 / x)
        Vp = (1 + xh) * (2 + xh) * xh; Lp = 2 * (1 + xh) ** 2
        c0 = 12 + 4 * Lp * Vp
    else:
        Vp = V * D(random.choice([1, 2, 10])); Lp = L + D(random.choice([0, 1, 5]))
        c0 = (12 + 4 * Lp * Vp.sqrt()) * D(random.choice([1, 3]))
    Lam = 8 * (D(B0) + 1) * Vp
    J = 4 * Lam ** 2 * c0 ** 2 * D(m) ** 2 * D(B0) + 40 * Lam * D(m) ** 2
    for mult in (1, D("1.0000001"), 2, 1000):
        j = int((J * mult).to_integral_value(rounding="ROUND_CEILING"))
        l0, l1, l2, l3, c52 = lemma55_lines(m, B0, Vp, Lp, c0, j)
        nB += 1
        if not (c52 and l0 <= l1 <= l2 <= l3 <= -1):
            bad(f"Lemma 5.5 last display: m={m} B0={B0} x={x} {which} j={j}: {l0} {l1} {l2} {l3} {c52}")
        if worst is None or l3 > worst[0]:
            worst = (l3, m, B0, str(x), which, mult)
print(f"   {nB} parameter sets (m in 1..1000, B_0 in 3..1e6, x in 1e-4..1e4, V',L' tight / as in §8 / loose): "
      f"(5.2) and line0 <= line1 <= line2 <= line3 <= -1 hold;  largest line3 = {float(worst[0]):.3f} at {worst[1:]}")
# what happens slightly below J?  (not claimed by the lemma; shows how much room the estimate has)
m, B0 = 2, 7
x = D(1); sx = x.sqrt(); V = (1 + sx) * (2 + sx) / sx; L = (2 * (1 + sx) ** 2).ln(); c0 = 12 + 4 * L * V.sqrt()
Lam = 8 * (D(B0) + 1) * V
J = 4 * Lam ** 2 * c0 ** 2 * D(m) ** 2 * D(B0) + 40 * Lam * D(m) ** 2
for frac in ["1", "0.5", "0.3", "0.26", "0.25", "0.2"]:
    j = int(J * D(frac))
    l0, l1, l2, l3, c52 = lemma55_lines(m, B0, V, L, c0, j)
    print(f"   (m=2, B_0=7, x=1) j = {frac} J = {j:.3e}: line0 = {float(l0):.3e}, line3 = {float(l3):.3e}")

# ------------------------------------------------------------------------------------------------
print("C. sizes in the algorithm of §8  (R = n+13, D = 2nR(R+1), B_0 = 30D+7; j = ceil(4 Lam^2 c_0^2 m^2 B_0 + 40 Lam m^2))")
for x in [F(1), F(2), F(1, 2), F(5), F(271828, 100000)]:
    xh = max(x, 1 / x)
    Vh = (1 + xh) * (2 + xh) * xh; Lh = 2 * (1 + xh) ** 2; c0 = 12 + 4 * Lh * Vh
    for n in [1, 2, 3, 5, 10, 100]:
        for m in sorted({n, n * n}):
            R = n + 13; Dd = 2 * n * R * (R + 1); B0 = 30 * Dd + 7
            Lam = 8 * (B0 + 1) * Vh
            J = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
            j = -(-J.numerator // J.denominator)
            B = j * B0; W = m * B
            calls = m * (W + 1)
            bases = 3 * m * B + 2 * m
            print(f"   x={str(x):>13s} n={n:3d} m={m:5d}: B_0={B0:.2e} j={float(j):.2e} B={float(B):.2e} "
                  f"W={float(W):.2e} oracle calls={float(calls):.2e} bases/call<={float(bases):.2e}")
print("   growth exponents (from n=10 to n=100, m=n^2, x=1): ", end="")
vals = {}
for n in (10, 100):
    m = n * n; R = n + 13; Dd = 2 * n * R * (R + 1); B0 = 30 * Dd + 7
    Lam = 8 * (B0 + 1) * 6; c0 = 12 + 4 * 8 * 6
    j = 4 * Lam ** 2 * c0 ** 2 * m ** 2 * B0 + 40 * Lam * m ** 2
    vals[n] = (j, j * B0, m * j * B0, m * (m * j * B0 + 1))
print("j ~ n^%.1f, B ~ n^%.1f, W ~ n^%.1f, #calls ~ n^%.1f" % tuple(log(vals[100][i] / vals[10][i]) / log(10) for i in range(4)))

# ------------------------------------------------------------------------------------------------
print("D. §9 bounds (ii) and (iii)")


def poly_mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j_, bj in enumerate(b):
            c[i + j_] += ai * bj
    return c


def Phi_poly(B):
    """coefficients (in y) of Phi(y) = 6 y^6 sum_n c_n(y) C(B-n, 6), c_n(y) = [z^n](1+yz/(1-z))^(B-6)."""
    a = B - 6
    coef = [0] * (B + 1)
    for n in range(0, B - 6 + 1):
        w = comb(B - n, 6)
        if n == 0:
            coef[6] += 6 * w
        else:
            for i in range(1, min(a, n) + 1):
                coef[6 + i] += 6 * w * comb(a, i) * comb(n - 1, i - 1)
    return coef


def peval(c, y):
    return sum(ci * y ** i for i, ci in enumerate(c))


def pder(c):
    return [i * ci for i, ci in enumerate(c)][1:]


nD = 0
for (xm, xp) in [(F(1, 2), F(3)), (F(1, 10), F(1, 5)), (F(2), F(4)), (F(9, 10), F(11, 10))]:
    X = max(F(1), xp); Xp = max(F(1), 1 / xm)
    ys = [xm + (xp - xm) * F(i, 6) for i in range(7)]
    # (ii)
    for m in (1, 2, 3, 4):
        for W in (2, 5, 9):
            K = 3 * 2 ** (m - 1) * Xp ** (m + W)
            Kp = 3 * 2 ** (m - 1) * (m + W) * Xp ** (m + W + 1)
            for r in range(m):
                for s in range(W + 1):
                    for y in ys:
                        kv = kappa(m, W, r, s, y)
                        # exact derivative: kappa = c * sum_l C(l,s)/l! y^-(m-1+l)
                        cc = F((-1) ** (m - 1 - r + s) * comb(m - 1, r), factorial(m - 1))
                        kd = cc * sum(F(comb(l, s), factorial(l)) * (-(m - 1 + l)) * y ** (-(m + l))
                                      for l in range(s, W + 1))
                        nD += 1
                        if not (abs(kv) <= K and abs(kd) <= Kp):
                            bad(f"(ii) m={m} W={W} r={r} s={s} y={y}")
    # (iii)
    for B in (6, 7, 9, 14, 25):
        c = Phi_poly(B)
        if any(ci < 0 for ci in c) or len(c) - 1 > B:
            bad("Phi coefficients / degree")
        if c[6] != 6 * comb(B, 6):
            bad("constant term of Psi != C(B,6)")
        Phimax = 6 * X ** 6 * B * B ** 6 * 2 ** B * (1 + X) ** B
        Phimin = 6 * Xp ** (-6)
        dc = pder(c)
        for y in ys:
            v = peval(c, y)
            if v != 6 * y ** 6 * psi_text(y, B - 6, 3, B - 6):
                bad("Phi polynomial != 6 y^6 Psi")
            dv = peval(dc, y)
            nD += 1
            if not (Phimin <= v <= Phimax and 0 <= dv <= B * Xp * Phimax and dv <= B / y * v):
                bad(f"(iii) B={B} y={y}")
print(f"   {nD} exact checks of |kappa|<=K, |kappa'|<=K', Phi_min<=Phi<=Phi_max, 0<=Phi'<=(B/y)Phi<=B X' Phi_max")

# ------------------------------------------------------------------------------------------------
print("E. §9 simulated on brute-forced systems (adversarial perturbations)")


def simulate(Bs, ws, x, xm, xp, pipeline):
    m, W = len(Bs), sum(ws)
    counts, _ = enumerate_reduced(Bs, ws)
    X = max(F(1), xp); Xp = max(F(1), 1 / xm)
    N0 = len(template(Bs)) + W + (m - 1) + W          # most bases of a queried system
    Zmax = factorial(N0) * X ** N0
    K = 3 * 2 ** (m - 1) * Xp ** (m + W)
    Kp = 3 * 2 ** (m - 1) * (m + W) * Xp ** (m + W + 1)
    E1 = m * (W + 1) * (2 * Kp + K) * Zmax
    Z = {(r, s): Z_from_counts(counts, r, s, x) for r in range(m) for s in range(W + 1)}
    if any(not (0 < z <= Zmax) for z in Z.values()):
        bad("(i) 0 < Z <= Z_max")
    Y = sum(kappa(m, W, r, s, x) * Z[r, s] for (r, s) in Z)
    cond = sum(abs(kappa(m, W, r, s, x)) * Z[r, s] for (r, s) in Z) / Y
    out = [f"   B={Bs} w={ws} x={x} in [{xm},{xp}]: Y = {Y}, sum|kappa|Z / Y = {float(cond):.3e}, "
           f"log2 E_1 = {log2(E1):.1f}"]
    worst_ratio = F(0)
    if pipeline:
        B = Bs[0]; assert m == 1 and len(ws) == 3 and sum(ws) == B
        Phimax = 6 * X ** 6 * B * B ** 6 * 2 ** B * (1 + X) ** B
        Phimin = 6 * Xp ** (-6)
        E2 = B * Xp * Phimax
        E3 = E1 * Phimin ** (-m) + (m ** (3 * m) + 1) * m * Phimax ** (2 * m - 1) * E2 * Phimin ** (-2 * m)
        Phi = 6 * x ** 6 * psi_text(x, B - 6, 3, B - 6)
        Fv = Y / Phi ** m
        nstar = 1
        if Fv != nstar: bad("F != n* for m = 1")
        p_paper = 3
        while E3 > 2 ** (p_paper - 3):
            p_paper += 1                      # smallest p with E_3 2^-p <= 1/8
        out.append(f"      log2 E_3 = {log2(E3):.1f}; paper's precision p = {p_paper} bits")
    p0 = 1
    while F(1, 2 ** p0) > min(x - xm, xp - x):
        p0 += 1
    # the system (A^{N_A - 1}, T) from which the reduction reads x  (N_A = mB in the text)
    cX = ceil(log2(1 + float(X)))
    N_A = sum(Bs)
    by_size, _ = naive_Z_counts((N_A - 1,), (1,), 0, 0)      # brute force, all strand orders
    if by_size != {0: 1, 1: N_A - 1}: bad("Z(A^{N-1}, T) != 1 + (N-1) x")
    Z_A = 1 + (N_A - 1) * x
    first_ok = None
    plist = list(range(p0, 48)) + ([p_paper] if pipeline else [])
    worst_dx = F(0)
    for p in plist:
        eps = F(1, 2 ** p)
        worstY = F(0); okp = True
        for sx in (+1, -1):
            zA = Z_A * (1 + sx * F(1, 2 ** (p + cX)))       # oracle answer of relative accuracy 2^-(p+c_X)
            xt = (zA - 1) / (N_A - 1)
            if abs(xt - x) > eps or not (xm <= xt <= xp): bad(f"|x~ - x| > 2^-p at p={p}")
            worst_dx = max(worst_dx, abs(xt - x) / eps)
            for mode in (+1, -1):
                # adversarial oracle: push every term in the same direction
                Yt = F(0)
                for (r, s), z in Z.items():
                    kt = kappa(m, W, r, s, xt)
                    sign = 1 if kt >= 0 else -1
                    Yt += kt * z * (1 + mode * sign * eps)
                worstY = max(worstY, abs(Yt - Y))
                if pipeline:
                    Phit = 6 * xt ** 6 * psi_text(xt, B - 6, 3, B - 6)
                    Ft = Yt / Phit ** m
                    if abs(Ft - Fv) > E3 * eps: bad(f"|F~ - F| > E_3 2^-p at p={p}")
                    got = (Ft + F(1, 4)).__floor__()
                    if got != nstar: okp = False
        if worstY > E1 * eps: bad(f"|Y~ - Y| > E_1 2^-p at p={p}")
        worst_ratio = max(worst_ratio, worstY / eps)
        if pipeline:
            if okp and first_ok is None: first_ok = p
            if not okp: first_ok = None
            if p == p_paper and not okp: bad("pipeline fails at the paper's precision")
    out.append(f"      x~ from (A^{N_A-1}, T) [Z = 1 + {N_A-1}x verified by brute force], c_X = {cX}: max |x~ - x| 2^p = {float(worst_dx):.3f} (<= 1)")
    out.append(f"      max |Y~ - Y| 2^p over p = {p0}..47 and adversarial choices: 2^{log2(worst_ratio):.1f}  (<= E_1 = 2^{log2(E1):.1f})")
    if pipeline:
        out.append(f"      floor(F~ + 1/4) = n* for every p >= {first_ok} under these perturbations (paper uses p = {p_paper})")
    print("\n".join(out))


simulate((6,), (2, 2, 2), F(1), F(1, 2), F(2), True)
simulate((6,), (2, 2, 2), F(27, 10), F(2), F(3), True)
simulate((7,), (2, 2, 3), F(3, 2), F(1), F(2), True)
simulate((3, 3), (3, 2), F(3, 2), F(1), F(2), False)
simulate((2, 2, 2), (2, 2), F(1, 2), F(1, 4), F(1), False)
simulate((4, 3), (2, 2, 2), F(2), F(1), F(3), False)

print(f"\n{fails} failures, {time.time()-t00:.1f}s")
sys.exit(1 if fails else 0)
