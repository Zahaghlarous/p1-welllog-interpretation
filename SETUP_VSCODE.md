# Run P1 on your laptop with VS Code

About 20 minutes, one time only.

## 1. Install (once)

| What                | Where                             | Note                                                                           |
| ------------------- | --------------------------------- | ------------------------------------------------------------------------------ |
| Python 3.11 or 3.12 | https://www.python.org/downloads/ | Windows: tick **"Add python.exe to PATH"** on the first installer screen |
| VS Code             | https://code.visualstudio.com/    | default options are fine                                                       |
| Git                 | https://git-scm.com/downloads     | needed later to push to GitHub                                                 |

Check in a new terminal (Windows: PowerShell, Mac: Terminal):

```bash
python --version      # Mac: python3 --version
git --version
```

## 2. Open the project

1. Unzip `p1-notebook.zip` somewhere simple, for example `Documents\p1-notebook`.
2. VS Code > **File > Open Folder** > choose `p1-notebook`. Click **Yes, I trust the authors**.
3. VS Code offers the recommended extensions (Python, Pylance, Jupyter). Click **Install**.

## 3. Create the Python environment

In VS Code: **Terminal > New Terminal**, then:

```powershell
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

```bash
# Mac / Linux
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell says running scripts is disabled, run this once and try again:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## 4. Run the notebook

1. Open `notebooks/p1_welllog_interpretation.ipynb`.
2. Top right: **Select Kernel > Python Environments > .venv**.
3. Click **Run All**. The LAS file is already in `data/` (it downloads itself if missing). Figures save to `figures/`.

To run the tests, type `pytest` in the terminal (with `.venv` active). All 30 should pass.

## 5. Put it on GitHub

1. On github.com: **New repository**, name `p1-welllog-interpretation`, Public, no README (you have one).
2. In the VS Code terminal:

```bash
git init
git add .
git commit -m "P1: open well-log interpretation of 31/2-1"
git branch -M main
git remote add origin https://github.com/zahaghlarous/p1-welllog-interpretation.git
git push -u origin main
```

`data/` and `.venv/` are git-ignored, so the raw LAS files and the environment stay off GitHub.

## Daily use

Open the folder in VS Code; the terminal activates `.venv` by itself. After changes:
`git add . && git commit -m "what changed" && git push`
