# Database Operations and Management

<cite>
**Referenced Files in This Document**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [README.md](file://asinRanking/README.md)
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
This document describes the SQLite-based database system used by the ASIN Ranking module. It focuses on schema design, data modeling, indexing strategies, and operational procedures. It explains database initialization, migrations, backup strategies, maintenance tasks, CRUD operations, complex queries, and performance tuning. It also covers data integrity, transaction management, and concurrent access handling.

## Project Structure
The database system resides in the ASIN Ranking Python package. Key modules include:
- Database initialization and migrations
- Reference set and category management
- Dataset ingestion and normalization
- Scoring runs and entity/brand scores
- Export utilities and approvals
- CLI commands for lifecycle operations

```mermaid
graph TB
subgraph "ASIN Ranking Package"
DB["db.py<br/>Schema & migrations"]
CLI["cli.py<br/>CLI commands"]
REF["reference.py<br/>Reference sets & categories"]
ING["ingest.py<br/>Dataset ingestion"]
CFG["config.py<br/>Paths & dirs"]
EXP["export.py<br/>Exports"]
SCORE["scoring.py<br/>Scoring runs"]
APPROVE["approval.py<br/>Approvals"]
HELP["helpers.py<br/>Utilities"]
end
CLI --> DB
CLI --> CFG
CLI --> REF
CLI --> ING
CLI --> EXP
CLI --> SCORE
CLI --> APPROVE
REF --> DB
ING --> DB
SCORE --> DB
EXP --> DB
APPROVE --> DB
HELP --> DB
```

**Diagram sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)

## Core Components
- Database connection and initialization: establishes SQLite connection, enables foreign keys, sets WAL mode, and ensures directory creation.
- Schema and migrations: defines the schema version and migration scripts applied incrementally.
- Reference sets and categories: manages curated category metadata and aliases.
- Datasets and ingestion: imports CSV datasets, validates columns, records metadata, and normalizes rows.
- Scoring and exports: orchestrates scoring runs and exports results.
- CLI: exposes commands for initialization, reference management, dataset import, and exports.

Key responsibilities:
- Data integrity via foreign keys and unique constraints
- Concurrency via WAL mode
- Operational simplicity via CLI-driven workflows

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)

## Architecture Overview
The system initializes a SQLite database, applies migrations, and exposes a CLI to manage reference sets, import datasets, run scoring, and export results. Transactions are used for atomic updates during activation and seeding.

```mermaid
sequenceDiagram
participant User as "Operator"
participant CLI as "CLI"
participant Config as "Config"
participant DB as "SQLite DB"
User->>CLI : Run command (init/ref/import/export)
CLI->>Config : Resolve app paths
CLI->>DB : ensure_db()
DB-->>CLI : Connection
alt Initialize DB
CLI-->>User : "Database ready"
else Reference seed/list/activate
CLI->>DB : Seed/Activate/List reference set
DB-->>CLI : Rows/Status
CLI-->>User : Results
else Import dataset
CLI->>DB : Import Keepa dataset
DB-->>CLI : Dataset ID
CLI-->>User : "Dataset imported"
end
```

**Diagram sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)

## Detailed Component Analysis

### Database Initialization and Migrations
- Connection setup:
  - Enables foreign keys for referential integrity
  - Sets journal mode to Write-Ahead Logging (WAL) for concurrency
  - Uses Row factory for dict-like access
- Directory creation:
  - Ensures database parent directory exists before connecting
- Migration engine:
  - Tracks schema version via PRAGMA user_version
  - Applies migration scripts in order until reaching target version
  - Commits after each migration step

Operational notes:
- WAL improves concurrent reads/writes
- Foreign keys enabled for cascading deletes and referential checks
- Migration versioning prevents downgrades and ensures idempotent upgrades

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)

### Schema Design and Data Modeling
Primary entities and relationships:
- reference_sets: Curated metadata for reference category sets
- reference_categories: Category-level statistics linked to a reference set
- category_aliases: Canonicalization mapping per marketplace
- datasets: Imported dataset metadata
- dataset_files: Files associated with a dataset
- products_raw: Raw JSON per row in a dataset
- products_normalized: Normalized product rows
- scoring_runs: Scoring sessions
- entity_scores: Scores per entity within a run
- brand_scores: Brand-level scores derived from entity scores

Indexing strategies:
- Unique indexes:
  - reference_sets(type, marketplace, version)
  - category_aliases(marketplace, alias_name)
- Lookup indexes:
  - reference_categories(reference_set_id, canonical_category_name)
  - products_normalized(dataset_id, row_number)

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
float avg_buy_box_price
float avg_buy_box_drop_pct_90d
float avg_reviews_count
float fba_buy_box_share_pct
text raw_payload_json
}
CATEGORY_ALIASES {
integer id PK
text marketplace
text alias_name
text canonical_category_name
float confidence
text notes
text created_at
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
text normalized_json
}
SCORING_RUNS {
integer id PK
text name
text description
text status
text started_at
text completed_at
text report_json
}
ENTITY_SCORES {
integer id PK
integer scoring_run_id FK
text entity_id
text entity_type
float score
text metadata_json
}
BRAND_SCORES {
integer id PK
integer scoring_run_id FK
text brand_id
float score
text summary_json
}
REFERENCE_SETS ||--o{ REFERENCE_CATEGORIES : "contains"
DATASETS ||--o{ DATASET_FILES : "has"
DATASETS ||--o{ PRODUCTS_RAW : "ingests"
DATASETS ||--o{ PRODUCTS_NORMALIZED : "normalizes"
SCORING_RUNS ||--o{ ENTITY_SCORES : "generates"
SCORING_RUNS ||--o{ BRAND_SCORES : "aggregates"
```

**Diagram sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)

### Reference Sets and Categories
Operations:
- List reference sets with optional marketplace filter and category counts
- Activate a reference set by deactivating others with the same marketplace/type, then activating the selected one
- Seed reference sets from an Excel workbook, computing checksums and deduplicating by version/marketplace/type

Concurrency and integrity:
- Atomic activation via single transaction
- Unique constraint on reference_sets(type, marketplace, version) prevents duplicates

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant DB as "SQLite DB"
participant REF as "reference.py"
CLI->>DB : Connect
CLI->>REF : activate_reference_set(id)
REF->>DB : SELECT marketplace,type FROM reference_sets WHERE id=?
alt Not found
REF-->>CLI : Raise error
else Found
REF->>DB : UPDATE reference_sets SET is_active=0 WHERE marketplace=? AND type=?
REF->>DB : UPDATE reference_sets SET is_active=1 WHERE id=?
REF->>DB : COMMIT
REF-->>CLI : Done
end
```

**Diagram sources**
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)

**Section sources**
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)

### Dataset Ingestion and Normalization
Workflow:
- Parse optional query payload file (JSON or raw text)
- Compute checksum of CSV
- Validate required fields and build column mapping
- Insert dataset metadata and files
- Stream rows, insert raw JSON, and normalize rows
- Update dataset row count and locale/marketplace

Indexes leveraged:
- products_normalized(dataset_id, row_number) supports ordered retrieval

```mermaid
flowchart TD
Start(["Import Dataset"]) --> Validate["Validate CSV path"]
Validate --> ParseQuery["Parse query payload"]
ParseQuery --> OpenCSV["Open CSV and read headers"]
OpenCSV --> BuildMapping["Build column mapping"]
BuildMapping --> Report["Generate import report"]
Report --> InsertMeta["Insert dataset metadata"]
InsertMeta --> StreamRows["Stream rows and insert raw JSON"]
StreamRows --> Normalize["Normalize rows and insert normalized JSON"]
Normalize --> UpdateStats["Update row_count and locale/marketplace"]
UpdateStats --> Commit["Commit transaction"]
Commit --> End(["Done"])
```

**Diagram sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)

**Section sources**
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)

### Scoring Runs and Exports
- Scoring runs encapsulate a scoring session with status and reports
- Entity scores link to a run and represent per-entity metrics
- Brand scores aggregate entity-level scores for brands
- Exports provide CSV/XLSX outputs for analysis

Operational guidance:
- Use run IDs to filter entity and brand scores
- Exporters rely on normalized product data and scoring results

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)

### CLI Operations
Common commands:
- Initialize database
- Seed reference sets from workbook
- List reference sets
- Activate a reference set
- Import Keepa dataset
- Export runs

These commands orchestrate database connections, path resolution, and operation-specific workflows.

**Section sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)

## Dependency Analysis
High-level dependencies:
- CLI depends on Config, DB, Reference, Ingest, Export, Scoring, Approval
- Reference and Ingest depend on DB
- Scoring and Export depend on DB
- Helpers provide shared utilities

```mermaid
graph LR
CLI["cli.py"] --> CFG["config.py"]
CLI --> DB["db.py"]
CLI --> REF["reference.py"]
CLI --> ING["ingest.py"]
CLI --> EXP["export.py"]
CLI --> SCORE["scoring.py"]
CLI --> APPROVE["approval.py"]
REF --> DB
ING --> DB
SCORE --> DB
EXP --> DB
APPROVE --> DB
HELP["helpers.py"] --> DB
```

**Diagram sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [export.py](file://asinRanking/src/asin_ranking/export.py)
- [approval.py](file://asinRanking/src/asin_ranking/approval.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

**Section sources**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)

## Performance Considerations
- Journal Mode WAL: Improves concurrent read/write throughput and reduces writer stalls.
- Indexes:
  - Unique indexes prevent duplicates and speed up lookups
  - Lookup indexes on foreign keys and composite keys optimize joins and filters
- Transactions:
  - Batch inserts and updates grouped in transactions reduce overhead
  - Atomic activation and seeding avoid inconsistent states
- Data types:
  - Numeric aggregations stored as REAL/INTEGER to support efficient computations
- I/O:
  - Streaming CSV rows minimizes memory footprint
  - Raw JSON storage preserves fidelity while enabling later normalization

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Database not initialized:
  - Use the initialization command to create the DB and apply migrations
- Migration errors:
  - Verify schema version and ensure WAL mode is active
- Foreign key violations:
  - Confirm referential constraints; cascade deletes are enabled for child tables
- Slow queries:
  - Ensure appropriate indexes exist; review join conditions and filters
- Concurrent access contention:
  - WAL mode is enabled; avoid long-running write transactions
- Dataset import failures:
  - Validate CSV path, required fields, and column mapping
- Reference set activation failures:
  - Confirm marketplace/type uniqueness and existence of the target set

**Section sources**
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [reference.py](file://asinRanking/src/asin_ranking/reference.py)

## Conclusion
The SQLite-based system provides a robust foundation for managing reference sets, datasets, and scoring workflows. Its design emphasizes data integrity, concurrency-friendly WAL mode, and explicit migrations. Operators can initialize the database, seed reference metadata, import datasets, run scoring, and export results using the CLI. Proper indexing and transactional updates ensure reliable operations at scale.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Backup Strategies
- Copy the SQLite database file while the application is idle or stopped to ensure consistency
- For continuous availability, leverage WAL mode and snapshot tools compatible with SQLite
- Retain multiple backups with timestamps and checksums for rollback verification

[No sources needed since this section provides general guidance]

### Maintenance Tasks
- Periodically vacuum and analyze the database to maintain performance
- Monitor WAL file growth and checkpoint as needed
- Review and prune old datasets and scoring runs to control storage

[No sources needed since this section provides general guidance]

### Example Workflows
- Initialize database and prepare directories
- Seed reference sets from a workbook and activate the desired version
- Import a Keepa dataset, validate the import report, and normalize rows
- Run scoring and export results for analysis

[No sources needed since this section provides general guidance]