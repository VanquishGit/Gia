# pcmEngine — Definitive Implementation Blueprint

**Date:** 2026-06-06  
**Status:** Pre-implementation specification  
**Depends on:** `scoring_engine.py` output (the "asinRanking workbook"), `PORTFOLIO_CONSTRUCTION_RESEARCH.md`, `SCORING_ENGINE_FINAL_PLAN.md`  
**Consumed by:** GiantsEye (Next.js frontend)

> **⚠️ Alignment Note (v2):** The filter specification has been revised to `PCM_FILTER_SPECIFICATION_v2.md`. Key changes affecting this blueprint:
> - **No re-aggregation** — brand/category metrics are immutable throughout the pipeline (Option A).
> - **Separated concerns** — `PortfolioRequest` replaces `PortfolioFilterConfig`, with `filters`, `portfolio` (grouping/presentation mode), and `construction` as three distinct objects.
> - **Portfolio grouping model** — `portfolio_level` (category/subcategory) defines the universe, `presentation_mode` (brand/asin) defines the output granularity. The `groupMode: 'brand' | 'asin'` referenced in this blueprint maps to `presentation_mode` in the v2 spec.
> - **Canonical field IDs** — column display names are mapped to canonical IDs at ingestion only. All internal references use canonical IDs.
> - **Schema versioning** — all requests and presets carry `schema_version: "1.0"` for forward compatibility.
> - **Split metadata endpoints** — `/filter-metadata` is split into `/filter-metadata/numeric` and `/filter-options/{field_id}` for scalability.
> - Refer to `PCM_FILTER_SPECIFICATION_v2.md` for the authoritative filter contract.

---

## Table of Contents

1. [Evaluation of the Proposed Build Plan](#1-evaluation-of-the-proposed-build-plan)
2. [GiantsEye Integration Assessment](#2-giantseye-integration-assessment)
3. [Revised Architecture](#3-revised-architecture)
4. [Data Contract — Exact Column Mappings](#4-data-contract--exact-column-mappings)
5. [Pydantic Schema Specifications](#5-pydantic-schema-specifications)
6. [Service Layer — Detailed Specifications](#6-service-layer--detailed-specifications)
7. [Core Engine — Mathematical Specifications](#7-core-engine--mathematical-specifications)
8. [API Endpoint Specifications](#8-api-endpoint-specifications)
9. [XLSX Export Specifications](#9-xlsx-export-specifications)
10. [Testing Specifications](#10-testing-specifications)
11. [Implementation Order with Acceptance Criteria](#11-implementation-order-with-acceptance-criteria)
12. [Error Taxonomy](#12-error-taxonomy)
13. [Configuration & Environment](#13-configuration--environment)
14. [Design Decisions Log](#14-design-decisions-log)

---

## 1. Evaluation of the Proposed Build Plan

### 1.1 What's Right

The build plan correctly identifies:

- **Separation of concerns**: pcmEngine as deterministic Python backend, GiantsEye as UI/state owner. This is the correct split — the previous architecture review flagged the risk of reimplementing statistical logic in TypeScript, and this plan avoids that.
- **Validation layering**: Zod in the browser, Pydantic on the server, OpenAPI as contract. This is industry-standard and correct.
- **Deterministic + auditable pipeline**: The emphasis on "every chosen product must be explainable" is the single most important design principle. It forces the engine to be transparent rather than a black box.
- **Diagnostics-first output**: Returning selected + rejected + reasons is essential for trust.
- **File layout**: Clean separation of api/schemas/services/core/tests. The `core/` vs `services/` distinction is correct — core holds pure functions with no I/O, services orchestrate I/O and state.

### 1.2 What Needs Fixing

#### 1.2.1 Missing: The Actual Scoring/Ranking Mathematics

The plan says "configurable composite priority" and "default ranking should start conservative" but doesn't define the math. The Portfolio Construction Research document already specifies a 6-factor brand scoring model (Brand Quality, Consistency, Revenue Potential, Accessibility, Breadth, Risk Profile) with exact formulas. The build plan needs to commit to these formulas or define alternatives — you can't build a "deterministic engine" without specifying what it deterministically computes.

**Fix:** This blueprint defines every formula in Section 7.

#### 1.2.2 Missing: Column Name Mapping

The plan says "Normalize columns into canonical internal names" and "Validate required columns" but doesn't list what those columns are. The scoring engine outputs specific column headers (e.g., `Final Score`, `Composite Score`, `BB Current Price`, `Est. Revenue/mo`, `Monthly Sales`). The pcmEngine must know the exact mapping from Excel column headers → internal field names, and it must handle reasonable variations (the scoring engine might change column names between versions).

**Fix:** Section 4 provides the exhaustive mapping.

#### 1.2.3 Incomplete: Selection Logic Pipeline

The 10-step pipeline is directionally correct but missing critical details:

- **Step 7 "Group by root or sub"**: Group *what* by root or sub? Products into portfolios? The plan conflates two distinct grouping operations: (a) splitting the dataset into portfolio universes by category/subcategory, and (b) selecting within each universe by brand vs ASIN. The Portfolio Construction Research is clear: grouping defines the portfolio universe, selection is always by brand (V1). The plan's `groupMode: 'brand' | 'asin'` implies ASIN-level selection is a V1 feature, but no scoring model is defined for it.
- **Step 9 "Rank eligible candidates using a configurable composite priority"**: Rank *brands* or *ASINs*? Using what composite? The 6-factor model? The plan doesn't say.
- **Step 6 "Apply user parameter ranges separately for ASIN metrics and brand metrics"**: What does "brand metrics" mean here? Filtering brands by their Bayesian brand score? By constituent count? The parameters need to be enumerated.

**Fix:** Section 6 defines the exact pipeline with every step specified.

#### 1.2.4 Overscoped: Preset SQLite Store in pcmEngine

The plan includes preset CRUD endpoints in pcmEngine. But presets are a UI concern — they store the user's filter configuration, which is a GiantsEye state object. Storing presets in pcmEngine creates coupling: the backend must understand the frontend's state shape, and any UI state change requires a backend migration.

**Recommendation:** Keep presets in GiantsEye's own SQLite (or even `localStorage` for V1). pcmEngine should be stateless — it receives a request, computes a result, returns it. No database, no persistence. This makes it far simpler to deploy, test, and version.

If presets must be server-side (for sharing across devices), create a separate thin preset service, or add it to GiantsEye's Next.js API routes. Don't contaminate the analysis engine with CRUD.

**Decision for this blueprint:** Presets are excluded from pcmEngine. The preset endpoints are removed. GiantsEye owns preset persistence.

#### 1.2.5 Missing: Workbook Version Detection

The scoring engine will evolve. Column names, sheets, and formulas will change. pcmEngine needs to detect which version of the scoring engine produced the workbook and adapt. Without this, a user running an updated scoring engine will get cryptic parse errors.

**Fix:** Section 6.1 includes version detection.

#### 1.2.6 Missing: Manual Includes Semantics

The plan says "Apply manual includes, but still flag when an include violates a filter." This is right but needs precise definition:

- Does a manual include *override* filters (the product is included regardless)?
- Or does it merely *bypass exclusions* but still apply parameter filters?
- If an included ASIN's brand is excluded, which wins?

**Decision:** Manual includes override all exclusions and parameter filters. The product is always included. But the diagnostics mark it as `FORCE_INCLUDED` with a list of every filter it would have failed. This gives the user maximum control while maintaining transparency.

#### 1.2.7 API: `/workbooks/inspect` vs `/workbooks/parse` Distinction is Unclear

The plan has both. What's the difference?

- `inspect` should be lightweight: read sheet names, column headers, row counts, detect workbook version. No data parsing. Fast. Used by GiantsEye to populate filter options before the user commits.
- `parse` should be the full parse: read all data, validate types, compute metadata (min/max/mean/std for each numeric column), return the canonical data model. Heavier. Used when the user is ready to build a portfolio.

**Fix:** Section 8 defines both endpoints with exact request/response shapes.

### 1.3 Summary Assessment

| Aspect | Rating | Notes |
|--------|--------|-------|
| Architecture | ✅ Good | Clean separation, correct technology choices |
| API design | ⚠️ Incomplete | Endpoints listed but request/response shapes undefined |
| Data model | ❌ Missing | No column mappings, no internal types specified |
| Selection logic | ⚠️ Vague | Pipeline steps listed but math undefined |
| Testing plan | ✅ Good | Comprehensive coverage areas identified |
| Documentation plan | ✅ Good | Right docs, right granularity |
| Preset scope | ⚠️ Overscoped | Should stay in GiantsEye |
| Output format | ⚠️ Incomplete | Sheet list without column definitions |

**Overall: 60% there.** The bones are right. The flesh — the actual data model, mathematics, and API contracts — is missing. This blueprint provides it.

---

## 2. GiantsEye Integration Assessment

### 2.1 How Well the Plans Fit Together

The GiantsEye UI plan and pcmEngine plan are **compatible at the architectural level** but have **contract mismatches at the data level**. Here's the gap analysis:

#### 2.1.1 ✅ Aligned: Upload → Parse → Filter → Build → Export Flow

Both plans agree on the user flow:
1. User uploads a workbook (GiantsEye handles the file, sends to pcmEngine)
2. pcmEngine parses and returns metadata (columns, categories, brands, etc.)
3. User configures filters in GiantsEye UI
4. GiantsEye sends filter state to pcmEngine's `/portfolios/preview` or `/portfolios/build`
5. pcmEngine returns results; GiantsEye displays them
6. User exports XLSX via pcmEngine's `/portfolios/export`

This flow is clean and correct.

#### 2.1.2 ⚠️ Misaligned: PortfolioFilterState vs PortfolioRequest

GiantsEye's `PortfolioFilterState` includes:
```typescript
groupBy: 'root' | 'sub' | null
groupMode: 'brand' | 'asin' | null
displayMode: 'percentage' | 'raw'
excludeCategories: Set<string>
excludeBrands: Set<string>
// ... parameter filters
```

pcmEngine's request (from the Portfolio Construction Research) needs:
```python
portfolio_level: Literal["category", "subcategory"]
portfolio_filter: list[str] | None  # which categories/subcategories to build
budget_per_portfolio: float
purchase_discount: float
moq: int
max_brands: int
min_brand_product_count: int
max_brand_concentration: float
min_score: float
min_brand_score: float
scoring_weights: dict[str, float]
# ... exclusions
```

**Gaps:**
- GiantsEye has no UI controls for budget, MOQ, discount, max_brands, scoring weights, or concentration limits. These are core pcmEngine parameters that the user must be able to configure.
- `displayMode: 'percentage' | 'raw'` is a UI-only concern — it should never be sent to pcmEngine. The engine always works in raw values; the UI converts for display.
- `groupMode: 'brand' | 'asin'` doesn't exist in the portfolio research. V1 is brand-only. If ASIN mode is added later, it needs its own scoring model (the 6-factor model is brand-level).

**Fix:** GiantsEye needs a "Portfolio Parameters" section in the filter UI with controls for budget, MOQ, discount, max_brands, min_score, etc. The `PortfolioFilterState` should be split into:
- `FilterState` — UI-local state (display mode, which panels are open, etc.)
- `PortfolioRequest` — the payload sent to pcmEngine (exclusions + parameter ranges + portfolio config)

#### 2.1.3 ⚠️ Misaligned: File Handling

GiantsEye's plan sends the raw file to pcmEngine for parsing. But the pcmEngine plan also expects "parse workbook sheets: Ranked Products, Brand Analysis." There's a question of **who holds the parsed data**.

**Recommended flow:**
1. GiantsEye uploads the raw XLSX to `POST /workbooks/parse`
2. pcmEngine parses it, stores it in a session-scoped in-memory cache (keyed by a workbook_id), returns metadata + workbook_id
3. Subsequent requests (`/portfolios/preview`, `/portfolios/build`) reference the workbook_id instead of re-uploading the file
4. pcmEngine has a TTL on cached workbooks (e.g., 1 hour) to avoid memory leaks

This avoids re-parsing on every request and avoids sending megabytes of JSON data back and forth.

#### 2.1.4 ✅ Aligned: Zod ↔ Pydantic Contract via OpenAPI

This is correct. pcmEngine publishes OpenAPI JSON. GiantsEye can either:
- Manually write matching Zod schemas (V1, simple)
- Auto-generate Zod schemas from OpenAPI using `openapi-zod-client` or similar (V2)

The important thing is that pcmEngine's OpenAPI spec is the **single source of truth** for the request/response contract.

#### 2.1.5 ⚠️ Missing from GiantsEye: Results Preview

The GiantsEye plan goes from "configure filters" directly to "export XLSX." There's no in-browser results display. Users need to see the portfolio before downloading it:

- Selected brands with scores
- Portfolio summary metrics (total cost, revenue, brand count)
- Rejected brands with reasons
- Warnings (e.g., "Only 2 brands eligible — consider relaxing filters")

The `/portfolios/preview` endpoint exists in the pcmEngine plan for this purpose. GiantsEye needs a results panel/page to display it.

#### 2.1.6 ⚠️ Missing from GiantsEye: Live Filter Counts

When the user adjusts sliders and exclusions, they need immediate feedback: "247 products / 89 brands match." Without this, filter adjustment is blind trial-and-error.

**Implementation:** GiantsEye should call a lightweight endpoint (or compute client-side from cached data) on every filter change (debounced 300ms) to get match counts.

### 2.2 Recommended GiantsEye Additions

| Addition | Priority | Rationale |
|----------|----------|-----------|
| Portfolio Parameters section (budget, MOQ, weights) | P0 | Without these, the engine uses only defaults — no user control |
| Results preview panel | P0 | Users can't iterate without seeing results |
| Live filter count bar | P1 | Critical for usability |
| Search/typeahead on MultiSelects | P1 | 1,300+ brands need search, not scroll |
| Split PortfolioFilterState from PortfolioRequest | P1 | Clean separation of UI state from API payload |
| Remove `displayMode` from API request | P2 | UI-only concern |
| Remove `groupMode: 'asin'` from V1 | P2 | No scoring model defined for ASIN mode |

---

## 3. Revised Architecture

### 3.1 Directory Layout

```
pcmEngine/
  pyproject.toml
  README.md
  docs/
    api.md                          # Endpoint specs, request/response examples, error shapes
    portfolio-selection.md          # Filtering, ranking, grouping, tie-break rules (mirrors Section 7)
    xlsx-output.md                  # Workbook structure and column definitions
    testing.md                      # How to run unit/integration/smoke tests
  src/
    pcm_engine/
      __init__.py
      main.py                       # FastAPI app factory, CORS, lifespan
      config.py                     # Settings via pydantic-settings (env vars, defaults)

      api/
        __init__.py
        routes_health.py            # GET /api/v1/health
        routes_workbooks.py         # POST /api/v1/workbooks/inspect, POST /api/v1/workbooks/parse
        routes_portfolios.py        # POST /api/v1/portfolios/preview, build, export
        dependencies.py             # Dependency injection (workbook cache, etc.)

      schemas/
        __init__.py
        workbook.py                 # WorkbookInspection, WorkbookMetadata, ColumnMeta, ParsedWorkbook
        filters.py                  # ExclusionFilters, ParameterRange, ParameterFilters
        portfolio_config.py         # PortfolioConfig (budget, MOQ, weights, constraints)
        requests.py                 # InspectRequest, ParseRequest, PreviewRequest, BuildRequest, ExportRequest
        responses.py                # InspectResponse, ParseResponse, PreviewResponse, BuildResponse
        enums.py                    # PortfolioLevel, SelectionMode, DemandClass, ApprovalStatus
        diagnostics.py              # DiagnosticEntry, RejectionReason, SelectionExplanation

      services/
        __init__.py
        workbook_parser.py          # Parse XLSX → internal model, column detection, version detection
        metadata_builder.py         # Compute per-column statistics for UI default generation
        workbook_cache.py           # In-memory TTL cache for parsed workbooks
        portfolio_engine.py         # Orchestrator: filter → group → score → select → explain
        portfolio_exporter.py       # Build XLSX workbook from portfolio results

      core/
        __init__.py
        column_mapping.py           # Canonical column names ↔ Excel header variations
        type_coercion.py            # Safe numeric parsing, percentage handling, boolean detection
        filtering.py                # Hard exclusions, parameter range filters, manual includes
        grouping.py                 # Split dataset into portfolio universes (by category/subcategory)
        brand_scoring.py            # 6-factor brand scoring model (within-universe)
        ranking.py                  # Sort brands by composite score, apply tie-breaks
        diagnostics.py              # Build rejection reasons, selection explanations, warnings

      tests/
        __init__.py
        conftest.py                 # Shared fixtures
        fixtures/
          small_workbook.xlsx        # 50-product fixture modeled on scoring engine output
          golden_workbook.xlsx       # Known-answer fixture with hand-verified winners
          malformed_workbook.xlsx    # Missing columns, wrong types, empty sheets
          brand_only_workbook.xlsx   # Has Brand Analysis but minimal Ranked Products
        unit/
          test_column_mapping.py
          test_type_coercion.py
          test_filtering.py
          test_grouping.py
          test_brand_scoring.py
          test_ranking.py
          test_diagnostics.py
          test_metadata_builder.py
        integration/
          test_workbook_parser.py
          test_portfolio_engine.py
          test_portfolio_exporter.py
        smoke/
          test_api_health.py
          test_api_workbooks.py
          test_api_portfolios.py
```

### 3.2 Key Differences from Original Plan

| Change | Reason |
|--------|--------|
| Removed `routes_presets.py`, `preset_store.py` | Presets belong in GiantsEye, not the analysis engine |
| Added `config.py` | Centralised settings with env var overrides |
| Added `workbook_cache.py` | Avoids re-parsing workbook on every request |
| Added `column_mapping.py` | Critical for robustness — maps Excel headers to internal names |
| Added `type_coercion.py` | Extracted from workbook_parser for testability |
| Added `brand_scoring.py` | The 6-factor model is the core mathematical contribution — deserves its own module |
| Added `enums.py` | Type-safe enumerations shared across schemas |
| Added `diagnostics.py` (schemas) | Structured diagnostic types for the "explainable" requirement |
| Added `dependencies.py` | FastAPI dependency injection for clean route handlers |
| Split `scoring.py` → `brand_scoring.py` + `ranking.py` | Scoring computes values; ranking sorts them. Different concerns |

### 3.3 Dependency Stack

```toml
[project]
name = "pcm-engine"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "fastapi>=0.115",
    "uvicorn[standard]>=0.30",
    "pydantic>=2.7",
    "pydantic-settings>=2.3",
    "openpyxl>=3.1",          # Read input XLSX
    "xlsxwriter>=3.2",        # Write output XLSX (styled)
    "numpy>=1.26",            # Percentile calculations, vectorised ops
    "python-multipart>=0.0.9", # File upload support
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-asyncio>=0.23",
    "httpx>=0.27",            # FastAPI test client
    "ruff>=0.5",              # Linter + formatter
    "mypy>=1.10",
]
```

**Notable exclusion:** No pandas. The scoring engine uses pandas for its heavy lifting, but pcmEngine reads a pre-computed workbook — it doesn't need DataFrame operations. Plain Python dicts + numpy for percentiles is simpler and avoids a heavy dependency. If this proves painful during implementation, pandas can be added, but start without it.

**Notable exclusion:** No scipy. The V1 greedy selector doesn't need it. V2 ILP would add `scipy.optimize.milp`.

---

## 4. Data Contract — Exact Column Mappings

### 4.1 Ranked Products Sheet

The scoring engine writes the "🏆 Ranked Products" sheet. pcmEngine must map these Excel column headers to canonical internal names. The mapping must be case-insensitive and whitespace-tolerant.

```python
# column_mapping.py

RANKED_PRODUCTS_COLUMNS: dict[str, list[str]] = {
    # Canonical name → [primary header, ...alternate headers]

    # Identity
    "rank":                 ["Rank", "#"],
    "asin":                 ["ASIN"],
    "title":                ["Title", "Product Title", "Product Name"],
    "brand":                ["Brand", "Brand Name"],
    "url":                  ["URL", "Product URL", "Amazon URL"],

    # Category
    "root_category":        ["Category", "Root Category", "Main Category"],
    "sub_category":         ["Subcategory", "Sub Category", "Best Sub-Category", "Sub-category"],

    # Scores (0-1 scale)
    "final_score":          ["Final Score", "Score"],
    "composite_score":      ["Composite Score"],
    "demand_score":         ["Demand", "Demand Score"],
    "competition_score":    ["Competition", "Competition Score"],
    "economics_score":      ["Economics", "Economics Score"],
    "listing_score":        ["Listing", "Listing Score"],
    "risk_multiplier":      ["Risk Multiplier", "Risk Mult", "Risk"],

    # Demand raw metrics
    "monthly_sales":        ["Monthly Sales", "Est. Monthly Sales", "Sales/mo"],
    "root_bsr":             ["Root BSR", "BSR", "Sales Rank"],
    "rank_drops_90d":       ["Rank Drops 90d", "Rank Drops (90d)"],

    # Competition raw metrics
    "top_seller_pct":       ["Top Seller %", "Top Seller Pct", "BB Winner %"],
    "winner_count":         ["Winner Count", "# BB Winners", "BB Winners"],
    "flipability":          ["Flipability", "Flip Score"],

    # Economics raw metrics
    "bb_price":             ["BB Current Price", "BB Price", "Buy Box Price", "Price"],
    "bb_price_90d":         ["BB Avg 90d", "BB 90d Avg", "Avg BB Price 90d"],
    "bb_lowest":            ["BB Lowest", "BB Min Price", "Lowest BB Price"],
    "fee_ratio":            ["Fee Ratio", "Fee %", "Total Fee Ratio"],
    "price_cv":             ["Price CV", "Price CV (90d)", "Price Volatility"],
    "price_floor_risk":     ["Price Floor Risk"],
    "weight_efficiency":    ["Weight Efficiency", "Price/Weight"],

    # Listing raw metrics
    "rating":               ["Rating", "Avg Rating", "Stars"],
    "rating_count":         ["Rating Count", "# Reviews", "Review Count", "Reviews"],
    "has_a_plus":           ["A+ Content", "A+", "Has A+"],
    "brand_store":          ["Brand Store", "Has Brand Store"],

    # Revenue & budget
    "est_revenue":          ["Est. Revenue/mo", "Est Revenue", "Total Est Revenue", "Revenue"],
    "est_unit_cost":        ["Est. Unit Cost", "Unit Cost"],
    "cost_for_moq":         ["Cost for MOQ", "MOQ Cost"],

    # Flags (boolean)
    "pl_flag":              ["PL Flag", "Private Label Flag", "Potential PL"],
    "heat_flag":            ["Heat Sensitive", "Heat Flag"],
    "unqualified_flag":     ["Unqualified BB", "Unqualified Flag"],
    "price_war_flag":       ["Price War Risk", "Price War Flag"],
    "bb_monopoly_flag":     ["BB Monopoly", "BB Monopoly Flag"],
    "heavy_flag":           ["Heavy Item", "Heavy Flag"],
    "supply_risk":          ["Supply Risk", "Supply Risk Flag"],

    # Classification
    "demand_class":         ["Demand Class", "Demand Classification"],
    "approval_status":      ["Approval Status", "Approval", "Selling Eligibility"],
    "is_variation":         ["Is Variation", "Variation"],
    "child_count":          ["Child Count", "# Children", "Variation Count"],
    "variation_family":     ["Parent ASIN", "Variation Family", "Parent"],

    # Change metrics
    "sales_change_90d":     ["Sales Change 90d", "Sales Δ 90d", "90d Sales Change"],
    "bb_oos_90d":           ["BB OOS 90d", "BB Out of Stock 90d", "OOS %"],

    # FBA
    "is_fba":               ["FBA", "Is FBA", "Fulfillment"],
}
```

### 4.2 Brand Analysis Sheet

The scoring engine writes the "📈 Brand Analysis" sheet.

```python
BRAND_ANALYSIS_COLUMNS: dict[str, list[str]] = {
    "brand_rank":           ["Rank", "#"],
    "brand":                ["Brand", "Brand Name"],
    "product_count":        ["Products", "Product Count", "# Products", "Constituent Count"],
    "brand_score":          ["Brand Score", "Score", "Bayesian Score"],
    "raw_mean":             ["Raw Mean", "Mean Score"],
    "ci_lower":             ["CI Lower", "95% CI Lower"],
    "ci_upper":             ["CI Upper", "95% CI Upper"],
    "ci_width":             ["CI Width"],
    "std_dev":              ["Std Dev", "Score Std Dev", "Constituent Score Std Dev"],
    "shrinkage":            ["Shrinkage", "Shrinkage Factor"],
    "primary_category":     ["Primary Category", "Category", "Main Category"],
    "categories":           ["Categories", "All Categories"],
    "total_revenue":        ["Total Revenue", "Total Est Revenue"],
    "avg_revenue":          ["Avg Revenue", "Average Revenue"],
    "best_product_score":   ["Best Score", "Best Product Score", "Top Score"],
    "worst_product_score":  ["Worst Score", "Worst Product Score", "Bottom Score"],
    "best_product":         ["Best Product", "Top Product"],
    "flag":                 ["Flag", "Brand Flag", "Status"],
}
```

### 4.3 Column Detection Algorithm

```python
def detect_columns(sheet_headers: list[str], mapping: dict[str, list[str]]) -> dict[str, int]:
    """
    Match Excel column headers to canonical names.
    Returns {canonical_name: column_index}.

    Algorithm:
    1. Normalise each header: strip whitespace, lowercase, remove emoji prefixes.
    2. For each canonical name, check if any variant matches a normalised header.
    3. First match wins (variants are ordered by preference).
    4. Track unmatched headers for diagnostics.
    """
    normalised = {}
    for idx, header in enumerate(sheet_headers):
        clean = header.strip()
        # Remove leading emoji + space
        clean = re.sub(r'^[\U0001F000-\U0001FFFF\u2600-\u27FF\u2700-\u27BF]+\s*', '', clean)
        normalised[clean.lower()] = idx

    result = {}
    for canonical, variants in mapping.items():
        for variant in variants:
            if variant.lower() in normalised:
                result[canonical] = normalised[variant.lower()]
                break

    return result
```

### 4.4 Required vs Optional Columns

For a valid workbook parse, the following columns are **required** (parse fails without them):

**Ranked Products — Required:**
- `asin`, `title`, `brand`, `root_category`, `final_score`, `bb_price`, `monthly_sales`, `est_revenue`

**Ranked Products — Required for Portfolio Construction (warning if missing):**
- `competition_score`, `risk_multiplier`, `demand_class`, `demand_score`, `economics_score`, `listing_score`
- `top_seller_pct`, `winner_count`, `std_dev` (from brand analysis)

**Ranked Products — Optional (engine works without them, but diagnostics note their absence):**
- All flags, `approval_status`, `is_variation`, `child_count`, `variation_family`, change metrics

**Brand Analysis — Optional sheet entirely:**
- If present, used for brand scoring (pre-computed brand scores from scoring engine)
- If absent, pcmEngine computes brand-level aggregations from Ranked Products data

---

## 5. Pydantic Schema Specifications

### 5.1 Enumerations

```python
# schemas/enums.py
from enum import StrEnum

class PortfolioLevel(StrEnum):
    CATEGORY = "category"
    SUBCATEGORY = "subcategory"

class SelectionMode(StrEnum):
    BRAND = "brand"
    # ASIN = "asin"  # V2 — no scoring model defined yet

class DemandClass(StrEnum):
    STABLE = "STABLE"
    CYCLICAL = "CYCLICAL"
    VOLATILE = "VOLATILE"

class RejectionReason(StrEnum):
    EXCLUDED_CATEGORY = "excluded_category"
    EXCLUDED_BRAND = "excluded_brand"
    EXCLUDED_ASIN = "excluded_asin"
    EXCLUDED_VARIATION_FAMILY = "excluded_variation_family"
    EXCLUDED_APPROVAL_STATUS = "excluded_approval_status"
    BELOW_MIN_SCORE = "below_min_score"
    BELOW_MIN_BRAND_SCORE = "below_min_brand_score"
    ABOVE_MAX_RISK = "above_max_risk_penalty"
    EXCLUDED_DEMAND_CLASS = "excluded_demand_class"
    EXCLUDED_FLAG = "excluded_by_flag"
    FAILED_PARAMETER_FILTER = "failed_parameter_filter"
    BRAND_TOO_FEW_PRODUCTS = "brand_too_few_products"
    BUDGET_EXHAUSTED = "budget_exhausted"
    CONCENTRATION_LIMIT = "concentration_limit_exceeded"
    MAX_BRANDS_REACHED = "max_brands_reached"
    MISSING_CRITICAL_DATA = "missing_critical_data"

class SelectionStatus(StrEnum):
    SELECTED = "selected"
    REJECTED = "rejected"
    FORCE_INCLUDED = "force_included"
```

### 5.2 Workbook Schemas

```python
# schemas/workbook.py
from pydantic import BaseModel, Field

class ColumnMeta(BaseModel):
    """Metadata for a single numeric column, used by GiantsEye to generate filter sliders."""
    key: str                              # Canonical column name
    label: str                            # Human-readable label for UI
    unit: str | None = None               # e.g., "£", "%", "units"
    data_type: str = "number"             # Always "number" for V1
    min_value: float                      # Actual minimum in the data
    max_value: float                      # Actual maximum in the data
    mean: float
    median: float
    std_dev: float
    p5: float                             # 5th percentile — recommended default min
    p25: float
    p75: float
    p95: float                            # 95th percentile — recommended default max
    non_null_count: int                   # How many rows have this column populated
    null_count: int                       # How many rows are missing this value

class WorkbookInspection(BaseModel):
    """Lightweight inspection result — no data parsing, just structure."""
    sheet_names: list[str]
    has_ranked_products: bool
    has_brand_analysis: bool
    ranked_products_row_count: int | None = None
    ranked_products_columns: list[str] = []   # Raw Excel header names
    brand_analysis_row_count: int | None = None
    brand_analysis_columns: list[str] = []
    detected_version: str | None = None       # e.g., "scoring_engine_v1"
    warnings: list[str] = []

class WorkbookMetadata(BaseModel):
    """Full metadata after parsing — provides everything GiantsEye needs for filter UI."""
    workbook_id: str                          # UUID for subsequent requests
    total_products: int
    total_brands: int
    root_categories: list[str]                # Sorted, unique
    sub_categories: list[str]                 # Sorted, unique
    approval_statuses: list[str]              # Sorted, unique
    demand_classes: list[str]                 # Sorted, unique
    variation_families: list[str]             # Parent ASINs, sorted
    brands: list[str]                         # Sorted, unique
    product_column_stats: list[ColumnMeta]    # One per numeric column in Ranked Products
    brand_column_stats: list[ColumnMeta]      # One per numeric column in Brand Analysis
    flags_present: list[str]                  # Which boolean flags exist in the data
    warnings: list[str] = []
```

### 5.3 Filter Schemas

```python
# schemas/filters.py
from pydantic import BaseModel, Field

class ParameterRange(BaseModel):
    """A min/max filter for a single numeric column."""
    key: str                              # Canonical column name (must exist in workbook)
    min_value: float | None = None        # None = no lower bound
    max_value: float | None = None        # None = no upper bound

class ExclusionFilters(BaseModel):
    """All exclusion lists. Empty list = no exclusions."""
    categories: list[str] = Field(default_factory=list)
    brands: list[str] = Field(default_factory=list)
    asins: list[str] = Field(default_factory=list)
    variation_families: list[str] = Field(default_factory=list)
    approval_statuses: list[str] = Field(default_factory=list)
    demand_classes: list[str] = Field(default_factory=list)
    flags: list[str] = Field(default_factory=list)
    # ^ e.g., ["pl_flag", "unqualified_flag"] — products with these flags True are excluded
```

### 5.4 Portfolio Configuration Schema

```python
# schemas/portfolio_config.py
from pydantic import BaseModel, Field, field_validator

class ScoringWeights(BaseModel):
    """Weights for the 6-factor brand scoring model. Must sum to 1.0 ± 0.01."""
    brand_quality: float = 0.30
    consistency: float = 0.15
    revenue_potential: float = 0.20
    accessibility: float = 0.15
    breadth: float = 0.10
    risk_profile: float = 0.10

    @field_validator("*", mode="after")
    @classmethod
    def weight_in_range(cls, v: float) -> float:
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"Weight must be between 0.0 and 1.0, got {v}")
        return v

    def total(self) -> float:
        return (self.brand_quality + self.consistency + self.revenue_potential +
                self.accessibility + self.breadth + self.risk_profile)

class PortfolioConfig(BaseModel):
    """User-configurable parameters for portfolio construction."""

    # Portfolio definition
    portfolio_level: PortfolioLevel = PortfolioLevel.CATEGORY
    portfolio_filter: list[str] | None = None   # None = build for all categories/subcategories

    # Budget
    budget_per_portfolio: float = Field(default=2000.0, ge=0)
    purchase_discount: float = Field(default=0.60, ge=0.01, le=1.0)
    moq: int = Field(default=10, ge=1)
    budget_reserve_pct: float = Field(default=0.10, ge=0.0, le=0.50)

    # Brand selection constraints
    max_brands: int = Field(default=10, ge=1)
    min_brands: int = Field(default=1, ge=1)
    min_brand_product_count: int = Field(default=2, ge=1)
    max_products_per_brand: int | None = None
    max_brand_concentration: float = Field(default=0.40, ge=0.05, le=1.0)

    # Quality thresholds
    min_score: float = Field(default=0.40, ge=0.0, le=1.0)
    min_brand_score: float = Field(default=0.45, ge=0.0, le=1.0)

    # Scoring weights
    scoring_weights: ScoringWeights = Field(default_factory=ScoringWeights)

    # Ranking tie-break config
    allow_missing_data: bool = False
    # ^ If False (default), products missing critical numeric fields are excluded.
    #   If True, they are included but ranked last among tied candidates.
```

### 5.5 Request Schemas

```python
# schemas/requests.py
from pydantic import BaseModel, Field

class PreviewRequest(BaseModel):
    """Request body for POST /api/v1/portfolios/preview"""
    workbook_id: str
    config: PortfolioConfig = Field(default_factory=PortfolioConfig)
    exclusions: ExclusionFilters = Field(default_factory=ExclusionFilters)
    product_filters: list[ParameterRange] = Field(default_factory=list)
    brand_filters: list[ParameterRange] = Field(default_factory=list)
    force_include_asins: list[str] = Field(default_factory=list)
    force_include_brands: list[str] = Field(default_factory=list)

class BuildRequest(PreviewRequest):
    """Same as PreviewRequest — build returns full detail + diagnostics."""
    pass

class ExportRequest(BuildRequest):
    """Same as BuildRequest — export returns XLSX bytes."""
    pass
```

### 5.6 Response Schemas

```python
# schemas/responses.py
from pydantic import BaseModel

class ProductSummary(BaseModel):
    """A single product row in portfolio results."""
    asin: str
    title: str
    brand: str
    root_category: str
    sub_category: str | None = None
    final_score: float
    composite_score: float | None = None
    demand_score: float | None = None
    competition_score: float | None = None
    economics_score: float | None = None
    listing_score: float | None = None
    risk_multiplier: float | None = None
    monthly_sales: float | None = None
    bb_price: float | None = None
    bb_price_90d: float | None = None
    est_revenue: float | None = None
    est_unit_cost: float | None = None
    cost_for_moq: float | None = None
    demand_class: str | None = None
    approval_status: str | None = None
    flags: list[str] = []                     # Active risk flag names
    selection_status: SelectionStatus
    rejection_reasons: list[str] = []         # Only populated if rejected
    override_notes: list[str] = []            # Only populated if force-included

class BrandSummary(BaseModel):
    """A single brand in portfolio results."""
    brand: str
    portfolio_fit_score: float
    brand_score: float                        # Bayesian brand score from scoring engine
    consistency: float
    revenue_potential: float
    accessibility: float
    breadth: float
    risk_profile: float
    product_count: int
    eligible_product_count: int
    estimated_cost: float                     # bb_price × discount × moq, summed
    estimated_revenue: float
    products: list[ProductSummary]
    selection_status: SelectionStatus
    rejection_reasons: list[str] = []

class PortfolioResult(BaseModel):
    """One portfolio (one category or subcategory)."""
    portfolio_name: str
    portfolio_level: str                      # "category" or "subcategory"
    is_feasible: bool
    infeasibility_reason: str | None = None
    selected_brands: list[BrandSummary] = []
    rejected_brands: list[BrandSummary] = []
    summary: PortfolioSummaryMetrics | None = None

class PortfolioSummaryMetrics(BaseModel):
    """Aggregate metrics for one portfolio."""
    brands_selected: int
    products_covered: int
    total_estimated_cost: float
    budget_utilisation_pct: float
    estimated_monthly_revenue: float
    portfolio_score: float                    # Weighted avg of selected brands' fit scores
    brand_concentration_hhi: float            # Herfindahl-Hirschman Index
    avg_risk_multiplier: float
    pct_stable_demand: float
    remaining_budget: float

class PreviewResponse(BaseModel):
    """Response for /portfolios/preview — lightweight, JSON only."""
    portfolios: list[PortfolioResult]
    overview: list[PortfolioOverviewRow] = [] # Cross-portfolio comparison
    total_portfolios_attempted: int
    feasible_count: int
    infeasible_count: int
    warnings: list[str] = []

class PortfolioOverviewRow(BaseModel):
    """One row in the cross-portfolio comparison table."""
    portfolio_name: str
    score: float
    brands: int
    products: int
    estimated_cost: float
    estimated_revenue: float
    budget_utilisation_pct: float
    hhi: float

class BuildResponse(PreviewResponse):
    """Response for /portfolios/build — full detail."""
    config_used: PortfolioConfig              # Echo back the config for reproducibility
    all_diagnostics: list[DiagnosticEntry] = []

class DiagnosticEntry(BaseModel):
    """One diagnostic event during portfolio construction."""
    portfolio_name: str | None = None
    entity_type: str                          # "product" or "brand"
    entity_id: str                            # ASIN or brand name
    event: str                                # e.g., "excluded", "selected", "force_included"
    reason: str                               # Human-readable explanation
    details: dict | None = None               # Arbitrary extra data
```

---

## 6. Service Layer — Detailed Specifications

### 6.1 Workbook Parser (`services/workbook_parser.py`)

**Responsibility:** Read an XLSX file, detect sheets, map columns, extract typed rows.

**Version Detection:**
```python
def detect_workbook_version(wb) -> str | None:
    """
    Heuristic version detection:
    1. If sheet "📋 Methodology" exists and contains "Scoring Engine", return "scoring_engine_v1"
    2. If sheet "🏆 Ranked Products" exists, return "scoring_engine_v1"
    3. If sheet "Ranked Products" exists (no emoji), return "scoring_engine_v1_plain"
    4. Otherwise return None (unknown format — proceed with best-effort parsing)
    """
```

**Sheet Detection:**
- Try exact match first: `"🏆 Ranked Products"`, `"📈 Brand Analysis"`
- Fall back to substring match: any sheet containing `"ranked"` (case-insensitive), any sheet containing `"brand"` + `"analysis"`
- If multiple matches, take the first

**Row Parsing:**
```python
def parse_ranked_products(sheet, column_map: dict[str, int]) -> list[dict]:
    """
    For each data row:
    1. Read raw cell values
    2. Apply type coercion per column:
       - Score columns (0-1): safe_float, clamp to [0, 1]
       - Price columns: safe_float (strip £/$), must be >= 0
       - Percentage columns: safe_float (strip %), divide by 100 if > 1
       - Boolean columns: parse_bool ("Yes"/"No"/"True"/"False"/1/0)
       - Integer columns: safe_int
       - String columns: strip whitespace
    3. Skip rows where ASIN is null/empty
    4. Return list of dicts with canonical keys
    """
```

**Validation after parsing:**
- Count rows with missing required fields → warn if > 5%
- Check for duplicate ASINs → warn (shouldn't happen with variation dedup, but be defensive)
- Check score distributions → warn if all scores are identical (suggests parsing error)

### 6.2 Metadata Builder (`services/metadata_builder.py`)

**Responsibility:** Compute per-column statistics from parsed data for GiantsEye's filter UI.

```python
def build_column_stats(rows: list[dict], column_key: str, label: str, unit: str | None = None) -> ColumnMeta:
    """
    Extract all non-null values for column_key.
    Compute: min, max, mean, median, std_dev, p5, p25, p75, p95.
    Use numpy.percentile for percentile calculations.
    """
```

**Which columns get stats:**
- All numeric columns detected in the Ranked Products sheet
- All numeric columns detected in the Brand Analysis sheet
- Boolean columns are excluded (they're used as exclusion filters, not ranges)
- String columns are excluded (they're used as exclusion dropdowns)

**The p5/p95 values become GiantsEye's `defaultMin` / `defaultMax` for slider initialisation.** This is better than mean ± σ because:
- It works for skewed distributions (Monthly Sales, Revenue, Rating Count)
- It's intuitive: "show me the middle 90%"
- It doesn't assume normality
- It won't produce negative defaults for non-negative metrics

### 6.3 Workbook Cache (`services/workbook_cache.py`)

```python
class WorkbookCache:
    """
    In-memory cache for parsed workbooks.
    - Key: workbook_id (UUID)
    - Value: ParsedWorkbook (products, brands, metadata)
    - TTL: configurable, default 1 hour
    - Max entries: configurable, default 5
    - Eviction: LRU when max entries reached, TTL expiry on access
    """
```

**Why:** Workbook parsing takes 1-3 seconds for a 2,500-row file. The user will make many preview/build requests with different filter settings against the same workbook. Re-parsing each time is wasteful.

**Thread safety:** FastAPI uses async; the cache should use a simple dict with a lock or `asyncio.Lock`. No need for Redis — this is a single-user tool.

### 6.4 Portfolio Engine (`services/portfolio_engine.py`)

**Responsibility:** Orchestrate the full pipeline from parsed data → portfolio results.

This is the central orchestrator. It calls core modules in sequence:

```python
async def build_portfolios(
    workbook: ParsedWorkbook,
    config: PortfolioConfig,
    exclusions: ExclusionFilters,
    product_filters: list[ParameterRange],
    brand_filters: list[ParameterRange],
    force_include_asins: list[str],
    force_include_brands: list[str],
) -> BuildResponse:
    """
    Pipeline:

    1. HARD EXCLUSIONS (core/filtering.py)
       Remove products matching any exclusion list.
       Record rejection reason for each excluded product.

    2. PARAMETER FILTERS (core/filtering.py)
       For each ParameterRange in product_filters:
         Remove products where the column value is outside [min, max].
         Record which filter caused rejection.
       For each ParameterRange in brand_filters:
         Mark brands where the brand-level column is outside [min, max].
         (Brand filtering is applied after grouping in step 4.)

    3. FORCE INCLUDES (core/filtering.py)
       For each ASIN in force_include_asins:
         If the ASIN was excluded in steps 1-2, re-include it.
         Mark it as FORCE_INCLUDED with a list of violated filters.
       For each brand in force_include_brands:
         Re-include ALL products from that brand that were excluded.
         Mark each as FORCE_INCLUDED.

    4. GROUPING (core/grouping.py)
       Split eligible products into portfolio universes:
         If portfolio_level == "category": group by root_category
         If portfolio_level == "subcategory": group by sub_category
       If portfolio_filter is set, keep only matching universes.

    5. BRAND AGGREGATION (within each universe)
       Group products by brand.
       Remove brands with fewer than min_brand_product_count eligible products.
       Apply brand_filters (from step 2) — remove brands failing brand-level parameter ranges.

    6. BRAND SCORING (core/brand_scoring.py, within each universe)
       Compute 6-factor portfolio fit score for each brand.
       All percentile calculations are WITHIN the universe (not global).

    7. BRAND RANKING (core/ranking.py, within each universe)
       Sort brands by portfolio_fit_score descending.
       Apply tie-break rules (Section 7.3).

    8. GREEDY SELECTION (core/ranking.py, within each universe)
       Walk ranked brands in order.
       For each brand, compute estimated cost = Σ(bb_price × discount × moq) for its products.
       Check: cost ≤ remaining budget, cost/budget ≤ max_concentration, len(selected) < max_brands.
       If all pass, select the brand. Otherwise, record rejection reason and continue.

    9. PORTFOLIO METRICS (within each universe)
       Compute summary metrics for each portfolio (Section 7.4).

    10. DIAGNOSTICS (core/diagnostics.py)
        Compile all rejection/selection events into DiagnosticEntry list.
        Generate warnings for edge cases:
          - "Only N brands eligible — consider relaxing filters"
          - "Budget utilisation below 30% — consider increasing budget or relaxing filters"
          - "No products with approval status 'Allowed to sell' — consider including 'Needs approval'"
          - "Force-included ASIN B0XXXX violates min_score filter (score 0.32 < 0.40)"

    11. RESPONSE
        Return BuildResponse with all portfolios, overview table, config echo, diagnostics.
    """
```

### 6.5 Portfolio Exporter (`services/portfolio_exporter.py`)

**Responsibility:** Convert `BuildResponse` into a styled XLSX workbook.

Uses `xlsxwriter` for output (not openpyxl) because xlsxwriter produces smaller files and supports conditional formatting, data bars, and freeze panes natively.

Detailed specification in Section 9.

---

## 7. Core Engine — Mathematical Specifications

### 7.1 Filtering (`core/filtering.py`)

**Hard exclusion filters** are applied as set membership tests. Order of application doesn't matter mathematically, but for diagnostics we record the *first* reason that excludes a product.

```python
def apply_hard_exclusions(
    products: list[dict],
    exclusions: ExclusionFilters,
) -> tuple[list[dict], list[tuple[dict, RejectionReason, str]]]:
    """
    Returns (eligible, rejected) where rejected is list of (product, reason, detail).

    Exclusion priority (for diagnostics — which reason is reported):
    1. excluded_asin (most specific)
    2. excluded_brand
    3. excluded_category
    4. excluded_variation_family
    5. excluded_approval_status
    6. excluded_demand_class
    7. excluded_by_flag
    """

    eligible = []
    rejected = []
    excl_asins = set(exclusions.asins)
    excl_brands = set(b.lower() for b in exclusions.brands)
    excl_cats = set(c.lower() for c in exclusions.categories)
    excl_vf = set(exclusions.variation_families)
    excl_approval = set(s.lower() for s in exclusions.approval_statuses)
    excl_demand = set(d.lower() for d in exclusions.demand_classes)
    excl_flags = set(exclusions.flags)

    for p in products:
        reason = None
        detail = ""

        if p["asin"] in excl_asins:
            reason = RejectionReason.EXCLUDED_ASIN
            detail = p["asin"]
        elif p.get("brand", "").lower() in excl_brands:
            reason = RejectionReason.EXCLUDED_BRAND
            detail = p.get("brand", "")
        elif p.get("root_category", "").lower() in excl_cats:
            reason = RejectionReason.EXCLUDED_CATEGORY
            detail = p.get("root_category", "")
        elif p.get("variation_family", "") in excl_vf:
            reason = RejectionReason.EXCLUDED_VARIATION_FAMILY
            detail = p.get("variation_family", "")
        elif p.get("approval_status", "").lower() in excl_approval:
            reason = RejectionReason.EXCLUDED_APPROVAL_STATUS
            detail = p.get("approval_status", "")
        elif p.get("demand_class", "").lower() in excl_demand:
            reason = RejectionReason.EXCLUDED_DEMAND_CLASS
            detail = p.get("demand_class", "")
        else:
            # Check flags
            for flag_name in excl_flags:
                if p.get(flag_name, False):
                    reason = RejectionReason.EXCLUDED_FLAG
                    detail = flag_name
                    break

        if reason:
            rejected.append((p, reason, detail))
        else:
            eligible.append(p)

    return eligible, rejected
```

**Parameter range filters:**

```python
def apply_parameter_filters(
    products: list[dict],
    filters: list[ParameterRange],
    allow_missing: bool = False,
) -> tuple[list[dict], list[tuple[dict, RejectionReason, str]]]:
    """
    For each product, check every ParameterRange.
    If the product's value for that key is outside [min, max], reject it.

    Missing data handling:
    - If allow_missing is False: products with None/NaN for a filtered column are rejected
      with reason MISSING_CRITICAL_DATA.
    - If allow_missing is True: products with None/NaN pass the filter (they're not excluded
      but may be ranked lower).

    A filter with min_value=None means no lower bound.
    A filter with max_value=None means no upper bound.
    """
```

### 7.2 Brand Scoring (`core/brand_scoring.py`)

The 6-factor model computes a **Portfolio Fit Score** for each brand, within the context of a single portfolio universe (one category or subcategory).

**Critical rule:** All percentile calculations are **within-universe**. A brand's revenue potential is its rank relative to other brands in the same category, not globally. This ensures fair comparison.

```python
def compute_brand_portfolio_fit(
    brand_products: list[dict],            # This brand's eligible products in this universe
    all_brands_in_universe: list[BrandGroup],  # All brands in this universe (for percentile context)
    brand_analysis_row: dict | None,       # Pre-computed brand data from Brand Analysis sheet
    weights: ScoringWeights,
) -> float:
    """
    Compute portfolio fit score ∈ [0, 1].

    Factor 1: Brand Quality (default weight: 0.30)
    ─────────────────────────────────────────────
    Source: brand_analysis_row["brand_score"] if available,
            else compute Bayesian shrinkage from product scores.

    Formula (if computing from scratch):
        product_scores = [p["final_score"] for p in brand_products]
        brand_mean = mean(product_scores)
        brand_var = variance(product_scores) if len > 1 else global_var
        prior_strength = 5
        shrinkage = n / (n + (brand_var / max(global_var, 0.0001)) * prior_strength)
        brand_quality = shrinkage * brand_mean + (1 - shrinkage) * global_mean

    If brand_analysis_row is available, use brand_analysis_row["brand_score"] directly
    (it was already computed by the scoring engine with the same formula).

    Factor 2: Brand Consistency (default weight: 0.15)
    ──────────────────────────────────────────────────
    How predictable is this brand? Lower variance = more reliable sourcing.

    Formula:
        std_dev = brand_analysis_row["std_dev"] if available
                  else stdev([p["final_score"] for p in brand_products])
        consistency = 1.0 - min(std_dev / 0.20, 1.0)

    Interpretation:
        std_dev = 0.00 → consistency = 1.00 (perfect)
        std_dev = 0.10 → consistency = 0.50 (moderate)
        std_dev ≥ 0.20 → consistency = 0.00 (unreliable)

    The 0.20 divisor is chosen because the dataset's global score std dev is ~0.12,
    so 0.20 represents a brand that's substantially more variable than average.

    Factor 3: Revenue Potential (default weight: 0.20)
    ─────────────────────────────────────────────────
    Total estimated revenue across the brand's eligible products, normalised
    within the portfolio's universe using percentile rank.

    Formula:
        brand_revenue = sum(p["est_revenue"] or 0 for p in brand_products)
        all_brand_revenues = [sum(p["est_revenue"] for p in b.products) for b in all_brands_in_universe]
        revenue_potential = percentile_rank_of(brand_revenue, all_brand_revenues)

    percentile_rank_of returns a value in [0, 1] where 1.0 means this brand has
    the highest revenue in the universe.

    Formula for percentile rank:
        rank = count(values < x) / max(len(values) - 1, 1)

    Factor 4: Competitive Accessibility (default weight: 0.15)
    ─────────────────────────────────────────────────────────
    Average competition score of the brand's products.

    Formula:
        accessibility = mean(p["competition_score"] for p in brand_products
                             if p["competition_score"] is not None)

    If no products have competition_score, use 0.5 (neutral).

    Factor 5: Sourcing Breadth (default weight: 0.10)
    ────────────────────────────────────────────────
    How many eligible products does this brand offer in this universe?

    Formula:
        breadth = min(len(brand_products) / 10, 1.0)

    Saturates at 10 products. Rationale: beyond 10 products from one brand,
    the marginal sourcing benefit diminishes (you won't stock all of them).

    Factor 6: Risk Profile (default weight: 0.10)
    ────────────────────────────────────────────
    Proportion of the brand's products (in this universe) that have no risk penalties.

    Formula:
        clean_count = count(p for p in brand_products
                           if (p.get("risk_multiplier") or 1.0) >= 0.99)
        risk_profile = clean_count / len(brand_products)

    A brand where every product has risk_multiplier = 1.0 gets risk_profile = 1.0.
    A brand where half the products are flagged gets risk_profile = 0.5.

    Composite:
    ──────────
    portfolio_fit = (weights.brand_quality × brand_quality
                   + weights.consistency × consistency
                   + weights.revenue_potential × revenue_potential
                   + weights.accessibility × accessibility
                   + weights.breadth × breadth
                   + weights.risk_profile × risk_profile)
    """
```

### 7.3 Ranking & Tie-Breaking (`core/ranking.py`)

```python
def rank_brands(brands: list[BrandGroup]) -> list[BrandGroup]:
    """
    Sort brands by portfolio_fit_score descending.

    Tie-break rules (applied in order when portfolio_fit_score is equal to 4 decimal places):
    1. Higher brand_quality (the Bayesian brand score)
    2. Higher eligible_product_count (more sourcing options)
    3. Higher total_revenue (proven demand)
    4. Lower avg_risk (fewer flags)
    5. Alphabetical brand name (deterministic final tie-break)

    The 4-decimal-place threshold for "equal" avoids floating-point noise causing
    unstable sort orders. Two brands with scores 0.64321 and 0.64329 are considered tied.
    """

    def sort_key(b: BrandGroup):
        return (
            -round(b.portfolio_fit_score, 4),  # Primary: higher is better
            -round(b.brand_quality, 4),         # Tie-break 1
            -b.eligible_product_count,          # Tie-break 2
            -b.total_revenue,                   # Tie-break 3
            b.avg_risk,                         # Tie-break 4: lower is better
            b.brand_name,                       # Tie-break 5: alphabetical
        )

    return sorted(brands, key=sort_key)
```

**Greedy selection:**

```python
def greedy_select(
    ranked_brands: list[BrandGroup],
    config: PortfolioConfig,
) -> tuple[list[BrandGroup], list[tuple[BrandGroup, RejectionReason]]]:
    """
    Walk ranked brands in order. For each brand:

    1. Compute estimated_cost = Σ (p.bb_price × config.purchase_discount × config.moq)
       for all eligible products in the brand.
       If max_products_per_brand is set, take only the top N products by final_score.

    2. Check constraints:
       a. len(selected) < config.max_brands → else reject with MAX_BRANDS_REACHED
       b. estimated_cost ≤ remaining_budget → else reject with BUDGET_EXHAUSTED
       c. estimated_cost / config.budget_per_portfolio ≤ config.max_brand_concentration
          → else reject with CONCENTRATION_LIMIT

    3. If all pass: select the brand, deduct cost from remaining_budget.

    4. If fails: record rejection reason, continue to next brand.
       (Don't stop — a cheaper brand further down might fit.)

    remaining_budget starts at:
        config.budget_per_portfolio × (1 - config.budget_reserve_pct)
    """
```

### 7.4 Portfolio Summary Metrics

```python
def compute_portfolio_metrics(
    selected_brands: list[BrandGroup],
    config: PortfolioConfig,
) -> PortfolioSummaryMetrics:
    """
    brands_selected = len(selected_brands)
    products_covered = sum(b.eligible_product_count for b in selected_brands)
    total_estimated_cost = sum(b.estimated_cost for b in selected_brands)
    budget_utilisation_pct = total_estimated_cost / config.budget_per_portfolio × 100
    estimated_monthly_revenue = sum(b.total_revenue for b in selected_brands)

    portfolio_score = weighted average of fit scores:
        Σ(b.portfolio_fit_score × b.estimated_cost) / Σ(b.estimated_cost)
        (Cost-weighted, so brands you invest more in contribute more to portfolio score.)
        If total cost is 0, use simple mean.

    brand_concentration_hhi = Σ(brand_cost_share²) × 10000
        where brand_cost_share = b.estimated_cost / total_estimated_cost
        HHI interpretation:
          < 1500: competitive (well-diversified)
          1500-2500: moderate concentration
          > 2500: high concentration

    avg_risk_multiplier = mean of all selected products' risk_multiplier values.

    pct_stable_demand = count(products with demand_class == "STABLE") / products_covered × 100

    remaining_budget = config.budget_per_portfolio - total_estimated_cost
    """
```

### 7.5 Helper: Percentile Rank

```python
def percentile_rank_of(value: float, all_values: list[float]) -> float:
    """
    Returns the fraction of values strictly less than `value`.
    Result is in [0.0, 1.0].

    If all values are equal, returns 0.5.
    If only one value, returns 0.5.

    This is the same method used by the scoring engine (percentile_rank function),
    ensuring consistency between upstream scoring and downstream portfolio construction.
    """
    n = len(all_values)
    if n <= 1:
        return 0.5
    count_below = sum(1 for v in all_values if v < value)
    return count_below / (n - 1)
```

---

## 8. API Endpoint Specifications

### 8.1 `GET /api/v1/health`

**Purpose:** Health check for deployment and monitoring.

**Response 200:**
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "cached_workbooks": 1
}
```

### 8.2 `POST /api/v1/workbooks/inspect`

**Purpose:** Lightweight inspection — reads sheet structure without parsing data. Fast (~100ms). Used by GiantsEye immediately after file upload to determine if the file is valid.

**Request:** `multipart/form-data` with field `file` (XLSX file, max 50MB).

**Response 200:**
```json
{
  "sheet_names": ["📊 Dashboard", "🏆 Ranked Products", "📈 Brand Analysis", ...],
  "has_ranked_products": true,
  "has_brand_analysis": true,
  "ranked_products_row_count": 2431,
  "ranked_products_columns": ["Rank", "Final Score", "ASIN", "Title", ...],
  "brand_analysis_row_count": 1324,
  "brand_analysis_columns": ["Rank", "Brand", "Products", "Brand Score", ...],
  "detected_version": "scoring_engine_v1",
  "warnings": []
}
```

**Response 422:** File is not a valid XLSX, or no recognisable sheets found.

### 8.3 `POST /api/v1/workbooks/parse`

**Purpose:** Full parse — reads all data, computes metadata, caches the workbook. Slower (~1-3 seconds). Returns a `workbook_id` for subsequent requests.

**Request:** `multipart/form-data` with field `file` (XLSX file, max 50MB).

**Response 200:**
```json
{
  "workbook_id": "a1b2c3d4-5678-9abc-def0-123456789abc",
  "total_products": 2431,
  "total_brands": 1324,
  "root_categories": ["Beauty", "Computers & Accessories", "Grocery", ...],
  "sub_categories": ["Moisturisers", "Ground Coffee", "RAM", ...],
  "approval_statuses": ["Allowed to sell", "Needs approval to sell", "Not eligible"],
  "demand_classes": ["STABLE", "CYCLICAL", "VOLATILE"],
  "variation_families": ["B0ABC123", "B0DEF456", ...],
  "brands": ["Wella Professionals", "Haruharu", "Lavazza", ...],
  "product_column_stats": [
    {
      "key": "final_score",
      "label": "Final Score",
      "unit": null,
      "data_type": "number",
      "min_value": 0.078,
      "max_value": 0.891,
      "mean": 0.513,
      "median": 0.521,
      "std_dev": 0.127,
      "p5": 0.298,
      "p25": 0.432,
      "p75": 0.601,
      "p95": 0.723,
      "non_null_count": 2431,
      "null_count": 0
    }
    // ... one per numeric column
  ],
  "brand_column_stats": [ /* ... */ ],
  "flags_present": ["pl_flag", "heat_flag", "unqualified_flag", "price_war_flag", "bb_monopoly_flag", "heavy_flag", "supply_risk"],
  "warnings": []
}
```

### 8.4 `POST /api/v1/portfolios/preview`

**Purpose:** Run the portfolio engine with the given filters/config and return a lightweight preview. No XLSX generation. Used by GiantsEye to show results before export.

**Request body:** `PreviewRequest` (JSON).

**Response 200:** `PreviewResponse` (JSON).

**Key difference from `/build`:** Preview truncates `rejected_brands` to top 10 (by score) and omits per-product detail for rejected brands. This keeps the response small for rapid iteration.

### 8.5 `POST /api/v1/portfolios/build`

**Purpose:** Run the full portfolio engine and return complete results with all diagnostics.

**Request body:** `BuildRequest` (JSON).

**Response 200:** `BuildResponse` (JSON). Includes all selected and rejected brands with full product detail and complete diagnostics.

### 8.6 `POST /api/v1/portfolios/export`

**Purpose:** Run the portfolio engine and return an XLSX workbook.

**Request body:** `ExportRequest` (JSON).

**Response 200:** `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` (binary).

**Headers:**
```
Content-Disposition: attachment; filename="portfolio_2026-06-06_beauty.xlsx"
Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
```

### 8.7 Error Responses

All error responses use a consistent shape:

```json
{
  "error": {
    "code": "WORKBOOK_NOT_FOUND",
    "message": "No cached workbook with ID 'a1b2c3d4'. Please re-upload the file.",
    "details": {
      "workbook_id": "a1b2c3d4"
    }
  }
}
```

Error codes are enumerated in Section 12.

---

## 9. XLSX Export Specifications

### 9.1 Workbook Structure

| Sheet # | Name | Content | Rows |
|---------|------|---------|------|
| 1 | Portfolio Overview | Cross-portfolio comparison table | One per portfolio |
| 2 | Configuration | Echo of all parameters used | Fixed rows |
| 3 | Metric Definitions | What each score/metric means | Fixed rows |
| 4+ | Portfolio — {Name} | One sheet per feasible portfolio | Varies |
| N-1 | Selection Diagnostics | All rejection/selection events | One per product/brand |
| N | Rejected Products | All rejected products with reasons | One per rejected product |

### 9.2 Portfolio Overview Sheet

| Column | Source |
|--------|--------|
| Portfolio Name | portfolio_name |
| Level | "Category" or "Subcategory" |
| Portfolio Score | summary.portfolio_score (formatted 0.00) |
| Brands Selected | summary.brands_selected |
| Products Covered | summary.products_covered |
| Est. Cost | summary.total_estimated_cost (£ formatted) |
| Est. Monthly Revenue | summary.estimated_monthly_revenue (£ formatted) |
| Budget Utilisation | summary.budget_utilisation_pct (% formatted) |
| HHI | summary.brand_concentration_hhi (integer) |
| Avg Risk | summary.avg_risk_multiplier (0.00) |
| % Stable | summary.pct_stable_demand (% formatted) |
| Remaining Budget | summary.remaining_budget (£ formatted) |

Sorted by Portfolio Score descending.  
Conditional formatting: green for score > 0.60, yellow for 0.45-0.60, red for < 0.45.

### 9.3 Individual Portfolio Sheet

Each portfolio sheet has four sections:

**Section A: Header (rows 1-3)**
```
Portfolio: Beauty | Level: Category | Budget: £2,000 | Discount: 60% | MOQ: 10
Brands: 5 of 15 eligible | Products: 18 | Est. Cost: £1,420 | Revenue: £52,000/mo
Score: 0.64 | HHI: 1,800 | Budget Used: 71% | Stable Demand: 78%
```

**Section B: Selected Brands Table (starts row 5)**

| Column | Width | Format |
|--------|-------|--------|
| Rank | 6 | Integer |
| Brand | 25 | Text |
| Fit Score | 10 | 0.000 |
| Brand Score | 10 | 0.000 |
| Products | 8 | Integer |
| Est. Cost | 12 | £#,##0 |
| Est. Revenue | 14 | £#,##0 |
| Consistency | 10 | 0.00 |
| Risk Profile | 10 | 0.00 |
| Top Product | 50 | Text (truncated) |

Heatmap on Fit Score and Brand Score columns.

**Section C: Product Detail (starts after brands + 2 blank rows)**

One sub-table per selected brand. Each has a brand header row, then product rows:

| Column | Width | Format |
|--------|-------|--------|
| ASIN | 12 | Text |
| Title | 50 | Text (truncated) |
| Score | 8 | 0.000 |
| BB Price | 10 | £#,##0.00 |
| BB 90d Avg | 10 | £#,##0.00 |
| Monthly Sales | 12 | #,##0 |
| Est. Revenue | 14 | £#,##0 |
| Est. Unit Cost | 12 | £#,##0.00 |
| MOQ Cost | 12 | £#,##0 |
| Demand | 8 | 0.00 |
| Competition | 8 | 0.00 |
| Economics | 8 | 0.00 |
| Listing | 8 | 0.00 |
| Risk Mult | 8 | 0.00 |
| Demand Class | 10 | Text |
| Approval | 18 | Text |
| Flags | 20 | Text (comma-separated) |
| Status | 12 | Text (SELECTED / FORCE_INCLUDED) |

**Section D: Rejected Brands Summary (starts after products + 2 blank rows)**

Top 10 rejected brands by score:

| Rank | Brand | Fit Score | Reason Not Selected |
|------|-------|-----------|---------------------|

### 9.4 Formatting Standards

- **Header row:** Bold, white text on #1F4E79 background, border, wrap text
- **Score cells:** 3 decimal places, conditional formatting green/yellow/red
- **Currency cells:** £ symbol, 2 decimal places for unit prices, 0 for totals
- **Percentage cells:** 0 or 1 decimal place, % suffix
- **Freeze panes:** Top row frozen on all sheets
- **Column auto-width:** Based on content, with min 6 and max 60
- **Print area:** Set to data range on each sheet

---

## 10. Testing Specifications

### 10.1 Fixtures

**`small_workbook.xlsx`** — 50 products, 15 brands, 3 categories
- Hand-crafted to cover all column types, edge cases
- Includes: 2 products with missing scores, 1 with all flags set, 3 variation families
- 2 brands with 1 product each (below min_brand_product_count)
- 1 brand with 8 products (tests breadth saturation)
- Known distribution: scores range 0.10 to 0.90

**`golden_workbook.xlsx`** — Same 50 products with hand-computed expected outputs
- Accompanying `golden_expected.json` with exact:
  - Which brands are selected per portfolio (with default config)
  - Portfolio summary metrics (within tolerance)
  - Rejection reasons for each rejected brand

**`malformed_workbook.xlsx`** — Various parse errors
- Sheet 1: Missing ASIN column
- Sheet 2: Non-numeric values in score columns
- Sheet 3: Empty sheet
- Sheet 4: Correct but with emoji-prefixed headers

### 10.2 Unit Tests

```
test_column_mapping.py
├── test_exact_match_all_ranked_columns
├── test_exact_match_all_brand_columns
├── test_case_insensitive_matching
├── test_whitespace_tolerance
├── test_emoji_prefix_stripping
├── test_missing_required_column_detected
├── test_unknown_columns_ignored
├── test_alternate_header_variants

test_type_coercion.py
├── test_safe_float_normal_values
├── test_safe_float_currency_symbols
├── test_safe_float_percentage_symbols
├── test_safe_float_empty_and_dash
├── test_safe_float_comma_thousands
├── test_safe_int_from_float
├── test_parse_bool_yes_no
├── test_parse_bool_true_false
├── test_parse_bool_1_0
├── test_parse_bool_none_returns_default

test_filtering.py
├── test_exclude_by_category
├── test_exclude_by_brand_case_insensitive
├── test_exclude_by_asin
├── test_exclude_by_variation_family
├── test_exclude_by_approval_status
├── test_exclude_by_demand_class
├── test_exclude_by_flag
├── test_multiple_exclusions_report_first_reason
├── test_parameter_filter_min_only
├── test_parameter_filter_max_only
├── test_parameter_filter_min_and_max
├── test_parameter_filter_missing_data_excluded_by_default
├── test_parameter_filter_missing_data_allowed_when_configured
├── test_force_include_overrides_exclusion
├── test_force_include_records_violated_filters
├── test_force_include_brand_restores_all_products
├── test_empty_exclusions_include_everything
├── test_all_products_excluded_returns_empty

test_grouping.py
├── test_group_by_category
├── test_group_by_subcategory
├── test_portfolio_filter_restricts_universes
├── test_null_portfolio_filter_includes_all
├── test_products_without_subcategory_go_to_uncategorised

test_brand_scoring.py
├── test_brand_quality_from_brand_analysis
├── test_brand_quality_computed_from_scratch
├── test_consistency_zero_std_dev
├── test_consistency_at_threshold
├── test_consistency_above_threshold
├── test_revenue_potential_percentile
├── test_revenue_potential_single_brand
├── test_accessibility_average
├── test_accessibility_missing_competition_scores
├── test_breadth_below_saturation
├── test_breadth_at_saturation
├── test_breadth_above_saturation
├── test_risk_profile_all_clean
├── test_risk_profile_mixed
├── test_risk_profile_all_flagged
├── test_composite_score_with_default_weights
├── test_composite_score_with_custom_weights
├── test_weights_sum_validation

test_ranking.py
├── test_sort_by_portfolio_fit_descending
├── test_tie_break_by_brand_quality
├── test_tie_break_by_product_count
├── test_tie_break_by_revenue
├── test_tie_break_by_risk
├── test_tie_break_by_name_alphabetical
├── test_greedy_select_basic
├── test_greedy_select_budget_exhausted
├── test_greedy_select_concentration_limit
├── test_greedy_select_max_brands_reached
├── test_greedy_select_skips_expensive_takes_cheap
├── test_greedy_select_no_eligible_brands
├── test_greedy_select_max_products_per_brand

test_diagnostics.py
├── test_rejection_reason_formatting
├── test_selection_explanation_formatting
├── test_warning_for_low_brand_count
├── test_warning_for_low_budget_utilisation
├── test_warning_for_no_approved_products
├── test_warning_for_force_include_violations
├── test_diagnostic_entry_structure
```

### 10.3 Integration Tests

```
test_workbook_parser.py
├── test_parse_small_workbook_success
├── test_parse_detects_all_required_columns
├── test_parse_handles_missing_brand_analysis
├── test_parse_handles_malformed_workbook
├── test_parse_emoji_sheet_names
├── test_parse_row_counts_match
├── test_metadata_column_stats_accuracy

test_portfolio_engine.py
├── test_full_pipeline_default_config
├── test_full_pipeline_custom_filters
├── test_full_pipeline_category_mode
├── test_full_pipeline_subcategory_mode
├── test_full_pipeline_with_exclusions
├── test_full_pipeline_force_includes
├── test_full_pipeline_infeasible_portfolio
├── test_full_pipeline_all_excluded
├── test_full_pipeline_golden_workbook_exact_winners
├── test_full_pipeline_golden_workbook_summary_metrics

test_portfolio_exporter.py
├── test_export_creates_valid_xlsx
├── test_export_has_overview_sheet
├── test_export_has_portfolio_sheets
├── test_export_has_configuration_sheet
├── test_export_has_diagnostics_sheet
├── test_export_portfolio_sheet_structure
├── test_export_row_counts_match_results
```

### 10.4 Smoke Tests

```
test_api_health.py
├── test_health_returns_200

test_api_workbooks.py
├── test_inspect_valid_file
├── test_inspect_invalid_file_returns_422
├── test_parse_valid_file
├── test_parse_returns_workbook_id
├── test_parse_metadata_has_categories

test_api_portfolios.py
├── test_preview_returns_portfolios
├── test_preview_with_filters
├── test_build_returns_diagnostics
├── test_export_returns_xlsx_bytes
├── test_export_xlsx_opens_with_openpyxl
├── test_invalid_workbook_id_returns_404
```

### 10.5 Golden Test Methodology

The golden test is the most important test. It verifies that the entire pipeline produces the exact expected output for a known input.

**Process to create golden fixture:**
1. Create `golden_workbook.xlsx` with 50 products, carefully chosen distributions
2. Run the portfolio engine manually (or with a verified Python script) with default config
3. Record:
   - Exact list of selected brands per portfolio (by name, in order)
   - Exact portfolio fit scores (to 4 decimal places)
   - Portfolio summary metrics (within ±0.01 tolerance for averages/percentages)
   - Exact rejection reasons for the top 5 rejected brands
4. Save as `golden_expected.json`
5. The test asserts exact brand selection order and summary metrics within tolerance

**Why tolerance-based for summaries but exact for brand selection:**
- Brand selection order must be deterministic (the engine is deterministic by design)
- Summary metrics involve floating-point arithmetic and may have minor rounding differences across platforms

---

## 11. Implementation Order with Acceptance Criteria

### Phase 1: Project Scaffold (~2 hours)

**Tasks:**
1. Create directory structure per Section 3.1
2. Write `pyproject.toml` per Section 3.3
3. Write `main.py` with FastAPI app factory, CORS middleware, and `/health` endpoint
4. Write `config.py` with pydantic-settings
5. Create empty `__init__.py` files
6. Set up pytest configuration in `pyproject.toml`
7. Write `test_api_health.py`

**Acceptance criteria:**
- `uvicorn pcm_engine.main:app` starts without errors
- `GET /api/v1/health` returns 200 with `{"status": "healthy"}`
- `pytest` discovers and runs the health test

### Phase 2: Column Mapping & Type Coercion (~3 hours)

**Tasks:**
1. Implement `core/column_mapping.py` per Section 4
2. Implement `core/type_coercion.py`
3. Write unit tests for both

**Acceptance criteria:**
- All `test_column_mapping.py` tests pass
- All `test_type_coercion.py` tests pass
- Column detection correctly maps the scoring engine's actual Excel headers

### Phase 3: Workbook Parser & Metadata (~4 hours)

**Tasks:**
1. Implement `services/workbook_parser.py` per Section 6.1
2. Implement `services/metadata_builder.py` per Section 6.2
3. Implement `services/workbook_cache.py` per Section 6.3
4. Create `fixtures/small_workbook.xlsx` (50 products, hand-crafted)
5. Implement `api/routes_workbooks.py` with `/inspect` and `/parse` endpoints
6. Write integration tests for parser and smoke tests for API

**Acceptance criteria:**
- `/workbooks/inspect` returns correct structure for the fixture workbook
- `/workbooks/parse` returns metadata with correct category/brand lists
- Column stats (min, max, p5, p95) match hand-computed values within tolerance
- Malformed workbook returns 422 with clear error message
- Workbook is cached and re-usable by workbook_id

### Phase 4: Filtering Engine (~3 hours)

**Tasks:**
1. Implement `core/filtering.py` per Section 7.1
2. Write all `test_filtering.py` tests

**Acceptance criteria:**
- All filtering unit tests pass
- Force includes correctly override exclusions with diagnostic tracking
- Empty exclusion lists include everything
- Missing data handling respects `allow_missing` config

### Phase 5: Brand Scoring & Ranking (~4 hours)

**Tasks:**
1. Implement `core/brand_scoring.py` per Section 7.2
2. Implement `core/ranking.py` per Section 7.3
3. Implement `core/grouping.py`
4. Write all `test_brand_scoring.py` and `test_ranking.py` tests

**Acceptance criteria:**
- All scoring unit tests pass
- Tie-break rules produce deterministic, stable ordering
- Greedy selector respects all constraints (budget, concentration, max_brands)
- Within-universe percentile calculations are correct

### Phase 6: Portfolio Engine Orchestrator (~3 hours)

**Tasks:**
1. Implement `services/portfolio_engine.py` per Section 6.4
2. Implement `core/diagnostics.py`
3. Implement `api/routes_portfolios.py` with `/preview` and `/build` endpoints
4. Create golden workbook and expected output
5. Write integration tests

**Acceptance criteria:**
- Full pipeline test with default config produces correct results
- Golden test passes (exact brand selection, summary metrics within tolerance)
- Diagnostics correctly explain every selection/rejection
- Infeasible portfolios are flagged with clear reasons
- Force includes work end-to-end

### Phase 7: XLSX Exporter (~4 hours)

**Tasks:**
1. Implement `services/portfolio_exporter.py` per Section 9
2. Implement `/portfolios/export` endpoint
3. Write exporter integration tests and smoke tests

**Acceptance criteria:**
- Export produces valid XLSX that opens in Excel/LibreOffice
- All sheets present with correct names
- Row counts match portfolio results
- Formatting applied (conditional formatting, currency, percentage)
- Headers frozen, column widths set

### Phase 8: Documentation (~2 hours)

**Tasks:**
1. Write `docs/api.md` with endpoint specs and examples
2. Write `docs/portfolio-selection.md` mirroring Section 7
3. Write `docs/xlsx-output.md` mirroring Section 9
4. Write `docs/testing.md` with test commands and fixture descriptions
5. Write `README.md` with setup, run, test, and GiantsEye integration notes

**Acceptance criteria:**
- A developer can set up the project from README alone
- API docs include curl examples for every endpoint
- Portfolio selection docs explain every formula and threshold

**Total estimated implementation time: ~25 hours**

---

## 12. Error Taxonomy

| Code | HTTP Status | When |
|------|-------------|------|
| `INVALID_FILE_TYPE` | 422 | Uploaded file is not XLSX |
| `FILE_TOO_LARGE` | 413 | File exceeds 50MB limit |
| `NO_RANKED_PRODUCTS_SHEET` | 422 | Workbook has no recognisable Ranked Products sheet |
| `MISSING_REQUIRED_COLUMNS` | 422 | Required columns not found in workbook |
| `PARSE_ERROR` | 422 | Data parsing failed (corrupt file, wrong format) |
| `WORKBOOK_NOT_FOUND` | 404 | workbook_id not in cache (expired or invalid) |
| `INVALID_WEIGHTS` | 422 | Scoring weights don't sum to 1.0 ± 0.01 |
| `INVALID_PARAMETER_KEY` | 422 | ParameterRange references a column not in the workbook |
| `MIN_EXCEEDS_MAX` | 422 | A ParameterRange has min > max |
| `NO_ELIGIBLE_PRODUCTS` | 200 | All products excluded by filters (returned as warning, not error) |
| `ALL_PORTFOLIOS_INFEASIBLE` | 200 | No portfolio has enough eligible brands (warning, not error) |

All 4xx errors include the full Pydantic validation detail when applicable (field name, value, constraint violated).

---

## 13. Configuration & Environment

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    All settings have sensible defaults. Override via environment variables.
    """
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: list[str] = ["http://localhost:3000"]  # GiantsEye dev server

    # Workbook cache
    cache_ttl_seconds: int = 3600       # 1 hour
    cache_max_entries: int = 5

    # File upload
    max_file_size_mb: int = 50

    # Logging
    log_level: str = "INFO"

    model_config = {"env_prefix": "PCM_"}
```

**Environment variables:**
```bash
PCM_HOST=0.0.0.0
PCM_PORT=8000
PCM_CORS_ORIGINS=["http://localhost:3000","https://giantseye.example.com"]
PCM_CACHE_TTL_SECONDS=3600
PCM_LOG_LEVEL=DEBUG
```

---

## 14. Design Decisions Log

| # | Decision | Rationale | Alternatives Considered |
|---|----------|-----------|------------------------|
| 1 | pcmEngine is stateless (no database) | Analysis engines should be pure functions of input. Presets are a UI concern. | SQLite in pcmEngine — rejected because it couples UI state to the analysis backend |
| 2 | Workbook cached in memory, not on disk | Single-user tool. 50MB max × 5 entries = 250MB max. Simpler than file storage. | Disk cache with file paths — adds complexity for no benefit at this scale |
| 3 | `xlsxwriter` for output, `openpyxl` for input | xlsxwriter produces smaller files with better formatting support; openpyxl can read but its write performance/output quality is lower | Single library for both — neither is ideal at both tasks |
| 4 | No pandas dependency | pcmEngine reads pre-computed data, not raw CSVs. dict + numpy is lighter. | pandas — adds 50MB to install for operations that are simple loops |
| 5 | Brand-only selection for V1 | The 6-factor model is brand-level. ASIN-level selection needs a different model. | Both modes — rejected until ASIN scoring model is defined |
| 6 | Greedy selector, not ILP | Greedy is simpler, debuggable, and near-optimal for the typical problem size (~15-50 brands). ILP adds scipy dependency and complexity. | scipy.optimize.milp — deferred to V2 |
| 7 | p5/p95 for default filter ranges | Works for skewed distributions (revenue, sales). Mean ± σ fails when distributions aren't normal. | Mean ± 1σ — rejected because it produces negative minimums for right-skewed data |
| 8 | Within-universe percentile normalisation | A "top brand" in Grocery shouldn't be penalised because Beauty has higher absolute revenues. | Global normalisation — unfair to small categories |
| 9 | Force includes override all filters | Maximum user control. Diagnostics ensure transparency. | Force includes only override exclusions but still apply parameter filters — too restrictive |
| 10 | Cost-weighted portfolio score | Brands you invest more in should contribute more to the portfolio's aggregate quality. | Equal-weighted mean — misleading when brand costs vary 10x |
| 11 | 4-decimal rounding for tie-break threshold | Prevents floating-point noise from causing non-deterministic ordering. 0.0001 difference is meaningless. | Exact comparison — unstable across platforms |
| 12 | Diagnostic entry per product/brand | "Explainable" is the core design principle. Every decision must have a recorded reason. | Summary-only diagnostics — insufficient for debugging |

---

## Appendix A: GiantsEye Contract Summary

pcmEngine publishes its OpenAPI schema at `GET /api/v1/openapi.json`. GiantsEye should implement matching Zod schemas for:

1. **Upload:** `z.instanceof(File)` with type and size checks (client-side only)
2. **ParseResponse:** Match `WorkbookMetadata` schema from OpenAPI
3. **PreviewRequest / BuildRequest / ExportRequest:** Match request schemas
4. **PreviewResponse / BuildResponse:** Match response schemas
5. **Error shape:** `{ error: { code: string, message: string, details?: object } }`

GiantsEye should NOT send `displayMode` to pcmEngine. The engine always works in raw values. Display formatting is a client concern.

GiantsEye should add UI controls for:
- `budget_per_portfolio`, `purchase_discount`, `moq` (Portfolio Parameters section)
- `max_brands`, `min_brand_product_count`, `max_brand_concentration` (Brand Selection section)
- `min_score`, `min_brand_score` (Quality Thresholds section)
- Scoring weights (Advanced section, collapsed by default)

---

## Appendix B: Differences from Original Build Plan

| Aspect | Original Plan | This Blueprint | Why Changed |
|--------|---------------|----------------|-------------|
| Presets | In pcmEngine with SQLite | In GiantsEye only | Engine should be stateless |
| Column mapping | "Normalize columns" (unspecified) | Exhaustive mapping table + detection algorithm | Must be robust to header variations |
| Scoring math | "Configurable composite priority" | 6-factor model with exact formulas | Can't build without specifying the math |
| Selection mode | Brand or ASIN | Brand only (V1) | No ASIN scoring model defined |
| Default ranges | Unspecified | p5/p95 percentiles | Correct for skewed distributions |
| Diagnostics | "Explain every exclusion" | Structured DiagnosticEntry with enum reasons | Machine-readable, not just human-readable |
| Workbook cache | Not mentioned | In-memory TTL cache with workbook_id | Avoids re-parsing on every request |
| Error handling | Not specified | Full error taxonomy with codes | Consistent, debuggable error responses |
| Dependencies | Not specified | Exact package list with versions | Reproducible builds |
| Test fixtures | "Small fixture workbook" | 3 fixture types + golden expected output | Comprehensive coverage |

---

*End of pcmEngine implementation blueprint.*
