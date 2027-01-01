"""Hand-checked cases for each formula. These run without any data file."""
from io import BytesIO

import numpy as np
import pandas as pd
import pytest

import wellpetro as wp


def test_gr_index_linear_and_clipped():
    np.testing.assert_allclose(wp.gr_index(np.array([20, 33, 49.5, 66, 90]), 33, 66), [0, 0, 0.5, 1, 1])


def test_larionov_older_end_points():
    assert wp.larionov_older(0) == 0
    assert wp.larionov_older(1) == pytest.approx(0.99)
    assert wp.larionov_older(0.5) == pytest.approx(0.33)


def test_density_porosity():
    assert wp.density_porosity(2.65, 2.65, 1.0) == 0
    assert wp.density_porosity(1.0, 2.65, 1.0) == 1
    assert wp.density_porosity(2.32, 2.65, 1.0) == pytest.approx(0.2)


def test_nd_porosity_clean_sand_without_gas():
    # Clean sand (Vsh = 0) where density and neutron agree: the quadratic mean equals both.
    phi = wp.nd_porosity_shale_corrected(2.32, 0.2, 0.0, 2.65, 1.0, 2.29, 0.42)
    assert phi == pytest.approx(0.2)


def test_nd_porosity_capped():
    assert wp.nd_porosity_shale_corrected(1.5, 0.6, 0.0, 2.65, 1.0, 2.29, 0.42) == pytest.approx(0.40)


def test_archie_water_sand_is_one():
    # Rt = a Rw / phi^m means Sw = 1.
    assert wp.sw_archie(0.05 / 0.25**2, 0.25, 0.05) == pytest.approx(1.0)
    assert wp.sw_archie(4 * 0.05 / 0.25**2, 0.25, 0.05) == pytest.approx(0.5)


def test_simandoux_equals_archie_without_shale():
    rt, phi, rw = 20.0, 0.25, 0.05
    assert wp.sw_simandoux(rt, phi, 0.0, rw, 3.0) == pytest.approx(wp.sw_archie(rt, phi, rw))


def test_simandoux_solves_its_equation():
    rt, phi, vsh, rw, rsh = 15.0, 0.22, 0.3, 0.05, 3.0
    sw = wp.sw_simandoux(rt, phi, vsh, rw, rsh)
    assert phi**2 / rw * sw**2 + vsh / rsh * sw == pytest.approx(1 / rt)


def test_rw_from_water_sand_recovers_rw():
    phi = np.linspace(0.15, 0.30, 20)
    rw, m_apparent = wp.rw_from_water_sand(phi, 0.04 / phi**2)
    assert rw == pytest.approx(0.04)
    assert m_apparent == pytest.approx(2.0)


def test_pay_flags_and_summary():
    df = pd.DataFrame({"VSH": [0.1, 0.5, 0.1, 0.1], "PHIE": [0.3, 0.3, 0.05, 0.3], "SW": [0.2, 0.2, 0.2, 0.8]},
                      index=[100.0, 100.5, 101.0, 101.5])
    df["RES"], df["PAY"] = wp.pay_flags(df.VSH, df.PHIE, df.SW, 0.4, 0.1, 0.5)
    assert df.RES.tolist() == [True, False, False, True]
    assert df.PAY.tolist() == [True, False, False, False]
    s = wp.summarise(df, 100.0, 101.5, 0.5)
    assert s.gross_m == 2.0 and s.net_res_m == 1.0 and s.net_pay_m == 0.5
    assert s.phi_avg_pay == pytest.approx(0.3) and s.sw_avg_pay == pytest.approx(0.2)


def test_params_round_trip(tmp_path):
    p = {"a": 1.0, "Rw": None, "zones": {"A": [1, 2]}}
    wp.save_params(p, tmp_path / "p.json")
    assert wp.load_params(tmp_path / "p.json") == p


LAS_TEXT = """~Version
VERS. 2.0 :
WRAP. NO :
~Well
STRT.M 100.0 :
STOP.M 100.5 :
STEP.M 0.5 :
NULL. -999.25 :
COMP. Sjø :
~Curve
DEPT.M :
GR.gAPI :
~ASCII
100.0 50.0
100.5 -999.25
"""


@pytest.mark.parametrize("encoding", ["utf-8", "latin-1"])
def test_read_las_from_upload(encoding):
    las, df, step = wp.read_las(BytesIO(LAS_TEXT.encode(encoding)))
    assert step == 0.5 and df.GR.iloc[0] == 50 and np.isnan(df.GR.iloc[1])
    assert las.well.COMP.value == "Sjø"


def test_to_standard_units():
    good = pd.DataFrame({"NPHI": [0.2, 0.3], "RHOB": [2.2, 2.4], "CALI": [12.5, 13.0], "BS": [12.25, 12.25]},
                        index=[1000.0, 1000.5])
    same, step, done = wp.to_standard_units(good, 0.5, "M")
    pd.testing.assert_frame_equal(same, good)
    assert step == 0.5 and done == []

    other = good * [100, 1000, 25.4, 25.4]
    other.index = good.index / 0.3048
    back, step, done = wp.to_standard_units(other, 0.5 / 0.3048, "FT")
    pd.testing.assert_frame_equal(back, good)
    assert step == pytest.approx(0.5) and len(done) == 5


def sand_and_params():
    """Ten samples of clean, porous, water-bearing sand with simple parameters."""
    df = pd.DataFrame({"GR": 30.0, "RHOB": 2.32, "NPHI": 0.2, "RDEP": 1.0, "CALI": 8.5, "BS": 8.5},
                      index=100.0 + np.arange(10))
    p = dict(zones={"A": [100, 104]}, water_top=105, water_base=109, gr_clean=33, gr_shale=66, rho_ma=2.65,
             rho_fl=1.0, rho_sh=2.29, nphi_sh=0.42, a=1, m=2, n=2, Rw=None, Rsh=3, vsh_simandoux=0.15,
             vsh_cut=0.4, phi_cut=0.1, sw_cut=0.5, badhole_in=1)
    return df, p


def test_interpret_names_missing_curves():
    df, p = sand_and_params()
    with pytest.raises(ValueError, match="missing these curves: NPHI, BS"):
        wp.interpret(df.drop(columns=["BS", "NPHI"]), p, 1.0)


def test_interpret_zone_outside_log():
    df, p = sand_and_params()
    with pytest.raises(ValueError, match="Zone 'A'"):
        wp.interpret(df, dict(p, zones={"A": [900, 950]}), 1.0)


def test_interpret_empty_water_sand():
    df, p = sand_and_params()
    empty = dict(p, water_top=900, water_base=950)
    with pytest.raises(ValueError, match="water sand"):
        wp.interpret(df, empty, 1.0)
    assert wp.interpret(df, dict(empty, Rw=0.05), 1.0)[2] == 0.05    # fine when Rw is entered by hand
