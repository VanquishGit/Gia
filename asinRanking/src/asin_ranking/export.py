from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
import csv
import sqlite3

import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell

from .analytics import (
    concentration_from_labels,
    concentration_stats,
    default_amazon_url,
    distribution_stats,
    rank_band,
    safe_mean,
    share_pct,
    valid_asin,
)
from .helpers import json_loads, now_iso
from .ingest import fetch_normalized_products
from .reference import load_category_aliases, load_category_sizes
from .scoring import (
    aggregate_variations,
    compute_brand_aggregation,
    compute_derived_fields,
    percentile_rank,
    score_entities,
)


def _fetch_run(connection: sqlite3.Connection, run_id: int) -> sqlite3.Row:
    run = connection.execute(
        """
        SELECT sr.*, d.name AS dataset_name, d.marketplace, d.locale, d.query_payload_json,
               d.import_report_json, rs.name AS reference_name, rs.version AS reference_version
        FROM scoring_runs sr
        JOIN datasets d ON d.id = sr.dataset_id
        JOIN reference_sets rs ON rs.id = sr.reference_set_id
        WHERE sr.id = ?
        """,
        (run_id,),
    ).fetchone()
    if run is None:
        raise ValueError(f"Run {run_id} was not found.")
    return run


def _fetch_entities(
    connection: sqlite3.Connection, run_id: int
) -> list[dict[str, object]]:
    rows = connection.execute(
        "SELECT * FROM entity_scores WHERE run_id = ? ORDER BY rank",
        (run_id,),
    ).fetchall()
    entities: list[dict[str, object]] = []
    for row in rows:
        entity = dict(row)
        entity["child_asins"] = (
            json_loads(entity.get("child_asins_json"), default=[]) or []
        )
        entity["metrics"] = json_loads(entity.get("metrics_json"), default={}) or {}
        entities.append(entity)
    return entities


def _record_export(
    connection: sqlite3.Connection, run_id: int, export_type: str, output_path: Path
) -> None:
    connection.execute(
        "INSERT INTO exports (run_id, export_type, path, created_at) VALUES (?, ?, ?, ?)",
        (run_id, export_type, str(output_path.resolve()), now_iso()),
    )
    connection.commit()


def _link_target(sheet_name: str, row: int, column: int = 0) -> str:
    return f"internal:'{sheet_name}'!{xl_rowcol_to_cell(row, column)}"


def _text(value: object, default: str = "") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text or default


def _bool_label(value: object) -> str:
    return "Yes" if bool(value) else "No"


def _display_asin(entity: dict[str, object]) -> str:
    source_asin = _text(entity.get("source_asin"))
    entity_asin = _text(entity.get("entity_asin"))
    if valid_asin(source_asin):
        return source_asin
    if valid_asin(entity_asin):
        return entity_asin
    return source_asin or entity_asin


def _build_group_row(
    name: str,
    rows: list[dict[str, object]],
    *,
    total_entities: int,
    total_monthly_sales: float,
    total_revenue: float,
) -> dict[str, object]:
    scores = [float(row.get("final_score") or 0) for row in rows]
    sales_values = [float(row.get("monthly_sales") or 0) for row in rows]
    revenue_values = [float(row.get("est_revenue") or 0) for row in rows]
    fee_values = [
        row.get("fee_ratio") for row in rows if row.get("fee_ratio") is not None
    ]
    score_stats = distribution_stats(scores)
    revenue_concentration = concentration_stats(revenue_values)
    score_concentration = concentration_stats(scores)
    fba_rows = [row for row in rows if bool(row.get("is_fba"))]
    fbm_rows = [row for row in rows if not bool(row.get("is_fba"))]
    group_sales = sum(sales_values)
    group_revenue = sum(revenue_values)
    return {
        "group": name,
        "product_count": len(rows),
        "product_share_pct": share_pct(len(rows), total_entities),
        "opportunity_score": score_stats["mean"],
        "median_score": score_stats["p50"],
        "p75_score": score_stats["p75"],
        "p90_score": score_stats["p90"],
        "score_stddev": score_stats["std_dev"],
        "score_variance": score_stats["variance"],
        "score_iqr": score_stats["iqr"],
        "score_cv_pct": (score_stats["cv"] or 0) * 100.0
        if score_stats["cv"] is not None
        else None,
        "avg_monthly_sales": safe_mean(sales_values),
        "total_monthly_sales": group_sales,
        "sales_share_pct": share_pct(group_sales, total_monthly_sales),
        "avg_revenue": safe_mean(revenue_values),
        "total_revenue": group_revenue,
        "revenue_share_pct": share_pct(group_revenue, total_revenue),
        "avg_fee_ratio": safe_mean(fee_values),
        "fba_count_pct": share_pct(len(fba_rows), len(rows)),
        "fbm_count_pct": share_pct(len(fbm_rows), len(rows)),
        "fba_sales_pct": share_pct(
            sum(float(row.get("monthly_sales") or 0) for row in fba_rows),
            group_sales,
        ),
        "fbm_sales_pct": share_pct(
            sum(float(row.get("monthly_sales") or 0) for row in fbm_rows),
            group_sales,
        ),
        "fba_score_stddev": distribution_stats(
            [row.get("final_score") for row in fba_rows]
        )["std_dev"],
        "fbm_score_stddev": distribution_stats(
            [row.get("final_score") for row in fbm_rows]
        )["std_dev"],
        "top_revenue_share_pct": revenue_concentration["top1_share_pct"],
        "revenue_hhi": revenue_concentration["hhi"],
        "score_hhi": score_concentration["hhi"],
    }


def _build_category_rows(
    entities: list[dict[str, object]],
    brand_rows: list[dict[str, object]],
) -> list[dict[str, object]]:
    grouped: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        grouped[_text(entity.get("resolved_category"), "Unknown")].append(entity)

    brand_lookup = {row["brand"]: row for row in brand_rows}
    total_entities = len(entities)
    total_monthly_sales = sum(
        float(entity.get("monthly_sales") or 0) for entity in entities
    )
    total_revenue = sum(float(entity.get("est_revenue") or 0) for entity in entities)
    category_rows: list[dict[str, object]] = []
    for category, rows in grouped.items():
        row = _build_group_row(
            category,
            rows,
            total_entities=total_entities,
            total_monthly_sales=total_monthly_sales,
            total_revenue=total_revenue,
        )
        brand_counts = Counter(
            _text(entity.get("brand"), "Unknown")
            for entity in rows
            if _text(entity.get("brand"))
        )
        family_counts = Counter(
            _text(entity.get("product_family"), "Unknown")
            for entity in rows
            if _text(entity.get("product_family"))
        )
        subcategory_counts = Counter(
            _text(entity.get("best_sub_name"), "Unknown")
            for entity in rows
            if _text(entity.get("best_sub_name"))
        )
        dominant_brand, dominant_brand_count = (
            brand_counts.most_common(1)[0] if brand_counts else ("", 0)
        )
        leading_family, _ = (
            family_counts.most_common(1)[0] if family_counts else ("", 0)
        )
        leading_subcategory, _ = (
            subcategory_counts.most_common(1)[0] if subcategory_counts else ("", 0)
        )
        brand_scores = [
            brand_lookup[brand]["brand_score"]
            for brand in brand_counts
            if brand in brand_lookup
        ]
        brand_concentration = concentration_from_labels(list(brand_counts.elements()))

        row.update(
            {
                "category": category,
                "brand_count": len(brand_counts),
                "avg_brand_score": safe_mean(brand_scores),
                "dominant_brand": dominant_brand,
                "dominant_brand_share_pct": share_pct(dominant_brand_count, len(rows)),
                "brand_hhi": brand_concentration["hhi"],
                "product_family_count": len(family_counts),
                "leading_product_family": leading_family,
                "subcategory_count": len(subcategory_counts),
                "leading_subcategory": leading_subcategory,
            }
        )
        category_rows.append(row)

    category_rows.sort(key=lambda row: row.get("opportunity_score") or 0, reverse=True)
    return category_rows


def _build_fulfillment_rows(
    entities: list[dict[str, object]],
) -> list[dict[str, object]]:
    grouped: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        grouped[_text(entity.get("fulfillment_model"), "Unknown")].append(entity)

    total_entities = len(entities)
    total_monthly_sales = sum(
        float(entity.get("monthly_sales") or 0) for entity in entities
    )
    total_revenue = sum(float(entity.get("est_revenue") or 0) for entity in entities)
    rows = [
        _build_group_row(
            fulfillment,
            fulfillment_rows,
            total_entities=total_entities,
            total_monthly_sales=total_monthly_sales,
            total_revenue=total_revenue,
        )
        for fulfillment, fulfillment_rows in grouped.items()
    ]
    rows.sort(key=lambda row: row.get("opportunity_score") or 0, reverse=True)
    return rows


def _build_product_family_rows(
    entities: list[dict[str, object]],
) -> list[dict[str, object]]:
    grouped: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        grouped[_text(entity.get("product_family"), "Unknown")].append(entity)

    total_entities = len(entities)
    total_monthly_sales = sum(
        float(entity.get("monthly_sales") or 0) for entity in entities
    )
    total_revenue = sum(float(entity.get("est_revenue") or 0) for entity in entities)
    family_rows: list[dict[str, object]] = []
    for product_family, rows in grouped.items():
        row = _build_group_row(
            product_family,
            rows,
            total_entities=total_entities,
            total_monthly_sales=total_monthly_sales,
            total_revenue=total_revenue,
        )
        category_counts = Counter(
            _text(entity.get("resolved_category"), "Unknown")
            for entity in rows
            if _text(entity.get("resolved_category"))
        )
        brand_counts = Counter(
            _text(entity.get("brand"), "Unknown")
            for entity in rows
            if _text(entity.get("brand"))
        )
        dominant_category, dominant_category_count = (
            category_counts.most_common(1)[0] if category_counts else ("", 0)
        )
        dominant_brand, dominant_brand_count = (
            brand_counts.most_common(1)[0] if brand_counts else ("", 0)
        )
        row.update(
            {
                "product_family": product_family,
                "category_count": len(category_counts),
                "leading_category": dominant_category,
                "leading_category_share_pct": share_pct(
                    dominant_category_count, len(rows)
                ),
                "brand_count": len(brand_counts),
                "leading_brand": dominant_brand,
                "leading_brand_share_pct": share_pct(dominant_brand_count, len(rows)),
            }
        )
        family_rows.append(row)

    family_rows.sort(
        key=lambda row: (
            row.get("product_count") or 0,
            row.get("opportunity_score") or 0,
        ),
        reverse=True,
    )
    return family_rows


def _build_variation_rows(
    entities: list[dict[str, object]],
    child_entities: list[dict[str, object]],
    marketplace: str | None,
) -> tuple[list[dict[str, object]], dict[str, list[dict[str, object]]]]:
    child_groups: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for child in child_entities:
        parent_asin = _text(child.get("parent_asin"))
        if parent_asin:
            child_groups[parent_asin].append(child)

    rows: list[dict[str, object]] = []
    details: dict[str, list[dict[str, object]]] = {}
    for entity in entities:
        if not bool(entity.get("is_variation")):
            continue

        family_asin = _text(entity.get("entity_asin"))
        children = sorted(
            child_groups.get(family_asin, []),
            key=lambda child: float(child.get("final_score") or 0),
            reverse=True,
        )
        family_sales = sum(float(child.get("monthly_sales") or 0) for child in children)
        family_revenue = sum(float(child.get("est_revenue") or 0) for child in children)
        sales_concentration = concentration_stats(
            [child.get("monthly_sales") for child in children]
        )
        score_dispersion = distribution_stats(
            [child.get("final_score") for child in children]
        )
        price_dispersion = distribution_stats(
            [child.get("bb_price") for child in children]
        )
        fba_children = [child for child in children if bool(child.get("is_fba"))]
        fbm_children = [child for child in children if not bool(child.get("is_fba"))]

        rows.append(
            {
                "rank": entity.get("rank"),
                "final_score": entity.get("final_score"),
                "display_asin": entity.get("display_asin"),
                "family_asin": family_asin,
                "title": entity.get("title"),
                "brand": entity.get("brand"),
                "resolved_category": entity.get("resolved_category"),
                "child_count": len(children),
                "monthly_sales": family_sales,
                "est_revenue": family_revenue,
                "child_score_stddev": score_dispersion["std_dev"],
                "child_score_variance": score_dispersion["variance"],
                "child_price_stddev": price_dispersion["std_dev"],
                "top_child_sales_share_pct": sales_concentration["top1_share_pct"],
                "fba_count_pct": share_pct(len(fba_children), len(children)),
                "fbm_count_pct": share_pct(len(fbm_children), len(children)),
                "fba_sales_pct": share_pct(
                    sum(
                        float(child.get("monthly_sales") or 0) for child in fba_children
                    ),
                    family_sales,
                ),
                "fbm_sales_pct": share_pct(
                    sum(
                        float(child.get("monthly_sales") or 0) for child in fbm_children
                    ),
                    family_sales,
                ),
            }
        )

        child_rows: list[dict[str, object]] = []
        for child in children:
            child_sales = float(child.get("monthly_sales") or 0)
            child_revenue = float(child.get("est_revenue") or 0)
            asin = _text(child.get("asin"))
            child_rows.append(
                {
                    "asin": asin,
                    "title": child.get("title"),
                    "final_score": child.get("final_score"),
                    "score_percentile_pct": (
                        float(child.get("score_pctile") or 0) * 100.0
                    ),
                    "score_band": rank_band(float(child.get("score_pctile") or 0)),
                    "monthly_sales": child_sales,
                    "sales_share_pct": share_pct(child_sales, family_sales),
                    "est_revenue": child_revenue,
                    "revenue_share_pct": share_pct(child_revenue, family_revenue),
                    "bb_price": child.get("bb_price"),
                    "fee_ratio": child.get("fee_ratio"),
                    "root_top_pct": child.get("root_top_pct"),
                    "top_seller_pct": child.get("top_seller_pct"),
                    "winner_count": child.get("winner_count"),
                    "fulfillment_model": "FBA" if bool(child.get("is_fba")) else "FBM",
                    "demand_class": child.get("demand_class"),
                    "amazon_url": child.get("url")
                    or default_amazon_url(asin, marketplace),
                }
            )
        details[family_asin] = child_rows

    rows.sort(key=lambda row: int(row.get("rank") or 0))
    return rows, details


def _build_distribution_rows(
    entities: list[dict[str, object]],
) -> tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]:
    metric_specs = [
        ("Final Score", "final_score"),
        ("Monthly Sales", "monthly_sales"),
        ("Estimated Revenue", "est_revenue"),
        ("Demand Score", "demand_score"),
        ("Competition Score", "competition_score"),
        ("Economics Score", "economics_score"),
        ("Listing Score", "listing_score"),
        ("Fee Ratio %", "fee_ratio"),
        ("Price CV %", "price_cv"),
        ("Root Top %", "root_top_pct"),
        ("Top Seller %", "top_seller_pct"),
    ]
    metric_rows: list[dict[str, object]] = []
    for label, key in metric_specs:
        stats = distribution_stats([entity.get(key) for entity in entities])
        metric_rows.append({"metric": label, **stats})

    sorted_entities = sorted(
        entities, key=lambda entity: float(entity.get("final_score") or 0), reverse=True
    )
    decile_rows: list[dict[str, object]] = []
    total_entities = len(sorted_entities)
    for decile_index in range(10):
        start = int(decile_index * total_entities / 10)
        end = int((decile_index + 1) * total_entities / 10)
        bucket = sorted_entities[start:end]
        if not bucket:
            continue
        decile_rows.append(
            {
                "decile": f"Top {(decile_index * 10) + 10}%",
                "count": len(bucket),
                "min_score": min(
                    float(entity.get("final_score") or 0) for entity in bucket
                ),
                "max_score": max(
                    float(entity.get("final_score") or 0) for entity in bucket
                ),
                "avg_score": safe_mean(
                    [entity.get("final_score") for entity in bucket]
                ),
                "avg_monthly_sales": safe_mean(
                    [entity.get("monthly_sales") for entity in bucket]
                ),
                "avg_revenue": safe_mean(
                    [entity.get("est_revenue") for entity in bucket]
                ),
                "fba_count_pct": share_pct(
                    sum(1 for entity in bucket if bool(entity.get("is_fba"))),
                    len(bucket),
                ),
            }
        )

    concentration_rows = [
        {
            "dimension": "Estimated Revenue by Entity",
            **concentration_stats([entity.get("est_revenue") for entity in entities]),
        },
        {
            "dimension": "Monthly Sales by Entity",
            **concentration_stats([entity.get("monthly_sales") for entity in entities]),
        },
        {
            "dimension": "Brand Presence",
            **concentration_from_labels(
                [
                    _text(entity.get("brand"))
                    for entity in entities
                    if _text(entity.get("brand"))
                ]
            ),
        },
        {
            "dimension": "Category Presence",
            **concentration_from_labels(
                [
                    _text(entity.get("resolved_category"))
                    for entity in entities
                    if _text(entity.get("resolved_category"))
                ]
            ),
        },
    ]

    return metric_rows, decile_rows, concentration_rows


def _build_brand_category_matrix(
    entities: list[dict[str, object]],
    brand_rows: list[dict[str, object]],
) -> tuple[list[str], list[str], list[list[float | None]], list[list[int]]]:
    top_brands = [
        row["brand"]
        for row in sorted(
            brand_rows,
            key=lambda row: (
                row.get("brand_score") or 0,
                row.get("product_count") or 0,
            ),
            reverse=True,
        )[:20]
    ]
    categories = sorted(
        {_text(entity.get("resolved_category"), "Unknown") for entity in entities}
    )
    grouped: defaultdict[tuple[str, str], list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        brand = _text(entity.get("brand"))
        category = _text(entity.get("resolved_category"), "Unknown")
        if brand in top_brands:
            grouped[(brand, category)].append(entity)

    score_matrix: list[list[float | None]] = []
    count_matrix: list[list[int]] = []
    for category in categories:
        score_row: list[float | None] = []
        count_row: list[int] = []
        for brand in top_brands:
            rows = grouped.get((brand, category), [])
            count_row.append(len(rows))
            score_row.append(
                safe_mean([row.get("final_score") for row in rows]) if rows else None
            )
        score_matrix.append(score_row)
        count_matrix.append(count_row)
    return top_brands, categories, score_matrix, count_matrix


def _build_run_history(connection: sqlite3.Connection) -> list[dict[str, object]]:
    runs = connection.execute(
        """
        SELECT sr.id, sr.created_at, sr.completed_at, sr.status, sr.entity_count, sr.brand_count, d.name AS dataset_name
        FROM scoring_runs sr
        JOIN datasets d ON d.id = sr.dataset_id
        ORDER BY sr.id DESC
        """
    ).fetchall()
    history: list[dict[str, object]] = []
    for run in runs:
        entities = _fetch_entities(connection, int(run["id"]))
        score_stats = distribution_stats(
            [entity.get("final_score") for entity in entities]
        )
        history.append(
            {
                "run_id": run["id"],
                "dataset_name": run["dataset_name"],
                "status": run["status"],
                "created_at": run["created_at"],
                "completed_at": run["completed_at"],
                "entity_count": run["entity_count"],
                "brand_count": run["brand_count"],
                "top_score": score_stats["max"],
                "avg_score": score_stats["mean"],
                "median_score": score_stats["p50"],
                "p90_score": score_stats["p90"],
                "score_stddev": score_stats["std_dev"],
            }
        )
    return history


def _build_run_context(
    connection: sqlite3.Connection, run_id: int
) -> dict[str, object]:
    run = _fetch_run(connection, run_id)
    entities = _fetch_entities(connection, run_id)
    products = fetch_normalized_products(connection, int(run["dataset_id"]))
    alias_map = load_category_aliases(
        connection, marketplace=run["marketplace"] or "co.uk"
    )
    category_sizes = load_category_sizes(connection, int(run["reference_set_id"]))

    aggregated_metadata = aggregate_variations(products)
    metadata_map: dict[str, dict[str, object]] = {}
    for row in aggregated_metadata:
        key = _text(row.get("entity_asin") or row.get("asin") or row.get("source_asin"))
        if key:
            metadata_map[key] = row

    child_entities = [
        compute_derived_fields(dict(product), alias_map, category_sizes)
        for product in products
    ]
    child_entities = score_entities(child_entities)

    entity_score_pctiles = percentile_rank(
        [entity.get("final_score") for entity in entities], higher_is_better=True
    )
    overall_score_stats = distribution_stats(
        [entity.get("final_score") for entity in entities]
    )
    score_mean = overall_score_stats["mean"] or 0.0
    score_stddev = overall_score_stats["std_dev"] or 0.0
    total_revenue = sum(float(entity.get("est_revenue") or 0) for entity in entities)
    total_monthly_sales = sum(
        float(entity.get("monthly_sales") or 0) for entity in entities
    )
    category_groups: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    brand_groups: defaultdict[str, list[dict[str, object]]] = defaultdict(list)
    for entity in entities:
        category_groups[_text(entity.get("resolved_category"), "Unknown")].append(
            entity
        )
        brand_name = _text(entity.get("brand"))
        if brand_name:
            brand_groups[brand_name].append(entity)

    category_avg_scores = {
        category: safe_mean([row.get("final_score") for row in category_entities])
        for category, category_entities in category_groups.items()
    }
    brand_avg_scores = {
        brand: safe_mean([row.get("final_score") for row in brand_entities])
        for brand, brand_entities in brand_groups.items()
    }

    for index, entity in enumerate(entities):
        metrics = dict(entity.get("metrics") or {})
        metadata = metadata_map.get(_text(entity.get("entity_asin"))) or {}
        score_pctile = metrics.get("score_pctile")
        if score_pctile is None:
            score_pctile = entity_score_pctiles[index]
        final_score = float(entity.get("final_score") or 0)
        display_asin = _display_asin(entity)
        category = _text(entity.get("resolved_category"), "Unknown")
        brand = _text(entity.get("brand"))

        entity["display_asin"] = display_asin
        entity["approval_status"] = ""
        entity["ip_concern"] = ""
        entity["family_asin"] = (
            _text(entity.get("entity_asin")) if bool(entity.get("is_variation")) else ""
        )
        entity["amazon_url"] = _text(metadata.get("url")) or default_amazon_url(
            display_asin, run["marketplace"]
        )
        entity["product_family"] = (
            _text(metadata.get("product_type"))
            or _text(metadata.get("website_display_group"))
            or _text(entity.get("best_sub_name"))
            or category
        )
        entity["display_group"] = _text(
            metadata.get("website_display_group"), "Unknown"
        )
        entity["aggregation_label"] = (
            "Variation Family" if bool(entity.get("is_variation")) else "Single ASIN"
        )
        entity["fulfillment_model"] = "FBA" if bool(entity.get("is_fba")) else "FBM"
        entity["score_pctile"] = score_pctile
        entity["score_percentile_pct"] = (
            (float(score_pctile) * 100.0) if score_pctile is not None else None
        )
        entity["ms_percentile_pct"] = (
            float(
                entity.get("metrics", {}).get("ms_pctile", entity.get("ms_pctile")) or 0
            )
            * 100.0
        )
        entity["score_band"] = metrics.get("score_band") or rank_band(
            float(score_pctile) if score_pctile is not None else None
        )
        entity["score_zscore"] = (
            metrics.get("score_zscore")
            if metrics.get("score_zscore") is not None
            else (
                (final_score - score_mean) / score_stddev if score_stddev > 0 else 0.0
            )
        )
        entity["dataset_revenue_share_pct"] = share_pct(
            float(entity.get("est_revenue") or 0), total_revenue
        )
        entity["dataset_sales_share_pct"] = share_pct(
            float(entity.get("monthly_sales") or 0), total_monthly_sales
        )
        entity["category_avg_score"] = category_avg_scores.get(category)
        entity["brand_avg_score"] = brand_avg_scores.get(brand) if brand else None
        entity["category_score_delta"] = (
            final_score - float(entity["category_avg_score"])
            if entity.get("category_avg_score") is not None
            else None
        )
        entity["brand_score_delta"] = (
            final_score - float(entity["brand_avg_score"])
            if entity.get("brand_avg_score") is not None
            else None
        )
        active_flags = [
            label
            for label, key in [
                ("PL", "pl_flag"),
                ("Heat", "heat_flag"),
                ("Unqualified", "unqualified_flag"),
                ("Price War", "price_war_flag"),
                ("Monopoly", "bb_monopoly_flag"),
                ("Heavy", "heavy_flag"),
            ]
            if bool(entity.get(key))
        ]
        entity["risk_flag_summary"] = (
            ", ".join(active_flags) if active_flags else "None"
        )
        # Keep pricing fields available even for older runs that predate the
        # persisted 90-day price columns.
        bb_price_90d = entity.get("bb_price_90d_avg")
        if bb_price_90d is None:
            bb_price_90d = metadata.get("bb_price_90d")
        entity["bb_price_90d_avg"] = bb_price_90d
        est_cost = entity.get("est_cost_30pct")
        if est_cost is None and bb_price_90d is not None:
            est_cost = float(bb_price_90d) * 0.7
        entity["est_cost_30pct"] = est_cost
        wholesale_cost = entity.get("est_wholesale_cost_30pct")
        entity["est_wholesale_cost_30pct"] = (
            wholesale_cost if wholesale_cost is not None else est_cost
        )

    brand_rows = compute_brand_aggregation(entities)

    brand_entities_map = defaultdict(list)
    for entity in entities:
        brand_name = _text(entity.get("brand"))
        if brand_name:
            brand_entities_map[brand_name].append(entity)

    for row in brand_rows:
        row["confidence_lower"] = max(
            0.0, min(1.0, float(row.get("confidence_lower") or 0))
        )
        row["confidence_upper"] = max(
            0.0, min(1.0, float(row.get("confidence_upper") or 0))
        )
        if row.get("avg_bb_price_90d") is None:
            row["avg_bb_price_90d"] = row.get("avf_price")
        row["avf_price"] = row.get("avg_bb_price_90d")
        if row.get("avg_bb_price") is None:
            row["avg_bb_price"] = safe_mean(
                [entity.get("bb_price") for entity in brand_entities_map.get(_text(row.get("brand")), [])]
            )
        if row.get("avg_est_cost_30pct") is None:
            row["avg_est_cost_30pct"] = safe_mean(
                [
                    entity.get("est_cost_30pct")
                    for entity in brand_entities_map.get(_text(row.get("brand")), [])
                ]
            )

    category_rows = _build_category_rows(entities, brand_rows)
    fulfillment_rows = _build_fulfillment_rows(entities)
    product_family_rows = _build_product_family_rows(entities)
    variation_rows, variation_details = _build_variation_rows(
        entities, child_entities, run["marketplace"]
    )
    distribution_rows, decile_rows, concentration_rows = _build_distribution_rows(
        entities
    )
    history_rows = _build_run_history(connection)
    (
        brand_matrix_brands,
        brand_matrix_categories,
        brand_matrix_scores,
        brand_matrix_counts,
    ) = _build_brand_category_matrix(entities, brand_rows)

    return {
        "run": run,
        "entities": entities,
        "brands": brand_rows,
        "child_entities": child_entities,
        "category_rows": category_rows,
        "fulfillment_rows": fulfillment_rows,
        "product_family_rows": product_family_rows,
        "variation_rows": variation_rows,
        "variation_details": variation_details,
        "distribution_rows": distribution_rows,
        "decile_rows": decile_rows,
        "concentration_rows": concentration_rows,
        "history_rows": history_rows,
        "brand_matrix_brands": brand_matrix_brands,
        "brand_matrix_categories": brand_matrix_categories,
        "brand_matrix_scores": brand_matrix_scores,
        "brand_matrix_counts": brand_matrix_counts,
        "score_stats": overall_score_stats,
    }


def export_run_csv(
    connection: sqlite3.Connection, run_id: int, output_path: str | Path
) -> Path:
    context = _build_run_context(connection, run_id)
    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = [
        "rank",
        "final_score",
        "score_percentile_pct",
        "score_band",
        "aggregation_label",
        "display_asin",
        "approval_status",
        "ip_concern",
        "family_asin",
        "source_asin",
        "title",
        "brand",
        "resolved_category",
        "product_family",
        "fulfillment_model",
        "category_rank",
        "demand_score",
        "competition_score",
        "economics_score",
        "listing_score",
        "root_bsr",
        "root_top_pct",
        "best_sub_name",
        "best_sub_top_pct",
        "monthly_sales",
        "dataset_sales_share_pct",
        "est_revenue",
        "dataset_revenue_share_pct",
        "fee_ratio",
        "price_cv",
        "price_floor_risk",
        "top_seller_pct",
        "winner_count",
        "flipability",
        "demand_class",
        "bb_price",
        "bb_price_90d_avg",
        "est_cost_30pct",
        "child_count",
        "amazon_url",
    ]

    with destination.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        for entity in context["entities"]:
            writer.writerow(entity)

    _record_export(connection, run_id, "csv", destination)
    return destination


def export_run_xlsx(
    connection: sqlite3.Connection, run_id: int, output_path: str | Path
) -> Path:
    context = _build_run_context(connection, run_id)
    run = context["run"]
    entities = context["entities"]
    brands = context["brands"]
    category_rows = context["category_rows"]
    fulfillment_rows = context["fulfillment_rows"]
    product_family_rows = context["product_family_rows"]
    variation_rows = context["variation_rows"]
    variation_details = context["variation_details"]
    distribution_rows = context["distribution_rows"]
    decile_rows = context["decile_rows"]
    concentration_rows = context["concentration_rows"]
    history_rows = context["history_rows"]

    destination = Path(output_path).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)

    workbook = xlsxwriter.Workbook(destination, {"nan_inf_to_errors": True})

    title = workbook.add_format(
        {"bold": True, "font_size": 15, "font_color": "#1D3557"}
    )
    subtitle = workbook.add_format(
        {"italic": True, "font_size": 9, "font_color": "#6B7280"}
    )
    group_header = workbook.add_format(
        {
            "bold": True,
            "font_size": 9,
            "bg_color": "#DCE6F2",
            "border": 1,
            "align": "center",
        }
    )
    header = workbook.add_format(
        {
            "bold": True,
            "font_size": 9,
            "bg_color": "#1D5C7A",
            "font_color": "#FFFFFF",
            "border": 1,
            "text_wrap": True,
            "valign": "vcenter",
        }
    )
    section = workbook.add_format(
        {"bold": True, "font_size": 11, "bg_color": "#E7F0D4"}
    )
    text = workbook.add_format({"font_size": 9})
    wrap = workbook.add_format({"font_size": 9, "text_wrap": True, "valign": "top"})
    link = workbook.add_format(
        {"font_size": 9, "font_color": "#0563C1", "underline": 1}
    )
    int_fmt = workbook.add_format({"font_size": 9, "num_format": "#,##0"})
    num_fmt = workbook.add_format({"font_size": 9, "num_format": "0.000"})
    pct_fmt = workbook.add_format({"font_size": 9, "num_format": '0.000"%"'})
    money_fmt = workbook.add_format({"font_size": 9, "num_format": "GBP#,##0.00"})
    small = workbook.add_format({"font_size": 8, "font_color": "#6B7280"})

    summary = workbook.add_worksheet("Summary")
    distribution = workbook.add_worksheet("Distribution")
    ranked = workbook.add_worksheet("Ranked Products")
    family_overview = workbook.add_worksheet("Variation Families")
    brand_sheet = workbook.add_worksheet("Brand Analysis")
    category_sheet = workbook.add_worksheet("Category Metrics")
    fulfillment_sheet = workbook.add_worksheet("Fulfillment Metrics")
    product_family_sheet = workbook.add_worksheet("Product Family Metrics")
    brand_category_sheet = workbook.add_worksheet("Brand x Category")
    risk_sheet = workbook.add_worksheet("Risk Flags")
    budget_sheet = workbook.add_worksheet("Budget Analysis")
    methodology = workbook.add_worksheet("Methodology")
    family_drill = workbook.add_worksheet("Family Drilldown")
    brand_drill = workbook.add_worksheet("Brand Drilldown")
    category_drill = workbook.add_worksheet("Category Drilldown")
    run_history_sheet = workbook.add_worksheet("Run Comparison")

    for sheet in [
        summary,
        distribution,
        ranked,
        family_overview,
        brand_sheet,
        category_sheet,
        fulfillment_sheet,
        product_family_sheet,
        brand_category_sheet,
        risk_sheet,
        budget_sheet,
        methodology,
        family_drill,
        brand_drill,
        category_drill,
        run_history_sheet,
    ]:
        sheet.hide_gridlines(2)
        sheet.write_url(0, 0, _link_target("Summary", 0, 0), link, "Back to Summary")

    brand_detail_rows: dict[str, int] = {}
    category_detail_rows: dict[str, int] = {}
    family_detail_rows: dict[str, int] = {}

    # Family drilldown
    family_drill.set_column("A:A", 18)
    family_drill.set_column("B:B", 16)
    family_drill.set_column("C:C", 48)
    family_drill.set_column("D:Q", 14)
    family_drill.write("B2", "Variation Family Drilldown", title)
    family_drill.write(
        "B3",
        "Parent/family rows expose child ASIN shares, dispersion, and fulfillment splits.",
        subtitle,
    )
    family_row = 5
    family_drill.write(family_row, 1, "Family Sections", section)
    family_row += 1
    for family in variation_rows:
        family_asin = _text(family.get("family_asin"))
        family_detail_rows[family_asin] = family_row
        family_drill.write(
            family_row, 1, f"Family {family_asin} | Rank {family.get('rank')}", section
        )
        family_row += 1
        summary_pairs = [
            ("Title", family.get("title")),
            ("Brand", family.get("brand")),
            ("Category", family.get("resolved_category")),
            ("Child Count", family.get("child_count")),
            ("Family Score", family.get("final_score")),
            ("Sales", family.get("monthly_sales")),
            ("Revenue", family.get("est_revenue")),
            ("Top Child Sales Share %", family.get("top_child_sales_share_pct")),
            ("Child Score Std Dev", family.get("child_score_stddev")),
            ("Child Score Variance", family.get("child_score_variance")),
            ("FBA Sales %", family.get("fba_sales_pct")),
            ("FBM Sales %", family.get("fbm_sales_pct")),
        ]
        for offset, (label, value) in enumerate(summary_pairs):
            current_row = family_row + (offset // 4)
            current_col = 1 + (offset % 4) * 3
            family_drill.write(current_row, current_col, label, header)
            family_drill.write(
                current_row,
                current_col + 1,
                value,
                money_fmt
                if label in {"Revenue"}
                else pct_fmt
                if "%" in label
                else num_fmt
                if isinstance(value, float)
                else int_fmt
                if isinstance(value, int)
                else wrap,
            )
        family_row += 3

        child_headers = [
            ("ASIN", 1, 12),
            ("Title", 2, 40),
            ("Child Score", 3, 10),
            ("Score Percentile %", 4, 12),
            ("Score Band", 5, 12),
            ("Monthly Sales", 6, 12),
            ("Sales Share %", 7, 12),
            ("Total Est Revenue", 8, 14),
            ("Revenue Share Within Family %", 9, 22),
            ("BB Price", 10, 10),
            ("Fee Ratio %", 11, 12),
            ("Root Top %", 12, 12),
            ("Top Seller %", 13, 12),
            ("Winner Count", 14, 12),
            ("BB Fulfillment Type", 15, 16),
            ("Demand Class", 16, 12),
        ]
        for label, column, width in child_headers:
            family_drill.write(family_row, column, label, header)
            family_drill.set_column(column, column, width)
        family_row += 1
        for child in variation_details.get(family_asin, []):
            asin = _text(child.get("asin"))
            url = _text(child.get("amazon_url"))
            if url:
                family_drill.write_url(family_row, 1, url, link, asin)
            else:
                family_drill.write(family_row, 1, asin, text)
            family_drill.write(family_row, 2, child.get("title"), wrap)
            family_drill.write(family_row, 3, child.get("final_score"), num_fmt)
            family_drill.write(
                family_row, 4, child.get("score_percentile_pct"), pct_fmt
            )
            family_drill.write(family_row, 5, child.get("score_band"), text)
            family_drill.write(family_row, 6, child.get("monthly_sales"), int_fmt)
            family_drill.write(family_row, 7, child.get("sales_share_pct"), pct_fmt)
            family_drill.write(family_row, 8, child.get("est_revenue"), money_fmt)
            family_drill.write(family_row, 9, child.get("revenue_share_pct"), pct_fmt)
            family_drill.write(family_row, 10, child.get("bb_price"), money_fmt)
            family_drill.write(family_row, 11, child.get("fee_ratio"), pct_fmt)
            family_drill.write(family_row, 12, child.get("root_top_pct"), pct_fmt)
            family_drill.write(family_row, 13, child.get("top_seller_pct"), pct_fmt)
            family_drill.write(family_row, 14, child.get("winner_count"), num_fmt)
            family_drill.write(family_row, 15, child.get("fulfillment_model"), text)
            family_drill.write(family_row, 16, child.get("demand_class"), text)
            family_row += 1
        family_row += 2

    # Brand drilldown
    brand_drill.set_column("A:A", 18)
    brand_drill.set_column("B:B", 14)
    brand_drill.set_column("C:C", 46)
    brand_drill.set_column("D:T", 14)
    brand_drill.write("B2", "Brand Drilldown", title)
    brand_drill.write(
        "B3",
        "Each section shows the brand-level summary and the underlying products feeding that result.",
        subtitle,
    )
    brand_row = 5
    for brand in brands:
        brand_name = _text(brand.get("brand"))
        brand_detail_rows[brand_name] = brand_row
        brand_entities = [
            entity for entity in entities if _text(entity.get("brand")) == brand_name
        ]
        brand_drill.write(
            brand_row,
            1,
            f"Brand {brand_name} | Score {float(brand.get('brand_score') or 0):.3f}",
            section,
        )
        brand_row += 1
        summary_pairs = [
            ("Brand Score", brand.get("brand_score")),
            ("Average Product Score", brand.get("avg_brand_score")),
            ("Avg BB Price", brand.get("avg_bb_price")),
            ("AVF Price", brand.get("avf_price")),
            ("Avg Est Cost 30%", brand.get("avg_est_cost_30pct")),
            ("Products in Dataset", brand.get("product_count")),
            ("Dataset Product Share %", brand.get("product_share_pct")),
            ("Primary Category", brand.get("primary_category")),
            ("Primary Category Share %", brand.get("primary_category_share_pct")),
            ("Top Subcategory", brand.get("top_subcategory")),
            ("Top Subcategory Share %", brand.get("top_subcategory_share_pct")),
            ("Dataset Revenue Share %", brand.get("revenue_share_pct")),
            ("Constituent Score Std Dev", brand.get("score_stddev")),
            ("Brand Note", brand.get("brand_note")),
        ]
        for offset, (label, value) in enumerate(summary_pairs):
            current_row = brand_row + (offset // 4)
            current_col = 1 + (offset % 4) * 3
            brand_drill.write(current_row, current_col, label, header)
            brand_drill.write(
                current_row,
                current_col + 1,
                value,
                pct_fmt
                if "%" in label
                else money_fmt
                if any(term in label for term in ("Price", "Cost", "Revenue"))
                else num_fmt
                if isinstance(value, float)
                else int_fmt
                if isinstance(value, int)
                else wrap,
            )
        brand_row += (len(summary_pairs) + 3) // 4

        brand_drill.write(brand_row, 1, "Underlying Products", section)
        brand_row += 1
        product_headers = [
            ("Rank", 1, 7),
            ("Score", 2, 8),
            ("ASIN", 3, 12),
            ("Title", 4, 40),
            ("Category", 5, 18),
            ("Subcategory", 6, 20),
            ("Product Family", 7, 18),
            ("BB Fulfillment Type", 8, 16),
            ("BB Price", 9, 10),
            ("BB Price 90d Avg", 10, 12),
            ("Est Cost 30%", 11, 12),
            ("Monthly Sales", 12, 12),
            ("Total Est Revenue", 13, 14),
            ("Dataset Revenue Share %", 14, 15),
            ("Composite", 15, 9),
            ("Risk Multiplier", 16, 12),
            ("Risk Flags", 17, 18),
            ("Aggregation Type", 18, 16),
        ]
        for label, column, width in product_headers:
            brand_drill.write(brand_row, column, label, header)
            brand_drill.set_column(column, column, width)
        brand_row += 1
        for entity in sorted(
            brand_entities, key=lambda item: int(item.get("rank") or 0)
        ):
            asin = _text(entity.get("display_asin"))
            url = _text(entity.get("amazon_url"))
            brand_drill.write(brand_row, 1, entity.get("rank"), int_fmt)
            brand_drill.write(brand_row, 2, entity.get("final_score"), num_fmt)
            if url:
                brand_drill.write_url(brand_row, 3, url, link, asin)
            else:
                brand_drill.write(brand_row, 3, asin, text)
            brand_drill.write(brand_row, 4, entity.get("title"), wrap)
            brand_drill.write(brand_row, 5, entity.get("resolved_category"), text)
            brand_drill.write(brand_row, 6, entity.get("best_sub_name"), wrap)
            brand_drill.write(brand_row, 7, entity.get("product_family"), text)
            brand_drill.write(brand_row, 8, entity.get("fulfillment_model"), text)
            brand_drill.write(brand_row, 9, entity.get("bb_price"), money_fmt)
            brand_drill.write(
                brand_row, 10, entity.get("bb_price_90d_avg"), money_fmt
            )
            brand_drill.write(brand_row, 11, entity.get("est_cost_30pct"), money_fmt)
            brand_drill.write(brand_row, 12, entity.get("monthly_sales"), int_fmt)
            brand_drill.write(brand_row, 13, entity.get("est_revenue"), money_fmt)
            brand_drill.write(
                brand_row, 14, entity.get("dataset_revenue_share_pct"), pct_fmt
            )
            brand_drill.write(brand_row, 15, entity.get("composite_score"), num_fmt)
            brand_drill.write(brand_row, 16, entity.get("risk_multiplier"), num_fmt)
            brand_drill.write(brand_row, 17, entity.get("risk_flag_summary"), wrap)
            brand_drill.write(brand_row, 18, entity.get("aggregation_label"), text)
            brand_row += 1
        brand_row += 2

    # Category drilldown
    category_drill.set_column("A:A", 18)
    category_drill.set_column("B:B", 14)
    category_drill.set_column("C:C", 46)
    category_drill.set_column("D:Q", 14)
    category_drill.write("B2", "Category Drilldown", title)
    category_drill.write(
        "B3",
        "Each category section includes brand mix, product-family mix, fulfillment dispersion, and underlying entities.",
        subtitle,
    )
    category_row = 5
    for category in category_rows:
        category_name = _text(category.get("category"))
        category_detail_rows[category_name] = category_row
        category_entities = [
            entity
            for entity in entities
            if _text(entity.get("resolved_category"), "Unknown") == category_name
        ]
        category_drill.write(
            category_row,
            1,
            f"Category {category_name} | Opportunity {float(category.get('opportunity_score') or 0):.3f}",
            section,
        )
        category_row += 1
        summary_pairs = [
            ("Opportunity Score", category.get("opportunity_score")),
            ("Median Score", category.get("median_score")),
            ("Products in Dataset", category.get("product_count")),
            ("Dataset Revenue Share %", category.get("revenue_share_pct")),
            ("Brand Count", category.get("brand_count")),
            ("Average Brand Score", category.get("avg_brand_score")),
            ("FBA Sales %", category.get("fba_sales_pct")),
            ("FBM Sales %", category.get("fbm_sales_pct")),
            ("Dominant Brand", category.get("dominant_brand")),
            ("Leading Product Family", category.get("leading_product_family")),
            ("Leading Subcategory", category.get("leading_subcategory")),
        ]
        for offset, (label, value) in enumerate(summary_pairs):
            current_row = category_row + (offset // 4)
            current_col = 1 + (offset % 4) * 3
            category_drill.write(current_row, current_col, label, header)
            category_drill.write(
                current_row,
                current_col + 1,
                value,
                pct_fmt
                if "%" in label
                else num_fmt
                if isinstance(value, float)
                else int_fmt
                if isinstance(value, int)
                else wrap,
            )
        category_row += 3

        brand_mix = Counter(
            _text(entity.get("brand"), "Unknown")
            for entity in category_entities
            if _text(entity.get("brand"))
        )
        category_drill.write(category_row, 1, "Top Brands in Category", section)
        category_row += 1
        mix_headers = [("Brand", 1, 22), ("Products", 2, 10), ("Share %", 3, 10)]
        for label, column, width in mix_headers:
            category_drill.write(category_row, column, label, header)
            category_drill.set_column(column, column, width)
        category_row += 1
        for brand_name, count in brand_mix.most_common(10):
            category_drill.write(category_row, 1, brand_name, text)
            category_drill.write(category_row, 2, count, int_fmt)
            category_drill.write(
                category_row, 3, share_pct(count, len(category_entities)), pct_fmt
            )
            category_row += 1

        family_mix = Counter(
            _text(entity.get("product_family"), "Unknown")
            for entity in category_entities
            if _text(entity.get("product_family"))
        )
        category_row += 1
        category_drill.write(
            category_row, 1, "Top Product Families in Category", section
        )
        category_row += 1
        for label, column, width in mix_headers:
            category_drill.write(
                category_row,
                column,
                label if label != "Brand" else "Product Family",
                header,
            )
            category_drill.set_column(column, column, width)
        category_row += 1
        for family_name, count in family_mix.most_common(10):
            category_drill.write(category_row, 1, family_name, text)
            category_drill.write(category_row, 2, count, int_fmt)
            category_drill.write(
                category_row, 3, share_pct(count, len(category_entities)), pct_fmt
            )
            category_row += 1

        category_row += 1
        category_drill.write(category_row, 1, "Underlying Products", section)
        category_row += 1
        product_headers = [
            ("Rank", 1, 7),
            ("Score", 2, 8),
            ("ASIN", 3, 12),
            ("Title", 4, 40),
            ("Brand", 5, 18),
            ("Product Family", 6, 18),
            ("Fulfillment", 7, 10),
            ("Monthly Sales", 8, 12),
            ("Revenue", 9, 12),
            ("Score Percentile %", 10, 12),
        ]
        for label, column, width in product_headers:
            category_drill.write(category_row, column, label, header)
            category_drill.set_column(column, column, width)
        category_row += 1
        for entity in sorted(
            category_entities, key=lambda item: int(item.get("rank") or 0)
        ):
            asin = _text(entity.get("display_asin"))
            url = _text(entity.get("amazon_url"))
            category_drill.write(category_row, 1, entity.get("rank"), int_fmt)
            category_drill.write(category_row, 2, entity.get("final_score"), num_fmt)
            if url:
                category_drill.write_url(category_row, 3, url, link, asin)
            else:
                category_drill.write(category_row, 3, asin, text)
            category_drill.write(category_row, 4, entity.get("title"), wrap)
            category_drill.write(category_row, 5, entity.get("brand"), text)
            category_drill.write(category_row, 6, entity.get("product_family"), text)
            category_drill.write(category_row, 7, entity.get("fulfillment_model"), text)
            category_drill.write(category_row, 8, entity.get("monthly_sales"), int_fmt)
            category_drill.write(category_row, 9, entity.get("est_revenue"), money_fmt)
            category_drill.write(
                category_row, 10, entity.get("score_percentile_pct"), pct_fmt
            )
            category_row += 1
        category_row += 2

    # Ranked products
    ranked_columns = [
        ("Navigation", "Rank", "rank", int_fmt, 7),
        ("Navigation", "Score", "final_score", num_fmt, 8),
        ("Navigation", "Score Percentile %", "score_percentile_pct", pct_fmt, 12),
        ("Navigation", "Score Band", "score_band", text, 11),
        ("Navigation", "Aggregation Type", "aggregation_label", text, 16),
        ("Navigation", "Display ASIN", "display_asin", link, 13),
        ("Navigation", "Family ASIN", "family_asin", text, 13),
        ("Navigation", "Amazon Link", "amazon_url", link, 10),
        ("Navigation", "Brand Drilldown", "brand", link, 15),
        ("Navigation", "Category Drilldown", "resolved_category", link, 16),
        ("Navigation", "Family Drilldown", "family_asin", link, 15),
        ("Navigation", "Title", "title", wrap, 42),
        ("Navigation", "Brand", "brand", text, 18),
        ("Navigation", "Category", "resolved_category", text, 18),
        ("Navigation", "Product Family", "product_family", text, 18),
        ("Context", "BB Fulfillment Type", "fulfillment_model", text, 16),
        ("Context", "Category Rank", "category_rank", int_fmt, 10),
        ("Context", "Child Count", "child_count", int_fmt, 10),
        ("Context", "Monthly Sales", "monthly_sales", int_fmt, 12),
        ("Economics Detail", "BB Price", "bb_price", money_fmt, 10),
        ("Economics Detail", "BB Price 90d Avg", "bb_price_90d_avg", money_fmt, 14),
        (
            "Economics Detail",
            "Wholesale Cost (90d Avg - 30%)",
            "est_wholesale_cost_30pct",
            money_fmt,
            20,
        ),
        ("Context", "Dataset Sales Share %", "dataset_sales_share_pct", pct_fmt, 13),
        ("Context", "Total Est Revenue", "est_revenue", money_fmt, 14),
        (
            "Context",
            "Dataset Revenue Share %",
            "dataset_revenue_share_pct",
            pct_fmt,
            14,
        ),
        ("Context", "Category Avg Score", "category_avg_score", num_fmt, 12),
        ("Context", "Brand Avg Score", "brand_avg_score", num_fmt, 12),
        ("Context", "Category Score Delta", "category_score_delta", num_fmt, 12),
        ("Scoring", "Demand", "demand_score", num_fmt, 9),
        ("Scoring", "Competition", "competition_score", num_fmt, 11),
        ("Scoring", "Economics", "economics_score", num_fmt, 10),
        ("Scoring", "Listing", "listing_score", num_fmt, 8),
        ("Scoring", "Composite", "composite_score", num_fmt, 9),
        ("Scoring", "Risk Multiplier", "risk_multiplier", num_fmt, 12),
        ("Demand Detail", "Root BSR", "root_bsr", int_fmt, 10),
        ("Demand Detail", "Root Top %", "root_top_pct", pct_fmt, 10),
        ("Demand Detail", "Subcategory", "best_sub_name", text, 18),
        ("Demand Detail", "Sub Top %", "best_sub_top_pct", pct_fmt, 10),
        ("Demand Detail", "Rank Drops 90d", "rank_drops_90d", int_fmt, 13),
        (
            "Demand Detail",
            "Monthly Sales Percentile %",
            "ms_percentile_pct",
            pct_fmt,
            14,
        ),
        ("Demand Detail", "Demand Class", "demand_class", text, 12),
        ("Competition Detail", "Top Seller %", "top_seller_pct", pct_fmt, 11),
        ("Competition Detail", "Winner Count", "winner_count", num_fmt, 11),
        ("Competition Detail", "Flipability", "flipability", num_fmt, 10),
        ("Economics Detail", "Fee Ratio %", "fee_ratio", pct_fmt, 10),
        ("Economics Detail", "Price CV %", "price_cv", pct_fmt, 10),
        ("Economics Detail", "Price Floor %", "price_floor_risk", pct_fmt, 12),
        ("Economics Detail", "Weight Efficiency", "weight_efficiency", num_fmt, 14),
        ("Listing & Risk", "Rating", "rating", num_fmt, 8),
        ("Listing & Risk", "Rating Count", "rating_count", int_fmt, 11),
        ("Listing & Risk", "Perceived Quality", "perceived_quality", num_fmt, 14),
        ("Listing & Risk", "Review Momentum", "review_momentum", num_fmt, 12),
        ("Listing & Risk", "Supply Risk", "supply_risk", text, 10),
        ("Listing & Risk", "PL Flag", "pl_flag", text, 8),
        ("Listing & Risk", "Heat", "heat_flag", text, 8),
        ("Listing & Risk", "Unqualified", "unqualified_flag", text, 11),
        ("Listing & Risk", "Price War", "price_war_flag", text, 9),
        ("Listing & Risk", "Monopoly", "bb_monopoly_flag", text, 9),
        ("Listing & Risk", "Heavy", "heavy_flag", text, 7),
        ("Listing & Risk", "IP Concern Y/N", "ip_concern", text, 14),
        ("Listing & Risk", "Approval Status", "approval_status", text, 24),
    ]
    ranked.freeze_panes(2, 11)
    ranked.set_default_row(18)
    current_group = ranked_columns[0][0]
    group_start = 0
    for column_index, (group_name, label, _, _, width) in enumerate(ranked_columns):
        ranked.set_column(column_index, column_index, width)
        ranked.write(1, column_index, label, header)
        if group_name != current_group:
            if group_start == column_index - 1:
                ranked.write(0, group_start, current_group, group_header)
            else:
                ranked.merge_range(
                    0, group_start, 0, column_index - 1, current_group, group_header
                )
            current_group = group_name
            group_start = column_index
    if group_start == len(ranked_columns) - 1:
        ranked.write(0, group_start, current_group, group_header)
    else:
        ranked.merge_range(
            0, group_start, 0, len(ranked_columns) - 1, current_group, group_header
        )
    ranked_row_lookup: dict[str, int] = {}
    for row_index, entity in enumerate(entities, start=2):
        ranked_row_lookup[_text(entity.get("entity_asin"))] = row_index
        for column_index, (_, label, key, fmt, _) in enumerate(ranked_columns):
            value = entity.get(key)
            if key in {
                "supply_risk",
                "pl_flag",
                "heat_flag",
                "unqualified_flag",
                "price_war_flag",
                "bb_monopoly_flag",
                "heavy_flag",
            }:
                ranked.write(row_index, column_index, _bool_label(value), text)
            elif key == "display_asin":
                url = _text(entity.get("amazon_url"))
                display_value = _text(value)
                if url:
                    ranked.write_url(row_index, column_index, url, link, display_value)
                else:
                    ranked.write(row_index, column_index, display_value, text)
            elif key == "amazon_url":
                url = _text(value)
                if url:
                    ranked.write_url(row_index, column_index, url, link, "Open")
                else:
                    ranked.write(row_index, column_index, "", text)
            elif key == "brand" and label == "Brand Drilldown":
                brand_name = _text(value)
                if brand_name in brand_detail_rows:
                    ranked.write_url(
                        row_index,
                        column_index,
                        _link_target("Brand Drilldown", brand_detail_rows[brand_name]),
                        link,
                        "Brand View",
                    )
                else:
                    ranked.write(row_index, column_index, "", text)
            elif key == "resolved_category" and label == "Category Drilldown":
                category_name = _text(value, "Unknown")
                if category_name in category_detail_rows:
                    ranked.write_url(
                        row_index,
                        column_index,
                        _link_target(
                            "Category Drilldown", category_detail_rows[category_name]
                        ),
                        link,
                        "Category View",
                    )
                else:
                    ranked.write(row_index, column_index, "", text)
            elif key == "family_asin" and label == "Family Drilldown":
                family_asin = _text(value)
                if family_asin in family_detail_rows:
                    ranked.write_url(
                        row_index,
                        column_index,
                        _link_target(
                            "Family Drilldown", family_detail_rows[family_asin]
                        ),
                        link,
                        "Family View",
                    )
                else:
                    ranked.write(row_index, column_index, "", text)
            else:
                ranked.write(row_index, column_index, value, fmt)
    ranked.autofilter(1, 0, max(len(entities) + 1, 1), len(ranked_columns) - 1)
    for column_index in [1, 2, 22, 25, 26, 27, 28]:
        ranked.conditional_format(
            2,
            column_index,
            max(len(entities) + 1, 2),
            column_index,
            {"type": "3_color_scale"},
        )
    for start, end in [(31, 37), (38, 40), (41, 45), (46, 55)]:
        for column_index in range(start, end + 1):
            ranked.set_column(
                column_index,
                column_index,
                ranked_columns[column_index][4],
                None,
                {"level": 1, "hidden": True},
            )

    # Variation family overview
    family_overview.freeze_panes(1, 1)
    family_headers = [
        ("Rank", "rank", int_fmt, 7),
        ("Score", "final_score", num_fmt, 8),
        ("Display ASIN", "display_asin", link, 12),
        ("Family ASIN", "family_asin", text, 12),
        ("Title", "title", wrap, 34),
        ("Brand", "brand", text, 18),
        ("Category", "resolved_category", text, 18),
        ("Children", "child_count", int_fmt, 9),
        ("Monthly Sales", "monthly_sales", int_fmt, 12),
        ("Revenue", "est_revenue", money_fmt, 12),
        ("Top Child Sales Share %", "top_child_sales_share_pct", pct_fmt, 14),
        ("Child Score Std Dev", "child_score_stddev", num_fmt, 13),
        ("Child Score Variance", "child_score_variance", num_fmt, 14),
        ("FBA Sales %", "fba_sales_pct", pct_fmt, 12),
        ("FBM Sales %", "fbm_sales_pct", pct_fmt, 12),
        ("Drilldown", "family_asin", link, 12),
    ]
    for column_index, (label, _, _, width) in enumerate(family_headers):
        family_overview.write(0, column_index, label, header)
        family_overview.set_column(column_index, column_index, width)
    for row_index, family in enumerate(variation_rows, start=1):
        for column_index, (label, key, fmt, _) in enumerate(family_headers):
            if label == "Display ASIN":
                url = default_amazon_url(
                    _text(family.get("display_asin")), run["marketplace"]
                )
                if url:
                    family_overview.write_url(
                        row_index,
                        column_index,
                        url,
                        link,
                        _text(family.get("display_asin")),
                    )
                else:
                    family_overview.write(
                        row_index, column_index, family.get("display_asin"), text
                    )
            elif label == "Drilldown":
                family_asin = _text(family.get("family_asin"))
                if family_asin in family_detail_rows:
                    family_overview.write_url(
                        row_index,
                        column_index,
                        _link_target(
                            "Family Drilldown", family_detail_rows[family_asin]
                        ),
                        link,
                        "Open",
                    )
                else:
                    family_overview.write(row_index, column_index, "", text)
            else:
                family_overview.write(row_index, column_index, family.get(key), fmt)
    family_overview.autofilter(
        0, 0, max(len(variation_rows), 1), len(family_headers) - 1
    )
    family_overview.conditional_format(
        1, 1, max(len(variation_rows), 1), 1, {"type": "3_color_scale"}
    )

    # Brand analysis
    brand_sheet.freeze_panes(1, 1)
    brand_headers = [
        ("Rank", "brand_rank", int_fmt, 7),
        ("Brand", "brand", text, 20),
        ("Brand Score", "brand_score", num_fmt, 10),
        ("Avg Product Score", "avg_brand_score", num_fmt, 13),
        ("Avg BB Price", "avg_bb_price", money_fmt, 12),
        ("AVF Price", "avf_price", money_fmt, 12),
        ("Avg Est Cost 30%", "avg_est_cost_30pct", money_fmt, 15),
        ("Products in Dataset", "product_count", int_fmt, 16),
        ("Dataset Product Share %", "product_share_pct", pct_fmt, 16),
        ("Primary Category", "primary_category", text, 18),
        ("Primary Category Share %", "primary_category_share_pct", pct_fmt, 16),
        ("Top Subcategory", "top_subcategory", text, 20),
        ("Top Subcategory Share %", "top_subcategory_share_pct", pct_fmt, 17),
        ("Dataset Revenue Share %", "revenue_share_pct", pct_fmt, 16),
        ("Constituent Score Std Dev", "score_stddev", num_fmt, 18),
        ("Best Product Score", "best_product_score", num_fmt, 14),
        ("Best Product", "best_product", wrap, 34),
        ("Brand Note", "brand_note", wrap, 24),
        ("Not Eligible Count", "not_eligible_count", int_fmt, 18),
        ("IP Concern Count", "ip_concern_count", int_fmt, 16),
        ("Drilldown", "brand", link, 10),
    ]
    for column_index, (label, _, _, width) in enumerate(brand_headers):
        brand_sheet.write(0, column_index, label, header)
        brand_sheet.set_column(column_index, column_index, width)
    for row_index, brand in enumerate(brands, start=1):
        for column_index, (label, key, fmt, _) in enumerate(brand_headers):
            if label == "Drilldown":
                brand_name = _text(brand.get("brand"))
                brand_sheet.write_url(
                    row_index,
                    column_index,
                    _link_target("Brand Drilldown", brand_detail_rows[brand_name]),
                    link,
                    "Open",
                )
            else:
                brand_sheet.write(row_index, column_index, brand.get(key), fmt)
    brand_sheet.autofilter(0, 0, max(len(brands), 1), len(brand_headers) - 1)
    for column_index in [2, 3, 4, 5, 6, 7, 8, 12, 13, 14]:
        brand_sheet.conditional_format(
            1,
            column_index,
            max(len(brands), 1),
            column_index,
            {"type": "3_color_scale"},
        )

    # Category metrics
    category_sheet.freeze_panes(1, 1)
    category_headers = [
        ("Category", "category", text, 20),
        ("Opportunity Score", "opportunity_score", num_fmt, 12),
        ("Median Score", "median_score", num_fmt, 11),
        ("Products in Dataset", "product_count", int_fmt, 16),
        ("Dataset Product Share %", "product_share_pct", pct_fmt, 16),
        ("Score Std Dev", "score_stddev", num_fmt, 12),
        ("Score Variance", "score_variance", num_fmt, 12),
        ("Score IQR", "score_iqr", num_fmt, 10),
        ("Avg Monthly Sales", "avg_monthly_sales", num_fmt, 13),
        ("Total Revenue", "total_revenue", money_fmt, 12),
        ("Dataset Revenue Share %", "revenue_share_pct", pct_fmt, 16),
        ("Avg Fee Ratio %", "avg_fee_ratio", pct_fmt, 12),
        ("FBA Count %", "fba_count_pct", pct_fmt, 11),
        ("FBM Count %", "fbm_count_pct", pct_fmt, 11),
        ("FBA Sales %", "fba_sales_pct", pct_fmt, 11),
        ("FBM Sales %", "fbm_sales_pct", pct_fmt, 11),
        ("Brand Count", "brand_count", int_fmt, 11),
        ("Avg Brand Score", "avg_brand_score", num_fmt, 12),
        ("Dominant Brand", "dominant_brand", text, 18),
        ("Leading Product Family", "leading_product_family", text, 20),
        ("Leading Subcategory", "leading_subcategory", text, 18),
        ("Not Eligible Count", "not_eligible_count", int_fmt, 18),
        ("IP Concern Count", "ip_concern_count", int_fmt, 16),
        ("Drilldown", "category", link, 10),
    ]
    for column_index, (label, _, _, width) in enumerate(category_headers):
        category_sheet.write(0, column_index, label, header)
        category_sheet.set_column(column_index, column_index, width)
    for row_index, row in enumerate(category_rows, start=1):
        for column_index, (label, key, fmt, _) in enumerate(category_headers):
            if label == "Drilldown":
                category_name = _text(row.get("category"), "Unknown")
                category_sheet.write_url(
                    row_index,
                    column_index,
                    _link_target(
                        "Category Drilldown", category_detail_rows[category_name]
                    ),
                    link,
                    "Open",
                )
            else:
                category_sheet.write(row_index, column_index, row.get(key), fmt)
    category_sheet.autofilter(
        0, 0, max(len(category_rows), 1), len(category_headers) - 1
    )
    for column_index in [1, 4, 8, 9, 10, 12, 14]:
        category_sheet.conditional_format(
            1,
            column_index,
            max(len(category_rows), 1),
            column_index,
            {"type": "3_color_scale"},
        )

    # Fulfillment metrics
    fulfillment_sheet.freeze_panes(1, 1)
    fulfillment_headers = [
        ("Fulfillment", "group", text, 14),
        ("Opportunity Score", "opportunity_score", num_fmt, 12),
        ("Median Score", "median_score", num_fmt, 11),
        ("Products", "product_count", int_fmt, 9),
        ("Avg Monthly Sales", "avg_monthly_sales", num_fmt, 13),
        ("Avg Revenue", "avg_revenue", money_fmt, 12),
        ("Avg Fee Ratio %", "avg_fee_ratio", pct_fmt, 12),
        ("Score Std Dev", "score_stddev", num_fmt, 12),
        ("Score Variance", "score_variance", num_fmt, 12),
        ("Dataset Revenue Share %", "revenue_share_pct", pct_fmt, 16),
    ]
    for column_index, (label, _, _, width) in enumerate(fulfillment_headers):
        fulfillment_sheet.write(0, column_index, label, header)
        fulfillment_sheet.set_column(column_index, column_index, width)
    for row_index, row in enumerate(fulfillment_rows, start=1):
        for column_index, (_, key, fmt, _) in enumerate(fulfillment_headers):
            fulfillment_sheet.write(row_index, column_index, row.get(key), fmt)
    fulfillment_sheet.autofilter(
        0, 0, max(len(fulfillment_rows), 1), len(fulfillment_headers) - 1
    )

    # Product family metrics
    product_family_sheet.freeze_panes(1, 1)
    product_family_headers = [
        ("Product Family", "product_family", text, 24),
        ("Opportunity Score", "opportunity_score", num_fmt, 12),
        ("Products", "product_count", int_fmt, 9),
        ("Dataset Product Share %", "product_share_pct", pct_fmt, 16),
        ("Avg Revenue", "avg_revenue", money_fmt, 12),
        ("Dataset Revenue Share %", "revenue_share_pct", pct_fmt, 16),
        ("Score Std Dev", "score_stddev", num_fmt, 12),
        ("FBA Count %", "fba_count_pct", pct_fmt, 11),
        ("FBA Sales %", "fba_sales_pct", pct_fmt, 11),
        ("Leading Category", "leading_category", text, 18),
        ("Leading Category Share %", "leading_category_share_pct", pct_fmt, 15),
        ("Leading Brand", "leading_brand", text, 18),
        ("Leading Brand Share %", "leading_brand_share_pct", pct_fmt, 15),
    ]
    for column_index, (label, _, _, width) in enumerate(product_family_headers):
        product_family_sheet.write(0, column_index, label, header)
        product_family_sheet.set_column(column_index, column_index, width)
    for row_index, row in enumerate(product_family_rows, start=1):
        for column_index, (_, key, fmt, _) in enumerate(product_family_headers):
            product_family_sheet.write(row_index, column_index, row.get(key), fmt)
    product_family_sheet.autofilter(
        0, 0, max(len(product_family_rows), 1), len(product_family_headers) - 1
    )
    for column_index in [1, 3, 5, 6, 7, 8]:
        product_family_sheet.conditional_format(
            1,
            column_index,
            max(len(product_family_rows), 1),
            column_index,
            {"type": "3_color_scale"},
        )

    # Brand x category matrix
    brand_category_sheet.set_column("A:A", 20)
    brand_category_sheet.write("A2", "Average Score Heatmap", section)
    for column_index, brand_name in enumerate(context["brand_matrix_brands"], start=1):
        brand_category_sheet.write(2, column_index, brand_name, header)
        brand_category_sheet.set_column(column_index, column_index, 12)
    for row_index, category_name in enumerate(
        context["brand_matrix_categories"], start=3
    ):
        brand_category_sheet.write(row_index, 0, category_name, header)
        for column_index, value in enumerate(
            context["brand_matrix_scores"][row_index - 3], start=1
        ):
            brand_category_sheet.write(row_index, column_index, value, num_fmt)
    brand_category_sheet.conditional_format(
        3,
        1,
        max(3, len(context["brand_matrix_categories"]) + 2),
        max(1, len(context["brand_matrix_brands"])),
        {"type": "3_color_scale"},
    )
    count_start = len(context["brand_matrix_categories"]) + 6
    brand_category_sheet.write(count_start, 0, "Product Count Heatmap", section)
    for column_index, brand_name in enumerate(context["brand_matrix_brands"], start=1):
        brand_category_sheet.write(count_start + 1, column_index, brand_name, header)
    for row_index, category_name in enumerate(
        context["brand_matrix_categories"], start=count_start + 2
    ):
        brand_category_sheet.write(row_index, 0, category_name, header)
        for column_index, value in enumerate(
            context["brand_matrix_counts"][row_index - (count_start + 2)], start=1
        ):
            brand_category_sheet.write(row_index, column_index, value, int_fmt)
    brand_category_sheet.conditional_format(
        count_start + 2,
        1,
        max(count_start + 2, count_start + 1 + len(context["brand_matrix_categories"])),
        max(1, len(context["brand_matrix_brands"])),
        {"type": "3_color_scale"},
    )

    # Distribution sheet
    distribution.set_column("A:A", 24)
    distribution.set_column("B:O", 12)
    distribution.write("B2", "Dataset Distribution & Concentration", title)
    distribution.write(
        "B3",
        "This tab surfaces percentiles, dispersion, and concentration metrics across the current run.",
        subtitle,
    )
    dist_row = 5
    distribution.write(dist_row, 1, "Metric Distributions", section)
    dist_row += 1
    dist_headers = [
        "Metric",
        "Count",
        "Min",
        "P10",
        "P25",
        "Median",
        "P75",
        "P90",
        "P95",
        "P99",
        "Max",
        "Mean",
        "Std Dev",
        "Variance",
        "IQR",
    ]
    for column_index, label in enumerate(dist_headers, start=1):
        distribution.write(dist_row, column_index, label, header)
    dist_row += 1
    for row in distribution_rows:
        distribution.write(dist_row, 1, row.get("metric"), text)
        distribution.write(dist_row, 2, row.get("count"), int_fmt)
        for offset, key in enumerate(
            [
                "min",
                "p10",
                "p25",
                "p50",
                "p75",
                "p90",
                "p95",
                "p99",
                "max",
                "mean",
                "std_dev",
                "variance",
                "iqr",
            ],
            start=3,
        ):
            distribution.write(dist_row, offset, row.get(key), num_fmt)
        dist_row += 1

    dist_row += 2
    distribution.write(dist_row, 1, "Score Deciles", section)
    dist_row += 1
    decile_headers = [
        "Decile",
        "Count",
        "Min Score",
        "Max Score",
        "Avg Score",
        "Avg Monthly Sales",
        "Avg Revenue",
        "FBA Count %",
    ]
    for column_index, label in enumerate(decile_headers, start=1):
        distribution.write(dist_row, column_index, label, header)
    dist_row += 1
    for row in decile_rows:
        distribution.write(dist_row, 1, row.get("decile"), text)
        distribution.write(dist_row, 2, row.get("count"), int_fmt)
        distribution.write(dist_row, 3, row.get("min_score"), num_fmt)
        distribution.write(dist_row, 4, row.get("max_score"), num_fmt)
        distribution.write(dist_row, 5, row.get("avg_score"), num_fmt)
        distribution.write(dist_row, 6, row.get("avg_monthly_sales"), num_fmt)
        distribution.write(dist_row, 7, row.get("avg_revenue"), money_fmt)
        distribution.write(dist_row, 8, row.get("fba_count_pct"), pct_fmt)
        dist_row += 1

    dist_row += 2
    distribution.write(dist_row, 1, "Concentration", section)
    dist_row += 1
    conc_headers = [
        "Dimension",
        "Top 1 Share %",
        "Top 3 Share %",
        "Top 5 Share %",
        "HHI",
        "Entropy",
    ]
    for column_index, label in enumerate(conc_headers, start=1):
        distribution.write(dist_row, column_index, label, header)
    dist_row += 1
    for row in concentration_rows:
        distribution.write(dist_row, 1, row.get("dimension"), text)
        distribution.write(dist_row, 2, row.get("top1_share_pct"), pct_fmt)
        distribution.write(dist_row, 3, row.get("top3_share_pct"), pct_fmt)
        distribution.write(dist_row, 4, row.get("top5_share_pct"), pct_fmt)
        distribution.write(dist_row, 5, row.get("hhi"), num_fmt)
        distribution.write(dist_row, 6, row.get("entropy"), num_fmt)
        dist_row += 1

    # Risk flags
    flagged_entities = [
        entity
        for entity in entities
        if any(
            [
                entity.get("supply_risk"),
                entity.get("pl_flag"),
                entity.get("heat_flag"),
                entity.get("unqualified_flag"),
                entity.get("price_war_flag"),
                entity.get("bb_monopoly_flag"),
                entity.get("heavy_flag"),
            ]
        )
    ]
    risk_headers = [
        ("Rank", "rank", int_fmt, 7),
        ("Score", "final_score", num_fmt, 8),
        ("ASIN", "display_asin", link, 12),
        ("Title", "title", wrap, 40),
        ("Brand", "brand", text, 18),
        ("Category", "resolved_category", text, 18),
        ("Supply Risk", "supply_risk", text, 10),
        ("PL Flag", "pl_flag", text, 8),
        ("Heat", "heat_flag", text, 8),
        ("Unqualified", "unqualified_flag", text, 11),
        ("Price War", "price_war_flag", text, 9),
        ("Monopoly", "bb_monopoly_flag", text, 9),
        ("Heavy", "heavy_flag", text, 7),
    ]
    for column_index, (label, _, _, width) in enumerate(risk_headers):
        risk_sheet.write(0, column_index, label, header)
        risk_sheet.set_column(column_index, column_index, width)
    for row_index, entity in enumerate(flagged_entities, start=1):
        for column_index, (label, key, fmt, _) in enumerate(risk_headers):
            if key == "display_asin":
                url = _text(entity.get("amazon_url"))
                if url:
                    risk_sheet.write_url(
                        row_index,
                        column_index,
                        url,
                        link,
                        _text(entity.get("display_asin")),
                    )
                else:
                    risk_sheet.write(
                        row_index, column_index, entity.get("display_asin"), text
                    )
            elif key in {
                "supply_risk",
                "pl_flag",
                "heat_flag",
                "unqualified_flag",
                "price_war_flag",
                "bb_monopoly_flag",
                "heavy_flag",
            }:
                risk_sheet.write(
                    row_index, column_index, _bool_label(entity.get(key)), text
                )
            else:
                risk_sheet.write(row_index, column_index, entity.get(key), fmt)
    risk_sheet.autofilter(0, 0, max(len(flagged_entities), 1), len(risk_headers) - 1)

    # Budget analysis
    budget_headers = [
        ("Rank", "rank", int_fmt, 7),
        ("Score", "final_score", num_fmt, 8),
        ("ASIN", "display_asin", link, 12),
        ("Title", "title", wrap, 40),
        ("Brand", "brand", text, 18),
        ("BB Price", "bb_price", money_fmt, 10),
        ("Est Unit Cost", "est_unit_cost", money_fmt, 12),
        ("Max Units", "max_affordable_units", int_fmt, 10),
        ("MOQ Pass", "moq_pass", text, 9),
        ("Cost for MOQ", "cost_for_moq", money_fmt, 12),
        ("Budget Remaining", "budget_remaining", money_fmt, 14),
        ("Monthly Sales", "monthly_sales", int_fmt, 12),
        ("Est Revenue", "est_revenue", money_fmt, 12),
    ]
    for column_index, (label, _, _, width) in enumerate(budget_headers):
        budget_sheet.write(0, column_index, label, header)
        budget_sheet.set_column(column_index, column_index, width)
    for row_index, entity in enumerate(entities, start=1):
        for column_index, (label, key, fmt, _) in enumerate(budget_headers):
            if key == "display_asin":
                url = _text(entity.get("amazon_url"))
                if url:
                    budget_sheet.write_url(
                        row_index,
                        column_index,
                        url,
                        link,
                        _text(entity.get("display_asin")),
                    )
                else:
                    budget_sheet.write(
                        row_index, column_index, entity.get("display_asin"), text
                    )
            elif key == "moq_pass":
                budget_sheet.write(
                    row_index, column_index, _bool_label(entity.get(key)), text
                )
            else:
                budget_sheet.write(row_index, column_index, entity.get(key), fmt)
    budget_sheet.autofilter(0, 0, max(len(entities), 1), len(budget_headers) - 1)

    # Run comparison
    run_history_sheet.set_column("A:G", 16)
    run_history_headers = [
        ("Run ID", "run_id", int_fmt, 8),
        ("Dataset", "dataset_name", text, 28),
        ("Status", "status", text, 10),
        ("Created", "created_at", text, 20),
        ("Entities", "entity_count", int_fmt, 9),
        ("Brands", "brand_count", int_fmt, 9),
        ("Top Score", "top_score", num_fmt, 9),
        ("Avg Score", "avg_score", num_fmt, 9),
        ("Median Score", "median_score", num_fmt, 11),
        ("P90 Score", "p90_score", num_fmt, 9),
        ("Std Dev", "score_stddev", num_fmt, 9),
    ]
    for column_index, (label, _, _, width) in enumerate(run_history_headers):
        run_history_sheet.write(0, column_index, label, header)
        run_history_sheet.set_column(column_index, column_index, width)
    for row_index, row in enumerate(history_rows, start=1):
        for column_index, (_, key, fmt, _) in enumerate(run_history_headers):
            run_history_sheet.write(row_index, column_index, row.get(key), fmt)
    run_history_sheet.autofilter(
        0, 0, max(len(history_rows), 1), len(run_history_headers) - 1
    )

    # Summary
    summary.set_column("A:A", 3)
    summary.set_column("B:B", 24)
    summary.set_column("C:H", 16)
    summary.set_column("I:M", 18)
    summary.write("B2", "ASIN Ranking Analytical Workbook", title)
    summary.write(
        "B3",
        f"Run {run['id']} | Dataset {run['dataset_name']} | Reference {run['reference_name']} ({run['reference_version']})",
        subtitle,
    )

    summary.write("B5", "Navigation", section)
    nav_links = [
        ("Distribution", "Distribution"),
        ("Ranked Products", "Ranked Products"),
        ("Variation Families", "Variation Families"),
        ("Brand Analysis", "Brand Analysis"),
        ("Category Metrics", "Category Metrics"),
        ("Fulfillment Metrics", "Fulfillment Metrics"),
        ("Product Family Metrics", "Product Family Metrics"),
        ("Brand x Category", "Brand x Category"),
        ("Risk Flags", "Risk Flags"),
        ("Budget Analysis", "Budget Analysis"),
        ("Methodology", "Methodology"),
        ("Run Comparison", "Run Comparison"),
    ]
    for offset, (label, sheet_name) in enumerate(nav_links, start=0):
        summary.write_url(5 + offset, 2, _link_target(sheet_name, 0), link, label)

    summary.write("E5", "Run Snapshot", section)
    snapshot_rows = [
        ("Entities", len(entities), int_fmt),
        ("Variation Families", len(variation_rows), int_fmt),
        ("Brands", len(brands), int_fmt),
        ("Categories", len(category_rows), int_fmt),
        ("Product Families", len(product_family_rows), int_fmt),
        ("Top Score", context["score_stats"]["max"], num_fmt),
        ("Median Score", context["score_stats"]["p50"], num_fmt),
        ("Average Score", context["score_stats"]["mean"], num_fmt),
        ("Score Std Dev", context["score_stats"]["std_dev"], num_fmt),
        ("Score Variance", context["score_stats"]["variance"], num_fmt),
    ]
    for offset, (label, value, fmt) in enumerate(snapshot_rows, start=0):
        summary.write(5 + offset, 4, label, text)
        summary.write(5 + offset, 5, value, fmt)

    summary.write("H5", "Dataset Revenue Snapshot", section)
    revenue_snapshot = [
        (
            "Total Est Revenue",
            sum(float(entity.get("est_revenue") or 0) for entity in entities),
        ),
        (
            "Total Monthly Sales",
            sum(float(entity.get("monthly_sales") or 0) for entity in entities),
        ),
        (
            "Average Revenue per Product",
            safe_mean([entity.get("est_revenue") for entity in entities]),
        ),
        (
            "Average Monthly Sales per Product",
            safe_mean([entity.get("monthly_sales") for entity in entities]),
        ),
        ("Top Brand", brands[0]["brand"] if brands else ""),
        ("Top Brand Score", brands[0]["brand_score"] if brands else None),
    ]
    for offset, (label, value) in enumerate(revenue_snapshot, start=0):
        summary.write(5 + offset, 7, label, text)
        cell_format = (
            money_fmt
            if "Revenue" in label
            else int_fmt
            if "Sales" in label and "Average" not in label
            else num_fmt
            if isinstance(value, float)
            else text
        )
        summary.write(5 + offset, 8, value, cell_format)

    summary.write("B20", "Top Ranked Products With Context", section)
    top_headers = [
        "Rank",
        "Score",
        "Score %ile",
        "ASIN",
        "Title",
        "Brand",
        "Category",
        "Category Score Delta",
        "Brand Score Delta",
        "Brand View",
        "Category View",
        "Family View",
    ]
    for column_index, label in enumerate(top_headers, start=1):
        summary.write(20, column_index, label, header)
    for row_index, entity in enumerate(entities[:15], start=21):
        summary.write(row_index, 1, entity.get("rank"), int_fmt)
        summary.write(row_index, 2, entity.get("final_score"), num_fmt)
        summary.write(row_index, 3, entity.get("score_percentile_pct"), pct_fmt)
        if entity.get("amazon_url"):
            summary.write_url(
                row_index,
                4,
                _text(entity.get("amazon_url")),
                link,
                _text(entity.get("display_asin")),
            )
        else:
            summary.write(row_index, 4, entity.get("display_asin"), text)
        summary.write(row_index, 5, entity.get("title"), wrap)
        summary.write(row_index, 6, entity.get("brand"), text)
        summary.write(row_index, 7, entity.get("resolved_category"), text)
        summary.write(row_index, 8, entity.get("category_score_delta"), num_fmt)
        summary.write(row_index, 9, entity.get("brand_score_delta"), num_fmt)
        brand_name = _text(entity.get("brand"))
        category_name = _text(entity.get("resolved_category"), "Unknown")
        family_asin = _text(entity.get("family_asin"))
        if brand_name in brand_detail_rows:
            summary.write_url(
                row_index,
                10,
                _link_target("Brand Drilldown", brand_detail_rows[brand_name]),
                link,
                "Brand",
            )
        if category_name in category_detail_rows:
            summary.write_url(
                row_index,
                11,
                _link_target("Category Drilldown", category_detail_rows[category_name]),
                link,
                "Category",
            )
        if family_asin and family_asin in family_detail_rows:
            summary.write_url(
                row_index,
                12,
                _link_target("Family Drilldown", family_detail_rows[family_asin]),
                link,
                "Family",
            )
        else:
            summary.write(row_index, 12, "", text)

    summary.write("B39", "Top Brands", section)
    brand_summary_headers = [
        "Rank",
        "Brand",
        "Score",
        "Products",
        "Avg Product Score",
        "Dataset Revenue Share %",
        "Drilldown",
    ]
    for column_index, label in enumerate(brand_summary_headers, start=1):
        summary.write(39, column_index, label, header)
    for row_index, brand in enumerate(brands[:10], start=40):
        summary.write(row_index, 1, brand.get("brand_rank"), int_fmt)
        summary.write(row_index, 2, brand.get("brand"), text)
        summary.write(row_index, 3, brand.get("brand_score"), num_fmt)
        summary.write(row_index, 4, brand.get("product_count"), int_fmt)
        summary.write(row_index, 5, brand.get("avg_brand_score"), num_fmt)
        summary.write(row_index, 6, brand.get("revenue_share_pct"), pct_fmt)
        summary.write_url(
            row_index,
            7,
            _link_target(
                "Brand Drilldown", brand_detail_rows[_text(brand.get("brand"))]
            ),
            link,
            "Open",
        )

    summary.write("J39", "Top Categories", section)
    category_summary_headers = [
        "Category",
        "Opportunity",
        "Products",
        "Dataset Revenue Share %",
        "FBA Sales %",
        "Drilldown",
    ]
    for column_index, label in enumerate(category_summary_headers, start=9):
        summary.write(39, column_index, label, header)
    for row_index, category in enumerate(category_rows[:10], start=40):
        summary.write(row_index, 9, category.get("category"), text)
        summary.write(row_index, 10, category.get("opportunity_score"), num_fmt)
        summary.write(row_index, 11, category.get("product_count"), int_fmt)
        summary.write(row_index, 12, category.get("revenue_share_pct"), pct_fmt)
        summary.write(row_index, 13, category.get("fba_sales_pct"), pct_fmt)
        summary.write_url(
            row_index,
            14,
            _link_target(
                "Category Drilldown",
                category_detail_rows[_text(category.get("category"), "Unknown")],
            ),
            link,
            "Open",
        )

    # Methodology
    methodology.set_column("A:A", 3)
    methodology.set_column("B:B", 110)
    lines = [
        ("Analytical Workbook Methodology", title),
        ("", text),
        ("How the ranking works", section),
        (
            "Final Score = 0.35 x Demand + 0.25 x Competition + 0.25 x Economics + 0.15 x Listing, multiplied by the risk multiplier.",
            wrap,
        ),
        (
            "Demand blends root BSR, subcategory BSR, monthly sales, and rank drops. Competition blends seller concentration, winner count, flipability, and fulfillment fit.",
            wrap,
        ),
        (
            "Economics blends fee burden, price volatility, price-floor risk, and weight efficiency. Listing blends perceived quality, review momentum, A+ content, and brand-store presence.",
            wrap,
        ),
        ("", text),
        ("Definitions", section),
        (
            "Brand score: a simple brand-attractiveness rollup for this filtered dataset. It is driven mainly by average product score, with a modest lift for brands that show up with more products in the dataset.",
            wrap,
        ),
        (
            "Standard deviation: the spread of scores around the mean. High standard deviation means outcomes are inconsistent and require more product-level cherry-picking.",
            wrap,
        ),
        (
            "Constituent score standard deviation: an informational note showing how spread out the underlying product scores are inside a brand. It does not directly penalize the brand score.",
            wrap,
        ),
        (
            "Opportunity score: in group summaries, this is the average final score of the products inside that brand/category/family/fulfillment bucket.",
            wrap,
        ),
        (
            "Percentile rank: the product's position within this dataset. A 95th percentile product outperforms roughly 95% of the scored entities in this run.",
            wrap,
        ),
        (
            "Delta: a product's score difference versus the average score of its category or brand within this dataset. Positive values mean the product is outperforming that average.",
            wrap,
        ),
        (
            "Dataset revenue share %: the brand, category, or product family's estimated revenue divided by the total estimated revenue of all products in this filtered dataset.",
            wrap,
        ),
        (
            "Display ASIN vs Family ASIN: variation families show a child ASIN for reliable Amazon links and the parent/family ASIN separately for aggregation transparency.",
            wrap,
        ),
        (
            "Product family definition: product type is used first, then website display group, then best subcategory as fallback.",
            wrap,
        ),
        ("", text),
        ("How to use the workbook", section),
        (
            "Start with Summary and Ranked Products for product screening. Then use Brand Analysis to see which brands look most attractive in this filtered dataset, and Brand Drilldown to inspect the exact products driving each brand score.",
            wrap,
        ),
    ]
    for row_index, (value, fmt) in enumerate(lines, start=1):
        methodology.write(row_index, 1, value, fmt)

    workbook.close()
    _record_export(connection, run_id, "xlsx", destination)
    return destination
