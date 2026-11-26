# GitHub Upload Guide (Windows / PowerShell)

1. Create a free account at https://github.com and click **New repository**.
   Name: `open-source-vs-proprietary-data-engineering`. Keep it **Public** (or Private + add your faculty). Do NOT tick "Add README" (we already have one).
2. Install Git for Windows (https://git-scm.com) and set your identity once:
```powershell
git config --global user.name  "Your Name"
git config --global user.email "your.email@example.com"
```
3. In PowerShell, inside the project folder:
```powershell
cd path\to\open_source_vs_proprietary
git init
git add .
git commit -m "Data Engineering Tiny Project: open-source vs proprietary stack"
git branch -M main
git remote add origin https://github.com/<your-username>/open-source-vs-proprietary-data-engineering.git
git push -u origin main
```
4. Sign in when the browser window asks (GitHub uses a browser login or a personal access token).
5. Open the repository page and confirm README, `modules/`, `tests/` and `results/` are visible.
6. Copy the repository URL into the report (Section 11) and into the Part B CSV row.

## Checking that another student can run it
```powershell
git clone https://github.com/<your-username>/open-source-vs-proprietary-data-engineering.git
cd open-source-vs-proprietary-data-engineering
python -m venv .venv ; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
streamlit run app.py
```

## Updating later
```powershell
git add .
git commit -m "Describe your change"
git push
```
