# Workbook Caching

<cite>
**Referenced Files in This Document**
- [workbook_cache.py](file://pcmEngine/src/pcm_engine/services/workbook_cache.py)
- [routes_workbooks.py](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py)
- [workbook.py](file://pcmEngine/src/pcm_engine/schemas/workbook.py)
- [workbook_parser.py](file://pcmEngine/src/pcm_engine/services/workbook_parser.py)
- [config.py](file://pcmEngine/src/pcm_engine/config.py)
- [xlsx_exporter.py](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py)
- [metadata_builder.py](file://pcmEngine/src/pcm_engine/services/metadata_builder.py)
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)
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
This document explains the workbook caching mechanism and memory management system used by the PCM Engine. It covers how parsed workbooks are stored in memory, how cache keys are generated, how entries expire and are evicted, and how the system integrates with workbook parsing and export flows. It also provides guidance on performance tuning, scaling, and operational best practices.

## Project Structure
The workbook caching system spans several modules:
- API routes handle workbook upload and parsing requests and integrate with the cache.
- The cache service stores parsed workbooks in memory with TTL and LRU eviction.
- The workbook parser generates a unique identifier for each workbook and constructs the parsed representation.
- Schemas define the data models used by the cache and APIs.
- Exporters and metadata builders support downstream operations that may reuse cached workbooks.

```mermaid
graph TB
subgraph "API Layer"
R["routes_workbooks.py<br/>Upload & Parse Workbooks"]
end
subgraph "Services"
P["workbook_parser.py<br/>Parse XLSX to ParsedWorkbook"]
C["workbook_cache.py<br/>In-memory TTL + LRU Cache"]
M["metadata_builder.py<br/>Numeric Metadata"]
end
subgraph "Models"
S["workbook.py<br/>ParsedWorkbook, ColumnMetadata"]
end
subgraph "Export"
E["xlsx_exporter.py<br/>Portfolio Export"]
end
subgraph "Config"
CFG["config.py<br/>Settings: TTL, Max Entries"]
end
R --> P
P --> S
P --> C
R --> C
C --> S
P --> M
E --> S
CFG --> C
```

**Diagram sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:19-87](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L87)
- [workbook.py:68-87](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L68-L87)
- [metadata_builder.py:42-79](file://pcmEngine/src/pcm_engine/services/metadata_builder.py#L42-L79)
- [xlsx_exporter.py:396-414](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L414)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)

**Section sources**
- [routes_workbooks.py:1-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L1-L94)
- [workbook_cache.py:19-87](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L87)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook.py:68-87](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L68-L87)
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)

## Core Components
- In-memory cache with TTL and LRU eviction:
  - Stores ParsedWorkbook instances keyed by workbook_id.
  - Enforces time-based expiration and maximum entry limits.
  - Thread-safe via a lock.
- Workbook parser:
  - Generates a UUID for each workbook during parsing.
  - Produces ParsedWorkbook with normalized product and brand data, numeric metadata, and option fields.
- API routes:
  - Accept uploaded XLSX files, parse them, and store the result in the cache.
  - Expose inspection and parsing endpoints.

Key responsibilities:
- Cache lifecycle: creation, insertion, retrieval, expiration, and eviction.
- ID generation: deterministic per workbook via UUID.
- Memory footprint: proportional to number of cached workbooks and their content sizes.

**Section sources**
- [workbook_cache.py:19-87](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L87)
- [workbook_parser.py:316-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L316-L331)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)

## Architecture Overview
The cache sits between the workbook parser and API consumers. After a workbook is parsed, it is inserted into the cache using its workbook_id. Subsequent requests can retrieve the cached ParsedWorkbook if it is still fresh and within the configured limits.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "routes_workbooks.py"
participant Parser as "workbook_parser.py"
participant Cache as "workbook_cache.py"
participant Model as "workbook.py"
Client->>API : POST "/workbooks/parse" (XLSX file)
API->>Parser : parse_workbook_from_xlsx_bytes(filename, bytes)
Parser->>Parser : generate workbook_id (UUID)
Parser-->>API : ParsedWorkbook
API->>Cache : put(ParsedWorkbook)
API-->>Client : ParseWorkbookResponse (includes workbook_id)
```

**Diagram sources**
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [workbook_cache.py:33-41](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L41)
- [workbook.py:68-75](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L68-L75)

## Detailed Component Analysis

### Cache Implementation
The cache is a thread-safe dictionary keyed by workbook_id. Each entry tracks creation and last-access timestamps. It enforces:
- TTL-based expiration: entries older than TTL seconds are removed.
- LRU-based eviction: when exceeding max_entries, least recently accessed entries are dropped.

```mermaid
classDiagram
class WorkbookCache {
+int ttl_seconds
+int max_entries
-RLock _lock
-dict~str, _CacheEntry~ _entries
+put(workbook) void
+get(workbook_id) ParsedWorkbook|None
+cached_workbooks_count() int
-_expire_locked() void
-_evict_if_needed_locked() void
}
class _CacheEntry {
+ParsedWorkbook workbook
+float created_at
+float last_access_at
}
class ParsedWorkbook {
+string workbook_id
+string filename
+RankedProduct[] products
+BrandAnalysisRow[] brands
+ColumnMetadata[] numeric_columns
+dict~str, str[]~ option_fields
+str[] warnings
}
WorkbookCache --> _CacheEntry : "stores"
_CacheEntry --> ParsedWorkbook : "wraps"
```

**Diagram sources**
- [workbook_cache.py:12-87](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L12-L87)
- [workbook.py:68-75](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L68-L75)

Key behaviors:
- Insertion updates created_at and last_access_at.
- Retrieval updates last_access_at and checks TTL; expired entries are removed.
- Count computation triggers expiration before returning the size.
- Eviction sorts by last_access_at ascending and removes until under capacity.

Operational implications:
- Concurrency-safe reads/writes via lock.
- Predictable memory growth bounded by max_entries.
- Automatic cleanup of stale entries.

**Section sources**
- [workbook_cache.py:19-87](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L87)

### ID Generation and Storage Strategy
- ID generation: Each workbook receives a UUID during parsing. The UUID becomes the cache key and is included in the ParseWorkbookResponse.
- Storage: ParsedWorkbook instances are stored in a dictionary keyed by workbook_id.
- Retrieval pattern: Clients use workbook_id to fetch cached data after initial parsing.

```mermaid
flowchart TD
Start(["Parse Request"]) --> Detect["Detect Sheets"]
Detect --> Header["Find Headers"]
Header --> Build["Build Products & Brands"]
Build --> Meta["Compute Numeric Metadata"]
Meta --> GenID["Generate UUID (workbook_id)"]
GenID --> Store["Store in Cache (key=workbook_id)"]
Store --> Respond["Return ParseWorkbookResponse"]
```

**Diagram sources**
- [workbook_parser.py:151-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L151-L331)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)
- [workbook_cache.py:33-41](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L41)

**Section sources**
- [workbook_parser.py:316-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L316-L331)
- [routes_workbooks.py:80-86](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L80-L86)

### Retrieval Patterns and API Integration
- After parsing, clients receive workbook_id and can reuse it for subsequent operations.
- The cache supports count queries to monitor occupancy and implicitly prunes expired entries.
- Export flows and other downstream processors can access cached workbooks by workbook_id if needed.

```mermaid
sequenceDiagram
participant API as "routes_workbooks.py"
participant Cache as "workbook_cache.py"
participant Model as "workbook.py"
API->>Cache : get(workbook_id)
alt Found and not expired
Cache-->>API : ParsedWorkbook
API-->>API : Update last_access_at
else Not found or expired
Cache-->>API : None
end
```

**Diagram sources**
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)
- [workbook_cache.py:43-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L43-L54)

**Section sources**
- [workbook_cache.py:43-54](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L43-L54)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)

### Cache Invalidation Policies
- TTL-based invalidation: Entries older than cache_ttl_seconds are removed upon access or count queries.
- LRU-based eviction: When exceeding cache_max_entries, the oldest last_access_at entries are evicted.
- Manual removal: Explicit pop on expiration ensures memory release.

Policy enforcement:
- _expire_locked iterates entries and removes those past TTL.
- _evict_if_needed_locked prunes excess entries by sorting by last_access_at.

**Section sources**
- [workbook_cache.py:61-82](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L61-L82)
- [config.py:15-16](file://pcmEngine/src/pcm_engine/config.py#L15-L16)

### Memory Optimization Techniques
- In-memory cache only: No disk persistence; memory pressure reduces cache size automatically.
- Minimal metadata in cache: ParsedWorkbook includes products, brands, numeric metadata, and option fields—keep max_entries low to bound memory.
- Thread safety: Single lock serializes modifications; keep critical sections small.
- Numeric metadata builder: Efficient statistics computation avoids redundant passes.

**Section sources**
- [workbook_cache.py:19-32](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L32)
- [metadata_builder.py:42-79](file://pcmEngine/src/pcm_engine/services/metadata_builder.py#L42-L79)

### Examples of Cache Operations
- Put operation: Insert a ParsedWorkbook into the cache using its workbook_id.
- Get operation: Retrieve a ParsedWorkbook by workbook_id; updates last_access_at if found and not expired.
- Count operation: Returns current number of live entries after pruning expired ones.

Usage context:
- After successful parse, the API route inserts the result into the cache and returns workbook_id.
- Downstream operations can check cache occupancy via cached_workbooks_count.

**Section sources**
- [routes_workbooks.py:80-86](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L80-L86)
- [workbook_cache.py:33-59](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L33-L59)

### Scaling Considerations
- Horizontal scaling: Each process maintains its own in-memory cache; coordinate cache keys across instances if sharing is required.
- Vertical scaling: Increase cache_max_entries and tune cache_ttl_seconds based on workload characteristics.
- File size limits: The API enforces maximum file size to avoid oversized parsing and caching overhead.
- Export performance: Exporter writes in-memory XLSX; ensure sufficient RAM for large portfolios.

**Section sources**
- [config.py:17-18](file://pcmEngine/src/pcm_engine/config.py#L17-L18)
- [xlsx_exporter.py:396-414](file://pcmEngine/src/pcm_engine/services/xlsx_exporter.py#L396-L414)

## Dependency Analysis
The cache depends on:
- ParsedWorkbook schema for data shape.
- Settings for TTL and max_entries.
- Threading primitives for concurrency.

The parser produces ParsedWorkbook and sets workbook_id; the API routes insert into the cache.

```mermaid
graph LR
CFG["config.py"] --> WC["workbook_cache.py"]
SC["workbook.py"] --> WC
SC --> WP["workbook_parser.py"]
WP --> WC
RW["routes_workbooks.py"] --> WC
RW --> WP
```

**Diagram sources**
- [config.py:9-25](file://pcmEngine/src/pcm_engine/config.py#L9-L25)
- [workbook_cache.py:19-32](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L32)
- [workbook.py:68-75](file://pcmEngine/src/pcm_engine/schemas/workbook.py#L68-L75)
- [workbook_parser.py:316-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L316-L331)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)

**Section sources**
- [workbook_cache.py:19-32](file://pcmEngine/src/pcm_engine/services/workbook_cache.py#L19-L32)
- [workbook_parser.py:316-331](file://pcmEngine/src/pcm_engine/services/workbook_parser.py#L316-L331)
- [routes_workbooks.py:65-94](file://pcmEngine/src/pcm_engine/api/routes_workbooks.py#L65-L94)

## Performance Considerations
- Cache hit ratio: High when clients reuse workbook_id frequently; design workflows to minimize re-parsing.
- TTL tuning: Lower TTL reduces staleness but increases re-parse frequency; higher TTL improves hit rate but risks serving outdated data.
- Max entries: Larger capacity reduces eviction churn but increases memory usage; balance against available RAM.
- Parsing cost: Expensive operations occur during initial parse; leverage cache to amortize cost across multiple requests.
- Export throughput: Exporter writes in-memory; large portfolios may require more memory and CPU.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Stale data: Verify TTL settings and ensure clients refresh when necessary.
- Out of memory: Reduce cache_max_entries or increase TTL to decrease churn; consider horizontal scaling.
- Lock contention: Keep critical sections small; avoid long-running operations inside cache lock.
- Missing workbook_id: Ensure the parse endpoint was called and the returned workbook_id is used for retrieval.

Validation references:
- Tests exercise parse and cache behavior to confirm expected outcomes.

**Section sources**
- [test_api_workbooks.py](file://pcmEngine/tests/test_api_workbooks.py)

## Conclusion
The workbook caching system provides a lightweight, thread-safe, in-memory cache with TTL and LRU eviction. It integrates tightly with workbook parsing and the API, enabling efficient reuse of parsed workbooks. Proper tuning of TTL and max_entries balances performance and memory usage, while horizontal scaling and file size limits support robust operations.