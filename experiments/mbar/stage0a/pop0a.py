"""Stage 0a -- finite populations on the (phi, psi) torus, harmonic windows, the candidate dictionary.

A population is M points (phi_i, psi_i) in radians.  State 0 (the target) is the uniform law on the
points; a window (c_phi, c_psi, sigma) is the law with weights exp(-b(x_i)),
b = (d(phi, c_phi)^2 + d(psi, c_psi)^2) / (2 sigma^2), d the periodic difference.  Draws with replacement
are exact independent draws, and every population quantity is an enumeration.

Two populations:
  real       the public mdshare ALA2 backbone dihedrals (3 x 250 000 frames), data/README.md;
  surrogate  a synthetic mixture on the torus written from textbook knowledge of a Ramachandran plot,
             used for ALL development and rehearsal, so that nothing is sampled from the real population
             before the protocol is frozen.
"""
import hashlib
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DEG = np.pi / 180.0
REAL_FILE = os.path.join(HERE, "data", "alanine-dipeptide-3x250ns-backbone-dihedrals.npz")
REAL_SHA256 = None            # filled in data/README.md and checked by load_real once the file is registered

SIGMAS_DEG = (15.0, 30.0, 60.0, 120.0)          # stiffness levels of the dictionary and of the scouts
GRID_STEP_DEG = 30.0                            # spacing of the dictionary's centres


def wrap(d):
    """Periodic difference in (-pi, pi]."""
    return (np.asarray(d, float) + np.pi) % (2 * np.pi) - np.pi


def surrogate(seed=20261101, M=750_000):
    """Synthetic development population (NOT the public data): wrapped Gaussians at textbook positions of the
    beta / polyproline, right-handed and left-handed helix regions, a bridge between the first two, and a thin
    uniform background so that every region of the torus has some points."""
    rng = np.random.default_rng(seed)
    comps = [(0.400, (-75.0, 150.0), (18.0, 20.0)),
             (0.150, (-150.0, 155.0), (15.0, 18.0)),
             (0.380, (-75.0, -25.0), (15.0, 20.0)),
             (0.050, (-105.0, 65.0), (30.0, 28.0)),
             (0.014, (55.0, 40.0), (12.0, 18.0)),
             (0.004, (60.0, -150.0), (15.0, 25.0)),
             (0.002, None, None)]
    w = np.array([c[0] for c in comps])
    lab = rng.choice(len(comps), size=M, p=w / w.sum())
    x = np.empty((M, 2))
    for i, (_, mu, sd) in enumerate(comps):
        n = int(np.sum(lab == i))
        if mu is None:
            x[lab == i] = rng.uniform(-180.0, 180.0, size=(n, 2))
        else:
            x[lab == i] = np.asarray(mu) + rng.normal(size=(n, 2)) * np.asarray(sd)
    x = wrap(x * DEG)
    return x[:, 0].copy(), x[:, 1].copy()


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def load_real(expect_sha256=None):
    """The public population: all frames of the three runs, in file order.  Returns (phi, psi) in radians."""
    if expect_sha256 is not None and sha256_of(REAL_FILE) != expect_sha256:
        raise RuntimeError("the data file does not have the registered SHA-256")
    with np.load(REAL_FILE) as z:
        arrs = [np.asarray(z[k], float) for k in sorted(z.files)]
    x = np.concatenate(arrs, axis=0)
    if x.ndim != 2 or x.shape[1] != 2 or np.max(np.abs(x)) > np.pi + 1e-6:
        raise RuntimeError("unexpected layout of the dihedral file: %r" % (x.shape,))
    return x[:, 0].copy(), x[:, 1].copy()


def window_logq(phi, psi, win):
    """ln q of a window (c_phi, c_psi, sigma), all in radians, at the given points (ln q of the target is 0)."""
    c_phi, c_psi, sig = win
    return -(wrap(phi - c_phi) ** 2 + wrap(psi - c_psi) ** 2) / (2.0 * sig * sig)


def state_logq(phi, psi, wins):
    """ln q[i, j] for the states (target, wins[0], wins[1], ...)."""
    out = np.zeros((len(phi), 1 + len(wins)))
    for j, w in enumerate(wins, 1):
        out[:, j] = window_logq(phi, psi, w)
    return out


def umbrella_logq(phi, psi, wins):
    """ln q[i, j] relative to the (unsampled) target for an umbrella-only design: one column per window."""
    return np.column_stack([window_logq(phi, psi, w) for w in wins])


def box_event(phi, psi, box_deg):
    """Indicator of a rectangle (phi_lo, phi_hi, psi_lo, psi_hi) in degrees; an interval may wrap around +-180."""
    def inside(a, lo, hi):
        a = np.asarray(a) / DEG
        return (a >= lo) & (a <= hi) if lo <= hi else (a >= lo) | (a <= hi)
    return inside(phi, box_deg[0], box_deg[1]) & inside(psi, box_deg[2], box_deg[3])


def box_centre(box_deg):
    """Centre of a rectangle in radians (midpoints on the circle)."""
    def mid(lo, hi):
        if lo <= hi:
            return 0.5 * (lo + hi)
        m = 0.5 * (lo + hi + 360.0)
        return m - 360.0 if m > 180.0 else m
    return mid(box_deg[0], box_deg[1]) * DEG, mid(box_deg[2], box_deg[3]) * DEG


def scouts(box_deg):
    """The pilot's exploratory windows: centred at the centre of the event, one per stiffness level."""
    c = box_centre(box_deg)
    return [(c[0], c[1], s * DEG) for s in SIGMAS_DEG]


def dictionary(box_deg):
    """Candidate windows: the scouts, then centres on a regular grid of the torus at every stiffness level.
    Depends on the event only through its centre; does not depend on any data."""
    out = scouts(box_deg)
    g = np.arange(-180.0 + GRID_STEP_DEG / 2.0, 180.0, GRID_STEP_DEG)
    for a in g:
        for b in g:
            for s in SIGMAS_DEG:
                out.append((a * DEG, b * DEG, s * DEG))
    return out


def umbrella_ladder(n_windows=6, sigma_deg=30.0):
    """A conventional umbrella-only design along phi: windows at equal spacing in phi, harmonic in phi only
    (an infinitely soft restraint in psi is written as a very large sigma there)."""
    step = 360.0 / n_windows
    return [((-180.0 + step / 2.0 + i * step) * DEG, sigma_deg * DEG) for i in range(n_windows)]


def phi_window_logq(phi, win):
    c_phi, sig = win
    return -wrap(phi - c_phi) ** 2 / (2.0 * sig * sig)


def fmt_window(win):
    return "(%.0f, %.0f; sigma %.0f)" % (win[0] / DEG, win[1] / DEG, win[2] / DEG)
