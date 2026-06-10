# asinRanking

`asinRanking` is a backend-only pipeline application for importing Keepa datasets,
persisting them in SQLite, running repeatable scoring analysis, and exporting a
structured XLSX workbook.

## What it does

- Persists Keepa category stats as global reference data across runs
- Imports variable Keepa CSV datasets and optional Keepa query files
- Normalizes raw rows into a canonical SQLite schema
- Runs ASIN scoring analysis from SQLite, not directly from source files
- Stores run results, brand scores, and export metadata
- Exports a formatted XLSX workbook and a flat CSV

## Quick start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
```

Initialize the app database:

```powershell
asin-ranking init-db
```

Seed global category stats once:

```powershell
asin-ranking ref-seed-category-stats ..\output-final_aristotle\keepa_categories_stats.xlsx --version 2025-05-23
```

Import, analyze, and export:

```powershell
asin-ranking import-dataset ..\output-final_aristotle\high_bsr_thresh_monthly_sales_dataset.csv --query ..\output-final_aristotle\high_bsr_thresh_monthly_sales_query.txt --name sample-keepa-run
asin-ranking analyze --dataset-id 1
asin-ranking export-xlsx --run-id 1
```

Or run the end-to-end shortcut:

```powershell
asin-ranking run ..\output-final_aristotle\high_bsr_thresh_monthly_sales_dataset.csv --query ..\output-final_aristotle\high_bsr_thresh_monthly_sales_query.txt --name sample-keepa-run
```

By default, the app stores data in `./data/asin_ranking.sqlite3` and exports in
`./exports/`.
