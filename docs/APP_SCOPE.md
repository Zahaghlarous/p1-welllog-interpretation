# App scope: updates after the first release

Live app: https://p1-welllog-interpretation.streamlit.app/

The first release is described in [SCOPE.md](SCOPE.md) (Phase 2). This page covers what comes after it.
Dates and status are in [APP_LOG.md](APP_LOG.md).

## Rules for every update

- The app stays thin: the maths lives in `wellpetro`, and the app only calls it.
- No new dependencies without agreement.
- The 31/2-1 reference numbers must still pass, and each feature comes with a test.
- Nothing is calculated until Compute is pressed (the demo is the exception).
- After pushing a change in `src/`, reboot the live app (share.streamlit.io, the app's menu, Reboot) and try the demo:
  the server can keep the old package in memory and show an error.

## Update 1: works on other people's LAS files

| ID | Feature | Why |
|---|---|---|
| F1 | Choose which curve is GR, RHOB, NPHI, RDEP, CALI and BS | The app only accepts the exact FORCE curve names, so many other LAS files are refused |
| F2 | Check units: neutron in %, density in kg/m3, depth in feet | Neutron and density in other units would give wrong results with no warning; feet only gives a warning |
| F3 | Load a saved parameters JSON | The app can save parameters but cannot load them back |
| F4 | Say so when a half-filled zone row is ignored | It is dropped without a message today |

**Done when** a copy of the 31/2-1 file with renamed curves and NPHI in % gives the reference numbers.

## Update 2: log viewer and help with picking

| ID | Feature | Why |
|---|---|---|
| F5 | Raw logs shown before Compute, with zones and water sand shaded | You need to see the logs to pick zones |
| F6 | GR histogram with the clean and shale picks marked | Net pay is very sensitive to GR shale; `gr_histogram` already exists in the package |
| F7 | Choose the depth range of the log viewer and histogram | The range is fixed at the zones plus 40 m |
| F8 | Warn when much of the pay is at the resistivity tool's limit | Sw is then only an upper limit (seen in 31/3-1) |
| F16 | Log viewer: read every curve at a depth, zoom, and set each curve's range | The plots were fixed images |
| F19 | A tick box for each zone. Unticked zones are left out of the calculation, plots and downloads | To look at one zone on its own |
| F20 | One colour per zone in every plot | To see which data belongs to which zone |

F16 adds Plotly to the app's dependencies (agreed 2027-01-01). The package itself does not need it, and the matplotlib
plots stay for the notebook.

**Done when** a new well can be picked and interpreted without leaving the app.

## Update 3: better outputs

| ID | Feature | Why |
|---|---|---|
| F9 | Download the calculated curves (Vsh, PHIE, Sw, pay flag) as CSV | Only the zone table can be downloaded today |
| F10 | Download the plots as PNG, with the camera button on each plot | For reports and slides |
| F11 | A notes box saved in the parameters JSON | Records why each pick was made, like `_notes` in the config files |

**Done when** everything shown on the page can be downloaded.

## Update 4: second demo well

| ID | Feature | Why |
|---|---|---|
| F12 | 31/3-1 as a second demo, with its own parameters | Shows the workflow on two wells. Waits until the 31/3-1 picks are final |

## Later: needs its own phase or a decision first

| ID | Feature | What it waits for |
|---|---|---|
| F13 | Low, middle and high net pay, and which parameter matters most | The uncertainty phase |
| F14 | Several wells side by side | At least two finished wells |
| F15 | Interpreted or predicted lithology track | The ML phase |
| F17 | Download an interpreted LAS file | Someone asking for it |
| F18 | One-page PDF report | Someone asking for it |

**Out of scope:** user accounts, a database, saving projects on the server, confidential data.
