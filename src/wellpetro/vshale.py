"""Shale volume from gamma ray."""
import numpy as np


def gr_index(gr, gr_clean, gr_shale):
    """Linear gamma-ray index, clipped to 0..1."""
    return np.clip((gr - gr_clean) / (gr_shale - gr_clean), 0, 1)


def larionov_older(igr):
    """Larionov correction for older (pre-Tertiary) rocks."""
    return 0.33 * (2 ** (2 * igr) - 1)
