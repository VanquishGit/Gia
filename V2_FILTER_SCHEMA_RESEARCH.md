# V2 Filter Schema Research Document

**Document Version:** v1.0  
**Date:** 2026-06-11  
**Status:** Reference Specification  
**Scope:** Full filter schema for asinRanking → pcmEngine → GiantsEye pipeline

---

## Table of Contents

- [§1 — Executive Summary & System Architecture](#1--executive-summary--system-architecture)
- [§2 — Mathematical Foundations](#2--mathematical-foundations)
- [§3 — Filter Type Taxonomy (7 Types)](#3--filter-type-taxonomy-7-types)
- [§4 — Complete `asin_filters` Dictionary (67 fields)](#4--complete-asin_filters-dictionary-67-fields)
- [§5 — Complete `brand_filters` Dictionary (19 fields)](#5--complete-brand_filters-dictionary-19-fields)
- [§6 — Complete `category_filters` Dictionary (25 fields)](#6--complete-category_filters-dictionary-25-fields)
- [§7 — UI Control Specifications](#7--ui-control-specifications)
- [§8 — Session Persistence & State Management](#8--session-persistence--state-management)
- [§9 — Filter Interaction & Dependency Model](#9--filter-interaction--dependency-model)
- [§10 — Greedy PCM Algorithm Integration](#10--greedy-pcm-algorithm-integration)
- [§11 — Testing Methodology](#11--testing-methodology)
- [§12 — Implementation Roadmap](#12--implementation-roadmap)

---

## §1 — Executive Summary & System Architecture

### Overview

The GiantsEye Portfolio Intelligence Platform is built as a three-tier pipeline designed for rigorous, reproducible Amazon wholesale opportunity analysis. Each tier has a distinct responsibility; data flows in one direction.

```
┌─────────────────────────────────────────────────────────────────────┐
│                         DATA PIPELINE                               │
│                                                                     │
│  ┌─────────────────┐    ┌──────────────────┐    ┌───────────────┐  │
│  │  asinRanking    │    │   pcmEngine      │    │  GiantsEye   │  │
│  │  (offline)      │───▶│   (FastAPI)      │───▶│  (React UI)  │  │
│  │                 │    │                  │    │               │  │
│  │ • Keepa CSV     │    │ • Filter engine  │    │ • Filter UI   │  │
│  │ • BSR scoring   │    │ • Greedy select  │    │ • Preview     │  │
│  │ • Pillar calc   │    │ • Brand scoring  │    │ • Export      │  │
│  │ • Risk flags    │    │ • API endpoints  │    │ • Presets     │  │
│  │ • Percentiles   │    │                  │    │               │  │
│  └─────────────────┘    └──────────────────┘    └───────────────┘  │
│         │                       │                       │          │
│  SQLite / XLS            FastAPI REST             sessionStorage   │
│  (immutable D)           /filter /build           localStorage     │
└─────────────────────────────────────────────────────────────────────┘
```

### Tier Responsibilities

| Tier | Technology | Responsibility |
|------|-----------|----------------|
| **asinRanking** | Python, SQLite | Offline scoring: ingests raw Keepa export, computes all metrics, pillar scores, composite scores, risk flags, and percentile ranks against full dataset D |
| **pcmEngine** | Python FastAPI | Online filtering + greedy portfolio construction: applies filter predicates to pre-scored data, runs greedy selection on the eligible subset |
| **GiantsEye** | React / Next.js | Interactive UI: renders filter controls, dispatches filter parameters to pcmEngine, displays results, manages session/preset persistence |

### Filter Cascade

Filtering is deterministic and one-pass, evaluated in a fixed cascade order:

```
D (full dataset)
  │
  ▼
σ_category(D)          ← category_filters applied first
  │
  ▼
σ_brand(σ_category(D)) ← brand_filters applied second
  │
  ▼
σ_asin(σ_brand(σ_category(D)))  ← asin_filters applied last
  │
  ▼
E (eligible universe)
  │
  ▼
GreedyPCM(E, B, params) ← portfolio construction
  │
  ▼
P (portfolio)
```

### Immutability Principle

All metrics — percentile ranks, composite scores, pillar scores, risk multipliers — are computed **once** on the full dataset `D` during the asinRanking phase. They are **never recomputed** after filtering. This means that a product's `score_percentile = 0.87` reflects its standing in the full universe, not just the filtered subset.

### Session Architecture

- **sessionStorage** (`giantseye_session_state`): Working state — survives page refresh but cleared on tab close
- **localStorage** (`giantseye_filter_presets`): Named filter presets — persist across browser restarts

---

## §2 — Mathematical Foundations

### 2.1 Percentile Rank

For a value `x` and full dataset `D`:

```
pctile(x, D) = |{v ∈ D : v ≤ x}| / |D|
```

Result is in [0, 1]. The percentile rank is computed during offline scoring and stored as a column in the scored dataset. It is never recalculated post-filter.

### 2.2 Range Filter Predicate

For a numeric field `x` with filter bounds `[min, max]` (each may be null/∅):

```
pass_range(x, min, max) ⟺ (min = ∅ ∨ x ≥ min) ∧ (max = ∅ ∨ x ≤ max)
```

### 2.3 Null Semantics

A null value (∅) in any filter parameter means **universal pass** — that bound imposes no constraint. A filter with both `min = ∅` and `max = ∅` passes all records unconditionally.

### 2.4 Cascade Composition

Let σ_category, σ_brand, σ_asin denote the selection operators for each filter tier:

```
eligible(D) = σ_asin(σ_brand(σ_category(D)))
```

This is the formal definition of the eligible universe `E` fed to the greedy algorithm.

### 2.5 Immutability Theorem

For any filter σ and metric `m` computed on `D`:

```
∀p ∈ σ(D): m(p) = m_D(p)
```

Metrics are properties of products computed against the full dataset. Filtering changes which products are eligible, not what their metrics are.

### 2.6 Monotonicity

Adding a filter constraint can only reduce (or preserve) the eligible set:

```
|σ(D)| ≤ |D|
```

Equivalently, for any two filter predicates where σ₂ is strictly more restrictive than σ₁:

```
σ₂(D) ⊆ σ₁(D) ⊆ D
```

### 2.7 Idempotence

Applying the same filter predicate twice yields the same result:

```
σ(σ(D)) = σ(D)
```

This follows from the fact that filter predicates are pure functions of each record's stored fields.

### 2.8 Commutativity of Independent Filters

If σ_a and σ_b operate on disjoint sets of fields (no shared field dependencies):

```
σ_a(σ_b(D)) = σ_b(σ_a(D))
```

The cascade order (category → brand → asin) is enforced by convention and semantic hierarchy, not mathematical necessity for independent fields.

### 2.9 Concentration Inequality

For a product `p` with buy-box price `bb_price`, purchase discount `d`, minimum order quantity `q`, and portfolio budget `B`:

```
cost(p) / B ≤ c_max
```

where `cost(p) = bb_price × d × q` and `c_max = max_concentration`. Products violating this are skipped during greedy construction regardless of their score.

### 2.10 Risk Multiplier Degradation

The risk multiplier is the product of per-flag penalties, floored at 0.40:

```
R = max(∏ᵢ rᵢ, 0.40)
```

| Flag | Penalty `rᵢ` |
|------|-------------|
| `supply_risk` | 0.90 |
| `pl_flag` | 0.70 |
| `heat_sensitive` | 0.90 |
| `unqualified_bb` | 0.50 |
| `price_war` | 0.80 |
| `bb_monopoly` | 0.80 |
| `heavy_item` | 0.95 |
| `ip_concern` | 0.70 |

With all 8 flags active: `∏ rᵢ = 0.90×0.70×0.90×0.50×0.80×0.80×0.95×0.70 ≈ 0.121`, floored to `R = 0.40`.

### 2.11 Bayesian Brand Quality Shrinkage

Brand quality score uses Bayesian shrinkage to regularize brands with few products:

```
brand_mean    = mean(product_scores for products in brand)
n             = count of products in brand
brand_var     = variance(product_scores in brand)
global_var    = variance(all product_scores in D)
shrinkage     = n / (n + (brand_var / global_var) × prior_strength)

brand_quality = shrinkage × brand_mean + (1 - shrinkage) × global_mean
```

- Small brands (low `n`) are pulled toward `global_mean`
- Consistent brands (low `brand_var`) receive higher shrinkage weight
- `prior_strength` controls aggressiveness of regularization

### 2.12 Composite Score

The composite score (pre-risk) is a weighted sum of four pillar scores, each in [0, 1]:

```
S = Σᵢ wᵢ × pillarᵢ
```

| Pillar | Weight |
|--------|--------|
| Demand | 0.35 |
| Competition | 0.25 |
| Economics | 0.25 |
| Listing | 0.15 |

Final score: `final_score = S × R` (risk multiplier applied).

### 2.13 Pillar Score Formulas

**Demand Pillar** (weighted sum of normalized sub-metrics):

```
demand = 0.30×root_bsr_pctile + 0.30×sub_bsr_pctile + 0.25×monthly_sales_pctile + 0.15×rank_drops_pctile
```

**Competition Pillar**:

```
competition = 0.40×top_seller_pctile + 0.30×winner_count_pctile + 0.20×flip_score + 0.10×fba_match
```

**Economics Pillar**:

```
economics = 0.40×fee_ratio_pctile + 0.30×price_cv_pctile + 0.20×price_floor_risk_pctile + 0.10×weight_efficiency_pctile
```

**Listing Pillar**:

```
listing = 0.50×perceived_quality_pctile + 0.20×review_momentum_pctile + 0.15×a_plus_score + 0.15×brand_store_score
```

All sub-metrics are normalized to [0, 1] via percentile rank or binary encoding before weighting.

---

## §3 — Filter Type Taxonomy (7 Types)

### Type 1: RangeNumeric

| Attribute | Specification |
|-----------|--------------|
| **Domain** | ℝ ∪ {∅} |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `pass_range(x, min, max)` as defined in §2.2 |
| **UI Control** | Dual-thumb slider + paired text inputs |
| **Validation** | `min ≤ max` when both non-null; NaN rejected; non-numeric strings rejected |
| **Default Bounds** | Varies by field — typically null/null (unbounded) unless data supports p5/p95 defaults |
| **Edge Cases** | Null min = unbounded lower; null max = unbounded upper; both null = pass all; product missing field = reject unless `allow_missing=true` |

### Type 2: RangeCurrency

| Attribute | Specification |
|-----------|--------------|
| **Domain** | [0, ∞) with 2 decimal place precision |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `pass_range(x, min, max)` with x ≥ 0 enforced |
| **UI Control** | £-prefixed text inputs; optional range slider |
| **Validation** | Non-negative; max 2 decimal places; comma separators stripped on parse |
| **Default Bounds** | null/null (unbounded) or data-driven p5/p95 |
| **Edge Cases** | Zero is valid (free product); negative rejected at input layer |

**Fields**: `bb_price`, `bb_price_90d_avg`, `bb_lowest`, `wholesale_cost`, `est_revenue`, `fba_fee`, `est_unit_cost`, `cost_for_moq`, `avg_bb_price`, `avf_price`, `avg_est_cost`, `total_revenue`

### Type 3: RangePercentage

| Attribute | Specification |
|-----------|--------------|
| **Domain** | [0, 100] with 1 decimal place |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `pass_range(x, min, max)` with hard bounds [0, 100] |
| **UI Control** | Slider with % suffix, bounded display |
| **Validation** | Clamped to [0, 100]; values outside range rejected |
| **Default Bounds** | 0/100 (full range) unless field-specific defaults apply |
| **Edge Cases** | 0% and 100% are valid boundary values; field `sales_change_90d_pct` has domain [-100, ∞) as special case |

**Fields**: `score_percentile`, `root_top_pct`, `sub_top_pct`, `fee_ratio_pct`, `price_cv_pct`, `price_floor_risk_pct`, `dataset_sales_share_pct`, `dataset_revenue_share_pct`, `top_seller_pct`, `budget_remaining_pct`, and all `*_share_pct` fields

### Type 4: RangeScore

| Attribute | Specification |
|-----------|--------------|
| **Domain** | [0.0, 1.0] |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `pass_range(x, min, max)` with hard bounds [0, 1] |
| **UI Control** | Colored gradient slider (red → yellow → green) |
| **Validation** | Values outside [0, 1] clamped or rejected; 4dp internal precision, 2dp display |
| **Default Bounds** | null/null (unbounded) |
| **Edge Cases** | `risk_multiplier` has effective minimum of 0.40 (never lower) |

**Fields**: `final_score`, `demand_score`, `competition_score`, `economics_score`, `listing_score`, `composite_score`, `risk_multiplier`, `brand_score`, `avg_product_score`, `best_product_score`, `opportunity_score`, `median_score`, `category_avg_score`, `brand_avg_score`

### Type 5: BooleanTriState

| Attribute | Specification |
|-----------|--------------|
| **Domain** | {true, false, null} |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `filter=null`: all pass; `filter=true`: only `x=true` passes; `filter=false`: only `x=false` passes |
| **UI Control** | Three-state toggle button group: **Include** \| **Any** \| **Exclude** |
| **Validation** | Only three legal values; invalid values treated as null |
| **Default Bounds** | null (Any — no constraint) |
| **Edge Cases** | Product missing field AND filter=true → fail; missing field AND filter=null → pass |

**Fields**: `supply_risk`, `pl_flag`, `heat_sensitive`, `unqualified_bb`, `price_war`, `bb_monopoly`, `heavy_item`, `ip_concern`, `a_plus_content`, `brand_store`, `moq_pass`

### Type 6: MultiSelectAllowBlock

| Attribute | Specification |
|-----------|--------------|
| **Domain** | P(S) where S = universe of possible values for that field |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `(allowed = ∅ ∨ x ∈ allowed) ∧ x ∉ excluded` |
| **UI Control** | Searchable paginated list with per-item allow / neutral / exclude toggle |
| **Validation** | allowed ∩ excluded = ∅ (a value cannot be simultaneously allowed and excluded) |
| **Default Bounds** | allowed = ∅, excluded = ∅ (no constraints — all pass) |
| **Edge Cases** | Value in neither allowed nor excluded → passes if allowed = ∅ |

**Fields**: `category`, `subcategory`, `product_family`, `brand`, `approval_status`, `primary_category`, `top_subcategory`, `brand_note`, `dominant_brand`, `leading_product_family`, `leading_subcategory`, `category_include`, `category_exclude`, `variation_family`, `asin`

### Type 7: EnumSingleSelect

| Attribute | Specification |
|-----------|--------------|
| **Domain** | Finite enumerated set (field-specific) |
| **Codomain** | {pass, fail} |
| **Pass Condition** | `filter = null → all pass; filter = v → x = v` |
| **UI Control** | Dropdown select or segmented button group |
| **Validation** | Value must be member of the declared enum; null always valid |
| **Default Bounds** | null (no constraint) |
| **Edge Cases** | Unknown enum value in data → treated as non-matching |

**Fields**:

| Field | Enum Values |
|-------|-------------|
| `demand_class` | `{STABLE, VOLATILE, CYCLICAL, STEADY}` |
| `bb_fulfillment_type` | `{FBA, FBM, AMZ}` |
| `aggregation_type` | `{single, variation}` |

---

## §4 — Complete `asin_filters` Dictionary (67 fields)

### Group 1: Scoring & Ranking (9 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| final_score | Final Score | RangeScore | [0, 1] | p5 | p95 | gradient_slider | Risk-adjusted composite score combining all four pillars | scoring |
| score_percentile | Score Percentile | RangePercentage | [0, 100] | 0 | 100 | pct_slider | Percentile rank of final score within the dataset | scoring |
| demand_score | Demand Score | RangeScore | [0, 1] | null | null | gradient_slider | Weighted combination of BSR, monthly sales, and rank drops | scoring |
| competition_score | Competition Score | RangeScore | [0, 1] | null | null | gradient_slider | Weighted measure of competitive landscape difficulty | scoring |
| economics_score | Economics Score | RangeScore | [0, 1] | null | null | gradient_slider | Fee efficiency, price stability, and weight economics | scoring |
| listing_score | Listing Score | RangeScore | [0, 1] | null | null | gradient_slider | Product quality perception, reviews, and content | scoring |
| composite_score | Composite Score | RangeScore | [0, 1] | null | null | gradient_slider | Pre-risk weighted sum of all four pillar scores | scoring |
| risk_multiplier | Risk Multiplier | RangeScore | [0.40, 1.0] | null | null | gradient_slider | Multiplicative risk penalty (1.0 = no risk flags active) | scoring |
| rank | Rank | RangeNumeric | [1, ∞) | null | null | range_input | Position in descending final_score order | scoring |

### Group 2: Demand Metrics (9 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| monthly_sales | Monthly Sales | RangeNumeric | [0, ∞) | p5 | p95 | range_slider | Estimated monthly unit sales from Keepa | demand |
| root_bsr | Root BSR | RangeNumeric | [1, ∞) | null | null | range_input | Current Best Seller Rank in root category | demand |
| root_top_pct | Root Top % | RangePercentage | [0, 100] | null | null | pct_slider | Percentile position within root category (lower = better) | demand |
| sub_top_pct | Sub Top % | RangePercentage | [0, 100] | null | null | pct_slider | Percentile position within best subcategory | demand |
| rank_drops_90d | Rank Drops 90d | RangeNumeric | [0, ∞) | null | null | range_slider | Count of BSR drops in last 90 days (sales velocity proxy) | demand |
| monthly_sales_percentile | Monthly Sales Pctile | RangePercentage | [0, 100] | null | null | pct_slider | Dataset-relative sales percentile | demand |
| sales_change_90d_pct | Sales Change 90d % | RangePercentage | [-100, ∞) | null | null | range_input | Percentage change in sales volume over 90 days | demand |
| bb_oos_90d | BB OOS 90d | RangeNumeric | [0, 90] | null | null | range_slider | Days out of stock in last 90 days | demand |
| demand_class | Demand Class | EnumSingleSelect | {STABLE, VOLATILE, CYCLICAL, STEADY} | null | null | button_group | Classification of demand pattern stability | demand |

### Group 3: Competition Metrics (3 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| top_seller_pct | Top Seller % | RangePercentage | [0, 100] | null | null | pct_slider | Buy Box winner's share of total sales (lower = less dominant) | competition |
| winner_count | Winner Count | RangeNumeric | [0, ∞) | null | null | range_slider | Number of distinct Buy Box winners (more = more competition) | competition |
| flipability | Flipability | RangeNumeric | [0, 100] | null | null | range_slider | Price volatility/flipping score (>85 = price war risk) | competition |

### Group 4: Economics & Pricing (9 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| bb_price | BB Price | RangeCurrency | [0, ∞) | p5 | p95 | currency_slider | Current Buy Box price | economics |
| bb_price_90d_avg | BB Price 90d Avg | RangeCurrency | [0, ∞) | null | null | currency_slider | 90-day average Buy Box price | economics |
| bb_lowest | BB Lowest | RangeCurrency | [0, ∞) | null | null | currency_input | Lowest price seen in 90 days | economics |
| wholesale_cost | Wholesale Cost | RangeCurrency | [0, ∞) | null | null | currency_slider | Estimated cost at 30% below 90d avg price | economics |
| fee_ratio_pct | Fee Ratio % | RangePercentage | [0, 100] | null | null | pct_slider | (FBA fee + referral fee) / BB price × 100 | economics |
| price_cv_pct | Price CV % | RangePercentage | [0, ∞) | null | null | pct_slider | Coefficient of variation of price (volatility measure) | economics |
| price_floor_risk_pct | Price Floor Risk % | RangePercentage | [0, 100] | null | null | pct_slider | (current - lowest) / current × 100 (downside risk) | economics |
| weight_efficiency | Weight Efficiency | RangeNumeric | [0, ∞) | null | null | range_slider | Price-to-weight ratio (higher = better shipping economics) | economics |
| est_revenue | Est Revenue | RangeCurrency | [0, ∞) | null | null | currency_slider | bb_price × monthly_sales (monthly revenue estimate) | economics |

### Group 5: Listing Quality (6 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| rating | Rating | RangeNumeric | [1.0, 5.0] | null | null | range_slider | Product star rating | listing |
| rating_count | Rating Count | RangeNumeric | [0, ∞) | null | null | range_slider | Total number of reviews | listing |
| perceived_quality | Perceived Quality | RangeNumeric | [0, ∞) | null | null | range_slider | rating × log10(rating_count) — quality signal | listing |
| review_momentum | Review Momentum | RangeNumeric | (-∞, ∞) | null | null | range_input | Negative of rating_count_drop_90d (positive = growing) | listing |
| a_plus_content | A+ Content | BooleanTriState | {true, false, null} | null | null | tri_toggle | Whether listing has A+ enhanced content | listing |
| brand_store | Brand Store | BooleanTriState | {true, false, null} | null | null | tri_toggle | Whether brand has an Amazon Brand Store | listing |

### Group 6: Risk Flags (9 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| supply_risk | Supply Risk | BooleanTriState | {true, false, null} | null | null | tri_toggle | OOS >10 days OR new_oos >5 OR stock=0 | risk |
| pl_flag | Private Label | BooleanTriState | {true, false, null} | null | null | tri_toggle | Brand name appears in seller name (private label indicator) | risk |
| heat_sensitive | Heat Sensitive | BooleanTriState | {true, false, null} | null | null | tri_toggle | Product is heat-sensitive (storage restrictions) | risk |
| unqualified_bb | Unqualified BB | BooleanTriState | {true, false, null} | null | null | tri_toggle | Seller is unqualified for Buy Box (×0.50 penalty) | risk |
| price_war | Price War | BooleanTriState | {true, false, null} | null | null | tri_toggle | Flipability >85 indicates active price war | risk |
| bb_monopoly | BB Monopoly | BooleanTriState | {true, false, null} | null | null | tri_toggle | Top seller holds ≥90% of Buy Box (×0.80 penalty) | risk |
| heavy_item | Heavy Item | BooleanTriState | {true, false, null} | null | null | tri_toggle | Package weight >5000g (higher shipping costs) | risk |
| ip_concern | IP Concern | BooleanTriState | {true, false, null} | null | null | tri_toggle | Intellectual property risk flagged | risk |
| active_risk_flag_count | Active Risk Flags | RangeNumeric | [0, 7] | null | null | range_slider | Count of active boolean risk flags | risk |

### Group 7: Product Identity (11 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| category | Category | MultiSelectAllowBlock | P(categories) | null | null | allow_block_list | Root product category | identity |
| subcategory | Subcategory | MultiSelectAllowBlock | P(subcategories) | null | null | allow_block_list | Product subcategory (depends on category) | identity |
| product_family | Product Family | MultiSelectAllowBlock | P(families) | null | null | allow_block_list | Variation family grouping | identity |
| brand | Brand | MultiSelectAllowBlock | P(brands) | null | null | allow_block_list | Product brand name | identity |
| brand_search | Brand Search | TextSearch | string | null | null | search_input | Free-text brand name search | identity |
| title_search | Title Search | TextSearch | string | null | null | search_input | Free-text product title search | identity |
| bb_fulfillment_type | Fulfillment Type | EnumSingleSelect | {FBA, FBM, AMZ} | null | null | button_group | Buy Box fulfillment method | identity |
| aggregation_type | Aggregation Type | EnumSingleSelect | {single, variation} | null | null | button_group | Whether product is standalone or variation family | identity |
| child_count | Child Count | RangeNumeric | [0, ∞) | null | null | range_slider | Number of child ASINs in variation family | identity |
| approval_status | Approval Status | MultiSelectAllowBlock | P(statuses) | null | null | allow_block_list | Amazon approval/restriction status | identity |
| category_rank | Category Rank | RangeNumeric | [1, ∞) | null | null | range_input | Rank position within category | identity |

### Group 8: Budget & Unit Economics (6 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| est_unit_cost | Est Unit Cost | RangeCurrency | [0, ∞) | null | null | currency_slider | bb_price × purchase_discount | budget |
| max_units | Max Units | RangeNumeric | [0, ∞) | null | null | range_input | Maximum units purchasable within budget | budget |
| moq_pass | MOQ Pass | BooleanTriState | {true, false, null} | null | null | tri_toggle | Whether product meets minimum order quantity | budget |
| cost_for_moq | Cost for MOQ | RangeCurrency | [0, ∞) | null | null | currency_slider | bb_price × discount × moq (total cost for minimum order) | budget |
| budget_remaining_pct | Budget Remaining % | RangePercentage | [0, 100] | null | null | pct_slider | % of budget left after this product | budget |
| variation_count | Variation Count | RangeNumeric | [0, ∞) | null | null | range_slider | Number of variations in family | budget |

### Group 9: Dataset Context (5 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| dataset_sales_share_pct | Sales Share % | RangePercentage | [0, 100] | null | null | pct_slider | Product's monthly sales / total dataset sales | context |
| dataset_revenue_share_pct | Revenue Share % | RangePercentage | [0, 100] | null | null | pct_slider | Product's est_revenue / total dataset revenue | context |
| category_avg_score | Category Avg Score | RangeScore | [0, 1] | null | null | gradient_slider | Mean final_score of all products in same category | context |
| brand_avg_score | Brand Avg Score | RangeScore | [0, 1] | null | null | gradient_slider | Mean final_score of all products in same brand | context |
| category_score_delta | Category Score Delta | RangeNumeric | (-1, 1) | null | null | range_input | product_score - category_avg_score (outperformance) | context |

---

## §5 — Complete `brand_filters` Dictionary (19 fields)

### Group 1: Brand Scoring (5 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| brand_score | Brand Score | RangeScore | [0, 1] | null | null | gradient_slider | Bayesian-shrinkage adjusted brand quality (0.90×mean + 0.10×scale) | brand_scoring |
| avg_product_score | Avg Product Score | RangeScore | [0, 1] | null | null | gradient_slider | Arithmetic mean of constituent product final_scores | brand_scoring |
| constituent_std_dev | Score Std Dev | RangeNumeric | [0, 0.5] | null | null | range_slider | Standard deviation of product scores (lower = more consistent) | brand_scoring |
| best_product_score | Best Product Score | RangeScore | [0, 1] | null | null | gradient_slider | Highest-scoring product within brand | brand_scoring |
| brand_rank | Brand Rank | RangeNumeric | [1, ∞) | null | null | range_input | Position by portfolio_fit_score (descending) | brand_scoring |

### Group 2: Brand Economics (4 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| avg_bb_price | Avg BB Price | RangeCurrency | [0, ∞) | null | null | currency_slider | Mean Buy Box price across brand's products | brand_economics |
| avf_price | AVF Price | RangeCurrency | [0, ∞) | null | null | currency_slider | Average fulfillment price (= avg_bb_price_90d) | brand_economics |
| avg_est_cost | Avg Est Cost | RangeCurrency | [0, ∞) | null | null | currency_slider | Mean estimated wholesale cost | brand_economics |
| brand_revenue_share_pct | Revenue Share % | RangePercentage | [0, 100] | null | null | pct_slider | Brand's total revenue / dataset total revenue | brand_economics |

### Group 3: Brand Composition (10 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| products_in_dataset | Products in Dataset | RangeNumeric | [1, ∞) | null | null | range_slider | Total ASINs belonging to brand in dataset | brand_composition |
| dataset_product_share_pct | Product Share % | RangePercentage | [0, 100] | null | null | pct_slider | Brand product count / total products | brand_composition |
| primary_category | Primary Category | MultiSelectAllowBlock | P(categories) | null | null | allow_block_list | Category with most brand products | brand_composition |
| primary_category_share_pct | Primary Cat Share % | RangePercentage | [0, 100] | null | null | pct_slider | % of brand products in primary category | brand_composition |
| top_subcategory | Top Subcategory | MultiSelectAllowBlock | P(subcategories) | null | null | allow_block_list | Subcategory with most brand products | brand_composition |
| top_subcategory_share_pct | Top Sub Share % | RangePercentage | [0, 100] | null | null | pct_slider | % of brand products in top subcategory | brand_composition |
| not_eligible_count | Not Eligible Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products failing eligibility checks | brand_composition |
| ip_concern_count | IP Concern Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products with IP concerns | brand_composition |
| restricted_count | Restricted Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products with restricted approval status | brand_composition |
| brand_note | Brand Note | MultiSelectAllowBlock | P(notes) | null | null | allow_block_list | Analyst notes attached to brand | brand_composition |

---

## §6 — Complete `category_filters` Dictionary (25 fields)

### Group 1: Category Opportunity (5 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| opportunity_score | Opportunity Score | RangeScore | [0, 1] | null | null | gradient_slider | Mean final_score of all products in category | cat_opportunity |
| median_score | Median Score | RangeScore | [0, 1] | null | null | gradient_slider | Median (p50) of product scores in category | cat_opportunity |
| score_std_dev | Score Std Dev | RangeNumeric | [0, 0.5] | null | null | range_slider | Standard deviation of scores (diversity measure) | cat_opportunity |
| score_variance | Score Variance | RangeNumeric | [0, 0.25] | null | null | range_slider | Variance of product scores | cat_opportunity |
| score_iqr | Score IQR | RangeNumeric | [0, 1] | null | null | range_slider | Interquartile range (p75 - p25) of scores | cat_opportunity |

### Group 2: Category Volume (5 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| cat_products_in_dataset | Products in Dataset | RangeNumeric | [1, ∞) | null | null | range_slider | Product count in category | cat_volume |
| cat_product_share_pct | Product Share % | RangePercentage | [0, 100] | null | null | pct_slider | Category products / total products | cat_volume |
| avg_monthly_sales | Avg Monthly Sales | RangeNumeric | [0, ∞) | null | null | range_slider | Mean monthly sales across category products | cat_volume |
| total_revenue | Total Revenue | RangeCurrency | [0, ∞) | null | null | currency_slider | Sum of est_revenue for all products in category | cat_volume |
| cat_revenue_share_pct | Revenue Share % | RangePercentage | [0, 100] | null | null | pct_slider | Category revenue / total dataset revenue | cat_volume |

### Group 3: Category Economics (1 field)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| avg_fee_ratio_pct | Avg Fee Ratio % | RangePercentage | [0, 100] | null | null | pct_slider | Mean fee ratio across category products | cat_economics |

### Group 4: Category Fulfillment (4 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| fba_count_pct | FBA Count % | RangePercentage | [0, 100] | null | null | pct_slider | % of products fulfilled by Amazon | cat_fulfillment |
| fbm_count_pct | FBM Count % | RangePercentage | [0, 100] | null | null | pct_slider | % of products fulfilled by merchant | cat_fulfillment |
| fba_sales_pct | FBA Sales % | RangePercentage | [0, 100] | null | null | pct_slider | % of sales going through FBA | cat_fulfillment |
| fbm_sales_pct | FBM Sales % | RangePercentage | [0, 100] | null | null | pct_slider | % of sales going through FBM | cat_fulfillment |

### Group 5: Category Brand Landscape (8 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| brand_count | Brand Count | RangeNumeric | [1, ∞) | null | null | range_slider | Distinct brands in category | cat_landscape |
| avg_brand_score | Avg Brand Score | RangeScore | [0, 1] | null | null | gradient_slider | Mean brand_score across category brands | cat_landscape |
| dominant_brand | Dominant Brand | MultiSelectAllowBlock | P(brands) | null | null | allow_block_list | Brand with highest revenue share in category | cat_landscape |
| leading_product_family | Leading Family | MultiSelectAllowBlock | P(families) | null | null | allow_block_list | Product family with most products | cat_landscape |
| leading_subcategory | Leading Subcategory | MultiSelectAllowBlock | P(subcategories) | null | null | allow_block_list | Most populated subcategory | cat_landscape |
| cat_not_eligible_count | Not Eligible Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products failing eligibility in category | cat_landscape |
| cat_ip_concern_count | IP Concern Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products with IP concerns in category | cat_landscape |
| cat_restricted_count | Restricted Count | RangeNumeric | [0, ∞) | null | null | range_slider | Products with restricted status in category | cat_landscape |

### Group 6: Category Selection (2 fields)

| field_id | label | type | domain | default_min | default_max | UI_control | tooltip | group |
|----------|-------|------|--------|-------------|-------------|------------|---------|-------|
| category_include | Include Categories | MultiSelectAllowBlock | P(categories) | null | null | allow_block_list | Explicitly allowed categories (empty = all) | cat_selection |
| category_exclude | Exclude Categories | MultiSelectAllowBlock | P(categories) | null | null | allow_block_list | Explicitly blocked categories | cat_selection |

---

## §7 — UI Control Specifications

### 7.1 gradient_slider

**Visual**: Dual-thumb range slider with a continuous color gradient fill between the thumbs — red at 0.0, yellow at ~0.5, green at 1.0. Thumbs are displayed with current value labels.

**Interaction Model**:
- Drag either thumb independently; left thumb = min, right thumb = max
- Click anywhere on track moves nearest thumb
- Paired text inputs allow direct numeric entry (4dp)
- Thumbs snap to 4dp precision

**Responsive**: Full-width on all breakpoints; text inputs stack below on mobile

**Accessibility**: `role="slider"`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow` on each thumb; keyboard arrow keys move thumb by 0.01

**shadcn/ui mapping**: Extends `Slider` primitive from `@radix-ui/react-slider`

---

### 7.2 range_slider

**Visual**: Standard dual-thumb range slider, neutral track color (no gradient). Thumbs labeled with current values.

**Interaction Model**: Identical to `gradient_slider` but without color encoding. Used for non-score numeric fields.

**Validation**: Enforces `min ≤ max`; swaps thumbs if crossed

**shadcn/ui mapping**: `Slider` from `@radix-ui/react-slider`

---

### 7.3 currency_slider

**Visual**: Range slider with £ symbol prefix on both input fields. Values displayed with 2 decimal places.

**Interaction Model**:
- Slider for coarse tuning; text inputs for precise entry
- £ prefix is non-editable display element
- Comma-separated thousands formatting on display; stripped on parse

**Validation**: Non-negative values only; max 2 decimal places enforced

**shadcn/ui mapping**: `Slider` + `Input` with `InputGroup` for £ prefix

---

### 7.4 pct_slider

**Visual**: Range slider bounded [0, 100] with `%` suffix on value labels. Track is neutral; no gradient.

**Interaction Model**: Values in [0, 100]; slider step = 0.1; text inputs clamped to [0, 100]

**shadcn/ui mapping**: `Slider` with `max={100}` and `step={0.1}`

---

### 7.5 range_input

**Visual**: Two side-by-side labeled text inputs (Min / Max). No slider. Used for fields with unbounded or very sparse distributions where a slider would be impractical.

**Interaction Model**: Direct numeric entry only; null on empty string; validation on blur

**Use cases**: `rank`, `root_bsr`, `category_rank`, `review_momentum`, `category_score_delta`

**shadcn/ui mapping**: `Input` components in flex row

---

### 7.6 currency_input

**Visual**: Single or paired text inputs with £ prefix. Used when only one bound is meaningful or for exact value entry.

**shadcn/ui mapping**: `InputGroup` with currency prefix

---

### 7.7 tri_toggle

**Visual**: Horizontal three-button segmented control with three labeled states:

```
[ Include ] [ Any ] [ Exclude ]
```

- **Include**: Filter passes only `true` values
- **Any** (default): No constraint — all values pass
- **Exclude**: Filter passes only `false` values

**Interaction Model**: Click to select; re-clicking active button returns to Any

**State encoding**: `true` → Include, `null` → Any, `false` → Exclude

**Accessibility**: `role="group"` with `aria-pressed` on each button

**shadcn/ui mapping**: `ButtonGroup` from `components/ui/button-group.tsx`

---

### 7.8 allow_block_list

**Visual**: Searchable, paginated list. Each list item has three inline buttons:

```
[ ✓ Allow ] [ – Neutral ] [ ✗ Block ]
```

- Search input at top filters visible items
- Pagination controls at bottom (default 20 items per page)
- Active allow/block counts shown as badge in section header

**Interaction Model**:
- Items default to Neutral (no constraint)
- Allow = add to `allowed` set
- Block = add to `excluded` set
- Mutual exclusivity enforced: allowing a blocked item removes it from excluded

**Lazy Loading**: Options fetched from backend `/parameter_ranges` endpoint; not embedded in bundle

**shadcn/ui mapping**: Custom component using `Input`, `Pagination`, `Badge`, `Button`

---

### 7.9 button_group

**Visual**: Horizontal segmented button group showing all enum options. One can be selected at a time; null selection shown as no button highlighted.

**Use cases**: `demand_class`, `bb_fulfillment_type`, `aggregation_type`

**shadcn/ui mapping**: `ButtonGroup` from `components/ui/button-group.tsx`

---

### 7.10 search_input

**Visual**: Single text input with magnifying glass icon. Clears button (×) appears when non-empty.

**Interaction Model**: Debounced — filter dispatched 300ms after last keystroke. Minimum 2 characters before filter activates.

**shadcn/ui mapping**: `Input` with icon and clear button overlay

---

### 7.11 Supplementary Controls

**Percentile Quick-Set Buttons**

Available on all `RangeNumeric`, `RangeCurrency`, `RangePercentage`, and `RangeScore` fields:

```
[ p5 ] [ p25 ] [ p50 ] [ p75 ] [ p95 ]
```

Each button sets the corresponding slider thumb to the precomputed dataset percentile value sourced from `/parameter_ranges`. Clicking `p5` on the min thumb sets `min = dataset_p5` for that field.

**Standard Deviation Bands**

For fields where statistical distribution context is useful:

```
[ μ±1σ ] [ μ±2σ ]
```

Sets `[min, max]` to `[mean - N×stddev, mean + N×stddev]`, clamped to the field's legal domain.

**Reset Per-Field**

An `×` icon button on each filter row clears that field's filter back to `null` (both bounds). Shown only when field has a non-null filter active.

**Active Filter Count Badge**

Each collapsible section header displays a numeric badge showing how many fields within that section have non-null filters active. Example: `Scoring & Ranking (3)` — 3 filters set.

---

## §8 — Session Persistence & State Management

### 8.1 Session State (sessionStorage)

Survives page refresh. Cleared on tab close or browser session end.

```typescript
// Key
sessionStorage key: "giantseye_session_state"

// Schema
interface SessionState {
  // Workbook context
  workbookId: string;
  fileMetadata: ParseWorkbookResponse;

  // Filter state (v2)
  asinFilters: SerializedParameterFilter[];
  brandFilters: SerializedParameterFilter[];
  categoryFilters: SerializedParameterFilter[];

  // Allow/Block sets (serialized as arrays)
  allowCategories: string[];
  excludeCategories: string[];
  allowBrands: string[];
  excludeBrands: string[];
  excludeAsins: string[];

  // Grouping mode
  groupBy: "root" | "sub" | null;
  groupMode: "brand" | "asin" | null;

  // Schema version for forward compatibility
  schemaVersion: number;
}

// SerializedParameterFilter
interface SerializedParameterFilter {
  field_id: string;
  min: number | null;
  max: number | null;
  allowed: string[] | null;   // Set<string> serialized as Array
  excluded: string[] | null;  // Set<string> serialized as Array
  value: string | boolean | null; // for enum/tri-state
}
```

### 8.2 Preset State (localStorage)

Persists across browser restarts. Used for named filter configurations.

```typescript
// Key
localStorage key: "giantseye_filter_presets"

// Schema
interface FilterPreset {
  id: string;           // UUID
  name: string;         // User-facing label
  createdAt: string;    // ISO 8601
  updatedAt: string;
  schemaVersion: number;
  asinFilters: SerializedParameterFilter[];
  brandFilters: SerializedParameterFilter[];
  categoryFilters: SerializedParameterFilter[];
  allowCategories: string[];
  excludeCategories: string[];
  allowBrands: string[];
  excludeBrands: string[];
  excludeAsins: string[];
  groupBy: "root" | "sub" | null;
  groupMode: "brand" | "asin" | null;
}

// Storage root
type PresetStorage = FilterPreset[];
```

### 8.3 Serialization Rules

| Type | Serialization | Hydration |
|------|--------------|-----------|
| `Set<string>` | `Array.from(set)` | `new Set(array)` |
| `null` | `null` (preserved) | `null` |
| `undefined` | converted to `null` | `null` |
| `number` | JSON number | `parseFloat()` |
| `boolean` | JSON boolean | direct |
| `string` | JSON string | direct |

### 8.4 Schema Version Handling

On hydration:
1. Read `schemaVersion` from stored object
2. If `schemaVersion !== CURRENT_SCHEMA_VERSION`: discard stored state, initialize fresh
3. If field present in storage but not in current schema: ignore (forward compatibility)
4. If field in current schema but absent from storage: use default (backward compatibility)

Current schema version: **2**

---

## §9 — Filter Interaction & Dependency Model

### 9.1 Independent Filters

The following filter groups are fully independent — they can be applied in any order and their combination is commutative:

- All `RangeNumeric` filters (within the same filter tier)
- All `RangeCurrency` filters
- All `RangePercentage` filters
- All `RangeScore` filters
- All `BooleanTriState` filters
- All `EnumSingleSelect` filters

**Formal statement**: For independent σ_a (field a) and σ_b (field b) where a ≠ b:
```
σ_a(σ_b(D)) = σ_b(σ_a(D))
```

### 9.2 Dependent Filters

**Subcategory depends on Category**:
- Available values for `subcategory` are scoped to products in the currently selected categories
- This is a UI-layer dependency: the option list for `subcategory` is filtered based on `category` selection
- Computationally (backend), both are independent predicates applied to the same product record

**Product Family depends on Category**:
- Same pattern as subcategory — option list scoped by category selection

**Brand Average Score is conceptually coupled to Brand Filter**:
- `brand_avg_score` on an ASIN filter reflects the mean score for that brand computed on full `D`
- Due to immutability, filtering by brand does not change `brand_avg_score` values on remaining products
- This is a UI-informational dependency only, not a computational one

### 9.3 Cascade Evaluation Order

The cascade order is enforced by the backend filter engine:

```
Step 1: Apply category_filters to D → C (category-eligible products)
Step 2: Apply brand_filters to C  → B (brand-eligible products)
Step 3: Apply asin_filters to B   → E (eligible universe)
Step 4: Run GreedyPCM on E        → P (portfolio)
```

**Cascade Guarantee**: A product must pass all three tiers to enter the eligible universe. Category exclusion transitively removes all brands and ASINs in that category.

### 9.4 Filter Count Semantics

The total number of effective filter constraints is:
```
N_active = |{f : min_f ≠ null}| + |{f : max_f ≠ null}|
         + |{f : allowed_f ≠ ∅}| + |{f : excluded_f ≠ ∅}|
         + |{f : value_f ≠ null}|
```

Displayed in the UI as a badge on each filter section header.

---

## §10 — Greedy PCM Algorithm Integration

### 10.1 Formal Specification

```
Algorithm: GreedyPortfolioConstruction
─────────────────────────────────────────────────────────
Input:
  E      = eligible product universe (post all-tier filter)
  B      = total budget (£)
  r      = reserve_pct ∈ [0, 1]        // portion of budget held in reserve
  d      = discount_rate ∈ (0, 1]      // wholesale discount factor
  q      = minimum_order_quantity       // units per order
  c      = max_concentration ∈ (0, 1]  // max budget share per product
  m      = max_brands                   // maximum distinct brands in portfolio

Output:
  P = selected portfolio, structured as {(brand, [products])}
─────────────────────────────────────────────────────────
Process:
  B_eff ← B × (1 - r)                  // effective deployable budget

  brands ← group E by brand
  sort brands by portfolio_fit_score DESC  // see §10.2 for tie-breaking

  P ← ∅

  for each brand in sorted_brands:
    if |P| ≥ m:
      break                              // brand cap reached

    selected_products ← ∅

    for each product in brand.products sorted by final_score DESC:
      cost ← product.bb_price × d × q

      if cost / B > c:
        continue                         // concentration limit violated

      if cost > B_eff:
        continue                         // insufficient remaining budget

      selected_products ← selected_products ∪ {product}
      B_eff ← B_eff - cost

    if selected_products ≠ ∅:
      P ← P ∪ {(brand, selected_products)}

  return P
```

### 10.2 Brand Ordering: portfolio_fit_score

Brands are ranked by `portfolio_fit_score` with a 6-level tie-breaking cascade:

1. `brand_score` (Bayesian-shrunk quality) DESC
2. `avg_product_score` DESC
3. `best_product_score` DESC
4. `products_in_dataset` DESC (more products = more selection options)
5. `brand_revenue_share_pct` DESC
6. `brand` ASC (alphabetical, deterministic tiebreaker)

### 10.3 Determinism Proof

Given identical inputs (E, B, r, d, q, c, m), the output P is uniquely determined:

1. **Brand ordering is deterministic**: 6-level tie-breaking with a final alphabetical sort ensures no ties
2. **Product ordering within brand is deterministic**: sorted by `final_score` DESC; ties broken by `asin` ASC
3. **Budget deduction is sequential**: each product is evaluated and committed one at a time, no parallel decisions
4. **Concentration check is deterministic**: `cost/B` uses the fixed total budget `B`, not the running remainder

Therefore `GreedyPCM(E, B, r, d, q, c, m)` is a pure function.

### 10.4 Relationship to Filter Schema

The greedy algorithm operates exclusively on `E`. The filter schema in §4–§6 defines how `E` is derived from `D`. The algorithm never accesses D directly; all metric values used for sorting are pre-computed immutable properties of each product/brand record.

---

## §11 — Testing Methodology

### 11.1 Unit Tests (per filter type)

**RangeNumeric / RangeCurrency / RangePercentage / RangeScore**:

| Test | Description |
|------|-------------|
| At min boundary | `x = min` → pass |
| At max boundary | `x = max` → pass |
| Below min | `x = min - ε` → fail |
| Above max | `x = max + ε` → fail |
| Null min (unbounded below) | `x = -∞` → pass |
| Null max (unbounded above) | `x = +∞` → pass |
| Both null | any `x` → pass |
| Type coercion | `"42"` (string) → `42` (numeric) → evaluated |
| NaN rejection | `NaN` → reject at validation layer |
| Missing field, allow_missing=false | product lacks field → fail |
| Missing field, allow_missing=true | product lacks field → pass |

**BooleanTriState**:

| Test | Description |
|------|-------------|
| filter=true, x=true | pass |
| filter=true, x=false | fail |
| filter=false, x=true | fail |
| filter=false, x=false | pass |
| filter=null, x=true | pass |
| filter=null, x=false | pass |
| filter=null, x=null | pass |
| filter=true, x=null | fail (strict true required) |

**MultiSelectAllowBlock**:

| Test | Description |
|------|-------------|
| allowed=∅, excluded=∅ | all pass |
| allowed={A,B}, x=A | pass |
| allowed={A,B}, x=C | fail |
| excluded={A}, x=A | fail |
| excluded={A}, x=B | pass |
| allowed={A}, excluded={A} | rejected at validation (illegal state) |

### 11.2 Integration Tests (cascade)

| Test Scenario | Expected Behavior |
|--------------|-------------------|
| Category exclusion | Excluding category C removes all products with `category=C`, including all brands and ASINs under C |
| Brand exclusion | Excluding brand B removes all products with `brand=B` regardless of category filter outcome |
| Combined: category allow + brand exclude | Only products in allowed categories AND not in excluded brands |
| Score range + risk flag | Products must pass both `final_score ≥ 0.6` AND `supply_risk = false` |
| Budget concentration in greedy | Products with `cost/B > c` never appear in output regardless of score |

### 11.3 Property-Based Tests

These properties must hold for **all** valid filter configurations and **all** valid datasets:

| Property | Formal Statement |
|----------|-----------------|
| Monotonicity | Adding any filter constraint: `|σ_new(D)| ≤ |σ_old(D)|` |
| Idempotence | `σ(σ(D)) = σ(D)` for any σ |
| Commutativity | For independent σ_a, σ_b: `σ_a(σ_b(D)) = σ_b(σ_a(D))` |
| Subset | `σ(D) ⊆ D` always |
| Immutability | For any `p ∈ σ(D)`: `m(p)` identical before and after filter |
| Empty dataset | `σ(∅) = ∅` for any σ |
| Identity filter | Filter with all null bounds: `σ_id(D) = D` |

### 11.4 Performance Benchmarks

| Scenario | Target Latency |
|----------|---------------|
| 10,000 ASINs × 67 asin_filters | < 500 ms |
| 1,000 brands × 19 brand_filters | < 100 ms |
| 50 categories × 25 category_filters | < 50 ms |
| Full cascade: all three tiers | < 750 ms |
| Greedy PCM on 5,000 eligible products | < 200 ms |
| Session state serialize/deserialize | < 10 ms |
| Filter preset load from localStorage | < 5 ms |

Benchmarks measured at the pcmEngine layer (Python), excluding network latency.

---

## §12 — Implementation Roadmap

### Phase A — Backend: Typed Filter Definitions & Parameter Ranges

**Scope**: Extend pcmEngine to expose full typed filter metadata

**Deliverables**:
- Typed `ParameterFilter` schema for all 111 fields (67 asin + 19 brand + 25 category)
- `/parameter_ranges` endpoint returns dataset statistics for each field: `{min, max, p5, p25, p50, p75, p95, mean, stddev}` for numeric fields; `{options: [...]}` for enum/multi-select fields
- Filter engine updated to handle all 7 filter types with correct null semantics
- Brand and category filter tiers integrated into cascade evaluation
- Unit and integration test suite for filter engine

**Key files**:
- `pcmEngine/src/pcm_engine/filtering/` — filter predicate implementations
- `pcmEngine/src/pcm_engine/api/` — endpoint handlers
- `pcmEngine/tests/test_phase4_filtering.py` — extended test coverage

---

### Phase B — Frontend: Filter Section Components

**Scope**: Implement one React component per filter group, all backed by `FILTER_METADATA` registry

**Deliverables**:
- Extend `GiantsEye/lib/filter-metadata.ts` with full 111-field registry
- Implement all 10 UI control types (§7) as reusable components
- Brand filter section component (`filter-sections/brand-filters.tsx`)
- Category filter section component (`filter-sections/category-filters.tsx`)
- Extended ASIN filter sections for all 9 groups
- Percentile quick-set buttons wired to `/parameter_ranges` data
- Active filter count badges on all section headers

**Key files**:
- `GiantsEye/components/portfolio/filter-sections/` — per-group section components
- `GiantsEye/components/ui/filter-label.tsx` — TooltipLabel integration
- `GiantsEye/lib/filter-metadata.ts` — centralized registry

---

### Phase C — Session Persistence + Preset Schema v2

**Scope**: Upgrade session/preset state to support full v2 filter schema

**Deliverables**:
- Update `FilterContext.tsx` to include brand and category filter state
- Migrate `sessionStorage` schema to v2 (with version checking and graceful discard)
- Update `localStorage` preset schema to v2
- Serialize/deserialize Set↔Array for all MultiSelect fields
- Preset UI: save, load, delete, rename presets

**Key files**:
- `GiantsEye/contexts/FilterContext.tsx`
- `GiantsEye/lib/filter-request.ts` — request serialization to pcmEngine format

---

### Phase D — Test Suite & Benchmarks

**Scope**: Comprehensive testing across all tiers

**Deliverables**:
- Unit tests: all 7 filter types × boundary/null/missing-field cases
- Integration tests: full cascade scenarios
- Property-based tests using Hypothesis (Python) or fast-check (TypeScript)
- Performance benchmark suite with automated regression gates
- CI pipeline integration for benchmark tracking

**Key files**:
- `pcmEngine/tests/test_phase4_filtering.py` — extended
- `GiantsEye/__tests__/filter-*.test.tsx` — frontend filter component tests

---

### Field Count Summary

| Filter Dictionary | Fields |
|------------------|--------|
| `asin_filters` | 67 |
| `brand_filters` | 19 |
| `category_filters` | 25 |
| **Total** | **111** |

### Filter Type Distribution

| Type | Count (all tiers) |
|------|------------------|
| RangeNumeric | 28 |
| RangeCurrency | 12 |
| RangePercentage | 32 |
| RangeScore | 14 |
| BooleanTriState | 11 |
| MultiSelectAllowBlock | 17 |
| EnumSingleSelect | 3 |
| TextSearch | 2 |
| **Total** | **119** (some fields count across tiers) |

---

*End of V2 Filter Schema Research Document — v1.0*
