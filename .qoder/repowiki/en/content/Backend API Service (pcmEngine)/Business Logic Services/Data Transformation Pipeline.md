# Data Transformation Pipeline

<cite>
**Referenced Files in This Document**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)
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
This document describes the data transformation pipeline responsible for standardizing and validating input data across the PCM Engine. It focuses on:
- Column mapping: aligning diverse input formats to standardized schemas
- Type coercion: converting raw data into appropriate data types
- Validation rules and error handling
- Data quality assurance measures
- Practical examples and troubleshooting guidance

The pipeline integrates workbook parsing, column alignment, type conversion, validation, filtering, grouping, scoring, and ranking, culminating in exportable results.

## Project Structure
The PCM Engine organizes transformation logic across core modules, services, schemas, and tests. Key areas:
- Core: column mapping, type coercion, filtering, grouping, ranking, brand scoring
- Services: workbook parser, metadata builder, portfolio engine, XLSX exporter
- Schemas: request/response models and enumerations
- Tests: phase-specific validation of transformation steps

```mermaid
graph TB
subgraph "Core"
CM["column_mapping.py"]
TC["type_coercion.py"]
FL["filtering.py"]
GR["grouping.py"]
RK["ranking.py"]
BS["brand_scoring.py"]
end
subgraph "Services"
WP["workbook_parser.py"]
MB["metadata_builder.py"]
PE["portfolio_engine.py"]
EX["xlsx_exporter.py"]
end
subgraph "Schemas"
REQ["requests.py"]
POR["portfolio.py"]
WB["workbook.py"]
ENU["enums.py"]
end
subgraph "Tests"
TCM["test_phase2_column_mapping.py"]
TTC["test_phase2_type_coercion.py"]
TWP["test_phase3_workbook_parser_smoke.py"]
TFL["test_phase4_filtering.py"]
TBS["test_phase5_brand_scoring.py"]
TGR["test_phase5_grouping.py"]
TRK["test_phase5_ranking.py"]
end
WP --> CM
CM --> TC
TC --> FL
FL --> GR
GR --> BS
BS --> RK
BS --> EX
REQ --> WP
POR --> PE
WB --> MB
ENU --> BS
```

**Diagram sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

## Core Components
This section documents the primary transformation modules and their roles.

- Column Mapping
  - Purpose: Align input columns from various formats to standardized schema keys
  - Responsibilities: Normalize headers, resolve aliases, maintain mapping dictionaries
  - Integration: Used by workbook parser and downstream processors

- Type Coercion
  - Purpose: Convert raw values into appropriate Python types (numbers, booleans, dates)
  - Responsibilities: Safe conversion with fallbacks, error logging, null handling
  - Integration: Applied after column mapping and before validation

- Filtering
  - Purpose: Apply inclusion/exclusion rules to rows based on criteria
  - Responsibilities: Boolean logic, range checks, categorical filters

- Grouping
  - Purpose: Aggregate data by specified keys for scoring and ranking
  - Responsibilities: Multi-key grouping, aggregation functions

- Brand Scoring
  - Purpose: Compute scores per brand using normalized metrics
  - Responsibilities: Weighted scoring, normalization, bounds checking

- Ranking
  - Purpose: Order brands by computed scores
  - Responsibilities: Stable sorting, tie resolution, percentile computation

- Workbook Parser
  - Purpose: Load and parse workbook data into internal structures
  - Responsibilities: Sheet discovery, header detection, row iteration

- Metadata Builder
  - Purpose: Construct metadata for workbooks and portfolios
  - Responsibilities: Schema validation, enrichment, provenance tracking

- Portfolio Engine
  - Purpose: Orchestrate transformation pipeline for portfolio-level processing
  - Responsibilities: End-to-end orchestration, error propagation

- XLSX Exporter
  - Purpose: Serialize processed results into Excel format
  - Responsibilities: Formatting, multi-sheet output, data safety

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Architecture Overview
The transformation pipeline follows a staged process: parse workbook → normalize columns → coerce types → validate → filter → group → score → rank → export.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Parser as "WorkbookParser"
participant Mapper as "ColumnMapper"
participant Coercer as "TypeCoercer"
participant Validator as "Validator"
participant Filter as "FilterEngine"
participant Group as "Grouping"
participant Score as "BrandScorer"
participant Rank as "Ranker"
participant Export as "XLSXExporter"
Client->>Parser : "Load workbook"
Parser-->>Client : "Normalized rows"
Client->>Mapper : "Map columns"
Mapper-->>Client : "Standardized schema"
Client->>Coercer : "Coerce types"
Coercer-->>Client : "Typed rows"
Client->>Validator : "Validate rows"
Validator-->>Client : "Validated rows"
Client->>Filter : "Apply filters"
Filter-->>Client : "Filtered rows"
Client->>Group : "Aggregate groups"
Group-->>Client : "Grouped data"
Client->>Score : "Compute scores"
Score-->>Client : "Scores per brand"
Client->>Rank : "Order brands"
Rank-->>Client : "Ranked results"
Client->>Export : "Export to XLSX"
Export-->>Client : "File ready"
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Column Mapping System
The column mapping module standardizes input headers to a canonical schema. It:
- Normalizes headers (case-insensitive, whitespace trimming)
- Resolves aliases to canonical keys
- Maintains a mapping dictionary for verification and transformation
- Provides utilities to transform rows and validate presence of required keys

Common mapping configurations include:
- Product identifiers (SKU, ASIN)
- Brand and category fields
- Metrics (sales, units, price)
- Dates and periods

Validation ensures required columns are present; missing columns trigger structured errors.

**Section sources**
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)

### Type Coercion Mechanisms
The type coercion module converts raw values into appropriate Python types:
- Numeric conversion with safeguards against non-numeric strings
- Boolean detection for "true"/"false", "yes"/"no", integers, etc.
- Date/time parsing with flexible formats
- Null and empty value handling with defaults

Coercion failures are logged and surfaced as validation errors. The module preserves original values for audit trails when conversion is ambiguous.

**Section sources**
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)

### Validation Rules and Error Handling
Validation enforces:
- Required column presence after mapping
- Type correctness after coercion
- Business rule compliance (e.g., numeric ranges, date validity)
- Unique constraints (e.g., unique product identifiers)

Error handling:
- Structured exceptions with context (row index, column name, expected type)
- Aggregated error reporting for batch processing
- Graceful degradation: invalid rows excluded while processing continues

Quality assurance:
- Pre-transformation schema validation via request/response models
- Post-transformation consistency checks (e.g., sum checks for derived metrics)

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [enums.py](file://pcmEngine/src/pcm_engine/schemas/enums.py)

### Data Processing Pipeline
The workbook parser loads sheets, normalizes headers, and yields typed rows. It integrates with:
- Column mapper for schema alignment
- Type coercer for data typing
- Validator for rule enforcement
- Filter engine for row selection
- Grouping for aggregation
- Brand scorer and ranker for ordering
- XLSX exporter for output

```mermaid
flowchart TD
Start(["Workbook Loaded"]) --> Headers["Normalize Headers"]
Headers --> MapCols["Map Columns to Canonical Keys"]
MapCols --> Coerce["Coerce Types"]
Coerce --> Validate["Validate Rows"]
Validate --> Filter["Apply Filters"]
Filter --> Group["Group by Keys"]
Group --> Score["Compute Brand Scores"]
Score --> Rank["Rank Brands"]
Rank --> Export["Export to XLSX"]
Export --> End(["Done"])
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

### Scoring, Grouping, and Ranking
- Grouping aggregates rows by brand/product keys, preparing data for scoring
- Brand scoring computes weighted metrics with normalization and bounds
- Ranking orders brands by score, supporting tie-breaking and percentile calculation

```mermaid
classDiagram
class Grouping {
+group_by(keys) dict
+aggregate(functions) dict
}
class BrandScorer {
+compute_scores(data) dict
+normalize(metric) float
}
class Ranker {
+rank_brands(scores) list
+resolve_ties(data) list
}
Grouping --> BrandScorer : "feeds grouped data"
BrandScorer --> Ranker : "produces scores"
```

**Diagram sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Dependency Analysis
Transformation components depend on each other in a strict order. The following diagram shows key dependencies:

```mermaid
graph LR
WP["workbook_parser.py"] --> CM["column_mapping.py"]
CM --> TC["type_coercion.py"]
TC --> FL["filtering.py"]
FL --> GR["grouping.py"]
GR --> BS["brand_scoring.py"]
BS --> RK["ranking.py"]
BS --> EX["xlsx_exporter.py"]
MB["metadata_builder.py"] --> WP
PE["portfolio_engine.py"] --> WP
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [column_mapping.py](file://pcmEngine/src/pcm_engine/core/column_mapping.py)
- [type_coercion.py](file://pcmEngine/src/pcm_engine/core/type_coercion.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [grouping.py](file://pcmEngine/src/pcm_engine/core/grouping.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Performance Considerations
- Minimize repeated passes over data by combining mapping, coercion, and validation
- Use efficient grouping and aggregation primitives for large datasets
- Batch process rows to reduce overhead
- Cache frequently accessed mappings and metadata
- Limit memory footprint by streaming large workbooks and processing in chunks

## Troubleshooting Guide
Common issues and resolutions:
- Missing or misaligned columns
  - Verify canonical keys match expected schema
  - Confirm header normalization rules (case, spaces)
  - Use mapping diagnostics to identify mismatches

- Type coercion failures
  - Inspect raw values for unexpected formats
  - Review coercion rules and fallbacks
  - Log original values for audit

- Validation errors
  - Check required columns and business rules
  - Review aggregated error reports for patterns
  - Fix data anomalies before reprocessing

- Export inconsistencies
  - Validate final schema before exporting
  - Confirm ranking and grouping keys
  - Test with small samples first

Verification via tests:
- Phase 2: Column mapping and type coercion validations
- Phase 3: Workbook parser smoke tests
- Phase 4: Filtering logic checks
- Phase 5: Scoring, grouping, and ranking validations

**Section sources**
- [test_phase2_column_mapping.py](file://pcmEngine/tests/test_phase2_column_mapping.py)
- [test_phase2_type_coercion.py](file://pcmEngine/tests/test_phase2_type_coercion.py)
- [test_phase3_workbook_parser_smoke.py](file://pcmEngine/tests/test_phase3_workbook_parser_smoke.py)
- [test_phase4_filtering.py](file://pcmEngine/tests/test_phase4_filtering.py)
- [test_phase5_brand_scoring.py](file://pcmEngine/tests/test_phase5_brand_scoring.py)
- [test_phase5_grouping.py](file://pcmEngine/tests/test_phase5_grouping.py)
- [test_phase5_ranking.py](file://pcmEngine/tests/test_phase5_ranking.py)

## Conclusion
The PCM Engine’s data transformation pipeline provides a robust, modular framework for standardizing and validating input data. By separating concerns across column mapping, type coercion, validation, filtering, grouping, scoring, ranking, and export, it ensures high data quality and reproducible results. Adhering to the troubleshooting and performance recommendations will help maintain reliability and scalability across diverse data formats and volumes.