"""Formation-water resistivity and water saturation."""
import numpy as np


def rw_from_water_sand(phi, rt, a=1.0, m=2.0):
    """Rw from a water-bearing sand (Sw = 1) with m fixed: median of phi^m * Rt, divided by a.

    Also returns the apparent m from a free log-log fit, as a check.
    """
    rw = np.median(phi**m * rt) / a
    slope, _ = np.polyfit(np.log10(phi), np.log10(rt), 1)
    return rw, -slope


def sw_archie(rt, phi, rw, a=1.0, m=2.0, n=2.0):
    return np.clip((a * rw / (phi**m * rt)) ** (1 / n), 0, 1)


def sw_simandoux(rt, phi, vsh, rw, rsh, a=1.0, m=2.0):
    """Simandoux solved for Sw with n = 2."""
    c = vsh / rsh
    return np.clip((a * rw / (2 * phi**m)) * (np.sqrt(c**2 + 4 * phi**m / (a * rw * rt)) - c), 0, 1)
