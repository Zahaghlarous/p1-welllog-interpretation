"""The Streamlit page, run without a browser."""
import json
from io import StringIO
from pathlib import Path
from unittest.mock import patch
from urllib.error import URLError

import lasio
import numpy as np
import pandas as pd
import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

import wellpetro as wp
from wellpetro import viewer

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
    controls = [*at.sidebar.number_input, *at.sidebar.checkbox, *at.sidebar.text_area]
    assert len(controls) == 20 and all(c.proto.form_id == "parameters" for c in controls)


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
        at.text_area(key="notes").set_value("Porosity cutoff: a test")
        compute(at)    # the demo stays loaded after a change
    assert not at.exception and not at.error and not at.warning
    assert any("CC BY 4.0" in c.value for c in at.caption)
    (_, csv, csv_name, _), (_, curves, curves_name, _), (_, params, params_name, _) = [call.args for call in download.call_args_list]
    assert (csv_name, curves_name, params_name) == ("31_2-1_results.csv", "31_2-1_curves.csv", "31_2-1_params.json")

    # The files agree: running the package with the downloaded parameters gives the downloaded results and curves.
    (tmp_path / "p.json").write_text(params)
    p = wp.load_params(tmp_path / "p.json")
    assert p["phi_cut"] == 0.12 and p["Rw"] is None and p["well"] == "31/2-1"
    assert p["_notes"] == "Porosity cutoff: a test"
    _, df, step = wp.read_las(LAS)
    logs, results, _ = wp.interpret(df, p, step)
    saved = pd.read_csv(StringIO(curves), index_col="DEPTH_M")
    assert len(saved) == len(logs) and saved.PAY.sum() * step == pytest.approx(results.net_pay_m.sum())
    for curve in ("GR", "VSH", "PHIE", "SW"):
        np.testing.assert_allclose(saved[curve], logs[curve], atol=1e-4)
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


@needs_las
def test_renamed_curves_and_other_units_give_the_reference_results():
    las = lasio.read(LAS)
    las["NPHI"] = las["NPHI"] * 100
    las["RHOB"] = las["RHOB"] * 1000
    las.curves["NPHI"].mnemonic = "TNPH"
    las.curves["GR"].mnemonic = "ECGR"
    text = StringIO()
    las.write(text, version=2.0, STEP=0.152)
    at = upload(text.getvalue().encode())
    assert at.error[0].value.endswith("choose the curve for: GR, NPHI")
    boxes = {box.label: box for box in at.selectbox}
    boxes["GR"].set_value("ECGR")
    boxes["NPHI"].set_value("TNPH")
    compute(at)
    assert not at.error
    assert any("NPHI from % to v/v, RHOB from kg/m3 to g/cc" in w.value for w in at.warning)
    sognefjord = table(at, "net_pay_m").loc["Sognefjord Fm"]
    assert sognefjord.net_pay_m == pytest.approx(67.184) and sognefjord.phi_avg_pay == pytest.approx(0.346)
    {box.label: box for box in at.selectbox}["GR"].set_value("TNPH").run()
    assert "chosen twice" in at.error[0].value and not has_results(at)


def editor(use=None, **edits):
    """Stand-in for st.data_editor: set the zone ticks, or {curve: (left, right)} in the ranges table."""
    def edited(df, **kwargs):
        df = df.copy()
        if "use" in df and use is not None:
            df["use"] = use
        if "left" in df:
            for curve, edges in edits.items():
                df.loc[curve, ["left", "right"]] = edges
        return df
    return patch("streamlit.data_editor", edited)


@needs_las
def test_viewer_shows_raw_logs_first_and_follows_depths_and_ranges():
    with patch("wellpetro.viewer.log_view", wraps=viewer.log_view) as view:
        at = upload(LAS.read_bytes())
        logs, *_, lo, hi, _ = view.call_args.args
        assert (lo, hi) == (1400, 1825) and "PAY" not in logs
        assert any("P5 = " in c.value for c in at.caption)
        compute(at)
        at.slider[0].set_range(1450, 1500).run()
        logs, *_, lo, hi, _ = view.call_args.args
        assert (lo, hi) == (1450, 1500) and "PAY" in logs
        assert has_results(at) and len(at.get("plotly_chart")) == 4    # moving the slider keeps the results
        with editor(GR=(0, 200), RDEP=(0, 100)):
            at.run()
        ranges = view.call_args.args[-1]
        assert ranges.right["GR"] == 200 and ranges.left["RDEP"] == 0.2    # 0 cannot be on a log scale
        assert "Usual range used for RDEP" in at.warning[0].value and not at.exception


@needs_las
def test_unticked_zone_is_left_out_of_everything():
    with patch("wellpetro.viewer.log_view", wraps=viewer.log_view) as view:
        at = upload(LAS.read_bytes())
        with editor(use=[True, False]):
            compute(at)
        logs, _, params, colours, *_ = view.call_args.args
        results = table(at, "net_pay_m")
        assert list(results.index) == list(params["zones"]) == ["Sognefjord Fm"]
        assert results.net_pay_m.iloc[0] == pytest.approx(67.184)    # also keeps the sample shared at 1532 m
        assert any("Rw = 0.0426 ohm.m" in c.value for c in at.caption)
        assert logs.loc[1532.5:1570, "GR"].isna().all() and logs.loc[1440:1532, "GR"].notna().all()
        with editor(use=[False, True]):
            compute(at)
        assert table(at, "net_pay_m").net_pay_m.to_dict() == {"Upper Heather Fm sands": pytest.approx(4.56)}
        assert view.call_args.args[3] == colours    # a zone keeps its colour
        with editor(use=[False, False]):
            compute(at)
        assert at.error[0].value == "Tick at least one zone."


@needs_las
def test_warns_when_pay_is_at_the_resistivity_limit():
    las = lasio.read(LAS)
    las["RDEP"] = np.where(las["RDEP"] > 100, 1950, las["RDEP"])
    text = StringIO()
    las.write(text, version=2.0, STEP=0.152)
    at = compute(upload(text.getvalue().encode()))
    assert any("close to the top of the tool's usual range" in w.value for w in at.warning)


@needs_las
def test_load_saved_parameters():
    p = wp.load_params(ROOT / "config" / "31_2-1.json")
    p.update(phi_cut=0.35, Rw=0.05, zones={"Top sand": [1440, 1480]})
    at = compute(upload(LAS.read_bytes()))
    at.file_uploader(key="params").set_value(("p.json", json.dumps(p).encode(), "application/json")).run()
    assert not at.exception and not has_results(at)    # new parameters wait for Compute too
    compute(at)
    assert list(table(at, "net_pay_m").index) == ["Top sand"]
    assert any("Rw = 0.0500 ohm.m, entered by hand" in c.value for c in at.caption)
    assert 0.35 in [n.value for n in at.number_input if n.label == "Porosity above"]
    assert "gr_clean: about P5 of GR" in at.text_area[0].value    # the config files keep one note per parameter


@pytest.mark.parametrize("content, problem", [
    ("not json", "Expecting value"), ("[1, 2]", "layout"), ('{"well": "A"}', "'Rw' is missing"),
    ('{"well": "A", "Rw": -1}', "-1 is not allowed"), ('{"well": "A", "Rw": NaN}', "nan is not allowed"),
    ('{"well": "A", "Rw": null, "zones": {"Z": [1]}}', "not enough values"),
])
def test_bad_parameters_file_gives_a_message(content, problem):
    at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    at.file_uploader(key="params").set_value(("p.json", content.encode(), "application/json")).run()
    assert not at.exception
    assert at.error[0].value.startswith("Parameters file not used") and problem in at.error[0].value


def test_half_filled_zone_row_gives_a_warning():
    def edited(df, **kwargs):
        return pd.DataFrame([(True, "A", 1440.0, 1532.0), (True, "B", 1540.0, None), (None, None, None, None)], columns=df.columns)
    with patch("streamlit.data_editor", edited):
        at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    assert not at.exception and "zone row with an empty cell" in at.warning[0].value


def test_warns_about_unknown_depth_unit_and_missing_curves():
    at = upload(b"~V\nVERS. 2.0 :\nWRAP. NO :\n~W\nSTEP.X 0.5 :\nNULL. -999.25 :\n"
                b"~C\nDEPT.X :\nGR.gAPI :\n~A\n100.0 50.0\n100.5 60.0\n")
    assert any("'X'" in w.value for w in at.warning)
    assert "RHOB, NPHI, RDEP, CALI, BS" in at.error[0].value
