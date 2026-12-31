"""The Streamlit page, run without a browser."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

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


def table(at, column):
    """The table on the page that has this column."""
    return next(d.value for d in at.dataframe if column in d.value.columns)


@needs_las
def test_31_2_1_reference_results():
    at = upload(LAS.read_bytes(), (ROOT / "config" / "31_2-1_tops.csv").read_bytes())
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
    at = upload(LAS.read_bytes())
    at.number_input(key="phi_cut").set_value(0.35).run()
    assert table(at, "net_pay_m").loc["Sognefjord Fm", "net_pay_m"] < 67
    at.checkbox(key="compute_rw").uncheck().run()
    at.number_input(key="Rw").set_value(0.1).run()
    assert not at.exception
    assert any("Rw = 0.1000 ohm.m, entered by hand" in c.value for c in at.caption)
    at.number_input(key="gr_shale").set_value(10.0).run()
    assert "GR shale must be above" in at.error[0].value


@needs_las
def test_bad_tops_and_other_well_give_warnings():
    las = LAS.read_bytes().replace(b"31/2-1 ", b"99/9-9 ", 1)
    at = upload(las, b"name,depth\nA,1450\n")
    text = " ".join(w.value for w in at.warning)
    assert "Tops not used" in text and "well 99/9-9" in text
    assert len(table(at, "net_pay_m")) == 2


def test_broken_file_gives_a_message():
    at = upload(b"this is not a LAS file")
    assert "Could not read" in at.error[0].value


def test_warns_about_feet_and_missing_curves():
    at = upload(b"~V\nVERS. 2.0 :\nWRAP. NO :\n~W\nSTEP.FT 0.5 :\nNULL. -999.25 :\n"
                b"~C\nDEPT.FT :\nGR.gAPI :\n~A\n100.0 50.0\n100.5 60.0\n")
    assert any("'FT'" in w.value for w in at.warning)
    assert "RHOB, NPHI, RDEP, CALI, BS" in at.error[0].value
