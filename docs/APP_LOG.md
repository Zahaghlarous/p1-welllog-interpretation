# App update log

Newest first. Add a row when an update goes live, and move it out of Planned.
Feature IDs (F1, F2...) are described in [APP_SCOPE.md](APP_SCOPE.md).

## Planned

| Update | Features | Status |
|---|---|---|
| 3. Better outputs | F9 to F11 | next |
| 4. Second demo well | F12 | waiting for the 31/3-1 picks |
| Later | F13 to F15, F17, F18 | not scheduled |

## Released

Dates are the commit dates.

| Date | Update | Commit |
|---|---|---|
| 2027-01-01 | Update 2 (F5 to F8, F16, F19, F20): interactive log viewer, tick box and colour for each zone, raw logs and GR histogram before Compute, resistivity limit warning | 66529ab |
| 2027-01-01 | Update 1 (F1 to F4): choose curves, convert units, load saved parameters, warning for half-filled zone rows | 5caacb2 |
| 2026-12-31 | Compute button: edits wait until it is pressed. The demo still shows results straight away, and a new file clears old results | b38cc17 |
| 2026-12-31 | Hosting on Streamlit Community Cloud; notice that uploads go to the server | e582fda |
| 2026-12-31 | Demo button for 31/2-1, with data credit; download results (CSV) and parameters (JSON) | 94e3e87 |
| 2026-12-31 | Parameter sidebar, net pay table, log plot, Pickett plot, crossplot, optional formation tops | 5ee4b5e |
| 2026-12-31 | First page: upload a LAS file, see its QC table; clear messages for broken files, missing curves and depths not in metres | 5211217 |
