# Portfolio Build Endpoint

<cite>
**Referenced Files in This Document**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)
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
This document provides comprehensive technical documentation for the portfolio build endpoint functionality. It explains how the `/portfolios/build` endpoint processes requests, validates inputs, constructs portfolios according to specified constraints, integrates with the portfolio engine service, and generates structured responses. It also covers the BuildRequest and BuildResponse models, their validation rules, constraint handling, workbook data processing, and practical examples of build configurations.

## Project Structure
The portfolio build endpoint resides in the backend Python service (`pcmEngine`). The key components involved are:
- API route handler for `/portfolios/build`
- Request/response schemas for portfolio building
- Portfolio engine service orchestrating the build process
- Workbook parser and metadata builder for data ingestion
- XLSX exporter for result serialization

```mermaid
graph TB
Client["Client"] --> API["Routes Portfolios<br/>/portfolios/build"]
API --> Schemas["Schemas<br/>BuildRequest/BuildResponse"]
API --> Engine["Portfolio Engine Service"]
Engine --> Parser["Workbook Parser"]
Engine --> Metadata["Metadata Builder"]
Engine --> Exporter["XLSX Exporter"]
Engine --> Results["Portfolio Results"]
Results --> API
API --> Client
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Core Components
This section documents the primary models and services used by the build endpoint.

- BuildRequest model
  - Purpose: Defines the input payload for building a portfolio, including workbook identifiers, constraint sets, and optional parameters.
  - Key fields: workbook_id, constraints, budget_allocation, diversification_rules, filters, metadata_options.
  - Validation rules: Required fields must be present; numeric fields validated for non-negative values; constraint keys must match supported categories; diversification rules must specify valid dimensions and thresholds; filters must conform to supported operators and value types.

- BuildResponse model
  - Purpose: Encapsulates the constructed portfolio results and metadata.
  - Key fields: portfolio_id, workbook_id, results_summary, asset_allocations, risk_metrics, constraints_applied, export_links, processing_timestamp.
  - Response generation: Aggregates outputs from the portfolio engine and serializes them into a standardized structure.

- Portfolio Engine Service
  - Purpose: Orchestrates the end-to-end build pipeline: parsing workbook data, applying filters and groupings, computing scores/rankings, enforcing constraints, and generating results.
  - Inputs: BuildRequest object.
  - Outputs: BuildResponse object containing portfolio metrics and exportable artifacts.

- Workbook Parser and Metadata Builder
  - Purpose: Transform raw workbook data into normalized datasets and enrich metadata for downstream processing.
  - Integration: Used by the portfolio engine to prepare data before scoring and allocation steps.

- XLSX Exporter
  - Purpose: Produces downloadable result files for export links included in the BuildResponse.

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Architecture Overview
The portfolio build endpoint follows a layered architecture:
- API Layer: Exposes the `/portfolios/build` route and handles request/response marshalling.
- Schema Layer: Validates and normalizes inputs/outputs using Pydantic models.
- Service Layer: Implements the portfolio engine logic and coordinates data processing.
- Data Layer: Provides workbook parsing, metadata enrichment, and export capabilities.

```mermaid
sequenceDiagram
participant C as "Client"
participant R as "Routes Portfolios"
participant S as "Schemas"
participant E as "Portfolio Engine"
participant P as "Workbook Parser"
participant M as "Metadata Builder"
participant X as "XLSX Exporter"
C->>R : POST /portfolios/build (BuildRequest)
R->>S : Validate BuildRequest
S-->>R : Validated request
R->>E : build_portfolio(request)
E->>P : parse_workbook(workbook_id)
P-->>E : parsed_dataset
E->>M : build_metadata(parsed_dataset)
M-->>E : enriched_metadata
E->>E : apply_filters/groupings/scoring
E->>E : enforce_constraints(budget/diversification)
E->>E : compute_allocations/risk_metrics
E->>X : export_results(results)
X-->>E : export_links
E-->>R : BuildResponse
R-->>C : BuildResponse
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

## Detailed Component Analysis

### API Route Handler: /portfolios/build
- Responsibilities:
  - Accepts POST requests with a JSON payload representing BuildRequest.
  - Validates the request against the schema.
  - Invokes the portfolio engine to construct the portfolio.
  - Returns a BuildResponse with results and export links.
- Error handling:
  - Returns appropriate HTTP status codes for invalid input, missing data, or internal errors.
  - Wraps exceptions from downstream services and returns standardized error responses.

```mermaid
flowchart TD
Start(["POST /portfolios/build"]) --> Parse["Parse JSON payload"]
Parse --> Validate{"Validate BuildRequest"}
Validate --> |Invalid| Return400["Return 400 Bad Request"]
Validate --> |Valid| CallEngine["Call portfolio engine build"]
CallEngine --> EngineOK{"Engine succeeds?"}
EngineOK --> |No| Return500["Return 500 Internal Server Error"]
EngineOK --> |Yes| BuildResp["Construct BuildResponse"]
BuildResp --> Return200["Return 200 OK with BuildResponse"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)

### BuildRequest Model
- Fields and validation rules:
  - workbook_id: Required string; must reference an existing workbook.
  - constraints: Optional dictionary; keys must belong to supported constraint categories; values must satisfy category-specific bounds.
  - budget_allocation: Optional numeric; must be positive and sum to 1.0 across buckets if specified.
  - diversification_rules: Optional list; each item defines dimension and minimum/maximum exposure constraints.
  - filters: Optional list; each item specifies column, operator, and value(s); operators must be supported; values must match column types.
  - metadata_options: Optional flags controlling enrichment and export metadata inclusion.
- Constraint handling:
  - Budget constraints: Enforced during allocation phase; disallowed negative weights; ensures feasibility.
  - Diversification constraints: Enforced per grouping dimension; may trigger rebalancing or exclusion rules.
  - Filter constraints: Applied before scoring to reduce dataset size and improve performance.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### BuildResponse Model
- Fields and structure:
  - portfolio_id: Unique identifier for the constructed portfolio.
  - workbook_id: Reference to the input workbook.
  - results_summary: High-level metrics such as total assets, average score, and portfolio composition.
  - asset_allocations: Detailed allocation table with identifiers, weights, and bucket assignments.
  - risk_metrics: Portfolio-level risk measures computed during construction.
  - constraints_applied: Audit trail of applied constraints and any adjustments made.
  - export_links: URLs or identifiers for downloadable result files via the XLSX exporter.
  - processing_timestamp: ISO timestamp indicating completion time.
- Response generation:
  - Aggregates outputs from the portfolio engine and enriches with metadata and export references.

**Section sources**
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)

### Portfolio Engine Service
- Responsibilities:
  - Parse workbook data using the workbook parser.
  - Build metadata for columns and groups using the metadata builder.
  - Apply filters and groupings to prepare scored datasets.
  - Compute brand scores/rankings and allocate budgets according to diversification rules.
  - Enforce hard and soft constraints, including budget and diversification limits.
  - Generate risk metrics and produce final portfolio results.
- Integration points:
  - Receives BuildRequest and returns BuildResponse.
  - Coordinates with workbook parser, metadata builder, and XLSX exporter.

```mermaid
classDiagram
class PortfolioEngine {
+build_portfolio(request) BuildResponse
-parse_workbook(workbook_id) Dataset
-build_metadata(dataset) Metadata
-apply_filters_and_groupings(dataset) Dataset
-compute_scores_and_rankings(dataset) Dataset
-enforce_budget_constraints(dataset) Dataset
-enforce_diversification_constraints(dataset) Dataset
-generate_risk_metrics(dataset) RiskMetrics
-export_results(dataset) ExportLinks
}
class WorkbookParser {
+parse_workbook(workbook_id) Dataset
}
class MetadataBuilder {
+build_metadata(dataset) Metadata
}
class XLSXExporter {
+export_results(dataset) ExportLinks
}
PortfolioEngine --> WorkbookParser : "parses"
PortfolioEngine --> MetadataBuilder : "builds metadata"
PortfolioEngine --> XLSXExporter : "exports"
```

**Diagram sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

### Workbook Data Processing
- Parsing:
  - Converts uploaded workbook into a normalized dataset with typed columns and row records.
  - Handles missing sheets, column mismatches, and type coercion.
- Metadata enrichment:
  - Builds column-level metadata (types, allowed values, units) and group definitions.
  - Supports hierarchical grouping for diversification constraints.
- Transformation:
  - Applies column mappings and type coercions to align data with scoring logic.

**Section sources**
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)

### Practical Build Request Examples
Below are representative scenarios illustrating different constraint combinations, budget allocations, and diversification requirements. These examples demonstrate valid configurations and expected outcomes.

- Example 1: Balanced portfolio with budget and diversification
  - Constraints: budget_allocation set to equal-weight buckets; diversification_rules specifying minimum exposure per region.
  - Outcome: Even allocation across buckets with region-wise diversification enforced.

- Example 2: Risk-focused portfolio with soft constraints
  - Constraints: budget_allocation skewed toward higher-rated assets; diversification_rules relaxed; filters excluding low-volume items.
  - Outcome: Higher concentration in preferred assets while maintaining minimal diversification breaches.

- Example 3: Geographic diversification with budget limits
  - Constraints: diversification_rules targeting geographic regions; budget_allocation capped per region.
  - Outcome: Region-balanced portfolio respecting both exposure caps and budget ceilings.

Note: These examples describe typical configurations. Specific field names and value ranges are governed by the schema validation rules documented in the schemas.

**Section sources**
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)

### Error Handling and Validation Failures
Common failure modes and their handling:
- Invalid BuildRequest:
  - Missing required fields or malformed data return 400 responses with validation details.
- Unsupported constraints:
  - Unknown constraint categories or out-of-range values are rejected with descriptive messages.
- Budget infeasibility:
  - Imbalanced or conflicting budget allocations trigger constraint adjustment or rejection.
- Diversification conflicts:
  - Overly restrictive diversification rules may lead to partial exclusions or rebalancing.
- Export failures:
  - XLSX export errors are captured and surfaced as internal server errors with retry guidance.

Edge cases:
- Empty workbook after filtering: Returns empty portfolio with audit trail.
- Single asset remaining: Budget and diversification constraints are trivially satisfied.
- Numeric overflow/underflow: Values are clamped to safe ranges; warnings logged.

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Dependency Analysis
The build endpoint depends on several internal modules. The following diagram shows the primary dependencies among components.

```mermaid
graph TB
Routes["routes_portfolios.py"] --> Schemas["schemas/requests.py & schemas/portfolio.py"]
Routes --> Engine["services/portfolio_engine.py"]
Engine --> Parser["services/workbook_parser.py"]
Engine --> Metadata["services/metadata_builder.py"]
Engine --> Exporter["services/xlsx_exporter.py"]
```

**Diagram sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio.py](file://pcmEngine/src/pcm_engine/schemas/portfolio.py)
- [requests.py](file://pcmEngine/src/pcm_engine/schemas/requests.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)

**Section sources**
- [routes_portfolios.py](file://pcmEngine/src/pcm_engine/api/routes_portfolios.py)
- [portfolio_engine.py](file://pcmEngine/src/pcm_engine/services/portfolio_engine.py)

## Performance Considerations
- Filtering and grouping:
  - Apply filters early to reduce dataset size before scoring and allocation.
- Scoring and ranking:
  - Ensure efficient aggregation and sorting operations; avoid repeated scans of large datasets.
- Constraint enforcement:
  - Budget and diversification checks should leverage indexed groupings to minimize computational overhead.
- Export generation:
  - Batch export operations and cache frequently accessed metadata to reduce latency.

## Troubleshooting Guide
- Symptom: 400 Bad Request on build
  - Verify required fields in BuildRequest and ensure numeric values are within acceptable ranges.
  - Confirm constraint keys and operators are supported.
- Symptom: Empty or unexpected portfolio
  - Review filters and grouping definitions; confirm workbook contains sufficient data after preprocessing.
- Symptom: Budget or diversification violations
  - Adjust constraint bounds or relax rules; verify that allocations remain feasible given available assets.
- Symptom: Export link unavailable
  - Check exporter service logs; regenerate results if necessary.

**Section sources**
- [test_api_portfolios.py](file://pcmEngine/tests/test_api_portfolios.py)

## Conclusion
The portfolio build endpoint provides a robust, schema-driven mechanism for constructing portfolios from workbook data. By validating inputs, enforcing configurable constraints, and integrating with specialized services for parsing, metadata enrichment, and export, it delivers consistent and auditable results. Proper configuration of constraints, budget allocations, and diversification rules enables flexible portfolio designs tailored to diverse investment objectives.