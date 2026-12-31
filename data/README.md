# data/

Raw well data lives here and is **not committed** (see `.gitignore`).

Files used by the notebook:

| File | What it is |
|---|---|
| `31_2-1.las` | Main well, 31/2-1 (Troll area, Norwegian North Sea), FORCE 2020 LAS file |
| `31_2-1_tops.csv` | Group / formation tops for 31/2-1, taken from the FORCE 2020 `GROUP` and `FORMATION` columns |
| `31_3-1.las` | Backup well, 31/3-1 |
| `31_3-1_tops.csv` | Tops for 31/3-1 (same source) |

## How to get the data yourself

1. Zenodo record "FORCE 2020 Well well log and lithofacies dataset for machine learning competition",
   DOI [10.5281/zenodo.4351156](https://doi.org/10.5281/zenodo.4351156).
   Download `LAS_files_Force_2020_all_wells_train_test_blind_hidden_final.zip` and copy `31_2-1.las` here.
2. Or the competition repository:
   https://github.com/bolgebrygg/Force-2020-Machine-Learning-competition
   (`lithology_competition/data/las_files_Lithostrat_data/31_2-1.las`).

The tops CSVs were built from `train.csv`, `leaderboard_test_features.csv` and `hidden_test.csv`
in the same repository by taking the first and last depth of each `GROUP` / `FORMATION` run.
