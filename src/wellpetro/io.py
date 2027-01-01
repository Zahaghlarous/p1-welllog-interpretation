"""Reading LAS and tops files, and simple quality control."""
from io import StringIO
from pathlib import Path

import lasio
import pandas as pd


def read_las(source):
    """Read a LAS file from a path or an open file (e.g. a web upload). Returns (lasio.LASFile, DataFrame indexed by depth, depth step).

    lasio reads the null value (e.g. -999.25) as NaN.
    """
    if hasattr(source, "read"):
        text = source.read()
        if isinstance(text, bytes):
            try:
                text = text.decode("utf-8-sig")
            except UnicodeDecodeError:    # older LAS files are often Windows/Latin-1 text
                text = text.decode("latin-1")
        las = lasio.read(StringIO(text))
    else:
        las = lasio.read(Path(source))
    return las, las.df(), float(las.well.STEP.value)


def to_standard_units(df, step, depth_unit):
    """Convert depth to m, NPHI to v/v, RHOB to g/cc, and CALI and BS to inches, where needed.

    Depth goes by its unit label. The curves go by their values, because labels can be wrong and the
    ranges do not overlap. Returns (new df, step, list of the conversions made).
    """
    df, done = df.copy(), []
    if depth_unit.strip().lower() in ("f", "ft", "feet", "foot"):
        df.index, step = df.index * 0.3048, step * 0.3048
        done.append("depth from feet to m")
    # shortcut: a caliper in cm is not recognised (it only affects the bad-hole flag), add it if such a file turns up
    for curve, limit, factor, text in [("NPHI", 1, 0.01, "% to v/v"), ("RHOB", 10, 0.001, "kg/m3 to g/cc"),
                                       ("CALI", 50, 1 / 25.4, "mm to inches"), ("BS", 50, 1 / 25.4, "mm to inches")]:
        if df[curve].median() > limit:
            df[curve] = df[curve] * factor
            done.append(f"{curve} from {text}")
    return df, step, done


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
