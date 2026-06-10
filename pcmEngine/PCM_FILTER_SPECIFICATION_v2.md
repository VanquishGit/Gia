# PCM Filter Specification v2 — Complete Parameterisation of the Portfolio Universe

**Date:** 2026-06-06  
**Status:** Design specification (v2 — revised)  
**Supersedes:** `PCM_FILTER_SPECIFICATION.md` (v1)  
**Purpose:** Define every filterable data point, its type, grouping, UI behaviour, and integration with the portfolio construction engine.

---

## Revision Notes (v1 → v2)

This revision addresses 13 architectural issues and adds the missing portfolio grouping model:

| # | Issue | Resolution | Section |
|---|-------|-----------|---------|
| 0 | **Missing: Portfolio grouping model** | Added portfolio definition (category vs subcategory) and presentation mode (brand vs ASIN) | §1.5 |
| 1 | Re-aggregation contradiction | **Removed.** Brand/category metrics are immutable (Option A) | §6.3 |
| 2 | Brand filter depends on ASIN filter results | **Removed** cross-dependency. `products_in_dataset` always uses pre-filter counts | §6.2 |
| 3 | Filter metadata endpoint too large | **Split** into `/filter-metadata/numeric` and `/filter-options/{field}` (lazy) | Appendix B |
| 4 | Brand picker scalability | **Added** `brand_search` as primary + server-side search endpoint | Appendix B, §9.2 |
| 5 | Multi-select explosion | **Introduced** cardinality classification (small < 100: load all; large ≥ 100: search only) | §9.5 |
| 6 | Active filter count underspecified | **Defined rule:** one field = one active filter, regardless of bounds set | §9.2 |
| 7 | Range filter loses semantic type | **Added** `field_type` metadata (score, currency, percentage, integer, count) | §7.1, §9.3 |
| 8 | Exclusion tracking explosion | **Simplified:** store only first failing filter per entity + aggregate counts | §8.4 |
| 9 | Column mapping uses display names as IDs | **Replaced** with canonical field IDs; display names mapped at ingestion only | §8.3 |
| 10 | Construction parameters mixed with filters | **Separated** into `PortfolioRequest { filters, construction, portfolio }` | §7.6 |
| 11 | Missing schema versioning | **Added** `schema_version` to presets and requests | §7.6, §9.4 |
| 12 | Missing filter dependency model | **Added** `depends_on` to filter metadata | §9.3 |
| 13 | Over-filtering / empty result problem | **Added** filter impact diagnostics endpoint | Appendix B |

---

## Table of Contents

1. [Design Philosophy](#1-design-philosophy)
2. [Filter Taxonomy](#2-filter-taxonomy)
3. [ASIN-Level Filters](#3-asin-level-filters)
4. [Brand-Level Filters](#4-brand-level-filters)
5. [Category-Level Filters](#5-category-level-filters)
6. [Cross-Level Interaction Logic](#6-cross-level-interaction-logic)
7. [Filter Schema (Pydantic)](#7-filter-schema-pydantic)
8. [Engine Integration](#8-engine-integration)
9. [UI Specification](#9-ui-specification)
10. [Filter Presets](#10-filter-presets)

---

## 1. Design Philosophy

### 1.1 The Keepa Product Finder Model

The filter system follows the Keepa Product Finder paradigm: every quantitative data point in the scoring engine output is exposed as a user-configurable filter with min/max range controls, inclusion/exclusion toggles, or multi-select pickers. The user can combine any number of filters to narrow the portfolio universe before construction begins.

### 1.2 Three-Level Cascade

Filters operate at three levels that cascade downward:

```
Category-Level Filters
    → Filter out entire categories (and all their brands/ASINs)
        Brand-Level Filters
            → Filter out entire brands (and all their ASINs)
                ASIN-Level Filters
                    → Filter individual ASINs
```

**Cascade rule:** If a category is excluded, all brands whose primary category is that category are excluded, and all ASINs in that category are excluded — regardless of ASIN-level filter settings. If a brand is excluded, all ASINs from that brand are excluded. This means higher-level filters always take precedence.

### 1.3 Filter Application Order

The engine applies filters in a **strict one-pass cascade**:

1. **Category-level filters** → produce `eligible_categories`
2. **Brand-level filters** (applied only within `eligible_categories`) → produce `eligible_brands`
3. **ASIN-level filters** (applied only within `eligible_brands` ∩ `eligible_categories`) → produce `eligible_asins`
4. **Portfolio grouping** → split `eligible_asins` into portfolio universes
5. **Construction parameters** → feed portfolio universes to the optimiser

This order is **deterministic and single-pass**. There is no re-aggregation, no iteration, no feedback from later stages to earlier stages. Brand and category metrics are computed once from the full dataset and are **immutable** throughout the pipeline. See §6.3 for rationale.

### 1.4 Filter Types

| Type | UI Control | Schema | Example |
|------|-----------|--------|---------|
| **Range (numeric)** | Dual-handle slider with min/max text inputs | `{min: float \| null, max: float \| null}` | Score: 0.50 – 0.90 |
| **Range (integer)** | Dual-handle slider with min/max text inputs | `{min: int \| null, max: int \| null}` | Products in Dataset: 3 – 50 |
| **Range (percentage)** | Dual-handle slider 0–100 with text inputs | `{min: float \| null, max: float \| null}` | Fee Ratio: 0% – 25% |
| **Range (currency)** | Dual-handle slider with currency text inputs | `{min: float \| null, max: float \| null}` | BB Price: £5.00 – £50.00 |
| **Boolean toggle** | On/Off switch | `bool \| null` | MOQ Pass: Yes |
| **Boolean include/exclude** | Tri-state: Include / Exclude / Any | `"include" \| "exclude" \| null` | PL Flag: Exclude |
| **Multi-select** | Searchable dropdown with checkboxes | `list[str] \| null` | Category: [Beauty, Health] |
| **Single-select enum** | Dropdown | `str \| null` | Demand Class: VOLATILE |
| **Text search** | Search input with contains/exact toggle | `{query: str, mode: "contains" \| "exact"} \| null` | Brand name contains "Nike" |

**Null convention:** `null` on any filter field means "no constraint" (i.e., all values pass).

### 1.5 Portfolio Grouping Model

Before any filtering occurs, the user makes two structural decisions that define how results are organised:

#### Decision 1: Portfolio Universe Definition

**What constitutes a portfolio?** The user selects the grouping level:

| Level | Meaning | Example |
|-------|---------|---------|
| **Category** | All ASINs sharing a root category form one portfolio universe | "Beauty" portfolio, "Health" portfolio |
| **Subcategory** | All ASINs sharing a subcategory form one portfolio universe | "Ground Coffee" portfolio, "Face Creams" portfolio |

This determines the boundaries within which brands are compared and scored. A brand that appears in multiple categories will appear in multiple portfolio universes.

#### Decision 2: Presentation Mode

**How are portfolio constituents presented?** The user selects the analysis granularity:

| Mode | Meaning | Effect |
|------|---------|--------|
| **Brand** | Results are presented at brand level | Brands are scored using the 6-factor model. The user sees a ranked list of brands per portfolio. Selection is at brand level — choosing a brand means investing in its constituent ASINs. Produces a more concentrated result. |
| **ASIN** | Results are presented at individual ASIN level | Individual ASINs are ranked by their final score within each portfolio universe. The user sees a wider spread of individual products. Selection is at ASIN level — each product is evaluated independently. Produces a wider, more diversified result. |

#### Interaction Between Decisions

```
┌─────────────────────────────────────────────────────────┐
│              PORTFOLIO CONFIGURATION                    │
│                                                         │
│  Universe:  ○ Category    ● Subcategory                │
│  Present:   ● Brand       ○ ASIN                       │
│                                                         │
│  Result: "Show me the best brands within each           │
│           subcategory"                                  │
└─────────────────────────────────────────────────────────┘
```

The four combinations:

| Universe | Presentation | Use Case |
|----------|-------------|----------|
| Category + Brand | Best brands per root category | "Which brands dominate Beauty?" — broadest view, fewest portfolios |
| Category + ASIN | Best ASINs per root category | "Which individual products perform best in Beauty?" — broad universe, granular selection |
| Subcategory + Brand | Best brands per subcategory | "Which brands dominate Ground Coffee?" — narrow universe, concentrated selection |
| Subcategory + ASIN | Best ASINs per subcategory | "Which individual coffees perform best?" — narrowest, most granular view |

**Note:** When `presentation_mode = "brand"`, the 6-factor brand scoring model applies. When `presentation_mode = "asin"`, individual ASIN final scores are used directly. Both modes still support all filters at all three levels.

These settings are part of `PortfolioConfig` (§7.6), separate from both filters and construction parameters.

---

## 2. Filter Taxonomy

Filters are organised into collapsible tab groups in the UI. Each group contains filters at one level (ASIN, Brand, or Category) and within a logical domain.

### Overview of All Groups

| # | Group Name | Level | Filters | Description |
|---|-----------|-------|---------|-------------|
| 1 | Scoring & Ranking | ASIN | 9 | Final score, pillar scores, composite, risk multiplier, percentile, band |
| 2 | Demand Metrics | ASIN | 9 | BSR, sales, rank drops, demand class, top seller, winner count, flipability |
| 3 | Competition Metrics | ASIN | 3 | Top seller %, winner count, flipability (shared with demand where dual-purpose) |
| 4 | Economics & Pricing | ASIN | 9 | BB price, price averages, fee ratio, price CV, price floor risk, weight efficiency, revenue |
| 5 | Listing Quality | ASIN | 6 | Rating, rating count, perceived quality, review momentum, A+ content, brand store |
| 6 | Risk Flags | ASIN | 9 | Supply risk, PL flag, heat, unqualified, price war, monopoly, heavy, IP concern, active risk count |
| 7 | Product Identity | ASIN | 11 | Category, subcategory, product family, brand, brand search, title search, fulfillment type, aggregation type, child count, approval status, category rank |
| 8 | Budget & Unit Economics | ASIN | 6 | Est unit cost, max units, MOQ pass, cost for MOQ, budget remaining, variation count |
| 9 | Dataset Context | ASIN | 5 | Dataset sales/revenue share, category avg score, brand avg score, category score delta |
| 10 | Brand Scoring | Brand | 5 | Brand score, avg product score, constituent std dev, best product score, brand rank |
| 11 | Brand Economics | Brand | 4 | Avg BB price, AVF price, avg est cost, dataset revenue share |
| 12 | Brand Composition | Brand | 10 | Products in dataset, dataset product share, primary category, primary category share, top subcategory, top subcategory share, not eligible count, IP concern count, restricted count, brand note |
| 13 | Category Opportunity | Category | 5 | Opportunity score, median score, score std dev, score variance, score IQR |
| 14 | Category Volume | Category | 5 | Products in dataset, dataset product share, avg monthly sales, total revenue, dataset revenue share |
| 15 | Category Economics | Category | 1 | Avg fee ratio % |
| 16 | Category Fulfillment | Category | 4 | FBA count %, FBM count %, FBA sales %, FBM sales % |
| 17 | Category Brands | Category | 8 | Brand count, avg brand score, dominant brand, leading product family, leading subcategory, not eligible/IP/restricted counts |
| 18 | Category Selection | Category | 2 | Include/exclude specific categories |

**Note:** Construction parameters are no longer a filter group — they are a separate concern (see §7.6).

---

## 3. ASIN-Level Filters

Every filter below operates on individual ASIN rows from the Ranked Products sheet. ASINs that fail any active filter are excluded from the portfolio universe.

### 3.1 Scoring & Ranking

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 1 | `final_score` | Final Score | Range (score) | null | 0.00–1.00 |
| 2 | `score_percentile` | Score Percentile | Range (percentage) | null | 0–100, higher = better |
| 3 | `score_band` | Score Band | Multi-select | null | Top 1%, Top 5%, Top 10%, Top 25%, Top 50%, Bottom 50% |
| 4 | `demand_score` | Demand Score | Range (score) | null | Pillar score 0.00–1.00 |
| 5 | `competition_score` | Competition Score | Range (score) | null | Pillar score 0.00–1.00 |
| 6 | `economics_score` | Economics Score | Range (score) | null | Pillar score 0.00–1.00 |
| 7 | `listing_score` | Listing Score | Range (score) | null | Pillar score 0.00–1.00 |
| 8 | `composite_score` | Composite Score | Range (score) | null | Pre-risk composite 0.00–1.00 |
| 9 | `risk_multiplier` | Risk Multiplier | Range (score) | null | 0.00–1.00, lower = more risk |

### 3.2 Demand Metrics

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 10 | `root_bsr` | Root BSR | Range (integer) | null | Lower = more sales |
| 11 | `root_top_pct` | Root Top % | Range (percentage) | null | Lower = better |
| 12 | `sub_top_pct` | Subcategory Top % | Range (percentage) | null | Lower = better |
| 13 | `monthly_sales` | Monthly Sales | Range (integer) | null | Units/month |
| 14 | `monthly_sales_percentile` | Monthly Sales Percentile | Range (percentage) | null | Within dataset |
| 15 | `rank_drops_90d` | Rank Drops (90d) | Range (integer) | null | Count of rank drops |
| 16 | `demand_class` | Demand Class | Multi-select | null | STABLE, STEADY, CYCLICAL, VOLATILE |
| 17 | `sales_change_90d_pct` | Sales Change 90d % | Range (percentage) | null | Positive = growth |
| 18 | `bb_oos_90d_pct` | BB OOS 90d % | Range (percentage) | null | % time out of stock |

### 3.3 Competition Metrics

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 19 | `top_seller_pct` | Top Seller % | Range (percentage) | null | BB share of top seller |
| 20 | `winner_count` | Winner Count | Range (integer) | null | Distinct BB winners |
| 21 | `flipability` | Flipability | Range (score) | null | 0.00–1.00 |

### 3.4 Economics & Pricing

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 22 | `bb_price` | BB Price | Range (currency) | null | Current BB price in £ |
| 23 | `bb_price_90d_avg` | BB Price 90d Avg | Range (currency) | null | 90-day average |
| 24 | `bb_lowest` | BB Lowest Price | Range (currency) | null | All-time low |
| 25 | `wholesale_cost` | Est. Wholesale Cost | Range (currency) | null | 90d avg - 30% |
| 26 | `fee_ratio_pct` | Fee Ratio % | Range (percentage) | null | (FBA + referral) / price |
| 27 | `price_cv_pct` | Price CV % | Range (percentage) | null | Price coefficient of variation |
| 28 | `price_floor_risk_pct` | Price Floor Risk % | Range (percentage) | null | How far current is above historical low |
| 29 | `weight_efficiency` | Weight Efficiency | Range (score) | null | Revenue per kg |
| 30 | `est_revenue` | Est. Monthly Revenue | Range (currency) | null | Price × monthly sales |

### 3.5 Dataset Context

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 31 | `dataset_sales_share_pct` | Dataset Sales Share % | Range (percentage) | null | ASIN's share of total dataset sales |
| 32 | `dataset_revenue_share_pct` | Dataset Revenue Share % | Range (percentage) | null | ASIN's share of total dataset revenue |
| 33 | `category_avg_score` | Category Avg Score | Range (score) | null | Average score in ASIN's category |
| 34 | `brand_avg_score` | Brand Avg Score | Range (score) | null | Average score of ASIN's brand |
| 35 | `category_score_delta` | Category Score Delta | Range (score) | null | ASIN score minus category average |

### 3.6 Listing Quality

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 36 | `rating` | Rating | Range (score) | null | 1.0–5.0 |
| 37 | `rating_count` | Rating Count | Range (integer) | null | Number of reviews |
| 38 | `perceived_quality` | Perceived Quality | Range (score) | null | Derived quality metric |
| 39 | `review_momentum` | Review Momentum | Range (score) | null | Recent review growth |
| 40 | `a_plus_content` | A+ Content | Boolean (include/exclude) | null | Has A+ content |
| 41 | `brand_store` | Brand Store | Boolean (include/exclude) | null | Has brand store |

### 3.7 Risk Flags

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 42 | `supply_risk` | Supply Risk | Boolean (include/exclude) | null | Flagged for supply concerns |
| 43 | `pl_flag` | Private Label Flag | Boolean (include/exclude) | null | Suspected PL product |
| 44 | `heat_sensitive` | Heat Sensitive | Boolean (include/exclude) | null | Heat-sensitive product |
| 45 | `unqualified_bb` | Unqualified BB | Boolean (include/exclude) | null | BB seller appears unqualified |
| 46 | `price_war` | Price War | Boolean (include/exclude) | null | Evidence of price competition |
| 47 | `bb_monopoly` | BB Monopoly | Boolean (include/exclude) | null | Single seller dominates BB |
| 48 | `heavy_item` | Heavy Item | Boolean (include/exclude) | null | Weight exceeds threshold |
| 49 | `ip_concern` | IP Concern | Boolean (include/exclude) | null | Potential IP/trademark issues |
| 50 | `active_risk_flag_count` | Active Risk Flags | Range (integer) | null | Total number of active risk flags |

### 3.8 Product Identity

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 51 | `category` | Category | Multi-select | null | Root category (see §9.5 for cardinality) |
| 52 | `subcategory` | Subcategory | Multi-select | null | Depends on `category` |
| 53 | `product_family` | Product Family | Multi-select | null | Depends on `category` |
| 54 | `brand` | Brand | Multi-select | null | Large cardinality — search only (see §9.5) |
| 55 | `brand_search` | Brand Search | Text search | null | Primary brand lookup for large datasets |
| 56 | `title_search` | Title Search | Text search | null | Search within product title |
| 57 | `bb_fulfillment_type` | BB Fulfillment Type | Multi-select | null | FBA, FBM |
| 58 | `aggregation_type` | Aggregation Type | Multi-select | null | Parent, Child, Standalone |
| 59 | `child_count` | Child Count | Range (integer) | null | Number of child variations |
| 60 | `approval_status` | Approval Status | Multi-select | null | Approved, Restricted, etc. |
| 61 | `category_rank` | Category Rank | Range (integer) | null | Rank within category |

### 3.9 Budget & Unit Economics

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 62 | `est_unit_cost` | Est. Unit Cost | Range (currency) | null | Estimated wholesale cost per unit |
| 63 | `max_units` | Max Units | Range (integer) | null | Max units affordable within budget |
| 64 | `moq_pass` | MOQ Pass | Boolean toggle | null | Can afford minimum order quantity |
| 65 | `cost_for_moq` | Cost for MOQ | Range (currency) | null | Total cost for MOQ units |
| 66 | `budget_remaining` | Budget Remaining | Range (currency) | null | Budget left after MOQ purchase |
| 67 | `variation_count` | Variation Count | Range (integer) | null | Number of child variations |

---

## 4. Brand-Level Filters

Brand-level filters operate on the Brand Analysis aggregation. When a brand fails a brand-level filter, **all ASINs from that brand are excluded** from the portfolio universe. These filters use the **immutable** brand-level aggregated metrics computed from the full dataset (not from post-filtered ASINs — see §6.3).

### 4.1 Brand Scoring

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 68 | `brand_score` | Brand Score | Range (score) | null | Composite brand quality score |
| 69 | `avg_product_score` | Avg Product Score | Range (score) | null | Mean final score of brand's ASINs |
| 70 | `constituent_std_dev` | Constituent Std Dev | Range (score) | null | Score variation within brand (lower = more consistent) |
| 71 | `best_product_score` | Best Product Score | Range (score) | null | Highest-scoring ASIN in brand |
| 72 | `brand_rank` | Brand Rank | Range (integer) | null | Rank among all brands |

### 4.2 Brand Economics

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 73 | `avg_bb_price` | Avg BB Price | Range (currency) | null | Average BB price across brand's ASINs |
| 74 | `avf_price` | AVF Price | Range (currency) | null | Average fulfilled price |
| 75 | `avg_est_cost` | Avg Est Cost | Range (currency) | null | Average estimated wholesale cost |
| 76 | `brand_dataset_revenue_share_pct` | Dataset Revenue Share % | Range (percentage) | null | Brand's share of total dataset revenue |

### 4.3 Brand Composition

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 77 | `products_in_dataset` | Products in Dataset | Range (integer) | null | Count of brand's ASINs in dataset (pre-filter, immutable) |
| 78 | `dataset_product_share_pct` | Dataset Product Share % | Range (percentage) | null | Brand's share of total ASINs |
| 79 | `primary_category` | Primary Category | Multi-select | null | Brand's dominant category |
| 80 | `primary_category_share_pct` | Primary Category Share % | Range (percentage) | null | % of brand's products in primary category |
| 81 | `top_subcategory` | Top Subcategory | Multi-select | null | Brand's dominant subcategory |
| 82 | `top_subcategory_share_pct` | Top Subcategory Share % | Range (percentage) | null | % of brand's products in top subcategory |
| 83 | `not_eligible_count` | Not Eligible Count | Range (integer) | null | ASINs marked not eligible |
| 84 | `ip_concern_count` | IP Concern Count | Range (integer) | null | ASINs with IP concerns |
| 85 | `restricted_count` | Restricted Count | Range (integer) | null | ASINs that are restricted/gated |
| 86 | `brand_note` | Brand Note | Multi-select | null | Brand-level notes/flags |

---

## 5. Category-Level Filters

Category-level filters operate on the Category Metrics aggregation. When a category fails, **all brands and ASINs in that category** are excluded. Metrics are **immutable** — computed from the full dataset.

### 5.1 Category Opportunity

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 87 | `opportunity_score` | Opportunity Score | Range (score) | null | Composite category opportunity |
| 88 | `median_score` | Median Score | Range (score) | null | Median ASIN score in category |
| 89 | `score_std_dev` | Score Std Dev | Range (score) | null | Score dispersion |
| 90 | `score_variance` | Score Variance | Range (score) | null | Score variance |
| 91 | `score_iqr` | Score IQR | Range (score) | null | Interquartile range of scores |

### 5.2 Category Volume & Revenue

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 92 | `cat_products_in_dataset` | Products in Dataset | Range (integer) | null | ASINs in category (pre-filter) |
| 93 | `cat_dataset_product_share_pct` | Dataset Product Share % | Range (percentage) | null | Category's share of total ASINs |
| 94 | `avg_monthly_sales` | Avg Monthly Sales | Range (integer) | null | Mean monthly sales in category |
| 95 | `total_revenue` | Total Revenue | Range (currency) | null | Sum of revenue in category |
| 96 | `cat_dataset_revenue_share_pct` | Dataset Revenue Share % | Range (percentage) | null | Category's share of total revenue |

### 5.3 Category Economics

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 97 | `avg_fee_ratio_pct` | Avg Fee Ratio % | Range (percentage) | null | Mean fee ratio in category |

### 5.4 Category Fulfillment Mix

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 98 | `fba_count_pct` | FBA Count % | Range (percentage) | null | % of ASINs using FBA |
| 99 | `fbm_count_pct` | FBM Count % | Range (percentage) | null | % of ASINs using FBM |
| 100 | `fba_sales_pct` | FBA Sales % | Range (percentage) | null | % of sales from FBA ASINs |
| 101 | `fbm_sales_pct` | FBM Sales % | Range (percentage) | null | % of sales from FBM ASINs |

### 5.5 Category Brand Landscape

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 102 | `brand_count` | Brand Count | Range (integer) | null | Distinct brands in category |
| 103 | `avg_brand_score` | Avg Brand Score | Range (score) | null | Mean brand score in category |
| 104 | `dominant_brand` | Dominant Brand | Multi-select | null | Highest-share brand (large cardinality — search only) |
| 105 | `leading_product_family` | Leading Product Family | Multi-select | null | Top product family (large cardinality — search only) |
| 106 | `leading_subcategory` | Leading Subcategory | Multi-select | null | Top subcategory (large cardinality — search only) |
| 107 | `cat_not_eligible_count` | Not Eligible Count | Range (integer) | null | ASINs not eligible in category |
| 108 | `cat_ip_concern_count` | IP Concern Count | Range (integer) | null | ASINs with IP concerns |
| 109 | `cat_restricted_count` | Restricted Count | Range (integer) | null | Restricted ASINs in category |

### 5.6 Category Selection

| # | Field ID | Display Name | Type | Default | Notes |
|---|----------|-------------|------|---------|-------|
| 110 | `category_include` | Include Categories | Multi-select | null | Explicitly include these categories |
| 111 | `category_exclude` | Exclude Categories | Multi-select | null | Explicitly exclude these categories |

---

## 6. Cross-Level Interaction Logic

### 6.1 How Levels Interact

The three levels create a **funnel** that progressively narrows the portfolio universe:

```
Full Dataset (all ASINs from scoring engine)
    │
    ├── Category Filters applied → eligible_categories
    │       Only categories passing ALL category-level filters survive
    │
    ├── Brand Filters applied (within eligible_categories) → eligible_brands
    │       Only brands passing ALL brand-level filters survive
    │       Brand's primary category must be in eligible_categories
    │
    ├── ASIN Filters applied (within eligible_brands ∩ eligible_categories) → eligible_asins
    │       Only ASINs passing ALL ASIN-level filters survive
    │       ASIN's category must be in eligible_categories
    │       ASIN's brand must be in eligible_brands
    │
    └── Portfolio Grouping + Construction
            eligible_asins split into portfolio universes (by category or subcategory)
            then ranked (by brand or ASIN) and fed to the optimiser
```

### 6.2 Derived/Contextual Filter Interactions

Some powerful filter combinations require cross-level awareness. **All metrics used in filtering are pre-computed from the full dataset and immutable.** There is no cross-dependency between filter stages.

| Scenario | Filters Used | Behaviour |
|----------|-------------|-----------|
| "Only brands with 3+ products in the dataset" | `products_in_dataset` ≥ 3 | Uses pre-filter count (immutable). This count does NOT change based on ASIN filters. |
| "Categories where FBA dominates" | `fba_sales_pct` ≥ 70% | Excludes categories; all brands/ASINs in those categories go too |
| "Brands with consistent quality" | `constituent_std_dev` ≤ 0.10 | Keeps only brands whose products score within a tight band |
| "Cheap categories only" | `avg_fee_ratio_pct` ≤ 20% | Excludes expensive-fee categories |
| "Focus on a specific brand's category" | `primary_category` = "Beauty" + `brand_score` ≥ 0.55 | Cross-level: brand filter uses category identity |
| "Exclude PL and IP risk" | `pl_flag` = Exclude + `ip_concern` = Exclude | ASIN-level: removes individual products |
| "Only FBA-fulfilled in FBA-dominant categories" | `fba_sales_pct` ≥ 60% + `bb_fulfillment_type` = FBA | Category + ASIN level combination |

**Clarification on `products_in_dataset`:** This always reflects the **pre-filter** count from the full dataset. If Brand A has 10 products in the original dataset, `products_in_dataset = 10` regardless of how many survive ASIN filters. This is a deliberate design choice to keep the cascade deterministic (see §6.3).

### 6.3 Immutable Metrics — No Re-aggregation

**Design decision (v2): Brand and category metrics are immutable throughout the filter pipeline.**

In v1, the specification included a `re_aggregate_after_asin_filters` toggle that would recalculate brand/category metrics from surviving ASINs. This has been **removed** because it creates a semantic contradiction:

**The problem:**
- Brand A has ASINs A1 (0.8), A2 (0.8), A3 (0.2) → Brand score = 0.6
- User sets `brand_score.min = 0.55` → Brand A passes (0.6 ≥ 0.55)
- User sets `final_score.min = 0.7` → ASIN A3 removed
- Re-aggregation would change brand score to (0.8 + 0.8) / 2 = 0.8
- The brand score used for filtering (0.6) no longer matches the displayed score (0.8)

This is a **semantic inconsistency**: the brand filter executed against a score that no longer exists after the pipeline completes.

**The solution:** All metrics at every level are computed once from the full dataset and never change. The filter pipeline is a strict one-pass cascade:

```
Category metrics (immutable) → Category filters
Brand metrics (immutable)    → Brand filters  
ASIN metrics (immutable)     → ASIN filters
```

**Consequences:**
- `products_in_dataset` for a brand always reflects the original count, not the filtered count
- Brand scores always reflect all constituent products, not just the survivors
- Category revenue always reflects the full category, not the filtered subset
- The UI can optionally show "X of Y products passing" as supplementary info, but the filter metrics themselves don't change

This ensures the pipeline is **deterministic, order-independent within a level, and debuggable**: if a brand passes the brand filter, it always passes, regardless of what ASIN filters are active.

### 6.4 Post-Filter Counts (Live Feedback)

The engine returns counts at each level after filtering:

```json
{
    "filter_summary": {
        "total_asins": 2431,
        "eligible_categories": 18,
        "excluded_categories": 2,
        "eligible_brands": 847,
        "excluded_brands": 474,
        "eligible_asins": 1203,
        "excluded_asins": 1228,
        "eligible_asins_pct": 49.5
    }
}
```

---

## 7. Filter Schema (Pydantic)

### 7.1 Base Types

```python
from enum import Enum
from typing import Optional, Literal
from pydantic import BaseModel, Field


SCHEMA_VERSION = "1.0"


class BooleanFilter(str, Enum):
    INCLUDE = "include"
    EXCLUDE = "exclude"
    ANY = "any"


class RangeFilter(BaseModel):
    """Numeric range filter. Null on either bound means unbounded."""
    min: Optional[float] = None
    max: Optional[float] = None


class IntRangeFilter(BaseModel):
    """Integer range filter."""
    min: Optional[int] = None
    max: Optional[int] = None


class TextSearchFilter(BaseModel):
    """Text search with mode."""
    query: str
    mode: Literal["contains", "exact", "starts_with"] = "contains"


class FieldType(str, Enum):
    """Semantic type for rendering — transport is always RangeFilter."""
    SCORE = "score"           # 0.00–1.00, no unit
    CURRENCY = "currency"     # £ symbol, 2 decimal places
    PERCENTAGE = "percentage" # % suffix, 0–100
    INTEGER = "integer"       # whole numbers, no decimals
    COUNT = "count"           # non-negative integers
```

### 7.2 ASIN-Level Filter Schema

```python
class ScoringFilters(BaseModel):
    final_score: Optional[RangeFilter] = None
    score_percentile: Optional[RangeFilter] = None
    score_band: Optional[list[str]] = None
    demand_score: Optional[RangeFilter] = None
    competition_score: Optional[RangeFilter] = None
    economics_score: Optional[RangeFilter] = None
    listing_score: Optional[RangeFilter] = None
    composite_score: Optional[RangeFilter] = None
    risk_multiplier: Optional[RangeFilter] = None


class DemandFilters(BaseModel):
    root_bsr: Optional[IntRangeFilter] = None
    root_top_pct: Optional[RangeFilter] = None
    sub_top_pct: Optional[RangeFilter] = None
    monthly_sales: Optional[IntRangeFilter] = None
    monthly_sales_percentile: Optional[RangeFilter] = None
    rank_drops_90d: Optional[IntRangeFilter] = None
    demand_class: Optional[list[str]] = None
    sales_change_90d_pct: Optional[RangeFilter] = None
    bb_oos_90d_pct: Optional[RangeFilter] = None


class CompetitionFilters(BaseModel):
    top_seller_pct: Optional[RangeFilter] = None
    winner_count: Optional[IntRangeFilter] = None
    flipability: Optional[RangeFilter] = None


class EconomicsFilters(BaseModel):
    bb_price: Optional[RangeFilter] = None
    bb_price_90d_avg: Optional[RangeFilter] = None
    bb_lowest: Optional[RangeFilter] = None
    wholesale_cost: Optional[RangeFilter] = None
    fee_ratio_pct: Optional[RangeFilter] = None
    price_cv_pct: Optional[RangeFilter] = None
    price_floor_risk_pct: Optional[RangeFilter] = None
    weight_efficiency: Optional[RangeFilter] = None
    est_revenue: Optional[RangeFilter] = None


class DatasetContextFilters(BaseModel):
    dataset_sales_share_pct: Optional[RangeFilter] = None
    dataset_revenue_share_pct: Optional[RangeFilter] = None
    category_avg_score: Optional[RangeFilter] = None
    brand_avg_score: Optional[RangeFilter] = None
    category_score_delta: Optional[RangeFilter] = None


class ListingFilters(BaseModel):
    rating: Optional[RangeFilter] = None
    rating_count: Optional[IntRangeFilter] = None
    perceived_quality: Optional[RangeFilter] = None
    review_momentum: Optional[RangeFilter] = None
    a_plus_content: Optional[BooleanFilter] = None
    brand_store: Optional[BooleanFilter] = None


class RiskFilters(BaseModel):
    supply_risk: Optional[BooleanFilter] = None
    pl_flag: Optional[BooleanFilter] = None
    heat_sensitive: Optional[BooleanFilter] = None
    unqualified_bb: Optional[BooleanFilter] = None
    price_war: Optional[BooleanFilter] = None
    bb_monopoly: Optional[BooleanFilter] = None
    heavy_item: Optional[BooleanFilter] = None
    ip_concern: Optional[BooleanFilter] = None
    active_risk_flag_count: Optional[IntRangeFilter] = None


class IdentityFilters(BaseModel):
    category: Optional[list[str]] = None
    subcategory: Optional[list[str]] = None
    product_family: Optional[list[str]] = None
    brand: Optional[list[str]] = None
    brand_search: Optional[TextSearchFilter] = None
    title_search: Optional[TextSearchFilter] = None
    bb_fulfillment_type: Optional[list[str]] = None
    aggregation_type: Optional[list[str]] = None
    child_count: Optional[IntRangeFilter] = None
    approval_status: Optional[list[str]] = None
    category_rank: Optional[IntRangeFilter] = None


class BudgetFilters(BaseModel):
    est_unit_cost: Optional[RangeFilter] = None
    max_units: Optional[IntRangeFilter] = None
    moq_pass: Optional[bool] = None
    cost_for_moq: Optional[RangeFilter] = None
    budget_remaining: Optional[RangeFilter] = None
    variation_count: Optional[IntRangeFilter] = None


class AsinFilters(BaseModel):
    """All ASIN-level filters combined."""
    scoring: Optional[ScoringFilters] = None
    demand: Optional[DemandFilters] = None
    competition: Optional[CompetitionFilters] = None
    economics: Optional[EconomicsFilters] = None
    dataset_context: Optional[DatasetContextFilters] = None
    listing: Optional[ListingFilters] = None
    risk: Optional[RiskFilters] = None
    identity: Optional[IdentityFilters] = None
    budget: Optional[BudgetFilters] = None
```

### 7.3 Brand-Level Filter Schema

```python
class BrandScoringFilters(BaseModel):
    brand_score: Optional[RangeFilter] = None
    avg_product_score: Optional[RangeFilter] = None
    constituent_std_dev: Optional[RangeFilter] = None
    best_product_score: Optional[RangeFilter] = None
    brand_rank: Optional[IntRangeFilter] = None


class BrandEconomicsFilters(BaseModel):
    avg_bb_price: Optional[RangeFilter] = None
    avf_price: Optional[RangeFilter] = None
    avg_est_cost: Optional[RangeFilter] = None
    brand_dataset_revenue_share_pct: Optional[RangeFilter] = None


class BrandCompositionFilters(BaseModel):
    products_in_dataset: Optional[IntRangeFilter] = None
    dataset_product_share_pct: Optional[RangeFilter] = None
    primary_category: Optional[list[str]] = None
    primary_category_share_pct: Optional[RangeFilter] = None
    top_subcategory: Optional[list[str]] = None
    top_subcategory_share_pct: Optional[RangeFilter] = None
    not_eligible_count: Optional[IntRangeFilter] = None
    ip_concern_count: Optional[IntRangeFilter] = None
    restricted_count: Optional[IntRangeFilter] = None
    brand_note: Optional[list[str]] = None


class BrandFilters(BaseModel):
    """All brand-level filters combined."""
    scoring: Optional[BrandScoringFilters] = None
    economics: Optional[BrandEconomicsFilters] = None
    composition: Optional[BrandCompositionFilters] = None
```

### 7.4 Category-Level Filter Schema

```python
class CategoryOpportunityFilters(BaseModel):
    opportunity_score: Optional[RangeFilter] = None
    median_score: Optional[RangeFilter] = None
    score_std_dev: Optional[RangeFilter] = None
    score_variance: Optional[RangeFilter] = None
    score_iqr: Optional[RangeFilter] = None


class CategoryVolumeFilters(BaseModel):
    cat_products_in_dataset: Optional[IntRangeFilter] = None
    cat_dataset_product_share_pct: Optional[RangeFilter] = None
    avg_monthly_sales: Optional[IntRangeFilter] = None
    total_revenue: Optional[RangeFilter] = None
    cat_dataset_revenue_share_pct: Optional[RangeFilter] = None


class CategoryEconomicsFilters(BaseModel):
    avg_fee_ratio_pct: Optional[RangeFilter] = None


class CategoryFulfillmentFilters(BaseModel):
    fba_count_pct: Optional[RangeFilter] = None
    fbm_count_pct: Optional[RangeFilter] = None
    fba_sales_pct: Optional[RangeFilter] = None
    fbm_sales_pct: Optional[RangeFilter] = None


class CategoryBrandFilters(BaseModel):
    brand_count: Optional[IntRangeFilter] = None
    avg_brand_score: Optional[RangeFilter] = None
    dominant_brand: Optional[list[str]] = None
    leading_product_family: Optional[list[str]] = None
    leading_subcategory: Optional[list[str]] = None
    cat_not_eligible_count: Optional[IntRangeFilter] = None
    cat_ip_concern_count: Optional[IntRangeFilter] = None
    cat_restricted_count: Optional[IntRangeFilter] = None


class CategorySelectionFilter(BaseModel):
    include: Optional[list[str]] = None
    exclude: Optional[list[str]] = None


class CategoryFilters(BaseModel):
    """All category-level filters combined."""
    opportunity: Optional[CategoryOpportunityFilters] = None
    volume: Optional[CategoryVolumeFilters] = None
    economics: Optional[CategoryEconomicsFilters] = None
    fulfillment: Optional[CategoryFulfillmentFilters] = None
    brands: Optional[CategoryBrandFilters] = None
    selection: Optional[CategorySelectionFilter] = None
```

### 7.5 Construction Parameters

```python
class ConstructionParameters(BaseModel):
    """Portfolio construction parameters — SEPARATE from filters."""
    budget: float = Field(default=2000.0, gt=0, description="Total investment budget in £")
    purchase_discount: float = Field(default=0.30, ge=0, le=1, description="Expected wholesale discount (0.30 = 30% off retail)")
    moq: int = Field(default=10, ge=1, description="Minimum order quantity per ASIN")
    max_concentration_pct: float = Field(default=40.0, ge=0, le=100, description="Max % of budget in a single ASIN")
    max_asins_per_brand: Optional[int] = Field(default=None, ge=1, description="Cap on ASINs from one brand")
    min_brands: Optional[int] = Field(default=None, ge=1, description="Minimum brand diversity")
    max_asins_total: Optional[int] = Field(default=None, ge=1, description="Maximum ASINs in portfolio")
    min_asins_total: Optional[int] = Field(default=None, ge=1, description="Minimum ASINs in portfolio")
    max_categories: Optional[int] = Field(default=None, ge=1, description="Maximum category spread")
    min_categories: Optional[int] = Field(default=None, ge=1, description="Minimum category diversity")
```

### 7.6 Portfolio Configuration & Master Request

Construction parameters, portfolio grouping, and filters are **three separate concerns**:

```python
class PortfolioConfig(BaseModel):
    """Structural portfolio decisions — how results are grouped and presented."""
    portfolio_level: Literal["category", "subcategory"] = "category"
    presentation_mode: Literal["brand", "asin"] = "brand"


class PortfolioRequest(BaseModel):
    """
    Complete request sent from GiantsEye to pcmEngine.
    
    Three separate concerns:
    1. filters — what to include/exclude
    2. portfolio — how to group and present results
    3. construction — optimiser constraints
    
    Schema version is included for forward compatibility.
    """
    schema_version: str = Field(default=SCHEMA_VERSION, description="Schema version for forward compatibility")
    filters: Optional[PortfolioFilterSet] = None
    portfolio: Optional[PortfolioConfig] = None
    construction: Optional[ConstructionParameters] = None


class PortfolioFilterSet(BaseModel):
    """All filters across all levels."""
    asin_filters: Optional[AsinFilters] = None
    brand_filters: Optional[BrandFilters] = None
    category_filters: Optional[CategoryFilters] = None
```

**Migration from v1:** The old `PortfolioFilterConfig` (which combined filters + construction + re-aggregation toggle) is replaced by `PortfolioRequest` with three distinct sub-objects. The `re_aggregate_after_asin_filters` toggle is removed entirely.

---

## 8. Engine Integration

### 8.1 Filter Application Pipeline

```python
def apply_filters(
    ranked_products: pd.DataFrame,
    brand_analysis: pd.DataFrame,
    category_metrics: pd.DataFrame,
    request: PortfolioRequest
) -> FilterResult:
    """
    Master filter pipeline. Returns eligible ASINs + diagnostics.
    
    Strict one-pass cascade — no re-aggregation, no iteration.
    
    Steps:
    1. Apply category-level filters to category_metrics → eligible_categories
    2. Apply brand-level filters to brand_analysis (within eligible_categories) → eligible_brands
    3. Apply ASIN-level filters to ranked_products (within eligible scope) → eligible_asins
    4. Return eligible_asins + filter_summary + exclusion_counts
    
    All metrics are immutable throughout — computed once from the full dataset.
    """
    pass
```

### 8.2 Individual Filter Application

Each filter group has a dedicated applicator function:

```python
def apply_range_filter(series: pd.Series, f: Optional[RangeFilter]) -> pd.Series:
    """Returns boolean mask. True = passes filter."""
    if f is None:
        return pd.Series(True, index=series.index)
    mask = pd.Series(True, index=series.index)
    if f.min is not None:
        mask &= series >= f.min
    if f.max is not None:
        mask &= series <= f.max
    return mask

def apply_boolean_filter(series: pd.Series, f: Optional[BooleanFilter]) -> pd.Series:
    """Boolean filter: include/exclude/any."""
    if f is None or f == BooleanFilter.ANY:
        return pd.Series(True, index=series.index)
    if f == BooleanFilter.INCLUDE:
        return series.isin(["Yes", True, 1, "Y"])
    if f == BooleanFilter.EXCLUDE:
        return ~series.isin(["Yes", True, 1, "Y"])
    return pd.Series(True, index=series.index)

def apply_multiselect_filter(series: pd.Series, values: Optional[list[str]]) -> pd.Series:
    """Multi-select: if non-null, only matching values pass."""
    if values is None or len(values) == 0:
        return pd.Series(True, index=series.index)
    return series.isin(values)
```

### 8.3 Canonical Field ID Registry

**v2 change:** The engine uses canonical field IDs internally and **never** uses workbook display names as identifiers. Display names are mapped to canonical IDs during ingestion only.

This protects against workbook column renames — if the scoring engine changes `"BB Price"` to `"Buy Box Price"`, only the ingestion mapping needs updating.

```python
# Canonical field IDs → workbook column display names
# This mapping is used ONLY during ingestion to normalise column names.
# After ingestion, all internal references use the canonical field ID (left side).

ASIN_INGESTION_MAP = {
    # --- Scoring ---
    "final_score":                "Score",
    "score_percentile":           "Score Percentile %",
    "demand_score":               "Demand",
    "competition_score":          "Competition",
    "economics_score":            "Economics",
    "listing_score":              "Listing",
    "composite_score":            "Composite",
    "risk_multiplier":            "Risk Multiplier",
    
    # --- Demand ---
    "root_bsr":                   "Root BSR",
    "root_top_pct":               "Root Top %",
    "sub_top_pct":                "Sub Top %",
    "monthly_sales":              "Monthly Sales",
    "monthly_sales_percentile":   "Monthly Sales Percentile %",
    "rank_drops_90d":             "Rank Drops 90d",
    "demand_class":               "Demand Class",
    "sales_change_90d_pct":       "Sales Change 90d%",
    "bb_oos_90d_pct":             "BB OOS 90d%",
    
    # --- Competition ---
    "top_seller_pct":             "Top Seller %",
    "winner_count":               "Winner Count",
    "flipability":                "Flipability",
    
    # --- Economics ---
    "bb_price":                   "BB Price",
    "bb_price_90d_avg":           "BB Price 90d Avg",
    "bb_lowest":                  "BB Lowest",
    "wholesale_cost":             "Wholesale Cost (90d Avg - 30%)",
    "fee_ratio_pct":              "Fee Ratio %",
    "price_cv_pct":               "Price CV %",
    "price_floor_risk_pct":       "Price Floor %",
    "weight_efficiency":          "Weight Efficiency",
    "est_revenue":                "Total Est Revenue",
    
    # --- Dataset Context ---
    "dataset_sales_share_pct":    "Dataset Sales Share %",
    "dataset_revenue_share_pct":  "Dataset Revenue Share %",
    "category_avg_score":         "Category Avg Score",
    "brand_avg_score":            "Brand Avg Score",
    "category_score_delta":       "Category Score Delta",
    
    # --- Listing ---
    "rating":                     "Rating",
    "rating_count":               "Rating Count",
    "perceived_quality":          "Perceived Quality",
    "review_momentum":            "Review Momentum",
    "a_plus_content":             "A+ Content",
    "brand_store":                "Brand Store",
    
    # --- Risk ---
    "supply_risk":                "Supply Risk",
    "pl_flag":                    "PL Flag",
    "heat_sensitive":             "Heat",
    "unqualified_bb":             "Unqualified",
    "price_war":                  "Price War",
    "bb_monopoly":                "Monopoly",
    "heavy_item":                 "Heavy",
    "ip_concern":                 "IP Concern Y/N",
    
    # --- Identity ---
    "category":                   "Category",
    "subcategory":                "Subcategory",
    "product_family":             "Product Family",
    "brand":                      "Brand",
    "bb_fulfillment_type":        "BB Fulfillment Type",
    "aggregation_type":           "Aggregation Type",
    "child_count":                "Child Count",
    "approval_status":            "Approval Status",
    "category_rank":              "Category Rank",
    
    # --- Budget ---
    "est_unit_cost":              "Est Unit Cost",
    "max_units":                  "Max Units",
    "moq_pass":                   "MOQ Pass",
    "cost_for_moq":               "Cost for MOQ",
    "budget_remaining":           "Budget Remaining",
    "variation_count":            "Children",
}

BRAND_INGESTION_MAP = {
    "brand_score":                      "Brand Score",
    "avg_product_score":                "Avg Product Score",
    "constituent_std_dev":              "Constituent Score Std Dev",
    "best_product_score":               "Best Product Score",
    "brand_rank":                       "Rank",
    "avg_bb_price":                     "Avg BB Price",
    "avf_price":                        "AVF Price",
    "avg_est_cost":                     "Avg Est Cost 30%",
    "brand_dataset_revenue_share_pct":  "Dataset Revenue Share %",
    "products_in_dataset":              "Products in Dataset",
    "dataset_product_share_pct":        "Dataset Product Share %",
    "primary_category":                 "Primary Category",
    "primary_category_share_pct":       "Primary Category Share %",
    "top_subcategory":                  "Top Subcategory",
    "top_subcategory_share_pct":        "Top Subcategory Share %",
    "not_eligible_count":               "Not Eligible Count",
    "ip_concern_count":                 "IP Concern Count",
    "restricted_count":                 "Restricted Count",
    "brand_note":                       "Brand Note",
}

CATEGORY_INGESTION_MAP = {
    "opportunity_score":                "Opportunity Score",
    "median_score":                     "Median Score",
    "score_std_dev":                    "Score Std Dev",
    "score_variance":                   "Score Variance",
    "score_iqr":                        "Score IQR",
    "cat_products_in_dataset":          "Products in Dataset",
    "cat_dataset_product_share_pct":    "Dataset Product Share %",
    "avg_monthly_sales":               "Avg Monthly Sales",
    "total_revenue":                    "Total Revenue",
    "cat_dataset_revenue_share_pct":    "Dataset Revenue Share %",
    "avg_fee_ratio_pct":               "Avg Fee Ratio %",
    "fba_count_pct":                    "FBA Count %",
    "fbm_count_pct":                    "FBM Count %",
    "fba_sales_pct":                    "FBA Sales %",
    "fbm_sales_pct":                    "FBM Sales %",
    "brand_count":                      "Brand Count",
    "avg_brand_score":                  "Avg Brand Score",
    "dominant_brand":                   "Dominant Brand",
    "leading_product_family":           "Leading Product Family",
    "leading_subcategory":              "Leading Subcategory",
    "cat_not_eligible_count":           "Not Eligible Count",
    "cat_ip_concern_count":             "IP Concern Count",
    "cat_restricted_count":             "Restricted Count",
}
```

**Ingestion process:**

```python
def normalise_columns(df: pd.DataFrame, ingestion_map: dict[str, str]) -> pd.DataFrame:
    """
    Renames workbook display-name columns to canonical field IDs.
    Called once during workbook load. After this, all code uses canonical IDs.
    """
    reverse_map = {display: canonical for canonical, display in ingestion_map.items()}
    return df.rename(columns=reverse_map)
```

### 8.4 Exclusion Tracking

**v2 change:** Exclusion tracking is simplified to avoid the explosion problem. Instead of storing a full `ExclusionReason` for every excluded entity × every failing filter, the engine stores:

1. **Per entity:** Only the **first** failing filter (the one that actually caused exclusion in the cascade).
2. **Aggregate counts:** A summary of how many entities each filter excluded.

```python
class ExclusionRecord(BaseModel):
    """Lightweight exclusion record — one per excluded entity."""
    entity_id: str          # ASIN, brand name, or category name
    entity_type: Literal["asin", "brand", "category"]
    excluded_by: str        # canonical field ID of the first failing filter
    filter_value: str       # "min: 0.5" or "exclude"
    actual_value: str       # "0.42" or "Yes"


class ExclusionSummary(BaseModel):
    """Aggregate counts — how many entities each filter excluded."""
    counts: dict[str, int]  # canonical field ID → count of entities excluded
    # Example: {"pl_flag": 1302, "final_score": 5520, "brand_score": 47}


class FilterResult(BaseModel):
    eligible_asins: list[str]
    eligible_brands: list[str]
    eligible_categories: list[str]
    exclusion_summary: ExclusionSummary
    exclusions: Optional[list[ExclusionRecord]] = None  # only populated when diagnostics=True
    filter_summary: dict    # counts as shown in §6.4
```

**Detailed diagnostics are opt-in:** The full list of `ExclusionRecord` objects is only returned when the request includes `diagnostics=True`. For normal filtering (live count updates), only the `ExclusionSummary` aggregate counts are returned. This keeps the response payload small for large datasets.

---

## 9. UI Specification

### 9.1 Layout

The filter panel sits as a **left sidebar** (collapsible) in GiantsEye. Structure:

```
┌─────────────────────────────────────────────┐
│ 🔍 PORTFOLIO FILTERS                    [×] │
│                                             │
│ ── Portfolio Mode ──────────────────────    │
│   Universe: [▼ Category / Subcategory   ]   │
│   Present:  [▼ Brand / ASIN            ]   │
│                                             │
│ ▸ Matching: 1,203 ASINs / 847 brands / 18 cats │
│                                             │
│ [Reset All]  [Save Preset]  [Load Preset]   │
│                                             │
│ ── ASIN Level ──────────────────────────     │
│                                             │
│ ▾ Scoring & Ranking                    (3)  │
│   Final Score      [0.50|——●————●——|1.00]   │
│   Score Percentile [____|——●————●——|____]    │
│   Score Band       [▼ Top 5%, Top 10%    ]  │
│   Demand Score     [____|——————————|____]    │
│   Competition      [____|——————————|____]    │
│   Economics        [____|——————————|____]    │
│   Listing          [____|——————————|____]    │
│   Composite        [____|——————————|____]    │
│   Risk Multiplier  [____|——————————|____]    │
│                                             │
│ ▸ Demand Metrics                       (0)  │
│ ▸ Competition Metrics                  (0)  │
│ ▸ Economics & Pricing                  (0)  │
│ ▸ Dataset Context                      (0)  │
│ ▸ Listing Quality                      (0)  │
│ ▸ Risk Flags                           (0)  │
│ ▸ Product Identity                     (0)  │
│ ▸ Budget & Unit Economics              (0)  │
│                                             │
│ ── Brand Level ─────────────────────────    │
│                                             │
│ ▸ Brand Scoring                        (0)  │
│ ▸ Brand Economics                      (0)  │
│ ▸ Brand Composition                    (0)  │
│                                             │
│ ── Category Level ──────────────────────    │
│                                             │
│ ▸ Category Opportunity                 (0)  │
│ ▸ Category Volume                      (0)  │
│ ▸ Category Economics                   (0)  │
│ ▸ Category Fulfillment                 (0)  │
│ ▸ Category Brand Landscape             (0)  │
│ ▸ Category Selection                   (0)  │
│                                             │
│ ── Construction ────────────────────────    │
│                                             │
│ ▾ Portfolio Parameters                      │
│   Budget           [£ 2,000.00        ]     │
│   Purchase Disc.   [30 %              ]     │
│   MOQ              [10                ]     │
│   Max Concentration[40 %              ]     │
│   Max ASINs/Brand  [optional          ]     │
│   Min Brands       [optional          ]     │
│   Max ASINs Total  [optional          ]     │
│   Min ASINs Total  [optional          ]     │
│   Max Categories   [optional          ]     │
│   Min Categories   [optional          ]     │
│                                             │
└─────────────────────────────────────────────┘
```

### 9.2 UI Behaviours

| Behaviour | Specification |
|-----------|--------------|
| **Collapsible groups** | Each filter group is a collapsible accordion section. Clicking the header toggles open/closed. |
| **Active filter count** | The number in parentheses `(3)` next to each group header shows how many filters in that group have non-default values. **Rule: each field counts as one active filter regardless of how many bounds are set.** `final_score: {min: 0.5, max: null}` = 1 active filter. `final_score: {min: 0.5, max: 0.8}` = still 1 active filter. |
| **Live matching count** | The "Matching: X ASINs / Y brands / Z cats" line updates on every filter change. Uses the `/filter-count` endpoint (fast, no construction). |
| **Range sliders** | Dual-handle sliders with min/max text inputs. Slider range is auto-set from dataset p0/p100 values. Text inputs allow manual override beyond slider range. |
| **Null = inactive** | An empty text input or untouched slider means "no constraint". Explicitly displayed as "Any" or empty. |
| **Clear individual filter** | Small ✕ button next to each filter to reset it to null. |
| **Reset group** | "Reset" link in each group header clears all filters in that group. |
| **Reset all** | Top-level "Reset All" button clears every filter across all levels. |
| **Multi-select: small cardinality** | Fields with < 100 distinct values: load all values upfront, show searchable dropdown with checkboxes. See §9.5. |
| **Multi-select: large cardinality** | Fields with ≥ 100 distinct values: show search input only, load values from server-side search endpoint. See §9.5. |
| **Boolean tri-state** | Risk flag filters show three states: ✓ Include / ✗ Exclude / — Any. Click cycles through states. |
| **Dependent filters** | Subcategory options dynamically update when Category selection changes. Product Family options update when Category changes. See §9.6. |
| **Persistent state** | Filter state is persisted in GiantsEye's React state (Zustand/Redux) and sent to pcmEngine on construction request. |
| **Portfolio mode selector** | The Universe and Presentation dropdowns at the top are always visible — they define the structural grouping, not a filter. |

### 9.3 Slider Range Initialisation & Filter Metadata

When a workbook is loaded, the engine computes dataset statistics for each numeric filter. **v2 change:** Metadata now includes `field_type` for rendering semantics and `depends_on` for dependency relationships.

```python
class FilterFieldMetadata(BaseModel):
    """Metadata for a single filterable field."""
    field_id: str                                # Canonical ID (e.g., "bb_price")
    display_name: str                            # Human-readable (e.g., "BB Price")
    field_type: FieldType                        # Semantic type for rendering
    level: Literal["asin", "brand", "category"]  # Which level this filter belongs to
    group: str                                   # Filter group (e.g., "economics")
    
    # Numeric statistics (null for non-numeric fields)
    min_value: Optional[float] = None
    max_value: Optional[float] = None
    p5: Optional[float] = None
    p25: Optional[float] = None
    median: Optional[float] = None
    p75: Optional[float] = None
    p95: Optional[float] = None
    mean: Optional[float] = None
    
    # Cardinality info (for multi-selects)
    cardinality: Optional[int] = None            # Number of distinct values
    cardinality_class: Optional[Literal["small", "large"]] = None  # < 100 = small, >= 100 = large
    
    # Dependencies
    depends_on: Optional[list[str]] = None       # List of field IDs this filter depends on
    # Example: subcategory depends_on ["category"]
```

**Field type rendering guide:**

| `field_type` | Slider labels | Input format | Example |
|-------------|---------------|-------------|---------|
| `score` | 0.00 – 1.00 | 2 decimal float | 0.75 |
| `currency` | £0.00 – £999.99 | £ prefix, 2 decimals | £24.99 |
| `percentage` | 0% – 100% | % suffix, 1 decimal | 32.1% |
| `integer` | 0 – N | Whole numbers | 1,500 |
| `count` | 0 – N | Non-negative integers | 12 |

### 9.4 Preset System

Users can save and load filter presets. **v2 change:** Presets include `schema_version` for forward compatibility.

```python
class FilterPreset(BaseModel):
    name: str
    description: Optional[str] = None
    schema_version: str = SCHEMA_VERSION    # For forward compatibility
    filters: PortfolioFilterSet
    portfolio: Optional[PortfolioConfig] = None
    construction: Optional[ConstructionParameters] = None
    created_at: str
    
# Stored client-side in localStorage or server-side in user preferences
```

**Version migration:** When loading a preset with `schema_version` older than the current engine version, the engine applies automatic migrations (e.g., renaming fields, adding defaults for new fields). If migration is impossible, the preset is rejected with an informative error.

Built-in presets:

| Preset | Description | Key Filters |
|--------|-------------|-------------|
| **Conservative** | Low risk, proven sellers | Score ≥ 0.60, PL=Exclude, Supply Risk=Exclude, Monthly Sales ≥ 100, Risk Multiplier ≥ 0.90 |
| **Aggressive Growth** | High potential, accepts risk | Score ≥ 0.40, Monthly Sales ≥ 50, Demand Class ∈ [VOLATILE], Fee Ratio ≤ 30% |
| **Budget Friendly** | Low capital requirements | BB Price ≤ £30, Cost for MOQ ≤ £200, MOQ Pass = Yes |
| **FBA Only** | FBA-fulfilled products only | Fulfillment = FBA, Cat FBA Sales % ≥ 50% |
| **Brand Builder** | Focus on multi-product brands | Brand Products ≥ 3, Brand Std Dev ≤ 0.12, Brand Score ≥ 0.55 |
| **Category Specialist** | Deep-dive into strong categories | Cat Opportunity ≥ 0.55, Cat Products ≥ 20, Cat Brand Count ≥ 5 |
| **Clean Slate** | No PL, no IP, no restrictions | PL=Exclude, IP Concern=Exclude, Approval Status ∈ [Approved], Brand Restricted Count = 0 |

### 9.5 Multi-Select Cardinality Classification

**v2 addition:** Multi-select filters are classified by the number of distinct values in the current dataset. This determines how they are loaded and rendered.

| Classification | Threshold | Loading Strategy | UI Control | Examples |
|---------------|-----------|-----------------|------------|----------|
| **Small** | < 100 distinct values | Loaded upfront with filter metadata | Searchable dropdown with checkboxes, all values visible | `demand_class` (4 values), `score_band` (6 values), `bb_fulfillment_type` (2 values), `approval_status` (~5 values), `category` (~40 values in typical datasets) |
| **Large** | ≥ 100 distinct values | **Not** loaded upfront. Fetched via server-side search endpoint | Search input with typeahead, no full list | `brand` (1,000+ values), `subcategory` (500+ values), `product_family` (500+ values), `dominant_brand`, `leading_product_family`, `leading_subcategory` |

**Server-side search endpoints for large-cardinality fields:**

```
GET /api/workbook/{id}/filter-options/{field_id}?q=nike&limit=20
```

Returns matching values for the field, filtered by the search query. This avoids loading thousands of brand/subcategory values into the browser.

**Frontend implementation:**
- Small cardinality: standard `<Select>` with all options pre-populated
- Large cardinality: `<AsyncSelect>` or equivalent with debounced server search (300ms debounce, 20 results max per page)

### 9.6 Filter Dependency Model

**v2 addition:** Some filters have structural dependencies that the frontend must respect.

```json
[
    {
        "field_id": "subcategory",
        "depends_on": ["category"],
        "behaviour": "When category changes, reset subcategory selection and reload options filtered by selected categories"
    },
    {
        "field_id": "product_family",
        "depends_on": ["category"],
        "behaviour": "When category changes, reset product_family selection and reload options"
    },
    {
        "field_id": "top_subcategory",
        "depends_on": ["primary_category"],
        "behaviour": "Brand-level: when primary_category changes, reload subcategory options"
    },
    {
        "field_id": "leading_subcategory",
        "depends_on": ["category_include"],
        "behaviour": "Category-level: when included categories change, reload options"
    }
]
```

This dependency metadata is included in the `/filter-metadata/numeric` response (or a separate `/filter-metadata/dependencies` endpoint) so the frontend can generate dependent filter behaviour from schema rather than hardcoding it.

---

## 10. Filter Presets

### 10.1 Example Combination Scenarios

These illustrate the power of the multi-level filter system. **v2 change:** All examples now use `PortfolioRequest` with separated concerns and `schema_version`.

#### Scenario A: "Find wholesale-safe brands in Beauty with good economics"
```json
{
    "schema_version": "1.0",
    "filters": {
        "category_filters": {
            "selection": { "include": ["Beauty", "Health & Personal Care"] }
        },
        "brand_filters": {
            "scoring": { "brand_score": { "min": 0.55 } },
            "composition": { "products_in_dataset": { "min": 2 } }
        },
        "asin_filters": {
            "scoring": { "final_score": { "min": 0.50 } },
            "risk": {
                "pl_flag": "exclude",
                "ip_concern": "exclude"
            },
            "economics": {
                "bb_price": { "min": 10, "max": 50 },
                "fee_ratio_pct": { "max": 25 }
            }
        }
    },
    "portfolio": {
        "portfolio_level": "category",
        "presentation_mode": "brand"
    },
    "construction": {
        "budget": 3000,
        "purchase_discount": 0.30,
        "moq": 10
    }
}
```

#### Scenario B: "High-volume categories with FBA dominance, exclude heavy items"
```json
{
    "schema_version": "1.0",
    "filters": {
        "category_filters": {
            "volume": { "avg_monthly_sales": { "min": 200 } },
            "fulfillment": { "fba_sales_pct": { "min": 60 } }
        },
        "asin_filters": {
            "risk": {
                "heavy_item": "exclude",
                "heat_sensitive": "exclude"
            },
            "demand": { "monthly_sales": { "min": 100 } }
        }
    },
    "portfolio": {
        "portfolio_level": "subcategory",
        "presentation_mode": "asin"
    }
}
```

#### Scenario C: "Consistent brands with low price volatility for stable returns"
```json
{
    "schema_version": "1.0",
    "filters": {
        "brand_filters": {
            "scoring": {
                "constituent_std_dev": { "max": 0.10 },
                "brand_score": { "min": 0.50 }
            }
        },
        "asin_filters": {
            "economics": {
                "price_cv_pct": { "max": 15 },
                "price_floor_risk_pct": { "max": 20 }
            },
            "demand": { "demand_class": ["STABLE", "STEADY"] }
        }
    },
    "portfolio": {
        "portfolio_level": "category",
        "presentation_mode": "brand"
    }
}
```

#### Scenario D: "Budget-constrained entry — cheap products, low MOQ cost"
```json
{
    "schema_version": "1.0",
    "filters": {
        "asin_filters": {
            "economics": { "bb_price": { "max": 20 } },
            "budget": {
                "moq_pass": true,
                "cost_for_moq": { "max": 150 }
            },
            "scoring": { "final_score": { "min": 0.45 } }
        }
    },
    "portfolio": {
        "portfolio_level": "subcategory",
        "presentation_mode": "asin"
    },
    "construction": {
        "budget": 1000,
        "purchase_discount": 0.30,
        "moq": 5,
        "min_brands": 3
    }
}
```

#### Scenario E: "Deep-dive specific brand family"
```json
{
    "schema_version": "1.0",
    "filters": {
        "brand_filters": {
            "composition": {
                "primary_category": ["Electronics & Photo"],
                "products_in_dataset": { "min": 5 }
            },
            "economics": { "avg_bb_price": { "min": 20, "max": 100 } }
        },
        "asin_filters": {
            "identity": { "bb_fulfillment_type": ["FBA"] },
            "listing": { "rating": { "min": 4.0 }, "rating_count": { "min": 50 } }
        }
    },
    "portfolio": {
        "portfolio_level": "category",
        "presentation_mode": "brand"
    }
}
```

#### Scenario F: "Top-percentile products only, category-diversified"
```json
{
    "schema_version": "1.0",
    "filters": {
        "category_filters": {
            "volume": { "cat_products_in_dataset": { "min": 10 } },
            "opportunity": { "opportunity_score": { "min": 0.50 } }
        },
        "asin_filters": {
            "scoring": { "score_percentile": { "min": 75 } }
        }
    },
    "portfolio": {
        "portfolio_level": "category",
        "presentation_mode": "asin"
    },
    "construction": {
        "min_categories": 3,
        "max_asins_per_brand": 2,
        "max_concentration_pct": 25
    }
}
```

---

## Appendix A: Complete Filter Count Summary

| Level | Groups | Individual Filters |
|-------|--------|--------------------|
| ASIN | 9 | 67 |
| Brand | 3 | 19 |
| Category | 6 | 25 |
| **Total** | **18** | **111** |

Construction parameters are no longer counted as filters — they are a separate concern.

## Appendix B: API Endpoints

**v2 change:** The monolithic filter-metadata endpoint is split. Large-cardinality multi-selects use lazy-loaded search endpoints. A filter impact diagnostics endpoint is added.

| Method | Path | Purpose | Payload Size |
|--------|------|---------|-------------|
| `GET` | `/api/workbook/{id}/filter-metadata/numeric` | Returns min/max/percentiles, field types, dependencies, and cardinality classifications for all filterable fields. Does **not** include distinct values for large-cardinality fields. | Small (< 50 KB) |
| `GET` | `/api/workbook/{id}/filter-options/{field_id}?q=&limit=20` | Returns distinct values for a specific field, optionally filtered by search query. Used for large-cardinality multi-selects (brands, subcategories, product families). | Small (< 10 KB per call) |
| `POST` | `/api/workbook/{id}/filter-count` | Accepts `PortfolioRequest`, returns only the `filter_summary` counts (fast — no construction). Used for live "Matching: X" updates. | Small |
| `POST` | `/api/workbook/{id}/filter-impact` | Accepts `PortfolioRequest`, returns per-filter remaining counts (see below). Used for diagnosing over-filtering. | Medium |
| `POST` | `/api/workbook/{id}/construct` | Accepts `PortfolioRequest`, applies filters, runs portfolio construction, returns full results. | Variable |
| `GET` | `/api/presets` | List saved filter presets. | Small |
| `POST` | `/api/presets` | Save a new preset. | Small |
| `DELETE` | `/api/presets/{id}` | Delete a preset. | Small |

### Filter Impact Diagnostics Endpoint

**v2 addition:** When users create impossible filter combinations resulting in 0 ASINs, the filter impact endpoint shows how each filter progressively narrows the result set:

```
POST /api/workbook/{id}/filter-impact
```

Response:

```json
{
    "impact": [
        { "field_id": "final_score",     "remaining_after": 2100, "excluded_by_this": 331 },
        { "field_id": "monthly_sales",   "remaining_after": 1800, "excluded_by_this": 300 },
        { "field_id": "brand_score",     "remaining_after": 302,  "excluded_by_this": 1498 },
        { "field_id": "fee_ratio_pct",   "remaining_after": 17,   "excluded_by_this": 285 }
    ],
    "total_remaining": 17,
    "bottleneck": "brand_score"
}
```

The `bottleneck` field identifies the filter causing the largest drop — this is the most likely candidate for relaxation when the user gets 0 results.

## Appendix C: GiantsEye State Shape

**v2 change:** Separated concerns (filters, portfolio, construction). Removed `reAggregateAfterAsinFilters`. Added `schemaVersion`.

```typescript
// Zustand store slice for portfolio configuration
interface PortfolioState {
    // Schema version
    schemaVersion: string;  // "1.0"
    
    // Portfolio mode (separate from filters)
    portfolio: {
        portfolioLevel: 'category' | 'subcategory';
        presentationMode: 'brand' | 'asin';
    };
    
    // ASIN-level filters
    asinFilters: {
        scoring: {
            finalScore: RangeFilter | null;
            scorePercentile: RangeFilter | null;
            scoreBand: string[] | null;
            demandScore: RangeFilter | null;
            competitionScore: RangeFilter | null;
            economicsScore: RangeFilter | null;
            listingScore: RangeFilter | null;
            compositeScore: RangeFilter | null;
            riskMultiplier: RangeFilter | null;
        };
        demand: {
            rootBsr: IntRangeFilter | null;
            rootTopPct: RangeFilter | null;
            subTopPct: RangeFilter | null;
            monthlySales: IntRangeFilter | null;
            monthlySalesPercentile: RangeFilter | null;
            rankDrops90d: IntRangeFilter | null;
            demandClass: string[] | null;
            salesChange90dPct: RangeFilter | null;
            bbOos90dPct: RangeFilter | null;
        };
        competition: {
            topSellerPct: RangeFilter | null;
            winnerCount: IntRangeFilter | null;
            flipability: RangeFilter | null;
        };
        economics: {
            bbPrice: RangeFilter | null;
            bbPrice90dAvg: RangeFilter | null;
            bbLowest: RangeFilter | null;
            wholesaleCost: RangeFilter | null;
            feeRatioPct: RangeFilter | null;
            priceCvPct: RangeFilter | null;
            priceFloorRiskPct: RangeFilter | null;
            weightEfficiency: RangeFilter | null;
            estRevenue: RangeFilter | null;
        };
        datasetContext: {
            datasetSalesSharePct: RangeFilter | null;
            datasetRevenueSharePct: RangeFilter | null;
            categoryAvgScore: RangeFilter | null;
            brandAvgScore: RangeFilter | null;
            categoryScoreDelta: RangeFilter | null;
        };
        listing: {
            rating: RangeFilter | null;
            ratingCount: IntRangeFilter | null;
            perceivedQuality: RangeFilter | null;
            reviewMomentum: RangeFilter | null;
            aPlusContent: BooleanFilter | null;
            brandStore: BooleanFilter | null;
        };
        risk: {
            supplyRisk: BooleanFilter | null;
            plFlag: BooleanFilter | null;
            heatSensitive: BooleanFilter | null;
            unqualifiedBb: BooleanFilter | null;
            priceWar: BooleanFilter | null;
            bbMonopoly: BooleanFilter | null;
            heavyItem: BooleanFilter | null;
            ipConcern: BooleanFilter | null;
            activeRiskFlagCount: IntRangeFilter | null;
        };
        identity: {
            category: string[] | null;
            subcategory: string[] | null;
            productFamily: string[] | null;
            brand: string[] | null;
            brandSearch: TextSearchFilter | null;
            titleSearch: TextSearchFilter | null;
            bbFulfillmentType: string[] | null;
            aggregationType: string[] | null;
            childCount: IntRangeFilter | null;
            approvalStatus: string[] | null;
            categoryRank: IntRangeFilter | null;
        };
        budget: {
            estUnitCost: RangeFilter | null;
            maxUnits: IntRangeFilter | null;
            moqPass: boolean | null;
            costForMoq: RangeFilter | null;
            budgetRemaining: RangeFilter | null;
            variationCount: IntRangeFilter | null;
        };
    };
    
    // Brand-level filters
    brandFilters: {
        scoring: {
            brandScore: RangeFilter | null;
            avgProductScore: RangeFilter | null;
            constituentStdDev: RangeFilter | null;
            bestProductScore: RangeFilter | null;
            brandRank: IntRangeFilter | null;
        };
        economics: {
            avgBbPrice: RangeFilter | null;
            avfPrice: RangeFilter | null;
            avgEstCost: RangeFilter | null;
            brandDatasetRevenueSharePct: RangeFilter | null;
        };
        composition: {
            productsInDataset: IntRangeFilter | null;
            datasetProductSharePct: RangeFilter | null;
            primaryCategory: string[] | null;
            primaryCategorySharePct: RangeFilter | null;
            topSubcategory: string[] | null;
            topSubcategorySharePct: RangeFilter | null;
            notEligibleCount: IntRangeFilter | null;
            ipConcernCount: IntRangeFilter | null;
            restrictedCount: IntRangeFilter | null;
            brandNote: string[] | null;
        };
    };
    
    // Category-level filters
    categoryFilters: {
        opportunity: {
            opportunityScore: RangeFilter | null;
            medianScore: RangeFilter | null;
            scoreStdDev: RangeFilter | null;
            scoreVariance: RangeFilter | null;
            scoreIqr: RangeFilter | null;
        };
        volume: {
            catProductsInDataset: IntRangeFilter | null;
            catDatasetProductSharePct: RangeFilter | null;
            avgMonthlySales: IntRangeFilter | null;
            totalRevenue: RangeFilter | null;
            catDatasetRevenueSharePct: RangeFilter | null;
        };
        economics: {
            avgFeeRatioPct: RangeFilter | null;
        };
        fulfillment: {
            fbaCountPct: RangeFilter | null;
            fbmCountPct: RangeFilter | null;
            fbaSalesPct: RangeFilter | null;
            fbmSalesPct: RangeFilter | null;
        };
        brands: {
            brandCount: IntRangeFilter | null;
            avgBrandScore: RangeFilter | null;
            dominantBrand: string[] | null;
            leadingProductFamily: string[] | null;
            leadingSubcategory: string[] | null;
            catNotEligibleCount: IntRangeFilter | null;
            catIpConcernCount: IntRangeFilter | null;
            catRestrictedCount: IntRangeFilter | null;
        };
        selection: {
            include: string[] | null;
            exclude: string[] | null;
        };
    };
    
    // Construction parameters (separate from filters)
    construction: {
        budget: number;
        purchaseDiscount: number;
        moq: number;
        maxConcentrationPct: number;
        maxAsinsPerBrand: number | null;
        minBrands: number | null;
        maxAsinsTotal: number | null;
        minAsinsTotal: number | null;
        maxCategories: number | null;
        minCategories: number | null;
    };
    
    // Actions
    setFilter: (path: string, value: any) => void;
    setPortfolio: (config: Partial<PortfolioConfig>) => void;
    setConstruction: (config: Partial<ConstructionParams>) => void;
    resetGroup: (level: string, group: string) => void;
    resetAll: () => void;
    loadPreset: (preset: FilterPreset) => void;
    getActiveFilterCount: (level: string, group: string) => number;
    getTotalActiveFilterCount: () => number;
}

interface RangeFilter {
    min: number | null;
    max: number | null;
}

type IntRangeFilter = RangeFilter;

type BooleanFilter = 'include' | 'exclude' | 'any';

interface TextSearchFilter {
    query: string;
    mode: 'contains' | 'exact' | 'starts_with';
}
```

## Appendix D: Design Decision Log

| Decision | Rationale | Alternatives Considered |
|----------|-----------|------------------------|
| **Immutable metrics (no re-aggregation)** | Eliminates semantic contradiction where brand scores change after brand filters have already executed. Makes pipeline deterministic, debuggable, and single-pass. | Multi-pass iterative filtering (rejected: expensive, complex, non-deterministic convergence) |
| **Brand filter uses pre-filter counts only** | Avoids circular dependency between ASIN and brand filter stages. `products_in_dataset` always means "products in the original dataset", not "products surviving ASIN filters". | Two-pass ASIN→Brand→ASIN (rejected: breaks cascade model) |
| **Canonical field IDs, not display names** | One workbook rename shouldn't break the entire engine. Display names are mapped during ingestion only. | Direct use of column headers (rejected: fragile, error-prone) |
| **Split filter metadata endpoints** | A monolithic endpoint returning 10,000+ brand names, 500+ subcategories, and 100+ numeric statistics creates multi-MB payloads. Splitting by type keeps each response small. | Single `/filter-metadata` (rejected: payload too large for large datasets) |
| **Large cardinality = search only** | Loading 20,000 brand names into browser state is expensive and creates poor UX. Server-side search with typeahead is standard for high-cardinality selectors. | Load all (rejected: > 100 values makes dropdown unusable) |
| **Separate filters/portfolio/construction** | These are three distinct concerns: what to include, how to group, and optimiser constraints. Mixing them in one config creates coupling and makes presets confusing. | Single `PortfolioFilterConfig` (rejected: blurs concerns) |
| **Schema versioning on presets and requests** | Filters will evolve. Without versioning, old presets silently break. Version field enables automatic migration or graceful rejection. | No versioning (rejected: maintenance nightmare at scale) |
| **First-failing-filter exclusion tracking** | Storing every entity × every failing filter creates millions of records for large datasets. First failure is sufficient for understanding exclusion; aggregate counts provide the overview. | Full exclusion matrix (rejected: O(N×F) storage explosion) |
| **Filter impact diagnostics (optional endpoint)** | Users inevitably create impossible filter combinations. Showing which filter causes the largest drop enables self-service debugging without requiring domain expertise. | No diagnostics (rejected: leads to user frustration and support burden) |
| **Dependency metadata in schema** | Hardcoding subcategory→category relationships in React is fragile. Schema-driven dependencies allow frontend generation and survive filter additions without code changes. | Hardcoded React dependencies (rejected: maintenance burden) |
