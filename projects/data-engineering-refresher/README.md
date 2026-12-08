# Data Engineering Refresher

Self-contained walkthrough of profiling, cleansing, merging, SQL (SQLite), visualization, and pipeline thinking — plus a writeup of a real datalake analysis workflow.

## Files

- `analysis.ipynb` — run cell by cell (pandas, matplotlib, sqlite3)
- `refresher.py` — same content as a script (jupytext-style sections)
- `datalake-analysis-process.md` — six-step data analysis process mapped to a datalake project
- `docker-notes.md` — concise Docker concepts
- `Dockerfile` — sample image definition from Docker practice
- `local/` — gitignored study PDFs and personal interview notes (on disk only)

## Run

From the repo root (with the portfolio venv active):

```bash
pip install -r requirements.txt
jupyter notebook projects/data-engineering-refresher/analysis.ipynb
# or
python projects/data-engineering-refresher/refresher.py
```
