"""The whole workflow in one call."""
import numpy as np
import pandas as pd

from .io import badhole
from .netpay import pay_flags, summarise
from .porosity import density_porosity, nd_porosity_shale_corrected
from .saturation import rw_from_water_sand, sw_archie, sw_simandoux
from .vshale import gr_index, larionov_older


def interpret(df, p, step):
    """Run QC flag, Vsh, porosity, Rw, Sw and net pay on a log DataFrame.

    df: curves GR, RHOB, NPHI, RDEP, CALI, BS, indexed by depth (m MD).
    p: parameters (see config/31_2-1.json). If p["Rw"] is None, Rw comes from the water sand.
    Returns (df with new columns, results table per zone, Rw used). df is not changed in place.
    """
    df = df.copy()
    df["BADHOLE"] = badhole(df["CALI"], df["BS"], p["badhole_in"])
    df["IGR"] = gr_index(df["GR"], p["gr_clean"], p["gr_shale"])
    df["VSH"] = larionov_older(df["IGR"])
    df["PHID"] = density_porosity(df["RHOB"], p["rho_ma"], p["rho_fl"])
    df["PHIE"] = nd_porosity_shale_corrected(df["RHOB"], df["NPHI"], df["VSH"],
                                             p["rho_ma"], p["rho_fl"], p["rho_sh"], p["nphi_sh"])

    rw = p["Rw"]
    if rw is None:
        w = water_sand(df, p)
        rw, _ = rw_from_water_sand(w.PHIE, w.RDEP, p["a"], p["m"])

    phi = df["PHIE"].where(df["PHIE"] > 0.01)
    df["SW_AR"] = sw_archie(df["RDEP"], phi, rw, p["a"], p["m"], p["n"])
    df["SW_SIM"] = sw_simandoux(df["RDEP"], phi, df["VSH"], rw, p["Rsh"], p["a"], p["m"])
    df["SW"] = np.where(df["VSH"] > p["vsh_simandoux"], df["SW_SIM"], df["SW_AR"])

    df["RES"], pay = pay_flags(df["VSH"], df["PHIE"], df["SW"], p["vsh_cut"], p["phi_cut"], p["sw_cut"])
    # Pay is only counted inside the zones of interest.
    in_zone = np.zeros(len(df), dtype=bool)
    for top, base in p["zones"].values():
        in_zone |= (df.index >= top) & (df.index <= base)
    df["PAY"] = in_zone & pay

    results = pd.DataFrame({name: summarise(df, top, base, step) for name, (top, base) in p["zones"].items()}).T
    return df, results, rw


def water_sand(df, p, vsh_max=0.3, phi_min=0.1):
    """Clean, porous samples in the water sand, used for Rw."""
    w = df.loc[p["water_top"]:p["water_base"]].dropna(subset=["PHIE", "RDEP"])
    return w[(w.VSH < vsh_max) & (w.PHIE > phi_min)]
