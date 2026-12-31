"""Reading LAS and tops files, and simple quality control."""
from pathlib import Path

import lasio
import pandas as pd


def read_las(path):
    """Read a LAS file. Returns (lasio.LASFile, DataFrame indexed by depth, depth step).

    lasio reads the null value (e.g. -999.25) as NaN.
    """
    las = lasio.read(Path(path))
    return las, las.df(), float(las.well.STEP.value)


def qc_table(las, df, curves, interval=None):
    """Unit and % missing for each curve, over the whole well and optionally over (top, base)."""
    qc = pd.DataFrame({
        "unit": {c.mnemonic: c.unit for c in las.curves},
        "missing_%_well": df.isna().mean().mul(100).round(1),
    })
    if interval is not None:
        top, base = interval
        qc[f"missing_%_{top:g}_{base:g}m"] = df.loc[top:base].isna().mean().mul(100).round(1)
    return qc.loc[list(curves)]


def badhole(cali, bs, limit_in=1.0):
    """True where the hole is washed out: CALI - BS > limit_in (inches)."""
    return (cali - bs) > limit_in


def read_tops(path):
    """Tops CSV with columns well, group, formation, top_md_m, base_md_m."""
    return pd.read_csv(path)
