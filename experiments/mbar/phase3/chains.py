"""Division 9, Phase III -- exactly solvable correlated samplers on grids.

Everything a control with "exact answers" needs:
  * grid systems with free energies by enumeration (harmonic ladders of Phase II, a double well);
  * reversible Markov chains with a given invariant law: lazy independence chains
    rho I + (1 - rho) Pi  and Metropolis chains with uniform proposals within +-w grid points
    (optionally lazy), as explicit transition matrices;
  * exact statistical inefficiency of any function under a stationary chain, exact spectrum;
  * simulation (lazy chains: vectorised in time; any kernel: inverse CDF, vectorised over replicates);
  * the initial-positive-sequence estimator of the statistical inefficiency (Geyer 1992);
  * MBAR on grid counts (the same objective as d9mbar.estimators.mbar, aggregated over equal points).

Nothing here certifies anything; it is the machinery of the experiments.
"""
import numpy as np
from scipy.special import logsumexp

# ----------------------------------------------------------------------------- systems
_HARMONIC = {
    "bottleneck": ([0, 1, 2, 4.6, 5.6, 6.6], np.ones(6), np.ones(6)),
    "widths": (0.5 * np.arange(5), 2.0 ** np.arange(5), np.ones(5)),
    "homogeneous": (1.0 * np.arange(5), np.ones(5), np.ones(5)),
    "costly_middle": (1.2 * np.arange(5), np.ones(5), np.array([1.0, 1.0, 20.0, 1.0, 1.0])),
}


def _finish(name, grid, logq, cost, c=None):
    logZ = logsumexp(logq, axis=1)
    P = np.exp(logq - logZ[:, None])
    f = -logZ
    K = logq.shape[0]
    if c is None:
        c = np.zeros(K)
        c[0], c[-1] = -1.0, 1.0
    return dict(name=name, K=K, J=logq.shape[1], grid=grid, logq=logq, P=P, f=f - f[0],
                cost=np.asarray(cost, float), c=np.asarray(c, float))


def harmonic_grid(name, J=200):
    """The harmonic systems of bench_allocation.py on a grid of J points that covers six standard
    deviations of every state; counting measure on the grid; free energies by enumeration."""
    x0, ks, cost = (np.asarray(v, float) for v in _HARMONIC[name])
    sig = 1.0 / np.sqrt(ks)
    grid = np.linspace((x0 - 6 * sig).min(), (x0 + 6 * sig).max(), J)
    logq = -0.5 * ks[:, None] * (grid[None, :] - x0[:, None]) ** 2
    return _finish(name, grid, logq, cost)


def double_well_grid(height=12.0, kb=18.0, centres=(-1.0, -0.5, 0.0, 0.5, 1.0), J=400, lim=2.6,
                     hidden=None):
    """Umbrella sampling of the double well  height (x^2 - 1)^2  with biases kb (x - c_k)^2 / 2.
    hidden = (position, depth, width): an additional narrow basin  -depth exp(-(x-pos)^2/(2 width^2))
    in the unbiased energy (used for the 'missed region' control)."""
    grid = np.linspace(-lim, lim, J)
    u0 = height * (grid ** 2 - 1) ** 2
    if hidden is not None:
        pos, depth, width = hidden
        u0 = u0 - depth * np.exp(-0.5 * ((grid - pos) / width) ** 2)
    cen = np.asarray(centres, float)
    logq = -(u0[None, :] + 0.5 * kb * (grid[None, :] - cen[:, None]) ** 2)
    return _finish("double_well", grid, logq, np.ones(len(cen)))


# ----------------------------------------------------------------------------- kernels
def lazy_kernel(p, rho):
    J = len(p)
    return rho * np.eye(J) + (1 - rho) * np.tile(p, (J, 1))


def metropolis_kernel(p, w, lam=0.0):
    """Metropolis chain for the law p on {0..J-1}: proposal uniform on the 2w points at distance
    1..w (a proposal outside the grid or to a point of zero mass is rejected), then laziness lam."""
    J = len(p)
    T = np.zeros((J, J))
    q = 1.0 / (2 * w)
    for d in range(1, w + 1):
        for sgn in (-1, 1):
            i = np.arange(J)
            j = i + sgn * d
            ok = (j >= 0) & (j < J) & (p > 0)
            i, j = i[ok], j[ok]
            acc = np.minimum(1.0, p[j] / p[i])
            T[i, j] += q * acc
    T[np.arange(J), np.arange(J)] += 1.0 - T.sum(axis=1)
    return lam * np.eye(J) + (1 - lam) * T


def inefficiency(T, p, func):
    """Exact statistical inefficiency 1 + 2 sum_{t>=1} corr(func(X_0), func(X_t)) of a stationary
    chain with kernel T and invariant law p (fundamental matrix)."""
    f = func - p @ func
    var = p @ (f * f)
    if var <= 0:
        return 1.0
    J = len(p)
    sup = p > 0
    Z = np.linalg.solve(np.eye(sup.sum()) - T[np.ix_(sup, sup)] + np.tile(p[sup], (sup.sum(), 1)), f[sup])
    gamma = 2 * (p[sup] @ (f[sup] * Z)) - var
    return float(gamma / var)


def slem(T, p):
    """Second largest eigenvalue modulus of a reversible kernel (symmetrised on the support)."""
    sup = p > 0
    d = np.sqrt(p[sup])
    S = (d[:, None] * T[np.ix_(sup, sup)]) / d[None, :]
    ev = np.linalg.eigvalsh((S + S.T) / 2)
    ev = np.sort(np.abs(ev))
    return float(ev[-2])


def tune_metropolis(p, func, target, wmax=None):
    """Step size w and laziness lam of a Metropolis chain whose inefficiency for `func` is `target`:
    the smallest w whose inefficiency is at most the target, plus the laziness that raises it to the
    target exactly.  If no step size is fast enough, the fastest one with no laziness (the target is
    then not attained).  Returns (w, lam, attained inefficiency)."""
    J = len(p)
    wmax = J - 1 if wmax is None else wmax
    gs = np.array([inefficiency(metropolis_kernel(p, w), p, func) for w in range(1, wmax + 1)])
    wbest = int(np.argmin(gs)) + 1
    below = np.nonzero(gs[:wbest] <= target)[0]
    if len(below) == 0:
        return wbest, 0.0, float(gs[wbest - 1])
    w = int(below[0]) + 1
    g = gs[w - 1]
    lam = (target - g) / (target + 1.0)
    return w, float(lam), float(inefficiency(metropolis_kernel(p, w, lam), p, func))


# ----------------------------------------------------------------------------- simulation
def lazy_chain(rng, p, rho, n, x_prev=None):
    """n steps of rho I + (1-rho) Pi; x_prev = state before the first step (None: stationary start)."""
    if n <= 0:
        return np.zeros(0, dtype=np.int16)
    fresh = rng.choice(len(p), size=n, p=p)
    hold = rng.random(n) < rho
    if x_prev is None:
        hold[0] = False
    idx = np.maximum.accumulate(np.where(hold, 0, np.arange(n)))
    x = fresh[idx]
    if x_prev is not None and hold[0]:
        first = int(np.argmin(hold)) if not hold.all() else n
        x[:first] = x_prev
    return x.astype(np.int16)


def kernel_chains(T, x_start, u):
    """Chains of a general kernel, vectorised over replicates.  x_start[r] is the state BEFORE the
    first step, u[r, t] in [0, 1) the uniform of step t.  Returns x[r, t], t = 0..n-1 (after each step)."""
    cdf = np.cumsum(T, axis=1)
    cdf[:, -1] = 1.0
    R, n = u.shape
    out = np.empty((R, n), dtype=np.int16)
    x = np.asarray(x_start, dtype=np.int64).copy()
    for t in range(n):
        x = np.minimum(np.sum(cdf[x] < u[:, t][:, None], axis=1), T.shape[0] - 1)
        out[:, t] = x
    return out


# ----------------------------------------------------------------------------- estimators
def ips_inefficiency(series):
    """Initial positive sequence estimator (Geyer 1992) of the statistical inefficiency."""
    a = np.asarray(series, float)
    n = len(a)
    if n < 4:
        return 1.0
    a = a - a.mean()
    v = a @ a / n
    if v <= 0:
        return 1.0
    m = 1 << int(2 * n - 1).bit_length()
    fa = np.fft.rfft(a, m)
    rho = np.fft.irfft(fa * np.conj(fa), m)[:n] / (n * v)
    G = rho[0:n - (n % 2):2] + rho[1:n:2]
    neg = np.nonzero(G <= 0)[0]
    k = int(neg[0]) if len(neg) else len(G)
    return float(max(1.0, -1.0 + 2.0 * G[:k].sum()))


def mbar_grid(logq, counts, tol=1e-11, maxit=200):
    """MBAR for samples on a grid, from the K x J matrix of counts (the objective of
    d9mbar.estimators.mbar aggregated over equal points).  Returns (f with f[0] = 0, info)."""
    counts = np.asarray(counts, float)
    Nk = counts.sum(axis=1)
    nx = counts.sum(axis=0)
    samp = Nk > 0
    cols = nx > 0
    N = Nk.sum()
    K = samp.sum()
    with np.errstate(divide="ignore"):
        A = np.log(Nk[samp])[None, :] + logq[samp][:, cols].T        # (Jc, K)
    w = nx[cols] / N
    t = Nk[samp] / N
    # start: free energies of the states relative to the pooled empirical measure
    f = -logsumexp(A - np.log(Nk[samp])[None, :] + np.log(w)[:, None], axis=0)
    f -= f[0]

    def val_grad(fv):
        Z = A + fv
        lse = logsumexp(Z, axis=1)
        pm = np.exp(Z - lse[:, None])
        return float(w @ lse - t @ fv), (w @ pm) - t, pm

    val, g, pm = val_grad(f)
    ok = False
    for it in range(maxit):
        if np.max(np.abs(g)) <= tol:
            ok = True
            break
        H = (pm * w[:, None]).T @ pm
        H = np.diag(w @ pm) - H
        try:
            d = np.zeros(K)
            d[1:] = np.linalg.solve(H[1:, 1:], -g[1:])
        except np.linalg.LinAlgError:
            break
        step, dec = 1.0, float(-g @ d)
        while step > 1e-8:
            new = f + step * d
            v2, g2, pm2 = val_grad(new)
            if np.isfinite(v2) and v2 <= val - 1e-4 * step * dec + 1e-15:
                break
            step /= 2
        else:
            break
        f, val, g, pm = new, v2, g2, pm2
    # free energies of all states (sampled or not) from the fitted base measure
    #   g(x) = n(x) / sum_j N_j e^{f_j} q_j(x),   f_k = -log sum_x g(x) q_k(x)
    logg = np.log(nx[cols]) - logsumexp(A + f, axis=1)
    full = -logsumexp(logq[:, cols] + logg[None, :], axis=1)
    return full - full[0], dict(converged=bool(ok), grad=float(np.max(np.abs(g))), iterations=it)


def fitted_grid(logq, counts, f):
    """Fitted distributions of all states on the grid from the NPMLE of the base measure (rows sum
    to 1); columns never visited have mass zero."""
    counts = np.asarray(counts, float)
    Nk = counts.sum(axis=1)
    nx = counts.sum(axis=0)
    samp = Nk > 0
    cols = nx > 0
    logden = logsumexp(np.log(Nk[samp])[:, None] + f[samp][:, None] + logq[samp][:, cols], axis=0)
    logg = np.log(nx[cols]) - logden
    logP = logq[:, cols] + logg[None, :]
    logP -= logsumexp(logP, axis=1)[:, None]
    P = np.zeros(logq.shape)
    P[:, cols] = np.exp(logP)
    return P


def expand(logq, counts):
    """(U, labels) of the samples behind a K x J count matrix (for the routines that want samples)."""
    counts = np.asarray(counts).astype(int)
    k_idx, x_idx = np.nonzero(counts)
    rep = counts[k_idx, x_idx]
    labels = np.repeat(k_idx, rep)
    xs = np.repeat(x_idx, rep)
    return -logq[:, xs].T, labels, xs
