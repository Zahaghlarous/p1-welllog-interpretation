"""Porosity from density and neutron logs."""
import numpy as np


def density_porosity(rhob, rho_ma, rho_fl):
    return (rho_ma - rhob) / (rho_ma - rho_fl)


def nd_porosity_shale_corrected(rhob, nphi, vsh, rho_ma, rho_fl, rho_sh, nphi_sh, phi_max=0.40):
    """Shale-corrected density and neutron porosity, combined as a quadratic mean (holds up in gas)."""
    phid_sh = density_porosity(rho_sh, rho_ma, rho_fl)
    phidc = np.clip(density_porosity(rhob, rho_ma, rho_fl) - vsh * phid_sh, 0, None)
    phinc = np.clip(nphi - vsh * nphi_sh, 0, None)
    return np.clip(np.sqrt((phidc**2 + phinc**2) / 2), 0, phi_max)
