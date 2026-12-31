"""The Streamlit page, run without a browser."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
LAS = ROOT / "data" / "31_2-1.las"


def upload(content):
    at = AppTest.from_file(ROOT / "app" / "streamlit_app.py", default_timeout=30).run()
    assert not at.exception
    at.file_uploader[0].set_value(("well.las", content, "text/plain")).run()
    assert not at.exception
    return at


@pytest.mark.skipif(not LAS.exists(), reason="data/31_2-1.las not found (see data/README.md)")
def test_qc_table_for_31_2_1():
    at = upload(LAS.read_bytes())
    assert not at.error and not at.warning
    qc = at.dataframe[0].value
    assert qc.loc["GR", "unit"] == "gAPI"
    assert {"RHOB", "NPHI", "RDEP", "CALI", "BS"} <= set(qc.index)


def test_broken_file_gives_a_message():
    at = upload(b"this is not a LAS file")
    assert "Could not read" in at.error[0].value


def test_warns_about_feet_and_missing_curves():
    at = upload(b"~V\nVERS. 2.0 :\nWRAP. NO :\n~W\nSTEP.FT 0.5 :\nNULL. -999.25 :\n"
                b"~C\nDEPT.FT :\nGR.gAPI :\n~A\n100.0 50.0\n100.5 60.0\n")
    text = " ".join(w.value for w in at.warning)
    assert "'FT'" in text and "RHOB, NPHI, RDEP, CALI, BS" in text
