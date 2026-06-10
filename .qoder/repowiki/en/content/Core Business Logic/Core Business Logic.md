# Core Business Logic

<cite>
**Referenced Files in This Document**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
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
This document focuses on the core business logic powering the scoring system, including multi-factor ASIN scoring, portfolio construction optimization, and data transformation pipelines. It explains brand scoring algorithms, filtering mechanisms, and ranking systems, with an emphasis on mathematical models, constraint satisfaction, and performance optimization. Practical examples and integration patterns are included to support both beginners and advanced developers.

## Project Structure
The scoring system spans two primary domains:
- PCM Engine (Python): Core data processing, filtering, ranking, brand scoring, and portfolio engine services.
- ASIN Ranking (Python): Scoring pipeline, ingestion, database utilities, and helpers.
- API Layer: Exposes portfolio building and workbook-related endpoints.

```mermaid
graph TB
subgraph "PCM Engine"
CORE["Core Modules<br/>brand_scoring.py<br/>ranking.py<br/>filtering.py"]
SERVICES["Services<br/>portfolio_engine.py<br/>workbook_parser.py<br/>xlsx_exporter.py"]
SCHEMAS["Schemas<br/>filters.py<br/>portfolio.py<br/>requests.py<br/>workbook.py"]
API["API Routes<br/>routes_portfolios.py"]
end
subgraph "ASIN Ranking"
ASIN_CORE["Scoring Pipeline<br/>scoring.py"]
ASIN_UTIL["Utilities<br/>ingest.py<br/>db.py<br/>helpers.py"]
end
CLIENT["Client/UI"] --> API
API --> CORE
CORE --> SERVICES
SERVICES --> SCHEMAS
ASIN_CORE --> ASIN_UTIL
```

**Diagram sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

## Core Components
- Multi-factor ASIN scoring: Aggregates weighted metrics from ingestion and reference datasets to compute per-ASIN scores.
- Brand scoring: Computes brand-level aggregates and applies normalization and thresholds.
- Filtering: Applies configurable filters to reduce candidate sets while preserving constraints.
- Ranking: Produces ordered lists of items based on score and category-specific rules.
- Portfolio engine: Constructs optimized portfolios subject to constraints and objectives.
- Data transformation: Parses workbooks, coerces types, maps columns, and prepares datasets for scoring.

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)

## Architecture Overview
The system orchestrates data ingestion, transformation, scoring, filtering, ranking, and portfolio construction through modular components. The API layer exposes endpoints to trigger portfolio builds and workbook operations.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_portfolios.py"
participant Engine as "portfolio_engine.py"
participant Core as "brand_scoring.py/ranking.py/filtering.py"
participant Transform as "workbook_parser.py"
participant Export as "xlsx_exporter.py"
Client->>API : "POST /portfolios/build"
API->>Engine : "build_portfolio(request)"
Engine->>Transform : "parse(workbook)"
Transform-->>Engine : "parsed_dataset"
Engine->>Core : "apply_filters(parsed_dataset)"
Core-->>Engine : "filtered_dataset"
Engine->>Core : "compute_brand_scores(filtered_dataset)"
Core-->>Engine : "brand_scores"
Engine->>Core : "rank_items(brand_scores)"
Core-->>Engine : "ranked_items"
Engine-->>API : "portfolio_result"
API-->>Client : "portfolio_response"
note over Engine,Export : "Optional export via exporter"
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### Multi-factor ASIN Scoring
The ASIN scoring pipeline aggregates multiple signals from ingestion and reference datasets. It computes weighted contributions per factor, normalizes scores, and applies thresholds to produce final scores.

Key steps:
- Load ingestion and reference datasets.
- Align identifiers and merge features.
- Compute factor scores and apply weights.
- Normalize and cap extreme values.
- Apply domain-specific thresholds.

```mermaid
flowchart TD
Start(["Start"]) --> Load["Load ingestion and reference datasets"]
Load --> Merge["Merge on ASIN/identifier"]
Merge --> Factors["Compute factor scores"]
Factors --> Weights["Apply factor weights"]
Weights --> Normalize["Normalize scores"]
Normalize --> Thresholds["Apply thresholds"]
Thresholds --> Output(["Final ASIN scores"])
```

**Diagram sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

**Section sources**
- [scoring.py](file://asinRanking/src/asin_ranking/scoring.py)
- [ingest.py](file://asinRanking/src/asin_ranking/ingest.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [helpers.py](file://asinRanking/src/asin_ranking/helpers.py)

### Brand Scoring Algorithms
Brand scoring aggregates per-ASIN metrics into brand-level summaries. Normalization ensures fair comparison across brands, and thresholds enforce quality gates.

Highlights:
- Aggregation functions (sum, mean, count) applied per brand.
- Normalization via z-score or min-max scaling.
- Threshold checks for minimum volume and quality indicators.
- Optional category-specific adjustments.

```mermaid
flowchart TD
A["Per-ASIN metrics"] --> B["Group by brand"]
B --> C["Aggregate metrics"]
C --> D["Normalize scores"]
D --> E{"Pass thresholds?"}
E --> |Yes| F["Brand score retained"]
E --> |No| G["Brand excluded"]
```

**Diagram sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

**Section sources**
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)

### Filtering Mechanisms
Filtering reduces candidate sets by applying configurable constraints such as price ranges, rating thresholds, and categorical exclusions. Constraints are validated against dataset schemas and enforced consistently.

```mermaid
flowchart TD
In(["Input dataset"]) --> Schema["Validate against filters schema"]
Schema --> Apply["Apply each filter rule"]
Apply --> Out(["Filtered dataset"])
```

**Diagram sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

**Section sources**
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)

### Ranking Systems
Ranking produces ordered item lists using brand scores and category-specific rules. It supports tie-breaking and optional top-N selection.

```mermaid
flowchart TD
S(["Scored items"]) --> Sort["Sort by score descending"]
Sort --> Tie["Resolve ties by secondary criteria"]
Tie --> TopN["Select top-N if configured"]
TopN --> R(["Ranked list"])
```

**Diagram sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

### Portfolio Construction Optimization
Portfolio construction optimizes allocations under constraints such as budget limits, category caps, and diversification requirements. The engine balances objective functions (e.g., total score) with constraints to produce feasible solutions.

```mermaid
flowchart TD
P0(["Candidate items"]) --> P1["Filter candidates"]
P1 --> P2["Score items"]
P2 --> P3["Define constraints"]
P3 --> P4["Optimize allocation"]
P4 --> P5(["Optimized portfolio"])
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Data Transformation Pipelines
Transformation pipelines parse workbooks, coerce types, map columns, and prepare datasets for downstream scoring and ranking.

```mermaid
flowchart TD
W["Workbook input"] --> Parse["Parse workbook"]
Parse --> Coerce["Coerce types"]
Coerce --> Map["Map columns"]
Map --> Clean["Clean and validate"]
Clean --> Ready(["Prepared dataset"])
```

**Diagram sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)

## Dependency Analysis
The core modules depend on schemas for validation and on services for transformation and export. The portfolio engine integrates filtering, scoring, and ranking to produce optimized portfolios.

```mermaid
graph LR
FS["filters.py"] --> FILT["filtering.py"]
PR["portfolio.py"] --> POR["portfolio_engine.py"]
RS["requests.py"] --> POR
WB["workbook.py"] --> WP["workbook_parser.py"]
POR --> BR["brand_scoring.py"]
POR --> RK["ranking.py"]
POR --> FILT
BR --> RK
```

**Diagram sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [filtering.py](file://pcmEngine/src/pcm_engine/core/filtering.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [brand_scoring.py](file://pcmEngine/src/pcm_engine/core/brand_scoring.py)
- [ranking.py](file://pcmEngine/src/pcm_engine/core/ranking.py)

## Performance Considerations
- Vectorized operations: Prefer vectorized computations for large datasets to minimize loop overhead.
- Indexing and joins: Ensure indexed merges on identifiers to speed up join operations.
- Batch processing: Process workbooks and datasets in batches to control memory usage.
- Early filtering: Apply heavy filters early to reduce dataset sizes.
- Caching: Cache intermediate results (e.g., normalized brand scores) to avoid recomputation.
- Export optimization: Stream large exports to reduce memory footprint.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Schema mismatches: Validate inputs against schemas before processing to catch type errors early.
- Missing identifiers: Ensure consistent identifier formats across ingestion and reference datasets.
- Extreme scores: Investigate outliers and adjust normalization or threshold parameters.
- Constraint violations: Review portfolio constraints and relax thresholds if necessary.
- Export failures: Verify workbook parsing and column mapping prior to export.

**Section sources**
- [filters.py](file://pcmEngine/src/pcm_engine/schemas/filters.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Conclusion
The core business logic integrates multi-factor ASIN scoring, brand-level aggregation, filtering, ranking, and portfolio optimization into a cohesive pipeline. By leveraging schemas for validation, modular services for transformation, and robust optimization routines, the system delivers scalable and maintainable scoring capabilities suitable for production environments.

[No sources needed since this section summarizes without analyzing specific files]