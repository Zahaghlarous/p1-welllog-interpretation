"""Regression test: the package reproduces the P1 notebook result for well 31/2-1.

Reference values come from the original notebook (before the package existed).
Needs data/31_2-1.las, which is git-ignored; see data/README.md to download it.
"""
from io import BytesIO
from pathlib import Path

import matplotlib
import pandas as pd
import pytest

import wellpetro as wp

matplotlib.use("Agg")
ROOT = Path(__file__).resolve().parents[1]
LAS = ROOT / "data" / "31_2-1.las"
pytestmark = pytest.mark.skipif(not LAS.exists(), reason="data/31_2-1.las not found (see data/README.md)")


@pytest.fixture(scope="module")
def run():
    las, df, step = wp.read_las(LAS)
    p = wp.load_params(ROOT / "config" / "31_2-1.json")
    out, results, rw = wp.interpret(df, p, step)
    return las, out, results, rw, p


def test_rw(run):
    assert run[3] == pytest.approx(0.042645, abs=1e-6)


@pytest.mark.parametrize("zone, expected", [
    ("Sognefjord Fm", dict(gross_m=91.96, net_res_m=69.768, net_pay_m=67.184, phi_avg_pay=0.346348,
                           sw_avg_pay=0.027414, vsh_avg_pay=0.112338, phi_h_m=23.269077)),
    ("Upper Heather Fm sands", dict(gross_m=38.0, net_res_m=4.56, net_pay_m=4.56, phi_avg_pay=0.215121,
                                    sw_avg_pay=0.175738, vsh_avg_pay=0.288670, phi_h_m=0.980950)),
])
def test_zone_results(run, zone, expected):
    row = run[2].loc[zone]
    for key, value in expected.items():
        assert row[key] == pytest.approx(value, abs=1e-5), key


def test_sognefjord_qc(run):
    las, out, _, _, p = run
    top, base = p["zones"]["Sognefjord Fm"]
    assert out.loc[top:base, "BADHOLE"].mean() == 0
    qc = wp.qc_table(las, out, ["GR", "RHOB", "NPHI"], (1400, 1800))
    assert (qc["missing_%_1400_1800m"] == 0).all()


def test_upload_matches_path(run):
    _, df, step = wp.read_las(BytesIO(LAS.read_bytes()))
    _, results, rw = wp.interpret(df, run[4], step)
    pd.testing.assert_frame_equal(results, run[2])
    assert rw == run[3]


def test_plots_build(run):
    _, out, _, rw, p = run
    tops = wp.read_tops(ROOT / p["tops_file"])
    for fig in (wp.plots.log_plot(out, tops, 1400, 1600), wp.plots.pickett_plot(out, p, rw, 1400, 1900),
                wp.plots.nd_crossplot(out, p, 1400, 1900), wp.plots.quick_look(out, tops, p, 1380, 1900),
                wp.plots.gr_histogram(out.GR, p["gr_clean"], p["gr_shale"])):
        assert fig.axes
