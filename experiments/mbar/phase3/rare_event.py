"""Division 9, Phase III -- independent implementation of the composed rare-event certificate.

The certificate is Theorem M1 of the certified-inference division (docs/engineering/phase2/
MBAR_INTEGRATION.md at 2d0255f on research/phase2-certified-inference): an upper confidence bound for
P_k(A) from a stratified multistate sample, obtained from (i) simultaneous intervals for the free-energy
differences f_j - f_k and (ii) a product (betting) test on the pooled sample with the density ratio
p_k/m enclosed pointwise.  Nothing of their code is used: the models are rebuilt from their definitions,
the region is the one of our Theorem B2 implemented here on grid counts (and checked against
d9mbar.certificates), the product test is written from the statement of the theorem.

For data on a grid every sum over draws is a sum over grid points with multiplicities.
"""
import numpy as np
from scipy.special import logsumexp

import chains as ch

# ----------------------------------------------------------------------------- models
ENG = {"R10": dict(h=10.0, kappa=1500.0), "R14": dict(h=14.0, kappa=2200.0)}
ENG_CENTRES = (0.30, 0.35, 0.40, 0.44, 0.47, 0.50)


def eng_model(name, M=1000):
    """The double-well ladders of the certified-inference division: state 0 is the target, states 1-6
    are harmonic windows from the left well to the top of the barrier; event 0.45 <= x <= 0.55."""
    p = ENG[name]
    x = (np.arange(M) + 0.5) / M
    V = p["h"] * ((x - 0.25) * (x - 0.75) / 0.0625) ** 2 + 2.0 * x
    logq = np.stack([-V] + [-V - 0.5 * p["kappa"] * (x - c) ** 2 for c in ENG_CENTRES])
    logZ = logsumexp(logq, axis=1)
    P = np.exp(logq - logZ[:, None])
    A = (x >= 0.45) & (x <= 0.55)
    return dict(name=name, x=x, logq=logq, P=P, f=-logZ + logZ[0], K=logq.shape[0], J=M, event=A,
                p_event=float(P[0][A].sum()))


# ----------------------------------------------------------------------------- region on grid counts
class GridRegion:
    """The likelihood-ratio region of Theorem B2 for data on a grid.

    counts_b: list over batches of K x J count matrices.  The first `skip` batches only train the
    plug-in; batch b >= skip enters with the plug-in fitted on the batches before it and with its own
    proportions.  The region is { f : Phi(f) <= level },  Phi(f) = sum_b sum_x n_b(x) log sum_j
    beta^b_j e^{f_j} q_j(x) - sum_k N_k f_k,  level = log(1/alpha) + sum_b Phi_b(f'_b)."""

    def __init__(self, logq, counts_b, alpha, skip=1):
        self.K = logq.shape[0]
        rows, wts, tk, level = [], [], np.zeros(self.K), np.log(1.0 / alpha)
        self.status = "OK"
        cum = np.zeros_like(counts_b[0], dtype=float)
        for b, cb in enumerate(counts_b):
            cb = np.asarray(cb, float)
            if b >= skip:
                nb = cb.sum(axis=1)
                if np.any(cum.sum(axis=1) == 0) or nb.sum() == 0:
                    self.status = "ABSTAIN_PLUGIN"
                    break
                fp, info = ch.mbar_grid(logq, cum)          # any f' computed from earlier batches is a valid plug-in
                if not np.all(np.isfinite(fp)):
                    self.status = "ABSTAIN_NUMERICS"
                    break
                cols = cb.sum(axis=0) > 0
                with np.errstate(divide="ignore"):
                    Ab = np.log(nb / nb.sum())[None, :] + logq[:, cols].T          # states absent from the batch: -inf
                wb = cb.sum(axis=0)[cols]
                level += float(wb @ logsumexp(Ab + fp, axis=1) - nb @ fp)
                rows.append(Ab)
                wts.append(wb)
                tk += nb
            cum += cb
        if self.status == "OK" and not rows:
            self.status = "ABSTAIN_NO_DATA"
        if self.status != "OK":
            return
        self.A, self.w, self.t, self.level = np.vstack(rows), np.concatenate(wts), tk, level
        self.fhat, self.phi_min, ok = self._minimise(None, None, np.zeros(self.K))
        if not ok:
            self.status = "ABSTAIN_NUMERICS"
        elif self.phi_min > self.level:
            self.status = "REJECT_MODEL"

    def phi(self, f):
        return float(self.w @ logsumexp(self.A + f, axis=1) - self.t @ f)

    def _minimise(self, c, theta, f0, tol=1e-9, maxit=200):
        """min Phi over the gauge sum f = 0, optionally with c.f = theta.  Returns (f, value, verified)."""
        K = self.K
        C = np.ones((1, K)) if c is None else np.vstack([np.ones(K), c])
        rhs = np.zeros(1) if c is None else np.array([0.0, theta])
        fpart = np.linalg.lstsq(C, rhs, rcond=None)[0]
        _, sv, Vt = np.linalg.svd(C)
        Nsp = Vt[len(sv):].T                                                    # null space, K x (K - rank)
        if Nsp.shape[1] == 0:                                                   # two states: nothing to minimise over
            return fpart, self.phi(fpart), True
        v = Nsp.T @ (f0 - fpart)

        def vg(v):
            f = fpart + Nsp @ v
            Z = self.A + f
            lse = logsumexp(Z, axis=1)
            pm = np.exp(Z - lse[:, None])
            g = (self.w @ pm) - self.t
            return float(self.w @ lse - self.t @ f), Nsp.T @ g, pm

        val, g, pm = vg(v)
        scale = max(self.w.sum(), 1.0)
        for _ in range(maxit):
            if np.max(np.abs(g)) <= tol * scale:
                return fpart + Nsp @ v, val, True
            H = np.diag(self.w @ pm) - (pm * self.w[:, None]).T @ pm
            Hn = Nsp.T @ H @ Nsp
            try:
                d = np.linalg.solve(Hn + 1e-12 * np.trace(Hn) / len(v) * np.eye(len(v)), -g)
            except np.linalg.LinAlgError:
                break
            dec, step = float(-g @ d), 1.0
            if not dec > 0:
                break
            while step > 1e-10:
                v2 = v + step * d
                val2, g2, pm2 = vg(v2)
                if np.isfinite(val2) and val2 <= val - 1e-4 * step * dec + 1e-12 * abs(val):
                    break
                step /= 2
            else:
                break
            v, val, g, pm = v2, val2, g2, pm2
        return fpart + Nsp @ v, val, bool(np.max(np.abs(g)) <= 1e-6 * scale)

    def interval(self, c, xtol=1e-7):
        """[inf, sup] of c.f over the region; an unverified profile value counts as inside."""
        c = np.asarray(c, float)
        th0 = float(c @ self.fhat)
        out = []
        for sgn in (-1.0, 1.0):
            def inside(t, f0):
                f, val, ok = self._minimise(c, th0 + sgn * t, f0)
                return (not ok) or val <= self.level, f
            lo, flo, step, hi = 0.0, self.fhat, 0.1, None
            for _ in range(60):
                ins, f = inside(step, flo)
                if not ins:
                    hi = step
                    break
                lo, flo, step = step, f, step * 2
            if hi is None:
                out.append(sgn * np.inf)
                continue
            while hi - lo > xtol * max(1.0, hi):
                mid = 0.5 * (lo + hi)
                ins, f = inside(mid, flo)
                if ins:
                    lo, flo = mid, f
                else:
                    hi = mid
            out.append(th0 + sgn * (hi + 2 * xtol * max(1.0, hi)))
        return out[0], out[1]


def split_counts(idx_by_state, J, parts):
    """K x J counts of each of `parts` consecutive, equal parts of every state's draws."""
    out = []
    for b in range(parts):
        out.append(np.stack([np.bincount(d[(len(d) * b) // parts:(len(d) * (b + 1)) // parts], minlength=J)
                             for d in idx_by_state]))
    return out


# ----------------------------------------------------------------------------- the certificate
BETS = 0.5 ** np.arange(1, 15)                 # bets lambda = BETS / B, fixed in advance


BETS_WIDE = np.array([0.999, 0.99, 0.9, 0.75, 0.5, 0.25, 0.1, 0.03, 0.01, 0.003, 0.001])   # post hoc alternative grid


def product_bound(nv, z_event, z_off, event, B, delta, bets=None):
    """Smallest tau in (0, 1] at which  mean_r prod_n (1 - (BETS_r/B) zbar_tau(x_n)) >= 1/delta,
    zbar_tau = U (1 - tau) on the event, - L tau off it;  nv = validation counts on the grid,
    z_event = U (used on the event), z_off = L (used off the event).  Returns 1.0 if none."""
    target = np.log(1.0 / delta)
    bets = BETS if bets is None else bets
    ne, no = nv[event], nv[~event]
    ue, lo_ = z_event[event], z_off[~event]

    def logwealth(tau):
        lw = np.array([ne @ np.log1p(-(b / B) * ue * (1 - tau)) + no @ np.log1p((b / B) * lo_ * tau) for b in bets])
        return logsumexp(lw) - np.log(len(bets))

    if logwealth(1.0) < target:
        return 1.0
    a, b = -40.0, 0.0                                          # log tau
    if logwealth(np.exp(a)) >= target:
        return float(np.exp(a))
    for _ in range(80):
        mid = 0.5 * (a + b)
        if logwealth(np.exp(mid)) >= target:
            b = mid
        else:
            a = mid
    return float(np.exp(b))


def product_bound_mass(nv, z_event, event, B, delta, bets=None):
    """The product test with the summand  zbar_tau = U 1_A - tau  (Proposition E5 of MATHEMATICS_PHASE3.md):
    because E_m[p_k/m] = 1 exactly, a draw outside the event contributes the constant -tau, and only the
    upper envelope ON the event is needed.  Same hypotheses as product_bound; B >= sup_A U."""
    target = np.log(1.0 / delta)
    bets = BETS if bets is None else bets
    ne, n_off = nv[event], float(nv[~event].sum())
    ue = z_event[event]

    def logwealth(tau):
        lw = np.array([ne @ np.log1p(-(b / B) * (ue - tau)) + n_off * np.log1p((b / B) * tau) for b in bets])
        return logsumexp(lw) - np.log(len(bets))

    if logwealth(1.0) < target:
        return 1.0
    a, b = -40.0, 0.0
    if logwealth(np.exp(a)) >= target:
        return float(np.exp(a))
    for _ in range(80):
        mid = 0.5 * (a + b)
        if logwealth(np.exp(mid)) >= target:
            b = mid
        else:
            a = mid
    return float(np.exp(b))


def certify(model, idx_by_state, alpha_f=0.02, delta=0.03, region="LR2val", k=0, bound_factor=4.0, mass=False, bets=None):
    """Upper confidence bound for P_k(event) at level alpha_f + delta (Theorem M1(c), Gamma = 1, no
    measured averages, all states pooled).  idx_by_state[j]: the draws of state j (grid indices) in the
    order drawn; the first half of each is the pilot, the second half the validation part.

    region = 'LR2val': free-energy intervals from the region on the validation half with the plug-in
             from the pilot (the construction of the certified-inference division);
    region = 'LR8all': from the region of Theorem B2 on ALL draws, eight batches.
    """
    logq, K, J, A = model["logq"], model["K"], model["J"], model["event"]
    pil, val = split_counts(idx_by_state, J, 2)
    out = dict(status="OK", value=1.0)
    f0, info = ch.mbar_grid(logq, pil)                  # the centre need not be exact (it only centres the enclosure)
    if not np.all(np.isfinite(f0)):
        return dict(status="ABSTAIN_PILOT", value=1.0)
    reg = GridRegion(logq, [pil, val], alpha_f) if region == "LR2val" else \
        GridRegion(logq, split_counts(idx_by_state, J, 8), alpha_f)
    if reg.status != "OK":
        return dict(status=reg.status, value=1.0)
    lo, hi = np.zeros(K), np.zeros(K)
    for j in range(K):
        if j != k:
            c = np.zeros(K)
            c[j], c[k] = 1.0, -1.0
            lo[j], hi[j] = reg.interval(c)
    out["halfwidth"] = ((hi - lo) / 2).tolist()
    out["covers"] = bool(all(lo[j] <= model["f"][j] - model["f"][k] <= hi[j] for j in range(K)))
    if not np.all(np.isfinite(lo)) or not np.all(np.isfinite(hi)):
        return dict(out, status="ABSTAIN_INFINITE")
    a, b = lo - (f0 - f0[k]), hi - (f0 - f0[k])                 # enclosure of h_j - h_k
    nvk = val.sum(axis=1)
    s = nvk / nvk.sum()
    with np.errstate(divide="ignore"):
        lt = np.log(s)[:, None] + f0[:, None] + logq                 # log of s_j e^{f0_j} q_j(x)
    lden = logsumexp(lt, axis=0)
    W0 = np.exp(f0[k] + logq[k] - lden)
    om = np.exp(lt - lden[None, :])
    rho_hi = 1.0 / (om * np.exp(a)[:, None]).sum(axis=0)
    rho_lo = 1.0 / (om * np.exp(b)[:, None]).sum(axis=0)
    U, L = W0 * rho_hi, W0 * rho_lo
    B = bound_factor * float(np.max(W0[A]))                      # fixed from the pilot (and the geometry of A)
    out["B"] = B
    if float(np.max(U[A])) > B:
        return dict(out, status="ABSTAIN_BOUND")
    nv = val.sum(axis=0).astype(float)
    out["value"] = product_bound_mass(nv, U, A, B, delta, bets) if mass else product_bound(nv, U, L, A, B, delta, bets)
    return out


def certify_target_only(model, idx, delta=0.05, bets=None):
    """All draws from the target; second half: product test with W = 1 (Theorem M1 with one state)."""
    J, A = model["J"], model["event"]
    nv = np.bincount(idx[len(idx) // 2:], minlength=J).astype(float)
    one = np.ones(J)
    return dict(status="OK", value=product_bound(nv, one, one, A, 1.0, delta, bets))


def point_estimate(model, idx_by_state, k=0):
    """MBAR estimate of P_k(event) from all draws (no certificate)."""
    counts = np.stack([np.bincount(d, minlength=model["J"]) for d in idx_by_state])
    f, info = ch.mbar_grid(model["logq"], counts)
    Pg = ch.fitted_grid(model["logq"], counts, f)
    return float(Pg[k][model["event"]].sum())
