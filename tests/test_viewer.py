"""The parts of the interactive plots that work something out."""
import numpy as np
import pytest

pytest.importorskip("plotly")
from wellpetro import viewer


def test_position_across_the_track():
    assert viewer.position(60, "GR", viewer.RANGES) == pytest.approx(0.5)
    assert viewer.position(0.45, "NPHI", viewer.RANGES) == pytest.approx(0.25)    # runs from 0.60 down to 0
    x = viewer.position([0.2, 20, 2000, -1], "RDEP", viewer.RANGES)
    assert list(x[:3]) == pytest.approx([0, 0.5, 1]) and np.isnan(x[3])


def test_shading_makes_one_shape_per_interval():
    x, y = viewer.shading(0, 1, [True, True, False, True], np.array([10.0, 11.0, 12.0, 13.0]))
    assert x.count(None) == y.count(None) == 2
    assert y[:4] == [9.5, 10, 11, 11.5] and y[9:12] == [12.5, 13, 13.5]
    assert viewer.shading(0, 1, [False, False], np.array([1.0, 2.0])) == ([], [])


def test_bad_ranges():
    r = viewer.RANGES.copy()
    r.loc["GR", "left"], r.loc["RDEP", "left"], r.loc["SW", "right"] = np.nan, 0, 0
    assert viewer.bad_ranges(r) == ["GR", "RDEP", "SW"] and not viewer.bad_ranges(viewer.RANGES)
