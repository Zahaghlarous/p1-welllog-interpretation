"""Hand-checked cases for each formula. These run without any data file."""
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
