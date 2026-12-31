
I'm Zeeshan, a geologist. This repo is my portfolio project P1: an open, reproducible well-log interpretation of North Sea well 31/2-1 (FORCE 2020 dataset, CC BY 4.0, credited in the README). Open data only. Never add company data or anything from my employer.

Where things stand:

- notebooks/p1_welllog_interpretation.ipynb: the full workflow (QC, zonation, Larionov Vsh, shale-corrected neutron-density porosity, Rw from a Pickett plot on the Krossfjord water sand, Archie/Simandoux Sw, cutoffs and net pay, 5-track log plot).
- src/wellpetro/: the notebook maths as a package (io, vshale, porosity, saturation, netpay, plots, params, pipeline). wp.interpret(df, params, step) runs the whole workflow.
- config/31_2-1.json: every parameter in one file (Rw null = computed from the water sand). config/31_2-1_tops.csv: formation tops.
- tests/: 16 pytest tests. test_31_2_1.py checks the reference results, which must not change: Sognefjord Fm gross 91.96 m, net pay 67.184 m, avg porosity 0.346, avg Sw 0.027; Upper Heather Fm sands 4.56 m net pay; Rw 0.042645 ohm.m.
- docs/SCOPE.md: the one-page scope for Phase 1 (package, done) and Phase 2 (thin Streamlit app, next).
- data/ is git-ignored. The LAS files live there locally.

Long-term goal: grow this into my own geology software suite with ML pipelines, so keep the code clean and tested, but build only what the current phase needs.

Rules for working with me:

- Runtime dependencies stay numpy, pandas, matplotlib, lasio (plus streamlit in Phase 2). Ask before adding anything else.
- Run pytest after every change. The reference numbers above must still pass.
- Keep changes small and explain what you changed and why in plain words. I know Python well enough to have written the notebook, but I'm still learning packaging and web apps.
- Don't commit, push or delete files without asking me first.
- Don't lie to me or invent anything. Give citation and sources where possible otherwise mention unverified

First: check that `pip install -r requirements.txt` and `pytest` work in my .venv, and tell me if anything fails. Then read docs/SCOPE.md and propose a short plan for Phase 2 (the Streamlit app) before writing any code.
