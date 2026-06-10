# Data Ingestion and Processing

<cite>
**Referenced Files in This Document**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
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

## Introduction
This document explains the Keepa dataset ingestion pipeline and the downstream data processing used for scoring analysis. It focuses on the import_keepa_dataset function, CSV parsing and mapping, data normalization, quality assurance, supported formats, validation rules, error handling, and performance characteristics. It also covers memory management strategies for large datasets and how the system prepares data for scoring.

## Project Structure
The ingestion and processing logic resides in the asinRanking module under asinRanking/src/asin_ranking. The ingestion reads CSV files, normalizes fields, persists raw and normalized records, and maintains dataset metadata. The scoring module consumes normalized data to derive derived metrics and compute final scores.

```mermaid
graph TB
CSV["CSV File<br/>Keepa Dataset"] --> Import["import_keepa_dataset()<br/>ingest.py"]
Import --> Helpers["Helpers<br/>helpers.py"]
Import --> DB["SQLite Schema<br/>db.py"]
Import --> Raw["products_raw<br/>datasets.id → products_raw.dataset_id"]
Import --> Normalized["products_normalized<br/>datasets.id → products_normalized.dataset_id"]
subgraph "Scoring Pipeline"
Fetch["fetch_normalized_products()<br/>ingest.py"] --> Scoring["compute_derived_fields()<br/>scoring.py"]
Scoring --> Aggregate["aggregate_variations()<br/>scoring.py"]
Aggregate --> Score["score_entities()<br/>scoring.py"]
Score --> BrandAgg["compute_brand_aggregation()<br/>scoring.py"]
end
DB --> Fetch
```

**Diagram sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [db.py:59-147](file://asinRanking/src/asin_ranking/db.py#L59-L147)
- [scoring.py:731-800](file://asinRanking/src/asin_ranking/scoring.py#L731-L800)

**Section sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [db.py:59-147](file://asinRanking/src/asin_ranking/db.py#L59-L147)

## Core Components
- import_keepa_dataset: Reads a Keepa CSV, validates presence, computes checksums, builds a column mapping, inserts dataset metadata, and streams rows into raw and normalized storage.
- Column mapping and normalization: Uses FieldSpec to map headers to canonical fields and applies parsers for robust type conversion.
- Quality assurance: Tracks missing important fields, unmapped columns, and writes import report JSON for auditability.
- Persistence: Writes raw JSON per row and normalized typed columns; updates dataset row count and locale after ingestion.
- Scoring integration: Provides fetch_normalized_products to retrieve normalized rows for scoring.

**Section sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [ingest.py:33-92](file://asinRanking/src/asin_ranking/ingest.py#L33-L92)
- [ingest.py:98-124](file://asinRanking/src/asin_ranking/ingest.py#L98-L124)
- [db.py:59-147](file://asinRanking/src/asin_ranking/db.py#L59-L147)

## Architecture Overview
The ingestion pipeline is a streaming ETL process:
- Parse CSV with DictReader and build a flexible column mapping against canonical fields.
- Normalize each row using parsers and derived transformations.
- Persist raw and normalized records atomically via SQLite transactions.
- Expose normalized data for scoring and analytics.

```mermaid
sequenceDiagram
participant Client as "Caller"
participant Ingest as "import_keepa_dataset()"
participant FS as "File System"
participant Helpers as "Helpers"
participant DB as "SQLite"
Client->>Ingest : "Provide CSV path, optional query path, optional dataset name"
Ingest->>FS : "Open CSV with utf-8-sig and newline handling"
Ingest->>Ingest : "Build column mapping from headers"
Ingest->>Helpers : "Compute CSV checksum"
Ingest->>DB : "Insert dataset metadata and file records"
loop For each row
Ingest->>Ingest : "normalize_row(mapping)"
Ingest->>DB : "Insert products_raw (raw JSON)"
Ingest->>DB : "Insert products_normalized (typed fields)"
end
Ingest->>DB : "Update dataset row_count and locale"
Ingest-->>Client : "Return dataset_id"
```

**Diagram sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)
- [helpers.py:15-20](file://asinRanking/src/asin_ranking/helpers.py#L15-L20)

## Detailed Component Analysis

### import_keepa_dataset
Responsibilities:
- Validates CSV existence and raises if missing.
- Parses optional query payload into JSON.
- Computes SHA-256 of the CSV and optionally the query file.
- Builds a dataset record with metadata and import report JSON.
- Streams rows, normalizes, and inserts into products_raw and products_normalized.
- Updates dataset row_count and locale after processing.

Key behaviors:
- UTF-8-SIG handling for CSV decoding.
- Case-insensitive header matching via FieldSpec source names.
- Missing important fields tracked and reported.
- Locale inferred from the first row’s normalized value.

```mermaid
flowchart TD
Start(["Call import_keepa_dataset"]) --> CheckFile["Check CSV exists"]
CheckFile --> |Missing| RaiseErr["Raise FileNotFoundError"]
CheckFile --> |Present| OpenCSV["Open CSV with utf-8-sig"]
OpenCSV --> ReadHeaders["Read headers and build mapping"]
ReadHeaders --> BuildReport["Build import report JSON"]
BuildReport --> InsertMeta["Insert dataset and file records"]
InsertMeta --> LoopRows{"More rows?"}
LoopRows --> |Yes| Normalize["normalize_row()"]
Normalize --> InsertRaw["Insert products_raw"]
InsertRaw --> InsertNorm["Insert products_normalized"]
InsertNorm --> LoopRows
LoopRows --> |No| UpdateDS["Update row_count and locale"]
UpdateDS --> Commit["Commit transaction"]
Commit --> Done(["Return dataset_id"])
```

**Diagram sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)

**Section sources**
- [ingest.py:137-240](file://asinRanking/src/asin_ranking/ingest.py#L137-L240)

### CSV Parsing and Column Mapping
- FieldSpec defines canonical names and acceptable source names for each field.
- build_column_mapping matches headers to canonical names using the first available source name.
- normalize_row applies parser functions per field and handles special cases (e.g., subcategory ranks JSON, buyer-behind-the-box seller info).

Validation and normalization highlights:
- clean_text strips whitespace and converts empty strings to None.
- safe_float/safe_int handle commas, percent signs, N/A, hyphens, and numeric cleanup.
- parse_pct delegates to safe_float.
- parse_bool recognizes truthy strings.
- parse_subcategory_ranks splits and parses structured text into a list of dictionaries.
- parse_seller_info extracts seller name and percentage from a formatted string.
- json_dumps ensures deterministic JSON serialization for storage.

```mermaid
classDiagram
class FieldSpec {
+string canonical_name
+tuple source_names
+parser
}
class Helpers {
+clean_text(value) str?
+safe_float(value, default) float?
+safe_int(value, default) int?
+parse_pct(value, default) float?
+parse_bool(value) bool
+parse_subcategory_ranks(text) list[dict]
+parse_seller_info(text) tuple[str, float?]
+json_dumps(obj) str
+sha256_file(path) str
+now_iso() str
}
class Ingest {
+build_column_mapping(headers) dict
+normalize_row(source_row, mapping) dict
+import_keepa_dataset(conn, csv_path, query_path, name) int
}
Ingest --> FieldSpec : "uses specs"
Ingest --> Helpers : "uses parsers"
```

**Diagram sources**
- [ingest.py:33-92](file://asinRanking/src/asin_ranking/ingest.py#L33-L92)
- [helpers.py:23-98](file://asinRanking/src/asin_ranking/helpers.py#L23-L98)

**Section sources**
- [ingest.py:98-124](file://asinRanking/src/asin_ranking/ingest.py#L98-L124)
- [helpers.py:23-98](file://asinRanking/src/asin_ranking/helpers.py#L23-L98)

### Data Transformation Pipelines
Derived fields computed during scoring (consumed from normalized dataset):
- Category resolution and top-percentile conversions from BSR and category sizes.
- Price-related ratios and coefficients of variation.
- Perceived quality metric combining rating and review count.
- Flags for supply risk, PL alignment, heat sensitivity, monopoly, and price wars.
- Demand classification based on sales change percentiles.
- Budget feasibility metrics (estimated unit cost, MOQ pass, budget remaining).
- Entity aggregation by parent ASIN with weighted averages and counts.

```mermaid
flowchart TD
A["Normalized Row"] --> B["resolve_category_name()"]
B --> C["Compute root_top_pct and best_sub_*"]
C --> D["Compute fee_ratio, price_cv, price_floor_risk"]
D --> E["Compute perceived_quality, review_momentum"]
E --> F["Flags: supply_risk, pl_flag, heat_flag, unqualified, price_war, monopoly, heavy"]
F --> G["Demand class from sales_change_90d"]
G --> H["Budget feasibility: est_unit_cost, max_affordable_units, cost_for_moq, budget_remaining"]
H --> I["Final derived metrics"]
```

**Diagram sources**
- [scoring.py:92-248](file://asinRanking/src/asin_ranking/scoring.py#L92-L248)

**Section sources**
- [scoring.py:92-248](file://asinRanking/src/asin_ranking/scoring.py#L92-L248)

### Quality Assurance Processes
- Missing important fields: The ingestion reports absence of essential fields (e.g., ASIN, title, current sales rank, reference sales rank, monthly sales).
- Unmapped columns: Columns present in the CSV but not mapped to canonical fields are recorded.
- Import report JSON: Captures source columns, mapping decisions, missing fields, and unmapped columns for auditing.
- Locale inference: Sets dataset locale from the first row’s normalized locale value.

**Section sources**
- [ingest.py:159-164](file://asinRanking/src/asin_ranking/ingest.py#L159-L164)
- [ingest.py:197-198](file://asinRanking/src/asin_ranking/ingest.py#L197-L198)

### Supported File Formats and Validation Rules
- CSV format: UTF-8-SIG decoded with newline handling; uses DictReader; header-to-field mapping is flexible via FieldSpec.
- JSON payload: Optional query file is accepted; if invalid JSON, stored as a raw-text JSON object.
- Data types: Numeric fields sanitized and coerced via safe_float/safe_int; percentages parsed via safe_float; booleans recognized from common truthy strings.
- Structured text: Subcategory ranks and buyer-behind-the-box seller info parsed into structured JSON-compatible lists/dicts.

**Section sources**
- [ingest.py:152-154](file://asinRanking/src/asin_ranking/ingest.py#L152-L154)
- [ingest.py:126-134](file://asinRanking/src/asin_ranking/ingest.py#L126-L134)
- [helpers.py:23-76](file://asinRanking/src/asin_ranking/helpers.py#L23-L76)

### Error Handling Strategies
- File errors: Raises FileNotFoundError if CSV path does not exist.
- JSON decode errors: Falls back to storing raw text as JSON when query file is not valid JSON.
- Type coercion defaults: Safe parsers return defaults for invalid or empty values.
- Transaction safety: Inserts occur within a single transaction; dataset metadata is updated after row processing completes.

**Section sources**
- [ingest.py:144-145](file://asinRanking/src/asin_ranking/ingest.py#L144-L145)
- [ingest.py:130-134](file://asinRanking/src/asin_ranking/ingest.py#L130-L134)
- [helpers.py:23-43](file://asinRanking/src/asin_ranking/helpers.py#L23-L43)

### Examples of Data Cleaning, Normalization, and Preparation for Scoring
- Text normalization: Strips whitespace and converts empty strings to None.
- Numeric normalization: Removes commas and percent signs, cleans non-numeric characters, and converts to float/int with defaults.
- Structured normalization: Parses subcategory ranks into a list of dictionaries and buyer-behind-the-box seller info into name and percentage.
- Prepared for scoring: The normalized dataset provides typed fields and derived metrics (e.g., root_top_pct, best_sub_*), enabling downstream percentile ranking and scoring computations.

**Section sources**
- [helpers.py:22-98](file://asinRanking/src/asin_ranking/helpers.py#L22-L98)
- [ingest.py:109-123](file://asinRanking/src/asin_ranking/ingest.py#L109-L123)

### Memory Management and Batch Processing
- Streaming ingestion: Rows are processed one-by-one; raw and normalized records are inserted incrementally without loading the entire dataset into memory.
- Chunked hashing: File checksums are computed in chunks to avoid excessive memory usage for large files.
- SQLite WAL mode: Journal mode set to WAL for improved concurrency and write throughput during bulk inserts.
- No explicit batching: The ingestion does not split rows into batches; however, streaming minimizes peak memory usage.

**Section sources**
- [helpers.py:15-20](file://asinRanking/src/asin_ranking/helpers.py#L15-L20)
- [db.py:271](file://asinRanking/src/asin_ranking/db.py#L271)
- [ingest.py:194-239](file://asinRanking/src/asin_ranking/ingest.py#L194-L239)

## Dependency Analysis
The ingestion depends on helper utilities for parsing and normalization and persists into a schema designed for datasets, files, raw records, normalized records, and scoring artifacts.

```mermaid
graph LR
Ingest["ingest.py"] --> Helpers["helpers.py"]
Ingest --> DB["db.py"]
Scoring["scoring.py"] --> Ingest
Scoring --> Helpers
Scoring --> DB
Analytics["analytics.py"] --> Scoring
```

**Diagram sources**
- [ingest.py:9-19](file://asinRanking/src/asin_ranking/ingest.py#L9-L19)
- [scoring.py:8-22](file://asinRanking/src/asin_ranking/scoring.py#L8-L22)
- [analytics.py:1-10](file://asinRanking/src/asin_ranking/analytics.py#L1-L10)

**Section sources**
- [ingest.py:9-19](file://asinRanking/src/asin_ranking/ingest.py#L9-L19)
- [scoring.py:8-22](file://asinRanking/src/asin_ranking/scoring.py#L8-L22)
- [db.py:59-147](file://asinRanking/src/asin_ranking/db.py#L59-L147)

## Performance Considerations
- Streaming ingestion avoids loading entire CSV into memory; inserts are performed row-by-row.
- SQLite WAL mode improves concurrent write performance during bulk inserts.
- Indexes exist on normalized dataset_id and scoring indices to support fast retrieval and reporting.
- Consider pre-validating CSV headers and running checksums prior to ingestion to reduce retries.
- For very large datasets, partitioning by locale or marketplace could improve query performance in downstream analytics.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- CSV not found: Verify the provided path exists and is accessible.
- Unexpected column names: Confirm headers match FieldSpec source names; check import report for missing or unmapped fields.
- Invalid query payload: If JSON is malformed, ingestion stores a raw-text JSON object; correct the query file or omit it.
- Missing important fields: Review the import report to identify missing ASIN, title, current sales rank, reference sales rank, or monthly sales.
- Locale inconsistencies: The dataset locale is inferred from the first row; ensure consistent locale values across the dataset.

**Section sources**
- [ingest.py:144-145](file://asinRanking/src/asin_ranking/ingest.py#L144-L145)
- [ingest.py:159-164](file://asinRanking/src/asin_ranking/ingest.py#L159-L164)
- [ingest.py:197-198](file://asinRanking/src/asin_ranking/ingest.py#L197-L198)

## Conclusion
The Keepa ingestion system provides a robust, streaming pipeline that maps diverse CSV headers to canonical fields, normalizes data with resilient parsers, and persists both raw and normalized records. It captures quality signals via import reports, supports optional query payloads, and prepares the dataset for advanced scoring and analytics. With WAL mode and streaming design, it scales to large datasets while maintaining data integrity and traceability.