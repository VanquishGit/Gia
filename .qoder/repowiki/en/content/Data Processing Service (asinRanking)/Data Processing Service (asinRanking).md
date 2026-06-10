# Data Processing Service (asinRanking)

<cite>
**Referenced Files in This Document**
- [README.md](file://asinRanking/README.md)
- [CLI_REFERENCE.md](file://asinRanking/CLI_REFERENCE.md)
- [pyproject.toml](file://asinRanking/pyproject.toml)
- [__init__.py](file://asinRanking/src/asin_ranking/__init__.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [analytics.py](file://asinRanking/src/asin_ranking/analytics.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document explains the data processing service for the asinRanking Python CLI application. It covers the Keepa dataset ingestion pipeline, the multi-factor scoring engine, database operations, and export workflows. It also documents the CLI interface, batch processing capabilities, and integration patterns, with practical examples and both beginner-friendly explanations and advanced implementation details.

## Project Structure
The asinRanking package is organized around a SQLite-backed pipeline with clearly separated concerns:
- CLI entrypoint and command routing
- Data ingestion from Keepa CSV exports and optional query files
- Reference data seeding for category statistics
- Scoring analysis and brand aggregation
- Export to XLSX and CSV
- Approval status merge into existing workbooks
- Shared helpers and analytics utilities

```mermaid
graph TB
CLI["CLI (cli.py)"] --> DB["Database (db.py)"]
CLI --> Ingest["Ingest (ingest.py)"]
CLI --> Ref["Reference (reference.py)"]
CLI --> Score["Scoring (scoring.py)"]
CLI --> Export["Export (export.py)"]
CLI --> Approval["Approval Merge (approval.py)"]
Ingest --> DB
Ref --> DB
Score --> DB
Export --> DB
Approval --> Export
```

**Diagram sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [db.py:10-264](file://asinRanking/src/asin_ranking/db.py#L10-L264)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [scoring.py:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)
- [export.py:33-800](file://asinRanking/src/asin_ranking/export.py#L33-L800)
- [approval.py:199-221](file://asinRanking/src/asin_ranking/approval.py#L199-L221)

**Section sources**
- [README.md:1-52](file://asinRanking/README.md#L1-L52)
- [CLI_REFERENCE.md:405-425](file://asinRanking/CLI_REFERENCE.md#L405-L425)

## Core Components
- CLI and Command Routing: Centralized argument parsing and command dispatch with global options for app home and database path.
- Data Ingestion: Column mapping, normalization, and insertion of raw and normalized product rows into SQLite.
- Reference Data: Seeding and activation of Keepa category stats with aliasing and canonicalization.
- Scoring Engine: Multi-perspective scoring across Demand, Competition, Economics, and Listing pillars; brand aggregation; percentile and z-score computations.
- Export: XLSX workbook generation with multiple sheets and CSV export; run comparison and historical snapshots.
- Approval Merge: Loading external approval datasets and writing statuses into existing workbooks.
- Helpers and Analytics: Safe parsers, weighted averages, percentile ranking, distribution statistics, and shared utilities.

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [scoring.py:25-600](file://asinRanking/src/asin_ranking/scoring.py#L25-L600)
- [export.py:33-800](file://asinRanking/src/asin_ranking/export.py#L33-L800)
- [approval.py:199-221](file://asinRanking/src/asin_ranking/approval.py#L199-L221)
- [helpers.py:11-141](file://asinRanking/src/asin_ranking/helpers.py#L11-L141)
- [analytics.py:100-197](file://asinRanking/src/asin_ranking/analytics.py#L100-L197)

## Architecture Overview
The system follows a linear pipeline: initialize database → seed reference data → import dataset → analyze → export. The CLI orchestrates these steps, while SQLite persists datasets, normalized rows, scoring runs, entity and brand scores, and export records.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI (cli.py)"
participant DB as "SQLite (db.py)"
participant Ingest as "Ingest (ingest.py)"
participant Ref as "Reference (reference.py)"
participant Score as "Scoring (scoring.py)"
participant Export as "Export (export.py)"
User->>CLI : asin-ranking init-db
CLI->>DB : ensure_db()
User->>CLI : asin-ranking ref-seed-category-stats
CLI->>Ref : seed_category_stats(...)
Ref->>DB : insert reference_sets/categories/aliases
User->>CLI : asin-ranking import-dataset
CLI->>Ingest : import_keepa_dataset(...)
Ingest->>DB : insert datasets, dataset_files, products_raw, products_normalized
User->>CLI : asin-ranking analyze
CLI->>Score : run_analysis(dataset_id, reference_set_id, profile)
Score->>DB : read products_normalized, write entity_scores, brand_scores
User->>CLI : asin-ranking export-xlsx
CLI->>Export : export_run_xlsx(run_id, output)
Export->>DB : read entity_scores, brand_scores, run metadata
Export-->>User : XLSX workbook
```

**Diagram sources**
- [cli.py:28-140](file://asinRanking/src/asin_ranking/cli.py#L28-L140)
- [db.py:275-293](file://asinRanking/src/asin_ranking/db.py#L275-L293)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)
- [scoring.py:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)
- [export.py:33-800](file://asinRanking/src/asin_ranking/export.py#L33-L800)

## Detailed Component Analysis

### CLI Interface and Batch Processing
- Global options: --app-home and --db configure paths.
- Commands:
  - init-db: creates schema and ensures database readiness.
  - ref-seed-category-stats: seeds reference sets and activates them optionally.
  - ref-list/ref-activate: manage reference sets.
  - import-dataset: imports Keepa CSV and optional query file; records checksums and import report.
  - list-datasets/list-runs: introspection utilities.
  - analyze: runs scoring against a dataset using active or specified reference set and profile.
  - export-xlsx/export-csv: exports run results to XLSX or CSV.
  - update-approval-status: merges external approval statuses into an existing workbook.
  - run: end-to-end import-analyze-export in one step.

Batch processing is supported by listing datasets and runs, enabling automation scripts to orchestrate multiple runs and exports.

**Section sources**
- [CLI_REFERENCE.md:5-447](file://asinRanking/CLI_REFERENCE.md#L5-L447)
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)

### Data Ingestion Patterns
- Column mapping: FieldSpec defines canonical names and source aliases; mapping resolves actual headers to canonical fields.
- Normalization: Row normalization applies parsers for floats, ints, percentages, booleans, seller info, and subcategory ranks; JSON payloads are sanitized.
- Query parsing: Accepts JSON or raw text; wraps raw text in JSON for storage.
- Insertion: Writes datasets, dataset_files, products_raw, and products_normalized; captures checksums and import metadata.
- Validation: Reports missing important fields and unmapped columns.

```mermaid
flowchart TD
Start(["Start import_keepa_dataset"]) --> ParseHeaders["Parse CSV headers"]
ParseHeaders --> BuildMapping["Build column mapping"]
BuildMapping --> ValidateFields["Validate important fields"]
ValidateFields --> InsertDataset["Insert dataset metadata"]
InsertDataset --> IterateRows["Iterate rows"]
IterateRows --> Normalize["Normalize row values"]
Normalize --> InsertRaw["Insert raw JSON"]
InsertRaw --> InsertNorm["Insert normalized fields"]
InsertNorm --> NextRow{"More rows?"}
NextRow --> |Yes| IterateRows
NextRow --> |No| UpdateMeta["Update row_count, locale, marketplace"]
UpdateMeta --> Commit["Commit transaction"]
Commit --> End(["Return dataset_id"])
```

**Diagram sources**
- [ingest.py:98-240](file://asinRanking/src/asin_ranking/ingest.py#L98-L240)

**Section sources**
- [ingest.py:33-124](file://asinRanking/src/asin_ranking/ingest.py#L33-L124)
- [ingest.py:126-135](file://asinRanking/src/asin_ranking/ingest.py#L126-L135)
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)

### Reference Data Management
- Seeding: Reads an Excel workbook, computes checksum, and inserts reference_sets, reference_categories, and category_aliases; supports deduplication by version and marketplace.
- Activation: Sets a single active reference set per marketplace/type.
- Loading: Loads category aliases and sizes for scoring.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant Ref as "Reference"
participant DB as "SQLite"
CLI->>Ref : seed_category_stats(workbook, marketplace, version, activate)
Ref->>DB : upsert reference_sets
Ref->>DB : insert reference_categories
Ref->>DB : insert category_aliases (self + defaults)
alt activate
Ref->>DB : deactivate others, activate selected
end
Ref-->>CLI : reference_set_id
```

**Diagram sources**
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)

**Section sources**
- [reference.py:11-46](file://asinRanking/src/asin_ranking/reference.py#L11-L46)
- [reference.py:159-268](file://asinRanking/src/asin_ranking/reference.py#L159-L268)

### Multi-Factor Scoring Algorithm
- Derived fields: Resolves category names via aliases and sizes; computes top percentiles, price metrics, perceived quality, momentum, revenue estimates, and risk flags.
- Pillars and weights: Demand (root/sub BSR, sales), Competition (seller dominance, activity, flipability, FBA match), Economics (fees, volatility, floor risk, weight efficiency), Listing (reviews, momentum, A+, brand store).
- Risk multiplier: Adjusts for PL flag, heat-sensitive, unqualified, price wars, monopoly, heavy items.
- Entity scoring: Percentile ranks per metric; composite and final scores; z-scores; score bands.
- Brand aggregation: Computes brand-level scores, confidence intervals, revenue and sales shares, and footprint metrics.

```mermaid
flowchart TD
LoadProducts["Load normalized products"] --> ResolveCat["Resolve category names"]
ResolveCat --> Derive["Compute derived fields"]
Derive --> Percentiles["Compute percentile ranks"]
Percentiles --> Scores["Compute pillar scores"]
Scores --> Composite["Composite score"]
Composite --> Final["Final score = composite * risk_multiplier"]
Final --> Bands["Score bands and z-scores"]
Bands --> EntitiesSorted["Sort entities by final score"]
EntitiesSorted --> BrandAgg["Aggregate brands"]
BrandAgg --> Persist["Persist entity_scores and brand_scores"]
```

**Diagram sources**
- [scoring.py:92-248](file://asinRanking/src/asin_ranking/scoring.py#L92-L248)
- [scoring.py:490-600](file://asinRanking/src/asin_ranking/scoring.py#L490-L600)
- [scoring.py:603-717](file://asinRanking/src/asin_ranking/scoring.py#L603-L717)

**Section sources**
- [scoring.py:25-35](file://asinRanking/src/asin_ranking/scoring.py#L25-L35)
- [scoring.py:92-248](file://asinRanking/src/asin_ranking/scoring.py#L92-L248)
- [scoring.py:490-600](file://asinRanking/src/asin_ranking/scoring.py#L490-L600)
- [scoring.py:603-717](file://asinRanking/src/asin_ranking/scoring.py#L603-L717)

### Database Operations and Schema
- Schema migrations: Versioned schema with two migrations; adds 90-day price columns to entity and brand scores.
- Tables:
  - reference_sets, reference_categories, category_aliases
  - datasets, dataset_files, products_raw, products_normalized
  - scoring_runs, entity_scores, brand_scores
  - exports
- Indexes: Optimized lookups for normalized products, entity scores, and brand scores.
- Transactions: Atomic writes during import and scoring; foreign keys enforced.

```mermaid
erDiagram
REFERENCE_SETS {
integer id PK
text name
text type
text version
text marketplace
text source_file
text checksum
text effective_date
integer is_active
text created_at
}
REFERENCE_CATEGORIES {
integer id PK
integer reference_set_id FK
text category_tree
text keepa_category_id
text canonical_category_name
integer product_count
integer lowest_root_bsr
real avg_buy_box_price
real avg_buy_box_drop_pct_90d
real avg_reviews_count
real fba_buy_box_share_pct
text raw_payload_json
}
DATASETS {
integer id PK
text name
text marketplace
text locale
text source_type
text checksum
text source_file
text imported_at
integer row_count
text query_payload_json
text import_report_json
}
DATASET_FILES {
integer id PK
integer dataset_id FK
text file_role
text path
text checksum
integer size_bytes
text created_at
}
PRODUCTS_RAW {
integer id PK
integer dataset_id FK
integer row_number
text raw_json
}
PRODUCTS_NORMALIZED {
integer id PK
integer dataset_id FK
integer row_number
text locale
text title
integer sales_rank_current
integer sales_rank_90d_avg
text sales_rank_reference
integer sales_rank_drops_90d
real sales_rank_drop_pct_90d
text subcategory_ranks_json
integer monthly_sales
real sales_change_90d
real rating
integer rating_count
real rating_count_drop_90d
real bb_price
real bb_price_90d
real bb_drop_pct_90d
real bb_lowest
integer bb_stock
real bb_oos_90d
text bb_seller_raw
real bb_seller_name
real bb_seller_pct
real bb_std_dev_90d
real top_seller_pct
real winner_count
real flipability
integer is_fba
integer bb_unqualified
real bb_amazon_pct
real fba_fee
real referral_fee_pct
real referral_fee_amt
real new_oos_90d
integer new_offer_count
text tracking_since
text listed_since
text url
text root_category
text sub_category
text category_tree
text website_display_group
text asin
text brand
text brand_store
text parent_asin
real package_weight_g
real item_weight_g
real package_dimension
integer is_heat_sensitive
integer has_a_plus
text product_type
text variation_attributes
}
SCORING_RUNS {
integer id PK
integer dataset_id FK
integer reference_set_id
text profile_name
text status
text created_at
text completed_at
integer entity_count
integer brand_count
text output_notes
}
ENTITY_SCORES {
integer id PK
integer run_id FK
integer rank
integer category_rank
text entity_asin
text source_asin
text title
text brand
text resolved_category
text best_sub_name
real final_score
real composite_score
real risk_multiplier
real demand_score
real competition_score
real economics_score
real listing_score
integer root_bsr
real root_top_pct
real root_bsr_score
real best_sub_top_pct
real sub_bsr_score
real monthly_sales
real rank_drops_90d
real top_seller_pct
real winner_count
real flipability
integer is_fba
real fee_ratio
real price_cv
real price_floor_risk
real weight_efficiency
real rating
real rating_count
real perceived_quality
real review_momentum
integer has_a_plus
text brand_store
integer supply_risk
integer pl_flag
integer heat_flag
integer unqualified_flag
integer price_war_flag
integer bb_monopoly_flag
integer heavy_flag
text demand_class
real bb_price
real est_revenue
real est_unit_cost
integer max_affordable_units
integer moq_pass
real cost_for_moq
real budget_remaining
integer is_variation
integer child_count
text child_asins_json
text metrics_json
real bb_price_90d_avg
real est_cost_30pct
real est_wholesale_cost_30pct
}
BRAND_SCORES {
integer id PK
integer run_id FK
text brand
real brand_score
real confidence_lower
real confidence_upper
integer product_count
real shrinkage
real score_stddev
text primary_category
real total_revenue
real avg_revenue
text flag
real avg_bb_price
real avg_bb_price_90d
real avg_est_cost_30pct
}
EXPORTS {
integer id PK
integer run_id FK
text export_type
text path
text created_at
}
REFERENCE_SETS ||--o{ REFERENCE_CATEGORIES : "contains"
DATASETS ||--o{ DATASET_FILES : "files"
DATASETS ||--o{ PRODUCTS_RAW : "raw"
DATASETS ||--o{ PRODUCTS_NORMALIZED : "normalized"
SCORING_RUNS ||--o{ ENTITY_SCORES : "scores"
SCORING_RUNS ||--o{ BRAND_SCORES : "brand scores"
SCORING_RUNS ||--o{ EXPORTS : "exports"
```

**Diagram sources**
- [db.py:10-264](file://asinRanking/src/asin_ranking/db.py#L10-L264)

**Section sources**
- [db.py:7-293](file://asinRanking/src/asin_ranking/db.py#L7-L293)

### Export Functionality
- XLSX export: Generates multiple sheets (Summary, Distribution, Ranked Products, Variation Families, Brand Analysis, Category Metrics, Fulfillment Metrics, Product Family Metrics, Brand x Category, Risk Flags, Budget Analysis, Methodology, Family Drilldown, Brand Drilldown, Category Drilldown, Run Comparison).
- CSV export: Flat CSV of run results.
- Approval merge: Adds Approval Status and IP Concern columns to Ranked Products, highlights blocked rows, and updates summary/group sheets.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant Export as "Export"
participant DB as "SQLite"
participant FS as "Filesystem"
CLI->>Export : export_run_xlsx(run_id, output)
Export->>DB : fetch run, entities, brands, metadata
Export->>FS : write XLSX workbook
Export-->>CLI : path to exported workbook
CLI->>Export : export_run_csv(run_id, output)
Export->>DB : fetch entities
Export->>FS : write CSV
Export-->>CLI : path to exported CSV
```

**Diagram sources**
- [export.py:33-800](file://asinRanking/src/asin_ranking/export.py#L33-L800)
- [approval.py:199-221](file://asinRanking/src/asin_ranking/approval.py#L199-L221)

**Section sources**
- [CLI_REFERENCE.md:194-233](file://asinRanking/CLI_REFERENCE.md#L194-L233)
- [CLI_REFERENCE.md:236-257](file://asinRanking/CLI_REFERENCE.md#L236-L257)
- [CLI_REFERENCE.md:260-286](file://asinRanking/CLI_REFERENCE.md#L260-L286)
- [export.py:33-800](file://asinRanking/src/asin_ranking/export.py#L33-L800)
- [approval.py:199-221](file://asinRanking/src/asin_ranking/approval.py#L199-L221)

### Quality Assurance Processes
- Data integrity:
  - SHA-256 checksums for datasets and reference sets.
  - Foreign keys enabled; migrations applied on startup.
- Parsing robustness:
  - Safe numeric parsing with defaults; percentage and boolean normalization.
  - Flexible column mapping with reporting of missing and unmapped fields.
- Scoring stability:
  - Percentile-based normalization; z-scores computed against run population.
  - Risk multiplier clamping and banding for interpretability.
- Export consistency:
  - Canonical category resolution; fallback URLs; standardized formatting.

**Section sources**
- [helpers.py:15-141](file://asinRanking/src/asin_ranking/helpers.py#L15-L141)
- [ingest.py:159-164](file://asinRanking/src/asin_ranking/ingest.py#L159-L164)
- [scoring.py:564-592](file://asinRanking/src/asin_ranking/scoring.py#L564-L592)
- [analytics.py:100-197](file://asinRanking/src/asin_ranking/analytics.py#L100-L197)

## Dependency Analysis
External dependencies include pandas for Excel reading, openpyxl and XlsxWriter for XLSX creation, and xlrd/xlutils for legacy XLS support. The CLI registers as a console script.

```mermaid
graph TB
asin_ranking["Package: asin-ranking"]
pandas["pandas"]
openpyxl["openpyxl"]
xlsxwriter["XlsxWriter"]
xlrd["xlrd"]
xlutils["xlutils"]
asin_ranking --> pandas
asin_ranking --> openpyxl
asin_ranking --> xlsxwriter
asin_ranking --> xlrd
asin_ranking --> xlutils
```

**Diagram sources**
- [pyproject.toml:11-18](file://asinRanking/pyproject.toml#L11-L18)

**Section sources**
- [pyproject.toml:1-28](file://asinRanking/pyproject.toml#L1-L28)

## Performance Considerations
- SQLite WAL mode improves concurrency; foreign keys enabled for integrity.
- Percentile ranking and statistical computations operate on in-memory lists; consider batching for very large runs.
- Export generation reads all run entities; cache or stream where appropriate for extremely large datasets.
- Use the run command to avoid repeated imports and enable end-to-end automation.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- “Dataset file not found”: Ensure absolute or working-directory-relative path; use --app-home to set context.
- “Run {id} was not found”: List runs to confirm ID; verify run completion.
- “Module not found” (xlrd, xlutils): Reinstall the package in development mode.
- Path issues on Windows: Use absolute paths or paths relative to current working directory; wrap paths with spaces in quotes.

**Section sources**
- [CLI_REFERENCE.md:429-446](file://asinRanking/CLI_REFERENCE.md#L429-L446)

## Conclusion
The asinRanking pipeline provides a robust, repeatable process for Keepa dataset ingestion, reference-driven scoring, and structured export. Its modular design, SQLite persistence, and comprehensive CLI enable both interactive use and automated batch processing, with strong quality controls and extensible scoring logic.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Practical CLI Examples
- Initialize database and seed reference data:
  - asin-ranking --app-home <path> init-db
  - asin-ranking --app-home <path> ref-seed-category-stats <workbook.xlsx> --version 2025-05-23 --marketplace co.uk
- Import, analyze, and export:
  - asin-ranking --app-home <path> import-dataset <keepa_export.csv> --query <query.json> --name my-run
  - asin-ranking --app-home <path> analyze --dataset-id <id> --profile default
  - asin-ranking --app-home <path> export-xlsx --run-id <id> --output <run.xlsx>
- End-to-end run:
  - asin-ranking --app-home <path> run <keepa_export.csv> --name quick-run --output <run.xlsx>
- Manage datasets and runs:
  - asin-ranking --app-home <path> list-datasets
  - asin-ranking --app-home <path> list-runs

**Section sources**
- [CLI_REFERENCE.md:321-378](file://asinRanking/CLI_REFERENCE.md#L321-L378)
- [README.md:16-48](file://asinRanking/README.md#L16-L48)

### Configuration Options
- Global:
  - --app-home: Application home directory (default: current working directory)
  - --db: Path to SQLite database file (default: {app-home}/data/asin_ranking.sqlite3)
- Commands:
  - ref-seed-category-stats: --marketplace, --version, --name, --no-activate
  - import-dataset: --query, --name
  - analyze: --dataset-id, --reference-set-id, --profile
  - export-xlsx/export-csv: --run-id, --output
  - update-approval-status: --destination, --sheet

**Section sources**
- [CLI_REFERENCE.md:5-11](file://asinRanking/CLI_REFERENCE.md#L5-L11)
- [CLI_REFERENCE.md:32-47](file://asinRanking/CLI_REFERENCE.md#L32-L47)
- [CLI_REFERENCE.md:99-118](file://asinRanking/CLI_REFERENCE.md#L99-L118)
- [CLI_REFERENCE.md:147-168](file://asinRanking/CLI_REFERENCE.md#L147-L168)
- [CLI_REFERENCE.md:194-209](file://asinRanking/CLI_REFERENCE.md#L194-L209)
- [CLI_REFERENCE.md:236-246](file://asinRanking/CLI_REFERENCE.md#L236-L246)
- [CLI_REFERENCE.md:260-274](file://asinRanking/CLI_REFERENCE.md#L260-L274)
- [CLI_REFERENCE.md:289-306](file://asinRanking/CLI_REFERENCE.md#L289-L306)

### Integration Patterns
- Automation: Chain commands using shell scripts or CI/CD to import, analyze, export, and merge approvals.
- Reference updates: Periodically seed new category stats versions and activate the latest.
- Approval workflows: Use update-approval-status to integrate external approval datasets into exported workbooks.

**Section sources**
- [CLI_REFERENCE.md:321-378](file://asinRanking/CLI_REFERENCE.md#L321-L378)
- [CLI_REFERENCE.md:260-286](file://asinRanking/CLI_REFERENCE.md#L260-L286)