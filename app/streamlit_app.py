"""Web page for wellpetro. Run with: streamlit run app/streamlit_app.py"""
import streamlit as st

import wellpetro as wp

st.set_page_config(page_title="wellpetro", layout="wide")
st.title("Well-log interpretation")

upload = st.file_uploader("LAS file", type="las")
if upload is None:
    st.info("Upload a LAS file to see its quality-control table.")
    st.stop()

try:
    las, df, step = wp.read_las(upload)
except Exception as e:    # lasio raises many error types on a broken file
    st.error(f"Could not read this LAS file: {e}")
    st.stop()

unit = las.curves[0].unit
st.caption(f"Depth {df.index.min():g} to {df.index.max():g} {unit}, step {step:g} {unit}")
if unit.strip().lower() not in ("m", "metre", "metres", "meter", "meters"):
    st.warning(f"The depth unit is '{unit}'. wellpetro expects metres.")

missing = [c for c in wp.pipeline.CURVES if c not in df]
if missing:
    st.warning(f"The interpretation needs these curves, which are missing: {', '.join(missing)}")

st.subheader("Quality control")
st.dataframe(wp.qc_table(las, df, df.columns))
