# Open well-log interpretation: one North Sea well, from shale volume to net pay

A reproducible Python notebook, backed by a small tested package (`wellpetro`), that takes one public well from the Norwegian North Sea
(**31/2-1**, FORCE 2020 dataset) through a standard deterministic petrophysical workflow:
quality control, zonation, shale volume, porosity, formation-water resistivity,
water saturation and net pay.

**[Try the live app](https://p1-welllog-interpretation.streamlit.app/)**: load the demo well or upload a LAS file, no Python needed.

> Open data only. No proprietary or company data is used anywhere in this repository.

![Log plot](figures/log_plot.png)

## Aim

Show a clear, auditable petrophysical interpretation in open code: every parameter is stated,
every pick is plotted, and the whole result can be re-run from the raw LAS file.

## Data

| Item | Detail |
|---|---|
| Well | 31/2-1, Norwegian North Sea (Troll area) |
| Interval | Viking Group: Sognefjord Fm (about 1440 to 1532 m MD) and the water-bearing sands below |
| Curves | GR, RHOB, NPHI, RDEP, CALI, BS (plus DTC, DRHO, RMED, RXO, SP) |
| Source | FORCE 2020 well log and lithofacies dataset, DOI [10.5281/zenodo.4351156](https://doi.org/10.5281/zenodo.4351156) |

**Credit and licence.** Data from Bormann, P., Aursand, P., Dilib, F., Manral, S. and Dischington, P. (2020),
*FORCE 2020 Well well log and lithofacies dataset for machine learning competition*, Zenodo,
https://doi.org/10.5281/zenodo.4351156, and the competition repository
https://github.com/bolgebrygg/Force-2020-Machine-Learning-competition.
Licence as stated on the Zenodo record: Creative Commons Attribution 4.0 International (CC BY 4.0).
The raw data are not redistributed here. The notebook downloads the LAS file itself; see [`data/README.md`](data/README.md).

## Method

1. **Load and QC**: read the LAS with `lasio`, list curves and % missing, flag bad hole where CALI minus BS > 1 in.
2. **Zonation**: formation tops from the dataset; reservoir = Sognefjord Fm.
3. **Shale volume**: linear GR index, then Larionov (older rocks) correction; clean and shale GR picked on a histogram.
4. **Porosity**: density porosity, neutron-density porosity with shale correction (and gas effect noted).
5. **Rw**: Pickett plot in a water-bearing sand.
6. **Water saturation**: Archie for clean sand, Simandoux for shaly sand; a, m, n stated.
7. **Net pay**: cutoffs on Vsh, porosity and Sw; gross, net, N/G, average porosity and Sw.
8. **Plots**: 5-track log plot and NPHI-RHOB crossplot.

## Results

| Zone | Gross (m) | Net pay (m) | N/G | Avg porosity | Avg Sw |
|---|---|---|---|---|---|
| Sognefjord Fm (1440 to 1532 m) | 92.0 | 67.2 | 0.73 | 0.35 | 0.03 |
| Upper Heather Fm sands (1532 to 1570 m) | 38.0 | 4.6 | 0.12 | 0.22 | 0.18 |

Parameters: a = 1, m = 2, n = 2, Rw = 0.043 ohm.m (Pickett plot, Krossfjord Fm water sand), Rsh = 3.0 ohm.m.
GR clean / shale = 33 / 66 gAPI. Cutoffs: Vsh < 0.40, porosity > 0.10, Sw < 0.50.

| Pickett plot | Neutron-density crossplot |
|---|---|
| ![Pickett](figures/pickett.png) | ![ND crossplot](figures/nd_crossplot.png) |

## How to run

Step-by-step for VS Code on Windows or Mac: [SETUP_VSCODE.md](SETUP_VSCODE.md).

```bash
# conda
conda env create -f environment.yml
conda activate p1-welllog

# or pip
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                                                  # 42 tests; the 31/2-1 test needs data/31_2-1.las
jupyter lab notebooks/p1_welllog_interpretation.ipynb   # downloads the LAS file on first run
streamlit run app/streamlit_app.py                      # web page: upload a LAS file or try the demo well
```

Both `requirements.txt` and `environment.yml` install the package from `src/` in editable mode,
so a change to the code shows up in the notebook after a kernel restart.

Use it from your own code:

```python
import wellpetro as wp
las, df, step = wp.read_las("data/31_2-1.las")
params = wp.load_params("config/31_2-1.json")
logs, results, rw = wp.interpret(df, params, step)   # results: gross, net pay, N/G, averages per zone
```

## Repository layout

```
src/wellpetro/  the package: io, vshale, porosity, saturation, netpay, plots, params, pipeline
app/            the Streamlit web page
tests/          pytest: formula checks and the 31/2-1 regression test (67.2 m net pay)
config/         interpretation parameters (JSON) and formation tops for 31/2-1
notebooks/      the interpretation notebook, which calls the package
docs/           SCOPE.md (project phases), APP_SCOPE.md (planned app features), APP_LOG.md (app update log)
data/           raw LAS files (git-ignored)
figures/        exported plots used in this README
```

## Limitations

Deterministic workflow on one well, with literature parameters where no core or water sample is available.
Results are illustrative, not a reserves estimate.

## Author

Zeeshan, geologist. <!-- TODO: add LinkedIn / contact -->
