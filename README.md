# Python Data Science & Engineering Portfolio

Hands-on Python work spanning data wrangling, exploratory analysis, visualization, classical ML, OOP design, image processing, web scraping, and a LangGraph-based assistant.

## What’s inside

### `projects/` — larger builds

| Project | Focus |
|---------|--------|
| [`mortgage-calculator`](projects/mortgage-calculator) | Amortization tables, LTV/PMI logic, structured CLI output |
| [`housing-eda`](projects/housing-eda) | EDA on housing / tuition / CPI datasets (pandas + viz) |
| [`pnm-image-processing`](projects/pnm-image-processing) | PGM/PPM blend, grayscale, and sepia transforms |
| [`meal-prep-assistant`](projects/meal-prep-assistant) | LangGraph agent with retrieval (Chroma) over meal-prep notes |
| [`masjid-scraper`](projects/masjid-scraper) | Scrapy spider for prayer-time pages |
| [`calendar-scraper`](projects/calendar-scraper) | Scrapy spider for monthly prayer calendar API data |
| [`data-engineering-refresher`](projects/data-engineering-refresher) | Profiling, cleansing, SQL, viz, pipelines + datalake process writeup |

### `mini-projects/` — focused skill demos

| Mini-project | Focus |
|--------------|--------|
| [`io-compare`](mini-projects/io-compare) | File I/O with expected-output validation |
| [`yardage-calculator`](mini-projects/yardage-calculator) | Numeric CLI workflows + test fixtures |
| [`conversion-table`](mini-projects/conversion-table) | Modular scripts + formatted tables |
| [`text-analyzer`](mini-projects/text-analyzer) | Text stats from file input |
| [`grade-report`](mini-projects/grade-report) | Parsing records, sorting, summary stats |
| [`electric-potential-viz`](mini-projects/electric-potential-viz) | NumPy meshgrids + matplotlib field viz |
| [`chickweight-eda`](mini-projects/chickweight-eda) | Tabular EDA + summary plots |
| [`car-price-regression`](mini-projects/car-price-regression) | Clean/merge brand CSVs; regression on price |
| [`digit-classifier`](mini-projects/digit-classifier) | Image → vector features; logistic regression / kNN / SVM |
| [`car-lot-oop`](mini-projects/car-lot-oop) | Classes, menus, and inventory file persistence |

## Stack

Python · Jupyter · pandas · NumPy · matplotlib / seaborn · scikit-learn · statsmodels · Scrapy · LangGraph / LangChain · Chroma

See `requirements.txt` for the core analysis dependencies. The meal-prep assistant also needs LangGraph-related packages and a local `.env` (never committed) for API keys.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Open any `analysis.ipynb` in Jupyter or VS Code, or run a project’s `main.py` from that project directory.

Additional notes:

- [`How-to-create-python-env.md`](How-to-create-python-env.md)
- [`installing-requirements-packages.md`](installing-requirements-packages.md)

### Meal-prep assistant

```bash
cd projects/meal-prep-assistant
cp .env.example .env   # if present; otherwise create .env with GOOGLE_API_KEY=...
# install langgraph / langchain / chromadb extras as needed
```

The Chroma index is created locally under `chroma_db/` when the notebook runs (gitignored).

### Scrapers

```bash
# from the scraper folder
scrapy runspider masjidscraper.py -o prayer-times.json
scrapy runspider calendarscraper.py -a year=2026 -a month=12 -o december-calendar.json
```

## Skills demonstrated

- Python scripting, modular design, and OOP
- Data ingestion, cleaning, and validation
- EDA, visualization, and regression / classification
- File formats (CSV/TSV/text/PNM) and reproducible notebooks
- Web scraping with Scrapy
- Agent-style workflows with retrieval-augmented generation
- Data engineering fundamentals: profiling, cleansing, joins, SQL, Docker basics

## Note

This repository is a skills portfolio. Local study materials (lectures, exams, course PDFs) are kept on disk but excluded from version control via `.gitignore`.
