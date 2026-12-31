# Scope: Phase 1 (package) and Phase 2 (web app)

One page, so the build stays small. Anything not listed here is out of scope for now.

## Phase 1: `wellpetro` package (this step)

**Goal.** The maths from the P1 notebook lives in a small, tested Python package. The notebook imports it.

**In scope**

| Module | What it does |
|---|---|
| `io` | read a LAS file, QC table (units, % missing), bad-hole flag, read a tops CSV |
| `vshale` | GR index, Larionov (older rocks) correction |
| `porosity` | density porosity, shale-corrected neutron-density porosity |
| `saturation` | Rw from a water sand (Pickett), Archie, Simandoux |
| `netpay` | reservoir and pay flags, zone summary (gross, net, N/G, averages, phi-h) |
| `plots` | GR histogram, ND crossplot, Pickett plot, 5-track log plot |
| `params` | load and save the interpretation parameters as one JSON file |
| `pipeline` | `interpret(df, params)`: runs the steps above in order |

- Parameters for 31/2-1 in `config/31_2-1.json`, tops in `config/31_2-1_tops.csv`.
- Tests (pytest): small hand-checked cases for each formula, plus a regression test that reproduces
  the 31/2-1 result (Sognefjord Fm 67.2 m net pay, Rw 0.043 ohm.m).
- Dependencies: numpy, pandas, matplotlib, lasio. Nothing else at run time.

**Done when** `pytest` passes and the rewritten notebook gives the same numbers as the original.

**Out of scope:** new methods (density-neutron Vsh, sensitivity runs, contacts), more wells,
publishing to PyPI, a command-line tool, the web app.

## Phase 2: thin Streamlit app (done: https://p1-welllog-interpretation.streamlit.app/)

**Goal.** Someone can open a web page, upload a LAS file and get the same interpretation without Python.

**In scope**

1. Upload a LAS file (and optionally a tops CSV); show the QC table.
2. Pick the zone, water sand and parameters in a sidebar (defaults from the JSON).
3. Run `wellpetro.interpret`; show the log plot, Pickett plot, crossplot and the net pay table.
4. Download the results as CSV and the parameters as JSON.
5. Host free on Streamlit Community Cloud, with a 31/2-1 demo button.

**Out of scope:** user accounts, a database, saving projects, LAS 3, ML models, many wells at once.
These wait until real users ask for them.

**Done when** the hosted app reproduces the 31/2-1 numbers from the uploaded LAS file.
