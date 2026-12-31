"""Web page for wellpetro. Run with: streamlit run app/streamlit_app.py"""
import json
import re
import urllib.request
from io import BytesIO
from pathlib import Path
from threading import Lock

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

import wellpetro as wp

ROOT = Path(__file__).resolve().parents[1]
DEMO_FILE = ROOT / "data" / "31_2-1.las"
DEMO_URL = ("https://raw.githubusercontent.com/bolgebrygg/Force-2020-Machine-Learning-competition/"
            "master/lithology_competition/data/las_files_Lithostrat_data/31_2-1.las")
DEMO_CREDIT = ("Demo data: Bormann, P., Aursand, P., Dilib, F., Manral, S. and Dischington, P. (2020), FORCE 2020 well "
               "log and lithofacies dataset, [Zenodo](https://doi.org/10.5281/zenodo.4351156), "
               "[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).")
# key: (label, step, lowest value allowed, number format)
NUMBERS = {
    "Shale volume": {
        "gr_clean": ("GR clean (gAPI)", 1.0, 0.0, "%.1f"),
        "gr_shale": ("GR shale (gAPI)", 1.0, 0.0, "%.1f"),
    },
    "Porosity": {
        "rho_ma": ("Matrix density (g/cc)", 0.01, 0.0, "%.2f"),
        "rho_fl": ("Fluid density (g/cc)", 0.01, 0.0, "%.2f"),
        "rho_sh": ("Shale density (g/cc)", 0.01, 0.0, "%.2f"),
        "nphi_sh": ("Shale neutron porosity (v/v)", 0.01, 0.0, "%.2f"),
    },
    "Water saturation": {
        "a": ("a", 0.05, 0.01, "%.2f"),
        "m": ("m", 0.05, 0.01, "%.2f"),
        "n": ("n (Archie samples only; Simandoux is fixed at n = 2)", 0.05, 0.01, "%.2f"),
        "Rsh": ("Shale resistivity (ohm.m)", 0.1, 0.01, "%.2f"),
        "vsh_simandoux": ("Use Simandoux where Vsh is above", 0.01, 0.0, "%.2f"),
    },
    "Cutoffs": {
        "vsh_cut": ("Vsh below", 0.01, 0.0, "%.2f"),
        "phi_cut": ("Porosity above", 0.01, 0.0, "%.2f"),
        "sw_cut": ("Sw below", 0.01, 0.0, "%.2f"),
        "badhole_in": ("Bad hole where CALI - BS is above (in)", 0.1, 0.0, "%.1f"),
    },
}


@st.cache_resource
def plot_lock():
    """One lock for all visitors: matplotlib is not safe to use from several threads at once."""
    return Lock()


@st.cache_data(show_spinner="Getting the demo well...")
def demo_las():
    """The 31/2-1 LAS file: the local copy if there is one, otherwise from the FORCE 2020 repository."""
    if DEMO_FILE.exists():
        return DEMO_FILE.read_bytes()
    with urllib.request.urlopen(DEMO_URL, timeout=30) as response:
        return response.read()


def show(make_figure, *args, **kwargs):
    with plot_lock():
        fig = make_figure(*args, **kwargs)
        st.pyplot(fig)
        plt.close(fig)


def sidebar(p):
    """Draw the parameter form, starting from p. Returns (submitted parameters, True if Compute was just pressed).

    Inside a form, edits stay in the browser until the button is pressed.
    """
    p = dict(p)
    with st.sidebar.form("parameters", enter_to_submit=False):
        st.header("Parameters")
        st.caption("Starting values are the picks for well 31/2-1. Pick your own for any other well.")
        pressed = st.form_submit_button("Compute", type="primary", key="compute")
        st.caption("Changes take effect when you press Compute.")

        st.subheader("Zones (m MD)")
        table = pd.DataFrame([(name, top, base) for name, (top, base) in p["zones"].items()],
                             columns=["zone", "top", "base"])
        table = st.data_editor(table, num_rows="dynamic", hide_index=True, key="zones").dropna()

        st.subheader("Formation water")
        compute_rw = st.checkbox("Compute Rw from a water sand", value=p["Rw"] is None, key="compute_rw")
        rw = st.number_input("Rw (ohm.m), used only if the box above is unticked", 0.001, value=p["Rw"] or 0.043,
                             step=0.001, format="%.4f", key="Rw")
        p["Rw"] = None if compute_rw else rw
        p["water_top"] = st.number_input("Water sand top (m)", 0.0, value=p["water_top"], key="water_top")
        p["water_base"] = st.number_input("Water sand base (m)", 0.0, value=p["water_base"], key="water_base")

        for group, fields in NUMBERS.items():
            with st.expander(group):
                for key, (label, step, low, fmt) in fields.items():
                    p[key] = st.number_input(label, low, value=p[key], step=step, format=fmt, key=key)

    if table.empty or table.zone.duplicated().any() or (table.top >= table.base).any():
        st.sidebar.error("Enter at least one zone. Each needs its own name, and a top shallower than its base.")
        st.stop()
    p["zones"] = {z.zone: [float(z.top), float(z.base)] for z in table.itertuples()}
    if p["gr_shale"] <= p["gr_clean"] or p["rho_ma"] <= p["rho_fl"]:
        st.sidebar.error("GR shale must be above GR clean, and matrix density above fluid density.")
        st.stop()
    return p, pressed


def read_tops(upload):
    """Tops from the uploaded CSV, or an empty table (plots then have no formation lines)."""
    needed = ["formation", "top_md_m"]
    if upload is not None:
        try:
            tops = wp.read_tops(upload)
            tops["top_md_m"] = pd.to_numeric(tops["top_md_m"])
            return tops.astype({"formation": str})
        except (KeyError, ValueError) as e:    # pandas parser errors are ValueErrors
            st.warning(f"Tops not used. The CSV needs the columns {' and '.join(needed)}. Problem: {e}")
    return pd.DataFrame(columns=needed)


st.set_page_config(page_title="wellpetro", layout="wide")
st.title("Well-log interpretation")
st.caption("Files you upload are sent to the server running this page. Use open data only, never confidential files.")

upload = st.file_uploader("LAS file", type="las", key="las")
tops_upload = st.file_uploader("Formation tops CSV (optional)", type="csv", key="tops")
params, pressed = sidebar(wp.load_params(ROOT / "config" / "31_2-1.json"))
if st.button("Try the demo well 31/2-1", key="demo_button", disabled=upload is not None):
    st.session_state.demo = True    # a button is only True for one run, so remember the click
    st.session_state.computed_for = "demo"    # the demo shows its results without pressing Compute
source = "demo" if upload is None else upload.file_id
if upload is None and st.session_state.get("demo"):
    try:
        upload = BytesIO(demo_las())
    except OSError as e:    # no connection, or the site refused
        st.error(f"Could not download the demo well: {e}")
        st.stop()
    tops_upload = tops_upload or ROOT / "config" / "31_2-1_tops.csv"
    st.caption(DEMO_CREDIT)
if upload is None:
    st.info("Upload a LAS file, or try the demo well.")
    st.stop()

try:
    las, df, step = wp.read_las(upload)
except Exception as e:    # lasio raises many error types on a broken file
    st.error(f"Could not read this LAS file: {e}")
    st.stop()

unit = las.curves[0].unit
well = str(las.well.WELL.value).strip() if "WELL" in las.well else "Unnamed well"
st.caption(f"{well}: depth {df.index.min():g} to {df.index.max():g} {unit}, step {step:g} {unit}")
if unit.strip().lower() not in ("m", "metre", "metres", "meter", "meters"):
    st.warning(f"The depth unit is '{unit}'. wellpetro expects metres.")

with st.expander("Quality control: units and missing data"):
    st.dataframe(wp.qc_table(las, df, df.columns), key="qc")

if well != params["well"]:
    st.warning(f"This is well {well}, but the starting parameters were picked for {params['well']}. "
               "Check every value in the sidebar before using these results.")
if not step > 0:
    st.error("The file has no regular depth step, so thicknesses cannot be computed.")
    st.stop()
if pressed:
    st.session_state.computed_for = source
if st.session_state.get("computed_for") != source:    # a new file: do not show results nobody asked for
    st.info("Set the parameters in the sidebar, then press Compute.")
    st.stop()
try:
    logs, results, rw = wp.interpret(df, params, step)
except ValueError as e:
    st.error(str(e))
    st.stop()

st.subheader("Net pay")
st.dataframe(results.round(3), key="results")
st.caption(f"Rw = {rw:.4f} ohm.m, " + ("computed from the water sand" if params["Rw"] is None else "entered by hand"))
file_name = re.sub(r"[^\w-]+", "_", well)    # 31/2-1 -> 31_2-1
# The file paths and notes in the config describe the 31/2-1 picks, so they are left out.
used = {k: v for k, v in params.items() if k not in ("las_file", "tops_file", "_notes")} | {"well": well}
st.download_button("Download results (CSV)", results.to_csv(index_label="zone"), f"{file_name}_results.csv",
                   "text/csv", key="csv", on_click="ignore")
st.download_button("Download parameters (JSON)", json.dumps(used, indent=2), f"{file_name}_params.json",
                   "application/json", key="json", on_click="ignore")

# Same ranges for any well: the zones, plus the water sand for the crossplots, with a 40 m margin.
lo = min(top for top, _ in params["zones"].values()) - 40
hi = max(base for _, base in params["zones"].values()) + 40
st.subheader("Log plot")
show(wp.plots.log_plot, logs, read_tops(tops_upload), lo, hi, title=well)

lo, hi = min(lo, params["water_top"] - 40), max(hi, params["water_base"] + 40)
left, right = st.columns(2)
with left:
    st.subheader("Pickett plot")
    show(wp.plots.pickett_plot, logs, params, rw, lo, hi, title=f"{lo:g} to {hi:g} m")
with right:
    st.subheader("Neutron-density crossplot")
    show(wp.plots.nd_crossplot, logs, params, lo, hi, title=f"{lo:g} to {hi:g} m")
