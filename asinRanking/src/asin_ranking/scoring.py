from __future__ import annotations

from collections import Counter, defaultdict
import math
import sqlite3
import statistics

from .analytics import clamp01, safe_mean, share_pct
from .helpers import (
    bsr_pct_to_score,
    flipability_score,
    json_dumps,
    json_loads,
    now_iso,
    weighted_average,
)
from .ingest import fetch_normalized_products
from .reference import (
    get_active_reference_set,
    load_category_aliases,
    load_category_sizes,
)


PILLAR_WEIGHTS = {
    "demand": 0.35,
    "competition": 0.25,
    "economics": 0.25,
    "listing": 0.15,
}

BUDGET = 2000.0
PURCHASE_DISCOUNT = 0.60
MOQ = 10


def percentile_rank(
    values: list[float | None], higher_is_better: bool = True
) -> list[float]:
    indexed = [(index, value) for index, value in enumerate(values)]
    valid = [(index, value) for index, value in indexed if value is not None]
    if not valid:
        return [0.5] * len(values)

    valid.sort(key=lambda item: item[1])
    total = len(valid)
    result = [0.5] * len(values)
    for rank_position, (index, _) in enumerate(valid):
        percentile = rank_position / max(total - 1, 1)
        result[index] = percentile if higher_is_better else 1.0 - percentile
    return result


def resolve_category_name(
    raw_name: str | None, alias_map: dict[str, str], category_sizes: dict[str, int]
) -> str:
    if not raw_name:
        return "Unknown"

    candidates = [raw_name.strip()]
    lowered = raw_name.strip().lower()
    if lowered not in candidates:
        candidates.append(lowered)

    for candidate in candidates:
        if candidate in category_sizes:
            return candidate
        alias = alias_map.get(candidate)
        if alias and alias in category_sizes:
            return alias
        if alias:
            return alias

    return raw_name.strip()


def compute_supply_risk(entity: dict[str, object]) -> bool:
    bb_oos = entity.get("bb_oos_90d") or 0
    new_oos = entity.get("new_oos_90d") or 0
    bb_stock = entity.get("bb_stock")
    return bool(bb_oos > 10 or new_oos > 5 or (bb_stock is not None and bb_stock == 0))


def compute_pl_flag(entity: dict[str, object]) -> bool:
    brand = str(entity.get("brand") or "").strip().lower()
    seller = str(entity.get("bb_seller_name") or "").strip().lower()
    if not brand or not seller:
        return False
    return brand in seller or seller in brand


def compute_derived_fields(
    entity: dict[str, object],
    alias_map: dict[str, str],
    category_sizes: dict[str, int],
) -> dict[str, object]:
    resolved_category = resolve_category_name(
        str(
            entity.get("sales_rank_reference") or entity.get("root_category") or ""
        ).strip()
        or None,
        alias_map,
        category_sizes,
    )
    entity["resolved_category"] = resolved_category

    root_bsr = entity.get("sales_rank_current")
    category_size = category_sizes.get(resolved_category)
    if root_bsr is not None and category_size:
        entity["root_top_pct"] = (float(root_bsr) / float(category_size)) * 100.0
    else:
        entity["root_top_pct"] = None

    subcategory_ranks = (
        json_loads(entity.get("subcategory_ranks_json"), default=[]) or []
    )
    if subcategory_ranks:
        best_sub = min(
            subcategory_ranks, key=lambda entry: entry.get("top_pct", float("inf"))
        )
        entity["best_sub_top_pct"] = best_sub.get("top_pct")
        entity["best_sub_name"] = best_sub.get("subcategory")
        entity["best_sub_rank"] = best_sub.get("rank")
    else:
        entity["best_sub_top_pct"] = None
        entity["best_sub_name"] = None
        entity["best_sub_rank"] = None

    bb_price = entity.get("bb_price")
    bb_price_90d = entity.get("bb_price_90d")
    fba_fee = entity.get("fba_fee") or 0
    referral_fee_amt = entity.get("referral_fee_amt") or 0
    if bb_price and bb_price > 0:
        entity["fee_ratio"] = ((fba_fee + referral_fee_amt) / bb_price) * 100.0
    else:
        entity["fee_ratio"] = None

    if bb_price and bb_price > 0 and entity.get("bb_std_dev_90d") is not None:
        entity["price_cv"] = (entity["bb_std_dev_90d"] / bb_price) * 100.0
    else:
        entity["price_cv"] = None

    if bb_price and bb_price > 0 and entity.get("bb_lowest") is not None:
        entity["price_floor_risk"] = (
            (bb_price - entity["bb_lowest"]) / bb_price
        ) * 100.0
    else:
        entity["price_floor_risk"] = None

    weight = entity.get("package_weight_g") or entity.get("item_weight_g")
    if bb_price and bb_price > 0 and weight and weight > 0:
        entity["weight_efficiency"] = bb_price / weight
    else:
        entity["weight_efficiency"] = None

    rating = entity.get("rating")
    rating_count = entity.get("rating_count")
    if rating and rating_count and rating_count > 0:
        entity["perceived_quality"] = rating * math.log10(rating_count)
    else:
        entity["perceived_quality"] = None

    if entity.get("rating_count_drop_90d") is not None:
        entity["review_momentum"] = -float(entity["rating_count_drop_90d"])
    else:
        entity["review_momentum"] = None

    entity["est_revenue"] = (
        bb_price * entity["monthly_sales"]
        if bb_price and entity.get("monthly_sales")
        else None
    )
    entity["root_bsr_score"] = bsr_pct_to_score(entity["root_top_pct"])
    entity["sub_bsr_score"] = bsr_pct_to_score(entity["best_sub_top_pct"])
    entity["flipability_score"] = flipability_score(entity.get("flipability"))
    entity["fba_match_score"] = 1.0 if bool(entity.get("is_fba")) else 0.5
    entity["a_plus_score"] = 1.0 if bool(entity.get("has_a_plus")) else 0.0
    entity["brand_store_score"] = 1.0 if entity.get("brand_store") else 0.0

    entity["supply_risk"] = bool(
        entity.get("supply_risk_override", compute_supply_risk(entity))
    )
    entity["pl_flag"] = bool(entity.get("pl_flag_override", compute_pl_flag(entity)))
    entity["heat_flag"] = bool(
        entity.get("heat_flag_override", entity.get("is_heat_sensitive"))
    )
    entity["unqualified_flag"] = bool(
        entity.get("unqualified_flag_override", entity.get("bb_unqualified"))
    )
    entity["price_war_flag"] = bool(
        entity.get("price_war_flag_override", (entity.get("flipability") or 0) > 85)
    )
    entity["bb_monopoly_flag"] = bool(
        entity.get(
            "bb_monopoly_flag_override", (entity.get("top_seller_pct") or 0) >= 90
        )
    )
    entity["heavy_flag"] = bool(entity.get("heavy_flag_override", (weight or 0) > 5000))

    sales_change_90d = entity.get("sales_change_90d")
    if sales_change_90d is None:
        entity["demand_class"] = "UNKNOWN"
    elif abs(float(sales_change_90d)) <= 20:
        entity["demand_class"] = "STABLE"
    elif abs(float(sales_change_90d)) <= 50:
        entity["demand_class"] = "CYCLICAL"
    else:
        entity["demand_class"] = "VOLATILE"

    multiplier = 1.0
    if entity["pl_flag"]:
        multiplier *= 0.70
    if entity["heat_flag"]:
        multiplier *= 0.90
    if entity["unqualified_flag"]:
        multiplier *= 0.50
    if entity["price_war_flag"]:
        multiplier *= 0.90
    if entity["bb_monopoly_flag"]:
        multiplier *= 0.80
    if entity["heavy_flag"]:
        multiplier *= 0.95
    entity["risk_multiplier"] = max(0.40, multiplier)

    if bb_price:
        entity["est_unit_cost"] = bb_price * PURCHASE_DISCOUNT
        entity["max_affordable_units"] = (
            int(BUDGET / entity["est_unit_cost"]) if entity["est_unit_cost"] > 0 else 0
        )
        entity["moq_pass"] = entity["max_affordable_units"] >= MOQ
        entity["cost_for_moq"] = entity["est_unit_cost"] * MOQ
        entity["budget_remaining"] = (
            BUDGET - entity["cost_for_moq"] if entity["moq_pass"] else 0
        )
    else:
        entity["est_unit_cost"] = None
        entity["max_affordable_units"] = None
        entity["moq_pass"] = None
        entity["cost_for_moq"] = None
        entity["budget_remaining"] = None

    entity["bb_price_90d_avg"] = bb_price_90d
    entity["est_cost_30pct"] = (
        float(bb_price_90d) * 0.7 if bb_price_90d is not None else None
    )
    entity["est_wholesale_cost_30pct"] = entity["est_cost_30pct"]

    return entity


def aggregate_variations(products: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    standalone: list[dict[str, object]] = []

    for product in products:
        parent_asin = str(product.get("parent_asin") or "").strip()
        if parent_asin:
            grouped[parent_asin].append(product)
        else:
            standalone.append(product)

    entities: list[dict[str, object]] = []
    for parent_asin, children in grouped.items():
        representative = min(
            children,
            key=lambda child: (
                child["sales_rank_current"]
                if child.get("sales_rank_current") is not None
                else float("inf")
            ),
        )
        weights = [float(child.get("monthly_sales") or 1) for child in children]
        combined_subcategory_ranks: list[dict[str, object]] = []
        for child in children:
            combined_subcategory_ranks.extend(
                json_loads(child.get("subcategory_ranks_json"), default=[]) or []
            )

        rating_weight_pairs = []
        for child in children:
            review_weight = float(child.get("rating_count") or 0)
            if child.get("rating") is not None:
                rating_weight_pairs.append(
                    (
                        float(child["rating"]),
                        review_weight if review_weight > 0 else 1.0,
                    )
                )

        entity = {
            "dataset_id": representative.get("dataset_id"),
            "row_number": representative.get("row_number"),
            "entity_asin": parent_asin,
            "source_asin": representative.get("asin"),
            "asin": parent_asin,
            "title": representative.get("title"),
            "brand": representative.get("brand"),
            "brand_store": next(
                (
                    child.get("brand_store")
                    for child in children
                    if child.get("brand_store")
                ),
                representative.get("brand_store"),
            ),
            "parent_asin": parent_asin,
            "root_category": representative.get("root_category"),
            "sub_category": representative.get("sub_category"),
            "category_tree": representative.get("category_tree"),
            "url": representative.get("url"),
            "image": representative.get("image"),
            "sales_rank_current": min(
                (
                    child.get("sales_rank_current")
                    for child in children
                    if child.get("sales_rank_current") is not None
                ),
                default=None,
            ),
            "sales_rank_90d_avg": min(
                (
                    child.get("sales_rank_90d_avg")
                    for child in children
                    if child.get("sales_rank_90d_avg") is not None
                ),
                default=None,
            ),
            "sales_rank_reference": representative.get("sales_rank_reference"),
            "sales_rank_drops_90d": sum(
                float(child.get("sales_rank_drops_90d") or 0) for child in children
            ),
            "sales_rank_drop_pct_90d": weighted_average(
                list(
                    zip(
                        [child.get("sales_rank_drop_pct_90d") for child in children],
                        weights,
                    )
                )
            ),
            "subcategory_ranks_json": json_dumps(combined_subcategory_ranks),
            "monthly_sales": sum(
                float(child.get("monthly_sales") or 0) for child in children
            ),
            "sales_change_90d": weighted_average(
                list(
                    zip([child.get("sales_change_90d") for child in children], weights)
                )
            ),
            "rating": weighted_average(rating_weight_pairs),
            "rating_count": sum(
                float(child.get("rating_count") or 0) for child in children
            ),
            "rating_count_drop_90d": weighted_average(
                list(
                    zip(
                        [child.get("rating_count_drop_90d") for child in children],
                        weights,
                    )
                )
            ),
            "bb_price": weighted_average(
                list(zip([child.get("bb_price") for child in children], weights))
            ),
            "bb_price_90d": weighted_average(
                list(zip([child.get("bb_price_90d") for child in children], weights))
            ),
            "bb_drop_pct_90d": weighted_average(
                list(zip([child.get("bb_drop_pct_90d") for child in children], weights))
            ),
            "bb_lowest": weighted_average(
                list(zip([child.get("bb_lowest") for child in children], weights))
            ),
            "bb_stock": weighted_average(
                list(zip([child.get("bb_stock") for child in children], weights))
            ),
            "bb_oos_90d": weighted_average(
                list(zip([child.get("bb_oos_90d") for child in children], weights))
            ),
            "bb_seller_raw": representative.get("bb_seller_raw"),
            "bb_seller_name": representative.get("bb_seller_name"),
            "bb_seller_pct": weighted_average(
                list(zip([child.get("bb_seller_pct") for child in children], weights))
            ),
            "bb_std_dev_90d": weighted_average(
                list(zip([child.get("bb_std_dev_90d") for child in children], weights))
            ),
            "top_seller_pct": weighted_average(
                list(zip([child.get("top_seller_pct") for child in children], weights))
            ),
            "winner_count": weighted_average(
                list(zip([child.get("winner_count") for child in children], weights))
            ),
            "flipability": weighted_average(
                list(zip([child.get("flipability") for child in children], weights))
            ),
            "is_fba": 1 if any(bool(child.get("is_fba")) for child in children) else 0,
            "bb_unqualified": 1
            if any(bool(child.get("bb_unqualified")) for child in children)
            else 0,
            "bb_amazon_pct": weighted_average(
                list(zip([child.get("bb_amazon_pct") for child in children], weights))
            ),
            "fba_fee": weighted_average(
                list(zip([child.get("fba_fee") for child in children], weights))
            ),
            "referral_fee_pct": weighted_average(
                list(
                    zip([child.get("referral_fee_pct") for child in children], weights)
                )
            ),
            "referral_fee_amt": weighted_average(
                list(
                    zip([child.get("referral_fee_amt") for child in children], weights)
                )
            ),
            "new_oos_90d": weighted_average(
                list(zip([child.get("new_oos_90d") for child in children], weights))
            ),
            "new_offer_count": weighted_average(
                list(zip([child.get("new_offer_count") for child in children], weights))
            ),
            "package_weight_g": weighted_average(
                list(
                    zip([child.get("package_weight_g") for child in children], weights)
                )
            ),
            "item_weight_g": weighted_average(
                list(zip([child.get("item_weight_g") for child in children], weights))
            ),
            "package_dimension": weighted_average(
                list(
                    zip([child.get("package_dimension") for child in children], weights)
                )
            ),
            "is_heat_sensitive": 1
            if any(bool(child.get("is_heat_sensitive")) for child in children)
            else 0,
            "has_a_plus": 1
            if any(bool(child.get("has_a_plus")) for child in children)
            else 0,
            "listed_since": representative.get("listed_since"),
            "tracking_since": representative.get("tracking_since"),
            "product_type": representative.get("product_type"),
            "variation_attributes": representative.get("variation_attributes"),
            "locale": representative.get("locale"),
            "website_display_group": representative.get("website_display_group"),
            "is_variation": True,
            "child_count": len(children),
            "child_asins": [
                child.get("asin") for child in children if child.get("asin")
            ],
            "supply_risk_override": any(
                compute_supply_risk(child) for child in children
            ),
            "pl_flag_override": any(compute_pl_flag(child) for child in children),
            "heat_flag_override": any(
                bool(child.get("is_heat_sensitive")) for child in children
            ),
            "unqualified_flag_override": any(
                bool(child.get("bb_unqualified")) for child in children
            ),
            "price_war_flag_override": any(
                (child.get("flipability") or 0) > 85 for child in children
            ),
            "bb_monopoly_flag_override": any(
                (child.get("top_seller_pct") or 0) >= 90 for child in children
            ),
            "heavy_flag_override": any(
                (
                    (child.get("package_weight_g") or child.get("item_weight_g") or 0)
                    > 5000
                )
                for child in children
            ),
        }
        entities.append(entity)

    for product in standalone:
        entity = dict(product)
        entity["entity_asin"] = product.get("asin")
        entity["source_asin"] = product.get("asin")
        entity["is_variation"] = False
        entity["child_count"] = 1
        entity["child_asins"] = [product.get("asin")] if product.get("asin") else []
        entities.append(entity)

    return entities


def score_entities(entities: list[dict[str, object]]) -> list[dict[str, object]]:
    monthly_sales_values = [entity.get("monthly_sales") for entity in entities]
    rank_drop_values = [entity.get("sales_rank_drops_90d") for entity in entities]
    top_seller_values = [entity.get("top_seller_pct") for entity in entities]
    winner_count_values = [entity.get("winner_count") for entity in entities]
    fee_ratio_values = [entity.get("fee_ratio") for entity in entities]
    price_cv_values = [entity.get("price_cv") for entity in entities]
    price_floor_values = [entity.get("price_floor_risk") for entity in entities]
    weight_efficiency_values = [entity.get("weight_efficiency") for entity in entities]
    perceived_quality_values = [entity.get("perceived_quality") for entity in entities]
    review_momentum_values = [entity.get("review_momentum") for entity in entities]

    ms_pctiles = percentile_rank(monthly_sales_values, higher_is_better=True)
    rd_pctiles = percentile_rank(rank_drop_values, higher_is_better=True)
    ts_pctiles = percentile_rank(top_seller_values, higher_is_better=False)
    wc_pctiles = percentile_rank(winner_count_values, higher_is_better=True)
    fr_pctiles = percentile_rank(fee_ratio_values, higher_is_better=False)
    pcv_pctiles = percentile_rank(price_cv_values, higher_is_better=False)
    pfr_pctiles = percentile_rank(price_floor_values, higher_is_better=False)
    we_pctiles = percentile_rank(weight_efficiency_values, higher_is_better=True)
    pq_pctiles = percentile_rank(perceived_quality_values, higher_is_better=True)
    rm_pctiles = percentile_rank(review_momentum_values, higher_is_better=True)

    for index, entity in enumerate(entities):
        entity["ms_pctile"] = ms_pctiles[index]
        entity["rd_pctile"] = rd_pctiles[index]
        entity["ts_pctile"] = ts_pctiles[index]
        entity["wc_pctile"] = wc_pctiles[index]
        entity["fr_pctile"] = fr_pctiles[index]
        entity["pcv_pctile"] = pcv_pctiles[index]
        entity["pfr_pctile"] = pfr_pctiles[index]
        entity["we_pctile"] = we_pctiles[index]
        entity["pq_pctile"] = pq_pctiles[index]
        entity["rm_pctile"] = rm_pctiles[index]

        demand_score = (
            0.30 * entity["root_bsr_score"]
            + 0.30 * entity["sub_bsr_score"]
            + 0.25 * entity["ms_pctile"]
            + 0.15 * entity["rd_pctile"]
        )
        competition_score = (
            0.40 * entity["ts_pctile"]
            + 0.30 * entity["wc_pctile"]
            + 0.20 * entity["flipability_score"]
            + 0.10 * entity["fba_match_score"]
        )
        economics_score = (
            0.40 * entity["fr_pctile"]
            + 0.30 * entity["pcv_pctile"]
            + 0.20 * entity["pfr_pctile"]
            + 0.10 * entity["we_pctile"]
        )
        listing_score = (
            0.50 * entity["pq_pctile"]
            + 0.20 * entity["rm_pctile"]
            + 0.15 * entity["a_plus_score"]
            + 0.15 * entity["brand_store_score"]
        )

        composite_score = (
            PILLAR_WEIGHTS["demand"] * demand_score
            + PILLAR_WEIGHTS["competition"] * competition_score
            + PILLAR_WEIGHTS["economics"] * economics_score
            + PILLAR_WEIGHTS["listing"] * listing_score
        )

        entity["demand_score"] = demand_score
        entity["competition_score"] = competition_score
        entity["economics_score"] = economics_score
        entity["listing_score"] = listing_score
        entity["composite_score"] = composite_score
        entity["final_score"] = composite_score * entity["risk_multiplier"]

    final_score_values = [entity["final_score"] for entity in entities]
    score_pctiles = percentile_rank(final_score_values, higher_is_better=True)
    score_mean = statistics.mean(final_score_values) if final_score_values else 0.0
    score_stddev = (
        statistics.stdev(final_score_values) if len(final_score_values) > 1 else 0.0
    )
    for index, entity in enumerate(entities):
        entity["score_pctile"] = score_pctiles[index]
        entity["score_zscore"] = (
            (entity["final_score"] - score_mean) / score_stddev
            if score_stddev > 0
            else 0.0
        )
        entity["score_band"] = (
            "Top 1%"
            if entity["score_pctile"] >= 0.99
            else "Top 5%"
            if entity["score_pctile"] >= 0.95
            else "Top 10%"
            if entity["score_pctile"] >= 0.90
            else "Top 25%"
            if entity["score_pctile"] >= 0.75
            else "Upper Half"
            if entity["score_pctile"] >= 0.50
            else "Lower Half"
            if entity["score_pctile"] >= 0.25
            else "Bottom Quartile"
        )

    entities.sort(key=lambda item: item["final_score"], reverse=True)
    category_rank_counter: defaultdict[str, int] = defaultdict(int)
    for rank, entity in enumerate(entities, start=1):
        entity["rank"] = rank
        category = str(entity.get("resolved_category") or "Unknown")
        category_rank_counter[category] += 1
        entity["category_rank"] = category_rank_counter[category]
    return entities


def compute_brand_aggregation(
    entities: list[dict[str, object]],
) -> list[dict[str, object]]:
    grouped: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        brand = str(entity.get("brand") or "").strip()
        if brand:
            grouped[brand].append(entity)

    all_scores = [float(entity["final_score"]) for entity in entities]
    total_entities = len(entities)
    total_revenue = sum(float(entity.get("est_revenue") or 0) for entity in entities)
    total_monthly_sales = sum(
        float(entity.get("monthly_sales") or 0) for entity in entities
    )
    max_product_count = max((len(products) for products in grouped.values()), default=1)

    brands: list[dict[str, object]] = []
    for brand, products in grouped.items():
        product_count = len(products)
        scores = [float(product["final_score"]) for product in products]
        brand_mean = statistics.mean(scores)
        categories = [
            str(product.get("resolved_category") or "Unknown") for product in products
        ]
        category_counts = Counter(categories)
        primary_category, primary_category_count = category_counts.most_common(1)[0]
        subcategories = [
            str(product.get("best_sub_name") or "Unknown") for product in products
        ]
        subcategory_counts = Counter(subcategories)
        top_subcategory, top_subcategory_count = subcategory_counts.most_common(1)[0]
        brand_revenue = sum(
            float(product.get("est_revenue") or 0) for product in products
        )
        avg_revenue = brand_revenue / product_count if product_count else 0
        avg_bb_price = safe_mean([product.get("bb_price") for product in products])
        avg_bb_price_90d = safe_mean(
            [product.get("bb_price_90d_avg") for product in products]
        )
        avg_est_cost_30pct = safe_mean(
            [product.get("est_cost_30pct") for product in products]
        )
        brand_monthly_sales = sum(
            float(product.get("monthly_sales") or 0) for product in products
        )
        score_stddev = statistics.stdev(scores) if product_count > 1 else 0.0
        score_variance = statistics.variance(scores) if product_count > 1 else 0.0
        scale_weight = (
            math.log1p(product_count) / math.log1p(max_product_count)
            if max_product_count > 1
            else 1.0
        )
        brand_score = clamp01(0.90 * brand_mean + 0.10 * scale_weight)
        best_product = max(products, key=lambda product: product["final_score"])
        worst_product = min(products, key=lambda product: product["final_score"])

        if product_count == 1:
            brand_note = "Single product in dataset"
        elif product_count <= 3:
            brand_note = "Small footprint in dataset"
        elif len(category_counts) >= 3:
            brand_note = "Broad footprint across categories"
        else:
            brand_note = "Multi-product footprint"

        brands.append(
            {
                "brand": brand,
                "brand_score": brand_score,
                "avg_brand_score": brand_mean,
                "raw_mean": brand_mean,
                "count_weighted_mean": brand_score,
                "confidence_lower": brand_mean,
                "confidence_upper": brand_mean,
                "ci_width": 0.0,
                "product_count": product_count,
                "product_share_pct": share_pct(product_count, total_entities),
                "shrinkage": 0.0,
                "scale_weight": scale_weight,
                "score_stddev": score_stddev,
                "score_variance": score_variance,
                "primary_category": primary_category,
                "primary_category_share_pct": share_pct(
                    primary_category_count, product_count
                ),
                "category_count": len(category_counts),
                "categories": ", ".join(sorted(set(categories))),
                "top_subcategory": top_subcategory,
                "top_subcategory_share_pct": share_pct(
                    top_subcategory_count, product_count
                ),
                "subcategory_count": len(subcategory_counts),
                "total_revenue": brand_revenue,
                "avg_revenue": avg_revenue,
                "avg_bb_price": avg_bb_price,
                "avg_bb_price_90d": avg_bb_price_90d,
                "avg_est_cost_30pct": avg_est_cost_30pct,
                "avf_price": avg_bb_price_90d,
                "revenue_share_pct": share_pct(brand_revenue, total_revenue),
                "total_monthly_sales": brand_monthly_sales,
                "sales_share_pct": share_pct(brand_monthly_sales, total_monthly_sales),
                "best_product_score": best_product["final_score"],
                "worst_product_score": worst_product["final_score"],
                "best_product": best_product.get("title"),
                "best_product_asin": best_product.get("entity_asin"),
                "brand_note": brand_note,
                "flag": brand_note,
            }
        )

    brands.sort(key=lambda item: item["brand_score"], reverse=True)
    for rank, brand in enumerate(brands, start=1):
        brand["brand_rank"] = rank
    return brands


def list_runs(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    return connection.execute(
        """
        SELECT sr.*, d.name AS dataset_name
        FROM scoring_runs sr
        JOIN datasets d ON d.id = sr.dataset_id
        ORDER BY sr.id DESC
        """
    ).fetchall()


def run_analysis(
    connection: sqlite3.Connection,
    dataset_id: int,
    reference_set_id: int | None = None,
    profile_name: str = "default",
) -> int:
    dataset = connection.execute(
        "SELECT * FROM datasets WHERE id = ?", (dataset_id,)
    ).fetchone()
    if dataset is None:
        raise ValueError(f"Dataset {dataset_id} was not found.")

    if reference_set_id is None:
        reference_set = get_active_reference_set(
            connection, marketplace=dataset["marketplace"] or "co.uk"
        )
        reference_set_id = int(reference_set["id"])
    else:
        reference_set = connection.execute(
            "SELECT * FROM reference_sets WHERE id = ?", (reference_set_id,)
        ).fetchone()
        if reference_set is None:
            raise ValueError(f"Reference set {reference_set_id} was not found.")

    run_cursor = connection.execute(
        """
        INSERT INTO scoring_runs (dataset_id, reference_set_id, profile_name, status, created_at)
        VALUES (?, ?, ?, 'running', ?)
        """,
        (dataset_id, reference_set_id, profile_name, now_iso()),
    )
    run_id = int(run_cursor.lastrowid)
    connection.commit()

    try:
        products = fetch_normalized_products(connection, dataset_id)
        alias_map = load_category_aliases(
            connection, marketplace=dataset["marketplace"] or "co.uk"
        )
        category_sizes = load_category_sizes(connection, reference_set_id)

        entities = aggregate_variations(products)
        entities = [
            compute_derived_fields(entity, alias_map, category_sizes)
            for entity in entities
        ]
        entities = score_entities(entities)
        brands = compute_brand_aggregation(entities)

        connection.execute("DELETE FROM entity_scores WHERE run_id = ?", (run_id,))
        connection.execute("DELETE FROM brand_scores WHERE run_id = ?", (run_id,))

        for entity in entities:
            metrics = {
                "ms_pctile": entity.get("ms_pctile"),
                "rd_pctile": entity.get("rd_pctile"),
                "ts_pctile": entity.get("ts_pctile"),
                "wc_pctile": entity.get("wc_pctile"),
                "fr_pctile": entity.get("fr_pctile"),
                "pcv_pctile": entity.get("pcv_pctile"),
                "pfr_pctile": entity.get("pfr_pctile"),
                "we_pctile": entity.get("we_pctile"),
                "pq_pctile": entity.get("pq_pctile"),
                "rm_pctile": entity.get("rm_pctile"),
                "score_pctile": entity.get("score_pctile"),
                "score_zscore": entity.get("score_zscore"),
                "score_band": entity.get("score_band"),
            }
            connection.execute(
                """
                INSERT INTO entity_scores (
                    run_id, rank, category_rank, entity_asin, source_asin, title, brand, resolved_category, best_sub_name,
                    final_score, composite_score, risk_multiplier, demand_score, competition_score, economics_score, listing_score,
                    root_bsr, root_top_pct, root_bsr_score, best_sub_top_pct, sub_bsr_score, monthly_sales, rank_drops_90d,
                    top_seller_pct, winner_count, flipability, is_fba, fee_ratio, price_cv, price_floor_risk, weight_efficiency,
                    rating, rating_count, perceived_quality, review_momentum, has_a_plus, brand_store, supply_risk, pl_flag,
                    heat_flag, unqualified_flag, price_war_flag, bb_monopoly_flag, heavy_flag, demand_class, bb_price,
                    bb_price_90d_avg, est_cost_30pct, est_wholesale_cost_30pct, est_revenue, est_unit_cost,
                    max_affordable_units, moq_pass, cost_for_moq, budget_remaining, is_variation, child_count,
                    child_asins_json, metrics_json
                ) VALUES (
                    :run_id, :rank, :category_rank, :entity_asin, :source_asin, :title, :brand, :resolved_category, :best_sub_name,
                    :final_score, :composite_score, :risk_multiplier, :demand_score, :competition_score, :economics_score, :listing_score,
                    :sales_rank_current, :root_top_pct, :root_bsr_score, :best_sub_top_pct, :sub_bsr_score, :monthly_sales, :sales_rank_drops_90d,
                    :top_seller_pct, :winner_count, :flipability, :is_fba, :fee_ratio, :price_cv, :price_floor_risk, :weight_efficiency,
                    :rating, :rating_count, :perceived_quality, :review_momentum, :has_a_plus, :brand_store, :supply_risk, :pl_flag,
                    :heat_flag, :unqualified_flag, :price_war_flag, :bb_monopoly_flag, :heavy_flag, :demand_class, :bb_price,
                    :bb_price_90d_avg, :est_cost_30pct, :est_wholesale_cost_30pct, :est_revenue, :est_unit_cost,
                    :max_affordable_units, :moq_pass, :cost_for_moq, :budget_remaining, :is_variation, :child_count,
                    :child_asins_json, :metrics_json
                )
                """,
                {
                    "run_id": run_id,
                    "child_asins_json": json_dumps(entity.get("child_asins", [])),
                    "metrics_json": json_dumps(metrics),
                    **entity,
                },
            )

        for brand in brands:
            connection.execute(
                """
                INSERT INTO brand_scores (
                    run_id, brand, brand_score, confidence_lower, confidence_upper, product_count,
                    shrinkage, score_stddev, primary_category, total_revenue, avg_revenue,
                    avg_bb_price, avg_bb_price_90d, avg_est_cost_30pct, flag
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    run_id,
                    brand["brand"],
                    brand["brand_score"],
                    brand["confidence_lower"],
                    brand["confidence_upper"],
                    brand["product_count"],
                    brand["shrinkage"],
                    brand["score_stddev"],
                    brand["primary_category"],
                    brand["total_revenue"],
                    brand["avg_revenue"],
                    brand.get("avg_bb_price"),
                    brand.get("avg_bb_price_90d"),
                    brand.get("avg_est_cost_30pct"),
                    brand["flag"],
                ),
            )

        connection.execute(
            """
            UPDATE scoring_runs
            SET status = 'completed', completed_at = ?, entity_count = ?, brand_count = ?, output_notes = ?
            WHERE id = ?
            """,
            (
                now_iso(),
                len(entities),
                len(brands),
                f"reference_set_id={reference_set_id}",
                run_id,
            ),
        )
        connection.commit()
        return run_id
    except Exception as exc:
        connection.execute(
            """
            UPDATE scoring_runs
            SET status = 'failed', completed_at = ?, output_notes = ?
            WHERE id = ?
            """,
            (now_iso(), str(exc), run_id),
        )
        connection.commit()
        raise
