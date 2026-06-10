from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class ColumnMappingResult:
    """
    Result of mapping workbook headers to canonical/internal field IDs.
    """

    mapped: dict[str, int]  # canonical_field_id -> column_index
    unmatched_headers: list[str]  # raw headers that couldn't be mapped
    unmapped_fields: list[str]  # canonical fields not found


# --- Canonical field IDs -> workbook display header variants ---
# Source: pcmEngine/PCM_FILTER_SPECIFICATION_v2.md (ASIN_INGESTION_MAP, BRAND_INGESTION_MAP, CATEGORY_INGESTION_MAP)
#
# NOTE:
# - Keys are canonical IDs (internal)
# - Values are workbook header display names that the scoring engine outputs.
# - Matching is case-insensitive and whitespace-tolerant.
# - A simple "emoji prefix stripping" is included (spec calls out emoji-prefixed headers).
#
# This file purposely stores only the ingestion maps defined in the spec.


ASIN_INGESTION_MAP: dict[str, str] = {
    # Ranked Products sheet uses "Display ASIN" / "Family ASIN".
    # For Phase 3 we primarily ingest the per-row display ASIN.
    "asin": "Display ASIN",
    "final_score": "Score",
    "score_percentile": "Score Percentile %",
    "demand_score": "Demand",
    "competition_score": "Competition",
    "economics_score": "Economics",
    "listing_score": "Listing",
    "composite_score": "Composite",
    "risk_multiplier": "Risk Multiplier",
    "root_bsr": "Root BSR",
    "root_top_pct": "Root Top %",
    "sub_top_pct": "Sub Top %",
    "monthly_sales": "Monthly Sales",
    "monthly_sales_percentile": "Monthly Sales Percentile %",
    "rank_drops_90d": "Rank Drops 90d",
    "demand_class": "Demand Class",
    "sales_change_90d_pct": "Sales Change 90d%",
    "bb_oos_90d_pct": "BB OOS 90d%",
    "top_seller_pct": "Top Seller %",
    "winner_count": "Winner Count",
    "flipability": "Flipability",
    "bb_price": "BB Price",
    "bb_price_90d_avg": "BB Price 90d Avg",
    "bb_lowest": "BB Lowest",
    "wholesale_cost": "Wholesale Cost (90d Avg - 30%)",
    "fee_ratio_pct": "Fee Ratio %",
    "price_cv_pct": "Price CV %",
    "price_floor_risk_pct": "Price Floor %",
    "weight_efficiency": "Weight Efficiency",
    "est_revenue": "Total Est Revenue",
    "dataset_sales_share_pct": "Dataset Sales Share %",
    "dataset_revenue_share_pct": "Dataset Revenue Share %",
    "category_avg_score": "Category Avg Score",
    "brand_avg_score": "Brand Avg Score",
    "category_score_delta": "Category Score Delta",
    "rating": "Rating",
    "rating_count": "Rating Count",
    "perceived_quality": "Perceived Quality",
    "review_momentum": "Review Momentum",
    "a_plus_content": "A+ Content",
    "brand_store": "Brand Store",
    "supply_risk": "Supply Risk",
    "pl_flag": "PL Flag",
    "heat_sensitive": "Heat",
    "unqualified_bb": "Unqualified",
    "price_war": "Price War",
    "bb_monopoly": "Monopoly",
    "heavy_item": "Heavy",
    "ip_concern": "IP Concern Y/N",
    "category": "Category",
    "subcategory": "Subcategory",
    "product_family": "Product Family",
    "brand": "Brand",
    "bb_fulfillment_type": "BB Fulfillment Type",
    "aggregation_type": "Aggregation Type",
    "child_count": "Child Count",
    "approval_status": "Approval Status",
    "variation_family": "Family ASIN",
    "category_rank": "Category Rank",
    "est_unit_cost": "Est Unit Cost",
    "max_units": "Max Units",
    "moq_pass": "MOQ Pass",
    "cost_for_moq": "Cost for MOQ",
    "budget_remaining": "Budget Remaining",
    "variation_count": "Children",
}

BRAND_INGESTION_MAP: dict[str, str] = {
    "brand_score": "Brand Score",
    "avg_product_score": "Avg Product Score",
    "constituent_std_dev": "Constituent Score Std Dev",
    "best_product_score": "Best Product Score",
    "brand_rank": "Rank",
    "avg_bb_price": "Avg BB Price",
    "avf_price": "AVF Price",
    "avg_est_cost": "Avg Est Cost 30%",
    "brand_dataset_revenue_share_pct": "Dataset Revenue Share %",
    "products_in_dataset": "Products in Dataset",
    "dataset_product_share_pct": "Dataset Product Share %",
    "primary_category": "Primary Category",
    "primary_category_share_pct": "Primary Category Share %",
    "top_subcategory": "Top Subcategory",
    "top_subcategory_share_pct": "Top Subcategory Share %",
    "not_eligible_count": "Not Eligible Count",
    "ip_concern_count": "IP Concern Count",
    "restricted_count": "Restricted Count",
    "brand_note": "Brand Note",
}

# Additional header aliases per canonical field (checked after primary map).
ASIN_INGESTION_ALIASES: dict[str, tuple[str, ...]] = {
    "variation_family": ("Parent ASIN", "Variation Family", "Parent"),
}

CATEGORY_INGESTION_MAP: dict[str, str] = {
    "opportunity_score": "Opportunity Score",
    "median_score": "Median Score",
    "score_std_dev": "Score Std Dev",
    "score_variance": "Score Variance",
    "score_iqr": "Score IQR",
    "cat_products_in_dataset": "Products in Dataset",
    "cat_dataset_product_share_pct": "Dataset Product Share %",
    "avg_monthly_sales": "Avg Monthly Sales",
    "total_revenue": "Total Revenue",
    "cat_dataset_revenue_share_pct": "Dataset Revenue Share %",
    "avg_fee_ratio_pct": "Avg Fee Ratio %",
    "fba_count_pct": "FBA Count %",
    "fbm_count_pct": "FBM Count %",
    "fba_sales_pct": "FBA Sales %",
    "fbm_sales_pct": "FBM Sales %",
    "brand_count": "Brand Count",
    "avg_brand_score": "Avg Brand Score",
    "dominant_brand": "Dominant Brand",
    "leading_product_family": "Leading Product Family",
    "leading_subcategory": "Leading Subcategory",
    "cat_not_eligible_count": "Not Eligible Count",
    "cat_ip_concern_count": "IP Concern Count",
    "cat_restricted_count": "Restricted Count",
}


def _strip_emoji_prefix(s: str) -> str:
    """
    Remove leading emoji / symbol prefixes followed by optional whitespace.
    Spec mentions emoji-prefixed headers; the example mapping removes them.
    """
    # Keep it conservative: only strip at start.
    # This regex targets a range of emoji blocks.
    s = s or ""
    return re.sub(
        r"^[\U0001F000-\U0001FFFF\u2600-\u27FF\u2700-\u27BF]+\s*", "", s
    ).strip()


def normalize_header(header: str) -> str:
    """
    Normalization for matching workbook headers.
    - strip whitespace
    - remove leading emoji prefix
    - lowercase
    - collapse internal whitespace to single spaces
    """
    if header is None:
        return ""
    clean = _strip_emoji_prefix(str(header))
    clean = clean.strip().lower()
    clean = re.sub(r"\s+", " ", clean)
    return clean


def map_headers_to_canonical(
    sheet_headers: Iterable[str],
    ingestion_map: dict[str, str],
    aliases: dict[str, tuple[str, ...]] | None = None,
) -> ColumnMappingResult:
    """
    Map workbook display headers to canonical internal field IDs.

    Returns:
      - mapped: {canonical_field_id: column_index}
      - unmatched_headers: list of raw header strings that didn't match anything
      - unmapped_fields: list of canonical fields not found in the headers

    Matching rules:
      - header matching is case-insensitive, whitespace-tolerant
      - emoji prefix stripped from headers before matching
      - ingestion_map values are treated as the canonical display header names
    """
    headers = list(sheet_headers)

    normalized_to_index: dict[str, int] = {}
    for idx, raw in enumerate(headers):
        normalized_to_index.setdefault(normalize_header(raw), idx)

    mapped: dict[str, int] = {}
    unmatched_headers: list[str] = []
    found_canonicals: set[str] = set()

    # Build a reverse mapping: normalized display header -> canonical field IDs.
    # Note: multiple canonical IDs could share same display name in theory; we take first.
    display_normalized_to_canonical: dict[str, str] = {}
    for canonical_field, display_name in ingestion_map.items():
        display_normalized_to_canonical.setdefault(
            normalize_header(display_name), canonical_field
        )

    if aliases:
        for canonical_field, display_names in aliases.items():
            for display_name in display_names:
                display_normalized_to_canonical.setdefault(
                    normalize_header(display_name), canonical_field
                )

    for raw in headers:
        norm = normalize_header(raw)
        if not norm:
            continue
        if norm in display_normalized_to_canonical:
            canonical_field = display_normalized_to_canonical[norm]
            if canonical_field not in mapped:
                mapped[canonical_field] = normalized_to_index.get(
                    norm, headers.index(raw)
                )
                found_canonicals.add(canonical_field)
        else:
            unmatched_headers.append(str(raw))

    unmapped_fields = [k for k in ingestion_map.keys() if k not in mapped]
    return ColumnMappingResult(
        mapped=mapped,
        unmatched_headers=unmatched_headers,
        unmapped_fields=unmapped_fields,
    )
