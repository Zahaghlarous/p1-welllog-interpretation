"""The Streamlit page, run without a browser."""
import json
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import wellpetro as wp

ROOT = Path(__file__).resolve().parents[1]
LAS = ROOT / "data" / "31_2-1.las"
needs_las = pytest.mark.skipif(not LAS.exists(), reason="data/31_2-1.las not found (see data/README.md)")


def upload(content, tops=None):
    at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    assert not at.exception
    at.file_uploader(key="las").set_value(("well.las", content, "text/plain"))
    if tops is not None:
        at.file_uploader(key="tops").set_value(("tops.csv", tops, "text/csv"))
    at.run()
    assert not at.exception
    return at


def compute(at):
    at.button(key="compute").click().run()
    assert not at.exception
    return at


def table(at, column):
    """The table on the page that has this column."""
    return next(d.value for d in at.dataframe if column in d.value.columns)


@needs_las
def test_31_2_1_reference_results():
    at = compute(upload(LAS.read_bytes(), (ROOT / "config" / "31_2-1_tops.csv").read_bytes()))
    assert not at.error and not at.warning
    assert table(at, "unit").loc["GR", "unit"] == "gAPI"
    results = table(at, "net_pay_m")
    sognefjord = results.loc["Sognefjord Fm"]
    assert sognefjord.gross_m == pytest.approx(91.96)
    assert sognefjord.net_pay_m == pytest.approx(67.184)
    assert sognefjord.phi_avg_pay == pytest.approx(0.346)
    assert sognefjord.sw_avg_pay == pytest.approx(0.027)
    assert results.loc["Upper Heather Fm sands", "net_pay_m"] == pytest.approx(4.56)
    assert any("Rw = 0.0426 ohm.m, computed" in c.value for c in at.caption)


@needs_las
def test_sidebar_changes_reach_the_results():
    at = compute(upload(LAS.read_bytes()))
    at.number_input(key="phi_cut").set_value(0.35)
    compute(at)
    assert table(at, "net_pay_m").loc["Sognefjord Fm", "net_pay_m"] < 67
    at.checkbox(key="compute_rw").uncheck()
    at.number_input(key="Rw").set_value(0.1)
    compute(at)
    assert any("Rw = 0.1000 ohm.m, entered by hand" in c.value for c in at.caption)
    at.number_input(key="gr_shale").set_value(10.0)
    compute(at)
    assert "GR shale must be above" in at.error[0].value


def has_results(at):
    return any("net_pay_m" in d.value.columns for d in at.dataframe)


@needs_las
def test_nothing_is_computed_until_compute_is_pressed():
    at = upload(LAS.read_bytes())
    assert not has_results(at) and "press Compute" in at.info[0].value
    assert has_results(compute(at))
    assert has_results(at.run())    # results stay on the page
    at.file_uploader(key="las").set_value(("other.las", LAS.read_bytes(), "text/plain")).run()
    assert not has_results(at)    # a new file clears the old results
    at.file_uploader(key="las").clear().run()
    at.button(key="demo_button").click().run()
    assert has_results(at)


def test_every_parameter_waits_for_the_button():
    at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    controls = [*at.sidebar.number_input, *at.sidebar.checkbox]
    assert len(controls) == 19 and all(c.proto.form_id == "parameters" for c in controls)


@needs_las
def test_bad_tops_and_other_well_give_warnings():
    las = LAS.read_bytes().replace(b"31/2-1 ", b"99/9-9 ", 1)
    at = compute(upload(las, b"name,depth\nA,1450\n"))
    text = " ".join(w.value for w in at.warning)
    assert "Tops not used" in text and "well 99/9-9" in text
    assert len(table(at, "net_pay_m")) == 2


@needs_las
def test_demo_button_and_downloads(tmp_path):
    at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    at.button(key="demo_button").click().run()
    assert table(at, "net_pay_m").loc["Sognefjord Fm", "net_pay_m"] == pytest.approx(67.184)    # no Compute needed
    with patch("streamlit.download_button") as download:
        at.number_input(key="phi_cut").set_value(0.12)
        compute(at)    # the demo stays loaded after a change
    assert not at.exception and not at.error and not at.warning
    assert any("CC BY 4.0" in c.value for c in at.caption)
    (_, csv, csv_name, _), (_, params, params_name, _) = [call.args for call in download.call_args_list]
    assert (csv_name, params_name) == ("31_2-1_results.csv", "31_2-1_params.json")

    # The two files agree: running the package with the downloaded parameters gives the downloaded results.
    (tmp_path / "p.json").write_text(params)
    p = wp.load_params(tmp_path / "p.json")
    assert p["phi_cut"] == 0.12 and p["Rw"] is None and p["well"] == "31/2-1"
    _, df, step = wp.read_las(LAS)
    _, results, _ = wp.interpret(df, p, step)
    pd.testing.assert_frame_equal(pd.read_csv(StringIO(csv), index_col="zone"), results, check_names=False)


@pytest.mark.parametrize("site_up", [True, False])
def test_demo_download_when_there_is_no_local_file(site_up):
    st.cache_data.clear()
    with patch("pathlib.Path.exists", return_value=False), patch("urllib.request.urlopen") as site:
        site.return_value.__enter__.return_value.read.return_value = b"not a LAS file"
        site.side_effect = None if site_up else URLError("no connection")
        at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
        at.button(key="demo_button").click().run()
    st.cache_data.clear()
    assert site.called and not at.exception
    assert ("Could not read" if site_up else "Could not download the demo well") in at.error[0].value


def test_broken_file_gives_a_message():
    at = upload(b"this is not a LAS file")
    assert "Could not read" in at.error[0].value


def test_warns_about_feet_and_missing_curves():
    at = upload(b"~V\nVERS. 2.0 :\nWRAP. NO :\n~W\nSTEP.FT 0.5 :\nNULL. -999.25 :\n"
                b"~C\nDEPT.FT :\nGR.gAPI :\n~A\n100.0 50.0\n100.5 60.0\n")
    assert any("'FT'" in w.value for w in at.warning)
    assert "RHOB, NPHI, RDEP, CALI, BS" in compute(at).error[0].value
