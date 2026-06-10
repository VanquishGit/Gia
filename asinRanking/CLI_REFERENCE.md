# asinRanking CLI Reference Guide

Complete reference for all `asin-ranking` CLI commands with examples and workflows.

## Global Options

All commands support these global options:

- `--app-home PATH` — Application home directory (default: current working directory)
- `--db PATH` — Path to SQLite database file (default: `{app-home}/data/asin_ranking.sqlite3`)

## Commands

### `init-db`
Initialize the SQLite database and create schema.

**Usage:**
```powershell
asin-ranking init-db
```

**Options:**
- `--app-home PATH` — Application home directory

**Example:**
```powershell
asin-ranking --app-home C:\path\to\asinRanking init-db
```

---

### `ref-seed-category-stats`
Seed global Keepa category stats as reference data for scoring.

**Usage:**
```powershell
asin-ranking ref-seed-category-stats <workbook> [OPTIONS]
```

**Arguments:**
- `<workbook>` — Path to Keepa category stats workbook (.xlsx)

**Options:**
- `--marketplace MARKETPLACE` — Marketplace code (default: `co.uk`)
- `--version VERSION` — Version string for reference set
- `--name NAME` — Optional name for reference set
- `--no-activate` — Do not mark this reference set as active

**Example:**
```powershell
asin-ranking ref-seed-category-stats C:\data\keepa_categories_stats.xlsx --version 2025-05-23 --marketplace co.uk
```

---

### `ref-list`
List all available reference sets.

**Usage:**
```powershell
asin-ranking ref-list [OPTIONS]
```

**Options:**
- `--marketplace MARKETPLACE` — Filter by marketplace (optional)

**Example:**
```powershell
asin-ranking ref-list --marketplace co.uk
```

**Output:**
```
* id=1 version=2025-05-23 marketplace=co.uk categories=42
  id=2 version=2025-04-15 marketplace=co.uk categories=42
```
(* = active reference set)

---

### `ref-activate`
Mark a reference set as active for use in scoring runs.

**Usage:**
```powershell
asin-ranking ref-activate <reference_set_id>
```

**Arguments:**
- `<reference_set_id>` — ID of reference set to activate (integer)

**Example:**
```powershell
asin-ranking ref-activate 1
```

---

### `import-dataset`
Import a Keepa CSV dataset into SQLite.

**Usage:**
```powershell
asin-ranking import-dataset <csv> [OPTIONS]
```

**Arguments:**
- `<csv>` — Path to Keepa CSV export file

**Options:**
- `--query PATH` — Optional path to Keepa query file (.json or .txt)
- `--name NAME` — Optional dataset name (default: filename stem)

**Example:**
```powershell
asin-ranking import-dataset C:\data\keepa_export.csv --query C:\data\query.json --name my-dataset
```

**Output:**
```
Dataset imported with id=4
```

---

### `list-datasets`
List all imported datasets.

**Usage:**
```powershell
asin-ranking list-datasets
```

**Example:**
```powershell
asin-ranking list-datasets
```

**Output:**
```
id=4 name=run-7 rows=2431 locale=en_GB imported_at=2026-06-06T14:23:45Z
id=3 name=run-6 rows=2600 locale=en_GB imported_at=2026-06-05T10:15:32Z
```

---

### `analyze`
Run ASIN scoring analysis on an imported dataset.

**Usage:**
```powershell
asin-ranking analyze --dataset-id <id> [OPTIONS]
```

**Options:**
- `--dataset-id ID` — **Required.** Dataset ID to analyze (integer)
- `--reference-set-id ID` — Reference set ID to use (optional; uses active set if omitted)
- `--profile PROFILE` — Scoring profile name (default: `default`)

**Example:**
```powershell
asin-ranking analyze --dataset-id 4 --profile default
```

**Output:**
```
Analysis completed with run_id=7
```

---

### `list-runs`
List all completed scoring runs.

**Usage:**
```powershell
asin-ranking list-runs
```

**Example:**
```powershell
asin-ranking list-runs
```

**Output:**
```
id=7 dataset=run-7 status=completed entities=2431 brands=1321
id=6 dataset=keepa-productfinder-2026-05-27 status=completed entities=2600 brands=1423
id=5 dataset=sample-keepa-run status=completed entities=2431 brands=1321
```

---

### `export-xlsx`
Export a scoring run to a formatted XLSX workbook.

**Usage:**
```powershell
asin-ranking export-xlsx --run-id <id> [OPTIONS]
```

**Options:**
- `--run-id ID` — **Required.** Run ID to export (integer)
- `--output PATH` — Optional output file path (default: `{app-home}/exports/run-{id}.xlsx`)

**Example:**
```powershell
asin-ranking export-xlsx --run-id 7 --output C:\exports\my-analysis.xlsx
```

**Output:**
```
XLSX exported to C:\path\to\exports\run-7.xlsx
```

**Includes sheets:**
- Summary
- Distribution
- Ranked Products (with price columns: "BB Price", "BB Price 90d Avg", "Wholesale Cost (90d Avg - 30%)")
- Variation Families
- Brand Analysis (with price columns: "Avg BB Price", "AVF Price", "Avg Est Cost 30%")
- Category Metrics
- Fulfillment Metrics
- Product Family Metrics
- Brand x Category
- Risk Flags
- Budget Analysis
- Methodology
- Family Drilldown
- Brand Drilldown
- Category Drilldown
- Run Comparison

---

### `export-csv`
Export a scoring run to a flat CSV file.

**Usage:**
```powershell
asin-ranking export-csv --run-id <id> [OPTIONS]
```

**Options:**
- `--run-id ID` — **Required.** Run ID to export (integer)
- `--output PATH` — Optional output file path (default: `{app-home}/exports/run-{id}.csv`)

**Example:**
```powershell
asin-ranking export-csv --run-id 7 --output C:\exports\my-analysis.csv
```

**Output:**
```
CSV exported to C:\path\to\exports\run-7.csv
```

---

### `update-approval-status`
Merge approval statuses from an external approval dataset into an XLSX workbook.

**Usage:**
```powershell
asin-ranking update-approval-status <output_workbook> <approval_dataset> [OPTIONS]
```

**Arguments:**
- `<output_workbook>` — Path to the output XLSX workbook to update
- `<approval_dataset>` — Path to approval data file (.xls, .xlsx, or .csv)

**Options:**
- `--destination PATH` — Optional output path (default: updates workbook in place)
- `--sheet SHEET_NAME` — Sheet to update (default: `Ranked Products`)

**Example:**
```powershell
asin-ranking update-approval-status C:\exports\run-7.xlsx C:\approvals\seller-approvals.xls --sheet "Ranked Products"
```

**Output:**
```
Approval statuses updated in C:\exports\run-7.xlsx
Matched 2023 output rows from 2600 approval ASINs
```

---

### `run`
End-to-end command: import → analyze → export in one step.

**Usage:**
```powershell
asin-ranking run <csv> [OPTIONS]
```

**Arguments:**
- `<csv>` — Path to Keepa CSV export file

**Options:**
- `--query PATH` — Optional path to Keepa query file
- `--name NAME` — Optional dataset name
- `--reference-set-id ID` — Reference set ID to use (optional)
- `--profile PROFILE` — Scoring profile (default: `default`)
- `--output PATH` — Optional output XLSX path

**Example:**
```powershell
asin-ranking run C:\data\keepa_export.csv --query C:\data\query.json --name run-7 --output C:\exports\run-7.xlsx
```

**Output:**
```
Dataset imported as id=4
Analysis completed with run_id=7
XLSX exported to C:\exports\run-7.xlsx
```

---

## Common Workflows

### Workflow 1: Full Pipeline (Import → Analyze → Export → Apply Approvals)

```powershell
# 1. Initialize database (one-time)
asin-ranking --app-home C:\asinRanking init-db

# 2. Seed reference data (one-time or when updating stats)
asin-ranking --app-home C:\asinRanking ref-seed-category-stats C:\data\keepa_stats.xlsx --version 2025-05-23

# 3. Convert Excel dataset to CSV (if needed)
python -c "import pandas as pd; pd.read_excel('data.xlsx').to_csv('data.csv', index=False)"

# 4. Import dataset
asin-ranking --app-home C:\asinRanking import-dataset C:\data\keepa_export.csv --name my-run

# 5. Run analysis (replace 4 with actual dataset_id from step 4)
asin-ranking --app-home C:\asinRanking analyze --dataset-id 4

# 6. Export XLSX (replace 7 with actual run_id from step 5)
asin-ranking --app-home C:\asinRanking export-xlsx --run-id 7

# 7. Apply approval statuses
asin-ranking --app-home C:\asinRanking update-approval-status C:\asinRanking\exports\run-7.xlsx C:\data\approvals.xls
```

### Workflow 2: Quick End-to-End

```powershell
asin-ranking --app-home C:\asinRanking run C:\data\keepa_export.csv --name quick-run
```

### Workflow 3: View Available Data

```powershell
# List reference sets
asin-ranking --app-home C:\asinRanking ref-list

# List datasets
asin-ranking --app-home C:\asinRanking list-datasets

# List scoring runs
asin-ranking --app-home C:\asinRanking list-runs
```

### Workflow 4: Re-Export Existing Run

```powershell
# List runs to find ID
asin-ranking --app-home C:\asinRanking list-runs

# Export the run (replace 7 with desired run_id)
asin-ranking --app-home C:\asinRanking export-xlsx --run-id 7

# Apply new approvals if needed
asin-ranking --app-home C:\asinRanking update-approval-status C:\asinRanking\exports\run-7.xlsx C:\data\new-approvals.xls
```

---

## New Columns in Exports (v0.1.0+)

### Ranked Products Sheet

**90-Day Pricing Columns** (Economics Detail section):
- **BB Price** — current Buy Box price from Keepa data
- **BB Price 90d Avg** — 90-day average Buy Box price from Keepa data
- **Wholesale Cost (90d Avg - 30%)** — Estimated wholesale cost = BB Price 90d Avg × 0.7
### Brand Analysis Sheet

**Pricing Summary**:
- **Avg BB Price** — Average of current Buy Box prices within the brand
- **AVF Price** — Average of all product 90-day Buy Box prices within the brand
- **Avg Est Cost 30%** — Average estimated 30% cost within the brand

### Brand Drilldown

**Pricing Fields**:
- Summary section includes `Avg BB Price`, `AVF Price`, and `Avg Est Cost 30%`
- Underlying product table includes `BB Price`, `BB Price 90d Avg`, and `Wholesale Cost (90d Avg - 30%)`

---

## Directory Structure

```
asinRanking/
├── data/
│   ├── asin_ranking.sqlite3       # Main SQLite database
│   ├── *.csv                      # Imported Keepa datasets
│   └── *.xls (s)                  # Approval/reference files
├── exports/
│   ├── run-*.xlsx                 # Exported workbooks
│   └── run-*.csv                  # Flat CSV exports
├── src/
│   └── asin_ranking/
│       ├── cli.py                 # CLI entry point
│       ├── ingest.py              # Import logic
│       ├── scoring.py             # Scoring algorithms
│       ├── export.py              # XLSX/CSV export
│       ├── approval.py            # Approval merging
│       └── ...
└── .venv/                         # Virtual environment
```

---

## Troubleshooting

### "Dataset file not found"
- Ensure the CSV path is absolute or relative from the current working directory
- Use `--app-home` to set the context directory if needed

### "Run {id} was not found"
- List available runs: `asin-ranking list-runs`
- Verify the run_id is correct

### "Module not found" (xlrd, xlutils, etc.)
- Reinstall the package: `.venv\Scripts\pip install -e .`

### Path issues on Windows
- Use absolute paths or paths relative to the current working directory
- Use `--app-home` to ensure consistent database location
- Wrap paths with spaces in quotes: `"C:\My Documents\file.csv"`

